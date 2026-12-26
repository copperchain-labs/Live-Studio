"""Goaltoday Custom Firmware 0.8.4 FX Lab (MXE1 service 6) discovery, package inspection & USB installer."""
from __future__ import annotations

import json
import math
import os
import struct
import time

from .protocol import crc32_bytes

FXLAB_SERVICE = 6
FXLAB_PROFILE_MAGIC = 0x52333238   # reply.a on 6/9
FXLAB_TARGET_COUNT = 124           # reply.b on 6/9
FXLAB_CATALOG_MAGIC = 0x31435846   # "FXC1"
FXLAB_LAST_SAVE_MAGIC = 0x33505846 # "FXP3"
FXLAB_PKG_MAGIC = 0x314C5846       # "FXL1"
FXLAB_MAX_BYTES = 57344


def load_fxlab_targets(data_dir: str) -> list[dict]:
    fp = os.path.join(data_dir, "fxlab-targets.json")
    if not os.path.isfile(fp):
        return []
    with open(fp, "r", encoding="utf-8") as f:
        items = json.load(f)
    if not isinstance(items, list):
        return []
    return [
        {
            "key": int(t["key"]),
            "family": int(t["family"]),
            "ordinal": int(t["ordinal"]),
            "capacity": int(t["capacity"]),
        }
        for t in items
    ]


def fx_wire_id(key: int, revision: int) -> int:
    """Compute exact 0xEBxxxxxx wire ID for an installed FX Lab effect (Protocol 1.4.0 Ch. 9)."""
    k = int(key)
    rev = int(revision) & 0xFFFFFFFF
    if not (1 <= k <= FXLAB_TARGET_COUNT):
        raise ValueError(f"FX Lab key fuera de rango (1..{FXLAB_TARGET_COUNT}): {k}")
    mixed = (rev ^ (rev >> 24) ^ ((k * 0x9E3779B9) & 0xFFFFFFFF)) & 0xFFFFFF
    return 0xEB000000 | mixed


def _read_ascii_nul(buf: bytes) -> str:
    end = buf.find(0)
    if end <= 0:
        raise ValueError("Etiqueta FX Lab vacía o sin terminador NUL.")
    seg = buf[:end]
    if not all(32 <= b <= 126 for b in seg):
        raise ValueError("Etiqueta FX Lab con caracteres fuera de ASCII imprimible.")
    return seg.decode("ascii")


def inspect_fxlab_package(raw: bytes) -> dict:
    """Validate .fxlab binary envelope and compute required destination capacity (matches fxlab.mjs)."""
    n = len(raw)
    if n < 1080 or n > FXLAB_MAX_BYTES:
        raise ValueError(f"Tamaño de paquete .fxlab fuera de rango ({n}B; permitido 1080..{FXLAB_MAX_BYTES}B).")
    magic, decl_len, _, fmt, _, total_m16, hdr_bytes, body_len = struct.unpack_from("<8I", raw, 0)
    if magic != FXLAB_PKG_MAGIC:
        raise ValueError("El archivo no tiene cabecera FXL1 de FX Lab.")
    if decl_len != n or fmt not in (36, 0x10024) or total_m16 != n - 16 or hdr_bytes != 1024 or body_len != n - 1040:
        raise ValueError("Estructura interna del paquete .fxlab inválida.")
    if body_len > 53248 or (body_len % 4) != 0 or (fmt != 36 and body_len < 44):
        raise ValueError("Tamaño de código DSP del paquete .fxlab inválido.")
    end = 1024 if fmt == 36 else 1020
    label_off = struct.unpack_from("<I", raw, 72)[0]
    if not (76 <= label_off < end):
        raise ValueError("Offset de nombre en cabecera .fxlab inválido.")
    name = _read_ascii_nul(raw[16 + label_off : 16 + min(label_off + 32, end)])
    used = end
    while used > 0 and raw[15 + used] == 0:
        used -= 1
    required = min(n, 24 + min(end, (used + 4) & ~3) + body_len)
    revision = crc32_bytes(raw)
    return {
        "valid": True,
        "name": name,
        "length": n,
        "revision": revision,
        "revisionHex": f"0x{revision:08X}",
        "required": required,
        "format": fmt,
    }


def probe_and_read_fxlab(midi, targets: list[dict], timeout: float = 0.25) -> dict | None:
    """Read-only FX Lab discovery (6/9 + 6/8). Returns None if firmware does not support FX Lab."""
    if len(targets) != FXLAB_TARGET_COUNT:
        return None
    try:
        st, _, a0, a1, p = midi.mxe_request(FXLAB_SERVICE, 9, timeout=timeout)
    except Exception:
        return None
    if st != 0 or a0 != FXLAB_PROFILE_MAGIC or a1 != FXLAB_TARGET_COUNT or len(p) != 0:
        return None

    def _get_page(key: int = 0, page: int = 0, expected_rev: int = 0) -> tuple[int, bytes]:
        rst, rrev, ra, rb, rp = midi.mxe_request(
            FXLAB_SERVICE, 8, revision=expected_rev, arg0=key, arg1=page, timeout=1.0
        )
        if rst != 0 or ra != key or rb != page or len(rp) != 96:
            raise IOError(f"FX Lab 6/8 falló (key={key}, page={page}, st={rst}).")
        mg, ver, _, rkey = struct.unpack_from("<4I", rp, 0)
        if mg != FXLAB_CATALOG_MAGIC or ver != 1 or rkey != key:
            raise ValueError(f"Descriptor FX Lab 6/8 inválido (key={key}, page={page}).")
        return rrev, rp

    try:
        _, summary = _get_page(0, 0, 0)
    except Exception:
        return {"supported": True, "ready": False, "generation": 0, "installed": [], "disabledKeys": [], "byId": {}, "bySlot": {}}

    kind, _, dest_cnt, flags, max_ctrls, page_len, state, gen = struct.unpack_from("<8I", summary, 8)
    if kind != 4 or dest_cnt != FXLAB_TARGET_COUNT or (flags & 31) != 31 or max_ctrls != 15 or page_len != 96:
        return None
    if state != 1:
        return {"supported": True, "ready": False, "generation": int(gen), "installed": [], "disabledKeys": [], "byId": {}, "bySlot": {}}

    installed_list: list[dict] = []
    disabled_keys: list[int] = []
    by_id: dict[int, dict] = {}
    by_slot: dict[tuple[int, int], dict | None] = {}

    for t in targets:
        k = t["key"]
        byte_idx = (k - 1) >> 3
        bit_mask = 1 << ((k - 1) & 7)
        is_inst = bool(summary[40 + byte_idx] & bit_mask)
        is_dis = bool(summary[56 + byte_idx] & bit_mask)
        if not is_inst and not is_dis:
            continue
        if is_inst and is_dis:
            raise ValueError(f"Bitmap FX Lab inconsistente en destino {k}.")
        rrev, hdr = _get_page(k, 0, 0)
        h_kind = struct.unpack_from("<I", hdr, 8)[0]
        h_fam, h_ord, h_rev, h_gen, h_cnt, h_page, h_pidx = struct.unpack_from("<7I", hdr, 16)
        if h_fam != t["family"] or h_ord != t["ordinal"] or h_page != 0 or h_pidx != 0xFFFFFFFF:
            raise ValueError(f"Cabecera FX Lab destino {k} no coincide con tabla de destinos.")
        slot_key = (h_fam, h_ord)
        if is_dis:
            if h_kind != 2:
                raise ValueError(f"Destino FX Lab {k} deshabilitado con kind inesperado ({h_kind}).")
            disabled_keys.append(k)
            by_slot[slot_key] = None
            continue
        if h_kind != 1 or rrev != h_rev or h_gen == 0 or h_cnt > 15:
            raise ValueError(f"Destino FX Lab instalado {k} inválido (kind={h_kind}, cnt={h_cnt}).")
        wid = fx_wire_id(k, h_rev)
        if wid in by_id:
            raise ValueError(f"Colisión de ID FX Lab 0x{wid:08X} en destino {k}.")
        fx_name = _read_ascii_nul(hdr[64:96])
        params: list[dict] = []
        for j in range(1, h_cnt + 1):
            _, ppage = _get_page(k, j, h_rev)
            if ppage[8:36] != hdr[8:36]:
                raise IOError("El catálogo FX Lab cambió durante la lectura.")
            p_idx = struct.unpack_from("<I", ppage, 40)[0]
            if p_idx != j - 1:
                raise ValueError(f"Índice de parámetro FX Lab inválido ({p_idx} != {j - 1}).")
            p_min, p_max, p_step, p_def = struct.unpack_from("<4f", ppage, 44)
            if not all(math.isfinite(x) for x in (p_min, p_max, p_step, p_def)) or p_step <= 0 or not (p_min <= p_def <= p_max):
                raise ValueError(f"Rango de parámetro FX Lab inválido en destino {k} param {j - 1}.")
            p_name = _read_ascii_nul(ppage[64:88])
            params.append(
                {
                    "slot": j - 1,
                    "name": p_name,
                    "min": round(float(p_min), 4),
                    "max": round(float(p_max), 4),
                    "step": round(float(p_step), 4),
                    "default": round(float(p_def), 4),
                    "kind": "Knob",
                    "unit": "",
                    "menus": [],
                }
            )
        info = {
            "id": wid,
            "idHex": f"0x{wid:08X}",
            "targetKey": k,
            "family": h_fam,
            "ordinal": h_ord,
            "revision": int(h_rev),
            "revisionHex": f"0x{h_rev:08X}",
            "generation": int(h_gen),
            "name": fx_name,
            "parameters": params,
            "capacity": t["capacity"],
        }
        installed_list.append(info)
        by_id[wid] = info
        by_slot[slot_key] = info

    # Re-read summary to ensure catalog did not mutate mid-scan
    _, summary2 = _get_page(0, 0, 0)
    if summary2 != summary:
        raise IOError("El catálogo FX Lab cambió durante la exploración; reintentá.")

    return {
        "supported": True,
        "ready": True,
        "generation": int(gen),
        "targetCount": FXLAB_TARGET_COUNT,
        "installed": installed_list,
        "disabledKeys": disabled_keys,
        "byId": by_id,
        "bySlot": by_slot,
    }


def install_fxlab_package(
    midi,
    raw: bytes,
    target_key: int,
    targets: list[dict],
    max_chunk: int = 1024,
) -> dict:
    """Install a verified .fxlab package to logical destination K (1..124) via MXE1 service 6."""
    pkg = inspect_fxlab_package(raw)
    k = int(target_key)
    target = next((t for t in targets if t["key"] == k), None)
    if target is None:
        raise ValueError(f"Destino FX Lab inválido: {k} (debe ser 1..{FXLAB_TARGET_COUNT}).")
    if pkg["required"] > target["capacity"]:
        raise ValueError(
            f"El paquete '{pkg['name']}' requiere {pkg['required']} B y el destino #{k} solo admite {target['capacity']} B."
        )

    # 1. Verify FX Lab profile & ensure no active staging conflict
    st9, _, a9, b9, p9 = midi.mxe_request(FXLAB_SERVICE, 9, timeout=1.0)
    if st9 != 0 or a9 != FXLAB_PROFILE_MAGIC or b9 != FXLAB_TARGET_COUNT or len(p9) != 0:
        raise RuntimeError("Este firmware no soporta FX Lab (requiere Goaltoday Mod v0.8.4+).")

    st0, _, _, staged_len, _ = midi.mxe_request(FXLAB_SERVICE, 0, timeout=1.0)
    if st0 != 0:
        raise IOError(f"FX Lab 6/0 rechazado (status={st0}).")
    if staged_len > 0:
        raise RuntimeError("Hay otro paquete FX Lab en staging en la GP-200. Esperá a que termine o reiniciá la pedalera.")

    st7, _, _, _, p7 = midi.mxe_request(FXLAB_SERVICE, 7, timeout=1.0)
    if st7 != 0 or len(p7) < 4 or struct.unpack_from("<I", p7, 0)[0] != FXLAB_LAST_SAVE_MAGIC:
        raise IOError(f"FX Lab 6/7 no disponible (status={st7}).")

    crc = pkg["revision"]
    n = pkg["length"]
    chunk_sz = 1024 if max_chunk >= 1024 else 128

    # 2. Begin staging (6/1)
    st1, _, a1, token, _ = midi.mxe_request(FXLAB_SERVICE, 1, revision=crc, arg0=n, arg1=0, timeout=3.0)
    if st1 != 0 or a1 != n or token == 0:
        raise IOError(f"FX Lab BEGIN (6/1) rechazado (status={st1}).")

    # 3. Stream raw unmodified chunks (6/2)
    try:
        off = 0
        while off < n:
            part = raw[off : off + chunk_sz]
            st2, _, next_off, tok2, _ = midi.mxe_request(
                FXLAB_SERVICE, 2, revision=crc, arg0=off, arg1=token, payload=part, timeout=3.0
            )
            if st2 != 0 or next_off != off + len(part) or tok2 != token:
                raise IOError(f"FX Lab WRITE (6/2) rechazado en offset {off} (status={st2}).")
            off = next_off

        # 4. Validate staging (6/3)
        st3, r3, a3, b3, _ = midi.mxe_request(FXLAB_SERVICE, 3, revision=crc, arg0=0, arg1=token, timeout=5.0)
        if st3 != 0 or r3 != crc or a3 != n or b3 != 0:
            raise IOError(f"FX Lab VALIDATE (6/3) rechazado por la GP-200 (status={st3}).")
    except Exception:
        try:
            midi.mxe_request(FXLAB_SERVICE, 4, timeout=1.0)
        except Exception:
            pass
        raise

    # Confirm staging via 6/0
    st0c, r0c, _, b0c, _ = midi.mxe_request(FXLAB_SERVICE, 0, timeout=1.5)
    if st0c != 0 or r0c != crc or b0c != n:
        raise IOError(f"FX Lab confirmación staging (6/0) no coincide (st={st0c}, len={b0c}).")

    # 5. Persistent save ONCE (6/6, up to 15s timeout — NEVER auto-retry!)
    st6, r6, a6, new_gen, _ = midi.mxe_request(FXLAB_SERVICE, 6, revision=crc, arg0=k, arg1=0, timeout=15.0)
    if st6 != 0 or r6 != crc or a6 != n or new_gen == 0:
        raise IOError(f"FX Lab SAVE (6/6) falló (status={st6}). Reconectá y verificá el destino antes de reintentar.")

    # 6. Verify last save (6/7), cleared staging (6/0), and installed descriptor (6/8)
    time.sleep(0.08)
    st7v, _, last_k, last_crc, _ = midi.mxe_request(FXLAB_SERVICE, 7, timeout=2.0)
    if st7v != 0 or last_k != k or last_crc != crc:
        raise IOError(f"Verificación FX Lab 6/7 no coincide (k={last_k}, crc=0x{last_crc:08X}).")

    st0v, _, _, staged_after, _ = midi.mxe_request(FXLAB_SERVICE, 0, timeout=2.0)
    if st0v != 0 or staged_after != 0:
        raise IOError(f"Staging FX Lab no quedó limpio tras guardar (len={staged_after}).")

    st8v, r8v, a8v, b8v, p8v = midi.mxe_request(FXLAB_SERVICE, 8, revision=crc, arg0=k, arg1=0, timeout=2.0)
    if st8v != 0 or r8v != crc or a8v != k or b8v != 0 or len(p8v) != 96:
        raise IOError(f"Verificación de catálogo FX Lab (6/8) falló (st={st8v}).")
    h_kind = struct.unpack_from("<I", p8v, 8)[0]
    h_fam, h_ord, h_rev, h_gen = struct.unpack_from("<4I", p8v, 16)
    if h_kind != 1 or h_fam != target["family"] or h_ord != target["ordinal"] or h_rev != crc or h_gen != new_gen:
        raise IOError("El descriptor instalado en Flash no coincide con el paquete FX Lab enviado.")

    return {
        "ok": True,
        "name": pkg["name"],
        "targetKey": k,
        "family": target["family"],
        "ordinal": target["ordinal"],
        "wireId": fx_wire_id(k, crc),
        "wireIdHex": f"0x{fx_wire_id(k, crc):08X}",
        "revision": crc,
        "generation": int(new_gen),
    }
