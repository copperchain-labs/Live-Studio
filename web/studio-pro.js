/* ============================================================================
 * Live Studio · Physical 1:1 Skin Editor + Visual Grid Model Picker (Vanilla JS)
 * 1. Dresses #inspectorCard as the real physical hardware (AMP Head, Speaker CAB,
 *    Graphic EQ with live SVG curve, or Boutique Stompbox) using PedalArt.resolveSpec()
 *    while mounting the real interactive #paramsGrid knobs directly on the faceplate.
 * 2. Visual Grid Model Picker (G / ⊞ Grilla) with realistic PedalArt SVGs,
 *    persistent ★ Favorites, and instant-apply keyboard navigation.
 * 3. Pedalboard Zoom Bar (85% / 100% / 120%).
 * ============================================================================ */
(() => {
  "use strict";

  const ZOOM_KEY = "ls_board_zoom_v1";
  const FAVS_KEY = "ls_model_favs_v1";
  const ZOOMS = [0.85, 1, 1.2];
  /* eslint-disable no-undef */
  const getAppState = () => (typeof state !== "undefined" ? state : window.state);
  const getAppApi = () => (typeof api === "function" ? api : window.api);
  const callRenderAll = () => (typeof renderAll === "function" ? renderAll() : window.renderAll?.());
  /* eslint-enable no-undef */

  function hexLuma(hex) {
    const m = String(hex || "").trim().match(/^#([0-9a-f]{3}|[0-9a-f]{6})$/i);
    if (!m) return 0;
    const s = m[1].length === 3 ? m[1].split("").map((c) => c + c).join("") : m[1];
    const r = parseInt(s.slice(0, 2), 16), g = parseInt(s.slice(2, 4), 16), b = parseInt(s.slice(4, 6), 16);
    return 0.299 * r + 0.587 * g + 0.114 * b;
  }

  function isLightHex(hex, botHex) {
    const lTop = hexLuma(hex);
    const lBot = botHex ? hexLuma(botHex) : lTop;
    return (lTop * 0.38 + lBot * 0.62) > 118;
  }

  const escHtml = (s) => String(s || "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");

  /* ---- 1. PEDALBOARD ZOOM BAR ---- */
  function applyZoom(z) {
    const val = ZOOMS.includes(z) ? z : 1;
    localStorage.setItem(ZOOM_KEY, String(val));
    document.documentElement.style.setProperty("--board-zoom", String(val));
    document.querySelectorAll(".pro-zoom-btn").forEach((b) => b.classList.toggle("active", Number(b.dataset.zoom) === val));
  }

  function mountZoomBar() {
    const hdrRight = document.querySelector(".chain-header .row-gap:last-child");
    if (!hdrRight || document.getElementById("proZoomBar")) return;
    const bar = document.createElement("div");
    bar.id = "proZoomBar";
    bar.className = "pro-zoom-bar";
    ZOOMS.forEach((z) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "pro-zoom-btn";
      btn.dataset.zoom = String(z);
      btn.textContent = `${Math.round(z * 100)}%`;
      btn.addEventListener("click", () => applyZoom(z));
      bar.appendChild(btn);
    });
    hdrRight.insertBefore(bar, hdrRight.firstChild);
    applyZoom(Number(localStorage.getItem(ZOOM_KEY) || 1));
  }

  /* ---- 2. FULL-SCALE 1:1 PHYSICAL HARDWARE SKIN INSPECTOR ---- */
  function getEqParams(ef) {
    const defs = Array.isArray(ef?.paramDefs) ? ef.paramDefs : [];
    const vals = Array.isArray(ef?.parameters) ? ef.parameters : [];
    return defs
      .map((d, i) => {
        const idx = d.slot != null ? d.slot : (d.index != null ? d.index : i);
        const min = Number(d.min ?? -12);
        const max = Number(d.max ?? 12);
        const val = Number(vals[idx] ?? d.default ?? 0);
        return { index: idx, name: d.name || d.label || `B${i + 1}`, min, max, step: Number(d.step || 1), value: val };
      })
      .filter((p) => p.max > p.min);
  }

  function buildEqCurveSvg(ef, accent) {
    const nums = getEqParams(ef);
    if (nums.length < 2) return "";
    const w = 560, h = 60;
    const pts = nums.map((p, i) => {
      const x = 16 + (i / (nums.length - 1)) * (w - 32);
      const norm = Math.max(0, Math.min(1, (p.value - p.min) / (p.max - p.min)));
      const y = h - 8 - norm * (h - 16);
      return [x, y];
    });
    const d = pts.map(([x, y], i) => {
      if (i === 0) return `M ${x.toFixed(1)} ${y.toFixed(1)}`;
      const [px, py] = pts[i - 1];
      const cx = ((px + x) / 2).toFixed(1);
      return `C ${cx} ${py.toFixed(1)}, ${cx} ${y.toFixed(1)}, ${x.toFixed(1)} ${y.toFixed(1)}`;
    }).join(" ");
    return `
      <div class="ls-eq-curve">
        <svg viewBox="0 0 ${w} ${h}" style="width:100%;height:54px;display:block;" aria-hidden="true">
          <line x1="10" y1="${h / 2}" x2="${w - 10}" y2="${h / 2}" stroke="rgba(255,255,255,0.14)" stroke-dasharray="4 4" stroke-width="1"/>
          <path d="${d}" fill="none" stroke="${accent}" stroke-width="3" stroke-linecap="round" style="filter:drop-shadow(0 0 8px ${accent})"/>
        </svg>
      </div>`;
  }

  function dressPhysicalInspector() {
    const card = document.getElementById("inspectorCard");
    const rackWrap = card?.querySelector(".knobs-rack-wrap");
    const paramsGrid = document.getElementById("paramsGrid");
    const pager = document.getElementById("knobsPager");
    const st = getAppState();
    const ef = st?.device?.preset?.effects?.[st?.selectedModule];
    if (!card || !rackWrap || !paramsGrid || !ef || !window.PedalArt?.resolveSpec) return;

    const skin = window.PedalArt.skinColor(ef, "realistic") || "#d99b43";
    const spec = window.PedalArt.resolveSpec(ef) || { kind: "stomp" };
    const kind = spec.kind || "stomp";
    const accent = spec.accent || spec.badgeCol || skin;
    const title = ef.algorithmName || ef.familyName || "Bloque";
    const badge = (spec.badge || spec.badgeTxt || title).trim();
    const gi = window.GearInfo?.lookup ? window.GearInfo.lookup(ef) : null;
    const specReal = spec.realModel ? String(spec.realModel).trim() : "";
    const rawEm = gi?.emulates && !gi.emulates.startsWith(`${ef.familyName} · `) ? gi.emulates.replace(/\s*\([^)]*\)\s*/g, "").trim() : "";
    const realLabel = specReal || (rawEm ? rawEm.split(" / ")[0] : badge) || title;

    card.classList.add("ls-pro-active");
    if (!document.body.classList.contains("light-mode")) {
      card.style.background = ef.enabled
        ? `radial-gradient(66% 80% at 50% 54%, color-mix(in srgb, ${skin} 25%, transparent) 0%, color-mix(in srgb, ${skin} 8%, rgb(10 10 14 / 0.65)) 56%, rgb(10 10 14 / 0.82) 100%)`
        : "radial-gradient(60% 70% at 50% 54%, rgb(255 255 255 / 0.03), rgb(10 10 14 / 0.82))";
    } else {
      card.style.background = "";
    }

    // Keep #paramsGrid and #knobsPager detached safely while rebuilding chassis shell
    paramsGrid.classList.remove("ls-hide-params");
    const existing = rackWrap.querySelector(".ls-pro-chassis");
    if (existing) {
      rackWrap.appendChild(paramsGrid);
      if (pager) rackWrap.insertBefore(pager, paramsGrid);
      existing.remove();
    }

    const chassis = document.createElement("div");
    chassis.className = `ls-pro-chassis kind-${kind}${ef.enabled ? "" : " is-off"}`;
    chassis.style.setProperty("--skin-accent", accent);
    chassis.style.setProperty("--skin-glow", ef.enabled ? `color-mix(in srgb, ${skin} 34%, transparent)` : "transparent");

    const triggerToggle = () => document.getElementById("inspBypassBtn")?.click();
    const triggerModel = () => openGridModelPicker();

    if (kind === "amp") {
      chassis.style.setProperty("--skin-top", spec.tolexTop || skin);
      chassis.style.setProperty("--skin-bot", spec.tolexBot || "#14100c");
      chassis.style.setProperty("--skin-border", `color-mix(in srgb, ${spec.tolexTop || skin} 70%, #ffffff)`);
      chassis.style.setProperty("--skin-grille", spec.grille || "#2b1d12");
      chassis.style.setProperty("--skin-panel-top", spec.panelTop || "#d8d4cc");
      chassis.style.setProperty("--skin-panel-bot", spec.panelBot || "#9b9589");
      chassis.innerHTML = `
        <div class="ls-pro-handle" aria-hidden="true"></div>
        <div class="ls-pro-grille">
          <span class="ls-pro-chip" style="justify-self:start;border:1px solid ${accent};color:${accent};">${escHtml(spec.cornerTag || ef.familyName)}</span>
          <button type="button" class="ls-pro-plate" data-pro-model>${escHtml(realLabel)} <span style="font-size:13px;opacity:.6">▾</span></button>
          <span class="ls-pro-chip" style="justify-self:end;">${escHtml(title)}</span>
        </div>
        <div class="ls-pro-faceplate ${isLightHex(spec.panelTop || "#d8d4cc", spec.panelBot || "#9b9589") ? "ls-light-ink" : ""}">
          <button type="button" class="ls-pro-jewel" data-pro-toggle title="Click para Activar / Bypass">
            <span class="ls-pro-jewel-ring ${ef.enabled ? "on" : ""}"><span class="ls-pro-jewel-core"></span></span>
            <span class="ls-pro-chip" style="font-size:10px;padding:2px 8px;">${ef.enabled ? "ON" : "OFF"}</span>
          </button>
        </div>
        <div class="ls-pro-feet" aria-hidden="true"><span></span><span></span></div>
      `;
      chassis.querySelector(".ls-pro-faceplate").appendChild(paramsGrid);
    } else if (kind === "cab") {
      const cones = spec.cones || (spec.cfg === "1x12" ? 1 : spec.cfg === "2x12" ? 2 : 4);
      const cfgTxt = spec.cfgTxt || (cones === 1 ? "1×12" : cones === 2 ? "2×12" : "4×12");
      chassis.style.setProperty("--skin-top", spec.tolexTop || spec.cab || "#2b2f3a");
      chassis.style.setProperty("--skin-bot", spec.tolexBot || "#0e1015");
      chassis.style.setProperty("--skin-cloth", spec.cloth || "#1a1c22");
      chassis.style.setProperty("--skin-piping", spec.piping || "#cbd5e1");
      const coneHtml = Array.from({ length: cones }, () =>
        `<div class="ls-cab-cone"><div class="ls-cab-cone-mid"><div class="ls-cab-cone-cap ${spec.silverCap ? "silver" : ""}"></div></div></div>`
      ).join("");
      const cabSubHtml = realLabel.toLowerCase() !== title.toLowerCase()
        ? `<div class="ls-cab-sub">${escHtml(title)}</div>`
        : "";
      chassis.innerHTML = `
        <div class="ls-cab-cloth">
          <div class="ls-pro-top-bar">
            <span class="ls-pro-chip" style="border:1px solid ${accent};color:${accent};">CAB · ${escHtml(cfgTxt)}</span>
            <button type="button" class="ls-pro-plate" style="font-size:17px;padding:6px 22px;" data-pro-model>${escHtml(realLabel)} <span style="font-size:12px;opacity:.6">▾</span></button>
            <button type="button" class="ls-pro-chip" data-pro-toggle style="cursor:pointer;border:1px solid rgba(255,255,255,0.25);">${ef.enabled ? "● ACTIVA" : "○ BYPASS"}</button>
          </div>
          ${cabSubHtml}
          <div class="ls-cab-cones c${cones}">${coneHtml}</div>
        </div>
        <div class="ls-cab-controls"></div>
      `;
      chassis.querySelector(".ls-cab-controls").appendChild(paramsGrid);
    } else if (kind === "eq") {
      const topEq = spec.top || "#cbd5e1";
      const botEq = spec.bot || "#475569";
      if (isLightHex(topEq, botEq)) chassis.classList.add("ls-light-ink");
      chassis.style.setProperty("--skin-top", topEq);
      chassis.style.setProperty("--skin-bot", botEq);
      chassis.style.setProperty("--skin-border", `color-mix(in srgb, ${topEq} 75%, #ffffff)`);
      const eqParams = getEqParams(ef);
      chassis.innerHTML = `
        <div class="ls-pro-top-bar">
          <span class="ls-pro-chip">${escHtml(ef.familyName)}</span>
          <button type="button" class="ls-pro-led ${ef.enabled ? "on" : ""}" data-pro-toggle title="Activar / Bypass"></button>
          <span class="ls-pro-chip">${escHtml(title)}</span>
        </div>
        ${buildEqCurveSvg(ef, accent)}
        <div class="ls-eq-bay"></div>
        <button type="button" class="ls-pro-stomp-plate" data-pro-model>${escHtml(realLabel)} <span style="font-size:13px;opacity:.6">▾</span></button>
        <button type="button" class="ls-pro-footswitch" data-pro-toggle>
          <span class="fs-bar"></span><span class="fs-bar"></span>
          <span class="fs-txt">${ef.enabled ? "● ACTIVO" : "○ BYPASS"}</span>
        </button>
      `;
      const bay = chassis.querySelector(".ls-eq-bay");
      if (eqParams.length >= 2) {
        const row = document.createElement("div");
        row.className = "ls-eq-faders-row";
        eqParams.forEach((p, pi) => {
          const col = document.createElement("label");
          col.className = "ls-eq-fader-col";
          const valSpan = document.createElement("span");
          valSpan.className = "ls-eq-fader-val";
          valSpan.style.color = accent;
          valSpan.textContent = String(Math.round(p.value));
          const inp = document.createElement("input");
          inp.type = "range";
          inp.className = "ls-eq-fader";
          inp.min = String(p.min);
          inp.max = String(p.max);
          inp.step = String(p.step || 1);
          inp.value = String(p.value);
          inp.style.accentColor = accent;
          let timer = null;
          inp.addEventListener("input", () => {
            const v = Number(inp.value);
            if (Array.isArray(ef.parameters)) ef.parameters[p.index] = v;
            valSpan.textContent = String(Math.round(v));
            const curveWrap = chassis.querySelector(".ls-eq-curve");
            if (curveWrap) curveWrap.outerHTML = buildEqCurveSvg(ef, accent);
            clearTimeout(timer);
            timer = setTimeout(() => {
              void getAppApi()("/api/effect/param", {
                method: "POST",
                body: { module: st.selectedModule, slot: p.index, value: v },
              }).then(() => {
                if (typeof window.GP200PC?.markDirty === "function") window.GP200PC.markDirty(true);
              }).catch(() => {});
            }, 45);
          });
          const lbl = document.createElement("span");
          lbl.className = "ls-eq-fader-lbl";
          lbl.textContent = p.name || p.label || `B${pi + 1}`;
          col.append(valSpan, inp, lbl);
          row.appendChild(col);
        });
        bay.appendChild(row);
        paramsGrid.classList.add("ls-hide-params");
        rackWrap.appendChild(paramsGrid);
      } else {
        paramsGrid.classList.remove("ls-hide-params");
        bay.appendChild(paramsGrid);
      }
    } else {
      const topCol = spec.top || skin;
      const botCol = spec.bot || "#0c0e14";
      chassis.style.setProperty("--skin-top", topCol);
      chassis.style.setProperty("--skin-bot", botCol);
      chassis.style.setProperty("--skin-border", `color-mix(in srgb, ${topCol} 82%, #ffffff)`);
      const lightBody = isLightHex(topCol, botCol);
      if (lightBody) chassis.classList.add("ls-light-ink");
      chassis.innerHTML = `
        <div class="ls-pro-top-bar">
          <span class="ls-pro-chip">${escHtml(spec.cornerTag || ef.familyName)}</span>
          <button type="button" class="ls-pro-led ${ef.enabled ? "on" : ""}" data-pro-toggle title="Activar / Bypass"></button>
          <span class="ls-pro-chip">${escHtml(title)}</span>
        </div>
        ${spec.oled ? `<div class="ls-pro-oled">${escHtml(realLabel.toUpperCase())} · ${ef.enabled ? "ACTIVE" : "BYPASS"}</div>` : ""}
        <div class="ls-stomp-knobs ${lightBody ? "ls-light-ink" : ""}" style="width:100%;"></div>
        <button type="button" class="ls-pro-stomp-plate" data-pro-model>${escHtml(realLabel)} <span style="font-size:13px;opacity:.6">▾</span></button>
        <button type="button" class="ls-pro-footswitch" data-pro-toggle>
          <span class="fs-bar"></span><span class="fs-bar"></span>
          <span class="fs-txt">${ef.enabled ? "● ACTIVO" : "○ BYPASS"}</span>
        </button>
      `;
      chassis.querySelector(".ls-stomp-knobs").appendChild(paramsGrid);
    }

    chassis.querySelectorAll("[data-pro-toggle]").forEach((el) => el.addEventListener("click", triggerToggle));
    chassis.querySelectorAll("[data-pro-model]").forEach((el) => el.addEventListener("click", triggerModel));
    rackWrap.appendChild(chassis);
  }

  function hookInspector() {
    const orig = window.renderInspector;
    if (typeof orig === "function" && !orig.__lsProHooked) {
      const wrapped = function (...args) {
        const res = orig.apply(this, args);
        try { dressPhysicalInspector(); } catch (_) {}
        return res;
      };
      wrapped.__lsProHooked = true;
      window.renderInspector = wrapped;
    }
    const grid = document.getElementById("paramsGrid");
    if (grid && !grid.__lsObserved) {
      grid.__lsObserved = true;
      let t = null;
      new MutationObserver(() => {
        clearTimeout(t);
        t = setTimeout(() => { try { dressPhysicalInspector(); } catch (_) {} }, 25);
      }).observe(grid, { childList: true });
    }
  }

  /* ---- 3. VISUAL GRID MODEL PICKER WITH REALISTIC SKINS, ★ FAVS & INSTANT APPLY ---- */
  let mpState = null;
  function loadFavs() { try { return JSON.parse(localStorage.getItem(FAVS_KEY) || "[]"); } catch { return []; } }
  function saveFavs(arr) { localStorage.setItem(FAVS_KEY, JSON.stringify(arr)); }

  function mountGridPickerBtn() {
    const titleBox = document.querySelector(".inspector-title");
    if (!titleBox || document.getElementById("btnOpenGridPicker")) return;
    const btn = document.createElement("button");
    btn.type = "button";
    btn.id = "btnOpenGridPicker";
    btn.className = "btn btn-ghost btn-sm";
    btn.style.marginLeft = "8px";
    btn.title = "Selector visual de modelos en grilla (tecla G)";
    btn.textContent = "⊞ Grilla";
    btn.addEventListener("click", (e) => { e.stopPropagation(); openGridModelPicker(); });
    titleBox.appendChild(btn);
  }

  function ensureModal() {
    let el = document.getElementById("proModelGridModal");
    if (el) return el;
    el = document.createElement("div");
    el.id = "proModelGridModal";
    el.className = "pro-mp-backdrop hidden";
    el.innerHTML = `
      <div class="pro-mp-dialog" role="dialog" aria-modal="true" aria-label="Selector visual de modelos">
        <div class="pro-mp-head">
          <div>
            <div class="pro-mp-eyebrow" id="proMpFamily">MODELOS</div>
            <h3>Elegí un modelo · Aplicación inmediata en tu GP-200</h3>
          </div>
          <div class="pro-mp-head-right">
            <button type="button" class="btn btn-ghost btn-sm" id="proMpFavFilter">★ Favoritos</button>
            <input type="search" id="proMpSearch" class="pro-mp-search" placeholder="Buscar modelo (Marshall, TS-9, Delay)...">
            <button type="button" class="btn btn-ghost btn-sm" id="proMpRevert">Revertir</button>
            <button type="button" class="btn btn-primary btn-sm" id="proMpClose">Cerrar (Esc)</button>
          </div>
        </div>
        <div class="pro-mp-grid" id="proMpGrid"></div>
      </div>
    `;
    document.body.appendChild(el);
    el.addEventListener("click", (e) => { if (e.target === el) closeGridModelPicker(false); });
    el.querySelector("#proMpClose").addEventListener("click", () => closeGridModelPicker(false));
    el.querySelector("#proMpRevert").addEventListener("click", () => closeGridModelPicker(true));
    el.querySelector("#proMpFavFilter").addEventListener("click", () => {
      if (!mpState) return;
      mpState.onlyFavs = !mpState.onlyFavs;
      el.querySelector("#proMpFavFilter").classList.toggle("btn-primary", mpState.onlyFavs);
      filterGridItems();
    });
    el.querySelector("#proMpSearch").addEventListener("input", filterGridItems);
    return el;
  }

  function getCatalogModelsForFamily(famName, famId, modIdx = null) {
    const st = getAppState();
    const cat = st?.catalog;
    if (!cat) return [];
    const fam = cat.families?.find?.((f) => f.id === famId || f.name === famName);
    let list = Array.isArray(fam?.algorithms) && fam.algorithms.length
      ? fam.algorithms
      : (Array.isArray(fam?.models) && fam.models.length
        ? fam.models
        : (cat.modelsByFamily?.[famName] || cat.modelsByFamily?.[famId] || []));
    // Respect GP-Snap per-block guest restrictions when on GP-Snap firmware
    const prof = document.body?.dataset?.fwProfile;
    if (prof === "gpsnap" && modIdx != null && famId !== modIdx) {
      const allowed = new Set(st?.device?.gpsnapGuestsByBlock?.[String(modIdx)] || []);
      if (allowed.size) list = list.filter((m) => m.isNone || allowed.has(m.nativeCode));
    }
    return list;
  }

  function auditionModel(modIdx, family, ordinal, nativeCode = null) {
    if (!mpState) return;
    clearTimeout(mpState.timer);
    mpState.timer = setTimeout(async () => {
      try {
        const body = { module: modIdx, family, ordinal };
        if (nativeCode && Number(nativeCode) > 0) body.nativeCode = Number(nativeCode) >>> 0;
        const res = await getAppApi()("/api/effect/algorithm", {
          method: "POST",
          body,
        });
        getAppState().device = res;
        callRenderAll();
      } catch (err) {
        window.toast?.(err.message || "No se pudo aplicar el modelo", "error");
      }
    }, 85);
  }

  function resolveModelMeta(famName, m) {
    const name = m.name || m.label || "Modelo";
    const fake = { familyName: famName, algorithmName: name, enabled: true, isNone: !!m.isNone, parameters: [] };
    const sp = !m.isNone && window.PedalArt?.resolveSpec ? window.PedalArt.resolveSpec(fake) : null;
    const gi = !m.isNone && window.GearInfo?.lookup ? window.GearInfo.lookup(fake) : null;
    const realM = sp?.realModel || (gi?.emulates && !gi.emulates.startsWith(`${famName} · `) ? gi.emulates : "") || m.basedOn || "";
    const badge = sp?.badge || sp?.badgeTxt || "";
    return { name, realM, badge, fake };
  }

  function filterGridItems() {
    if (!mpState) return;
    const q = (document.getElementById("proMpSearch")?.value || "").trim().toLowerCase();
    const favs = new Set(loadFavs());
    mpState.filtered = mpState.items.filter((m) => {
      const fName = m.__famName || mpState.famName;
      const { name, realM, badge } = resolveModelMeta(fName, m);
      const key = `${fName}|${name}`;
      if (mpState.onlyFavs && !favs.has(key)) return false;
      if (!q) return true;
      const hay = `${name} ${realM} ${badge} ${m.__pinned ? "user ir nam cargado" : ""}`.toLowerCase();
      return hay.includes(q);
    });
    mpState.idx = 0;
    renderGridItems();
  }

  function renderGridItems() {
    const grid = document.getElementById("proMpGrid");
    if (!grid || !mpState) return;
    const favs = new Set(loadFavs());
    const frag = document.createDocumentFragment();
    let pinnedHdrAdded = false;
    let factoryHdrAdded = false;
    const hasPinned = mpState.filtered.some((m) => m.__pinned);
    mpState.filtered.forEach((m, i) => {
      if (hasPinned && m.__pinned && !pinnedHdrAdded) {
        pinnedHdrAdded = true;
        const h = document.createElement("div");
        h.className = "pro-mp-sec-hdr";
        h.textContent = mpState.famId === 5 ? "★ MIS CABINAS CARGADAS (USER IR)" : "★ MIS AMPLIS CARGADOS (NAM A2)";
        frag.appendChild(h);
      } else if (hasPinned && !m.__pinned && !factoryHdrAdded) {
        factoryHdrAdded = true;
        const h = document.createElement("div");
        h.className = "pro-mp-sec-hdr";
        h.textContent = mpState.famId === 5 ? "CABINAS DE FÁBRICA (70) + SLOTS IR" : "AMPLIFICADORES DE FÁBRICA";
        frag.appendChild(h);
      }
      const fName = m.__famName || mpState.famName;
      const fId = m.__famId != null ? m.__famId : mpState.famId;
      const { name, realM, fake } = resolveModelMeta(fName, m);
      const favKey = `${fName}|${name}`;
      const isFav = favs.has(favKey);
      const isActive = i === mpState.idx;
      const card = document.createElement("button");
      card.type = "button";
      card.className = "pro-mp-card" + (isActive ? " active" : "") + (m.__pinned ? " is-pinned" : "");
      const svg = window.PedalArt?.render?.(fake, "realistic") || "";
      const subTxt = m.isNone
        ? "VACÍO"
        : (m.__pinned
          ? (fId === 5 ? `USER IR · ${realM || name}` : `NAM A2 · ${realM || name}`)
          : (m.customModFx ? `GP FORGE · ${realM || fName}` : (realM || fName)));
      card.innerHTML = `
        ${isActive ? `<span class="pro-mp-live">ACTIVO</span>` : ""}
        <span class="pro-mp-fav ${isFav ? "on" : ""}" title="${isFav ? "Quitar favorito" : "Agregar favorito"}">★</span>
        <div class="pro-mp-art">${svg}</div>
        <div class="pro-mp-name">${escHtml(name)}</div>
        <div class="pro-mp-sub" title="${escHtml(subTxt)}">${escHtml(subTxt)}</div>
      `;
      card.querySelector(".pro-mp-fav").addEventListener("click", (e) => {
        e.stopPropagation();
        const cur = loadFavs();
        const next = cur.includes(favKey) ? cur.filter((x) => x !== favKey) : [...cur, favKey];
        saveFavs(next);
        renderGridItems();
      });
      card.addEventListener("click", () => {
        mpState.idx = i;
        renderGridItems();
        auditionModel(mpState.modIdx, fId, m.ordinal ?? i, m.nativeCode);
      });
      card.addEventListener("dblclick", () => closeGridModelPicker(false));
      frag.appendChild(card);
    });
    grid.innerHTML = "";
    grid.appendChild(frag);
    grid.querySelector(".pro-mp-card.active")?.scrollIntoView({ block: "nearest", behavior: "smooth" });
  }

  function openGridModelPicker() {
    const st = getAppState();
    const modIdx = st?.selectedModule;
    const ef = st?.device?.preset?.effects?.[modIdx];
    if (!ef) return;
    const rawItems = getCatalogModelsForFamily(ef.familyName, ef.family, modIdx);
    if (!rawItems.length) return;

    // Pin loaded User IRs at top of CAB grid, and loaded NAM Amps at top of AMP grid!
    const pinned = [];
    if (ef.family === 5) {
      rawItems.forEach((a) => {
        if (a.isNone) return;
        const nc = Number(a.nativeCode) >>> 0;
        const isIr = (nc >= 0x0A100000 && nc <= 0x0A100013) || /^IR\s*\d+/i.test(a.name || "");
        if (!isIr) return;
        const clean = String(a.name || "").replace(/^IR\s*\d+\s*·\s*/i, "").trim();
        if (clean && !/^(vac[ií]o|user\s*ir|empty|none)$/i.test(clean)) {
          pinned.push({ ...a, __pinned: true, __famId: 5, __famName: "CAB" });
        }
      });
    } else if (ef.family === 3) {
      const namItems = getCatalogModelsForFamily("NAM", 11, modIdx);
      namItems.forEach((a) => {
        if (a.isNone) return;
        const clean = String(a.name || "").replace(/^NAM\s*\d+\s*·\s*/i, "").trim();
        if (clean && !/^(vac[ií]o|empty|none)$/i.test(clean)) {
          pinned.push({ ...a, __pinned: true, __famId: 11, __famName: "NAM" });
        }
      });
    }
    const items = [...pinned, ...rawItems];
    const startIdx = Math.max(0, items.findIndex((m) => !m.__pinned && (m.ordinal != null ? m.ordinal === ef.ordinal : m.nativeCode === ef.code)));
    mpState = {
      modIdx,
      famName: ef.familyName,
      famId: ef.family,
      origCode: ef.code,
      origOrdinal: ef.ordinal,
      items,
      filtered: items.slice(),
      idx: startIdx,
      onlyFavs: false,
      timer: null,
    };
    const modal = ensureModal();
    modal.querySelector("#proMpFamily").textContent = `${ef.familyName} · ${rawItems.length} MODELOS`;
    modal.querySelector("#proMpSearch").value = "";
    modal.querySelector("#proMpFavFilter").classList.remove("btn-primary");
    modal.classList.remove("hidden");
    renderGridItems();
    setTimeout(() => modal.querySelector("#proMpSearch")?.focus(), 40);
  }

  function closeGridModelPicker(revert) {
    document.getElementById("proModelGridModal")?.classList.add("hidden");
    if (mpState && revert) {
      auditionModel(mpState.modIdx, mpState.famId, mpState.origOrdinal, mpState.origCode);
    }
    mpState = null;
  }

  document.addEventListener("keydown", (e) => {
    const tag = document.activeElement?.tagName;
    if (mpState) {
      const cols = 5;
      if (e.key === "Escape" || e.key === "Enter") { e.preventDefault(); closeGridModelPicker(false); return; }
      if (["ArrowRight", "ArrowLeft", "ArrowDown", "ArrowUp"].includes(e.key)) {
        e.preventDefault();
        const len = mpState.filtered.length;
        if (!len) return;
        if (e.key === "ArrowRight") mpState.idx = (mpState.idx + 1) % len;
        if (e.key === "ArrowLeft") mpState.idx = (mpState.idx - 1 + len) % len;
        if (e.key === "ArrowDown") mpState.idx = Math.min(len - 1, mpState.idx + cols);
        if (e.key === "ArrowUp") mpState.idx = Math.max(0, mpState.idx - cols);
        renderGridItems();
        const m = mpState.filtered[mpState.idx];
        auditionModel(mpState.modIdx, m.__famId != null ? m.__famId : mpState.famId, m.ordinal ?? mpState.idx, m.nativeCode ?? m.code);
      }
      return;
    }
    if (tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT") return;
    if (document.querySelector("#pcUpdateModal, #pcShareModal, .modal:not(.hidden)")) return;
    if ((e.key === "g" || e.key === "G" || e.key === "m" || e.key === "M") && !e.ctrlKey && !e.metaKey && !e.altKey) {
      if (document.getElementById("tab-editor")?.classList.contains("active")) {
        e.preventDefault();
        openGridModelPicker();
      }
    }
  });

  function mountRailSettingsBtn() {
    const rail = document.querySelector(".topbar > .tabs");
    if (!rail || document.getElementById("railSettingsBtn")) return;
    const spacer = document.createElement("span");
    spacer.className = "rail-spacer";
    const btn = document.createElement("button");
    btn.type = "button";
    btn.id = "railSettingsBtn";
    btn.className = "tab rail-settings-btn";
    btn.title = "Apariencia, idioma y preferencias";
    btn.innerHTML = `<svg class="tab-ico" viewBox="0 0 24 24"><line x1="6" y1="4" x2="6" y2="20"/><line x1="12" y1="4" x2="12" y2="20"/><line x1="18" y1="4" x2="18" y2="20"/><rect x="4" y="7" width="4" height="3.2" rx="1"/><rect x="10" y="13.5" width="4" height="3.2" rx="1"/><rect x="16" y="9" width="4" height="3.2" rx="1"/></svg><span>Ajustes</span>`;
    btn.addEventListener("click", () => document.getElementById("btnAppearance")?.click());
    rail.append(spacer, btn);
  }

  function ensureNamPlaceholderGrid() {
    const grid = document.getElementById("namGrid");
    if (!grid || grid.children.length > 0) return;
    const frag = document.createDocumentFragment();
    for (let i = 1; i <= 32; i++) {
      const d = document.createElement("div");
      d.className = "ls-empty-slot";
      d.innerHTML = `<b>${String(i).padStart(2, "0")}</b><span>Empty</span>`;
      frag.appendChild(d);
    }
    grid.appendChild(frag);
  }

  function setTonesSection(kind, triggerFetch = true) {
    const sec = document.getElementById("tab-nam");
    if (!sec) return;
    sec.dataset.tonesView = kind;
    document.querySelectorAll("[data-tones-tab]").forEach((b) => b.classList.toggle("active", b.dataset.tonesTab === kind));
    const gearSel = document.getElementById("t3kGear");
    const liteChk = document.getElementById("t3kOnlyLite");
    const qInput = document.getElementById("t3kQuery");
    const h2 = sec.querySelector(".t3k-card-wrap h2");
    if (kind === "ir") {
      if (gearSel) gearSel.value = "ir";
      if (liteChk) liteChk.checked = false;
      if (qInput) qInput.placeholder = "Buscar cabinas IR (.wav) en TONE3000...";
      if (h2) h2.textContent = "TONE3000 · Cabinas IR";
      ensureIrPlaceholderGrid();
    } else {
      if (gearSel && (gearSel.value === "ir" || gearSel.value === "all")) gearSel.value = "nam";
      if (liteChk) liteChk.checked = true;
      if (qInput) qInput.placeholder = "Buscar capturas NAM (amplis, pedales) en TONE3000...";
      if (h2) h2.textContent = "TONE3000 · Capturas NAM";
      ensureNamPlaceholderGrid();
    }
    if (triggerFetch) {
      const resEl = document.getElementById("t3kResults");
      if (resEl) resEl.innerHTML = "";
      const btn = qInput?.value?.trim()
        ? document.getElementById("btnT3kSearch")
        : document.querySelector('.t3k-feed-btn[data-mode="trending"]');
      btn?.click();
    }
  }

  function ensureIrPlaceholderGrid() {
    const grid = document.getElementById("irGrid");
    if (!grid || grid.children.length > 0) return;
    const frag = document.createDocumentFragment();
    for (let i = 1; i <= 20; i++) {
      const d = document.createElement("div");
      d.className = "ls-empty-slot";
      d.innerHTML = `<b>${String(i).padStart(2, "0")}</b><span>Empty</span>`;
      frag.appendChild(d);
    }
    grid.appendChild(frag);
  }

  window.setTonesSection = setTonesSection;

  function wireTonesAutoLoad() {
    document.querySelectorAll("[data-tones-tab]").forEach((btn) => {
      btn.addEventListener("click", () => setTonesSection(btn.dataset.tonesTab, true));
    });
    const namTab = document.querySelector('.tab[data-tab="nam"]');
    namTab?.addEventListener("click", () => {
      setTimeout(() => {
        const cur = document.getElementById("tab-nam")?.dataset.tonesView || "nam";
        setTonesSection(cur, true);
      }, 120);
    });
  }

  function ensureLibraryPlaceholderGrid() {
    const grid = document.getElementById("libraryGrid");
    if (!grid || grid.children.length > 0) return;
    const start = Number(document.getElementById("libBankRange")?.value || 0);
    const frag = document.createDocumentFragment();
    for (let i = 0; i < 32; i++) {
      const slot = start + i;
      const lbl = `${String(Math.floor(slot / 4) + 1).padStart(2, "0")}-${String.fromCharCode(65 + (slot % 4))}`;
      const row = document.createElement("div");
      row.className = "lib-item";
      row.style.opacity = "0.55";
      row.innerHTML = `<span style="font-family:var(--font-mono);font-weight:800;color:var(--fg);min-width:44px;">${lbl}</span><span style="color:var(--grey);font-size:12px;">Conectá la GP-200 o tocá Leer rango</span>`;
      frag.appendChild(row);
    }
    grid.appendChild(frag);
  }

  function mountLibraryQuickFilter() {
    const bankSel = document.getElementById("libBankRange");
    if (!bankSel || document.getElementById("libLiveSearch")) return;
    const inp = document.createElement("input");
    inp.type = "search";
    inp.id = "libLiveSearch";
    inp.className = "lib-live-search";
    inp.placeholder = "Filtrar 01-A o nombre...";
    inp.addEventListener("input", () => {
      const q = inp.value.trim().toLowerCase();
      document.querySelectorAll("#libraryGrid > *").forEach((el) => {
        el.style.display = !q || el.textContent.toLowerCase().includes(q) ? "" : "none";
      });
    });
    bankSel.parentElement.insertBefore(inp, bankSel);
    document.querySelector('.tab[data-tab="library"]')?.addEventListener("click", () => {
      setTimeout(ensureLibraryPlaceholderGrid, 150);
    });
  }

  function mountPresetCloudPanel() {
    const rightCard = document.querySelector("#tab-library > .glass-card:last-child");
    if (!rightCard || document.getElementById("libCloudTabs")) return;
    const head = rightCard.querySelector(".card-head");
    const grid = document.getElementById("libraryGrid");
    if (!head || !grid) return;

    const tabs = document.createElement("div");
    tabs.id = "libCloudTabs";
    tabs.className = "lib-cloud-tabs";
    const ICO = {
      cloud: `<svg class="ui-ico" viewBox="0 0 24 24"><path d="M17.5 19H9a7 7 0 1 1 6.71-9h1.79a4.5 4.5 0 1 1 0 9Z"/></svg>`,
      folder: `<svg class="ui-ico" viewBox="0 0 24 24"><path d="M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/></svg>`,
      shield: `<svg class="ui-ico" viewBox="0 0 24 24"><path d="M12 3l7 3v6c0 4.5-3 7.8-7 9-4-1.2-7-4.5-7-9V6l7-3z"/><polyline points="9 12 11 14 15 10"/></svg>`,
      search: `<svg class="ui-ico" viewBox="0 0 24 24"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>`,
      grid: `<svg class="ui-ico" viewBox="0 0 24 24"><rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="3" width="7" height="7" rx="1.5"/><rect x="3" y="14" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/></svg>`,
      list: `<svg class="ui-ico" viewBox="0 0 24 24"><line x1="8" y1="6" x2="21" y2="6"/><line x1="8" y1="12" x2="21" y2="12"/><line x1="8" y1="18" x2="21" y2="18"/><circle cx="4" cy="6" r="1"/><circle cx="4" cy="12" r="1"/><circle cx="4" cy="18" r="1"/></svg>`,
      link: `<svg class="ui-ico" viewBox="0 0 24 24"><path d="M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71"/><path d="M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71"/></svg>`,
      dl: `<svg class="ui-ico" viewBox="0 0 24 24"><path d="M12 3v12"/><path d="m7 10 5 5 5-5"/><path d="M5 20h14"/></svg>`,
      ext: `<svg class="ui-ico" viewBox="0 0 24 24"><path d="M15 3h6v6"/><path d="M10 14 21 3"/><path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"/></svg>`,
      prev: `<svg class="ui-ico" viewBox="0 0 24 24"><polyline points="15 18 9 12 15 6"/></svg>`,
      next: `<svg class="ui-ico" viewBox="0 0 24 24"><polyline points="9 18 15 12 9 6"/></svg>`,
      edit: `<svg class="ui-ico" viewBox="0 0 24 24"><path d="M12 20h9"/><path d="M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4z"/></svg>`,
      trash: `<svg class="ui-ico" viewBox="0 0 24 24"><polyline points="3 6 5 6 21 6"/><path d="M19 6l-1 14a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2L5 6"/><path d="M10 11v6"/><path d="M14 11v6"/><path d="M9 6V4a1 1 0 0 1 1-1h4a1 1 0 0 1 1 1v2"/></svg>`,
    };

    const pickToneMood = (p) => {
      const txt = `${p.name || ""} ${p.artist || ""} ${p.description || ""}`.toLowerCase();
      if (/metal|maiden|trooper|kiss|recto|5150|high gain|wylde|megadeth|metallica|warhead|rock city/.test(txt)) {
        return { cls: "mood-metal", tag: "HIGH GAIN" };
      }
      if (/blues|bonamassa|hendrix|voodoo|regal|bb king|b\.b|tweed|deluxe|gary moore|vintage/.test(txt)) {
        return { cls: "mood-blues", tag: "BLUES · VINTAGE" };
      }
      if (/ambient|clean|worship|chorus|ocean|cloud|acoustic|strymon|gilmour|depth/.test(txt)) {
        return { cls: "mood-ambient", tag: "CLEAN · AMBIENT" };
      }
      return { cls: "mood-rock", tag: "ROCK · STUDIO" };
    };

    tabs.innerHTML = `
      <button type="button" class="lib-ctab active" data-libmode="device">GP-200 <span class="lib-ctab-sub">01-A · 64-D</span></button>
      <button type="button" class="lib-ctab" data-libmode="saved">${ICO.folder} Guardados <span class="lib-ctab-sub" id="tabSavedCount">0</span></button>
      <button type="button" class="lib-ctab" data-libmode="cloud">${ICO.cloud} Nube <span class="lib-ctab-sub">Comunidad</span></button>
      <button type="button" class="lib-ctab" data-libmode="backups">${ICO.shield} Respaldos <span class="lib-ctab-sub" id="tabBackupsCount">0</span></button>
    `;
    rightCard.insertBefore(tabs, head);

    const cloudWrap = document.createElement("div");
    cloudWrap.id = "libCloudWrap";
    cloudWrap.className = "lib-cloud-wrap hidden";
    cloudWrap.innerHTML = `
      <div class="lib-cloud-toolbar">
        <div class="lib-cloud-searchbox">
          ${ICO.search}
          <input type="search" id="cloudSearchInp" placeholder="Buscar artista, canción o estilo (Gilmour, Soda Stereo, Blues)...">
        </div>
        <select id="cloudSourceSel" title="Fuente de presets">
          <option value="all">Todas las fuentes</option>
          <option value="mythicfx">MythicFX · Banners</option>
          <option value="guitarpatches">GuitarPatches · 230+</option>
          <option value="livestage">CopperChain Cloud</option>
        </select>
        <select id="cloudSortSel" title="Orden">
          <option value="date">Destacados</option>
          <option value="rating">Mejor valorados</option>
          <option value="name">Nombre A–Z</option>
          <option value="artist">Artista A–Z</option>
        </select>
        <div class="lib-cloud-seg" role="group" aria-label="Vista">
          <button type="button" class="lib-seg-btn active" id="btnCloudExplore" title="Explorar con banners">${ICO.grid}<span>Explorar</span></button>
          <button type="button" class="lib-seg-btn" id="btnCloudCompact" title="Lista compacta">${ICO.list}<span>Lista</span></button>
        </div>
        <button type="button" class="btn btn-ghost btn-sm lib-url-toggle" id="btnCloudUrlToggle" title="Importar desde enlace directo .prst / .zip">${ICO.link} URL</button>
        <div class="lib-cloud-pager">
          <button type="button" class="lib-pg-btn" id="btnCloudPrev" title="Página anterior">${ICO.prev}</button>
          <span class="font-mono" id="cloudPageLbl">1 / 13</span>
          <button type="button" class="lib-pg-btn" id="btnCloudNext" title="Página siguiente">${ICO.next}</button>
        </div>
      </div>
      <div class="lib-cloud-url-row hidden" id="cloudUrlDrawer">
        <input type="url" id="cloudDirectUrl" placeholder="Pegá cualquier URL directa a un archivo .prst o .zip (Preset Forge, Reddit, GitHub)...">
        <button type="button" class="btn btn-primary btn-sm" id="btnCloudImportUrl">${ICO.dl} Importar URL</button>
      </div>
      <div class="lib-cloud-meta">
        <span id="cloudStatusLbl">Conectando con GuitarPatches, MythicFX y Live Studio Cloud...</span>
      </div>
      <div class="lib-cloud-grid" id="cloudPresetsGrid"></div>
    `;
    rightCard.appendChild(cloudWrap);

    /* DEDICATED SECTION: DESCARGADOS DE LA NUBE */
    const cloudLocalWrap = document.createElement("div");
    cloudLocalWrap.id = "libCloudLocalWrap";
    cloudLocalWrap.className = "lib-hub-wrap hidden";
    cloudLocalWrap.innerHTML = `
      <div class="lib-hub-head">
        <div>
          <h3>Presets Descargados de la Nube <span class="badge" id="cloudLocalBadge">0</span></h3>
        </div>
        <div class="row-gap">
          <div class="lib-cloud-searchbox" style="min-width:220px;">
            ${ICO.search}
            <input type="search" id="cloudLocalSearch" placeholder="Filtrar descargados...">
          </div>
          <button type="button" class="btn btn-ghost btn-sm" id="btnRefreshCloudLocal" title="Actualizar lista">↻</button>
          <button type="button" class="btn btn-primary btn-sm" id="btnGoExploreCloud">${ICO.cloud} Explorar Nube</button>
        </div>
      </div>
      <div class="lib-hub-cards" id="cloudLocalGrid"></div>
    `;
    rightCard.appendChild(cloudLocalWrap);

    /* Unified Guardados & Backups sub-views live cleanly inside #tab-library */
    const savedUnifiedWrap = document.getElementById("savedPresetsUnifiedWrap");
    const backupsSubView = document.getElementById("libBackupsSubView");
    const slotTagFilterBar = document.getElementById("libSlotTagFilterBar");

    const TAG_COLORS = {
      clean:      { fg: "#38bdf8", bg: "rgba(56,189,248,0.16)",  bd: "rgba(56,189,248,0.40)" },
      crunch:     { fg: "#fbbf24", bg: "rgba(245,158,11,0.16)",  bd: "rgba(245,158,11,0.40)" },
      overdrive:  { fg: "#fb923c", bg: "rgba(249,115,22,0.16)",  bd: "rgba(249,115,22,0.40)" },
      distortion: { fg: "#f87171", bg: "rgba(239,68,68,0.16)",   bd: "rgba(239,68,68,0.40)" },
      "high gain":{ fg: "#f43f5e", bg: "rgba(244,63,94,0.16)",   bd: "rgba(244,63,94,0.40)" },
      lead:       { fg: "#c084fc", bg: "rgba(168,85,247,0.16)",  bd: "rgba(168,85,247,0.42)" },
      metal:      { fg: "#e879f9", bg: "rgba(217,70,239,0.16)",  bd: "rgba(217,70,239,0.40)" },
      rock:       { fg: "#f97316", bg: "rgba(249,115,22,0.16)",  bd: "rgba(249,115,22,0.40)" },
      blues:      { fg: "#60a5fa", bg: "rgba(59,130,246,0.16)",  bd: "rgba(59,130,246,0.40)" },
      funk:       { fg: "#facc15", bg: "rgba(234,179,8,0.16)",   bd: "rgba(234,179,8,0.40)" },
      jazz:       { fg: "#a78bfa", bg: "rgba(139,92,246,0.16)",  bd: "rgba(139,92,246,0.40)" },
      acoustic:   { fg: "#34d399", bg: "rgba(16,185,129,0.16)",  bd: "rgba(16,185,129,0.40)" },
      ambient:    { fg: "#2dd4bf", bg: "rgba(20,184,166,0.16)",  bd: "rgba(20,184,166,0.40)" },
      worship:    { fg: "#67e8f9", bg: "rgba(6,182,212,0.16)",   bd: "rgba(6,182,212,0.40)" },
      bass:       { fg: "#818cf8", bg: "rgba(99,102,241,0.16)",  bd: "rgba(99,102,241,0.40)" },
      fx:         { fg: "#f472b6", bg: "rgba(236,72,153,0.16)",  bd: "rgba(236,72,153,0.40)" },
      favorito:   { fg: "#fde047", bg: "rgba(234,179,8,0.22)",   bd: "rgba(234,179,8,0.52)" },
    };
    const tagStyleAttr = (tag) => {
      const k = String(tag || "").trim().toLowerCase();
      const c = TAG_COLORS[k] || { fg: "#cbd5e1", bg: "rgba(148,163,184,0.16)", bd: "rgba(148,163,184,0.38)" };
      return `--tc-fg:${c.fg};--tc-bg:${c.bg};--tc-bd:${c.bd};`;
    };
    window.renderTagChipHtml = (tag, extraCls = "") =>
      `<span class="tag-chip ${extraCls}" style="${tagStyleAttr(tag)}">${esc(tag)}</span>`;

    let savedState = {
      presets: [],
      connected: false,
      counts: { all: 0, offline: 0, cloud: 0, gp200: 0, pending: 0 },
      defaultTags: ["Clean", "Crunch", "Overdrive", "Distortion", "High Gain", "Lead", "Metal", "Rock", "Blues", "Funk", "Jazz", "Acoustic", "Ambient", "Worship", "Bass", "FX", "Favorito"],
      customTags: [],
      slotTags: {},
      typeFilter: "all",
      tagFilter: "",
    };
    window.getSlotTagsMap = () => savedState.slotTags || {};
    window.getAllKnownTags = () => {
      const seen = new Set();
      const out = [];
      [...(savedState.defaultTags || []), ...(savedState.customTags || [])].forEach((t) => {
        const low = String(t).toLowerCase();
        if (!seen.has(low)) { seen.add(low); out.push(t); }
      });
      return out;
    };

    /* Push-to-GP200 Slot Picker Modal for Saved Presets */
    let _pushTargetPreset = null;
    const openSavedPushModal = (p) => {
      const modal = document.getElementById("savedPushSlotModal");
      const sel = document.getElementById("savedPushSlotSel");
      const sub = document.getElementById("savedPushSub");
      if (!modal || !sel) return;
      _pushTargetPreset = p;
      const names = getAppState()?.presetNames || {};
      const opts = [];
      for (let i = 0; i < 256; i++) {
        const pos = `${String(Math.floor(i / 4) + 1).padStart(2, "0")}-${"ABCD"[i % 4]}`;
        const curNm = names[i] || names[String(i)] || "—";
        opts.push(`<option value="${i}">${pos} · ${esc(curNm)}</option>`);
      }
      sel.innerHTML = opts.join("");
      const defSlot = Number.isInteger(p.sourceSlot) ? p.sourceSlot : Number(getAppState()?.device?.preset?.index ?? 0);
      sel.value = String(Math.max(0, Math.min(255, defSlot)));
      if (sub) {
        sub.textContent = p.syncState === "modified" && p.sourcePosition
          ? `«${p.name}» tiene cambios locales respecto al slot ${p.sourcePosition} de tu GP-200.`
          : `Elegí el slot destino donde guardar «${p.name}» en tu GP-200.`;
      }
      modal.classList.remove("hidden");
    };
    const closeSavedPushModal = () => {
      document.getElementById("savedPushSlotModal")?.classList.add("hidden");
      _pushTargetPreset = null;
    };
    document.getElementById("btnClosePushSlotModal")?.addEventListener("click", closeSavedPushModal);
    document.getElementById("btnCancelPushSlotModal")?.addEventListener("click", closeSavedPushModal);
    document.getElementById("savedPushSlotModal")?.addEventListener("click", (e) => {
      if (e.target.id === "savedPushSlotModal") closeSavedPushModal();
    });
    document.getElementById("btnSavedPushLiveOnly")?.addEventListener("click", async () => {
      const p = _pushTargetPreset;
      if (!p) return;
      closeSavedPushModal();
      window.toast?.(`Probando «${p.name}» en vivo en tu GP-200...`);
      try {
        const res = await getAppApi()("/api/saved-presets/push", { method: "POST", body: { filename: p.filename } });
        if (res.state) getAppState().device = res.state;
        callRenderAll();
        document.querySelector('.tab[data-tab="editor"]')?.click();
        window.toast?.(`✓ «${p.name}» sonando en vivo (sin sobrescribir slot)`, "ok");
      } catch (err) { window.toast?.(err.message, "error"); }
    });
    document.getElementById("btnConfirmPushSlotModal")?.addEventListener("click", async () => {
      const p = _pushTargetPreset;
      const slot = Number(document.getElementById("savedPushSlotSel")?.value ?? 0);
      if (!p) return;
      closeSavedPushModal();
      const pos = `${String(Math.floor(slot / 4) + 1).padStart(2, "0")}-${"ABCD"[slot % 4]}`;
      window.toast?.(`Subiendo «${p.name}» al slot ${pos} de tu GP-200...`);
      try {
        const res = await getAppApi()("/api/saved-presets/push", { method: "POST", body: { filename: p.filename, saveSlot: slot } });
        if (res.state) getAppState().device = res.state;
        if (res.saved) applySavedPayload(res.saved);
        callRenderAll();
        window.toast?.(`✓ «${p.name}» cargado y guardado en ${pos}`, "ok");
      } catch (err) { window.toast?.(err.message, "error"); }
    });

    /* Preset Tag Editor Modal */
    let _tagCtx = null;
    let _tagDraft = new Set();
    const renderTagModalGrid = () => {
      const g = document.getElementById("tagPickerGrid");
      if (!g) return;
      const all = window.getAllKnownTags();
      _tagDraft.forEach((t) => { if (!all.some((x) => x.toLowerCase() === t.toLowerCase())) all.push(t); });
      g.innerHTML = "";
      all.forEach((tag) => {
        const btn = document.createElement("button");
        btn.type = "button";
        const isOn = Array.from(_tagDraft).some((x) => x.toLowerCase() === tag.toLowerCase());
        btn.className = `tag-chip tag-picker-btn${isOn ? " active" : ""}`;
        btn.style.cssText = tagStyleAttr(tag);
        btn.textContent = isOn ? `✓ ${tag}` : tag;
        btn.addEventListener("click", () => {
          const hit = Array.from(_tagDraft).find((x) => x.toLowerCase() === tag.toLowerCase());
          if (hit) _tagDraft.delete(hit);
          else _tagDraft.add(tag);
          renderTagModalGrid();
        });
        g.appendChild(btn);
      });
    };
    window.openPresetTagModal = ({ filename = null, slot = null, label = "", tags = [] } = {}) => {
      const modal = document.getElementById("presetTagModal");
      if (!modal) return;
      _tagCtx = { filename, slot };
      _tagDraft = new Set(tags || []);
      const lbl = document.getElementById("tagModalTargetLbl");
      if (lbl) lbl.textContent = label || filename || (slot != null ? `Slot ${slot + 1}` : "Preset");
      const inp = document.getElementById("tagCustomInp");
      if (inp) inp.value = "";
      renderTagModalGrid();
      modal.classList.remove("hidden");
    };
    const closeTagModal = () => {
      document.getElementById("presetTagModal")?.classList.add("hidden");
      _tagCtx = null;
    };
    document.getElementById("btnCloseTagModal")?.addEventListener("click", closeTagModal);
    document.getElementById("btnCancelTagModal")?.addEventListener("click", closeTagModal);
    document.getElementById("presetTagModal")?.addEventListener("click", (e) => {
      if (e.target.id === "presetTagModal") closeTagModal();
    });
    document.getElementById("btnClearPresetTags")?.addEventListener("click", () => {
      _tagDraft.clear();
      renderTagModalGrid();
    });
    const addCustomTagFromInput = () => {
      const inp = document.getElementById("tagCustomInp");
      const v = (inp?.value || "").trim().slice(0, 24);
      if (!v) return;
      _tagDraft.add(v);
      inp.value = "";
      renderTagModalGrid();
    };
    document.getElementById("btnAddCustomTag")?.addEventListener("click", addCustomTagFromInput);
    document.getElementById("tagCustomInp")?.addEventListener("keydown", (e) => {
      if (e.key === "Enter") { e.preventDefault(); addCustomTagFromInput(); }
    });
    document.getElementById("btnSaveTagModal")?.addEventListener("click", async () => {
      if (!_tagCtx) return;
      try {
        await getAppApi()("/api/saved-presets/tags", {
          method: "POST",
          body: { filename: _tagCtx.filename, slot: _tagCtx.slot, tags: Array.from(_tagDraft) },
        });
        closeTagModal();
        await loadSavedPresetsUnified();
        window.renderGp200LibraryRefresh?.();
        window.toast?.("✓ Etiquetas actualizadas", "ok");
      } catch (err) { window.toast?.(err.message, "error"); }
    });

    const renderSavedTagFilterBar = () => {
      const bar = document.getElementById("savedTagFilterBar");
      if (!bar) return;
      const usedSet = new Set();
      savedState.presets.forEach((p) => (p.tags || []).forEach((t) => usedSet.add(t)));
      const list = Array.from(usedSet);
      bar.innerHTML = "";
      if (!list.length) return;
      const allBtn = document.createElement("button");
      allBtn.type = "button";
      allBtn.className = `tag-chip tag-filter-btn${!savedState.tagFilter ? " active" : ""}`;
      allBtn.textContent = "Todas las etiquetas";
      allBtn.addEventListener("click", () => { savedState.tagFilter = ""; renderSavedTagFilterBar(); renderSavedPresetsUnified(); });
      bar.appendChild(allBtn);
      list.forEach((tag) => {
        const b = document.createElement("button");
        b.type = "button";
        const active = savedState.tagFilter.toLowerCase() === tag.toLowerCase();
        b.className = `tag-chip tag-filter-btn${active ? " active" : ""}`;
        b.style.cssText = tagStyleAttr(tag);
        b.textContent = tag;
        b.addEventListener("click", () => {
          savedState.tagFilter = active ? "" : tag;
          renderSavedTagFilterBar();
          renderSavedPresetsUnified();
        });
        bar.appendChild(b);
      });
    };

    const renderSavedPresetsUnified = () => {
      const gridEl = document.getElementById("savedPresetsGrid");
      if (!gridEl) return;
      const q = (document.getElementById("savedSearchInp")?.value || "").trim().toLowerCase();
      const tf = savedState.typeFilter || "all";
      const tagF = (savedState.tagFilter || "").toLowerCase();

      const filtered = savedState.presets.filter((p) => {
        if (tf === "pending") { if (!p.needsUpload) return false; }
        else if (tf !== "all" && p.origin !== tf) return false;
        if (tagF && !(p.tags || []).some((t) => t.toLowerCase() === tagF)) return false;
        if (q) {
          const hay = `${p.name} ${p.title || ""} ${p.artist || ""} ${p.amp || ""} ${p.sourcePosition || ""} ${(p.tags || []).join(" ")} ${p.filename}`.toLowerCase();
          if (!hay.includes(q)) return false;
        }
        return true;
      });

      if (!savedState.presets.length) {
        gridEl.innerHTML = `<div class="lib-hub-empty" style="grid-column:1/-1;"><strong>Tu carpeta de Guardados está vacía</strong><span>Creá un preset offline, importá un <code>.prst</code>, descargá de la Nube o tocá <b>Sincronizar GP-200</b> para traer los 256 presets de tu pedalera acá.</span></div>`;
        return;
      }
      if (!filtered.length) {
        gridEl.innerHTML = `<div class="lib-hub-empty" style="grid-column:1/-1;"><strong>Sin presets para este filtro</strong><span>Probá cambiar el tipo de preset, la etiqueta o limpiar la búsqueda.</span></div>`;
        return;
      }

      const frag = document.createDocumentFragment();
      filtered.forEach((p) => {
        const card = document.createElement("div");
        card.className = "saved-card";
        const originCls = p.origin === "gp200" ? "is-gp200" : (p.origin === "cloud" ? "is-cloud" : "is-offline");
        const originLbl = p.origin === "gp200"
          ? `GP-200${p.sourcePosition ? ` · ${p.sourcePosition}` : ""}`
          : (p.origin === "cloud" ? (p.sourceLabel || "Nube") : "Offline");

        let syncHtml = "";
        if (savedState.connected) {
          if (p.syncState === "loaded") {
            syncHtml = `<span class="saved-sync-pill is-loaded">✓ En GP-200${p.syncPosition ? ` (${esc(p.syncPosition)})` : ""}</span>`;
          } else if (p.syncState === "modified") {
            syncHtml = `
              <span class="saved-sync-pill is-modified">● Cambios locales${p.sourcePosition ? ` (${esc(p.sourcePosition)})` : ""}</span>
              <button type="button" class="btn btn-amber btn-sm btn-sv-upload">Subir a GP-200</button>
            `;
          } else {
            syncHtml = `<button type="button" class="btn btn-primary btn-sm btn-sv-upload">Subir a GP-200</button>`;
          }
        }

        const tagsHtml = (p.tags || []).map((t) => window.renderTagChipHtml(t)).join("");
        const metaParts = [p.artist, p.amp, `${p.tempo ?? 120} BPM`].filter(Boolean).join(" · ");

        card.innerHTML = `
          <div class="saved-card-top">
            <div style="min-width:0;">
              <div class="saved-card-title" title="${esc(p.filename)}">${esc(p.title || p.name)}</div>
              <div class="saved-card-meta">${esc(metaParts || "Preset GP-200")}</div>
            </div>
            <span class="saved-origin-badge ${originCls}">${esc(originLbl)}</span>
          </div>
          ${syncHtml ? `<div class="saved-sync-row">${syncHtml}</div>` : ""}
          <div class="saved-tags-row">
            ${tagsHtml}
            <button type="button" class="saved-add-tag-btn btn-sv-tags">＋ Etiqueta</button>
          </div>
          <div class="saved-card-actions">
            <button type="button" class="btn btn-primary btn-sm btn-sv-edit">${ICO.edit} Editar</button>
            ${savedState.connected ? `<button type="button" class="btn btn-ghost btn-sm btn-sv-live" title="Escuchar en vivo en la GP-200 sin sobrescribir">▶ Probar</button>` : ""}
            <button type="button" class="btn btn-ghost btn-sm btn-sv-dl" title="Exportar archivo .prst">${ICO.dl} .prst</button>
            <button type="button" class="btn btn-ghost btn-sm btn-del-soft btn-sv-del" title="Eliminar preset guardado">${ICO.trash}</button>
          </div>
        `;

        card.querySelector(".btn-sv-edit")?.addEventListener("click", async () => {
          try {
            const st = await getAppApi()("/api/saved-presets/open", { method: "POST", body: { filename: p.filename } });
            getAppState().device = st;
            callRenderAll();
            document.querySelector('.tab[data-tab="editor"]')?.click();
            window.toast?.(`Editando «${p.name}»`, "ok");
          } catch (err) { window.toast?.(err.message, "error"); }
        });
        card.querySelector(".btn-sv-upload")?.addEventListener("click", () => openSavedPushModal(p));
        card.querySelector(".btn-sv-live")?.addEventListener("click", async () => {
          window.toast?.(`Probando «${p.name}» en vivo...`);
          try {
            const res = await getAppApi()("/api/saved-presets/push", { method: "POST", body: { filename: p.filename } });
            if (res.state) getAppState().device = res.state;
            callRenderAll();
            document.querySelector('.tab[data-tab="editor"]')?.click();
            window.toast?.(`✓ «${p.name}» sonando en vivo`, "ok");
          } catch (err) { window.toast?.(err.message, "error"); }
        });
        card.querySelector(".btn-sv-dl")?.addEventListener("click", async () => {
          try {
            await window.saveUrlWithFolderPicker?.(
              `/api/presets/download-file?collection=saved&filename=${encodeURIComponent(p.filename)}`,
              p.filename,
              { desc: "Preset GP-200 (.prst)", mime: "application/octet-stream", ext: ".prst" }
            );
          } catch (err) { window.toast?.(err.message, "error"); }
        });
        card.querySelector(".btn-sv-tags")?.addEventListener("click", () => {
          window.openPresetTagModal({ filename: p.filename, slot: p.sourceSlot, label: p.title || p.name, tags: p.tags || [] });
        });
        card.querySelector(".btn-sv-del")?.addEventListener("click", async () => {
          const ok = await (window.showConfirmModal
            ? window.showConfirmModal({
                title: "Eliminar preset guardado",
                message: "Se borrará este archivo de tu carpeta Guardados y no se puede deshacer.",
                detail: `${p.title || p.name} (${p.filename})`,
                confirmLabel: "Eliminar preset",
                cancelLabel: "Cancelar",
                danger: true,
              })
            : Promise.resolve(window.confirm(`¿Eliminar "${p.name}"?`)));
          if (!ok) return;
          try {
            const res = await getAppApi()("/api/saved-presets/delete", { method: "POST", body: { filename: p.filename } });
            if (res.saved) applySavedPayload(res.saved);
            else await loadSavedPresetsUnified();
            window.toast?.(`Eliminado: ${p.name}`, "ok");
          } catch (err) { window.toast?.(err.message, "error"); }
        });

        frag.appendChild(card);
      });
      gridEl.replaceChildren(frag);
    };

    const applySavedPayload = (res) => {
      if (!res) return;
      savedState.presets = res.presets || [];
      savedState.connected = !!res.connected;
      savedState.counts = res.counts || { all: savedState.presets.length, offline: 0, cloud: 0, gp200: 0, pending: 0 };
      if (Array.isArray(res.defaultTags)) savedState.defaultTags = res.defaultTags;
      if (Array.isArray(res.customTags)) savedState.customTags = res.customTags;
      if (res.slotTags && typeof res.slotTags === "object") savedState.slotTags = res.slotTags;

      const setTxt = (id, v) => { const el = document.getElementById(id); if (el) el.textContent = String(v); };
      setTxt("tabSavedCount", savedState.counts.all);
      setTxt("savedTotalBadge", savedState.counts.all);
      setTxt("stCntAll", savedState.counts.all);
      setTxt("stCntOffline", savedState.counts.offline);
      setTxt("stCntCloud", savedState.counts.cloud);
      setTxt("stCntGp200", savedState.counts.gp200);
      setTxt("stCntPending", savedState.counts.pending);
      const hint = document.getElementById("savedSyncHint");
      if (hint) {
        hint.textContent = savedState.connected
          ? `GP-200 conectada · ${savedState.counts.pending} preset(s) con cambios o sin subir a la pedalera.`
          : "GP-200 desconectada · Todos tus presets Offline, Nube y GP-200 están disponibles para editar y etiquetar.";
      }
      renderSavedTagFilterBar();
      renderSavedPresetsUnified();
      window.renderGp200TagFilterBar?.();
    };

    const loadSavedPresetsUnified = async () => {
      try {
        const res = await getAppApi()("/api/saved-presets");
        applySavedPayload(res);
      } catch (err) {
        const g = document.getElementById("savedPresetsGrid");
        if (g) g.innerHTML = `<div class="lib-hub-empty"><strong>Error cargando Guardados</strong><span>${esc(err.message)}</span></div>`;
      }
    };
    window.refreshSavedPresetsUnified = loadSavedPresetsUnified;

    document.querySelectorAll("#savedTypePills .saved-pill").forEach((b) => {
      b.addEventListener("click", () => {
        savedState.typeFilter = b.dataset.stype || "all";
        document.querySelectorAll("#savedTypePills .saved-pill").forEach((x) => x.classList.toggle("active", x === b));
        renderSavedPresetsUnified();
      });
    });
    document.getElementById("savedSearchInp")?.addEventListener("input", renderSavedPresetsUnified);
    document.getElementById("btnRefreshSavedUnified")?.addEventListener("click", () => void loadSavedPresetsUnified());

    const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", "\"": "&quot;", "'": "&#39;" }[c]));
    const fmtSize = (b) => !b ? "" : (b >= 1048576 ? `${(b / 1048576).toFixed(2)} MB` : `${Math.round(b / 1024)} KB`);

    let cloudLocalCache = [];
    const renderCloudLocal = () => {
      const q = (document.getElementById("cloudLocalSearch")?.value || "").trim().toLowerCase();
      const out = document.getElementById("cloudLocalGrid");
      if (!out) return;
      const list = q
        ? cloudLocalCache.filter((p) => `${p.name} ${p.title || ""} ${p.artist || ""} ${p.amp || ""} ${p.sourceLabel || ""} ${p.filename}`.toLowerCase().includes(q))
        : cloudLocalCache;
      if (!cloudLocalCache.length) {
        out.innerHTML = `
          <div class="lib-hub-empty">
            <strong>Todavía no descargaste presets de la Nube</strong>
            <span>Cuando importes cualquier preset desde <b>Explorar Nube</b> o por URL, se guarda automáticamente acá en tu biblioteca local para que lo tengas siempre disponible incluso sin internet.</span>
          </div>`;
        return;
      }
      if (!list.length) {
        out.innerHTML = `<div class="lib-hub-empty"><strong>Sin resultados para "${esc(q)}"</strong></div>`;
        return;
      }
      out.innerHTML = "";
      list.forEach((p) => {
        const card = document.createElement("div");
        card.className = "lib-dl-card";
        const srcTag = p.sourceLabel || p.source || "Nube";
        const fams = (p.activeFamilies || []).slice(0, 7).map((f) => `<span class="lib-dl-fam">${esc(f)}</span>`).join("");
        card.innerHTML = `
          <div class="lib-dl-top">
            <div>
              <strong title="${esc(p.filename)}">${esc(p.title || p.name)}</strong>
              <div class="lib-dl-sub">${esc(p.artist || p.name)} · ${esc(p.amp || "—")} · ${p.tempo ?? 120} BPM</div>
            </div>
            <span class="badge">${esc(srcTag)}</span>
          </div>
          <div class="lib-dl-fams">${fams || `<span class="hint">Sin bloques activos</span>`}</div>
          <div class="lib-dl-actions">
            <button type="button" class="btn btn-primary btn-sm btn-cl-open">${ICO.edit} Editar</button>
            <button type="button" class="btn btn-ghost btn-sm btn-cl-push" title="Enviar ahora mismo a tu GP-200 en vivo">▶ Enviar a GP-200</button>
            <button type="button" class="btn btn-ghost btn-sm btn-cl-savefile" title="Guardar archivo .prst eligiendo carpeta">${ICO.dl} .prst</button>
            <button type="button" class="btn btn-ghost btn-sm btn-del-soft btn-cl-del" title="Eliminar preset descargado">${ICO.trash}</button>
          </div>
        `;
        card.querySelector(".btn-cl-open").addEventListener("click", async () => {
          try {
            const st = await getAppApi()("/api/cloud/downloads/open", { method: "POST", body: { filename: p.filename } });
            getAppState().device = st;
            callRenderAll();
            document.querySelector('.tab[data-tab="editor"]')?.click();
            window.toast?.(`Editando preset de la nube: ${p.name}`, "ok");
          } catch (err) { window.toast?.(err.message, "error"); }
        });
        card.querySelector(".btn-cl-push").addEventListener("click", async () => {
          window.toast?.(`Enviando "${p.name}" en vivo a tu GP-200...`);
          try {
            const st = await getAppApi()("/api/cloud/downloads/push", { method: "POST", body: { filename: p.filename } });
            getAppState().device = st;
            callRenderAll();
            document.querySelector('.tab[data-tab="editor"]')?.click();
            window.toast?.(`✓ "${p.name}" sonando en tu GP-200`, "ok");
          } catch (err) { window.toast?.(err.message, "error"); }
        });
        card.querySelector(".btn-cl-savefile").addEventListener("click", async () => {
          try {
            await window.saveUrlWithFolderPicker?.(
              `/api/presets/download-file?collection=cloud&filename=${encodeURIComponent(p.filename)}`,
              p.filename,
              { desc: "Preset GP-200 (.prst)", mime: "application/octet-stream", ext: ".prst" }
            );
          } catch (err) { window.toast?.(err.message, "error"); }
        });
        card.querySelector(".btn-cl-del")?.addEventListener("click", async () => {
          const ok = await (window.showConfirmModal
            ? window.showConfirmModal({
                title: "Eliminar preset descargado",
                message: "Se borrará este preset descargado de tu carpeta local y no se puede deshacer.",
                detail: `${p.title || p.name} · ${p.artist || "Nube"} (${p.filename})`,
                confirmLabel: "Eliminar preset",
                cancelLabel: "Cancelar",
                danger: true,
              })
            : Promise.resolve(window.confirm(`¿Eliminar "${p.title || p.name}"?`)));
          if (!ok) return;
          try {
            const res = await getAppApi()("/api/cloud/downloads/delete", { method: "POST", body: { filename: p.filename } });
            cloudLocalCache = res.list || cloudLocalCache.filter((x) => x.filename !== p.filename);
            if (document.getElementById("cloudLocalBadge")) document.getElementById("cloudLocalBadge").textContent = String(cloudLocalCache.length);
            if (document.getElementById("tabCloudLocalCount")) document.getElementById("tabCloudLocalCount").textContent = String(cloudLocalCache.length);
            renderCloudLocal();
            window.toast?.(`Preset "${p.title || p.name}" eliminado`, "ok");
          } catch (err) { window.toast?.(err.message, "error"); }
        });
        out.appendChild(card);
      });
    };

    const loadCloudLocal = async () => {
      try {
        const res = await getAppApi()("/api/cloud/downloads");
        cloudLocalCache = res.presets || [];
        if (document.getElementById("cloudLocalBadge")) document.getElementById("cloudLocalBadge").textContent = String(cloudLocalCache.length);
        if (document.getElementById("tabCloudLocalCount")) document.getElementById("tabCloudLocalCount").textContent = String(cloudLocalCache.length);
        renderCloudLocal();
      } catch (err) {
        const out = document.getElementById("cloudLocalGrid");
        if (out) out.innerHTML = `<div class="lib-hub-empty"><strong>Error cargando descargados</strong><span>${esc(err.message)}</span></div>`;
      }
    };

    const loadBackupsHub = async () => {
      const listEl = document.getElementById("backupsHubList");
      try {
        const res = await getAppApi()("/api/backups/list");
        const bks = res.backups || [];
        if (document.getElementById("backupsHubBadge")) document.getElementById("backupsHubBadge").textContent = String(bks.length);
        if (document.getElementById("tabBackupsCount")) document.getElementById("tabBackupsCount").textContent = String(bks.length);
        if (!listEl) return;
        if (!bks.length) {
          listEl.innerHTML = `
            <div class="lib-hub-empty">
              <strong>Todavía no hay backups guardados</strong>
              <span>Tocá <b>Backup Presets + Escenas</b> o <b>Solo Presets (256)</b> y se guarda automáticamente acá en tu biblioteca local con su archivo <code>.zip</code> listo para descargar o importar preset por preset.</span>
            </div>`;
          return;
        }
        const fwBadgeHtml = (bk) => {
          if (typeof window.renderFwModBadge === "function") {
            return window.renderFwModBadge(bk.firmwareTag, bk.firmwareMode, bk.zipName || bk.id);
          }
          let t = String(bk.firmwareTag || "").trim().toUpperCase();
          if (!t) {
            const m = String(bk.zipName || bk.id || "").toUpperCase().match(/(?:^|[_\-.])(GPF|GPS|GT|STK|MOD)(?:[_\-.]|$)/);
            if (m) t = m[1];
          }
          if (!t) return "";
          const styles = {
            GT:  { fg: "#34d399", bg: "rgba(16,185,129,0.16)",  bd: "rgba(16,185,129,0.45)",  label: "Goaltoday Custom Mod" },
            GPF: { fg: "#c084fc", bg: "rgba(168,85,247,0.16)",  bd: "rgba(168,85,247,0.45)",  label: "GP-Forge" },
            GPS: { fg: "#38bdf8", bg: "rgba(56,189,248,0.16)",  bd: "rgba(56,189,248,0.45)",  label: "GP-Snap" },
            STK: { fg: "#f87171", bg: "rgba(239,68,68,0.16)",   bd: "rgba(239,68,68,0.45)",   label: "Valeton Stock" },
            MOD: { fg: "#f1f5f9", bg: "rgba(226,232,240,0.14)", bd: "rgba(226,232,240,0.40)", label: "Mod Personalizado" },
          };
          const st = styles[t] || styles.MOD;
          const tip = bk.firmwareMode ? `${st.label} · ${bk.firmwareMode}` : st.label;
          return `<span class="fw-mod-tag" title="${esc(tip)}" style="display:inline-flex;align-items:center;padding:1px 6px;border-radius:6px;font-size:10px;font-weight:800;letter-spacing:.04em;font-family:ui-monospace,monospace;color:${st.fg};background:${st.bg};border:1px solid ${st.bd};line-height:1.45;">${esc(t)}</span>`;
        };
        listEl.innerHTML = "";
        bks.forEach((bk) => {
          const card = document.createElement("div");
          card.className = "lib-bk-card";
          const scenesPill = bk.scenesCount > 0 ? `<span class="badge is-scenes">★ ${bk.scenesCount} con Escenas</span>` : "";
          const sizeTxt = bk.zipSize ? ` · ${fmtSize(bk.zipSize)}` : "";
          card.innerHTML = `
            <div class="lib-bk-row">
              <div class="lib-bk-meta">
                <div class="lib-bk-title">
                  ${fwBadgeHtml(bk)}
                  <strong>${esc(bk.dateLabel)}</strong>
                  <span class="badge">${esc(bk.kindLabel)}</span>
                  ${scenesPill}
                </div>
                <div class="lib-bk-sub" title="${esc(bk.zipName || bk.id)}">${bk.presetCount} presets${sizeTxt}</div>
              </div>
              <div class="lib-bk-actions">
                <button type="button" class="btn btn-ghost btn-sm btn-bk-browse" title="Explorar e importar presets individuales">${ICO.folder} Explorar</button>
                <button type="button" class="btn btn-amber btn-sm btn-bk-restore-all" title="Restaurar todos los bancos y presets (${bk.presetCount}) en tu GP-200">Restaurar</button>
                <button type="button" class="btn btn-primary btn-sm btn-bk-zip" title="Guardar archivo .zip en tu PC">${ICO.dl} .zip</button>
              </div>
            </div>
            <div class="lib-bk-drawer hidden">
              <div class="lib-bk-drawer-bar">
                <div class="lib-cloud-searchbox" style="flex:1;">
                  ${ICO.search}
                  <input type="search" class="bk-preset-filter" placeholder="Buscar por slot (02-A) o nombre del preset...">
                </div>
                <span class="hint bk-drawer-count"></span>
              </div>
              <div class="lib-bk-presets-grid"></div>
            </div>
          `;

          card.querySelector(".btn-bk-restore-all")?.addEventListener("click", () => {
            void startFullBackupRestore(bk.id, bk.presetCount, bk.scenesCount || 0);
          });

          card.querySelector(".btn-bk-zip").addEventListener("click", async () => {
            try {
              await window.saveUrlWithFolderPicker?.(
                `/api/backups/download?id=${encodeURIComponent(bk.id)}`,
                bk.zipName || `${bk.id}.zip`,
                { desc: "Respaldo GP-200 (.zip)", mime: "application/zip", ext: ".zip" }
              );
            } catch (err) {
              window.toast?.(err.message || "No se pudo guardar el .zip", "error");
            }
          });

          const drawer = card.querySelector(".lib-bk-drawer");
          const filterInp = card.querySelector(".bk-preset-filter");
          const countLbl = card.querySelector(".bk-drawer-count");
          const pGrid = card.querySelector(".lib-bk-presets-grid");
          let bkPresets = null;

          const renderBkPresets = () => {
            if (!bkPresets) return;
            const q = (filterInp.value || "").trim().toLowerCase();
            const hits = q
              ? bkPresets.filter((x) => `${x.position} ${x.name} ${x.prstFile}`.toLowerCase().includes(q))
              : bkPresets;
            countLbl.textContent = `${hits.length} / ${bkPresets.length} presets`;
            pGrid.innerHTML = "";
            hits.forEach((pr) => {
              const row = document.createElement("div");
              row.className = "lib-bk-prow";
              row.innerHTML = `
                <span class="lib-bk-pos font-mono">${esc(pr.position)}</span>
                <strong class="lib-bk-pname" title="${esc(pr.name)}">${esc(pr.name)}</strong>
                ${pr.hasScenes ? `<span class="lib-bk-sc" title="Incluye Escenas .gpscene">★</span>` : ""}
                <div class="lib-bk-pbtns">
                  <button type="button" class="btn btn-ghost btn-sm bk-p-edit" title="Abrir en el Editor">${ICO.edit}</button>
                  <button type="button" class="btn btn-ghost btn-sm bk-p-live" title="Enviar en vivo a tu GP-200 sin sobrescribir">▶ Probar</button>
                  <button type="button" class="btn btn-primary btn-sm bk-p-restore" title="Restaurar y guardar en el slot ${esc(pr.position)} de tu GP-200">Restaurar ${esc(pr.position)}</button>
                </div>
              `;
              row.querySelector(".bk-p-edit").addEventListener("click", async () => {
                try {
                  const r = await getAppApi()("/api/backups/import-preset", {
                    method: "POST",
                    body: { backupId: bk.id, prstFile: pr.prstFile, mode: "editor" },
                  });
                  if (r.state) getAppState().device = r.state;
                  callRenderAll();
                  document.querySelector('.tab[data-tab="editor"]')?.click();
                  window.toast?.(`Abierto desde backup: ${pr.position} ${pr.name}`, "ok");
                } catch (err) { window.toast?.(err.message, "error"); }
              });
              row.querySelector(".bk-p-live").addEventListener("click", async () => {
                window.toast?.(`Enviando ${pr.position} ${pr.name} en vivo...`);
                try {
                  const r = await getAppApi()("/api/backups/import-preset", {
                    method: "POST",
                    body: { backupId: bk.id, prstFile: pr.prstFile, mode: "push", restoreScenes: true },
                  });
                  if (r.state) getAppState().device = r.state;
                  callRenderAll();
                  document.querySelector('.tab[data-tab="editor"]')?.click();
                  window.toast?.(`✓ ${pr.name} sonando en vivo${r.scenesRestored ? " (+ Escenas)" : ""}`, "ok");
                } catch (err) { window.toast?.(err.message, "error"); }
              });
              row.querySelector(".bk-p-restore").addEventListener("click", async () => {
                const ok = await window.showConfirmModal({
                  title: "Restaurar preset en GP-200",
                  message: `¿Restaurar «${pr.name}» en su slot original ${pr.position} de la GP-200?`,
                  confirmLabel: "Restaurar",
                  danger: false,
                });
                if (!ok) return;
                window.toast?.(`Restaurando ${pr.position} ${pr.name}...`);
                try {
                  const r = await getAppApi()("/api/backups/import-preset", {
                    method: "POST",
                    body: { backupId: bk.id, prstFile: pr.prstFile, mode: "push", saveSlot: pr.slot, restoreScenes: true },
                  });
                  if (r.state) getAppState().device = r.state;
                  callRenderAll();
                  document.querySelector('.tab[data-tab="editor"]')?.click();
                  window.toast?.(`✓ Restaurado en ${pr.position}${r.scenesRestored ? " (+ Escenas)" : ""}`, "ok");
                } catch (err) { window.toast?.(err.message, "error"); }
              });
              pGrid.appendChild(row);
            });
          };

          card.querySelector(".btn-bk-browse").addEventListener("click", async (ev) => {
            const opening = drawer.classList.toggle("hidden") === false;
            ev.currentTarget.classList.toggle("active", opening);
            if (opening && !bkPresets) {
              pGrid.innerHTML = `<div class="hint" style="padding:10px;">Leyendo presets del backup...</div>`;
              try {
                const pr = await getAppApi()(`/api/backups/presets?id=${encodeURIComponent(bk.id)}`);
                bkPresets = pr.presets || [];
                renderBkPresets();
              } catch (err) {
                pGrid.innerHTML = `<div class="hint" style="padding:10px;">Error: ${esc(err.message)}</div>`;
              }
            }
          });
          filterInp.addEventListener("input", renderBkPresets);
          listEl.appendChild(card);
        });
      } catch (err) {
        if (listEl) listEl.innerHTML = `<div class="lib-hub-empty"><strong>Error cargando backups</strong><span>${esc(err.message)}</span></div>`;
      }
    };

    window.refreshLibraryHubs = () => {
      void loadSavedPresetsUnified();
      void loadBackupsHub();
    };

    let cloudPage = 1;
    let totalPages = 13;
    let exploreMode = true;

    const loadCloud = async (pg = 1) => {
      cloudPage = Math.max(1, pg);
      const q = document.getElementById("cloudSearchInp").value.trim();
      const src = document.getElementById("cloudSourceSel").value;
      const sort = document.getElementById("cloudSortSel").value;
      const stLbl = document.getElementById("cloudStatusLbl");
      const out = document.getElementById("cloudPresetsGrid");
      out.classList.toggle("is-explore", exploreMode);
      stLbl.textContent = q ? `Buscando "${q}" en todas las fuentes...` : `Cargando página ${cloudPage}...`;
      try {
        const res = await getAppApi()(`/api/cloud/presets?source=${encodeURIComponent(src)}&page=${cloudPage}&sort=${encodeURIComponent(sort)}&q=${encodeURIComponent(q)}`);
        totalPages = res.totalPages || 1;
        document.getElementById("cloudPageLbl").textContent = `${cloudPage} / ${totalPages}`;
        const list = res.presets || [];
        stLbl.textContent = list.length ? `${list.length} presets listos · Importación directa en 1 click` : "No se encontraron presets para esa búsqueda.";
        out.innerHTML = "";
        list.forEach((p) => {
          const card = document.createElement("div");
          card.className = "cloud-preset-card" + (exploreMode ? " explore-card" : " compact-card");
          const srcCls = p.source === "mythicfx" ? "src-mfx" : p.source === "livestage" ? "src-ls" : "src-gp";
          const mood = pickToneMood(p);
          const safeUrl = (u) => {
            const s = String(u || "").trim();
            return /^https?:\/\//i.test(s) ? escHtml(s) : "";
          };
          const sName = escHtml(p.name || "Preset");
          const sArtist = escHtml(p.artist || "Comunidad GP-200");
          const sSrc = escHtml(p.sourceLabel || p.source || "Cloud");
          const sDate = escHtml(p.date || "");
          const sDesc = escHtml(p.description || "");
          const sRate = p.rating ? escHtml(String(p.rating)) : "";
          const sImg = safeUrl(p.image);
          const sPage = safeUrl(p.pageUrl);
          const artistBadge = escHtml(((p.artist && p.artist.toLowerCase() !== "desconocido") ? p.artist : (p.name || "GP-200")).slice(0, 26));
          const bannerHtml = exploreMode
            ? sImg
              ? `<div class="cpc-banner has-img">
                   <img src="${sImg}" alt="" referrerpolicy="no-referrer">
                   <span class="cpc-src ${srcCls}">${sSrc}</span>
                   ${sRate ? `<span class="cpc-banner-rate">★ ${sRate}</span>` : ""}
                 </div>`
              : `<div class="cpc-banner no-img ${mood.cls}">
                   <svg class="cpc-wave" viewBox="0 0 240 60" preserveAspectRatio="none" aria-hidden="true">
                     <path d="M0 32 Q 20 8, 40 32 T 80 32 T 120 32 T 160 32 T 200 32 T 240 32" fill="none" stroke="currentColor" stroke-width="1.5"/>
                     <path d="M0 36 Q 30 52, 60 30 T 120 34 T 180 28 T 240 34" fill="none" stroke="currentColor" stroke-width="1" opacity="0.5"/>
                   </svg>
                   <span class="cpc-mood-chip">${escHtml(mood.tag)}</span>
                   <span class="cpc-banner-artist">${artistBadge}</span>
                   <span class="cpc-src ${srcCls}">${sSrc}</span>
                   ${sRate ? `<span class="cpc-banner-rate">★ ${sRate}</span>` : ""}
                 </div>`
            : "";
          card.innerHTML = `
            ${bannerHtml}
            <div class="cpc-body">
              <div class="cpc-top">
                <strong class="cpc-name" title="${sName}">${sName}</strong>
                ${!exploreMode ? `<span class="cpc-src ${srcCls}">${sSrc}</span>` : ""}
              </div>
              <div class="cpc-sub">${sArtist}${sDate ? ` · ${sDate}` : ""}${!exploreMode && sRate ? ` · ★ ${sRate}` : ""}</div>
              ${exploreMode && sDesc ? `<p class="cpc-desc">${sDesc}</p>` : ""}
              <div class="cpc-actions">
                <button type="button" class="btn btn-primary btn-sm cpc-import">${ICO.dl} Importar</button>
                ${sPage ? `<a class="btn btn-ghost btn-sm cpc-ext" href="${sPage}" target="_blank" rel="noopener noreferrer" title="Ver publicación original">${ICO.ext}</a>` : ""}
              </div>
            </div>
          `;
          card.querySelector(".cpc-import").addEventListener("click", async (ev) => {
            const b = ev.currentTarget;
            b.disabled = true;
            b.textContent = "Importando...";
            try {
              const r = await getAppApi()("/api/cloud/import", {
                method: "POST",
                body: {
                  url: p.downloadUrl,
                  name: `${p.name} - ${p.artist || "GP200"}.prst`,
                  title: p.name,
                  artist: p.artist || "",
                  source: p.source || "",
                  sourceLabel: p.sourceLabel || p.source || "",
                  description: p.description || "",
                  pageUrl: p.pageUrl || "",
                  openNow: true,
                },
              });
              if (r.state) getAppState().device = r.state;
              callRenderAll();
              void loadCloudLocal();
              document.querySelector('.tab[data-tab="editor"]')?.click();
              window.toast?.(`✓ "${p.name}" guardado en Descargados Nube y abierto en el Editor`, "ok");
            } catch (err) {
              window.toast?.(err.message || "No se pudo importar este preset", "error");
            } finally {
              b.disabled = false;
              b.innerHTML = `${ICO.dl} Importar`;
            }
          });
          out.appendChild(card);
        });
      } catch (err) {
        stLbl.textContent = err.message || "Error consultando la nube de presets.";
      }
    };

    const setLibMode = (mode) => {
      const norm = (mode === "vault" || mode === "cloud-local") ? "saved" : mode;
      tabs.querySelectorAll(".lib-ctab").forEach((x) => x.classList.toggle("active", x.dataset.libmode === norm));
      const isDev = norm === "device";
      const isSaved = norm === "saved";
      const isCloud = norm === "cloud";
      const isBackups = norm === "backups";
      head.classList.toggle("hidden", !isDev);
      grid.classList.toggle("hidden", !isDev);
      if (slotTagFilterBar) slotTagFilterBar.classList.toggle("hidden", !isDev);
      const libStatus = document.getElementById("libStatusBox");
      if (libStatus && !isDev) libStatus.classList.add("hidden");
      if (savedUnifiedWrap) savedUnifiedWrap.classList.toggle("hidden", !isSaved);
      cloudWrap.classList.toggle("hidden", !isCloud);
      cloudLocalWrap.classList.add("hidden");
      if (backupsSubView) backupsSubView.classList.toggle("hidden", !isBackups);
      if (isSaved) void loadSavedPresetsUnified();
      if (isCloud && !document.getElementById("cloudPresetsGrid").children.length) void loadCloud(1);
      if (isBackups) {
        void loadBackupsHub();
        window.refreshPcBackupsCenter?.();
      }
    };
    window.openLibrarySubMode = setLibMode;

    // Close the discreet "⋯ Más" backup popover when an option is clicked or clicking outside
    const bkMore = document.getElementById("bkMoreMenu");
    bkMore?.querySelectorAll(".bk-more-item").forEach((b) => {
      b.addEventListener("click", () => bkMore.removeAttribute("open"));
    });
    document.addEventListener("click", (ev) => {
      if (bkMore?.open && !bkMore.contains(ev.target)) bkMore.removeAttribute("open");
    });

    tabs.querySelectorAll(".lib-ctab").forEach((btn) => {
      btn.addEventListener("click", () => setLibMode(btn.dataset.libmode || "device"));
    });

    document.getElementById("cloudLocalSearch")?.addEventListener("input", renderCloudLocal);
    document.getElementById("btnRefreshCloudLocal")?.addEventListener("click", () => void loadCloudLocal());
    document.getElementById("btnGoExploreCloud")?.addEventListener("click", () => setLibMode("cloud"));
    let restorePollTimer = null;
    const stopRestorePoll = () => {
      if (restorePollTimer) { clearInterval(restorePollTimer); restorePollTimer = null; }
    };
    const renderRestoreProgress = (st) => {
      const box = document.getElementById("bkRestoreProgressBox");
      const title = document.getElementById("bkRestoreTitle");
      const sub = document.getElementById("bkRestoreSub");
      const bar = document.getElementById("bkRestoreBar");
      const cancelBtn = document.getElementById("btnBkRestoreCancel");
      if (!box) return;
      if (!st || (!st.running && !st.done && !st.cancelled && !st.error)) {
        box.classList.add("hidden");
        return;
      }
      box.classList.remove("hidden");
      const pct = Math.max(0, Math.min(100, Number(st.pct || 0)));
      if (bar) bar.style.width = `${pct}%`;
      if (cancelBtn) cancelBtn.classList.toggle("hidden", !st.running);
      if (st.running) {
        if (title) title.textContent = `Restaurando bancos en la GP-200... ${st.current || 0}/${st.total || 0} (${pct}%)`;
        if (sub) sub.textContent = st.currentLabel || "Escribiendo presets en Flash...";
      } else if (st.done) {
        if (title) title.textContent = "✓ Restauración completa";
        if (sub) sub.textContent = st.currentLabel || `Restaurados ${st.total || 0} presets`;
      } else if (st.cancelled) {
        if (title) title.textContent = "Restauración cancelada";
        if (sub) sub.textContent = st.currentLabel || "";
      } else if (st.error) {
        if (title) title.textContent = "Error al restaurar backup";
        if (sub) sub.textContent = st.error;
      }
    };

    const startFullBackupRestore = async (backupId, presetCount, scenesCount) => {
      const scNote = scenesCount > 0 ? ` (+ ${scenesCount} con Escenas)` : "";
      const ok = await window.showConfirmModal({
        title: "Restaurar todos los bancos",
        message: `¿Restaurar todos los bancos de este backup (${presetCount} presets${scNote}) en tu GP-200? Esto sobrescribirá esos slots en la pedalera.`,
        confirmLabel: "Restaurar bancos",
        danger: true,
      });
      if (!ok) return;
      try {
        const st = await getAppApi()("/api/backups/restore/start", {
          method: "POST",
          body: { backupId, restoreScenes: true },
        });
        renderRestoreProgress(st);
        if (st.done) {
          try {
            const devSt = await getAppApi()("/api/state");
            if (devSt) getAppState().device = devSt;
            callRenderAll();
          } catch (_) {}
          window.toast?.(st.currentLabel || "✓ Backup restaurado en la GP-200", "ok");
          return;
        }
        stopRestorePoll();
        restorePollTimer = setInterval(async () => {
          try {
            const cur = await getAppApi()("/api/backups/restore/status");
            renderRestoreProgress(cur);
            if (!cur.running) {
              stopRestorePoll();
              if (cur.done) {
                try {
                  const devSt = await getAppApi()("/api/state");
                  if (devSt) getAppState().device = devSt;
                  callRenderAll();
                } catch (_) {}
                window.toast?.(cur.currentLabel || "✓ Todos los bancos restaurados en la GP-200", "ok");
              } else if (cur.error) {
                window.toast?.(cur.error, "error");
              } else if (cur.cancelled) {
                window.toast?.("Restauración cancelada");
              }
            }
          } catch (_) {
            stopRestorePoll();
          }
        }, 350);
      } catch (err) {
        window.toast?.(err.message || "No se pudo iniciar la restauración", "error");
      }
    };

    document.getElementById("btnBkRestoreCancel")?.addEventListener("click", async () => {
      try { await getAppApi()("/api/backups/restore/cancel", { method: "POST", body: {} }); } catch (_) {}
    });

    document.getElementById("btnHubImportBackupZip")?.addEventListener("click", () => {
      document.getElementById("hubImportBackupZipInput")?.click();
    });

    document.getElementById("hubImportBackupZipInput")?.addEventListener("change", async (ev) => {
      const f = ev.target.files?.[0];
      ev.target.value = "";
      if (!f) return;
      try {
        window.toast?.(`Leyendo ${f.name}...`);
        const buf = await f.arrayBuffer();
        const bytes = new Uint8Array(buf);
        let bin = "";
        for (let i = 0; i < bytes.length; i += 0x8000) {
          bin += String.fromCharCode.apply(null, bytes.subarray(i, i + 0x8000));
        }
        const b64 = btoa(bin);
        const up = await getAppApi()("/api/backups/upload-zip", {
          method: "POST",
          body: { filename: f.name, contentBase64: b64 },
        });
        await loadBackupsHub();
        window.toast?.(`✓ Backup importado (${up.count} presets)`, "ok");
        void startFullBackupRestore(up.id, up.count, up.scenesCount || 0);
      } catch (err) {
        window.toast?.(err.message || "No se pudo importar el .zip", "error");
      }
    });

    document.getElementById("btnRefreshBackupsHub")?.addEventListener("click", () => {
      void loadBackupsHub();
      window.refreshPcBackupsCenter?.();
    });

    // Initial counts load in background
    void loadSavedPresetsUnified();
    void loadBackupsHub();

    document.getElementById("cloudSearchInp").addEventListener("keydown", (e) => { if (e.key === "Enter") void loadCloud(1); });
    document.getElementById("cloudSearchInp").addEventListener("search", () => void loadCloud(1));
    document.getElementById("cloudSourceSel").addEventListener("change", () => void loadCloud(1));
    document.getElementById("cloudSortSel").addEventListener("change", () => void loadCloud(1));
    document.getElementById("btnCloudUrlToggle").addEventListener("click", (ev) => {
      const dr = document.getElementById("cloudUrlDrawer");
      const open = dr.classList.toggle("hidden") === false;
      ev.currentTarget.classList.toggle("active", open);
      if (open) document.getElementById("cloudDirectUrl").focus();
    });
    document.getElementById("btnCloudExplore").addEventListener("click", () => {
      exploreMode = true;
      document.getElementById("btnCloudExplore").classList.add("active");
      document.getElementById("btnCloudCompact").classList.remove("active");
      void loadCloud(cloudPage);
    });
    document.getElementById("btnCloudCompact").addEventListener("click", () => {
      exploreMode = false;
      document.getElementById("btnCloudExplore").classList.remove("active");
      document.getElementById("btnCloudCompact").classList.add("active");
      void loadCloud(cloudPage);
    });
    document.getElementById("btnCloudPrev").addEventListener("click", () => { if (cloudPage > 1) void loadCloud(cloudPage - 1); });
    document.getElementById("btnCloudNext").addEventListener("click", () => { if (cloudPage < totalPages) void loadCloud(cloudPage + 1); });
    document.getElementById("btnCloudImportUrl").addEventListener("click", async () => {
      const url = document.getElementById("cloudDirectUrl").value.trim();
      if (!url) return;
      try {
        const r = await getAppApi()("/api/cloud/import", {
          method: "POST",
          body: { url, name: "url_preset.prst", source: "url", sourceLabel: "URL Directa", openNow: true },
        });
        if (r.state) getAppState().device = r.state;
        callRenderAll();
        void loadSavedPresetsUnified();
        document.querySelector('.tab[data-tab="editor"]')?.click();
        window.toast?.("✓ Preset guardado en Guardados (Nube) y abierto en el Editor", "ok");
      } catch (err) {
        window.toast?.(err.message || "URL inválida o no es un .prst de GP-200", "error");
      }
    });
  }

  function mountLiquidGlassSelects() {
    if (document.getElementById("lgSelectMenu")) return;
    const menu = document.createElement("div");
    menu.id = "lgSelectMenu";
    menu.className = "lg-sel-menu hidden";
    menu.setAttribute("role", "listbox");
    menu.innerHTML = `
      <div class="lg-sel-search-wrap hidden" id="lgSelSearchWrap">
        <svg class="ui-ico" viewBox="0 0 24 24"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>
        <input type="search" id="lgSelSearch" placeholder="Filtrar opciones..." autocomplete="off">
      </div>
      <div class="lg-sel-list" id="lgSelList"></div>
    `;
    document.body.appendChild(menu);

    const searchWrap = menu.querySelector("#lgSelSearchWrap");
    const searchInp = menu.querySelector("#lgSelSearch");
    const listEl = menu.querySelector("#lgSelList");
    let activeSelect = null;
    let focusIdx = -1;

    const actionDotColor = (txt, sel) => {
      const isFs = !!sel.closest("#gsec-footswitch, #fsCombosGrid");
      if (!isFs) return "";
      const n = String(txt || "");
      if (!n || n === "None") return "#64748b";
      if (/^Scene\s*A/i.test(n)) return "#22d3ee";
      if (/^Scene\s*B/i.test(n)) return "#f472b6";
      if (/^Scene\s*C/i.test(n)) return "#fbbf24";
      if (/^Scene\s*D/i.test(n)) return "#34d399";
      if (/Scene|Capture/i.test(n)) return "#f59e0b";
      if (/Looper|Drum|Rec/i.test(n)) return "#fb7185";
      if (/Tuner|TAP/i.test(n)) return "#fbbf24";
      if (/CTRL|Stomp/i.test(n)) return "#a78bfa";
      if (/Patch|Bank/i.test(n)) return "#38bdf8";
      if (/MIDI/i.test(n)) return "#34d399";
      return "#94a3b8";
    };

    const closeMenu = () => {
      if (activeSelect) {
        activeSelect.classList.remove("lg-sel-open");
        activeSelect = null;
      }
      menu.classList.add("hidden");
      focusIdx = -1;
    };

    const commitOption = (val) => {
      if (!activeSelect) return;
      const sel = activeSelect;
      const changed = sel.value !== val;
      sel.value = val;
      closeMenu();
      if (changed) {
        sel.dispatchEvent(new Event("input", { bubbles: true }));
        sel.dispatchEvent(new Event("change", { bubbles: true }));
      }
      sel.focus({ preventScroll: true });
    };

    const renderOptions = (query = "") => {
      if (!activeSelect) return;
      const q = query.trim().toLowerCase();
      listEl.innerHTML = "";
      const opts = Array.from(activeSelect.options).filter((o) => !o.hidden);
      const filtered = opts.filter((o) => !q || (o.textContent || "").toLowerCase().includes(q));
      if (!filtered.length) {
        listEl.innerHTML = `<div class="lg-sel-empty">Sin coincidencias</div>`;
        return;
      }
      let curGroup = null;
      filtered.forEach((opt) => {
        const parent = opt.parentElement;
        if (parent && parent.tagName === "OPTGROUP" && parent.label !== curGroup) {
          curGroup = parent.label;
          const gh = document.createElement("div");
          gh.className = "lg-sel-group";
          gh.textContent = curGroup;
          listEl.appendChild(gh);
        }
        const isSel = opt.value === activeSelect.value;
        const dot = actionDotColor(opt.textContent, activeSelect);
        const btn = document.createElement("button");
        btn.type = "button";
        btn.className = "lg-sel-opt" + (isSel ? " active" : "");
        btn.dataset.val = opt.value;
        if (opt.disabled) btn.disabled = true;
        btn.innerHTML = `
          ${dot ? `<i class="lg-sel-dot" style="background:${dot};box-shadow:0 0 8px ${dot}"></i>` : ""}
          <span class="lg-sel-txt">${opt.textContent}</span>
          ${isSel ? `<svg class="lg-sel-chk" viewBox="0 0 24 24"><polyline points="20 6 9 17 4 12"/></svg>` : ""}
        `;
        btn.addEventListener("mousedown", (ev) => {
          ev.preventDefault();
          if (!opt.disabled) commitOption(opt.value);
        });
        listEl.appendChild(btn);
      });
      focusIdx = -1;
      const actEl = listEl.querySelector(".lg-sel-opt.active");
      if (actEl && !q) requestAnimationFrame(() => actEl.scrollIntoView({ block: "nearest" }));
    };

    const openMenuFor = (sel) => {
      if (activeSelect === sel && !menu.classList.contains("hidden")) {
        closeMenu();
        return;
      }
      if (activeSelect) activeSelect.classList.remove("lg-sel-open");
      activeSelect = sel;
      sel.classList.add("lg-sel-open");

      const optCount = sel.options.length;
      const showSearch = optCount >= 10;
      searchWrap.classList.toggle("hidden", !showSearch);
      searchInp.value = "";
      renderOptions("");

      menu.classList.remove("hidden");
      const r = sel.getBoundingClientRect();
      const menuW = Math.max(Math.round(r.width), showSearch ? 240 : 190);
      const maxW = Math.min(360, window.innerWidth - 20);
      const finalW = Math.min(menuW, maxW);
      menu.style.width = `${finalW}px`;

      const menuH = Math.min(menu.scrollHeight || 320, 340);
      const spaceBelow = window.innerHeight - r.bottom - 14;
      const spaceAbove = r.top - 14;
      const openUp = spaceBelow < Math.min(menuH, 230) && spaceAbove > spaceBelow;

      let left = r.left;
      if (left + finalW > window.innerWidth - 12) left = window.innerWidth - finalW - 12;
      if (left < 12) left = 12;
      menu.style.left = `${Math.round(left)}px`;

      if (openUp) {
        const avail = Math.min(340, Math.max(150, spaceAbove - 6));
        menu.style.maxHeight = `${Math.round(avail)}px`;
        menu.style.top = "auto";
        menu.style.bottom = `${Math.round(window.innerHeight - r.top + 6)}px`;
        menu.classList.add("open-up");
      } else {
        const avail = Math.min(340, Math.max(150, spaceBelow - 6));
        menu.style.maxHeight = `${Math.round(avail)}px`;
        menu.style.bottom = "auto";
        menu.style.top = `${Math.round(r.bottom + 6)}px`;
        menu.classList.remove("open-up");
      }

      if (showSearch) setTimeout(() => searchInp.focus(), 10);
    };

    searchInp.addEventListener("input", () => renderOptions(searchInp.value));

    const moveFocus = (dir) => {
      const btns = Array.from(listEl.querySelectorAll(".lg-sel-opt:not(:disabled)"));
      if (!btns.length) return;
      focusIdx = focusIdx < 0 ? (dir > 0 ? 0 : btns.length - 1) : (focusIdx + dir + btns.length) % btns.length;
      btns.forEach((b, i) => b.classList.toggle("kbd-focus", i === focusIdx));
      btns[focusIdx].scrollIntoView({ block: "nearest" });
    };

    document.addEventListener("mousedown", (e) => {
      const sel = e.target.closest?.("select");
      if (sel && !sel.disabled && !sel.multiple && !sel.dataset.nativeSelect) {
        e.preventDefault();
        e.stopPropagation();
        openMenuFor(sel);
        return;
      }
      if (!menu.classList.contains("hidden") && !e.target.closest("#lgSelectMenu")) {
        closeMenu();
      }
    }, true);

    document.addEventListener("keydown", (e) => {
      if (!menu.classList.contains("hidden")) {
        if (e.key === "Escape") { e.preventDefault(); closeMenu(); return; }
        if (e.key === "ArrowDown") { e.preventDefault(); moveFocus(1); return; }
        if (e.key === "ArrowUp") { e.preventDefault(); moveFocus(-1); return; }
        if (e.key === "Enter") {
          const btns = Array.from(listEl.querySelectorAll(".lg-sel-opt:not(:disabled)"));
          const pick = focusIdx >= 0 ? btns[focusIdx] : btns[0];
          if (pick) { e.preventDefault(); commitOption(pick.dataset.val); }
          return;
        }
        return;
      }
      const sel = document.activeElement;
      if (sel && sel.tagName === "SELECT" && !sel.disabled && !sel.multiple && (e.key === " " || e.key === "Enter" || e.key === "ArrowDown")) {
        e.preventDefault();
        openMenuFor(sel);
      }
    });

    window.addEventListener("resize", closeMenu);
    window.addEventListener("scroll", (e) => {
      if (!menu.classList.contains("hidden") && !menu.contains(e.target)) closeMenu();
    }, true);
    window.__openLgSelect = openMenuFor;
  }

  window.addEventListener("DOMContentLoaded", () => {
    mountLiquidGlassSelects();
    mountRailSettingsBtn();
    mountLibraryQuickFilter();
    mountPresetCloudPanel();
    wireTonesAutoLoad();
    ensureNamPlaceholderGrid();
    // Use continuous hardware arc knobs by default to match the physical studio look
    try {
      const p = JSON.parse(localStorage.getItem("gp200_ui_prefs") || "{}");
      if (!p.knobStyle || p.knobStyle === "glyph") {
        p.knobStyle = "hw";
        localStorage.setItem("gp200_ui_prefs", JSON.stringify(p));
      }
      const st = getAppState();
      if (st?.prefs && st.prefs.knobStyle === "glyph") {
        st.prefs.knobStyle = "hw";
      }
    } catch (_) {}
    mountZoomBar();
    mountGridPickerBtn();
    hookInspector();
    mountPcUpdateNotice();
    mountUniversalFileDrop();
    setTimeout(() => {
      const st = getAppState();
      if (st?.prefs && st.prefs.knobStyle === "glyph") {
        st.prefs.knobStyle = "hw";
        callRenderAll();
      }
      hookInspector();
      dressPhysicalInspector();
    }, 650);
  });

  /* ---- PC Native 2-Tier Auto-Updater (Hot-Update + Silent Windows/macOS/Linux) ---- */
  function _fmtBytes(n) {
    const b = Number(n) || 0;
    if (b <= 0) return "";
    if (b < 1024 * 1024) return `${Math.max(1, Math.round(b / 1024))} KB`;
    return `${(b / (1024 * 1024)).toFixed(1)} MB`;
  }

  function openPcUpdateModal(info) {
    let modal = document.getElementById("pcUpdateModal");
    if (modal) modal.remove();

    const modeLabels = {
      hotpatch: "Actualización instantánea · sin reinstalar",
      native: info.platform === "windows"
        ? "Actualización silenciosa nativa · Windows"
        : (info.platform?.startsWith("macos") ? "Actualización automática nativa · macOS" : "Actualización nativa"),
      git: "Actualización directa · Linux",
      portal: "Descarga manual desde el portal",
    };
    const sizeTxt = _fmtBytes(info.downloadSize);
    const modeBadge = (modeLabels[info.mode] || "Actualización disponible") + (sizeTxt ? ` (${sizeTxt})` : "");
    const _esc = (v) => String(v ?? "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
    const rawPortal = String(info.portalUrl || "https://copperchain-labs.github.io/").trim();
    const safePortalUrl = /^https?:\/\//i.test(rawPortal) ? rawPortal : "https://copperchain-labs.github.io/";
    const notesHtml = info.notes
      ? `<div class="pc-upd-notes">${_esc(info.notes).replace(/\n/g, "<br>")}</div>`
      : "";

    modal = document.createElement("div");
    modal.id = "pcUpdateModal";
    modal.className = "pc-upd-backdrop";
    modal.innerHTML = `
      <div class="pc-upd-card" role="dialog" aria-modal="true" aria-label="Actualizar Live Studio">
        <div class="pc-upd-head">
          <div class="pc-upd-icon">
            <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
              <path d="M12 19V5"/><polyline points="5 12 12 5 19 12"/>
            </svg>
          </div>
          <div>
            <h3>Nueva versión de Live Studio</h3>
            <div class="pc-upd-sub">v${_esc(info.currentVersion)} (b${_esc(info.currentBuild)}) → <strong>v${_esc(info.remoteVersion)} (b${_esc(info.remoteBuild)})</strong></div>
          </div>
          <button type="button" class="pc-upd-x" id="pcUpdClose" title="Cerrar">✕</button>
        </div>
        <div class="pc-upd-badge">${_esc(modeBadge)}</div>
        ${notesHtml}
        <div class="pc-upd-progress hidden" id="pcUpdProgBox">
          <div class="pc-upd-bar"><div class="pc-upd-bar-fill" id="pcUpdBarFill" style="width:0%"></div></div>
          <div class="pc-upd-status" id="pcUpdStatusTxt">Preparando actualización...</div>
        </div>
        <div class="pc-upd-err hidden" id="pcUpdErr"></div>
        <div class="pc-upd-actions">
          ${info.canAutoUpdate
            ? `<button type="button" class="pc-upd-btn-primary" id="pcUpdStartBtn">Actualizar ahora</button>`
            : `<a class="pc-upd-btn-primary" href="${_esc(safePortalUrl)}" target="_blank" rel="noopener noreferrer">Abrir portal de descargas</a>`}
          <a class="pc-upd-link" href="${_esc(safePortalUrl)}" target="_blank" rel="noopener noreferrer">Descarga manual</a>
          <button type="button" class="pc-upd-btn-ghost" id="pcUpdLaterBtn">Más tarde</button>
        </div>
      </div>
    `;
    document.body.appendChild(modal);

    let pollTimer = null;
    let pollInFlight = false;
    let consecutiveErrs = 0;
    let lastState = "";
    let busy = false;
    const closeModal = () => {
      if (busy) return;
      if (pollTimer) clearInterval(pollTimer);
      modal.remove();
    };
    modal.addEventListener("click", (ev) => { if (ev.target === modal) closeModal(); });
    modal.querySelector("#pcUpdClose")?.addEventListener("click", closeModal);
    modal.querySelector("#pcUpdLaterBtn")?.addEventListener("click", closeModal);

    const startBtn = modal.querySelector("#pcUpdStartBtn");
    const progBox = modal.querySelector("#pcUpdProgBox");
    const barFill = modal.querySelector("#pcUpdBarFill");
    const statusTxt = modal.querySelector("#pcUpdStatusTxt");
    const errBox = modal.querySelector("#pcUpdErr");
    const laterBtn = modal.querySelector("#pcUpdLaterBtn");
    const closeBtn = modal.querySelector("#pcUpdClose");

    const setError = (msg) => {
      busy = false;
      if (pollTimer) { clearInterval(pollTimer); pollTimer = null; }
      if (errBox) { errBox.textContent = msg; errBox.classList.remove("hidden"); }
      if (startBtn) { startBtn.disabled = false; startBtn.textContent = "Reintentar"; }
      if (laterBtn) laterBtn.disabled = false;
      if (closeBtn) closeBtn.disabled = false;
    };

    const pollStatus = async () => {
      if (pollInFlight) return;
      pollInFlight = true;
      try {
        const r = await fetch("/api/app/update-status");
        if (!r.ok) throw new Error(`HTTP ${r.status}`);
        const st = await r.json();
        consecutiveErrs = 0;
        if (!st) return;
        lastState = st.state || "";
        const pct = Math.max(0, Math.min(100, Number(st.percent) || 0));
        if (barFill) barFill.style.width = `${pct}%`;
        const dl = _fmtBytes(st.downloadedBytes);
        const tot = _fmtBytes(st.totalBytes);
        const bytesNote = dl && tot ? ` · ${dl} / ${tot}` : (dl ? ` · ${dl}` : "");
        if (statusTxt) statusTxt.textContent = `${st.message || "Actualizando..."}${st.state === "downloading" ? ` (${pct}%${bytesNote})` : ""}`;

        if (st.state === "ready_reload") {
          if (pollTimer) { clearInterval(pollTimer); pollTimer = null; }
          if (barFill) barFill.style.width = "100%";
          setTimeout(() => { window.location.reload(); }, 900);
        } else if (st.state === "restarting") {
          if (pollTimer) { clearInterval(pollTimer); pollTimer = null; }
          if (barFill) barFill.style.width = "100%";
          if (startBtn) startBtn.textContent = "Reiniciando...";
        } else if (st.state === "error") {
          setError(st.error || st.message || "No se pudo completar la actualización.");
        }
      } catch (err) {
        consecutiveErrs++;
        if (lastState === "restarting") {
          if (pollTimer) { clearInterval(pollTimer); pollTimer = null; }
        } else if (consecutiveErrs >= 12) {
          setError(err?.message || "Se perdió la conexión con el servidor local de actualización.");
        }
      } finally {
        pollInFlight = false;
      }
    };

    startBtn?.addEventListener("click", async () => {
      busy = true;
      consecutiveErrs = 0;
      errBox?.classList.add("hidden");
      progBox?.classList.remove("hidden");
      startBtn.disabled = true;
      startBtn.textContent = "Actualizando...";
      if (laterBtn) laterBtn.disabled = true;
      if (closeBtn) closeBtn.disabled = true;
      try {
        const r = await fetch("/api/app/update-install", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ channel: info.channel || "stable" }),
        });
        const resp = await r.json().catch(() => ({}));
        if (!r.ok || !resp || resp.ok === false || resp.error) {
          setError(resp?.error || `Error al iniciar actualización (HTTP ${r.status}).`);
          return;
        }
        pollTimer = setInterval(pollStatus, 350);
        void pollStatus();
      } catch (e) {
        setError(e?.message || "Error de conexión local.");
      }
    });
  }

  window.openPcUpdateModal = openPcUpdateModal;
  window.checkPcUpdatesNow = async function (channel = "stable") {
    try {
      const r = await fetch(`/api/app/update-check?force=1&channel=${encodeURIComponent(channel)}`);
      if (!r.ok) throw new Error(`HTTP ${r.status}`);
      const res = await r.json();
      if (res && res.offline) {
        window.toast?.("Sin conexión para consultar actualizaciones.", "err");
        return res;
      }
      if (res && res.updateAvailable) {
        openPcUpdateModal(res);
      } else {
        window.toast?.(`Live Studio v${res?.currentVersion || "2.0.0"} (b${res?.currentBuild || ""}) ya está al día.`, "ok");
      }
      return res;
    } catch (e) {
      window.toast?.(e?.message || "No se pudo consultar actualizaciones.", "err");
      return null;
    }
  };

  function mountPcUpdateNotice() {
    setTimeout(async () => {
      try {
        const res = await fetch("/api/app/update-check").then((r) => r.json());
        if (!res || !res.updateAvailable) return;
        const bar = document.querySelector(".top-actions, .hdr-actions, header .row-gap");
        if (!bar || document.getElementById("pcUpdatePill")) return;
        const btn = document.createElement("button");
        btn.type = "button";
        btn.id = "pcUpdatePill";
        btn.className = "pc-update-pill";
        btn.title = `Disponible v${res.remoteVersion} (build ${res.remoteBuild}) · Tu versión: v${res.currentVersion} (build ${res.currentBuild})`;
        btn.textContent = res.mode === "hotpatch"
          ? `↑ Actualizar rápido v${res.remoteVersion}`
          : `↑ Actualizar v${res.remoteVersion}`;
        btn.addEventListener("click", () => openPcUpdateModal(res));
        bar.insertBefore(btn, bar.firstChild);
      } catch (_) {}
    }, 2200);
  }

  /* ---- PC Universal Drag & Drop (.prst / .gpscene / .nam / .wav / .bin) ---- */
  function mountUniversalFileDrop() {
    if (document.getElementById("pcUniversalDropOverlay")) return;
    const ov = document.createElement("div");
    ov.id = "pcUniversalDropOverlay";
    ov.className = "pc-drop-overlay";
    ov.innerHTML = `
      <div class="pc-drop-card">
        <svg width="42" height="42" viewBox="0 0 24 24" fill="none" stroke="#e3a857" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
          <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/>
          <polyline points="17 8 12 3 7 8"/>
          <line x1="12" y1="3" x2="12" y2="15"/>
        </svg>
        <strong>Soltá tu archivo en Live Studio</strong>
        <span>Se detecta automáticamente el tipo y se carga en su sección</span>
        <div class="pc-drop-chips"><em>.prst</em><em>.gpscene</em><em>.nam</em><em>.clo / .snt</em><em>.wav (IR)</em><em>.bin (FW)</em></div>
      </div>
    `;
    document.body.appendChild(ov);

    let dragDepth = 0;
    const hasFiles = (e) => Array.from(e.dataTransfer?.types || []).includes("Files");
    const hide = () => { dragDepth = 0; ov.classList.remove("visible"); };

    window.addEventListener("dragenter", (e) => {
      if (!hasFiles(e)) return;
      e.preventDefault();
      dragDepth++;
      ov.classList.add("visible");
    });
    window.addEventListener("dragover", (e) => {
      if (!hasFiles(e)) return;
      e.preventDefault();
      if (e.dataTransfer) e.dataTransfer.dropEffect = "copy";
    });
    window.addEventListener("dragleave", (e) => {
      if (!hasFiles(e)) return;
      dragDepth = Math.max(0, dragDepth - 1);
      if (dragDepth === 0) ov.classList.remove("visible");
    });
    window.addEventListener("drop", async (e) => {
      if (!hasFiles(e)) return;
      e.preventDefault();
      hide();
      const file = e.dataTransfer?.files?.[0];
      if (!file) return;
      const low = (file.name || "").toLowerCase();
      const toB64 = async (f) => {
        const ab = await f.arrayBuffer();
        const bytes = new Uint8Array(ab);
        let bin = "";
        for (let i = 0; i < bytes.length; i += 0x8000) {
          bin += String.fromCharCode(...bytes.subarray(i, i + 0x8000));
        }
        return btoa(bin);
      };
      const feedInput = (inputId, tabName) => {
        if (tabName) document.querySelector(`.tab[data-tab="${tabName}"]`)?.click();
        const inp = document.getElementById(inputId);
        if (!inp) return false;
        const dt = new DataTransfer();
        dt.items.add(file);
        inp.files = dt.files;
        inp.dispatchEvent(new Event("change", { bubbles: true }));
        return true;
      };
      try {
        if (low.endsWith(".prst")) {
          if (feedInput("offImportFile", "editor")) window.toast?.(`✓ Preset enviado a Librería Offline: ${file.name}`, "ok");
        } else if (low.endsWith(".zip")) {
          const b64 = await toB64(file);
          const res = await getAppApi()("/api/preset/import-pack", {
            method: "POST",
            body: { filename: file.name, contentBase64: b64, openNow: true },
          });
          if (res?.state) {
            getAppState().device = res.state;
            callRenderAll();
            document.querySelector('.tab[data-tab="editor"]')?.click();
          }
          const parts = [res?.presetFile && "Preset .prst", res?.sceneFile && "Escenas .gpscene"].filter(Boolean).join(" + ");
          window.toast?.(`✓ Pack importado (${parts || file.name})`, "ok");
        } else if (low.endsWith(".gpscene")) {
          const b64 = await toB64(file);
          await getAppApi()("/api/scenes/library/save", { method: "POST", body: { filename: file.name, contentBase64: b64 } });
          if (getAppState()?.device?.connected && !getAppState()?.device?.offlineMode) {
            feedInput("sceneImportFile", "editor");
          }
          window.toast?.(`✓ Escenas guardadas en carpeta scenes/: ${file.name}`, "ok");
        } else if (low.endsWith(".nam")) {
          const b64 = await toB64(file);
          await getAppApi()("/api/nam/library/save", { method: "POST", body: { filename: file.name, contentBase64: b64 } });
          document.querySelector('.tab[data-tab="nam"]')?.click();
          window.toast?.(`✓ Captura NAM guardada en nam-library/: ${file.name}`, "ok");
        } else if (low.endsWith(".wav") || low.endsWith(".ir")) {
          const b64 = await toB64(file);
          await getAppApi()("/api/ir/library/save", { method: "POST", body: { filename: file.name, contentBase64: b64 } });
          document.querySelector('.tab[data-tab="nam"]')?.click();
          window.toast?.(`✓ Impulso IR guardado en ir-library/: ${file.name}`, "ok");
        } else if (low.endsWith(".clo") || low.endsWith(".snt") || low.endsWith(".snaptone")) {
          const b64 = await toB64(file);
          await getAppApi()("/api/snaptone/library/save", { method: "POST", body: { filename: file.name, contentBase64: b64 } });
          window.toast?.(`✓ Snaptone guardado en snaptone-library/: ${file.name}`, "ok");
        } else if (low.endsWith(".bin")) {
          document.querySelector('.tab[data-tab="firmware"]')?.click();
          document.querySelector('.fw-source-card[data-fwmode="manual"]')?.click();
          setTimeout(() => {
            if (feedInput("fwFlashFileInput", null)) window.toast?.(`Verificando firmware: ${file.name}`, "ok");
          }, 120);
        } else {
          window.toast?.(`Formato no reconocido (${file.name}). Usá .prst, .gpscene, .nam, .clo/.snt, .wav o .bin.`, "error");
        }
      } catch (err) {
        window.toast?.(err.message || `Error importando ${file.name}`, "error");
      }
    });
  }
})();
