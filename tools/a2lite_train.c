// Freestanding (no libc) NAM A2 Lite (C=3, 23 layers, 1871 weights) WaveNet Trainer for wasm32 + SIMD128.
// Exact architecture & weight order matching refs/data/nam-a2-lite-config.json and A2FastModel<3>.
// License: GPL-3.0 (Live Studio · CopperChain Labs)

#include <wasm_simd128.h>

#define EXPORT __attribute__((visibility("default")))
#define C 3
#define NUM_LAYERS 23
#define HEAD_TAPS 16
#define LEAKY_SLOPE 0.01f
#define TOTAL_WEIGHTS 1871
#define RECEPTIVE_FIELD 6346

static const int KERNELS[NUM_LAYERS] = {
  6,6,6,6,6,6,6, 6,6,6,6,6,6,6, 15,15, 6,6,6,6,6,6,6
};
static const int DILATIONS[NUM_LAYERS] = {
  1,3,7,17,41,101,239, 1,3,7,17,41,101,239, 1,13, 1,3,7,17,41,101,239
};

static inline float my_sqrtf(float x) {
  if (x <= 0.0f) return 0.0f;
  return __builtin_sqrtf(x);
}

static inline float leaky_fwd(float z) { return z < 0.0f ? z * LEAKY_SLOPE : z; }
static inline float leaky_bwd(float z) { return z < 0.0f ? LEAKY_SLOPE : 1.0f; }

static inline v128_t leaky_fwd_v4(v128_t z) {
  return wasm_v128_bitselect(
    wasm_f32x4_mul(z, wasm_f32x4_splat(LEAKY_SLOPE)),
    z,
    wasm_f32x4_lt(z, wasm_f32x4_splat(0.0f))
  );
}

static inline v128_t leaky_bwd_v4(v128_t z) {
  return wasm_v128_bitselect(
    wasm_f32x4_splat(LEAKY_SLOPE),
    wasm_f32x4_splat(1.0f),
    wasm_f32x4_lt(z, wasm_f32x4_splat(0.0f))
  );
}

// Compute starting offset of each layer in flat weights[1871]
// Layout:
//   [0..2]       rechannel[3]
//   per layer li:
//     conv[out=3][in=3][k=0..K-1]   (9*K floats)
//     convBias[3]
//     mix[3]
//     l1[out=3][in=3]               (9 floats)
//     l1Bias[3]
//   head[in=3][tap=0..15]           (48 floats, offset 1821)
//   headBias                        (1 float, offset 1869)
//   headScale                       (1 float, offset 1870)
static int layer_base(int li) {
  int off = C;
  for (int i = 0; i < li; i++) {
    off += C * C * KERNELS[i] + C + C + C * C + C;
  }
  return off;
}

typedef struct {
  int N;              // chunk length (must be multiple of 4, > RECEPTIVE_FIELD + 64)
  float* weights;     // [1871]
  float* grads;       // [1871]
  float* adamM;       // [1871]
  float* adamV;       // [1871]
  float* H;           // [NUM_LAYERS][C][N]  (layer inputs)
  float* Z;           // [NUM_LAYERS][C][N]  (pre-activations)
  float* headSum;     // [C][N]
  float* dH_cur;      // [C][N]
  float* dH_prev;     // [C][N]
  float* dHeadSum;    // [C][N]
  float* dA;          // [C][N]
  float* dZ;          // [C][N]
  float* yPred;       // [N]
  float* dY;          // [N]
  int step;
} Trainer;

static void zero_buf(float* p, int n) {
  for (int i = 0; i < n; i++) p[i] = 0.0f;
}

static inline float hsum_v4(v128_t v) {
  float tmp[4];
  wasm_v128_store(tmp, v);
  return (tmp[0] + tmp[1]) + (tmp[2] + tmp[3]);
}

// Run one forward + backward + Adam update step on chunk (x[0..N), target[0..N)).
// Loss is computed on frames [warmStart..N) where warmStart = min(N - 64, RECEPTIVE_FIELD).
// Returns pure ESR on [warmStart..N).
EXPORT float a2lite_train_step(
  Trainer* tr,
  const float* x,
  const float* target,
  float lr,
  float beta1,
  float beta2,
  float eps,
  int warmStart
) {
  const int N = tr->N;
  float* W = tr->weights;
  float* G = tr->grads;
  zero_buf(G, TOTAL_WEIGHTS);

  // 1. Rechannel: H[0][c][t] = W[c] * x[t]
  for (int c = 0; c < C; c++) {
    float wc = W[c];
    v128_t wv = wasm_f32x4_splat(wc);
    float* hc = tr->H + c * N;
    int t = 0;
    for (; t + 4 <= N; t += 4) {
      wasm_v128_store(hc + t, wasm_f32x4_mul(wv, wasm_v128_load(x + t)));
    }
    for (; t < N; t++) hc[t] = wc * x[t];
  }

  zero_buf(tr->headSum, C * N);

  // 2. Forward through 23 dilated WaveNet layers
  int off = C;
  for (int li = 0; li < NUM_LAYERS; li++) {
    const int K = KERNELS[li];
    const int D = DILATIONS[li];
    const float* wConv = W + off;                 // [out][in][k]
    const float* wCB   = wConv + C * C * K;       // [out]
    const float* wMix  = wCB + C;                 // [out]
    const float* wL1   = wMix + C;                // [out][in]
    const float* wL1B  = wL1 + C * C;             // [out]
    off += C * C * K + C + C + C * C + C;

    const float* hIn = tr->H + li * C * N;
    float* zCur = tr->Z + li * C * N;

    for (int o = 0; o < C; o++) {
      float* zo = zCur + o * N;
      float* hso = tr->headSum + o * N;
      const float bias = wCB[o];
      const float mix = wMix[o];
      const v128_t bv = wasm_f32x4_splat(bias);
      const v128_t mv = wasm_f32x4_splat(mix);

      // Initialize zo = bias + mix * x
      int t = 0;
      for (; t + 4 <= N; t += 4) {
        wasm_v128_store(zo + t, wasm_f32x4_add(bv, wasm_f32x4_mul(mv, wasm_v128_load(x + t))));
      }
      for (; t < N; t++) zo[t] = bias + mix * x[t];

      // Dilated causal conv: tap k=0 is oldest (shift = (K-1-k)*D), k=K-1 is shift=0
      for (int i = 0; i < C; i++) {
        const float* hi = hIn + i * N;
        const float* woi = wConv + (o * C + i) * K;
        for (int k = 0; k < K; k++) {
          const float wk = woi[k];
          const int shift = (K - 1 - k) * D;
          if (shift >= N) continue;
          const v128_t wv = wasm_f32x4_splat(wk);
          int tt = shift;
          // Align to 4-step SIMD
          for (; tt + 4 <= N; tt += 4) {
            v128_t cur = wasm_v128_load(zo + tt);
            v128_t src = wasm_v128_load(hi + (tt - shift));
            wasm_v128_store(zo + tt, wasm_f32x4_add(cur, wasm_f32x4_mul(wv, src)));
          }
          for (; tt < N; tt++) zo[tt] += wk * hi[tt - shift];
        }
      }

      // Accumulate LeakyReLU(zo) into headSum[o]
      t = 0;
      for (; t + 4 <= N; t += 4) {
        v128_t act = leaky_fwd_v4(wasm_v128_load(zo + t));
        wasm_v128_store(hso + t, wasm_f32x4_add(wasm_v128_load(hso + t), act));
      }
      for (; t < N; t++) hso[t] += leaky_fwd(zo[t]);
    }

    // Residual 1x1 into H[li+1] (only for li < NUM_LAYERS - 1)
    if (li + 1 < NUM_LAYERS) {
      float* hNext = tr->H + (li + 1) * C * N;
      const float* z0 = zCur + 0 * N;
      const float* z1 = zCur + 1 * N;
      const float* z2 = zCur + 2 * N;
      for (int o = 0; o < C; o++) {
        const float* hInO = hIn + o * N;
        float* hOutO = hNext + o * N;
        const v128_t lb = wasm_f32x4_splat(wL1B[o]);
        const v128_t w0 = wasm_f32x4_splat(wL1[o * C + 0]);
        const v128_t w1 = wasm_f32x4_splat(wL1[o * C + 1]);
        const v128_t w2 = wasm_f32x4_splat(wL1[o * C + 2]);
        int t = 0;
        for (; t + 4 <= N; t += 4) {
          v128_t a0 = leaky_fwd_v4(wasm_v128_load(z0 + t));
          v128_t a1 = leaky_fwd_v4(wasm_v128_load(z1 + t));
          v128_t a2 = leaky_fwd_v4(wasm_v128_load(z2 + t));
          v128_t s = wasm_f32x4_add(lb, wasm_f32x4_mul(w0, a0));
          s = wasm_f32x4_add(s, wasm_f32x4_mul(w1, a1));
          s = wasm_f32x4_add(s, wasm_f32x4_mul(w2, a2));
          wasm_v128_store(hOutO + t, wasm_f32x4_add(wasm_v128_load(hInO + t), s));
        }
        for (; t < N; t++) {
          float s = wL1B[o]
            + wL1[o * C + 0] * leaky_fwd(z0[t])
            + wL1[o * C + 1] * leaky_fwd(z1[t])
            + wL1[o * C + 2] * leaky_fwd(z2[t]);
          hOutO[t] = hInO[t] + s;
        }
      }
    }
  }

  // 3. Head 16-tap causal conv + headBias + headScale (fixed/learned > 0)
  const int headOff = off; // 1821
  const float* wHead = W + headOff; // [in=3][tap=0..15], oldest tap first (shift = 15 - k)
  const float headBias = W[headOff + C * HEAD_TAPS];      // 1869
  const float headScale = W[headOff + C * HEAD_TAPS + 1]; // 1870

  for (int t = 0; t < N; t++) tr->yPred[t] = headBias;
  for (int c = 0; c < C; c++) {
    const float* hsc = tr->headSum + c * N;
    const float* whc = wHead + c * HEAD_TAPS;
    for (int k = 0; k < HEAD_TAPS; k++) {
      const float wk = whc[k];
      const int shift = HEAD_TAPS - 1 - k;
      const v128_t wv = wasm_f32x4_splat(wk);
      int tt = shift;
      for (; tt + 4 <= N; tt += 4) {
        v128_t cur = wasm_v128_load(tr->yPred + tt);
        v128_t src = wasm_v128_load(hsc + (tt - shift));
        wasm_v128_store(tr->yPred + tt, wasm_f32x4_add(cur, wasm_f32x4_mul(wv, src)));
      }
      for (; tt < N; tt++) tr->yPred[tt] += wk * hsc[tt - shift];
    }
  }
  {
    const v128_t sv = wasm_f32x4_splat(headScale);
    int t = 0;
    for (; t + 4 <= N; t += 4) {
      wasm_v128_store(tr->yPred + t, wasm_f32x4_mul(sv, wasm_v128_load(tr->yPred + t)));
    }
    for (; t < N; t++) tr->yPred[t] *= headScale;
  }

  // 4. Loss: 0.5 * ESR + 0.5 * PreEmphasis-ESR (alpha = 0.85) on [warmStart..N)
  const int wStart = warmStart < 1 ? 1 : (warmStart >= N - 16 ? N - 16 : warmStart);
  const float preA = 0.85f;
  float tgtPow = 1e-8f;
  float errPow = 0.0f;
  float preTgtPow = 1e-8f;
  for (int t = wStart; t < N; t++) {
    float yt = target[t];
    float d = tr->yPred[t] - yt;
    tgtPow += yt * yt;
    errPow += d * d;
    float pTgt = yt - preA * target[t - 1];
    preTgtPow += pTgt * pTgt;
  }
  const float invTgt = 1.0f / tgtPow;
  const float invPreTgt = 1.0f / preTgtPow;
  zero_buf(tr->dY, N);
  for (int t = wStart; t < N; t++) {
    float e0 = tr->yPred[t] - target[t];
    float ePrev = tr->yPred[t - 1] - target[t - 1];
    float pe = e0 - preA * ePrev;
    tr->dY[t] += (e0 * invTgt) + (pe * invPreTgt);
    tr->dY[t - 1] += (-preA * pe * invPreTgt);
  }
  const float esr = errPow * invTgt;

  // 5. Backward through Head
  zero_buf(tr->dHeadSum, C * N);
  float gHeadBias = 0.0f;
  // Scale dY by headScale (keep headScale fixed to canonical 0.02 or positive value; gradient on head absorbs scale cleanly!)
  for (int t = 0; t < N; t++) {
    float dy = tr->dY[t] * headScale;
    tr->dY[t] = dy;
    gHeadBias += dy;
  }
  G[headOff + C * HEAD_TAPS] = gHeadBias;
  G[headOff + C * HEAD_TAPS + 1] = 0.0f; // keep head_scale constant & positive!

  for (int c = 0; c < C; c++) {
    const float* hsc = tr->headSum + c * N;
    float* dhsc = tr->dHeadSum + c * N;
    const float* whc = wHead + c * HEAD_TAPS;
    float* gwhc = G + headOff + c * HEAD_TAPS;
    for (int k = 0; k < HEAD_TAPS; k++) {
      const float wk = whc[k];
      const int shift = HEAD_TAPS - 1 - k;
      const v128_t wv = wasm_f32x4_splat(wk);
      v128_t gacc = wasm_f32x4_splat(0.0f);
      int tt = shift;
      for (; tt + 4 <= N; tt += 4) {
        v128_t dy = wasm_v128_load(tr->dY + tt);
        v128_t hs = wasm_v128_load(hsc + (tt - shift));
        gacc = wasm_f32x4_add(gacc, wasm_f32x4_mul(dy, hs));
        v128_t dhs = wasm_v128_load(dhsc + (tt - shift));
        wasm_v128_store(dhsc + (tt - shift), wasm_f32x4_add(dhs, wasm_f32x4_mul(wv, dy)));
      }
      float gsum = hsum_v4(gacc);
      for (; tt < N; tt++) {
        float dy = tr->dY[tt];
        gsum += dy * hsc[tt - shift];
        dhsc[tt - shift] += wk * dy;
      }
      gwhc[k] = gsum;
    }
  }

  // 6. Backward through 23 WaveNet layers
  zero_buf(tr->dH_cur, C * N);
  for (int li = NUM_LAYERS - 1; li >= 0; li--) {
    const int K = KERNELS[li];
    const int D = DILATIONS[li];
    const int base = layer_base(li);
    const float* wConv = W + base;
    const float* wMix  = wConv + C * C * K + C;
    const float* wL1   = wMix + C;
    float* gConv = G + base;
    float* gCB   = gConv + C * C * K;
    float* gMix  = gCB + C;
    float* gL1   = gMix + C;
    float* gL1B  = gL1 + C * C;

    const float* hIn = tr->H + li * C * N;
    const float* zCur = tr->Z + li * C * N;

    // dA starts from dHeadSum
    for (int i = 0; i < C * N; i++) tr->dA[i] = tr->dHeadSum[i];

    // If li < NUM_LAYERS - 1, residual added: hNext = hIn + l1Bias + l1 * act
    if (li + 1 < NUM_LAYERS) {
      // dH_prev starts with residual skip dH_cur
      for (int i = 0; i < C * N; i++) tr->dH_prev[i] = tr->dH_cur[i];
      for (int o = 0; o < C; o++) {
        const float* dho = tr->dH_cur + o * N;
        v128_t gb = wasm_f32x4_splat(0.0f);
        int t = 0;
        for (; t + 4 <= N; t += 4) gb = wasm_f32x4_add(gb, wasm_v128_load(dho + t));
        float gbSum = hsum_v4(gb);
        for (; t < N; t++) gbSum += dho[t];
        gL1B[o] = gbSum;

        for (int i = 0; i < C; i++) {
          const float woi = wL1[o * C + i];
          const v128_t wv = wasm_f32x4_splat(woi);
          const float* zi = zCur + i * N;
          float* dai = tr->dA + i * N;
          v128_t gw = wasm_f32x4_splat(0.0f);
          t = 0;
          for (; t + 4 <= N; t += 4) {
            v128_t dh = wasm_v128_load(dho + t);
            v128_t act = leaky_fwd_v4(wasm_v128_load(zi + t));
            gw = wasm_f32x4_add(gw, wasm_f32x4_mul(dh, act));
            wasm_v128_store(dai + t, wasm_f32x4_add(wasm_v128_load(dai + t), wasm_f32x4_mul(wv, dh)));
          }
          float gwSum = hsum_v4(gw);
          for (; t < N; t++) {
            float dh = dho[t];
            gwSum += dh * leaky_fwd(zi[t]);
            dai[t] += woi * dh;
          }
          gL1[o * C + i] = gwSum;
        }
      }
    } else {
      zero_buf(tr->dH_prev, C * N);
    }

    // Backprop through LeakyReLU -> dZ, plus gCB & gMix
    for (int o = 0; o < C; o++) {
      const float* zo = zCur + o * N;
      const float* dao = tr->dA + o * N;
      float* dzo = tr->dZ + o * N;
      v128_t gcb = wasm_f32x4_splat(0.0f);
      v128_t gmx = wasm_f32x4_splat(0.0f);
      int t = 0;
      for (; t + 4 <= N; t += 4) {
        v128_t dz = wasm_f32x4_mul(wasm_v128_load(dao + t), leaky_bwd_v4(wasm_v128_load(zo + t)));
        wasm_v128_store(dzo + t, dz);
        gcb = wasm_f32x4_add(gcb, dz);
        gmx = wasm_f32x4_add(gmx, wasm_f32x4_mul(dz, wasm_v128_load(x + t)));
      }
      float cbS = hsum_v4(gcb), mxS = hsum_v4(gmx);
      for (; t < N; t++) {
        float dz = dao[t] * leaky_bwd(zo[t]);
        dzo[t] = dz;
        cbS += dz;
        mxS += dz * x[t];
      }
      gCB[o] = cbS;
      gMix[o] = mxS;
    }

    // Backprop through dilated conv -> gConv & dH_prev
    for (int o = 0; o < C; o++) {
      const float* dzo = tr->dZ + o * N;
      for (int i = 0; i < C; i++) {
        const float* hi = hIn + i * N;
        float* dhi = tr->dH_prev + i * N;
        const float* woi = wConv + (o * C + i) * K;
        float* gwoi = gConv + (o * C + i) * K;
        for (int k = 0; k < K; k++) {
          const float wk = woi[k];
          const int shift = (K - 1 - k) * D;
          if (shift >= N) continue;
          const v128_t wv = wasm_f32x4_splat(wk);
          v128_t gw = wasm_f32x4_splat(0.0f);
          int tt = shift;
          for (; tt + 4 <= N; tt += 4) {
            v128_t dz = wasm_v128_load(dzo + tt);
            v128_t hs = wasm_v128_load(hi + (tt - shift));
            gw = wasm_f32x4_add(gw, wasm_f32x4_mul(dz, hs));
            v128_t dh = wasm_v128_load(dhi + (tt - shift));
            wasm_v128_store(dhi + (tt - shift), wasm_f32x4_add(dh, wasm_f32x4_mul(wv, dz)));
          }
          float gwSum = hsum_v4(gw);
          for (; tt < N; tt++) {
            float dz = dzo[tt];
            gwSum += dz * hi[tt - shift];
            dhi[tt - shift] += wk * dz;
          }
          gwoi[k] = gwSum;
        }
      }
    }

    // Swap dH_cur <-> dH_prev for next lower layer
    float* tmp = tr->dH_cur;
    tr->dH_cur = tr->dH_prev;
    tr->dH_prev = tmp;
  }

  // 7. Backward through rechannel
  for (int c = 0; c < C; c++) {
    const float* dhc = tr->dH_cur + c * N;
    v128_t g = wasm_f32x4_splat(0.0f);
    int t = 0;
    for (; t + 4 <= N; t += 4) g = wasm_f32x4_add(g, wasm_f32x4_mul(wasm_v128_load(dhc + t), wasm_v128_load(x + t)));
    float gs = hsum_v4(g);
    for (; t < N; t++) gs += dhc[t] * x[t];
    G[c] = gs;
  }

  // 8. Global gradient norm clipping (maxNorm = 5.0) + Adam update
  float gNorm2 = 0.0f;
  for (int i = 0; i < TOTAL_WEIGHTS; i++) {
    float g = G[i];
    if (g != g || g > 1e12f || g < -1e12f) { G[i] = 0.0f; continue; }
    gNorm2 += g * g;
  }
  const float maxNorm = 5.0f;
  float gScale = 1.0f;
  if (gNorm2 > maxNorm * maxNorm) {
    gScale = maxNorm / my_sqrtf(gNorm2);
  }

  tr->step += 1;
  // Bias correction powers via simple loop (step <= 2000)
  float b1t = 1.0f, b2t = 1.0f;
  for (int s = 0; s < tr->step; s++) { b1t *= beta1; b2t *= beta2; }
  const float invB1 = 1.0f / (1.0f - b1t);
  const float invB2 = 1.0f / (1.0f - b2t);

  for (int i = 0; i < TOTAL_WEIGHTS - 1; i++) { // keep headScale [1870] fixed positive
    float g = G[i] * gScale;
    float m = beta1 * tr->adamM[i] + (1.0f - beta1) * g;
    float v = beta2 * tr->adamV[i] + (1.0f - beta2) * (g * g);
    tr->adamM[i] = m;
    tr->adamV[i] = v;
    float mHat = m * invB1;
    float vHat = v * invB2;
    W[i] -= lr * mHat / (my_sqrtf(vHat) + eps);
  }

  return esr;
}
