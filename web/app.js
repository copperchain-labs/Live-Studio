/* GP-200 Mod Studio v2 · Linux Frontend (100% Offline Local) */
const UI_ICONS = {
  save: '<path d="M19 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11l5 5v11a2 2 0 0 1-2 2z"/><polyline points="17 21 17 13 7 13 7 21"/><polyline points="7 3 7 8 15 8"/>',
  bolt: '<polygon points="13 2 4 14 11 14 10 22 20 10 13 10 13 2"/>',
  edit: '<path d="M12 20h9"/><path d="M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4z"/>',
  eq: '<path d="M3 16c2.5 0 3.5-8 6-8s3.5 10 6 10 3.5-6 6-6"/>',
  hotspot: '<circle cx="12" cy="12" r="2"/><path d="M16.2 7.8a6 6 0 0 1 0 8.4"/><path d="M7.8 16.2a6 6 0 0 1 0-8.4"/><path d="M19.1 4.9a10 10 0 0 1 0 14.2"/><path d="M4.9 19.1a10 10 0 0 1 0-14.2"/>',
  stop: '<rect x="6" y="6" width="12" height="12" rx="2"/>',
  upload: '<path d="M12 16V4"/><polyline points="7 9 12 4 17 9"/><path d="M4 19h16"/>',
  alert: '<path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/><line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/>',
  gear: '<circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 1 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 1 1-4 0v-.09a1.65 1.65 0 0 0-1-1.51 1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 1 1-2.83-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 1 1 0-4h.09a1.65 1.65 0 0 0 1.51-1 1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 1 1 2.83-2.83l.06.06a1.65 1.65 0 0 0 1.82.33h.01a1.65 1.65 0 0 0 1-1.51V3a2 2 0 1 1 4 0v.09a1.65 1.65 0 0 0 1 1.51h.01a1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 1 1 2.83 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82v.01a1.65 1.65 0 0 0 1.51 1H21a2 2 0 1 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z"/>',
  star: '<polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/>',
  trash: '<polyline points="3 6 5 6 21 6"/><path d="M19 6l-1 14a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2L5 6"/><path d="M10 11v6"/><path d="M14 11v6"/><path d="M9 6V4a1 1 0 0 1 1-1h4a1 1 0 0 1 1 1v2"/>',
  loader: '<path d="M21 12a9 9 0 1 1-6.219-8.56"/>',
};
function uiIco(name, extraCls = "") {
  const cls = extraCls ? `ui-ico ${extraCls}` : "ui-ico";
  return `<svg class="${cls}" viewBox="0 0 24 24">${UI_ICONS[name] || ""}</svg>`;
}

/* Reusable Liquid Glass Confirmation Dialog (PC) */
window.showConfirmModal = function showConfirmModal({
  title = "Confirmar acción",
  message = "¿Querés continuar?",
  detail = "",
  confirmLabel = "Eliminar",
  cancelLabel = "Cancelar",
  danger = true,
} = {}) {
  const modal = document.getElementById("lsConfirmModal");
  if (!modal) return Promise.resolve(window.confirm(`${title}\n\n${detail ? detail + "\n" : ""}${message}`));
  const titleEl = document.getElementById("lsConfirmTitle");
  const msgEl = document.getElementById("lsConfirmMsg");
  const detEl = document.getElementById("lsConfirmDetail");
  const okBtn = document.getElementById("lsConfirmOk");
  const cancelBtn = document.getElementById("lsConfirmCancel");
  const icoEl = document.getElementById("lsConfirmIco");

  titleEl.textContent = title;
  msgEl.textContent = message;
  if (detail) {
    detEl.textContent = detail;
    detEl.classList.remove("hidden");
  } else {
    detEl.textContent = "";
    detEl.classList.add("hidden");
  }
  okBtn.textContent = confirmLabel;
  cancelBtn.textContent = cancelLabel;
  okBtn.classList.toggle("danger", !!danger);
  okBtn.classList.toggle("btn-primary", !danger);
  if (icoEl) {
    icoEl.classList.toggle("danger", !!danger);
    icoEl.innerHTML = danger
      ? `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/><line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/></svg>`
      : `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><polyline points="9 12 11 14 15 10"/></svg>`;
  }

  modal.classList.remove("hidden");
  return new Promise((resolve) => {
    let settled = false;
    const finish = (val) => {
      if (settled) return;
      settled = true;
      modal.classList.add("hidden");
      okBtn.removeEventListener("click", onOk);
      cancelBtn.removeEventListener("click", onCancel);
      modal.removeEventListener("click", onBackdrop);
      document.removeEventListener("keydown", onKey);
      resolve(val);
    };
    const onOk = () => finish(true);
    const onCancel = () => finish(false);
    const onBackdrop = (ev) => { if (ev.target === modal) finish(false); };
    const onKey = (ev) => {
      if (ev.key === "Escape") { ev.preventDefault(); finish(false); }
      else if (ev.key === "Enter") { ev.preventDefault(); finish(true); }
    };
    okBtn.addEventListener("click", onOk);
    cancelBtn.addEventListener("click", onCancel);
    modal.addEventListener("click", onBackdrop);
    document.addEventListener("keydown", onKey);
    requestAnimationFrame(() => cancelBtn.focus());
  });
};

const FAMILY_ACCENT = {
  PRE: "#3b82f6", WAH: "#8b5cf6", DST: "#f97316", AMP: "#ef4444",
  NR: "#64748b", CAB: "#d97706", EQ: "#22c55e", MOD: "#06b6d4",
  DLY: "#6366f1", RVB: "#14b8a6", VOL: "#94a3b8", NAM: "#f59e0b",
};

/* Exact 20 CopperChain Color Accents (each works in Dark Glass & Light Glass!) */
const THEME_DEFS = [
  { id: "onstage-blue",      name: "Azul Escenario",    sub: "CopperChain", bg: "#0f1113", s1: "#181a1d", fg: "#f5f7fa", red: "#1a8cff" },
  { id: "fuego-altar",       name: "Fuego de Altar",    sub: "CopperChain", bg: "#0f1113", s1: "#181a1d", fg: "#f5f7fa", red: "#f59e0b" },
  { id: "obsidiana-carmesi", name: "Obsidiana Carmesí", sub: "CopperChain", bg: "#0f1113", s1: "#181a1d", fg: "#f5f7fa", red: "#e11d48" },
  { id: "cobalto-nocturno",  name: "Cobalto Nocturno",  sub: "CopperChain", bg: "#0f1113", s1: "#181a1d", fg: "#f5f7fa", red: "#3b82f6" },
  { id: "noche-carmesi",     name: "Noche Carmesí",     sub: "Clásico",     bg: "#050507", s1: "#0e0e11", fg: "#f5f5f7", red: "#d71921" },
  { id: "escenario-polar",   name: "Escenario Polar",   sub: "CopperChain", bg: "#0f1113", s1: "#181a1d", fg: "#f5f7fa", red: "#38bdf8" },
  { id: "brasas-vivo",       name: "Brasas del Vivo",   sub: "CopperChain", bg: "#0f1113", s1: "#181a1d", fg: "#f5f7fa", red: "#f97316" },
  { id: "consola-esmeralda", name: "Consola Esmeralda", sub: "CopperChain", bg: "#0f1113", s1: "#181a1d", fg: "#f5f7fa", red: "#10b981" },
  { id: "horizonte-neon",    name: "Horizonte Neón",    sub: "CopperChain", bg: "#0f1113", s1: "#181a1d", fg: "#f5f7fa", red: "#06b6d4" },
  { id: "acustica-indigo",   name: "Acústica Índigo",   sub: "CopperChain", bg: "#0f1113", s1: "#181a1d", fg: "#f5f7fa", red: "#6366f1" },
  { id: "atmosfera-violeta", name: "Atmósfera Violeta", sub: "CopperChain", bg: "#0f1113", s1: "#181a1d", fg: "#f5f7fa", red: "#a855f7" },
  { id: "bruma-nordica",     name: "Bruma Nórdica",     sub: "CopperChain", bg: "#0f1113", s1: "#181a1d", fg: "#f5f7fa", red: "#67b7d1" },
  { id: "pergamino-vintage", name: "Pergamino Vintage", sub: "Clásico",     bg: "#f1eadc", s1: "#fdfaf2", fg: "#1f1914", red: "#c2410c" },
  { id: "rosa-neon",         name: "Rosa Neón",         sub: "CopperChain", bg: "#0f1113", s1: "#181a1d", fg: "#f5f7fa", red: "#ec4899" },
  { id: "menta-electrica",   name: "Menta Eléctrica",   sub: "CopperChain", bg: "#0f1113", s1: "#181a1d", fg: "#f5f7fa", red: "#2dd4bf" },
  { id: "oro-estudio",       name: "Oro Estudio",       sub: "CopperChain", bg: "#0f1113", s1: "#181a1d", fg: "#f5f7fa", red: "#eab308" },
  { id: "lavanda-estelar",   name: "Lavanda Estelar",   sub: "CopperChain", bg: "#0f1113", s1: "#181a1d", fg: "#f5f7fa", red: "#c084fc" },
  { id: "lima-stage",        name: "Lima Stage",        sub: "CopperChain", bg: "#0f1113", s1: "#181a1d", fg: "#f5f7fa", red: "#84cc16" },
  { id: "coral-sunset",      name: "Coral Sunset",      sub: "CopperChain", bg: "#0f1113", s1: "#181a1d", fg: "#f5f7fa", red: "#fb7185" },
  { id: "turquesa-abismo",   name: "Turquesa Abismo",   sub: "CopperChain", bg: "#0f1113", s1: "#181a1d", fg: "#f5f7fa", red: "#14b8a6" },
  { id: "titanio-puro",      name: "Titanio Puro",      sub: "CopperChain", bg: "#0f1113", s1: "#181a1d", fg: "#f5f7fa", red: "#94a3b8" },
];
const VALID_THEMES = THEME_DEFS.map((t) => t.id);
const LEGACY_THEME_MAP = {
  "nux-quicktone": "consola-esmeralda",
  "studio-amber": "fuego-altar",
  "glyph-dark": "obsidiana-carmesi",
  "glyph-color": "cobalto-nocturno",
  "glyph-light": "onstage-blue",
  "gp200-hw": "escenario-polar",
  "line6-helix": "brasas-vivo",
  "neural-qc": "horizonte-neon",
  "boss-bts": "acustica-indigo",
  "cyber-neon": "atmosfera-violeta",
  "nord-frost": "bruma-nordica",
  "boutique-cream": "pergamino-vintage",
  "bosque-profundo": "consola-esmeralda",
  "atardecer-coral": "coral-sunset",
  "medianoche-oro": "oro-estudio",
  "rubi-nocturno": "obsidiana-carmesi",
  "oceano-abismo": "turquesa-abismo",
  "lavanda-suave": "lavanda-estelar",
  "grafito-puro": "titanio-puro",
};

const PANEL_META = {
  preset: { name: "Barra de Preset", sub: "Selector, Nombre, Vol, BPM, TAP, A/B, Guardar" },
  scenes: { name: "Barra de Escenas", sub: "BASE, Escenas A–D, Capturar y .gpscene" },
  chain: { name: "Cadena de Señal", sub: "11 bloques arrastrables, Monitor DSP y Dual Chain" },
  inspector: { name: "Inspector & Perillas", sub: "Pedal grande, Perillas y Ficha Técnica" },
};
const DEFAULT_PANEL_ORDER = ["preset", "scenes", "chain", "inspector"];

const DEFAULT_ACCENT_ID = "pergamino-vintage";
const DEFAULT_PREFS = {
  theme: DEFAULT_ACCENT_ID,
  darkMode: true,
  accent: "",
  knobStyle: "hw",
  pedalStyle: "realistic",
  font: "grotesk",
  radius: "round",
  density: "normal",
  fitScreen: true,
  showGearInfo: false,
  showScenes: true,
  showDsp: true,
  ambientGlow: false,
  panelOrder: [...DEFAULT_PANEL_ORDER],
  fsColors: ["", "", "", "", "", "", "", ""],
};

function loadUiPrefs() {
  try {
    const raw = JSON.parse(localStorage.getItem("gp200_ui_prefs") || "{}");
    const legacyTheme = localStorage.getItem("gp200_theme");
    const merged = { ...DEFAULT_PREFS, ...raw };
    if (typeof raw.darkMode !== "boolean") {
      const prev = raw.theme || legacyTheme || "";
      merged.darkMode = !(prev === "glyph-light" || prev === "boutique-cream");
    }
    merged.theme = DEFAULT_ACCENT_ID;
    merged.accent = "";
    if (!["hw", "classic"].includes(merged.knobStyle)) merged.knobStyle = "hw";
    merged.pedalStyle = "realistic";
    if (!Array.isArray(merged.fsColors) || merged.fsColors.length !== 8) merged.fsColors = [...DEFAULT_PREFS.fsColors];
    if (
      !Array.isArray(merged.panelOrder) ||
      merged.panelOrder.length !== DEFAULT_PANEL_ORDER.length ||
      !DEFAULT_PANEL_ORDER.every((k) => merged.panelOrder.includes(k))
    ) {
      merged.panelOrder = [...DEFAULT_PANEL_ORDER];
    }
    return merged;
  } catch (_) {
    return { ...DEFAULT_PREFS, panelOrder: [...DEFAULT_PANEL_ORDER], fsColors: [...DEFAULT_PREFS.fsColors] };
  }
}

const initialPrefs = loadUiPrefs();

const state = {
  catalog: null,
  device: null,
  settings: null,
  selectedModule: 3,
  theme: initialPrefs.theme,
  prefs: initialPrefs,
  namSlots: [],
  paramTimers: {},
  eqTimers: {},
  presetCache: {}, // slot -> device snapshot
  sceneCache: {},
  presetNames: {}, // slot -> name
  currentSlot: 0,
  userIrs: [],
  lastIrCurve: [],
  copiedBlock: null,
  undoStack: [],
  redoStack: [],
  abActive: "A",
  abBanks: { A: null, B: null },
  autoSync: true,
  autoSyncTimer: null,
  lastPollFp: null,
  tapTimes: [],
  isDraggingKnob: false,
  dcBusy: false,
  dcFxDirty: false,
  dcFxPreview: null,
  libBackupTimer: null,
  uiRevision: 0,
  remoteEnabled: false,
  remoteSyncTimer: null,
};

function isLightTheme() {
  return document.body?.classList?.contains("light-mode") || state.prefs.darkMode === false;
}

function pedalArtMode() {
  if (state.prefs.pedalStyle && state.prefs.pedalStyle !== "auto") return state.prefs.pedalStyle;
  return "realistic";
}

function activeKnobStyle() {
  return state.prefs.knobStyle === "classic" ? "classic" : "hw";
}

function currentAccentHex() {
  try {
    const v = getComputedStyle(document.body).getPropertyValue("--accent").trim();
    if (v) return v;
  } catch (_) {}
  return state.prefs.accent || "#10b981";
}

function saveUiPrefs() {
  localStorage.setItem("gp200_ui_prefs", JSON.stringify(state.prefs));
  localStorage.setItem("gp200_theme", state.prefs.theme);
}

function updateThemePickerUi() {
  const qBtn = $("btnQuickColorMode");
  if (qBtn) {
    const isLight = state.prefs.darkMode === false;
    qBtn.innerHTML = isLight
      ? `<svg class="ui-ico" viewBox="0 0 24 24"><path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/></svg><span>Oscuro</span>`
      : `<svg class="ui-ico" viewBox="0 0 24 24"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M6.34 17.66l-1.41 1.41M19.07 4.93l-1.41 1.41"/></svg><span>Claro</span>`;
    qBtn.title = isLight ? "Cambiar a Modo Oscuro" : "Cambiar a Modo Claro";
  }
}

function renderThemePickerMenu() {}
function openThemePicker() {}
function closeThemePicker() {}

function applyPrefs(rerender = true) {
  const pr = state.prefs;
  pr.theme = DEFAULT_ACCENT_ID;
  state.theme = DEFAULT_ACCENT_ID;
  document.body.removeAttribute("data-theme");
  document.body.dataset.accent = DEFAULT_ACCENT_ID;
  document.body.classList.toggle("light-mode", pr.darkMode === false);
  document.body.classList.add("glass-mode");
  document.body.dataset.font = pr.font || "doto";
  document.body.dataset.radius = pr.radius || "round";
  document.body.dataset.density = pr.density || "normal";
  document.body.dataset.fit = pr.fitScreen ? "1" : "0";
  document.body.dataset.glow = pr.ambientGlow ? "1" : "0";
  document.body.dataset.hideGearinfo = pr.showGearInfo ? "0" : "1";
  document.body.dataset.hideScenes = pr.showScenes === false ? "1" : "0";
  document.body.dataset.hideDsp = pr.showDsp ? "0" : "1";
  const uiScale = Math.max(75, Math.min(130, Number(pr.uiScale) || 100));
  pr.uiScale = uiScale;
  if (window.webkit?.messageHandlers?.setZoom) {
    document.documentElement.style.zoom = "";
    document.body.style.zoom = "";
    try { window.webkit.messageHandlers.setZoom.postMessage(uiScale / 100); } catch (_) {}
  } else {
    document.documentElement.style.zoom = "";
    document.body.style.zoom = uiScale === 100 ? "" : String(uiScale / 100);
  }
  if ($("uiScaleSlider")) $("uiScaleSlider").value = String(uiScale);
  if ($("uiScaleVal")) $("uiScaleVal").textContent = `${uiScale}%`;
  if (!document.body.dataset.activeTab) document.body.dataset.activeTab = "editor";
  if (rerender && state.settings?.eqMap) requestAnimationFrame(() => drawEqSvg(state.settings.eqMap));

  if ($("btnToggleGearInfo")) {
    $("btnToggleGearInfo").textContent = pr.showGearInfo ? "ℹ Ficha ▴" : "ℹ Ficha ▾";
  }

  // Apply custom vertical order of editor panels
  const order = pr.panelOrder || DEFAULT_PANEL_ORDER;
  order.forEach((key, idx) => {
    const el = document.querySelector(`#tab-editor [data-panel="${key}"]`);
    if (el) el.style.order = String(idx + 1);
  });

  // Never force a hardcoded --red override; let each of the 20 themes control its own full palette like Android
  document.body.style.removeProperty("--red");

  saveUiPrefs();
  updateThemePickerUi();
  syncNativeWindowTitlebar(pr.darkMode !== false);

  if (rerender) {
    if (state.device) renderAll();
    if (state.settings) renderGlobalSettings();
    if (state.lastIrCurve.length) drawIrCurveSvg(state.lastIrCurve);
  }
  requestAnimationFrame(positionInspectorPointer);
}

let _lastTitlebarSig = "";
function _cssColorToHex(val, fallback) {
  const s = String(val || "").trim();
  if (/^#[0-9a-fA-F]{6}$/.test(s)) return s.toLowerCase();
  if (/^#[0-9a-fA-F]{3}$/.test(s)) {
    return "#" + s[1] + s[1] + s[2] + s[2] + s[3] + s[3];
  }
  const m = s.match(/rgba?\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)/i);
  if (m) {
    const h = (n) => Math.max(0, Math.min(255, Number(n) || 0)).toString(16).padStart(2, "0");
    return `#${h(m[1])}${h(m[2])}${h(m[3])}`;
  }
  return fallback;
}

function syncNativeWindowTitlebar(isDark) {
  try {
    const cs = getComputedStyle(document.body);
    const bg = _cssColorToHex(cs.getPropertyValue("--bg"), isDark ? "#0b0e14" : "#f4f6fa");
    const text = _cssColorToHex(cs.getPropertyValue("--text") || cs.getPropertyValue("--fg"), isDark ? "#eef2ff" : "#141926");
    const accent = _cssColorToHex(cs.getPropertyValue("--accent") || cs.getPropertyValue("--red"), "#c2410c");
    const meta = document.getElementById("metaThemeColor");
    if (meta) meta.setAttribute("content", bg);
    const sig = `${isDark ? 1 : 0}|${bg}|${text}|${accent}`;
    if (sig === _lastTitlebarSig) return;
    _lastTitlebarSig = sig;
    if (window.webkit?.messageHandlers?.setThemeBg) {
      try { window.webkit.messageHandlers.setThemeBg.postMessage(bg); } catch (_) {}
    }
    fetch("/api/window/style", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ dark: !!isDark, bg, text, accent }),
    }).catch(() => {});
  } catch (_) {}
}

function applyTheme(_themeId, rerender = true) {
  state.prefs.theme = DEFAULT_ACCENT_ID;
  applyPrefs(rerender);
}

function resetToneHistory() {
  state.undoStack = [];
  state.redoStack = [];
  state.abActive = "A";
  state.abBanks = { A: null, B: null };
  updateUndoButtons();
  updateAbUi();
}

function rememberSnapshot(dev) {
  if (!dev) return;
  if (typeof dev.uiRevision === "number" && dev.uiRevision > (state.uiRevision || 0)) {
    state.uiRevision = dev.uiRevision;
  }
  if (!dev.preset || dev.offlineMode) return;
  const slot = dev.preset.index;
  const clone = JSON.parse(JSON.stringify(dev));
  state.presetCache[slot] = clone;
}

const $ = (id) => document.getElementById(id);

function toast(msg, kind = "") {
  const el = $("toast");
  let raw = String(msg || "");
  if (/\/dev\/snd\/midi|USB-MIDI \(/i.test(raw)) {
    raw = "Conectá tu GP-200 por USB.";
  }
  const txt = window.LiveStudioI18n ? window.LiveStudioI18n.t(raw) : raw;
  el.textContent = txt;
  el.className = "toast " + kind;
  clearTimeout(el._t);
  el._t = setTimeout(() => el.classList.add("hidden"), 3800);
}

async function api(path, opts = {}) {
  const timeoutMs = Number(opts.timeout || (path.includes("/upload") || path.includes("/backup") || path.includes("/organize") || path.includes("/firmware") ? 45000 : 22000));
  const ctrl = typeof AbortController === "function" ? new AbortController() : null;
  const timer = ctrl ? setTimeout(() => ctrl.abort(), timeoutMs) : null;
  try {
    const res = await fetch(path, {
      headers: { "Content-Type": "application/json" },
      ...opts,
      signal: opts.signal || (ctrl ? ctrl.signal : undefined),
      body: opts.body ? JSON.stringify(opts.body) : undefined,
    });
    let data = {};
    try { data = await res.json(); } catch (_) { data = { error: `HTTP ${res.status}` }; }
    if (!res.ok || (data.error && !opts.allowErrorField)) throw new Error(data.error || `HTTP ${res.status}`);
    if (!path.startsWith("/api/sync/version") && data && typeof data.uiRevision === "number" && data.uiRevision > (state.uiRevision || 0)) {
      state.uiRevision = data.uiRevision;
    }
    // Auto-flag live preset dirty on mutating tone endpoints, clear on select/save
    if ((opts.method || "").toUpperCase() === "POST") {
      if (
        path === "/api/effect/param" ||
        path === "/api/effect/bypass" ||
        path === "/api/effect/algorithm" ||
        path === "/api/effect/paste" ||
        path === "/api/chain/order" ||
        path === "/api/chain/dual" ||
        path === "/api/chain/dual-move" ||
        path === "/api/preset/general"
      ) {
        markLivePresetDirty(true);
      } else if (path === "/api/preset/select" || path === "/api/preset/save") {
        markLivePresetDirty(false);
      }
    }
    return data;
  } catch (err) {
    if (err && err.name === "AbortError") throw new Error("Tiempo de espera agotado comunicando con la GP-200.");
    throw err;
  } finally {
    if (timer) clearTimeout(timer);
  }
}

let _pcLiveDirty = false;
function markLivePresetDirty(dirty) {
  const isOff = !!state.device?.offlineMode;
  _pcLiveDirty = !!dirty && !isOff && !!state.device?.connected;
  const revBtn = $("btnRevertPreset");
  if (revBtn) revBtn.classList.toggle("hidden", !_pcLiveDirty);
  const saveBtn = $("btnSavePreset");
  if (saveBtn && !isOff) {
    const baseTxt = saveBtn.textContent.replace(/^\s*●\s*/, "").trim() || "Guardar en GP-200";
    saveBtn.innerHTML = `${uiIco("save")} ${_pcLiveDirty ? "● " : ""}${escHtml(baseTxt)}`;
  }
}

let _pcMissingDepTargetMod = null;
let _pcMissingDepSlotKey = "";
let _pcNamUsedSet = null;
let _pcIrUsedSet = null;
let _pcDepCacheAt = 0;

async function refreshMissingDepsCacheIfNeeded() {
  if (!state.device?.connected || state.device?.offlineMode || state.device?.demoMode) return;
  if (Date.now() - _pcDepCacheAt < 25000 && _pcNamUsedSet && _pcIrUsedSet) return;
  _pcDepCacheAt = Date.now();
  try {
    const [nams, irs] = await Promise.all([
      api("/api/nam/slots", { timeout: 6000 }).catch(() => null),
      api("/api/ir/slots", { timeout: 6000 }).catch(() => null),
    ]);
    if (nams && Array.isArray(nams.slots)) {
      _pcNamUsedSet = new Set(nams.slots.filter((s) => s.used).map((s) => Number(s.index)));
    }
    if (irs && Array.isArray(irs.slots)) {
      _pcIrUsedSet = new Set(irs.slots.filter((s) => s.used).map((s) => Number(s.slot)));
    }
    checkMissingNamIrDeps();
  } catch (_) {}
}

function checkMissingNamIrDeps() {
  const banner = $("missingDepsBanner");
  const txt = $("missingDepsText");
  if (!banner || !txt) return;
  const p = state.device?.preset;
  if (!p || !Array.isArray(p.effects) || !state.device?.connected) {
    banner.classList.add("hidden");
    return;
  }
  const missing = [];
  let firstMod = null;
  p.effects.forEach((ef) => {
    if (!ef || !ef.enabled) return;
    // Check NAM (family 11, ordinal 0..31)
    if (Number(ef.family) === 11 && !ef.isNone && Number(ef.ordinal) >= 0 && Number(ef.ordinal) < 32) {
      if (_pcNamUsedSet && !_pcNamUsedSet.has(Number(ef.ordinal))) {
        missing.push(`NAM ${String(Number(ef.ordinal) + 1).padStart(2, "0")} vacío`);
        if (firstMod === null) firstMod = Number(ef.module);
      }
    }
    // Check User IR (family 5 = CAB; User IR native codes are 0x0A100000..0x0A100013 or named "IR 01" / "User IR 01")
    if (Number(ef.family) === 5 && !ef.isNone && _pcIrUsedSet) {
      const efCode = Number(ef.code || ef.nativeCode || 0) >>> 0;
      let irIdx = -1;
      if (efCode >= 0x0A100000 && efCode < 0x0A100014) {
        irIdx = efCode - 0x0A100000;
      } else {
        const mIr = String(ef.algorithmName || "").match(/(?:User\s*)?IR\s*0*(\d+)/i);
        if (mIr) irIdx = Number(mIr[1]) - 1;
      }
      if (irIdx >= 0 && irIdx < 20 && !_pcIrUsedSet.has(irIdx)) {
        missing.push(`User IR ${String(irIdx + 1).padStart(2, "0")} vacío`);
        if (firstMod === null) firstMod = Number(ef.module);
      }
    }
  });
  const key = `${p.index}:${missing.join(",")}`;
  if (!missing.length) {
    banner.classList.add("hidden");
    _pcMissingDepTargetMod = null;
    return;
  }
  if (_pcMissingDepSlotKey === key && banner.dataset.dismissed === "1") return;
  _pcMissingDepSlotKey = key;
  banner.dataset.dismissed = "0";
  _pcMissingDepTargetMod = firstMod;
  txt.textContent = `Este preset referencia ${missing.join(" y ")} en tu GP-200 (puede sonar sin señal hasta elegir otro).`;
  banner.classList.remove("hidden");
}

async function saveUrlWithFolderPicker(url, suggestedName, opts = {}) {
  const cleanName = String(suggestedName || "GP200_Backup.zip").replace(/[\\/]/g, "_");
  const desc = opts.desc || (cleanName.toLowerCase().endsWith(".zip") ? "Respaldo GP-200 (.zip)" : "Preset GP-200 (.prst)");
  const mime = opts.mime || (cleanName.toLowerCase().endsWith(".zip") ? "application/zip" : "application/octet-stream");
  const ext = opts.ext || (cleanName.toLowerCase().endsWith(".zip") ? ".zip" : ".prst");

  // Open native Save-As / Folder Picker FIRST (must be within user gesture!) on Chromium/Edge
  let fileHandle = null;
  if (typeof window.showSaveFilePicker === "function") {
    try {
      fileHandle = await window.showSaveFilePicker({
        suggestedName: cleanName,
        types: [{ description: desc, accept: { [mime]: [ext] } }],
      });
    } catch (err) {
      if (err && err.name === "AbortError") return false;
      fileHandle = null;
    }
  }

  toast(`Preparando ${cleanName}...`);
  const res = await fetch(url);
  if (!res.ok) {
    let errMsg = `HTTP ${res.status}`;
    try { const j = await res.json(); if (j.error) errMsg = j.error; } catch (_) {}
    throw new Error(errMsg);
  }
  const blob = await res.blob();

  if (fileHandle) {
    const writable = await fileHandle.createWritable();
    await writable.write(blob);
    await writable.close();
    toast(`✓ Guardado: ${fileHandle.name}`, "ok");
    return true;
  }

  // Fallback for browsers without File System Access API
  const objUrl = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = objUrl;
  a.download = cleanName;
  a.style.display = "none";
  document.body.appendChild(a);
  a.click();
  setTimeout(() => { a.remove(); URL.revokeObjectURL(objUrl); }, 8000);
  toast(`✓ Descargado: ${cleanName}`, "ok");
  return true;
}
window.saveUrlWithFolderPicker = saveUrlWithFolderPicker;

function slotLabel(slot) {
  return `${String(Math.floor(slot / 4) + 1).padStart(2, "0")}-${String.fromCharCode(65 + (slot % 4))}`;
}

/* ==================== ADAPTIVE KNOB COMPONENT (Glyph Dot-Ring / GP-200 Hardware Arc) ==================== */
function createRotaryKnob({ label, value, min, max, step, defaultVal, unit = "", color = "#f2f2f2", onChange, onCommit }) {
  const cell = document.createElement("div");
  cell.className = "knob-cell";

  let cur = Number(value);
  const decimals = step < 1 ? 1 : 0;
  const cx = 46, cy = 46, r = 36;
  const startDeg = -135, sweepDeg = 270;
  const theme = state.theme;
  const knobMode = activeKnobStyle();
  const isLight = isLightTheme();
  const customAcc = state.prefs.accent;

  const wrap = document.createElement("div");
  wrap.className = "knob-svg-wrap";
  wrap.title = "Arrastrá arriba/abajo o usá la rueda · Doble click = reset";

  const lbl = document.createElement("div");
  lbl.className = "knob-label";
  lbl.textContent = label;
  lbl.title = label;

  let renderVisual;

  // Unified Hardware & Classic rotary knob skins (ported 1:1 from mobile knobSvg)
  const rArc = 34;
  const polar = (deg) => {
    const rad = ((deg - 90) * Math.PI) / 180;
    return [cx + rArc * Math.cos(rad), cy + rArc * Math.sin(rad)];
  };
  const arcPath = (d0, d1) => {
    if (Math.abs(d1 - d0) < 0.5) return "";
    const [x0, y0] = polar(d0);
    const [x1, y1] = polar(d1);
    const large = Math.abs(d1 - d0) > 180 ? 1 : 0;
    return `M ${x0.toFixed(2)} ${y0.toFixed(2)} A ${rArc} ${rArc} 0 ${large} 1 ${x1.toFixed(2)} ${y1.toFixed(2)}`;
  };
  const trackD = arcPath(startDeg, startDeg + sweepDeg);
  const arcColor = color || customAcc || "#d97706";
  const isHw = knobMode !== "classic";
  const trackBg = isLight ? "rgba(94, 76, 52, 0.24)" : "rgba(148, 163, 184, 0.22)";
  const bodyFill = isHw ? "#232834" : "var(--s2)";
  const bodyStroke = isHw ? "#64748b" : "var(--s3)";
  const ptrCol = isHw ? "#f8fafc" : "var(--fg)";
  const valCol = isLight ? "#1a140e" : "#eef3fc";

  wrap.innerHTML = `
    <svg class="knob-svg ${isHw ? "knob-skin-hw" : "knob-skin-classic"}" width="92" height="92" viewBox="0 0 92 92">
      <path class="knob-track" d="${trackD}" fill="none" stroke="${trackBg}" stroke-width="${isHw ? "6.2" : "5.8"}" stroke-linecap="round"/>
      <path class="hw-arc" d="" fill="none" stroke="${arcColor}" stroke-width="${isHw ? "6.2" : "5.8"}" stroke-linecap="round"/>
      <circle class="knob-body" cx="${cx}" cy="${cy}" r="23.5" fill="${bodyFill}" stroke="${bodyStroke}" stroke-width="2.2"/>
      ${isHw ? `<circle class="knob-inner" cx="${cx}" cy="${cy}" r="18.2" fill="#171c26" stroke="rgba(255,255,255,0.08)" stroke-width="1"/>` : ""}
      <line class="hw-ptr" x1="${cx}" y1="${cy}" x2="${cx}" y2="${cy - 18}" stroke="${ptrCol}" stroke-width="3.2" stroke-linecap="round"/>
      <text class="hw-val" x="${cx}" y="87" text-anchor="middle" font-family="Space Mono, monospace" font-size="10.5" font-weight="700" fill="${valCol}">0</text>
    </svg>
  `;
  const arcEl = wrap.querySelector(".hw-arc");
  const ptrEl = wrap.querySelector(".hw-ptr");
  const valEl = wrap.querySelector(".hw-val");
  renderVisual = (v, norm) => {
    const ang = startDeg + norm * sweepDeg;
    arcEl.setAttribute("d", arcPath(startDeg, ang));
    ptrEl.setAttribute("transform", `rotate(${ang.toFixed(1)} ${cx} ${cy})`);
    valEl.textContent = v.toFixed(decimals) + (unit ? " " + unit : "");
  };

  function clampSnap(v) {
    const clamped = Math.max(min, Math.min(max, v));
    const snapped = Math.round((clamped - min) / step) * step + min;
    return Math.max(min, Math.min(max, Number(snapped.toFixed(4))));
  }

  function renderKnob(v) {
    cur = clampSnap(v);
    const norm = max === min ? 0 : (cur - min) / (max - min);
    renderVisual(cur, norm);
  }

  let dragStartY = 0;
  let dragStartVal = cur;
  let dragging = false;

  wrap.addEventListener("pointerdown", (e) => {
    dragging = true;
    state.isDraggingKnob = true;
    pushUndoSnapshot();
    dragStartY = e.clientY;
    dragStartVal = cur;
    wrap.setPointerCapture(e.pointerId);
  });
  wrap.addEventListener("pointermove", (e) => {
    if (!dragging) return;
    const dy = dragStartY - e.clientY;
    const range = max - min;
    const sensitivity = e.shiftKey ? 480 : 170;
    const next = clampSnap(dragStartVal + (dy / sensitivity) * range);
    if (next !== cur) {
      renderKnob(next);
      onChange?.(cur);
    }
  });
  const finishDrag = (e) => {
    if (!dragging) return;
    dragging = false;
    state.isDraggingKnob = false;
    try { wrap.releasePointerCapture(e.pointerId); } catch (_) {}
    onCommit?.(cur);
  };
  wrap.addEventListener("pointerup", finishDrag);
  wrap.addEventListener("pointercancel", finishDrag);
  wrap.addEventListener("wheel", (e) => {
    e.preventDefault();
    const dir = e.deltaY < 0 ? 1 : -1;
    const mult = e.shiftKey ? 1 : Math.max(1, Math.round(((max - min) / step) / 40));
    const next = clampSnap(cur + dir * step * mult);
    if (next !== cur) {
      renderKnob(next);
      onChange?.(cur);
      onCommit?.(cur);
    }
  }, { passive: false });
  wrap.addEventListener("dblclick", () => {
    if (defaultVal !== undefined && defaultVal !== null) {
      renderKnob(defaultVal);
      onChange?.(cur);
      onCommit?.(cur);
    }
  });

  renderKnob(cur);
  cell.appendChild(wrap);
  cell.appendChild(lbl);
  return cell;
}

/* ==================== CUSTOM PRESET PICKER & RENDER ==================== */
function updatePresetPickerLabel(slot, name, isOffline = false) {
  state.currentSlot = slot;
  if (isOffline) {
    $("ppSlot").textContent = "OFF";
    $("ppName").textContent = name || "Preset Offline";
  } else {
    $("ppSlot").textContent = slotLabel(slot);
    const resolved = name || state.presetNames[String(slot)] || "—";
    $("ppName").textContent = resolved;
  }
}

function renderPresetPickerList(filter = "") {
  const list = $("ppList");
  if (!list) return;
  const q = filter.trim().toLowerCase();
  list.innerHTML = "";
  const frag = document.createDocumentFragment();
  for (let i = 0; i < 256; i++) {
    const pos = slotLabel(i);
    const nm = state.presetNames[String(i)] || "";
    if (q && !pos.toLowerCase().includes(q) && !nm.toLowerCase().includes(q)) continue;
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "pp-item" + (i === state.currentSlot ? " active" : "");
    btn.dataset.slot = String(i);
    btn.innerHTML = `
      <span class="pp-item-pos">${pos}</span>
      <span class="pp-item-name ${nm ? "" : "empty"}">${escHtml(nm || "Sin leer aún")}</span>
    `;
    btn.addEventListener("click", () => {
      closePresetPicker();
      if (state._selectPresetFast) state._selectPresetFast(i);
    });
    frag.appendChild(btn);
  }
  if (!frag.childNodes.length) {
    const empty = document.createElement("div");
    empty.className = "hint";
    empty.style.padding = "10px";
    empty.textContent = "Sin coincidencias. Tocá '↻ 256' para leer todos los nombres de la GP-200.";
    frag.appendChild(empty);
  }
  list.appendChild(frag);
}

function openPresetPicker() {
  if (state.device?.offlineMode) return;
  const menu = $("presetPickerMenu");
  const btn = $("presetPickerBtn");
  menu.classList.remove("hidden");
  btn.classList.add("open");
  $("ppSearch").value = "";
  renderPresetPickerList("");
  const activeEl = $("ppList").querySelector(".pp-item.active");
  if (activeEl) activeEl.scrollIntoView({ block: "center" });
  $("ppSearch").focus();
}

function closePresetPicker() {
  $("presetPickerMenu")?.classList.add("hidden");
  $("presetPickerBtn")?.classList.remove("open");
}

function getFirmwareProfile(d = state.device) {
  if (!d || d.offlineMode) return "offline";
  if (d.fwProfile) return d.fwProfile;
  if (d.gpforge) return "gpforge";
  if (d.capabilitiesMask) return "goaltoday";
  if (d.gpsnap) return "gpsnap";
  return d.connected ? "stock" : "offline";
}

let _catalogSyncPending = false;
function applyFirmwareProfile(d) {
  const prof = getFirmwareProfile(d);
  document.body.dataset.fwProfile = prof;

  // Auto-sync effect catalog whenever Mod overlay, CAB map, User IRs, or NAM names change!
  const devOverlay = String(d?.activeModProfile || "");
  const devCatRev = String(d?.catalogRevision || "");
  const needCatSync = state.catalog && !_catalogSyncPending && (
    String(state.catalog.activeModProfile || "") !== devOverlay ||
    (devCatRev && String(state.catalog.catalogRevision || "") !== devCatRev)
  );
  if (needCatSync) {
    _catalogSyncPending = true;
    api("/api/catalog").then((cat) => {
      state.catalog = cat;
      renderAll();
    }).catch(() => {}).finally(() => { _catalogSyncPending = false; });
  }

  const isOff = prof === "offline";
  const isLive = !!d?.connected && !isOff;
  $("connDot")?.classList.toggle("online", isLive);
  const statusPill = $("connStatusPill");
  if (statusPill) {
    statusPill.classList.toggle("is-live", isLive && prof !== "gpsnap" && prof !== "gpforge");
    statusPill.classList.toggle("is-gpsnap", isLive && prof === "gpsnap");
    statusPill.classList.toggle("is-gpforge", isLive && prof === "gpforge");
    statusPill.classList.toggle("is-offline", isOff);
    if (prof === "gpforge") statusPill.textContent = `● GP FORGE ${d?.fwModVersion || "MX42"}`;
    else if (prof === "goaltoday") {
      const gv = d?.fwModVersion && d.fwModVersion !== "MX42" ? ` ${d.fwModVersion}` : " MX42";
      statusPill.textContent = `● GOALTODAY${gv}`;
    } else if (prof === "gpsnap") statusPill.textContent = `● GP-SNAP v${d?.gpsnap?.version || "1.0.0"}`;
    else if (prof === "stock") statusPill.textContent = d?.formatCode >= 0x200 ? "● GP-200 STOCK 1.8" : "● GP-200 STOCK";
    else statusPill.textContent = isOff ? "MODO OFFLINE" : "USB · SIN CONEXIÓN";
  }

  // Adapt left rail NAM/IRs button label & converter options on Stock / GP-Snap (keep SnapTone + Converter + TONE3000!)
  const isStockLike = prof === "stock" || prof === "gpsnap";
  const namTabSpan = document.querySelector('.tab[data-tab="nam"] > span:not(.tab-badge)');
  if (namTabSpan) {
    namTabSpan.textContent = isStockLike ? "Tones" : "NAM";
  }
  const namSubBtn = document.querySelector('[data-tones-tab="nam"]');
  if (namSubBtn) {
    const svg = namSubBtn.querySelector("svg")?.outerHTML || "";
    namSubBtn.innerHTML = isStockLike
      ? `${svg} SnapTone &amp; Conversor NAM`
      : `${svg} NAM (Capturas TONE3000 &amp; 32 Slots)`;
  }
  const convModeSel = $("pcConvModeSel");
  if (convModeSel) {
    const a2Opt = convModeSel.querySelector('option[value="a2lite"]');
    if (a2Opt) a2Opt.disabled = isStockLike;
    if (isStockLike && convModeSel.value === "a2lite") {
      convModeSel.value = "snaptone";
      convModeSel.dispatchEvent(new Event("change"));
    }
  }
  if (isStockLike) {
    $("dualPanel")?.classList.add("hidden");
  }
  return prof;
}

function renderAll() {
  const d = state.device;
  if (!d) return;
  if (d.uiRevision) state.uiRevision = d.uiRevision;

  if (d.presetNames) {
    state.presetNames = { ...state.presetNames, ...d.presetNames };
  }

  const prof = applyFirmwareProfile(d);
  const isOff = prof === "offline";
  const isLive = !!d.connected && !isOff;
  const btnRec = $("btnReconnect");
  if (btnRec) {
    btnRec.textContent = isLive ? "Reconectar" : "Conectar";
    btnRec.classList.toggle("btn-primary", !isLive);
    btnRec.classList.toggle("btn-ghost", isLive);
  }
  if (isOff) {
    $("connSubtitle").style.display = "";
    $("connSubtitle").textContent = `Modo Offline Studio · ${d.offlineFilename || "Preset nuevo sin guardar"}`;
  } else {
    $("connSubtitle").textContent = "";
    $("connSubtitle").style.display = "none";
  }
  $("namBadge").textContent = `${d.namCount ?? 0}/32`;

  $("offlineBanner").classList.toggle("hidden", !isOff);
  if (isOff) {
    $("offlineFileLabel").textContent = d.offlineFilename
      ? `Editando: ${d.offlineFilename}`
      : `Nuevo preset offline · "${d.preset.name}" (sin guardar)`;
    $("btnOffPushLive").textContent = d.connected ? "Enviar a GP-200" : "Conectar y Enviar";
    $("btnOffExit").classList.toggle("hidden", !d.connected);
  }
  $("btnPrevPreset").disabled = isOff;
  $("btnNextPreset").disabled = isOff;
  $("presetPickerBtn").disabled = isOff;
  $("btnSavePreset").innerHTML = `${uiIco("save")} ${isOff ? "Guardar Offline (.prst)" : (_pcLiveDirty ? "● Guardar en GP-200" : "Guardar en GP-200")}`;
  if ($("btnRevertPreset")) $("btnRevertPreset").classList.toggle("hidden", isOff || !_pcLiveDirty);
  const isGpSnap = !!d.gpsnap && !isOff;
  const scBar = document.querySelector(".scenes-bar");
  scBar?.classList.toggle("hidden", isOff);
  scBar?.classList.toggle("is-gpsnap", isGpSnap);
  $("btnOpenGpSnapStudio")?.classList.toggle("hidden", !isGpSnap);
  $("btnExportScene")?.classList.toggle("hidden", isGpSnap);
  $("btnImportScene")?.classList.toggle("hidden", isGpSnap);

  const p = d.preset;
  if (!isOff && p.name) {
    state.presetNames[String(p.index)] = p.name;
  }
  updatePresetPickerLabel(p.index, p.name, isOff);
  $("presetName").value = p.name;
  $("presetVol").value = p.volume;
  $("presetTempo").value = p.tempo;

  renderScenes(d.scenes);
  renderDsp(d.dsp);
  renderDualChain(d.dualChain, p);
  renderChain(p, d.dualChain);
  renderInspector(p);
  checkMissingNamIrDeps();
  void refreshMissingDepsCacheIfNeeded();
  if (typeof libOrg !== "undefined" && libOrg.active) {
    const grid = $("libraryGrid");
    if (grid) {
      grid.querySelectorAll(".lib-item[data-slot]").forEach((el) => {
        el.classList.toggle("current", Number(el.dataset.slot) === Number(p.index));
      });
    }
    if (typeof renderLibOrgScenes === "function") renderLibOrgScenes();
  }
}

function renderDsp(dsp) {
  if (!dsp) return;
  const pct = Number(dsp.estimatedPct || 0);
  const clamped = Math.max(0, Math.min(100, pct));
  const admitted = dsp.admission?.admitted !== false;
  const supported = !!dsp.admission?.supported;

  $("dspPct").textContent = `${pct}%`;
  const fill = $("dspFill");
  fill.style.width = `${clamped}%`;
  fill.classList.remove("warn", "danger");
  if (!admitted || pct >= 90) fill.classList.add("danger");
  else if (pct >= 72) fill.classList.add("warn");

  const badge = $("dspHwBadge");
  badge.classList.remove("ok", "bad");
  if (dsp.hwRealDsp) {
    badge.textContent = admitted ? "GPF REAL" : "EXCEDE DSP";
    badge.classList.add(admitted ? "ok" : "bad");
  } else if (!supported) {
    badge.textContent = "ESTIMADO";
  } else if (admitted) {
    badge.textContent = "GP-200 OK";
    badge.classList.add("ok");
  } else {
    badge.textContent = "EXCEDE DSP";
    badge.classList.add("bad");
  }

  const dualTxt = dsp.dualOverheadPct ? ` · Dual Chain +${dsp.dualOverheadPct}%` : "";
  const peakTxt = dsp.peakPct !== undefined ? ` · Si prendés los 11: ${dsp.peakPct}%` : "";
  $("dspSummaryText").textContent =
    `En vivo: ${pct}% · Margen libre: ${dsp.headroomPct}%${peakTxt}${dualTxt}`;

  const warnBox = $("dspWarnings");
  if (dsp.warnings && dsp.warnings.length) {
    warnBox.classList.remove("hidden");
    warnBox.innerHTML = dsp.warnings.map((w) => `<div>${uiIco("alert")} ${escHtml(w)}</div>`).join("");
  } else {
    warnBox.classList.add("hidden");
    warnBox.innerHTML = "";
  }

  const grid = $("dspBlocksGrid");
  grid.innerHTML = "";
  (dsp.blocks || []).forEach((b) => {
    const chip = document.createElement("div");
    chip.className = "dsp-block-chip" + (b.enabled ? "" : " off") + (b.heavyEvenBypassed ? " heavy" : "");
    const barW = Math.min(100, Math.round((b.pct / 55) * 100));
    const subPct = !b.enabled && b.peakPct > b.pct ? ` (ON: ${b.peakPct}%)` : "";
    chip.innerHTML = `
      <div class="dsp-block-top">
        <span>${escHtml(b.familyName)}${b.heavyEvenBypassed ? ` ${uiIco("star")}` : ""}</span>
        <span>${b.pct}%${b.enabled ? "" : subPct}</span>
      </div>
      <div class="dsp-block-name" title="${escHtml(b.algorithmName)}">${escHtml(b.algorithmName)}</div>
      <div class="dsp-mini-bar"><div style="width:${barW}%"></div></div>
    `;
    grid.appendChild(chip);
  });
}

  let _gsCtrlOn = [false, false, false, false];
  const GS_SW_LABELS = ["BANK−", "BANK+", "CTRL", "TAP"];

  function renderGpSnapLiveCtrls(sc) {
    const bar = $("gsLiveCtrlsBar");
    if (!bar) return;
    const isGs = sc && sc.backend === "gpsnap";
    const masks = Array.isArray(sc?.activeCtrls) ? sc.activeCtrls : [0, 0, 0, 0];
    const hasAny = isGs && typeof sc.activeScene === "number" && masks.some((m) => m > 0);
    bar.classList.toggle("hidden", !hasAny);
    if (!hasAny) {
      bar.innerHTML = "";
      return;
    }
    const effects = state.device?.preset?.effects || [];
    const ctrl4Enabled = sc.tapTempo === "disabled";
    bar.innerHTML = `<span class="gs-lc-tag">CTRLS ESCENA ${"ABCD"[sc.activeScene]}</span>`;
    masks.forEach((mask, ci) => {
      const bits = [];
      for (let b = 0; b < 11; b++) if (mask & (1 << b)) bits.push(b);
      const disabled = !bits.length || (ci === 3 && !ctrl4Enabled);
      let lbl = "—";
      if (bits.length === 1) {
        const ef = effects[bits[0]];
        lbl = ef ? (ef.algorithmName || ef.familyName) : `B${bits[0] + 1}`;
      } else if (bits.length > 1) {
        lbl = bits.map((b) => effects[b]?.familyName || `B${b}`).join("+");
      }
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "gs-lc-btn" + (_gsCtrlOn[ci] ? " on" : "") + (disabled ? " empty" : "");
      btn.disabled = disabled;
      btn.title = disabled ? `${GS_SW_LABELS[ci]} sin bloques asignados` : `Alternar ${lbl} en vivo`;
      btn.innerHTML = `<i class="gs-lc-led"></i><span class="gs-lc-sw">${GS_SW_LABELS[ci]}</span><strong>${escHtml(lbl.slice(0, 14))}</strong>`;
      btn.addEventListener("click", async () => {
        _gsCtrlOn[ci] = !_gsCtrlOn[ci];
        btn.classList.toggle("on", _gsCtrlOn[ci]);
        for (const b of bits) {
          const curEf = state.device?.preset?.effects?.[b];
          if (!curEf) continue;
          try {
            state.device = await api("/api/effect/bypass", {
              method: "POST",
              body: { module: b, enabled: !curEf.enabled },
            });
          } catch (err) { toast(err.message, "error"); break; }
        }
        renderAll();
      });
      bar.appendChild(btn);
    });
  }

function renderScenes(sc) {
  if (!sc) return;
  if (renderScenes._lastAct !== sc.activeScene) {
    renderScenes._lastAct = sc.activeScene;
    _gsCtrlOn = [false, false, false, false];
  }
  $("scenesToggle").checked = !!sc.enabled;
  const names = Array.isArray(sc.sceneNames) ? sc.sceneNames : [null, null, null, null];
  const savedMask = Number(sc.savedMask || 0);
  const hasCustomNames = sc.backend === "gpsnap" || !!sc.customSceneNames;
  let txt = "OFF";
  if (sc.enabled) {
    if (sc.activeScene === "BASE") txt = "BASE";
    else if (typeof sc.activeScene === "number") {
      const nm = names[sc.activeScene];
      txt = (hasCustomNames && nm) ? nm : `ESCENA ${"ABCDEFGH"[sc.activeScene] || "?"}`;
    } else txt = "ON";
  }
  const has8Scenes = Number(sc.maxScenes || 4) >= 8;
  document.querySelectorAll(".gpf-scene-eh").forEach((el) => el.classList.toggle("hidden", !has8Scenes));
  $("sceneStatusText").textContent = txt;
  $("btnSceneBase").classList.toggle("active", sc.enabled && sc.activeScene === "BASE");
  document.querySelectorAll(".scene-btn[data-recall]").forEach((btn) => {
    const idx = Number(btn.dataset.recall);
    const letter = "ABCDEFGH"[idx] || String(idx + 1);
    const isGpSnap = sc.backend === "gpsnap";
    const nm = hasCustomNames ? names[idx] : null;
    const isSaved = isGpSnap ? Boolean(savedMask & (1 << idx)) : true;
    btn.classList.toggle("active", sc.enabled && sc.activeScene === idx);
    btn.classList.toggle("gs-unsaved", isGpSnap && !isSaved);
    const keyEl = btn.querySelector(".sc-key");
    if (keyEl) {
      keyEl.textContent = (hasCustomNames && nm) ? nm : letter;
    }
    if (isGpSnap) {
      btn.title = `Escena ${letter}${nm ? ` · ${nm}` : " (vacía)"}`;
    } else if (sc.customSceneNames) {
      btn.title = `${nm || `Scene ${letter}`} (clic derecho o doble clic para renombrar)`;
    } else {
      btn.title = `Escena ${letter}`;
    }
  });
  renderGpSnapLiveCtrls(sc);
}

function renderChain(p, dc) {
  const strip = $("chainStrip");
  const stage = strip?.closest(".chain-stage");
  strip.innerHTML = "";
  const isDual = !!(dc && dc.enabled);
  strip.classList.toggle("is-dual", isDual);
  if (stage) stage.classList.toggle("is-dual", isDual);

  const order = p.chain;
  let suppressClickUntil = 0;

  const commitOrder = async (nextOrder) => {
    pushUndoSnapshot();
    p.chain = nextOrder;
    state.dcBusy = true;
    renderChain(p, dc);
    renderDualVisualMap(p, dc);
    try {
      const updated = await api("/api/chain/order", { method: "POST", body: { order: nextOrder } });
      state.device = updated;
      rememberSnapshot(updated);
      renderDualVisualMap(updated.preset, updated.dualChain);
    } catch (err) {
      toast(err.message, "error");
      if (state.device) renderAll();
    } finally {
      state.dcBusy = false;
    }
  };

  const commitDualMove = async (nextOrder, nextStart, nextSplit, nextEnd) => {
    pushUndoSnapshot();
    const orderChanged = nextOrder.some((v, i) => v !== order[i]);
    const cutsChanged = nextStart !== dc.start || nextSplit !== dc.split || nextEnd !== dc.end;
    if (!orderChanged && !cutsChanged) return;
    p.chain = nextOrder;
    dc.start = nextStart;
    dc.split = nextSplit;
    dc.end = nextEnd;
    state.dcBusy = true;
    renderDualChain(dc, p);
    renderChain(p, dc);
    try {
      const updated = await api("/api/chain/dual-move", {
        method: "POST",
        body: {
          order: nextOrder,
          start: nextStart,
          split: nextSplit,
          end: nextEnd,
          blend: Number(dc.blend ?? 50),
          align: Number(dc.align ?? 0),
          inverted: !!dc.inverted,
        },
      });
      state.device = updated;
      rememberSnapshot(updated);
      renderDualChain(updated.dualChain, updated.preset);
      renderChain(updated.preset, updated.dualChain);
    } catch (err) {
      toast(err.message, "error");
      if (state.device) renderAll();
    } finally {
      state.dcBusy = false;
    }
  };

  function makePedalTile(modIdx, pos, groupIdx = null, rankInGroup = null) {
    const ef = p.effects[modIdx];
    const tile = document.createElement("div");
    tile.className = `block-tile fam-${ef.familyName}` + (ef.enabled ? "" : " off") + (state.selectedModule === modIdx ? " selected" : "");
    tile.draggable = false;
    const skinGlow = window.PedalArt?.skinColor ? window.PedalArt.skinColor(ef, pedalArtMode()) : (FAMILY_ACCENT[ef.familyName] || "#ef4444");
    tile.style.setProperty("--mc", skinGlow);

    let branchHtml = "";
    if (!isDual && dc && dc.enabled) {
      if (pos >= dc.start && pos < dc.split) branchHtml = `<span class="branch-tag branch-a">PATH A</span>`;
      else if (pos >= dc.split && pos < dc.end) branchHtml = `<span class="branch-tag branch-b">PATH B</span>`;
    }

    const artHtml = window.PedalArt ? window.PedalArt.render(ef, pedalArtMode()) : "";

    tile.innerHTML = `
      ${branchHtml}
      <div class="block-top">
        <button type="button" class="block-fam block-fam-btn fam-${ef.familyName}" title="Cambiar familia (Universal Block)">${ef.familyName}</button>
        <button type="button" class="led-btn ${ef.enabled ? "on" : ""}" title="Encender/Apagar bloque"></button>
      </div>
      <div class="block-art-wrap">
        ${artHtml}
      </div>
      <button type="button" class="block-model-btn" title="Cambiar modelo: ${escHtml(ef.algorithmName)}">
        <span>${escHtml(ef.algorithmName)}</span>
        <span class="bm-caret">▾</span>
      </button>
      <span class="block-cable-stem" aria-hidden="true"></span>
    `;

    tile.dataset.modIdx = String(modIdx);
    tile.dataset.chainPos = String(pos);
    if (groupIdx !== null) {
      tile.dataset.dcGroup = String(groupIdx);
      tile.dataset.dcRank = String(rankInGroup);
    }

    const toggleTileBypass = async () => {
      pushUndoSnapshot();
      const nextEnabled = !ef.enabled;
      ef.enabled = nextEnabled;
      tile.classList.toggle("off", !nextEnabled);
      tile.querySelector(".led-btn")?.classList.toggle("on", nextEnabled);
      if (state.selectedModule === modIdx) renderInspector(p);
      try {
        state.device = await api("/api/effect/bypass", {
          method: "POST",
          body: { module: modIdx, enabled: nextEnabled },
        });
        rememberSnapshot(state.device);
        renderAll();
      } catch (err) { toast(err.message, "error"); }
    };

    tile.addEventListener("click", (e) => {
      if (Date.now() < suppressClickUntil) return;
      if (e.target.closest(".led-btn") || e.target.closest(".block-fam-btn") || e.target.closest(".block-model-btn")) return;
      if (state.selectedModule === modIdx) {
        toggleTileBypass();
        return;
      }
      state.selectedModule = modIdx;
      strip.querySelectorAll(".block-tile.selected").forEach((t) => t.classList.remove("selected"));
      tile.classList.add("selected");
      renderInspector(p);
      requestAnimationFrame(positionInspectorPointer);
    });

    tile.querySelector(".led-btn").addEventListener("click", (e) => {
      e.stopPropagation();
      toggleTileBypass();
    });

    tile.querySelector(".block-fam-btn").addEventListener("click", (e) => {
      e.stopPropagation();
      if (state.selectedModule !== modIdx) {
        state.selectedModule = modIdx;
        strip.querySelectorAll(".block-tile.selected").forEach((t) => t.classList.remove("selected"));
        tile.classList.add("selected");
        renderInspector(p);
        requestAnimationFrame(positionInspectorPointer);
      }
      const prof = getFirmwareProfile();
      openBlockPicker(modIdx, prof === "stock" ? "model" : "family", e.currentTarget);
    });

    tile.querySelector(".block-model-btn").addEventListener("click", (e) => {
      e.stopPropagation();
      if (state.selectedModule !== modIdx) {
        state.selectedModule = modIdx;
        strip.querySelectorAll(".block-tile.selected").forEach((t) => t.classList.remove("selected"));
        tile.classList.add("selected");
        renderInspector(p);
        requestAnimationFrame(positionInspectorPointer);
      }
      openBlockPicker(modIdx, "model", e.currentTarget);
    });

    /* Pointer-Events Drag & Drop (supports BOTH linear chain & 4-lane Dual Chain!) */
    tile.addEventListener("pointerdown", (e) => {
      if (e.button !== 0) return;
      if (e.target.closest(".led-btn") || e.target.closest(".block-fam-btn") || e.target.closest(".block-model-btn")) return;
      const startX = e.clientX;
      const startY = e.clientY;
      const accentCol = FAMILY_ACCENT[ef.familyName] || "#ef4444";

      let active = false;
      let ghost = null;
      let ghostPill = null;
      let dropCaret = null;
      let rafId = 0;
      let lastCx = startX;
      let lastCy = startY;
      let prevCx = startX;
      let smoothTilt = 0;
      let targetIdx = pos;
      let targetGroup = groupIdx;
      let targetRank = rankInGroup;
      let lastHoverKey = "";
      let tilesSnap = [];
      let lanesSnap = [];
      const laneLabels = ["→ ENTRADA", "→ RUTA A", "→ RUTA B", "→ SALIDA"];
      const laneColors = ["#94a3b8", "#38bdf8", "#e3a857", "#94a3b8"];

      const applyGhostFrame = () => {
        rafId = 0;
        if (!ghost) return;
        const x = lastCx - 36;
        const y = lastCy - 46;
        const vx = lastCx - prevCx;
        prevCx = lastCx;
        const desiredTilt = Math.max(-7, Math.min(7, vx * 0.45));
        smoothTilt = smoothTilt * 0.72 + desiredTilt * 0.28;
        ghost.style.transform = `translate3d(${x.toFixed(1)}px, ${y.toFixed(1)}px, 0) scale(1.1) rotate(${smoothTilt.toFixed(1)}deg)`;
      };

      const scheduleGhost = (cx, cy) => {
        lastCx = cx;
        lastCy = cy;
        if (!rafId) rafId = requestAnimationFrame(applyGhostFrame);
      };

      const updateTargetLinear = (cx) => {
        let finalIdx = 0;
        for (let i = 0; i < tilesSnap.length; i++) {
          if (i === pos) continue;
          const tRect = tilesSnap[i].rect;
          if (cx > tRect.left + tRect.width / 2) finalIdx++;
        }
        finalIdx = Math.max(0, Math.min(order.length - 1, finalIdx));
        if (finalIdx === targetIdx && tilesSnap._applied) return;
        tilesSnap._applied = true;
        targetIdx = finalIdx;

        tilesSnap.forEach(({ el, idx }) => {
          el.classList.remove("drag-shift-left", "drag-shift-right", "drag-drop-before", "drag-drop-after");
          el.style.setProperty("--dc", accentCol);
          if (idx === pos) return;
          if (pos < finalIdx && idx > pos && idx <= finalIdx) el.classList.add("drag-shift-left");
          else if (pos > finalIdx && idx >= finalIdx && idx < pos) el.classList.add("drag-shift-right");
          if (idx === finalIdx && finalIdx !== pos) el.classList.add(finalIdx > pos ? "drag-drop-after" : "drag-drop-before");
        });
      };

      const updateTargetDual = (cx, cy) => {
        let bestLane = null;
        let bestDist = Infinity;
        for (const ln of lanesSnap) {
          const r = ln.rect;
          const inside = cx >= r.left - 12 && cx <= r.right + 12 && cy >= r.top - 10 && cy <= r.bottom + 10;
          if (inside) { bestLane = ln; break; }
          const dx = Math.max(r.left - cx, 0, cx - r.right);
          const dy = Math.max(r.top - cy, 0, cy - r.bottom);
          const d = Math.hypot(dx, dy);
          if (d < bestDist) { bestDist = d; bestLane = ln; }
        }
        if (!bestLane) return;

        let rank = 0;
        const otherTiles = bestLane.tiles.filter((t) => t.modIdx !== modIdx);
        for (const t of otherTiles) {
          if (cx > t.rect.left + t.rect.width / 2) rank++;
        }
        targetGroup = bestLane.group;
        targetRank = rank;

        const hoverKey = `${targetGroup}:${targetRank}`;
        if (hoverKey === lastHoverKey) return;
        lastHoverKey = hoverKey;

        lanesSnap.forEach((ln) => {
          ln.el.classList.toggle("drop-hover", ln === bestLane);
          ln.tiles.forEach((t) => {
            t.el.classList.remove("dc-tile-shift-l", "dc-tile-shift-r");
          });
        });

        // Update destination badge on floating ghost
        if (ghostPill) {
          ghostPill.textContent = laneLabels[targetGroup] || "";
          ghostPill.style.borderColor = laneColors[targetGroup] || accentCol;
          ghostPill.style.color = laneColors[targetGroup] || "#fff";
        }

        // Smoothly part neighboring tiles around insertion slot & move glowing caret
        otherTiles.forEach((t, idx) => {
          if (idx === rank - 1) t.el.classList.add("dc-tile-shift-l");
          if (idx === rank) t.el.classList.add("dc-tile-shift-r");
        });

        if (dropCaret && bestLane.tilesWrap) {
          dropCaret.style.setProperty("--caret-col", laneColors[targetGroup] || accentCol);
          if (otherTiles.length === 0) {
            bestLane.tilesWrap.prepend(dropCaret);
          } else if (rank >= otherTiles.length) {
            otherTiles[otherTiles.length - 1].el.after(dropCaret);
          } else {
            otherTiles[rank].el.before(dropCaret);
          }
        }
      };

      const startDrag = (ev) => {
        active = true;
        state.isDraggingBlock = true;
        document.body.classList.add("chain-dragging");
        if (isDual) {
          lanesSnap = Array.from(strip.querySelectorAll(".dc-lane")).map((el) => ({
            el,
            tilesWrap: el.querySelector(".dc-lane-tiles"),
            group: Number(el.dataset.dcGroup),
            rect: el.getBoundingClientRect(),
            tiles: Array.from(el.querySelectorAll(".block-tile")).map((tel) => ({
              el: tel,
              modIdx: Number(tel.dataset.modIdx),
              rect: tel.getBoundingClientRect(),
            })),
          }));
          dropCaret = document.createElement("div");
          dropCaret.className = "dc-drop-caret";
        } else {
          tilesSnap = Array.from(strip.querySelectorAll(".block-tile")).map((el, idx) => ({
            el,
            idx,
            rect: el.getBoundingClientRect(),
          }));
        }

        tile.style.setProperty("--dc", accentCol);
        tile.classList.add("drag-origin");

        ghost = document.createElement("div");
        ghost.className = "chain-drag-ghost";
        ghost.style.setProperty("--dc", accentCol);
        ghost.innerHTML = window.PedalArt ? window.PedalArt.render({ ...ef, enabled: true }, pedalArtMode()) : "";
        if (isDual) {
          ghostPill = document.createElement("span");
          ghostPill.className = "chain-drag-ghost-pill";
          ghost.appendChild(ghostPill);
        }

        document.body.appendChild(ghost);
        lastCx = prevCx = ev.clientX;
        lastCy = ev.clientY;
        applyGhostFrame();
        if (isDual) updateTargetDual(ev.clientX, ev.clientY);
        else updateTargetLinear(ev.clientX);
      };

      const onMove = (ev) => {
        const dx = ev.clientX - startX;
        const dy = ev.clientY - startY;
        if (!active) {
          if (Math.hypot(dx, dy) < 10) return;
          startDrag(ev);
        }
        ev.preventDefault();
        scheduleGhost(ev.clientX, ev.clientY);
        if (isDual) updateTargetDual(ev.clientX, ev.clientY);
        else updateTargetLinear(ev.clientX);
      };

      const cleanup = () => {
        if (rafId) { cancelAnimationFrame(rafId); rafId = 0; }
        state.isDraggingBlock = false;
        window.removeEventListener("pointermove", onMove);
        window.removeEventListener("pointerup", onUp);
        window.removeEventListener("pointercancel", onCancel);
        document.body.classList.remove("chain-dragging");
        tile.classList.remove("drag-origin");
        strip.querySelectorAll(".block-tile").forEach((t) => {
          t.classList.remove("drag-shift-left", "drag-shift-right", "drag-drop-before", "drag-drop-after", "dc-tile-shift-l", "dc-tile-shift-r");
        });
        strip.querySelectorAll(".dc-lane").forEach((l) => l.classList.remove("drop-hover"));
        if (dropCaret) { dropCaret.remove(); dropCaret = null; }
        if (ghost) { ghost.remove(); ghost = null; ghostPill = null; }
      };

      const onUp = (ev) => {
        const wasActive = active;
        const dropIdx = targetIdx;
        const dropG = targetGroup;
        const dropR = targetRank;
        const totalDist = ev ? Math.hypot(ev.clientX - startX, ev.clientY - startY) : 999;
        cleanup();
        if (!wasActive) return;
        const sameSpot = isDual ? (dropG === groupIdx && dropR === rankInGroup) : (dropIdx === pos);
        if (sameSpot && totalDist < 18) return;
        suppressClickUntil = Date.now() + 260;
        if (isDual && dropG !== null && dropG >= 0 && dropG <= 3) {
          const groups = [
            order.slice(0, dc.start),
            order.slice(dc.start, dc.split),
            order.slice(dc.split, dc.end),
            order.slice(dc.end),
          ];
          const srcArr = groups[groupIdx];
          const srcPos = srcArr.indexOf(modIdx);
          if (srcPos !== -1) srcArr.splice(srcPos, 1);
          const dstArr = groups[dropG];
          const clampedRank = Math.max(0, Math.min(dstArr.length, dropR ?? dstArr.length));
          dstArr.splice(clampedRank, 0, modIdx);
          const nextOrder = [...groups[0], ...groups[1], ...groups[2], ...groups[3]];
          const nextStart = groups[0].length;
          const nextSplit = nextStart + groups[1].length;
          const nextEnd = nextSplit + groups[2].length;
          commitDualMove(nextOrder, nextStart, nextSplit, nextEnd);
        } else if (!isDual && dropIdx !== pos) {
          const nextOrder = [...order];
          const [moved] = nextOrder.splice(pos, 1);
          nextOrder.splice(dropIdx, 0, moved);
          commitOrder(nextOrder);
        }
      };

      const onCancel = () => {
        if (active) suppressClickUntil = Date.now() + 200;
        cleanup();
      };

      window.addEventListener("pointermove", onMove, { passive: false });
      window.addEventListener("pointerup", onUp);
      window.addEventListener("pointercancel", onCancel);
    });

    return tile;
  }

  if (!isDual) {
    order.forEach((modIdx, pos) => strip.appendChild(makePedalTile(modIdx, pos)));
    requestAnimationFrame(positionInspectorPointer);
    return;
  }

  /* ==================== TRUE 2-RAIL PARALLEL DUAL CHAIN VIEW ==================== */
  const fxSrc = (state.dcFxDirty && state.dcFxPreview)
    ? state.dcFxPreview
    : (dc.chainFx || { enabled: false, mode: "off", sendGroup: 2, sendRank: 0, returnGroup: 2, returnRank: 0 });
  const fxMode = fxSrc.enabled ? (fxSrc.mode || "series") : (fxSrc.mode || "off");
  const fxOn = fxMode !== "off";
  const fxSendG = Number(fxSrc.sendGroup ?? 2);
  const fxSendR = Number(fxSrc.sendRank ?? 0);
  const fxRetG = Number(fxSrc.returnGroup ?? 2);
  const fxRetR = Number(fxSrc.returnRank ?? 0);

  const groups = [
    order.slice(0, dc.start),
    order.slice(dc.start, dc.split),
    order.slice(dc.split, dc.end),
    order.slice(dc.end),
  ];
  const baseOffsets = [0, dc.start, dc.split, dc.end];

  function buildLane(groupIdx, cssCls, badgeHtml, metaHtml, emptyText) {
    const lane = document.createElement("div");
    lane.className = `dc-lane ${cssCls}`;
    lane.dataset.dcGroup = String(groupIdx);

    const head = document.createElement("div");
    head.className = "dc-lane-head";
    head.innerHTML = `<span class="dc-lane-badge">${badgeHtml}</span><span class="dc-lane-meta">${metaHtml}</span>`;
    lane.appendChild(head);

    const tilesWrap = document.createElement("div");
    tilesWrap.className = "dc-lane-tiles";

    const items = groups[groupIdx];
    const injectPinsAt = (rank) => {
      if (!fxOn) return;
      if (fxSendG === groupIdx && fxSendR === rank) {
        const pin = document.createElement("span");
        pin.className = "dc-fx-pin send";
        pin.title = "Salida del FX Loop físico (SEND)";
        pin.innerHTML = "<span>↑</span><span>SND</span>";
        tilesWrap.appendChild(pin);
      }
      if (fxRetG === groupIdx && fxRetR === rank) {
        const pin = document.createElement("span");
        pin.className = "dc-fx-pin ret";
        pin.title = "Retorno del FX Loop físico (RETURN)";
        pin.innerHTML = "<span>↓</span><span>RET</span>";
        tilesWrap.appendChild(pin);
      }
    };

    if (items.length === 0) {
      injectPinsAt(0);
      const empty = document.createElement("div");
      empty.className = "dc-lane-empty";
      empty.textContent = emptyText;
      tilesWrap.appendChild(empty);
    } else {
      for (let r = 0; r < items.length; r++) {
        injectPinsAt(r);
        const modIdx = items[r];
        tilesWrap.appendChild(makePedalTile(modIdx, baseOffsets[groupIdx] + r, groupIdx, r));
      }
      injectPinsAt(items.length);
    }
    lane.appendChild(tilesWrap);
    return lane;
  }

  const panA = Math.round(Number(dc.panA || 0));
  const panB = Math.round(Number(dc.panB || 0));
  const stereoActive = panA !== 0 || panB !== 0;

  // Clean Studio Split-Cable Dual Chain (smooth brushed-metal signal bus — Steel Blue A & Warm Tube Amber B)
  const inJack = document.createElement("button");
  inJack.type = "button";
  inJack.className = "cable-endpoint dc-jack-in";
  inJack.title = "Ajustes de Entrada (Input Level / Mode / USB Rec)";
  inJack.textContent = "IN";
  inJack.addEventListener("click", (e) => {
    e.stopPropagation();
    openIoPopover("in", e.currentTarget, { x: e.clientX, y: e.clientY });
  });

  // Lane 0: PRE / Entrada
  const lanePre = buildLane(0, "lane-pre", "", "", "Arrastrá acá");

  // Y-Split Smooth Studio Signal Bus SVG (zero stripes!)
  const splitConn = document.createElement("div");
  splitConn.className = "dc-y-connector dc-y-split";
  splitConn.innerHTML = `
    <svg viewBox="0 0 60 200" preserveAspectRatio="none" aria-hidden="true">
      <path class="dc-y-shadow" d="M 0 100 C 26 100, 28 48, 60 48" fill="none" stroke="rgba(0,0,0,0.48)" stroke-width="8.5" stroke-linecap="round"/>
      <path class="dc-y-shadow" d="M 0 100 C 26 100, 28 152, 60 152" fill="none" stroke="rgba(0,0,0,0.48)" stroke-width="8.5" stroke-linecap="round"/>
      <path class="dc-y-sheath-a" d="M 0 100 C 26 100, 28 48, 60 48" fill="none" stroke="#38bdf8" stroke-width="5" stroke-linecap="round"/>
      <path class="dc-y-shine-a" d="M 0 100 C 26 100, 28 48, 60 48" fill="none" stroke="#e0f2fe" stroke-width="1.35" stroke-opacity="0.55" stroke-linecap="round"/>
      <path class="dc-y-sheath-b" d="M 0 100 C 26 100, 28 152, 60 152" fill="none" stroke="#e3a857" stroke-width="5" stroke-linecap="round"/>
      <path class="dc-y-shine-b" d="M 0 100 C 26 100, 28 152, 60 152" fill="none" stroke="#fef3c7" stroke-width="1.35" stroke-opacity="0.52" stroke-linecap="round"/>
    </svg>
    <button type="button" class="dc-y-pill" data-open-dual="1" title="Abrir Mixer de Dual Chain">SPLIT</button>
  `;

  // Parallel Stack: Lane 1 (Ruta A - Steel Blue) + Lane 2 (Ruta B - Tube Amber)
  const parallelStack = document.createElement("div");
  parallelStack.className = "dc-parallel-stack";
  const laneA = buildLane(
    1,
    "lane-a",
    "RUTA A",
    `<button type="button" class="dc-lane-pan-pill" data-open-dual="1" title="Ajustar Pan Ruta A">PAN ${formatBranchPan(panA)}</button>`,
    "Ruta A vacía"
  );
  const laneB = buildLane(
    2,
    "lane-b",
    "RUTA B",
    `<button type="button" class="dc-lane-pan-pill" data-open-dual="1" title="Ajustar Pan Ruta B">PAN ${formatBranchPan(panB)}</button>${dc.inverted ? '<span class="dc-lane-phase-pill" title="Fase B invertida">Ø</span>' : ""}`,
    "Ruta B vacía"
  );
  parallelStack.appendChild(laneA);
  parallelStack.appendChild(laneB);

  // Y-Merge Smooth Studio Signal Bus SVG
  const mergeConn = document.createElement("div");
  mergeConn.className = "dc-y-connector dc-y-merge";
  mergeConn.innerHTML = `
    <svg viewBox="0 0 60 200" preserveAspectRatio="none" aria-hidden="true">
      <path class="dc-y-shadow" d="M 0 48 C 32 48, 34 100, 60 100" fill="none" stroke="rgba(0,0,0,0.48)" stroke-width="8.5" stroke-linecap="round"/>
      <path class="dc-y-shadow" d="M 0 152 C 32 152, 34 100, 60 100" fill="none" stroke="rgba(0,0,0,0.48)" stroke-width="8.5" stroke-linecap="round"/>
      <path class="dc-y-sheath-a" d="M 0 48 C 32 48, 34 100, 60 100" fill="none" stroke="#38bdf8" stroke-width="5" stroke-linecap="round"/>
      <path class="dc-y-shine-a" d="M 0 48 C 32 48, 34 100, 60 100" fill="none" stroke="#e0f2fe" stroke-width="1.35" stroke-opacity="0.55" stroke-linecap="round"/>
      <path class="dc-y-sheath-b" d="M 0 152 C 32 152, 34 100, 60 100" fill="none" stroke="#e3a857" stroke-width="5" stroke-linecap="round"/>
      <path class="dc-y-shine-b" d="M 0 152 C 32 152, 34 100, 60 100" fill="none" stroke="#fef3c7" stroke-width="1.35" stroke-opacity="0.52" stroke-linecap="round"/>
    </svg>
    <button type="button" class="dc-y-pill" data-open-dual="1" title="Ajustar Balance A / B">${Math.round(dc.blend ?? 50)}%</button>
  `;

  // Lane 3: POST / Salida (open braided cable)
  const lanePost = buildLane(
    3,
    "lane-post",
    "",
    `${stereoActive ? '<button type="button" class="dc-lane-pan-pill" data-open-dual="1" title="Usá un bloque estéreo acá para mantener el Pan A/B">L/R</button>' : ""}`,
    "Arrastrá acá"
  );

  const outJack = document.createElement("button");
  outJack.type = "button";
  outJack.className = "cable-endpoint dc-jack-out";
  outJack.title = "Ajustes de Salida (Master Vol / Preset Vol / No CAB / USB Monitor)";
  outJack.textContent = "OUT";
  outJack.addEventListener("click", (e) => {
    e.stopPropagation();
    openIoPopover("out", e.currentTarget, { x: e.clientX, y: e.clientY });
  });

  strip.appendChild(inJack);
  strip.appendChild(lanePre);
  strip.appendChild(splitConn);
  strip.appendChild(parallelStack);
  strip.appendChild(mergeConn);
  strip.appendChild(lanePost);
  strip.appendChild(outJack);
  strip.querySelectorAll("[data-open-dual]").forEach((btn) => {
    btn.addEventListener("click", (e) => {
      e.stopPropagation();
      toggleDualPopover(e.currentTarget, true);
    });
  });
  requestAnimationFrame(positionInspectorPointer);
}

/* ==================== LINE 6–STYLE INSPECTOR POINTER & INLINE BLOCK PICKER ==================== */
function positionInspectorPointer() {
  const ptr = $("inspectorPointer");
  const card = $("inspectorCard");
  const chainCard = document.querySelector(".chain-card");
  const tile = document.querySelector(`.block-tile[data-mod-idx="${state.selectedModule}"]`);
  if (!ptr || !card || !chainCard || !tile) return;

  const cardRect = card.getBoundingClientRect();
  const chainRect = chainCard.getBoundingClientRect();
  const tileRect = tile.getBoundingClientRect();
  if (cardRect.width === 0 || tileRect.width === 0) {
    ptr.style.opacity = "0";
    return;
  }
  const center = tileRect.left + tileRect.width / 2 - cardRect.left;
  const clamped = Math.max(24, Math.min(cardRect.width - 24, center));
  ptr.style.left = `${clamped.toFixed(1)}px`;
  ptr.style.opacity = "1";
  // Flip downward if user placed Inspector above the Chain
  ptr.classList.toggle("flip-down", cardRect.bottom <= chainRect.top + 30);
}

const bpState = { modIdx: 3, tab: "model" };

function openBlockPicker(modIdx, tab = "model", anchorEl = null) {
  const menu = $("blockPickerMenu");
  if (!menu || !state.catalog || !state.device?.preset) return;
  bpState.modIdx = modIdx;
  bpState.tab = tab;
  menu.classList.remove("hidden");
  $("bpSearch").value = "";
  renderBlockPickerBody();

  // Position smartly near anchor inside viewport (big visual pedal skin browser)
  const rect = anchorEl ? anchorEl.getBoundingClientRect() : { left: 200, bottom: 260, top: 220, width: 100 };
  const menuW = Math.min(660, window.innerWidth * 0.94);
  const menuH = Math.min(560, window.innerHeight * 0.78);
  let left = rect.left + rect.width / 2 - menuW / 2;
  left = Math.max(12, Math.min(window.innerWidth - menuW - 12, left));
  let top = rect.bottom + 8;
  if (top + menuH > window.innerHeight - 12) {
    top = Math.max(12, window.innerHeight - menuH - 16);
  }
  menu.style.left = `${Math.round(left)}px`;
  menu.style.top = `${Math.round(top)}px`;
  if (tab === "model") $("bpSearch").focus();
}

function closeBlockPicker() {
  $("blockPickerMenu")?.classList.add("hidden");
}

function renderBlockPickerBody() {
  const ef = state.device?.preset?.effects?.[bpState.modIdx];
  if (!ef || !state.catalog) return;
  document.querySelectorAll(".bp-tab").forEach((b) => b.classList.toggle("active", b.dataset.bptab === bpState.tab));
  const searchEl = $("bpSearch");
  searchEl.classList.toggle("hidden", bpState.tab !== "model");
  const list = $("bpList");
  list.innerHTML = "";
  const artMode = pedalArtMode();

  const prof = getFirmwareProfile();
  const gsAllowedList = state.device?.gpsnapGuestsByBlock?.[String(bpState.modIdx)] || [];
  const gsAllowedSet = new Set(gsAllowedList);
  const canSwitchFam = prof === "goaltoday" || prof === "gpforge" || prof === "offline" || (prof === "gpsnap" && gsAllowedList.length > 0);
  document.querySelector('.bp-tab[data-bptab="family"]')?.classList.toggle("hidden", !canSwitchFam);

  if (bpState.tab === "family" && !canSwitchFam) {
    bpState.tab = "model";
  }
  if (bpState.tab === "family") {
    const grid = document.createElement("div");
    grid.className = "bp-fam-grid";
    state.catalog.families.forEach((f) => {
      if (prof === "gpsnap") {
        if (f.id === 11) return;
        const isNative = f.id === bpState.modIdx;
        const matchingGuests = (f.algorithms || []).filter((a) => gsAllowedSet.has(a.nativeCode));
        if (!isNative && !matchingGuests.length) return;
      }
      const isGsGuestFam = prof === "gpsnap" && f.id !== bpState.modIdx;
      const allowedAlgos = isGsGuestFam
        ? (f.algorithms || []).filter((a) => gsAllowedSet.has(a.nativeCode))
        : (f.algorithms || []);
      const sampleAlgo = allowedAlgos[0] || { name: f.name, ordinal: 0 };
      const fakeEf = {
        family: f.id, familyName: f.name, ordinal: sampleAlgo.ordinal || 0,
        algorithmName: sampleAlgo.name || f.name, enabled: true, isNone: false, module: 90 + f.id,
      };
      const glowCol = window.PedalArt?.skinColor ? window.PedalArt.skinColor(fakeEf, artMode) : (FAMILY_ACCENT[f.name] || "#ef4444");
      const artHtml = window.PedalArt ? window.PedalArt.render(fakeEf, artMode) : "";
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "bp-fam-btn" + (f.id === ef.family ? " active" : "");
      btn.style.setProperty("--mc", glowCol);
      btn.innerHTML = `<div class="bp-art">${artHtml}</div><span>${f.id === 11 ? "NAM A2" : escHtml(f.name)}</span><span class="bp-sub">${allowedAlgos.length} ${isGsGuestFam ? "invitados" : "modelos"}</span>`;
      btn.addEventListener("click", () => {
        if (state._commitAlgorithm) state._commitAlgorithm(bpState.modIdx, f.id, sampleAlgo.ordinal || 0);
        bpState.tab = "model";
        $("bpSearch").value = "";
        renderBlockPickerBody();
        $("bpSearch").focus();
      });
      grid.appendChild(btn);
    });
    list.appendChild(grid);
    return;
  }

  const fam = state.catalog.families.find((f) => f.id === Number(ef.family));
  if (!fam) return;
  const q = searchEl.value.trim().toLowerCase();
  const isGuestMode = prof === "gpsnap" && fam.id !== bpState.modIdx;

  const getModelReal = (famId, famName, a) => {
    if (a.isNone) return "";
    const fake = { family: famId, familyName: famName, ordinal: a.ordinal, algorithmName: a.name, enabled: true, isNone: false };
    const sp = window.PedalArt?.resolveSpec ? window.PedalArt.resolveSpec(fake) : null;
    return sp?.realModel || "";
  };

  const makeBpCard = (targetFamId, targetFamName, a, isCurrent, forceTag = "") => {
    const fakeEf = {
      family: targetFamId, familyName: targetFamName, ordinal: a.ordinal,
      algorithmName: a.name, enabled: true, isNone: !!a.isNone, module: 100 + a.ordinal,
    };
    const spec = window.PedalArt?.resolveSpec ? window.PedalArt.resolveSpec(fakeEf) : null;
    const realM = a.isNone ? "" : (spec?.realModel || "");
    const glowCol = window.PedalArt?.skinColor ? window.PedalArt.skinColor(fakeEf, artMode) : (FAMILY_ACCENT[targetFamName] || "#ef4444");
    const artHtml = window.PedalArt ? window.PedalArt.render(fakeEf, artMode) : "";
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "bp-item" + (isCurrent ? " active" : "") + (a.customModFx ? " is-mod-fx" : "");
    btn.style.setProperty("--mc", glowCol);
    if (a.customModFx && a.replaces) btn.title = `${a.name} · Reemplaza a ${a.replaces}`;
    else if (realM) btn.title = `${a.name} — ${realM}`;
    const subTag = a.isNone
      ? "VACÍO"
      : (forceTag
        ? forceTag
        : (isGuestMode
          ? `INVITADO · ${escHtml(realM || targetFamName)}`
          : (a.customModFx ? `GP FORGE · ${escHtml(realM || targetFamName)}` : escHtml(realM || targetFamName))));
    btn.innerHTML = `
      <div class="bp-art">${artHtml}</div>
      <div class="bp-meta">
        <span class="bp-name">${escHtml(a.name)}</span>
        <span class="bp-sub">${subTag}${isCurrent ? " · ACTIVO" : ""}</span>
      </div>
    `;
    btn.addEventListener("click", () => {
      if (state._commitAlgorithm) state._commitAlgorithm(bpState.modIdx, targetFamId, a.ordinal, a.nativeCode);
      closeBlockPicker();
    });
    return btn;
  };

  const grid = document.createElement("div");
  grid.className = "bp-model-grid";
  let shown = 0;

  // Pin loaded User IRs at top of CAB picker, and loaded NAM Amps at top of AMP picker!
  if (fam.id === 5) {
    const loadedIrs = fam.algorithms.filter((a) => {
      if (a.isNone) return false;
      const nc = Number(a.nativeCode) >>> 0;
      const isIr = (nc >= 0x0A100000 && nc <= 0x0A100013) || /^IR\s*\d+/i.test(a.name || "");
      if (!isIr) return false;
      const clean = String(a.name || "").replace(/^IR\s*\d+\s*·\s*/i, "").trim();
      return !!clean && !/^(vac[ií]o|user\s*ir|empty|none)$/i.test(clean);
    }).filter((a) => !q || a.name.toLowerCase().includes(q) || "user ir cabina".includes(q));
    if (loadedIrs.length) {
      const h = document.createElement("div");
      h.className = "bp-sec-hdr";
      h.textContent = `★ MIS CABINAS CARGADAS (USER IR · ${loadedIrs.length})`;
      grid.appendChild(h);
      loadedIrs.forEach((a) => {
        shown++;
        grid.appendChild(makeBpCard(5, "CAB", a, a.ordinal === ef.ordinal, "USER IR CARGADA"));
      });
      const h2 = document.createElement("div");
      h2.className = "bp-sec-hdr";
      h2.textContent = "CABINAS DE FÁBRICA (70) + SLOTS IR";
      grid.appendChild(h2);
    }
  } else if (fam.id === 3) {
    const namFam = state.catalog.families.find((f) => f.id === 11);
    const loadedNams = (namFam?.algorithms || []).filter((a) => {
      if (a.isNone) return false;
      const clean = String(a.name || "").replace(/^NAM\s*\d+\s*·\s*/i, "").trim();
      return !!clean && !/^(vac[ií]o|empty|none)$/i.test(clean);
    }).filter((a) => !q || a.name.toLowerCase().includes(q) || "nam amp captura".includes(q));
    if (loadedNams.length) {
      const h = document.createElement("div");
      h.className = "bp-sec-hdr";
      h.textContent = `★ MIS AMPLIS CARGADOS (NAM A2 · ${loadedNams.length})`;
      grid.appendChild(h);
      loadedNams.forEach((a) => {
        shown++;
        grid.appendChild(makeBpCard(11, "NAM", a, false, "NAM A2 CARGADO"));
      });
      const h2 = document.createElement("div");
      h2.className = "bp-sec-hdr";
      h2.textContent = "AMPLIFICADORES DE FÁBRICA";
      grid.appendChild(h2);
    }
  }

  const items = fam.algorithms.filter((a) => {
    if (isGuestMode && !gsAllowedSet.has(a.nativeCode)) return false;
    if (!q) return true;
    const realM = getModelReal(fam.id, fam.name, a);
    return a.name.toLowerCase().includes(q) || realM.toLowerCase().includes(q);
  });
  items.forEach((a) => {
    shown++;
    grid.appendChild(makeBpCard(fam.id, fam.name, a, a.ordinal === ef.ordinal));
  });
  if (!shown) {
    list.innerHTML = `<div class="hint" style="padding:12px;">Sin resultados en ${escHtml(fam.name)}.</div>`;
    return;
  }
  list.appendChild(grid);
  const activeEl = grid.querySelector(".bp-item.active");
  if (activeEl && !q) activeEl.scrollIntoView({ block: "center" });
}

function formatBranchPan(val) {
  const n = Math.round(Number(val) || 0);
  if (n === 0) return "C";
  return n < 0 ? `L${Math.abs(n)}` : `R${n}`;
}

function chainFxGroupLen(group, start, split, end) {
  if (group === 0) return start;
  if (group === 1) return Math.max(0, split - start);
  if (group === 2) return Math.max(0, end - split);
  if (group === 3) return Math.max(0, 11 - end);
  return 0;
}

function chainFxValidPair(sg, sr, rg, rr) {
  if (sg < 0 || sg > 3 || rg < 0 || rg > 3) return false;
  const s = (sg << 4) | (sr & 0x0f);
  const r = (rg << 4) | (rr & 0x0f);
  return sg === rg ? s <= r : (sg !== 3 && rg !== 0);
}

function populateChainFxRankSelect(sel, group, start, split, end, desiredRank, preset = null) {
  if (!sel) return;
  const len = chainFxGroupLen(group, start, split, end);
  const clamped = Math.max(0, Math.min(len, Number(desiredRank) || 0));
  const p = preset || state.device?.preset;
  const base = group === 0 ? 0 : (group === 1 ? start : (group === 2 ? split : end));
  const chain = p?.chain || [];
  const effects = p?.effects || [];
  const labelAt = (idx) => {
    const m = chain[base + idx];
    const ef = effects[m];
    return ef ? ef.familyName : `#${idx + 1}`;
  };
  sel.innerHTML = "";
  for (let i = 0; i <= len; i++) {
    const opt = document.createElement("option");
    opt.value = String(i);
    if (len === 0) opt.textContent = "En esta rama (vacía)";
    else if (i === 0) opt.textContent = `Al inicio (antes de ${labelAt(0)})`;
    else if (i === len) opt.textContent = `Al final (después de ${labelAt(len - 1)})`;
    else opt.textContent = `Entre ${labelAt(i - 1)} y ${labelAt(i)}`;
    sel.appendChild(opt);
  }
  sel.value = String(clamped);
}

function updateChainFxUiState(start, split, end, dcEnabled) {
  const modeEl = $("dcFxMode");
  const sgEl = $("dcFxSendGroup");
  const srEl = $("dcFxSendRank");
  const rgEl = $("dcFxRetGroup");
  const rrEl = $("dcFxRetRank");
  const hintEl = $("dcFxHint");
  const applyBtn = $("btnApplyChainFx");
  if (!modeEl || !sgEl || !srEl || !rgEl || !rrEl) return;

  const mode = modeEl.value || "off";
  const isOn = mode !== "off";
  const sg = Number(sgEl.value);
  const rg = Number(rgEl.value);
  populateChainFxRankSelect(srEl, sg, start, split, end, srEl.value);
  populateChainFxRankSelect(rrEl, rg, start, split, end, rrEl.value);
  const sr = Number(srEl.value);
  const rr = Number(rrEl.value);

  document.querySelectorAll(".dc-fx-seg-btn").forEach((b) => {
    b.classList.toggle("active", b.dataset.fxmode === mode);
    b.disabled = !dcEnabled;
  });
  $("dcFxPlaces")?.classList.toggle("disabled", !dcEnabled || !isOn);
  sgEl.disabled = !dcEnabled || !isOn;
  srEl.disabled = !dcEnabled || !isOn;
  rgEl.disabled = !dcEnabled || !isOn;
  rrEl.disabled = !dcEnabled || !isOn;
  modeEl.disabled = !dcEnabled;

  if (!dcEnabled) {
    if (hintEl) hintEl.textContent = "Activá Dual Chain arriba para combinar tus 2 cadenas con el FX Loop físico.";
    if (applyBtn) applyBtn.disabled = true;
    return;
  }
  if (!isOn) {
    if (hintEl) hintEl.textContent = "Solo Dual Chain (el FX Loop externo queda desactivado).";
    if (applyBtn) {
      applyBtn.disabled = false;
      applyBtn.classList.remove("btn-fx-dirty");
    }
    return;
  }
  const valid = chainFxValidPair(sg, sr, rg, rr);
  if (applyBtn) {
    applyBtn.disabled = !valid;
    applyBtn.classList.toggle("btn-fx-dirty", !!(valid && state.dcFxDirty));
  }
  if (hintEl) {
    const names = ["Entrada", "Cadena A", "Cadena B", "Salida"];
    hintEl.textContent = valid
      ? `↑ SEND en ${names[sg]} → ↓ RETURN en ${names[rg]} (${mode === "series" ? "En Serie" : "En Paralelo"}).${state.dcFxDirty ? " Tocá «Aplicar CHAIN + FX Loop» para grabarlo en la GP-200." : " Activo en la GP-200."}`
      : "Orden inválido: ↑ SEND tiene que ir antes o en el mismo lugar que ↓ RETURN (nunca Salida → Entrada).";
  }
}

function renderDualChain(dc, preset = null) {
  if (!dc) return;
  const fx = dc.chainFx || { enabled: false, mode: "off", sendGroup: 2, sendRank: 0, returnGroup: 2, returnRank: 0 };
  $("dcIndicatorDot").classList.toggle("on", !!dc.enabled);
  const fxTag = dc.enabled && fx.enabled ? (fx.mode === "series" ? " + FX" : " + FX PAR") : "";
  $("dualChainBadge").textContent = dc.enabled ? `ON${fxTag}` : "OFF";
  $("dcEnabled").checked = dc.enabled;
  $("dcStart").value = dc.start;
  $("dcSplit").value = dc.split;
  $("dcEnd").value = dc.end;
  $("dcBlend").value = Math.round(dc.blend);
  $("dcBlendVal").textContent = Math.round(dc.blend);
  $("dcAlign").value = dc.align;
  $("dcAlignVal").textContent = dc.align;
  $("dcInvert").checked = dc.inverted;
  $("btnDcInvertPill")?.classList.toggle("on", !!dc.inverted);
  $("dcMixerGrid")?.classList.toggle("disabled", !dc.enabled);
  $("dcQuickTip").innerHTML = dc.enabled
    ? "Arrastrá cualquier pedal arriba entre <strong>Entrada</strong>, <strong>Cadena A</strong>, <strong>Cadena B</strong> y <strong>Salida</strong>."
    : "Activá el interruptor para dividir tu pedalera en dos cadenas paralelas <strong>A</strong> y <strong>B</strong>.";

  // Mod 0.8: Pan A / Pan B
  const panA = Math.max(-100, Math.min(100, Math.round(Number(dc.panA || 0))));
  const panB = Math.max(-100, Math.min(100, Math.round(Number(dc.panB || 0))));
  const panSupported = dc.branchPanSupported !== false;
  const panCanEdit = !!dc.enabled && panSupported;
  if ($("dcPanA")) {
    $("dcPanA").value = panA;
    $("dcPanA").disabled = !panCanEdit;
    $("dcPanAVal").textContent = formatBranchPan(panA);
    $("dcPanAVal").disabled = !panCanEdit;
  }
  if ($("dcPanB")) {
    $("dcPanB").value = panB;
    $("dcPanB").disabled = !panCanEdit;
    $("dcPanBVal").textContent = formatBranchPan(panB);
    $("dcPanBVal").disabled = !panCanEdit;
  }
  document.querySelectorAll(".dc-pan-card").forEach((c) => {
    c.classList.toggle("disabled", !panCanEdit);
    c.title = !panSupported
      ? "Requiere Goaltoday Custom Firmware v0.8+"
      : (!dc.enabled ? "Activá Dual Chain para ajustar Pan A / Pan B" : "");
  });
  if ($("dcPanStereoTip")) {
    $("dcPanStereoTip").classList.toggle("hidden", !(dc.enabled && (panA !== 0 || panB !== 0)));
  }

  // Mod 0.8: CHAIN + FX Loop (skip clobbering while user is actively editing endpoints)
  if ($("dcFxMode") && !state.dcFxDirty) {
    $("dcFxMode").value = fx.enabled ? fx.mode : "off";
    $("dcFxSendGroup").value = String(fx.sendGroup ?? 2);
    $("dcFxRetGroup").value = String(fx.returnGroup ?? 2);
    populateChainFxRankSelect($("dcFxSendRank"), Number(fx.sendGroup ?? 2), dc.start, dc.split, dc.end, fx.sendRank ?? 0, preset);
    populateChainFxRankSelect($("dcFxRetRank"), Number(fx.returnGroup ?? 2), dc.start, dc.split, dc.end, fx.returnRank ?? 0, preset);
    if ($("dcFxBadge")) {
      $("dcFxBadge").textContent = fx.enabled ? (fx.mode === "series" ? "SERIE" : "PARALELO") : "OFF";
    }
    updateChainFxUiState(dc.start, dc.split, dc.end, !!dc.enabled);
  }

  renderDualVisualMap(preset || state.device?.preset, dc);

  // GP Forge v35+ Second Split (C/D)
  const cdBox = $("dcSplitCdBox");
  const gpfExt = state.device?.gpforgeExt;
  if (cdBox) {
    const cdSupp = !!(gpfExt && gpfExt.splitCdSupported);
    cdBox.classList.toggle("hidden", !cdSupp);
    if (cdSupp) {
      const cd = gpfExt.splitCd || { enabled: false, start: Math.min(10, Number(dc.end || 7)), split: Math.min(11, Number(dc.end || 7) + 1), end: 11, blend: 50, panC: 0, panD: 0, delayMs: 0, inverted: false };
      if ($("dcCdEnabled")) $("dcCdEnabled").checked = !!cd.enabled;
      if ($("dcCdBadge")) $("dcCdBadge").textContent = cd.enabled ? "ON · C/D" : "OFF";
      if ($("dcCdStart")) $("dcCdStart").value = cd.start;
      if ($("dcCdSplit")) $("dcCdSplit").value = cd.split;
      if ($("dcCdEnd")) $("dcCdEnd").value = cd.end;
      if ($("dcCdBlend")) $("dcCdBlend").value = Math.round(cd.blend ?? 50);
      if ($("dcCdBlendVal")) $("dcCdBlendVal").textContent = String(Math.round(cd.blend ?? 50));
      if ($("dcCdPanC")) $("dcCdPanC").value = cd.panC ?? 0;
      if ($("dcCdPanCVal")) $("dcCdPanCVal").textContent = String(cd.panC ?? 0);
      if ($("dcCdPanD")) $("dcCdPanD").value = cd.panD ?? 0;
      if ($("dcCdPanDVal")) $("dcCdPanDVal").textContent = String(cd.panD ?? 0);
      if ($("dcCdDelay")) $("dcCdDelay").value = cd.delayMs ?? 0;
      if ($("dcCdDelayVal")) $("dcCdDelayVal").textContent = Number(cd.delayMs ?? 0).toFixed(1);
      if ($("dcCdInvert")) $("dcCdInvert").checked = !!cd.inverted;
    }
  }
}

function renderDualVisualMap(p, dc) {
  const wrap = $("dcVisualMap");
  if (!wrap || !p) return;
  const enabled = dc ? !!dc.enabled : $("dcEnabled").checked;
  const start = dc ? Number(dc.start) : Number($("dcStart").value);
  const split = dc ? Number(dc.split) : Number($("dcSplit").value);
  const end = dc ? Number(dc.end) : Number($("dcEnd").value);
  const fxMode = $("dcFxMode") ? $("dcFxMode").value : (dc?.chainFx?.mode || "off");
  const fxOn = enabled && fxMode !== "off";
  const sg = $("dcFxSendGroup") ? Number($("dcFxSendGroup").value) : (dc?.chainFx?.sendGroup ?? 2);
  const sr = $("dcFxSendRank") ? Number($("dcFxSendRank").value) : (dc?.chainFx?.sendRank ?? 0);
  const rg = $("dcFxRetGroup") ? Number($("dcFxRetGroup").value) : (dc?.chainFx?.returnGroup ?? 2);
  const rr = $("dcFxRetRank") ? Number($("dcFxRetRank").value) : (dc?.chainFx?.returnRank ?? 0);

  function endpointSlotIndex(group, rank) {
    const base = group === 0 ? 0 : (group === 1 ? start : (group === 2 ? split : end));
    const len = chainFxGroupLen(group, start, split, end);
    if (len === 0) return Math.min(10, Math.max(0, base > 0 ? base - 1 : 0));
    return Math.min(10, base + Math.min(rank, len - 1));
  }
  const sendIdx = fxOn ? endpointSlotIndex(sg, sr) : -1;
  const retIdx = fxOn ? endpointSlotIndex(rg, rr) : -1;

  wrap.innerHTML = "";
  (p.chain || []).forEach((modIdx, pos) => {
    const ef = p.effects[modIdx];
    let cls = "";
    let tag = "SERIE";
    if (enabled) {
      if (pos < start) tag = "PRE";
      else if (pos >= start && pos < split) { cls = "path-a"; tag = "PATH A"; }
      else if (pos >= split && pos < end) { cls = "path-b"; tag = "PATH B"; }
      else tag = "POST";
    }
    const markers = [];
    if (pos === sendIdx) markers.push('<span class="dc-map-marker send">↑ SEND</span>');
    if (pos === retIdx) markers.push('<span class="dc-map-marker ret">↓ RET</span>');
    const node = document.createElement("div");
    node.className = "dc-map-node " + cls;
    node.innerHTML = `
      <span class="dc-map-tag">${tag}</span>
      <strong>${escHtml(ef.familyName)}</strong>
      <span>#${pos}</span>
      ${markers.join("")}
    `;
    wrap.appendChild(node);
  });
}

let _gpfViewingDualModule = null;

function renderGpfDualSlotBar(ef) {
  const bar = $("gpfDualSlotBar");
  if (!bar) return;
  const ext = state.device?.gpforgeExt;
  const supported = !!(ext && ext.dualSlotSupported && ef.module < 10 && !state.device?.offlineMode);
  bar.classList.toggle("hidden", !supported);
  if (!supported) {
    _gpfViewingDualModule = null;
    return null;
  }
  const dual = (ext.dualEffects || {})[String(ef.module)] || null;
  if (!dual && _gpfViewingDualModule === ef.module) _gpfViewingDualModule = null;
  const viewingDual = !!(dual && _gpfViewingDualModule === ef.module);

  if ($("gpfDualSlotsMeta")) $("gpfDualSlotsMeta").textContent = `Ranuras: ${ext.usedSlots || 0}/${ext.maxSlots || 5}`;
  $("btnGpfViewMain")?.classList.toggle("btn-primary", !viewingDual);
  $("btnGpfViewMain")?.classList.toggle("btn-ghost", viewingDual);
  const bDual = $("btnGpfViewDual");
  if (bDual) {
    bDual.classList.toggle("hidden", !dual);
    if (dual) {
      bDual.textContent = `2° · ${dual.algorithmName}${dual.alternating ? " (Alt)" : ""}`;
      bDual.classList.toggle("btn-primary", viewingDual);
      bDual.classList.toggle("btn-ghost", !viewingDual);
    }
  }
  $("gpfDualAddWrap")?.classList.toggle("hidden", !!dual);
  $("gpfDualActiveWrap")?.classList.toggle("hidden", !dual);
  if (dual) {
    if ($("gpfDualEnabledChk")) $("gpfDualEnabledChk").checked = !!dual.enabled;
    if ($("gpfDualAltChk")) {
      $("gpfDualAltChk").checked = !!dual.alternating;
      $("gpfDualAltChk").disabled = !ext.ampPerSceneSupported;
    }
  } else {
    const sel = $("gpfDualPickSelect");
    const dupMap = state.catalog?.gpforgeDup || {};
    if (sel && !sel.dataset.builtRev || (sel && sel.dataset.builtRev !== String(state.catalog?.catalogRevision || ""))) {
      sel.innerHTML = "";
      (state.catalog?.families || []).forEach((fam) => {
        const compat = (fam.algorithms || []).filter((a) => !a.isNone && dupMap[`${fam.id}:${a.ordinal}`]);
        if (!compat.length) return;
        const og = document.createElement("optgroup");
        og.label = fam.name;
        compat.forEach((a) => {
          const opt = document.createElement("option");
          opt.value = `${fam.id}:${a.ordinal}`;
          opt.textContent = a.name;
          og.appendChild(opt);
        });
        sel.appendChild(og);
      });
      sel.dataset.builtRev = String(state.catalog?.catalogRevision || "");
    }
  }
  return viewingDual ? dual : null;
}

function renderInspector(p) {
  const ef = p.effects[state.selectedModule];
  if (!ef || !state.catalog) return;

  const activeDual = renderGpfDualSlotBar(ef);
  const shownEf = activeDual
    ? { ...activeDual, physicalName: `${ef.physicalName} · 2° Efecto`, __isGpfDual: true }
    : ef;

  const accent = (window.PedalArt && typeof window.PedalArt.skinColor === "function")
    ? window.PedalArt.skinColor(shownEf, pedalArtMode())
    : (FAMILY_ACCENT[shownEf.familyName] || "#5b8cff");
  document.documentElement.style.setProperty("--glow-color", accent + "2b");

  const pill = $("inspFamilyPill");
  pill.textContent = shownEf.familyName;
  pill.className = `fam-pill fam-pill-btn fam-${shownEf.familyName}`;
  $("inspTitle").textContent = shownEf.algorithmName;
  $("inspSub").textContent = activeDual
    ? `Slot ${ef.module + 1} · 2° Efecto (${activeDual.alternating ? "Alterna con principal / Ampli por Escena" : "En serie después del principal"})`
    : `Slot ${ef.module + 1} · ${ef.physicalName}`;

  const byp = $("inspBypassBtn");
  byp.textContent = shownEf.enabled ? "● ACTIVO" : "○ BYPASS";
  byp.className = "btn btn-sm " + (shownEf.enabled ? "btn-primary" : "btn-ghost");

  const showcase = $("pedalShowcase");
  showcase.className = `pedal-showcase fam-${shownEf.familyName}` + (shownEf.enabled ? "" : " bypassed");
  showcase.style.setProperty("--sc-accent", accent);
  const svgWrap = $("inspSvgWrap");
  if (window.PedalArt) {
    svgWrap.innerHTML = window.PedalArt.render(shownEf, pedalArtMode());
  }

  renderParams(shownEf, accent);
  renderGearInfo(shownEf);
  requestAnimationFrame(positionInspectorPointer);
}

function renderGearInfo(ef) {
  if (!window.GearInfo) return;
  const info = window.GearInfo.lookup(ef);
  $("giEmulates").textContent = info.emulates || "—";
  $("giTone").textContent = info.tone || "—";
  $("giUsage").textContent = info.usage || "—";
  $("giTip").textContent = info.tip || "—";
  const gWrap = $("giGenres");
  gWrap.innerHTML = "";
  (info.genres || []).forEach((g) => {
    const sp = document.createElement("span");
    sp.className = "gear-chip";
    sp.textContent = g;
    gWrap.appendChild(sp);
  });
}

const knobPageState = { key: "", page: 0 };

// Goaltoday 0.8.2 / GP-200 official Sync rhythmic divisions (wire values 0..10)
const PC_SYNC_DIV_MENUS = [
  { name: "1/1", value: 0 },
  { name: "1/2", value: 1 },
  { name: "1/2D", value: 2 },
  { name: "1/2T", value: 3 },
  { name: "1/4", value: 4 },
  { name: "1/4D", value: 5 },
  { name: "1/4T", value: 6 },
  { name: "1/8", value: 7 },
  { name: "1/8D", value: 8 },
  { name: "1/8T", value: 9 },
  { name: "1/16", value: 10 },
];

function renderParams(ef, accentColor) {
  const grid = $("paramsGrid");
  const pager = $("knobsPager");
  grid.innerHTML = "";
  if (!ef.paramDefs || ef.paramDefs.length === 0) {
    if (pager) pager.classList.add("hidden");
    grid.style.removeProperty("--knob-cols");
    grid.innerHTML = `<div class="hint">Este bloque no tiene parámetros editables (o está en NONE).</div>`;
    return;
  }

  const key = `${ef.module}:${ef.family}:${ef.ordinal}`;
  if (knobPageState.key !== key) {
    knobPageState.key = key;
    knobPageState.page = 0;
  }

  const total = ef.paramDefs.length;
  // GP-200 style horizontal layout: 1 single row (up to 6 big knobs per page; 5/page for 13+ params like Parametric EQ)
  const perPage = total <= 6 ? total : (total <= 12 ? Math.ceil(total / 2) : 5);
  const pageCount = Math.ceil(total / perPage);
  if (knobPageState.page >= pageCount) knobPageState.page = 0;

  const start = knobPageState.page * perPage;
  const end = Math.min(total, start + perPage);
  const visible = ef.paramDefs.slice(start, end);

  grid.style.setProperty("--knob-cols", String(Math.max(1, visible.length)));

  if (pager) {
    if (pageCount > 1) {
      pager.classList.remove("hidden");
      $("knobsPageInfo").textContent = `PÁGINA ${knobPageState.page + 1} DE ${pageCount} · PERILLAS ${start + 1}–${end} DE ${total}`;
      $("btnKnobPrevPage").disabled = knobPageState.page === 0;
      $("btnKnobNextPage").disabled = knobPageState.page >= pageCount - 1;
      const pills = $("knobsPagePills");
      pills.innerHTML = "";
      for (let pi = 0; pi < pageCount; pi++) {
        const b = document.createElement("button");
        b.type = "button";
        b.className = "mode-pill" + (pi === knobPageState.page ? " active" : "");
        b.textContent = `PÁG ${pi + 1}`;
        b.addEventListener("click", () => {
          knobPageState.page = pi;
          renderParams(ef, accentColor);
        });
        pills.appendChild(b);
      }
      $("btnKnobPrevPage").onclick = () => {
        if (knobPageState.page > 0) { knobPageState.page--; renderParams(ef, accentColor); }
      };
      $("btnKnobNextPage").onclick = () => {
        if (knobPageState.page < pageCount - 1) { knobPageState.page++; renderParams(ef, accentColor); }
      };
    } else {
      pager.classList.add("hidden");
    }
  }

  visible.forEach((pd) => {
    const curVal = Number(ef.parameters[pd.slot] ?? pd.default);
    const isSyncBound = pd.syncSlot != null && Number(ef.parameters[pd.syncSlot] ?? 0) >= 0.5;
    const rawMenus = (pd.menus && pd.menus.length > 0)
      ? pd.menus
      : (pd.kind === "Switch" ? [{ name: "OFF", value: 0 }, { name: "ON", value: 1 }] : null);
    const effMenus = isSyncBound ? PC_SYNC_DIV_MENUS : rawMenus;
    const dispName = isSyncBound ? `${pd.name} (Sync)` : pd.name;

    if (effMenus && effMenus.length > 0) {
      const isToggle = !isSyncBound && effMenus.length === 2;
      const curMatch = isSyncBound ? Math.round(curVal) : curVal;
      const activeOpt = effMenus.find((m) => Number(m.value) === curMatch) || (isSyncBound ? effMenus[4] : effMenus[0]);
      const isOn = isToggle && activeOpt && Number(activeOpt.value) === Number(effMenus[1].value);

      const box = document.createElement("div");
      box.className = "kcell-menu" + (isOn ? " is-on" : "");
      box.style.setProperty("--menu-accent", accentColor || "var(--fg)");
      box.title = isToggle
        ? `${dispName}: clic para alternar (${effMenus[0].name} / ${effMenus[1].name})`
        : `${dispName}: clic para elegir opción o usá la rueda`;
      box.innerHTML = `
        <div class="kcell-menu-dial">
          ${isToggle
            ? `<span class="kcell-menu-led"></span><span>${escHtml(activeOpt?.name || "—")}</span>`
            : `<span class="kcell-menu-caret">▾</span>`}
        </div>
        <div class="kcell-val">${escHtml(activeOpt?.name || "—")}</div>
        <div class="knob-label">${escHtml(dispName)}</div>
      `;

      const applyMenuVal = (nv) => {
        const opt = effMenus.find((m) => Number(m.value) === Number(nv)) || (isSyncBound ? effMenus[4] : effMenus[0]);
        const onNow = isToggle && opt && Number(opt.value) === Number(effMenus[1].value);
        ef.parameters[pd.slot] = Number(opt.value);
        box.classList.toggle("is-on", onNow);
        const valEl = box.querySelector(".kcell-val");
        if (valEl) valEl.textContent = opt?.name || "—";
        if (isToggle) {
          const sp = box.querySelector(".kcell-menu-dial span:last-child");
          if (sp) sp.textContent = opt?.name || "—";
        }
        if (window.PedalArt) {
          $("inspSvgWrap").innerHTML = window.PedalArt.render(ef, pedalArtMode());
        }
        sendParamDebounced(ef.module, pd.slot, Number(opt.value), true);
        // If this toggle drives a Sync-bound Time/Rate parameter, normalize linked slot and immediately re-render knobs
        const linkedSync = ef.paramDefs.filter((other) => other.syncSlot === pd.slot);
        if (linkedSync.length) {
          linkedSync.forEach((other) => {
            const curOther = Number(ef.parameters[other.slot] ?? other.default ?? 0);
            if (Number(opt.value) >= 0.5) {
              if (curOther > 10 || curOther < 0) {
                ef.parameters[other.slot] = 4; // 1/4 default
                sendParamDebounced(ef.module, other.slot, 4, true);
              }
            } else if (curOther <= 10 && Number(other.min) >= 20) {
              const defVal = Number(other.default || 500);
              ef.parameters[other.slot] = defVal;
              sendParamDebounced(ef.module, other.slot, defVal, true);
            }
          });
          renderParams(ef, accentColor);
        }
      };

      box.addEventListener("click", (ev) => {
        ev.stopPropagation();
        document.querySelectorAll(".pc-menu-popover").forEach((p) => p.remove());
        if (isToggle) {
          const curNow = Number(ef.parameters[pd.slot] ?? pd.default);
          const nextOpt = curNow === Number(effMenus[0].value) ? effMenus[1] : effMenus[0];
          applyMenuVal(nextOpt.value);
          return;
        }
        const pop = document.createElement("div");
        pop.className = "pc-menu-popover";
        pop.style.setProperty("--menu-accent", accentColor || "var(--fg)");
        const curNow = isSyncBound ? Math.round(Number(ef.parameters[pd.slot] ?? 4)) : Number(ef.parameters[pd.slot] ?? pd.default);
        effMenus.forEach((m) => {
          const b = document.createElement("button");
          b.type = "button";
          b.className = "pc-menu-opt" + (Number(m.value) === curNow ? " active" : "");
          b.innerHTML = `<span>${escHtml(m.name)}</span>${Number(m.value) === curNow ? "<span>●</span>" : ""}`;
          b.addEventListener("click", (e2) => {
            e2.stopPropagation();
            applyMenuVal(m.value);
            pop.remove();
          });
          pop.appendChild(b);
        });
        document.body.appendChild(pop);
        const r = box.getBoundingClientRect();
        const pw = pop.offsetWidth || 180;
        const ph = pop.offsetHeight || 200;
        const left = Math.max(8, Math.min(window.innerWidth - pw - 8, r.left + r.width / 2 - pw / 2));
        const top = (r.bottom + ph + 8 < window.innerHeight) ? (r.bottom + 6) : Math.max(8, r.top - ph - 6);
        pop.style.left = `${left}px`;
        pop.style.top = `${top}px`;
        const dismiss = (e3) => {
          if (!pop.contains(e3.target)) {
            pop.remove();
            document.removeEventListener("pointerdown", dismiss, true);
          }
        };
        setTimeout(() => document.addEventListener("pointerdown", dismiss, true), 0);
      });

      box.addEventListener("wheel", (ev) => {
        ev.preventDefault();
        const curNow = isSyncBound ? Math.round(Number(ef.parameters[pd.slot] ?? 4)) : Number(ef.parameters[pd.slot] ?? pd.default);
        const rawIdx = effMenus.findIndex((m) => Number(m.value) === curNow);
        const idx = rawIdx >= 0 ? rawIdx : (isSyncBound ? 4 : 0);
        const nextIdx = Math.max(0, Math.min(effMenus.length - 1, idx + (ev.deltaY < 0 ? 1 : -1)));
        if (nextIdx !== idx) applyMenuVal(effMenus[nextIdx].value);
      }, { passive: false });

      grid.appendChild(box);
    } else {
      const step = pd.step > 0 ? pd.step : (pd.max - pd.min <= 10 ? 0.1 : 1);
      const knob = createRotaryKnob({
        label: pd.name,
        value: curVal,
        min: pd.min,
        max: pd.max,
        step,
        defaultVal: pd.default,
        unit: pd.unit || "",
        color: accentColor,
        onChange: (v) => {
          ef.parameters[pd.slot] = v;
          if (window.PedalArt) {
            $("inspSvgWrap").innerHTML = window.PedalArt.render(ef, pedalArtMode());
          }
          sendParamDebounced(ef.module, pd.slot, v, false);
        },
        onCommit: (v) => {
          ef.parameters[pd.slot] = v;
          sendParamDebounced(ef.module, pd.slot, v, true);
        },
      });
      grid.appendChild(knob);
    }
  });
}

const _paramPending = new Map();
let _paramInFlight = false;
let _paramLastSentAt = 0;
let _paramFlushTimer = null;

async function _flushParamQueue() {
  if (_paramInFlight || !_paramPending.size) return;
  _paramInFlight = true;
  try {
    while (_paramPending.size) {
      const [[key, item]] = _paramPending.entries();
      _paramPending.delete(key);
      _paramLastSentAt = performance.now();
      if (item.isDual) {
        const upd = await api("/api/gpforge/dual-effect", {
          method: "POST",
          body: { module: item.module, action: "update", paramSlot: item.slot, value: item.value },
        });
        if (upd && upd.preset) state.device = upd;
      } else {
        await api("/api/effect/param", { method: "POST", body: item });
      }
    }
  } catch (err) {
    toast(err.message, "error");
  } finally {
    _paramInFlight = false;
    if (_paramPending.size) {
      clearTimeout(_paramFlushTimer);
      _paramFlushTimer = setTimeout(_flushParamQueue, 12);
    }
  }
}

function sendParamDebounced(module, slot, value, immediate) {
  const isDual = _gpfViewingDualModule === module;
  const key = `${isDual ? "d:" : ""}${module}:${slot}`;
  _paramPending.set(key, { module, slot, value, isDual });
  clearTimeout(_paramFlushTimer);
  const elapsed = performance.now() - _paramLastSentAt;
  if (immediate || (!_paramInFlight && elapsed >= 18)) {
    void _flushParamQueue();
  } else {
    _paramFlushTimer = setTimeout(_flushParamQueue, Math.max(8, 18 - elapsed));
  }
}

// GP Forge v38 UI Controls (2nd Effect per Slot / Amp per Scene + Split C/D)
(() => {
  $("btnGpfViewMain")?.addEventListener("click", () => {
    _gpfViewingDualModule = null;
    if (state.device?.preset) renderInspector(state.device.preset);
  });
  $("btnGpfViewDual")?.addEventListener("click", () => {
    _gpfViewingDualModule = state.selectedModule;
    if (state.device?.preset) renderInspector(state.device.preset);
  });
  $("btnGpfDualAdd")?.addEventListener("click", async () => {
    const val = $("gpfDualPickSelect")?.value || "";
    const [fStr, oStr] = val.split(":");
    if (!fStr || !oStr) return;
    try {
      const updated = await api("/api/gpforge/dual-effect", {
        method: "POST",
        body: { module: state.selectedModule, action: "set", family: Number(fStr), ordinal: Number(oStr) },
      });
      state.device = updated;
      _gpfViewingDualModule = state.selectedModule;
      renderAll();
      toast("✓ 2° efecto agregado en este slot", "ok");
    } catch (err) { toast(err.message, "error"); }
  });
  $("btnGpfDualRemove")?.addEventListener("click", async () => {
    try {
      const updated = await api("/api/gpforge/dual-effect", {
        method: "POST",
        body: { module: state.selectedModule, action: "remove" },
      });
      state.device = updated;
      _gpfViewingDualModule = null;
      renderAll();
      toast("2° efecto quitado del slot", "ok");
    } catch (err) { toast(err.message, "error"); }
  });
  $("gpfDualEnabledChk")?.addEventListener("change", async (e) => {
    try {
      const updated = await api("/api/gpforge/dual-effect", {
        method: "POST",
        body: { module: state.selectedModule, action: "update", enabled: !!e.target.checked },
      });
      state.device = updated;
      renderAll();
    } catch (err) { toast(err.message, "error"); }
  });
  $("gpfDualAltChk")?.addEventListener("change", async (e) => {
    try {
      const updated = await api("/api/gpforge/dual-effect", {
        method: "POST",
        body: { module: state.selectedModule, action: "update", alternating: !!e.target.checked },
      });
      state.device = updated;
      renderAll();
      toast(e.target.checked ? "✓ Modo Ampli por Escena / Alternar activado" : "Modo en serie activado", "ok");
    } catch (err) { toast(err.message, "error"); }
  });

  const syncCdReadouts = () => {
    if ($("dcCdBlendVal") && $("dcCdBlend")) $("dcCdBlendVal").textContent = $("dcCdBlend").value;
    if ($("dcCdPanCVal") && $("dcCdPanC")) $("dcCdPanCVal").textContent = $("dcCdPanC").value;
    if ($("dcCdPanDVal") && $("dcCdPanD")) $("dcCdPanDVal").textContent = $("dcCdPanD").value;
    if ($("dcCdDelayVal") && $("dcCdDelay")) $("dcCdDelayVal").textContent = Number($("dcCdDelay").value || 0).toFixed(1);
  };
  ["dcCdBlend", "dcCdPanC", "dcCdPanD", "dcCdDelay"].forEach((id) => $(id)?.addEventListener("input", syncCdReadouts));

  async function applySplitCd(overrideEnabled = null) {
    try {
      const updated = await api("/api/gpforge/split-cd", {
        method: "POST",
        body: {
          enabled: overrideEnabled === null ? !!$("dcCdEnabled")?.checked : !!overrideEnabled,
          start: Number($("dcCdStart")?.value || 8),
          split: Number($("dcCdSplit")?.value || 9),
          end: Number($("dcCdEnd")?.value || 11),
          blend: Number($("dcCdBlend")?.value || 50),
          panC: Number($("dcCdPanC")?.value || 0),
          panD: Number($("dcCdPanD")?.value || 0),
          delayMs: Number($("dcCdDelay")?.value || 0),
          inverted: !!$("dcCdInvert")?.checked,
        },
      });
      state.device = updated;
      renderAll();
      toast(updated?.gpforgeExt?.splitCd?.enabled ? "✓ Split C/D aplicado" : "Split C/D apagado", "ok");
    } catch (err) {
      toast(err.message, "error");
      if (state.device?.dualChain) renderDualChain(state.device.dualChain, state.device.preset);
    }
  }
  $("dcCdEnabled")?.addEventListener("change", (e) => void applySplitCd(!!e.target.checked));
  $("btnApplySplitCd")?.addEventListener("click", () => void applySplitCd(null));
})();

/* ==================== PATCH SETTINGS MODAL (CTRL, EXP 1/2, QUICK & LOOP) ==================== */
function buildParamOptionsHtml(p, includeSpecialQuick = false) {
  let html = `<option value="255:0">— OFF (Sin asignar) —</option>`;
  if (includeSpecialQuick) {
    html += `<optgroup label="Preset"><option value="11:255">Patch Volume</option><option value="12:255">Patch Tempo (BPM)</option></optgroup>`;
  }
  (p.effects || []).forEach((ef) => {
    if (ef.isNone || !ef.paramDefs || !ef.paramDefs.length) return;
    html += `<optgroup label="Slot ${ef.module + 1} · ${escHtml(ef.familyName)} (${escHtml(ef.algorithmName)})">`;
    ef.paramDefs.forEach((pd) => {
      html += `<option value="${ef.module}:${pd.slot}">${escHtml(ef.familyName)} · ${escHtml(pd.name)}</option>`;
    });
    html += `</optgroup>`;
  });
  return html;
}

const _pmState = {
  ctrl: 0,
  quick: 0,
  quickMod: null,
  expBank: 0,
  expSweep: 50,
};

function renderHwKnobSvg(norm, accent, size = 56, disabled = false) {
  const n = Math.max(0, Math.min(1, Number.isFinite(norm) ? norm : 0));
  const r = 21;
  const cx = 28, cy = 28;
  const startDeg = 135;
  const sweepDeg = 270;
  const angDeg = startDeg + n * sweepDeg;
  const toXY = (deg, rad) => {
    const a = (deg * Math.PI) / 180;
    return [cx + rad * Math.cos(a), cy + rad * Math.sin(a)];
  };
  const arcPath = (d0, d1) => {
    if (Math.abs(d1 - d0) < 0.5) return "";
    const [x0, y0] = toXY(d0, r);
    const [x1, y1] = toXY(d1, r);
    const large = Math.abs(d1 - d0) > 180 ? 1 : 0;
    return `M ${x0.toFixed(2)} ${y0.toFixed(2)} A ${r} ${r} 0 ${large} 1 ${x1.toFixed(2)} ${y1.toFixed(2)}`;
  };
  const [px, py] = toXY(angDeg, 13);
  const [ix, iy] = toXY(angDeg, 5);
  const col = disabled ? "#475569" : (accent || "var(--accent, #ef4444)");
  return `
    <svg width="${size}" height="${size}" viewBox="0 0 56 56" style="display:block;overflow:visible;">
      <path d="${arcPath(startDeg, startDeg + sweepDeg)}" fill="none" stroke="rgba(148,163,184,0.22)" stroke-width="4" stroke-linecap="round"/>
      ${n > 0.005 ? `<path d="${arcPath(startDeg, angDeg)}" fill="none" stroke="${col}" stroke-width="4" stroke-linecap="round"/>` : ""}
      <circle cx="${cx}" cy="${cy}" r="15.5" fill="#181c24" stroke="${disabled ? "rgba(148,163,184,0.2)" : col}" stroke-opacity="0.5" stroke-width="1.4"/>
      <line x1="${ix.toFixed(2)}" y1="${iy.toFixed(2)}" x2="${px.toFixed(2)}" y2="${py.toFixed(2)}" stroke="${disabled ? "#64748b" : "#f8fafc"}" stroke-width="2.4" stroke-linecap="round"/>
    </svg>
  `;
}

function createHwRotaryKnob({ label, min = 0, max = 100, step = 1, value = 0, defaultVal = null, accent = "", size = 56, disabled = false, formatValue = null, onInput = null, onCommit = null }) {
  let cur = Number.isFinite(Number(value)) ? Number(value) : min;
  const wrap = document.createElement("div");
  wrap.className = "hw-rotary-mini" + (disabled ? " disabled" : "");
  wrap.title = disabled ? "Sin asignar" : "Arrastrá verticalmente o usá la rueda · Doble clic = Reset";

  const lblEl = document.createElement("span");
  lblEl.className = "hw-rotary-lbl";
  lblEl.textContent = label;

  const svgHost = document.createElement("div");
  const valEl = document.createElement("span");
  valEl.className = "hw-rotary-val";

  wrap.appendChild(lblEl);
  wrap.appendChild(svgHost);
  wrap.appendChild(valEl);

  const clampSnap = (v) => {
    const c = Math.max(min, Math.min(max, v));
    const st = step > 0 ? step : 1;
    const snapped = Math.round((c - min) / st) * st + min;
    const dec = st < 1 ? 1 : 0;
    return Number(Math.max(min, Math.min(max, snapped)).toFixed(dec));
  };

  const paint = () => {
    const span = max - min || 1;
    const norm = (cur - min) / span;
    svgHost.innerHTML = renderHwKnobSvg(norm, accent, size, disabled);
    valEl.textContent = disabled ? "—" : (formatValue ? formatValue(cur) : String(cur));
  };
  paint();

  if (!disabled) {
    let dragging = false;
    let startY = 0;
    let startVal = cur;

    wrap.addEventListener("pointerdown", (e) => {
      if (e.button !== 0) return;
      dragging = true;
      startY = e.clientY;
      startVal = cur;
      wrap.setPointerCapture?.(e.pointerId);
      e.preventDefault();
    });
    wrap.addEventListener("pointermove", (e) => {
      if (!dragging) return;
      const dy = startY - e.clientY;
      const sens = e.shiftKey ? 450 : 150;
      const next = clampSnap(startVal + (dy / sens) * (max - min));
      if (next !== cur) {
        cur = next;
        paint();
        onInput?.(cur);
      }
    });
    const finish = (e) => {
      if (!dragging) return;
      dragging = false;
      wrap.releasePointerCapture?.(e.pointerId);
      onCommit?.(cur);
    };
    wrap.addEventListener("pointerup", finish);
    wrap.addEventListener("pointercancel", finish);

    wrap.addEventListener("wheel", (e) => {
      e.preventDefault();
      const dir = e.deltaY < 0 ? 1 : -1;
      const delta = (step > 0 ? step : 1) * (e.shiftKey ? 1 : Math.max(1, Math.round((max - min) / 40)));
      const next = clampSnap(cur + dir * delta);
      if (next !== cur) {
        cur = next;
        paint();
        onInput?.(cur);
        clearTimeout(wrap._wTimer);
        wrap._wTimer = setTimeout(() => onCommit?.(cur), 140);
      }
    }, { passive: false });

    wrap.addEventListener("dblclick", () => {
      const reset = defaultVal !== null ? defaultVal : (min < 0 && max > 0 ? 0 : min);
      cur = clampSnap(reset);
      paint();
      onInput?.(cur);
      onCommit?.(cur);
    });
  }

  wrap.setValue = (v) => {
    cur = clampSnap(Number(v));
    paint();
  };
  return wrap;
}

function openPatchSettingsModal() {
  const p = state.device?.preset;
  if (!p) return;
  $("patchModal").classList.remove("hidden");
  $("pmPan").value = p.pan ?? 0;
  $("pmSend").value = p.fxSendLevel ?? 50;
  $("pmReturn").value = p.fxReturnLevel ?? 50;
  const lm = $("pmLoopMode");
  lm.disabled = p.fxLoopMode > 1;
  lm.value = p.fxLoopMode === 1 ? "1" : "0";

  /* ==================== 1. CTRL 1-8 HARDWARE PEDALBOARD ==================== */
  const mat = $("ctrlMatrix");
  mat.innerHTML = "";
  const ctrlsBySlot = Object.fromEntries((p.controls || []).map((c) => [c.slot, c]));
  const ctrls = Array.from({ length: 8 }, (_, slot) => ctrlsBySlot[slot] || { slot, mask: 0 });
  if (_pmState.ctrl < 0 || _pmState.ctrl > 7) _pmState.ctrl = 0;

  const ctrlChassis = document.createElement("div");
  ctrlChassis.className = "hw-chassis";

  const fsGrid = document.createElement("div");
  fsGrid.className = "hw-fs-grid";

  ctrls.forEach((c) => {
    const assignedMods = p.chain.filter((modIdx) => (c.mask & (1 << modIdx)) !== 0);
    const firstFam = assignedMods.length ? p.effects[assignedMods[0]]?.familyName : null;
    const ledCol = firstFam ? (FAMILY_ACCENT[firstFam] || "var(--accent)") : "var(--s3)";
    const tagsTxt = assignedMods.length
      ? assignedMods.map((m) => p.effects[m].familyName).join(" · ")
      : "LIBRE";

    const unit = document.createElement("button");
    unit.type = "button";
    unit.className = "hw-fs-unit"
      + (c.slot === _pmState.ctrl ? " selected" : "")
      + (assignedMods.length ? " has-assign" : "");
    unit.style.setProperty("--fsc", ledCol);
    unit.innerHTML = `
      <div class="hw-fs-lcd">
        <span class="hw-fs-lcd-top">CTRL ${c.slot + 1}</span>
        <span class="hw-fs-lcd-tags" style="color:${assignedMods.length ? ledCol : "var(--grey)"}">${escHtml(tagsTxt)}</span>
      </div>
      <div class="hw-fs-stomp-wrap">
        <span class="hw-fs-ring"></span>
        <span class="hw-fs-cap"></span>
      </div>
    `;
    unit.addEventListener("click", () => {
      _pmState.ctrl = c.slot;
      openPatchSettingsModal();
    });
    fsGrid.appendChild(unit);
  });
  ctrlChassis.appendChild(fsGrid);

  // 11-Pedal interactive assignment tray for the selected CTRL
  const selCtrl = ctrls[_pmState.ctrl];
  const assignedCount = p.chain.filter((m) => (selCtrl.mask & (1 << m)) !== 0).length;
  const tray = document.createElement("div");
  tray.className = "hw-pedals-tray";
  tray.innerHTML = `
    <div class="card-head" style="margin-bottom:0;">
      <div>
        <span class="eyebrow">ASIGNAR BLOQUES A CTRL ${selCtrl.slot + 1}</span>
        <div class="hint" style="margin:2px 0 0;">Tocá cualquier pedal de la cadena para encender/apagar su vínculo con este footswitch (${assignedCount} asignado${assignedCount === 1 ? "" : "s"}).</div>
      </div>
      ${assignedCount ? `<button type="button" class="btn btn-ghost btn-sm" id="btnClearSelCtrl">Limpiar CTRL ${selCtrl.slot + 1}</button>` : ""}
    </div>
    <div class="hw-pedals-strip"></div>
  `;
  const strip = tray.querySelector(".hw-pedals-strip");
  p.chain.forEach((modIdx) => {
    const ef = p.effects[modIdx];
    const on = (selCtrl.mask & (1 << modIdx)) !== 0;
    const col = window.PedalArt?.skinColor ? window.PedalArt.skinColor(ef, pedalArtMode()) : (FAMILY_ACCENT[ef.familyName] || "#94a3b8");
    const pick = document.createElement("button");
    pick.type = "button";
    pick.className = "hw-pedal-pick" + (on ? " assigned" : "");
    pick.style.setProperty("--mc", col);
    pick.title = `${ef.familyName}: ${ef.algorithmName} · Clic para ${on ? "quitar de" : "asignar a"} CTRL ${selCtrl.slot + 1}`;
    const art = window.PedalArt ? window.PedalArt.render({ ...ef, enabled: true }, pedalArtMode()) : "";
    pick.innerHTML = `${art}<span class="hw-pedal-pick-fam">${escHtml(ef.familyName)}</span>`;
    pick.addEventListener("click", async () => {
      const nextMask = selCtrl.mask ^ (1 << modIdx);
      try {
        state.device = await api("/api/preset/ctrl", {
          method: "POST",
          body: { slot: selCtrl.slot, mask: nextMask },
        });
        openPatchSettingsModal();
        toast(`CTRL ${selCtrl.slot + 1} actualizado`, "ok");
      } catch (err) { toast(err.message, "error"); }
    });
    strip.appendChild(pick);
  });

  tray.querySelector("#btnClearSelCtrl")?.addEventListener("click", async () => {
    try {
      state.device = await api("/api/preset/ctrl", {
        method: "POST",
        body: { slot: selCtrl.slot, mask: 0 },
      });
      openPatchSettingsModal();
      toast(`CTRL ${selCtrl.slot + 1} vaciado`, "ok");
    } catch (err) { toast(err.message, "error"); }
  });

  ctrlChassis.appendChild(tray);
  mat.appendChild(ctrlChassis);

  /* ==================== 2. QUICK KNOBS (1-3) HARDWARE CONSOLE ==================== */
  const qMat = $("quickMatrix");
  qMat.innerHTML = "";
  const qBySlot = Object.fromEntries((p.quickKnobs || []).map((q) => [q.slot, q]));
  if (_pmState.quick < 0 || _pmState.quick > 2) _pmState.quick = 0;

  const describeQuick = (q) => {
    if (!q || q.module === 255) return { modLabel: "SIN ASIGNAR", paramLabel: "—", color: "#64748b", norm: 0, valTxt: "OFF" };
    if (q.module === 11) return { modLabel: "PRESET", paramLabel: "Preset Vol", color: "#f59e0b", norm: (p.volume ?? 50) / 100, valTxt: String(p.volume ?? 50) };
    if (q.module === 12) return { modLabel: "PRESET", paramLabel: "Tempo BPM", color: "#06b6d4", norm: ((p.tempo ?? 120) - 40) / 210, valTxt: `${p.tempo ?? 120} BPM` };
    const ef = p.effects[q.module];
    if (!ef) return { modLabel: `MOD ${q.module}`, paramLabel: `P${q.parameter + 1}`, color: "#94a3b8", norm: 0.5, valTxt: "—" };
    const pd = (ef.paramDefs || []).find((d) => d.slot === q.parameter);
    const curVal = ef.params?.[q.parameter];
    const col = FAMILY_ACCENT[ef.familyName] || "#5b8cff";
    const norm = pd && curVal !== undefined ? (curVal - pd.min) / (pd.max - pd.min || 1) : 0.5;
    return {
      modLabel: `${ef.familyName} · ${ef.algorithmName}`,
      paramLabel: pd ? pd.name : `Parámetro ${q.parameter + 1}`,
      color: col,
      norm,
      valTxt: curVal !== undefined ? `${Number(curVal).toFixed(pd && pd.step < 1 ? 1 : 0)}${pd?.unit ? " " + pd.unit : ""}` : "—",
    };
  };

  const qChassis = document.createElement("div");
  qChassis.className = "hw-chassis";

  const lcdBar = document.createElement("div");
  lcdBar.className = "hw-lcd-bar";
  const knobsRow = document.createElement("div");
  knobsRow.className = "hw-knobs-3";

  [0, 1, 2].forEach((sId) => {
    const cur = qBySlot[sId] || { slot: sId, module: 255, parameter: 0 };
    const info = describeQuick(cur);
    const isSel = _pmState.quick === sId;

    const cell = document.createElement("div");
    cell.className = "hw-lcd-cell" + (isSel ? " selected" : "");
    cell.style.setProperty("--qc", info.color);
    cell.innerHTML = `
      <div class="hw-lcd-slot">QUICK KNOB ${sId + 1}</div>
      <div class="hw-lcd-mod">${escHtml(info.modLabel)}</div>
      <div class="hw-lcd-param">${escHtml(info.paramLabel)}</div>
    `;
    cell.addEventListener("click", () => {
      _pmState.quick = sId;
      _pmState.quickMod = cur.module;
      openPatchSettingsModal();
    });
    lcdBar.appendChild(cell);

    const kUnit = document.createElement("div");
    kUnit.className = "hw-qk-unit" + (isSel ? " selected" : "");
    kUnit.style.setProperty("--qc", info.color);
    kUnit.innerHTML = `
      <span class="hw-rotary-lbl">PARA ${sId + 1}</span>
      ${renderHwKnobSvg(info.norm, info.color, 68, cur.module === 255)}
      <span class="hw-rotary-val" style="color:${cur.module === 255 ? "var(--grey)" : info.color}">${escHtml(info.valTxt)}</span>
    `;
    kUnit.addEventListener("click", () => {
      _pmState.quick = sId;
      _pmState.quickMod = cur.module;
      openPatchSettingsModal();
    });
    knobsRow.appendChild(kUnit);
  });

  qChassis.appendChild(lcdBar);
  qChassis.appendChild(knobsRow);

  // Block + Parameter chip assigner for selected Quick Knob
  const activeQ = qBySlot[_pmState.quick] || { slot: _pmState.quick, module: 255, parameter: 0 };
  if (_pmState.quickMod === null) _pmState.quickMod = activeQ.module;
  const assignPanel = document.createElement("div");
  assignPanel.className = "hw-assign-panel";

  const commitQuick = async (mod, param) => {
    try {
      state.device = await api("/api/preset/quick", {
        method: "POST",
        body: { slot: _pmState.quick, module: mod, parameter: param },
      });
      _pmState.quickMod = mod;
      openPatchSettingsModal();
      toast(`Quick Knob ${_pmState.quick + 1} asignado`, "ok");
    } catch (err) { toast(err.message, "error"); }
  };

  assignPanel.innerHTML = `<span class="eyebrow">1. ELEGÍ EL BLOQUE PARA QUICK ${_pmState.quick + 1}</span><div class="hw-chip-grid" id="hwQuickModChips"></div>`;
  const modChips = assignPanel.querySelector("#hwQuickModChips");

  const addModChip = (label, modVal, col, instantParam = null) => {
    const b = document.createElement("button");
    b.type = "button";
    b.className = "hw-chip-btn" + (_pmState.quickMod === modVal ? " active" : "");
    b.style.setProperty("--cc", col);
    b.textContent = label;
    b.addEventListener("click", () => {
      if (instantParam !== null) {
        commitQuick(modVal, instantParam);
      } else {
        _pmState.quickMod = modVal;
        openPatchSettingsModal();
      }
    });
    modChips.appendChild(b);
  };

  p.chain.forEach((modIdx) => {
    const ef = p.effects[modIdx];
    addModChip(ef.familyName, modIdx, FAMILY_ACCENT[ef.familyName] || "#5b8cff");
  });
  addModChip("Preset Vol", 11, "#f59e0b", 255);
  addModChip("BPM", 12, "#06b6d4", 255);
  addModChip("Sin asignar", 255, "#64748b", 0);

  if (_pmState.quickMod >= 0 && _pmState.quickMod < 11) {
    const ef = p.effects[_pmState.quickMod];
    const pHead = document.createElement("span");
    pHead.className = "eyebrow";
    pHead.style.marginTop = "4px";
    pHead.textContent = `2. ELEGÍ EL PARÁMETRO DE ${ef.familyName} (${ef.algorithmName})`;
    assignPanel.appendChild(pHead);

    const pChips = document.createElement("div");
    pChips.className = "hw-chip-grid";
    const defs = (ef.paramDefs || []).filter((d) => d.kind !== "select" || true);
    if (!defs.length) {
      pChips.innerHTML = `<span class="hint">Este algoritmo no expone parámetros asignables.</span>`;
    } else {
      defs.forEach((pd) => {
        const isOn = activeQ.module === _pmState.quickMod && activeQ.parameter === pd.slot;
        const pb = document.createElement("button");
        pb.type = "button";
        pb.className = "hw-chip-btn" + (isOn ? " active" : "");
        pb.style.setProperty("--cc", FAMILY_ACCENT[ef.familyName] || "#5b8cff");
        pb.textContent = pd.name;
        pb.addEventListener("click", () => commitQuick(_pmState.quickMod, pd.slot));
        pChips.appendChild(pb);
      });
    }
    assignPanel.appendChild(pChips);
  }

  qChassis.appendChild(assignPanel);
  qMat.appendChild(qChassis);

  /* ==================== 3. EXP 1 (MODE A / B) & EXP 2 STUDIO ==================== */
  const expMat = $("expMatrix");
  expMat.innerHTML = "";
  const expOpts = buildParamOptionsHtml(p, false);
  const expBanks = [
    { bank: 0, short: "EXP 1 · Mode A", title: "EXP 1 · Mode A (Pedal interno)", slots: [0, 1, 2] },
    { bank: 1, short: "EXP 1 · Mode B", title: "EXP 1 · Mode B (Pedal interno)", slots: [16, 17, 18] },
    { bank: 2, short: "EXP 2 (Externo TRS)", title: "EXP 2 (Pedal externo TRS)", slots: [32, 33, 34] },
  ];
  const expsBySlot = Object.fromEntries((p.expressions || []).map((x) => [x.slot, x]));
  const bk = expBanks[_pmState.expBank] || expBanks[0];

  const expChassis = document.createElement("div");
  expChassis.className = "hw-chassis";

  // Bank selector pills
  const bankPills = document.createElement("div");
  bankPills.className = "mode-pills";
  bankPills.style.marginBottom = "14px";
  expBanks.forEach((b) => {
    const activeCount = b.slots.filter((sId) => (expsBySlot[sId]?.module ?? 255) !== 255).length;
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "mode-pill" + (b.bank === bk.bank ? " active" : "");
    btn.textContent = `${b.short}${activeCount ? ` (${activeCount}/3)` : ""}`;
    btn.addEventListener("click", () => {
      _pmState.expBank = b.bank;
      openPatchSettingsModal();
    });
    bankPills.appendChild(btn);
  });
  expChassis.appendChild(bankPills);

  const expLayout = document.createElement("div");
  expLayout.className = "hw-exp-layout";

  // Left: Interactive Expression Pedal SVG preview + live heel-to-toe sweep test
  const pedalBox = document.createElement("div");
  pedalBox.className = "hw-exp-pedal-box";
  const expSvgHtml = window.PedalArt
    ? window.PedalArt.render({ familyName: "VOL", algorithmName: bk.short, enabled: true }, "realistic")
    : "";
  pedalBox.innerHTML = `
    <span class="eyebrow">${escHtml(bk.short)}</span>
    <div class="hw-exp-svg-tilt" id="hwExpSvgTilt" style="transition:transform 0.08s ease-out;">${expSvgHtml}</div>
    <div style="width:100%;">
      <div class="dc-slider-head" style="margin-bottom:4px;">
        <span class="hw-rotary-lbl">TALÓN 0%</span>
        <strong class="hw-rotary-val" id="hwExpSweepLbl">${_pmState.expSweep}%</strong>
        <span class="hw-rotary-lbl">PUNTA</span>
      </div>
      <input type="range" id="hwExpSweepRange" class="glyph-range" min="0" max="100" value="${_pmState.expSweep}">
    </div>
    <div class="hint" style="text-align:center;font-size:11px;margin:0;">Mové el barrido para ver el valor exacto en cada destino</div>
  `;
  expLayout.appendChild(pedalBox);

  // Right: 3 target cards with draggable rotary MIN/MAX knobs
  const targetsCol = document.createElement("div");
  targetsCol.className = "hw-exp-targets";
  const sweepUpdaters = [];

  bk.slots.forEach((sId, idx) => {
    const cur = expsBySlot[sId] || { slot: sId, module: 255, parameter: 0, min: 0, max: 100 };
    const curKey = cur.module === 255 ? "255:0" : `${cur.module}:${cur.parameter}`;
    const isOff = cur.module === 255;
    const ef = !isOff && cur.module < 11 ? p.effects[cur.module] : null;
    const pd = ef?.paramDefs?.find((d) => d.slot === cur.parameter) || null;
    const pMin = pd ? pd.min : 0;
    const pMax = pd ? pd.max : 100;
    const pStep = pd && pd.step ? pd.step : 1;
    const accent = ef ? (FAMILY_ACCENT[ef.familyName] || "#5b8cff") : "#64748b";

    const card = document.createElement("div");
    card.className = "hw-exp-slot-card" + (!isOff ? " active" : "");

    const infoCol = document.createElement("div");
    infoCol.style.display = "flex";
    infoCol.style.flexDirection = "column";
    infoCol.style.gap = "6px";
    infoCol.innerHTML = `
      <div style="display:flex;align-items:center;justify-content:space-between;gap:8px;">
        <span class="eyebrow" style="color:${!isOff ? accent : "var(--grey)"}">DESTINO ${idx + 1}</span>
        <span class="hw-rotary-val" data-live-readout style="color:${!isOff ? accent : "var(--grey)"}"></span>
      </div>
      <select class="exp-dest">${expOpts}</select>
    `;
    const sel = infoCol.querySelector(".exp-dest");
    const liveOut = infoCol.querySelector("[data-live-readout]");
    sel.value = curKey;
    if (sel.value !== curKey) sel.value = "255:0";

    let curMin = Number.isFinite(Number(cur.min)) ? Number(cur.min) : pMin;
    let curMax = Number.isFinite(Number(cur.max)) ? Number(cur.max) : pMax;

    const updateLiveReadout = (pct) => {
      if (isOff) {
        liveOut.textContent = "Sin asignar";
        return;
      }
      const interp = curMin + (curMax - curMin) * (pct / 100);
      const dec = pStep < 1 ? 1 : 0;
      liveOut.textContent = `Ahora: ${interp.toFixed(dec)}${pd?.unit ? " " + pd.unit : ""}`;
    };
    updateLiveReadout(_pmState.expSweep);
    sweepUpdaters.push(updateLiveReadout);

    const commitExp = async (mod, param, minV, maxV) => {
      try {
        state.device = await api("/api/preset/expression", {
          method: "POST",
          body: {
            slot: sId,
            module: mod,
            parameter: param,
            min: mod === 255 ? 0 : minV,
            max: mod === 255 ? 0 : maxV,
          },
        });
        openPatchSettingsModal();
        toast(`${bk.short} · Destino ${idx + 1} actualizado`, "ok");
      } catch (err) { toast(err.message, "error"); }
    };

    sel.addEventListener("change", () => {
      const [mStr, pStr] = sel.value.split(":");
      const mod = Number(mStr), param = Number(pStr);
      let nextMin = 0, nextMax = 100;
      if (mod < 11) {
        const nextPd = p.effects[mod]?.paramDefs?.find((d) => d.slot === param);
        if (nextPd) { nextMin = nextPd.min; nextMax = nextPd.max; }
      }
      commitExp(mod, param, nextMin, nextMax);
    });

    const minKnob = createHwRotaryKnob({
      label: "MIN · TALÓN",
      min: pMin,
      max: pMax,
      step: pStep,
      value: curMin,
      defaultVal: pMin,
      accent,
      size: 52,
      disabled: isOff,
      formatValue: (v) => `${v}${pd?.unit ? " " + pd.unit : ""}`,
      onInput: (v) => { curMin = v; updateLiveReadout(_pmState.expSweep); },
      onCommit: (v) => { curMin = v; commitExp(cur.module, cur.parameter, curMin, curMax); },
    });

    const maxKnob = createHwRotaryKnob({
      label: "MAX · PUNTA",
      min: pMin,
      max: pMax,
      step: pStep,
      value: curMax,
      defaultVal: pMax,
      accent,
      size: 52,
      disabled: isOff,
      formatValue: (v) => `${v}${pd?.unit ? " " + pd.unit : ""}`,
      onInput: (v) => { curMax = v; updateLiveReadout(_pmState.expSweep); },
      onCommit: (v) => { curMax = v; commitExp(cur.module, cur.parameter, curMin, curMax); },
    });

    card.appendChild(infoCol);
    card.appendChild(minKnob);
    card.appendChild(maxKnob);
    targetsCol.appendChild(card);
  });

  const sweepRange = pedalBox.querySelector("#hwExpSweepRange");
  const sweepLbl = pedalBox.querySelector("#hwExpSweepLbl");
  const tiltEl = pedalBox.querySelector("#hwExpSvgTilt");
  const applyTilt = (pct) => {
    const deg = -6 + (pct / 100) * 12;
    if (tiltEl) tiltEl.style.transform = `perspective(320px) rotateX(${deg.toFixed(1)}deg)`;
  };
  applyTilt(_pmState.expSweep);
  sweepRange.addEventListener("input", () => {
    const pct = Number(sweepRange.value);
    _pmState.expSweep = pct;
    sweepLbl.textContent = `${pct}%`;
    applyTilt(pct);
    sweepUpdaters.forEach((fn) => fn(pct));
  });

  expLayout.appendChild(targetsCol);
  expChassis.appendChild(expLayout);
  expMat.appendChild(expChassis);

  /* ==================== 4. FX LOOP & PAN VISUAL RACK ==================== */
  const loopRack = $("loopKnobsRack");
  if (loopRack) {
    loopRack.innerHTML = "";
    const commitLoopOpts = async () => {
      const body = {
        pan: Number($("pmPan").value),
        sendLevel: Number($("pmSend").value),
        returnLevel: Number($("pmReturn").value),
      };
      if (!$("pmLoopMode").disabled) body.loopMode = Number($("pmLoopMode").value);
      try {
        state.device = await api("/api/preset/options", { method: "POST", body });
        renderAll();
        toast("Pan / FX Loop aplicados en vivo", "ok");
      } catch (err) { toast(err.message, "error"); }
    };

    const panKnob = createHwRotaryKnob({
      label: "PAN ESTÉREO",
      min: -100,
      max: 100,
      step: 1,
      value: p.pan ?? 0,
      defaultVal: 0,
      accent: "#38bdf8",
      size: 66,
      formatValue: (v) => (v === 0 ? "CENTER" : v < 0 ? `L ${Math.abs(v)}` : `R ${v}`),
      onInput: (v) => { $("pmPan").value = v; },
      onCommit: commitLoopOpts,
    });
    const sendKnob = createHwRotaryKnob({
      label: "FX SEND LEVEL",
      min: 0,
      max: 100,
      step: 1,
      value: p.fxSendLevel ?? 50,
      defaultVal: 50,
      accent: "#f97316",
      size: 66,
      formatValue: (v) => `${v}%`,
      onInput: (v) => { $("pmSend").value = v; },
      onCommit: commitLoopOpts,
    });
    const retKnob = createHwRotaryKnob({
      label: "FX RETURN LEVEL",
      min: 0,
      max: 100,
      step: 1,
      value: p.fxReturnLevel ?? 50,
      defaultVal: 50,
      accent: "#10b981",
      size: 66,
      formatValue: (v) => `${v}%`,
      onInput: (v) => { $("pmReturn").value = v; },
      onCommit: commitLoopOpts,
    });

    loopRack.appendChild(panKnob);
    loopRack.appendChild(sendKnob);
    loopRack.appendChild(retKnob);

    $("pmPan").oninput = () => panKnob.setValue($("pmPan").value);
    $("pmSend").oninput = () => sendKnob.setValue($("pmSend").value);
    $("pmReturn").oninput = () => retKnob.setValue($("pmReturn").value);
  }
}

/* ==================== GLOBAL SETTINGS & FOOTSWITCHES ==================== */
async function loadGlobalSettings(silentIfDisconnected = false) {
  try {
    state.settings = await api("/api/settings");
    if (state.device && !state.device.connected) state.device.connected = true;
    renderGlobalSettings();
  } catch (err) {
    const msg = String(err?.message || "");
    if (/No se detect|USB-MIDI|midiC|desconect/i.test(msg)) {
      renderGlobalOfflineState();
      if (!silentIfDisconnected) toast("Conectá la GP-200 por USB para leer la Configuración Global.", "info");
      return;
    }
    toast("Error leyendo configuración global: " + msg, "error");
  }
}

function renderGlobalOfflineState() {
  const grid = $("fsHardwareGrid");
  if (!grid || grid.dataset.offlineRendered === "1") return;
  grid.dataset.offlineRendered = "1";
  grid.innerHTML = "";
  const demoNames = ["BANK ▼", "BANK ▲", "CTRL 1", "CTRL 2", "PATCH A", "PATCH B", "PATCH C", "PATCH D"];
  for (let i = 0; i < 8; i++) {
    const unit = document.createElement("div");
    unit.className = "fs-stomp-unit fs-offline-ghost";
    unit.innerHTML = `
      <div class="fs-unit-title">FS ${i + 1}</div>
      <div class="fs-ring" style="border-color:rgba(255,255,255,0.18)">${i + 1}</div>
      <div class="fs-offline-tag">${demoNames[i]}</div>
    `;
    grid.appendChild(unit);
  }
  const combos = $("fsCombosGrid");
  if (combos) {
    combos.innerHTML = `<div class="global-offline-notice">Conectá tu Valeton GP-200 por USB para leer y editar en vivo los Footswitches, Global EQ, Audio USB y MIDI.</div>`;
  }
}

const FS_LED_PALETTE = [
  { id: "auto",    label: "Auto (función)", hex: null },
  { id: "red",     label: "Rojo",           hex: "#ef4444" },
  { id: "green",   label: "Verde",          hex: "#22c55e" },
  { id: "yellow",  label: "Amarillo",       hex: "#facc15" },
  { id: "blue",    label: "Azul",           hex: "#38bdf8" },
  { id: "magenta", label: "Magenta",        hex: "#e879f9" },
  { id: "cyan",    label: "Cian",           hex: "#22d3ee" },
  { id: "white",   label: "Blanco",         hex: "#f8fafc" },
  { id: "off",     label: "Apagado",        hex: "#334155" },
];

function getSavedFsLedColors() {
  try { return JSON.parse(localStorage.getItem("gp200_fs_led_colors") || "{}") || {}; }
  catch (_) { return {}; }
}
function setSavedFsLedColor(fsIdx, colorId) {
  const m = getSavedFsLedColors();
  if (!colorId || colorId === "auto") delete m[String(fsIdx)];
  else m[String(fsIdx)] = colorId;
  try { localStorage.setItem("gp200_fs_led_colors", JSON.stringify(m)); } catch (_) {}
}

function getCtrlTargetInfo(ctrlNum) {
  const p = state.device?.preset;
  if (!p) return null;
  const mask = Array.isArray(p.ctrl) ? Number(p.ctrl[ctrlNum - 1] || 0) : 0;
  if (!mask) return null;
  const mods = [];
  for (let b = 0; b < 11; b++) if (mask & (1 << b)) mods.push(b);
  if (!mods.length) return null;
  const ef0 = p.effects?.[mods[0]];
  const label = mods.length === 1 && ef0 ? (ef0.algorithmName || ef0.familyName) : mods.map((b) => p.effects?.[b]?.familyName || `B${b + 1}`).join("+");
  const col = mods.length === 1 && ef0 ? (FAMILY_ACCENT[ef0.familyName] || "#a78bfa") : "#a78bfa";
  return { label, color: col, modules: mods };
}

function actionGlowColor(name, fsIdx = -1) {
  if (fsIdx >= 0) {
    const customId = getSavedFsLedColors()[String(fsIdx)];
    if (customId && customId !== "auto") {
      const hit = FS_LED_PALETTE.find((c) => c.id === customId);
      if (hit?.hex) return hit.hex;
    }
  }
  const n = String(name || "");
  if (!n || n === "None") return "#475569";
  if (/^Scene\s*A/i.test(n)) return "#22d3ee";
  if (/^Scene\s*B/i.test(n)) return "#f472b6";
  if (/^Scene\s*C/i.test(n)) return "#fbbf24";
  if (/^Scene\s*D/i.test(n)) return "#34d399";
  if (/^Scene\s*E/i.test(n)) return "#a78bfa";
  if (/^Scene\s*F/i.test(n)) return "#fb7185";
  if (/^Scene\s*G/i.test(n)) return "#38bdf8";
  if (/^Scene\s*H/i.test(n)) return "#a3e635";
  if (/Scene|Capture/i.test(n)) return "#f59e0b";
  if (/^Looper/i.test(n)) return "#ef4444";
  if (/^Drum/i.test(n)) return "#e879f9";
  if (/^Tuner/i.test(n)) return "#facc15";
  if (/^TAP$/i.test(n)) return "#fb923c";
  if (/^EXP1/i.test(n)) return "#22c55e";
  const ctrlM = n.match(/^CTRL\s*(\d)/i);
  if (ctrlM) {
    const info = getCtrlTargetInfo(Number(ctrlM[1]));
    return info?.color || "#a78bfa";
  }
  if (/^Patch\s*([ABCD])$/i.test(n)) {
    const letter = n.slice(-1).toUpperCase();
    const curSlot = state.device?.preset?.index;
    const isCur = typeof curSlot === "number" && "ABCD"[curSlot % 4] === letter;
    return isCur ? "#f8fafc" : "#38bdf8";
  }
  if (/Patch|Bank/i.test(n)) return "#38bdf8";
  if (/MIDI/i.test(n)) return "#34d399";
  return "#38bdf8";
}

const _fsToggleState = { tuner: false, looper: false, expB: false, ctrl: {} };

function updateFootswitchActiveHalos() {
  const curSlot = state.device?.preset?.index;
  const curLetter = typeof curSlot === "number" ? "ABCD"[curSlot % 4] : null;
  document.querySelectorAll("#fsHardwareGrid .fs-stomp-unit").forEach((unit, i) => {
    const tapSel = unit.querySelector(".fs-sel-tap");
    const tapName = tapSel?.selectedOptions?.[0]?.textContent || "";
    const pm = tapName.match(/^Patch\s*([ABCD])$/i);
    const isCur = Boolean(pm && curLetter && pm[1].toUpperCase() === curLetter);
    unit.classList.toggle("fs-cur-active", isCur);
    unit.style.setProperty("--fs-glow", actionGlowColor(tapName, i));
  });
}

async function executeFootswitchAction(actionName, fsIdx, gesture = "TAP") {
  const act = String(actionName || "").trim();
  if (!act || act === "None") {
    toast(`FS ${fsIdx + 1} (${gesture}) no tiene función asignada`, "error");
    return;
  }
  const sendCc = (cc, val) => api("/api/midi/cc", { method: "POST", body: { cc, value: val } });
  const fsModeWait = Number(state.settings?.globalsMap?.[35] ?? 0) === 0;
  try {
    const pm = act.match(/^Patch\s*([ABCD])$/i);
    if (pm) {
      const letterIdx = "ABCD".indexOf(pm[1].toUpperCase());
      const curSlot = Number(state.device?.preset?.index ?? 0);
      const targetSlot = Math.floor(curSlot / 4) * 4 + letterIdx;
      // Optimistic 0ms halo switch without tearing down the 8-footswitch DOM!
      if (state.device?.preset) state.device.preset.index = targetSlot;
      updateFootswitchActiveHalos();
      state.device = await api("/api/preset/select", { method: "POST", body: { slot: targetSlot } });
      renderAll();
      updateFootswitchActiveHalos();
      return;
    }
    if (act === "Patch −" || act === "Patch -") {
      await sendCc(24, 127);
      return;
    }
    if (act === "Patch +") {
      await sendCc(25, 127);
      return;
    }
    if (act === "Bank −" || act === "Bank -") {
      await sendCc(fsModeWait ? 26 : 22, 127);
      return;
    }
    if (act === "Bank +") {
      await sendCc(fsModeWait ? 27 : 23, 127);
      return;
    }
    if (act === "Bank") {
      await sendCc(28, 127);
      return;
    }
    const cm = act.match(/^CTRL\s*(\d)$/i);
    if (cm) {
      const n = Number(cm[1]);
      const ccMap = { 1: 69, 2: 70, 3: 71, 4: 72, 5: 76, 6: 77, 7: 78, 8: 79 };
      const cc = ccMap[n];
      if (cc) {
        _fsToggleState.ctrl[n] = !_fsToggleState.ctrl[n];
        await sendCc(cc, _fsToggleState.ctrl[n] ? 127 : 0);
        return;
      }
    }
    if (act === "TAP") {
      await sendCc(75, 127);
      return;
    }
    if (act === "Tuner") {
      _fsToggleState.tuner = !_fsToggleState.tuner;
      await sendCc(58, _fsToggleState.tuner ? 127 : 0);
      toast(`FS ${fsIdx + 1} · Afinador ${_fsToggleState.tuner ? "ON" : "OFF"}`, "ok");
      return;
    }
    if (act === "Looper") {
      _fsToggleState.looper = !_fsToggleState.looper;
      await sendCc(59, _fsToggleState.looper ? 127 : 0);
      toast(`FS ${fsIdx + 1} · Looper ${_fsToggleState.looper ? "ON" : "OFF"}`, "ok");
      return;
    }
    if (act === "Drum") {
      const playing = !state.settings?.drum?.playing;
      state.settings = await api("/api/settings/drum", { method: "POST", body: { playing } });
      toast(`FS ${fsIdx + 1} · Batería ${playing ? "PLAY" : "STOP"}`, "ok");
      return;
    }
    if (act === "Drum Patch +" || act === "Drum Patch −" || act === "Drum Patch -") {
      const cur = Number(state.settings?.drum?.pattern ?? 0);
      const next = (cur + (act.includes("+") ? 1 : 99)) % 100;
      state.settings = await api("/api/settings/drum", { method: "POST", body: { pattern: next } });
      toast(`FS ${fsIdx + 1} · Ritmo #${next + 1}`, "ok");
      return;
    }
    if (act === "EXP1 A/B") {
      _fsToggleState.expB = !_fsToggleState.expB;
      await sendCc(13, _fsToggleState.expB ? 127 : 0);
      toast(`FS ${fsIdx + 1} · EXP1 ${_fsToggleState.expB ? "B" : "A"}`, "ok");
      return;
    }
    const sm = act.match(/^Scene\s*([ABCDEFGH])$/i);
    if (sm) {
      const idx = "ABCDEFGH".indexOf(sm[1].toUpperCase());
      state.device = await api("/api/scenes/action", { method: "POST", body: { action: "recall", scene: idx } });
      renderAll();
      return;
    }
    if (/^Base|Scene Base/i.test(act)) {
      state.device = await api("/api/scenes/action", { method: "POST", body: { action: "base" } });
      renderAll();
      return;
    }
    const blkM = act.match(/^Block\s*(\d{1,2})$/i);
    if (blkM && state.device?.preset?.effects) {
      const visIdx = Number(blkM[1]) - 1;
      const chain = state.device.preset.chain || [];
      const physMod = chain[visIdx];
      const ef = state.device.preset.effects.find((e) => e.module === physMod);
      if (ef) {
        state.device = await api("/api/preset/bypass", { method: "POST", body: { module: ef.module, enabled: !ef.enabled } });
        renderAll();
        toast(`FS ${fsIdx + 1} · ${ef.familyName} ${!ef.enabled ? "ON" : "OFF"}`, "ok");
        return;
      }
    }
    toast(`FS ${fsIdx + 1} · ${act}`, "ok");
  } catch (err) {
    toast(err.message || `Error al disparar ${act}`, "error");
  }
}

const FS_SILKSCREEN = ["FS 1", "FS 2", "FS 3", "FS 4", "FS 5 · A", "FS 6 · B", "FS 7 · C", "FS 8 · D"];
const FS_CAP_GLYPH  = ["1", "2", "3", "4", "A", "B", "C", "D"];

function renderGlobalSettings() {
  const s = state.settings;
  if (!s) return;

  // 1. Footswitch Mode & Hardware Pedalboard
  const mode = s.activeFootswitchMode ?? 0;
  $("gFsMode").value = String(s.globalsMap[35] ?? 0);
  $("btnResetFsTemplate").classList.toggle("hidden", mode === 3);

  document.querySelectorAll("#fsModePills .mode-pill").forEach((b) => {
    const m = Number(b.dataset.fsmode);
    b.classList.toggle("active", m === mode);
    if (m === 3) b.disabled = !s.scenesSupported;
  });

  const grid = $("fsHardwareGrid");
  grid.dataset.offlineRendered = "";
  grid.innerHTML = "";
  const isSceneMode = mode === 3;
  const isSfu2 = isSceneMode && s.sceneFootswitches?.backend === "sfu2" && s.sfu2Actions;
  const actionsList = isSceneMode ? s.sceneActions : s.standardActions;
  const sfu2Map = isSfu2 ? s.sfu2Actions : null;
  const actionLabel = (val) => {
    if (isSfu2 && sfu2Map) return sfu2Map[String(val)] || (val === 63 ? "Inherit" : `Acción ${val}`);
    if (val === 255) return "Igual a User";
    return actionsList[val] || `Acción ${val}`;
  };
  const tplData = isSceneMode
    ? (s.sceneFootswitches?.actions || new Array(isSfu2 ? 22 : 16).fill(0))
    : (s.footswitchTemplates?.[mode] || new Array(20).fill(0));
  const savedColors = getSavedFsLedColors();
  const curSlot = state.device?.preset?.index;

  for (let i = 0; i < 8; i++) {
    const tapSlot = i * 2;
    const holdSlot = i * 2 + 1;
    const tapVal = tplData[tapSlot] ?? 0;
    const holdVal = tplData[holdSlot] ?? 0;
    const tapName = actionLabel(tapVal);
    const holdName = holdVal === 0 ? "None" : actionLabel(holdVal);
    const glow = actionGlowColor(tapName, i);
    const isUnassigned = !tapName || tapName === "None";
    const isCurPatch = /^Patch\s*([ABCD])$/i.test(tapName) && typeof curSlot === "number" && "ABCD"[curSlot % 4] === tapName.slice(-1).toUpperCase();
    const ctrlMatch = tapName.match(/^CTRL\s*(\d)$/i);
    const ctrlInfo = ctrlMatch ? getCtrlTargetInfo(Number(ctrlMatch[1])) : null;
    const scribbleTop = isUnassigned ? "SIN ASIGNAR" : (ctrlInfo ? `${tapName} · ${ctrlInfo.label}` : tapName);
    const customColId = savedColors[String(i)] || "auto";
    const colDef = FS_LED_PALETTE.find((c) => c.id === customColId) || FS_LED_PALETTE[0];

    const unit = document.createElement("div");
    unit.className =
      "fs-stomp-unit" +
      (i < 4 ? " fs-row-top" : " fs-row-bot") +
      (isUnassigned ? " fs-idle" : "") +
      (isCurPatch ? " fs-cur-active" : "");
    unit.style.setProperty("--fs-glow", glow);
    unit.innerHTML = `
      <div class="fs-unit-head">
        <span class="fs-unit-title">${FS_SILKSCREEN[i]}</span>
        <div class="fs-head-right">
          <button type="button" class="fs-led-col-btn" title="Color visual del aro LED (${colDef.label}) — click para cambiar"></button>
          <span class="fs-row-pill">${i < 4 ? "SUP" : "INF"}</span>
        </div>
      </div>
      <div class="fs-scribble">
        <strong class="fs-scr-tap">${escHtml(scribbleTop)}</strong>
        <span class="fs-scr-hold">${holdName && holdName !== "None" ? `HOLD · ${escHtml(holdName)}` : "HOLD · —"}</span>
      </div>
      <div class="fs-hw-stomp">
        <button type="button" class="fs-led-halo fs-stomp-trigger" title="Click = TAP (${escHtml(tapName)})${holdName && holdName !== "None" ? ` · Mantener 0.5s = HOLD (${escHtml(holdName)})` : ""}">
          <div class="fs-chrome-cap"><span>${FS_CAP_GLYPH[i]}</span></div>
        </button>
      </div>
      <div class="fs-controls-stack">
        <div class="fs-assign-row"><span class="fs-tag-tap">TAP</span><select class="fs-sel-tap"></select></div>
        <div class="fs-assign-row"><span class="fs-tag-hold">HOLD</span><select class="fs-sel-hold"></select></div>
      </div>
    `;

    // Cycle visual LED ring color (mirrors Goaltoday GLOBAL -> LED Color 1:1)
    unit.querySelector(".fs-led-col-btn")?.addEventListener("click", (ev) => {
      ev.stopPropagation();
      const idxNow = FS_LED_PALETTE.findIndex((c) => c.id === (getSavedFsLedColors()[String(i)] || "auto"));
      const next = FS_LED_PALETTE[(idxNow + 1) % FS_LED_PALETTE.length];
      setSavedFsLedColor(i, next.id);
      renderGlobalSettings();
      toast(`FS ${i + 1} · Color LED visual: ${next.label}`, "ok");
    });

    // Interactive 3D Chrome Stomp Switch: Short click = TAP action, Hold 500ms = HOLD action!
    const stompBtn = unit.querySelector(".fs-stomp-trigger");
    let holdTimer = null;
    let holdFired = false;
    const triggerPulse = () => {
      stompBtn.classList.remove("fs-pulsing");
      void stompBtn.offsetWidth;
      stompBtn.classList.add("fs-pulsing");
      setTimeout(() => stompBtn.classList.remove("fs-pulsing"), 340);
    };
    stompBtn.addEventListener("pointerdown", (ev) => {
      if (ev.button !== 0) return;
      holdFired = false;
      stompBtn.classList.add("is-pressed");
      if (holdName && holdName !== "None") {
        holdTimer = setTimeout(() => {
          holdFired = true;
          stompBtn.classList.remove("is-pressed");
          triggerPulse();
          void executeFootswitchAction(holdName, i, "HOLD");
        }, 480);
      }
    });
    const releaseStomp = (runTap) => {
      clearTimeout(holdTimer);
      stompBtn.classList.remove("is-pressed");
      if (runTap && !holdFired) {
        triggerPulse();
        void executeFootswitchAction(tapName, i, "TAP");
      }
    };
    stompBtn.addEventListener("pointerup", () => releaseStomp(true));
    stompBtn.addEventListener("pointerleave", () => releaseStomp(false));
    stompBtn.addEventListener("pointercancel", () => releaseStomp(false));

    const fillSel = (sel, slotIdx, curVal) => {
      if (isSfu2 && sfu2Map) {
        Object.entries(sfu2Map)
          .sort((a, b) => Number(a[0]) - Number(b[0]))
          .forEach(([k, label]) => {
            const code = Number(k);
            if (code === 31 && slotIdx >= 16) return;
            const o = document.createElement("option");
            o.value = code;
            o.textContent = label;
            sel.appendChild(o);
          });
        if (!(String(curVal) in sfu2Map)) {
          const o = document.createElement("option");
          o.value = curVal;
          o.textContent = `Custom (${curVal})`;
          sel.appendChild(o);
        }
      } else {
        if (isSceneMode && state.device?.gpforge?.fsScenes8) {
          const ou = document.createElement("option");
          ou.value = 255;
          ou.textContent = "Igual al modelo User";
          sel.appendChild(ou);
        }
        actionsList.forEach((aname, aidx) => {
          const o = document.createElement("option");
          o.value = aidx;
          o.textContent = aname;
          sel.appendChild(o);
        });
        if (curVal >= actionsList.length && !(isSceneMode && curVal === 255 && state.device?.gpforge?.fsScenes8)) {
          const o = document.createElement("option");
          o.value = curVal;
          o.textContent = curVal === 255 ? "Igual al modelo User" : `Custom (${curVal})`;
          sel.appendChild(o);
        }
      }
      sel.value = curVal;
      sel.addEventListener("change", async () => {
        const act = Number(sel.value);
        try {
          if (isSceneMode) {
            await api("/api/scenes/footswitch", { method: "POST", body: { slot: slotIdx, action: act } });
            await loadGlobalSettings();
          } else {
            state.settings = await api("/api/settings/footswitch", {
              method: "POST",
              body: { template: mode, slot: slotIdx, action: act },
            });
            renderGlobalSettings();
          }
          const lbl = actionLabel(act);
          toast(`FS ${i + 1} (${slotIdx % 2 === 0 ? "TAP" : "HOLD"}) → ${lbl}`, "ok");
        } catch (err) { toast(err.message, "error"); }
      });
    };

    fillSel(unit.querySelector(".fs-sel-tap"), tapSlot, tapVal);
    fillSel(unit.querySelector(".fs-sel-hold"), holdSlot, holdVal);
    grid.appendChild(unit);
  }

  // Combos (only in Patch/Stomp/User)
  $("fsCombosWrap").classList.toggle("hidden", isSceneMode);
  if (!isSceneMode) {
    const cg = $("fsCombosGrid");
    cg.innerHTML = "";
    (s.comboNames || []).forEach((cname, cidx) => {
      const slotIdx = 16 + cidx;
      const curVal = tplData[slotIdx] ?? 0;
      const curName = s.standardActions[curVal] || "None";
      const glow = actionGlowColor(curName);
      const isOff = !curName || curName === "None";
      const parts = String(cname).split("+").map((x) => x.trim());
      const card = document.createElement("div");
      card.className = "fs-combo-card" + (isOff ? " is-empty" : " is-active");
      card.style.setProperty("--fs-glow", glow);
      card.innerHTML = `
        <div class="fs-combo-head">
          <div class="fs-combo-pair">
            <span class="fs-mini-sw">${escHtml(parts[0] || "FS")}</span>
            <span class="fs-combo-plus">+</span>
            <span class="fs-mini-sw">${escHtml(parts[1] || "FS")}</span>
          </div>
          <span class="fs-combo-state">${escHtml(isOff ? "LIBRE" : curName)}</span>
        </div>
        <select></select>
      `;
      const sel = card.querySelector("select");
      s.standardActions.forEach((aname, aidx) => {
        const o = document.createElement("option");
        o.value = aidx;
        o.textContent = aname;
        sel.appendChild(o);
      });
      sel.value = curVal;
      sel.addEventListener("change", async () => {
        try {
          state.settings = await api("/api/settings/footswitch", {
            method: "POST",
            body: { template: mode, slot: slotIdx, action: Number(sel.value) },
          });
          renderGlobalSettings();
          toast(`${cname} → ${s.standardActions[Number(sel.value)]}`, "ok");
        } catch (err) { toast(err.message, "error"); }
      });
      cg.appendChild(card);
    });
  }

  // 2. Grouped global settings lists + Master Volume in I/O
  const masterVal = Math.round(s.eqMap?.[30] ?? 100);
  if ($("gMasterVolSlider")) $("gMasterVolSlider").value = String(masterVal);
  if ($("gMasterVolVal")) $("gMasterVolVal").textContent = `${masterVal}%`;
  renderSettingGroup("settingsIoList", s.globals.filter((g) => g.group === "io"));
  renderSettingGroup("settingsUsbList", s.globals.filter((g) => g.group === "usb"));
  renderSettingGroup("settingsMidiList", s.globals.filter((g) => g.group === "midi"));
  const expMode = s.globalsMap[12] ?? 0;
  const extItems = s.globals.filter((g) => {
    if (g.selector === 12) return true;
    if (g.selector === 31) return expMode >= 1;
    if (g.selector === 33) return expMode >= 2;
    return false;
  });
  renderSettingGroup("settingsExtList", extItems);

  // 2b. Live MIDI warning if MIDI In Source === 0 (DIN Only)
  const warnEl = $("gLiveMidiWarn");
  if (warnEl) warnEl.classList.toggle("hidden", (s.globalsMap[14] ?? 2) !== 0);

  // 2c. System & Diagnostics card
  renderGlobalSystemInfo(s);

  // 3. Global EQ
  $("gEqToggle").checked = (s.globalsMap[30] ?? 0) !== 0;
  renderGlobalEq(s);

  // 4. MIDI CC Table
  renderMidiCcTable(s.midiCcList || [], $("midiCcSearch").value);

  // 5. Drum Machine
  renderDrum(s);
}

function renderGlobalSystemInfo(s) {
  const grid = $("gSystemInfoGrid");
  const capsEl = $("gSystemCaps");
  if (!grid || !capsEl) return;
  const sys = s.system || {};
  const dispChoices = ["Footswitch", "Patch", "Signal Chain"];
  const midiInChoices = ["DIN Only", "USB Only", "Mixed"];
  const tc = s.tunerConfig || null;
  const tcBadge = $("gTunerCfgBadge");
  if (tcBadge) {
    if (tc && tc.refHz) {
      tcBadge.textContent = `${tc.refHz} Hz · ${tc.modeLabel || "Mute"}`;
      tcBadge.classList.remove("hidden");
    } else {
      tcBadge.textContent = "";
      tcBadge.classList.add("hidden");
    }
  }
  const tiles = [
    ["Conexión USB-MIDI", (sys.devPath || state.device?.connected) ? "Conectada (Activa)" : "Desconectada"],
    ["Firmware Detectado", sys.firmwareMode || (s.scenesSupported ? "Mod Goaltoday (MX42)" : "Stock Valeton")],
    ["Auto CAB Match", (s.globalsMap?.[36] ?? 0) ? "Activado (ON)" : "Desactivado (OFF)"],
    ["Pantalla Principal", dispChoices[s.globalsMap?.[40] ?? 0] || "Footswitch"],
    ["Entrada MIDI", midiInChoices[s.globalsMap?.[14] ?? 2] || "Mixed"],
    ["Global EQ", (s.globalsMap?.[30] ?? 0) ? "Activado (ON)" : "Bypass (OFF)"],
  ];
  if (tc && tc.refHz) {
    tiles.push(["Afinador (HW)", `${tc.refHz} Hz · ${tc.modeLabel || "Mute"}`]);
  }
  grid.innerHTML = tiles.map(([k, v]) => `<div class="sys-info-tile"><span>${escHtml(k)}</span><strong>${escHtml(v)}</strong></div>`).join("");

  const caps = Array.isArray(sys.capabilities) ? sys.capabilities : [];
  if (!caps.length) {
    capsEl.innerHTML = `<span class="hint">Firmware Stock estándar (sin extensiones MX42 activas).</span>`;
  } else {
    capsEl.innerHTML = caps.map((c) => `<span class="sys-cap-pill">${escHtml(c)}</span>`).join("");
  }
}

async function sendLiveMidiCc(cc, value, label = "") {
  try {
    await api("/api/midi/cc", { method: "POST", body: { cc: Number(cc), value: Number(value) } });
    if (label) toast(`${label} (CC ${cc} = ${value})`, "ok");
  } catch (err) {
    toast(err.message, "error");
  }
}

function renderSettingGroup(containerId, items) {
  const el = $(containerId);
  el.innerHTML = "";
  items.forEach((item) => {
    const row = document.createElement("div");
    row.className = "setting-row";
    row.innerHTML = `<label>${escHtml(item.name)}</label><div class="setting-ctrl"></div>`;
    const ctrl = row.querySelector(".setting-ctrl");

    if (item.choices) {
      const sel = document.createElement("select");
      item.choices.forEach((ch, idx) => {
        const o = document.createElement("option");
        o.value = item.min + idx;
        o.textContent = ch;
        sel.appendChild(o);
      });
      sel.value = item.value;
      sel.addEventListener("change", async () => {
        try {
          state.settings = await api("/api/settings/global", {
            method: "POST",
            body: { selector: item.selector, value: Number(sel.value) },
          });
          renderGlobalSettings();
          toast(`${item.name} = ${sel.options[sel.selectedIndex].textContent}`, "ok");
        } catch (err) { toast(err.message, "error"); }
      });
      ctrl.appendChild(sel);
    } else {
      const rng = document.createElement("input");
      rng.type = "range";
      rng.min = item.min;
      rng.max = item.max;
      rng.step = 1;
      rng.value = item.value;
      const valEl = document.createElement("span");
      valEl.className = "setting-val";
      valEl.textContent = `${item.value > 0 ? "+" : ""}${item.value} dB`;
      rng.addEventListener("input", () => {
        const v = Number(rng.value);
        valEl.textContent = `${v > 0 ? "+" : ""}${v} dB`;
      });
      rng.addEventListener("change", async () => {
        try {
          state.settings = await api("/api/settings/global", {
            method: "POST",
            body: { selector: item.selector, value: Number(rng.value) },
          });
          toast(`${item.name} = ${rng.value} dB`, "ok");
        } catch (err) { toast(err.message, "error"); }
      });
      ctrl.appendChild(rng);
      ctrl.appendChild(valEl);
    }
    el.appendChild(row);
  });
}

/* ==================== GLOBAL EQ CURVE + BANDS (PRO-Q STUDIO) ==================== */
const EQ_BAND_META = [
  { id: 0, key: "cuts", title: "Cuts & Master", badge: "I/O", color: "#34d399", selectors: [1, 28, 30] },
  { id: 1, key: "b1", title: "Banda 1 · Low", badge: "1", color: "#fb7185", fSel: 8, gSel: 10, qSel: 9, selectors: [8, 10, 9], defF: 100 },
  { id: 2, key: "b2", title: "Banda 2 · Low-Mid", badge: "2", color: "#fbbf24", fSel: 12, gSel: 14, qSel: 13, selectors: [12, 14, 13], defF: 500 },
  { id: 3, key: "b3", title: "Banda 3 · High-Mid", badge: "3", color: "#38bdf8", fSel: 16, gSel: 18, qSel: 17, selectors: [16, 18, 17], defF: 1000 },
  { id: 4, key: "b4", title: "Banda 4 · High", badge: "4", color: "#a78bfa", fSel: 20, gSel: 22, qSel: 21, selectors: [20, 22, 21], defF: 5000 },
];

const EQ_QUICK_PRESETS = {
  flat:  { 1: 19, 28: 20001, 8: 100, 9: 0.7, 10: 0, 12: 500, 13: 0.7, 14: 0, 16: 1000, 17: 0.7, 18: 0, 20: 5000, 21: 0.7, 22: 0 },
  foh:   { 1: 95, 28: 7500,  8: 110, 9: 0.9, 10: -1.0, 12: 280, 13: 1.4, 14: -2.0, 16: 2600, 17: 1.1, 18: 1.5, 20: 5500, 21: 1.0, 22: -0.5 },
  frfr:  { 1: 80, 28: 8500,  8: 125, 9: 0.8, 10: 1.5,  12: 340, 13: 1.2, 14: -1.5, 16: 1800, 17: 1.0, 18: 0.5, 20: 4200, 21: 1.6, 22: -2.0 },
  cut:   { 1: 100, 28: 9000, 8: 120, 9: 1.0, 10: -1.5, 12: 400, 13: 1.5, 14: -1.0, 16: 1600, 17: 1.2, 18: 2.5, 20: 3600, 21: 1.1, 22: 1.5 },
  clean: { 1: 75, 28: 14000, 8: 95,  9: 0.9, 10: 1.0,  12: 240, 13: 1.4, 14: -2.5, 16: 2200, 17: 1.0, 18: 0.5, 20: 6500, 21: 0.8, 22: 2.0 },
};

let _eqActiveBand = 0; // 0 = none, 1..4 = band, 10 = LC, 20 = HC
let _eqHoverNode = 0;
let _eqDragState = null;
let _eqCursor = null; // { x, y, freq, db }
let _eqPendingPairs = new Map();
let _eqSending = false;
let _eqFlushTimer = null;
let _eqRafId = 0;

const EQ_NOTE_NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"];
function eqFreqToNote(hz) {
  if (!hz || hz < 20) return "";
  const midi = Math.round(69 + 12 * Math.log2(hz / 440));
  const name = EQ_NOTE_NAMES[((midi % 12) + 12) % 12];
  const oct = Math.floor(midi / 12) - 1;
  return `${name}${oct}`;
}

function eqFmtFreq(v) {
  if (v >= 10000) return `${(v / 1000).toFixed(1)} kHz`;
  if (v >= 1000) return `${(v / 1000).toFixed(2)} kHz`;
  return `${Math.round(v)} Hz`;
}

function eqFmtParam(selId, def, v) {
  if (selId === 1 && v <= 19) return "OFF (19 Hz)";
  if (selId === 28 && v >= 20001) return "OFF (20 kHz)";
  if (def.unit === "Hz") return eqFmtFreq(v);
  if (def.unit === "dB") return `${v > 0 ? "+" : ""}${Number(v).toFixed(1)} dB`;
  if (def.unit === "Q") return Number(v).toFixed(2).replace(/0$/, "");
  return `${Math.round(v)}%`;
}

function eqToSlider(hz) {
  return Math.round(((Math.log10(Math.max(19, hz)) - Math.log10(19)) / (Math.log10(20001) - Math.log10(19))) * 1000);
}

function eqFromSlider(pos, def) {
  const hz = Math.pow(10, Math.log10(19) + (pos / 1000) * (Math.log10(20001) - Math.log10(19)));
  return Math.max(def.min, Math.min(def.max, Math.round(hz)));
}

/* Exact RBJ Audio EQ Cookbook digital biquad magnitude (fs = 44.1 kHz) */
function eqPeakingDb(freq, f0, gainDb, Q) {
  if (Math.abs(gainDb) < 0.01) return 0;
  const fs = 44100;
  const fClamped = Math.max(15, Math.min(20500, f0));
  const w0 = (2 * Math.PI * fClamped) / fs;
  const cosw0 = Math.cos(w0), sinw0 = Math.sin(w0);
  const A = Math.pow(10, gainDb / 40);
  const alpha = sinw0 / (2 * Math.max(0.1, Q));
  const b0 = 1 + alpha * A, b1 = -2 * cosw0, b2 = 1 - alpha * A;
  const a0 = 1 + alpha / A, a1 = -2 * cosw0, a2 = 1 - alpha / A;
  const w = (2 * Math.PI * Math.min(21500, freq)) / fs;
  const c1 = Math.cos(w), s1 = Math.sin(w);
  const c2 = Math.cos(2 * w), s2 = Math.sin(2 * w);
  const nr = b0 + b1 * c1 + b2 * c2, ni = -(b1 * s1 + b2 * s2);
  const dr = a0 + a1 * c1 + a2 * c2, di = -(a1 * s1 + a2 * s2);
  const mag2 = (nr * nr + ni * ni) / Math.max(1e-18, dr * dr + di * di);
  return 10 * Math.log10(Math.max(1e-12, mag2));
}

/* Exact 2nd-order Butterworth HPF / LPF magnitude (-3 dB knee, 12 dB/oct) */
function eqButterworthHpfDb(freq, fc) {
  if (fc <= 20) return 0;
  const r = fc / Math.max(1, freq);
  return -10 * Math.log10(1 + Math.pow(r, 4));
}
function eqButterworthLpfDb(freq, fc) {
  if (fc >= 20000) return 0;
  const r = freq / Math.max(1, fc);
  return -10 * Math.log10(1 + Math.pow(r, 4));
}

function eqHighlightBandCard(bandNum) {
  _eqActiveBand = bandNum;
  document.querySelectorAll("#eqBandsGrid .eq-band-card").forEach((c) => {
    const cid = Number(c.dataset.bandId || -1);
    const match = (bandNum >= 1 && bandNum <= 4 && cid === bandNum) || ((bandNum === 10 || bandNum === 20) && cid === 0);
    c.classList.toggle("active-band", match);
  });
}

function eqSyncCardSlider(selId, val) {
  const s = state.settings;
  if (!s) return;
  const def = s.eq?.find((x) => x.selector === selId);
  if (def) def.value = val;
  s.eqMap[selId] = val;
  const row = document.querySelector(`#eqBandsGrid .eq-param-row[data-sel="${selId}"]`);
  if (!row || !def) return;
  const rng = row.querySelector("input[type='range']");
  const vSpan = row.querySelector(".eq-val");
  if (vSpan && !vSpan.querySelector("input")) vSpan.textContent = eqFmtParam(selId, def, val);
  if (rng) rng.value = String(def.unit === "Hz" ? eqToSlider(val) : val);
}

function eqScheduleRedraw() {
  if (_eqRafId) return;
  _eqRafId = requestAnimationFrame(() => {
    _eqRafId = 0;
    if (state.settings?.eqMap) drawEqSvg(state.settings.eqMap);
  });
}

function eqShowHud(text, xPct, yPct, color) {
  const tip = $("eqHudTip");
  if (!tip) return;
  if (!text) { tip.classList.add("hidden"); return; }
  tip.textContent = text;
  tip.style.setProperty("--hud-col", color || "#38bdf8");
  tip.style.left = `${Math.max(11, Math.min(89, xPct))}%`;
  tip.style.top = `${Math.max(11, Math.min(86, yPct))}%`;
  tip.classList.remove("hidden");
}

function eqUpdateCursorBadge(cur) {
  const b = $("eqCursorBadge");
  if (!b) return;
  if (!cur) { b.classList.add("hidden"); return; }
  const note = eqFreqToNote(cur.freq);
  b.textContent = `${eqFmtFreq(cur.freq)} · ${note} · ${cur.db > 0 ? "+" : ""}${cur.db.toFixed(1)} dB`;
  b.classList.remove("hidden");
}

/* Serialized, coalesced atomic batch sender (prevents MIDI lag & cursor rubber-banding) */
async function eqFlushQueue(finalReadback = false) {
  if (_eqSending) {
    if (finalReadback) {
      clearTimeout(_eqFlushTimer);
      _eqFlushTimer = setTimeout(() => void eqFlushQueue(true), 70);
    }
    return;
  }
  const items = Array.from(_eqPendingPairs.entries()).map(([selector, value]) => ({ selector, value }));
  _eqPendingPairs.clear();
  if (!items.length && !finalReadback) return;
  _eqSending = true;
  try {
    const res = await api("/api/settings/eq", {
      method: "POST",
      body: { items, fast: !finalReadback },
    });
    if (finalReadback && res?.eqMap && !_eqDragState && !_eqPendingPairs.size) {
      state.settings = res;
      eqScheduleRedraw();
    }
  } catch (err) {
    toast(err.message, "error");
  } finally {
    _eqSending = false;
    if (_eqPendingPairs.size) {
      clearTimeout(_eqFlushTimer);
      _eqFlushTimer = setTimeout(() => void eqFlushQueue(!_eqDragState), 45);
    }
  }
}

function eqQueueLive(pairs, immediateFinal = false) {
  pairs.forEach(([sel, val]) => _eqPendingPairs.set(Number(sel), Number(val)));
  clearTimeout(_eqFlushTimer);
  if (immediateFinal) {
    void eqFlushQueue(true);
  } else {
    _eqFlushTimer = setTimeout(() => void eqFlushQueue(false), 55);
  }
}

async function eqSendSelectors(pairs) {
  pairs.forEach(([sel, val]) => _eqPendingPairs.set(Number(sel), Number(val)));
  clearTimeout(_eqFlushTimer);
  await eqFlushQueue(true);
}

function wireEqPresetsBar() {
  const bar = $("eqPresetsBar");
  if (!bar || bar.dataset.wired === "1") return;
  bar.dataset.wired = "1";
  bar.querySelectorAll(".eq-preset-pill").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const key = btn.dataset.eqpre;
      const preset = EQ_QUICK_PRESETS[key];
      if (!preset || !state.settings) return;
      bar.querySelectorAll(".eq-preset-pill").forEach((b) => b.classList.toggle("active", b === btn));
      const pairs = Object.entries(preset).map(([k, v]) => [Number(k), Number(v)]);
      pairs.forEach(([sel, val]) => eqSyncCardSlider(sel, val));
      eqScheduleRedraw();
      await eqSendSelectors(pairs);
      toast(`✓ Curva Global EQ «${btn.textContent}» aplicada`, "ok");
    });
  });
}

function wireEqSvgInteraction() {
  const svg = $("eqSvg");
  if (!svg || svg.dataset.interactive === "1") return;
  svg.dataset.interactive = "1";

  const getDims = () => {
    const W = Math.max(760, Math.round(svg.clientWidth || svg.parentElement?.clientWidth || 1240));
    return { W, H: 280, padL: 44, padR: 26, padT: 26, padB: 28 };
  };
  const minLog = Math.log10(20), maxLog = Math.log10(20000);
  const xOfFreq = (f, d) => d.padL + ((Math.log10(Math.max(20, Math.min(20000, f))) - minLog) / (maxLog - minLog)) * (d.W - d.padL - d.padR);
  const yOfDb = (db, d) => d.padT + ((20 - Math.max(-20, Math.min(20, db))) / 40) * (d.H - d.padT - d.padB);
  const svgPoint = (ev) => {
    const d = getDims();
    const r = svg.getBoundingClientRect();
    const x = ((ev.clientX - r.left) / Math.max(1, r.width)) * d.W;
    const y = ((ev.clientY - r.top) / Math.max(1, r.height)) * d.H;
    return { x, y, xPct: ((ev.clientX - r.left) / Math.max(1, r.width)) * 100, yPct: ((ev.clientY - r.top) / Math.max(1, r.height)) * 100, d };
  };
  const freqFromX = (x, d) => {
    const t = Math.max(0, Math.min(1, (x - d.padL) / (d.W - d.padL - d.padR)));
    const raw = Math.pow(10, minLog + t * (maxLog - minLog));
    return raw >= 2000 ? Math.round(raw / 10) * 10 : Math.round(raw);
  };
  const dbFromY = (y, d) => {
    const t = Math.max(0, Math.min(1, (y - d.padT) / (d.H - d.padT - d.padB)));
    const raw = 20 - t * 40;
    return Math.max(-20, Math.min(20, Math.round(raw * 10) / 10));
  };
  window.addEventListener("resize", () => {
    if (state.settings?.eqMap && $("gsec-eq")?.classList.contains("active")) eqScheduleRedraw();
  });

  svg.addEventListener("pointerdown", (ev) => {
    const node = ev.target.closest?.("[data-eq-node]");
    if (!node || !state.settings?.eqMap) return;
    ev.preventDefault();
    const kind = node.dataset.eqNode;
    svg.setPointerCapture?.(ev.pointerId);
    const bandNum = kind === "lc" ? 10 : kind === "hc" ? 20 : Number(kind);
    eqHighlightBandCard(bandNum);
    const pt = svgPoint(ev);
    const eqMap = state.settings.eqMap;
    let nodeX = pt.x, nodeY = pt.y, startF = 100, startG = 0;
    if (kind === "lc") {
      startF = Number(eqMap[1] || 19);
      nodeX = xOfFreq(startF > 20 ? startF : 20, pt.d);
      nodeY = yOfDb(startF > 20 ? -3 : 0, pt.d);
    } else if (kind === "hc") {
      startF = Number(eqMap[28] || 20001);
      nodeX = xOfFreq(startF < 20000 ? startF : 20000, pt.d);
      nodeY = yOfDb(startF < 20000 ? -3 : 0, pt.d);
    } else {
      const m = EQ_BAND_META[bandNum];
      startF = Number(eqMap[m.fSel] || m.defF);
      startG = Number(eqMap[m.gSel] || 0);
      nodeX = xOfFreq(startF, pt.d);
      nodeY = yOfDb(startG, pt.d);
    }
    _eqDragState = {
      kind, bandNum, pointerId: ev.pointerId,
      lastX: pt.x, lastY: pt.y,
      curX: nodeX, curY: nodeY,
      startF, startG,
      dirty: [],
    };
    svg.classList.add("is-dragging");
    eqScheduleRedraw();
  });

  svg.addEventListener("pointermove", (ev) => {
    if (!state.settings?.eqMap) return;
    const pt = svgPoint(ev);
    const eqMap = state.settings.eqMap;

    if (!_eqDragState) {
      // Live hover crosshair + node highlight
      const over = ev.target.closest?.("[data-eq-node]");
      const hId = over ? (over.dataset.eqNode === "lc" ? 10 : over.dataset.eqNode === "hc" ? 20 : Number(over.dataset.eqNode)) : 0;
      const inPlot = pt.x >= pt.d.padL && pt.x <= pt.d.W - pt.d.padR && pt.y >= pt.d.padT && pt.y <= pt.d.H - pt.d.padB;
      _eqHoverNode = hId;
      _eqCursor = inPlot ? { x: pt.x, y: pt.y, freq: freqFromX(pt.x, pt.d), db: dbFromY(pt.y, pt.d) } : null;
      eqUpdateCursorBadge(_eqCursor);
      eqScheduleRedraw();
      return;
    }

    // Offset-preserved & 5x Shift micro-precision delta dragging
    const scale = ev.shiftKey ? 0.2 : 1.0;
    const dx = (pt.x - _eqDragState.lastX) * scale;
    const dy = (pt.y - _eqDragState.lastY) * scale;
    _eqDragState.lastX = pt.x;
    _eqDragState.lastY = pt.y;
    if (!ev.altKey) _eqDragState.curX = Math.max(pt.d.padL, Math.min(pt.d.W - pt.d.padR, _eqDragState.curX + dx));
    if (!ev.ctrlKey) _eqDragState.curY = Math.max(pt.d.padT, Math.min(pt.d.H - pt.d.padB, _eqDragState.curY + dy));

    const hudXPct = (_eqDragState.curX / pt.d.W) * 100;
    const hudYPct = (_eqDragState.curY / pt.d.H) * 100;
    const modeTag = ev.shiftKey ? " · FINO" : ev.ctrlKey ? " · SOLO FREQ" : ev.altKey ? " · SOLO GAIN" : "";

    if (_eqDragState.kind === "lc") {
      const f = _eqDragState.curX <= pt.d.padL + 4 ? 19 : Math.max(20, Math.min(2000, freqFromX(_eqDragState.curX, pt.d)));
      eqSyncCardSlider(1, f);
      _eqDragState.dirty = [[1, f]];
      eqShowHud(`Low Cut · ${f <= 19 ? "OFF" : `${eqFmtFreq(f)} (${eqFreqToNote(f)})`}${modeTag}`, hudXPct, hudYPct - 8, "#34d399");
    } else if (_eqDragState.kind === "hc") {
      const f = _eqDragState.curX >= pt.d.W - pt.d.padR - 4 ? 20001 : Math.max(800, Math.min(20000, freqFromX(_eqDragState.curX, pt.d)));
      eqSyncCardSlider(28, f);
      _eqDragState.dirty = [[28, f]];
      eqShowHud(`High Cut · ${f >= 20001 ? "OFF" : `${eqFmtFreq(f)} (${eqFreqToNote(f)})`}${modeTag}`, hudXPct, hudYPct - 8, "#34d399");
    } else {
      const meta = EQ_BAND_META[_eqDragState.bandNum];
      if (!meta) return;
      const f = ev.altKey ? _eqDragState.startF : Math.max(20, Math.min(20000, freqFromX(_eqDragState.curX, pt.d)));
      let g = ev.ctrlKey ? _eqDragState.startG : dbFromY(_eqDragState.curY, pt.d);
      if (!ev.shiftKey && Math.abs(g) <= 0.25) g = 0; // gentle magnetic snap to 0.0 dB
      eqSyncCardSlider(meta.fSel, f);
      eqSyncCardSlider(meta.gSel, g);
      _eqDragState.dirty = [[meta.fSel, f], [meta.gSel, g]];
      const qVal = Number(eqMap[meta.qSel] || 0.7).toFixed(2).replace(/0$/, "");
      eqShowHud(`Banda ${meta.id} · ${eqFmtFreq(f)} (${eqFreqToNote(f)}) · ${g > 0 ? "+" : ""}${g.toFixed(1)} dB · Q ${qVal}${modeTag}`, hudXPct, hudYPct - 9, meta.color);
    }
    _eqCursor = { x: _eqDragState.curX, y: _eqDragState.curY, freq: freqFromX(_eqDragState.curX, pt.d), db: dbFromY(_eqDragState.curY, pt.d) };
    eqUpdateCursorBadge(_eqCursor);
    eqScheduleRedraw();
    eqQueueLive(_eqDragState.dirty, false);
  });

  svg.addEventListener("pointerleave", () => {
    if (!_eqDragState) {
      _eqCursor = null;
      _eqHoverNode = 0;
      eqUpdateCursorBadge(null);
      eqScheduleRedraw();
    }
  });

  const endDrag = async () => {
    if (!_eqDragState) return;
    const finalPairs = _eqDragState.dirty.slice();
    _eqDragState = null;
    svg.classList.remove("is-dragging");
    eqShowHud("");
    if (finalPairs.length) eqQueueLive(finalPairs, true);
    eqScheduleRedraw();
  };
  svg.addEventListener("pointerup", endDrag);
  svg.addEventListener("pointercancel", endDrag);

  svg.addEventListener("wheel", (ev) => {
    if (!state.settings?.eqMap) return;
    const over = ev.target.closest?.("[data-eq-node]");
    let bandNum = 0;
    if (over && over.dataset.eqNode !== "lc" && over.dataset.eqNode !== "hc") {
      bandNum = Number(over.dataset.eqNode);
    } else if (_eqActiveBand >= 1 && _eqActiveBand <= 4) {
      bandNum = _eqActiveBand;
    } else {
      // Pick closest band horizontally to cursor
      const pt = svgPoint(ev);
      const cFreq = freqFromX(pt.x, pt.d);
      let bestDist = Infinity;
      EQ_BAND_META.slice(1).forEach((m) => {
        const bf = Number(state.settings.eqMap[m.fSel] || m.defF);
        const dist = Math.abs(Math.log2(cFreq / bf));
        if (dist < bestDist) { bestDist = dist; bandNum = m.id; }
      });
    }
    const meta = EQ_BAND_META[bandNum];
    if (!meta) return;
    ev.preventDefault();
    const curQ = Number(state.settings.eqMap[meta.qSel] || 0.7);
    const dir = ev.deltaY < 0 ? 1 : -1;
    let nextQ = ev.shiftKey
      ? curQ + dir * 0.05
      : (dir > 0 ? curQ * 1.12 : curQ / 1.12);
    if (Math.abs(nextQ - curQ) < 0.05) nextQ = curQ + dir * 0.05;
    nextQ = Math.round(Math.max(0.1, Math.min(10.0, nextQ)) * 100) / 100;
    eqHighlightBandCard(meta.id);
    eqSyncCardSlider(meta.qSel, nextQ);
    eqScheduleRedraw();
    const pt = svgPoint(ev);
    const qLbl = nextQ.toFixed(2).replace(/0$/, "");
    eqShowHud(`Banda ${meta.id} · Q ${qLbl}${ev.shiftKey ? " (FINO)" : ""}`, pt.xPct, pt.yPct - 10, meta.color);
    eqQueueLive([[meta.qSel, nextQ]], false);
    clearTimeout(svg._qEndT);
    svg._qEndT = setTimeout(() => {
      eqQueueLive([[meta.qSel, nextQ]], true);
      if (!_eqDragState) eqShowHud("");
    }, 320);
  }, { passive: false });

  svg.addEventListener("dblclick", async (ev) => {
    if (!state.settings?.eqMap) return;
    const node = ev.target.closest?.("[data-eq-node]");
    if (node) {
      const kind = node.dataset.eqNode;
      if (kind === "lc") {
        eqSyncCardSlider(1, 19);
        eqScheduleRedraw();
        await eqSendSelectors([[1, 19]]);
        return;
      }
      if (kind === "hc") {
        eqSyncCardSlider(28, 20001);
        eqScheduleRedraw();
        await eqSendSelectors([[28, 20001]]);
        return;
      }
      const meta = EQ_BAND_META[Number(kind)];
      if (!meta) return;
      eqSyncCardSlider(meta.gSel, 0);
      eqScheduleRedraw();
      await eqSendSelectors([[meta.gSel, 0]]);
      return;
    }
    // Double-click empty plot -> snap nearest flat (0 dB) band (or closest band) right to clicked point!
    const pt = svgPoint(ev);
    if (pt.x < pt.d.padL || pt.x > pt.d.W - pt.d.padR || pt.y < pt.d.padT || pt.y > pt.d.H - pt.d.padB) return;
    const f = Math.max(20, Math.min(20000, freqFromX(pt.x, pt.d)));
    const g = dbFromY(pt.y, pt.d);
    const eqMap = state.settings.eqMap;
    const allBands = EQ_BAND_META.slice(1);
    const flatBands = allBands.filter((m) => Math.abs(Number(eqMap[m.gSel] || 0)) < 0.15);
    const pool = flatBands.length ? flatBands : allBands;
    let chosen = pool[0], best = Infinity;
    pool.forEach((m) => {
      const dist = Math.abs(Math.log2(f / Number(eqMap[m.fSel] || m.defF)));
      if (dist < best) { best = dist; chosen = m; }
    });
    eqHighlightBandCard(chosen.id);
    eqSyncCardSlider(chosen.fSel, f);
    eqSyncCardSlider(chosen.gSel, g);
    eqScheduleRedraw();
    await eqSendSelectors([[chosen.fSel, f], [chosen.gSel, g]]);
  });
}

function renderGlobalEq(s) {
  wireEqPresetsBar();
  wireEqSvgInteraction();
  drawEqSvg(s.eqMap);

  const grid = $("eqBandsGrid");
  grid.innerHTML = "";

  EQ_BAND_META.forEach((b) => {
    const card = document.createElement("div");
    card.className = "eq-band-card" + (_eqActiveBand === b.id ? " active-band" : "");
    card.dataset.bandId = String(b.id);
    card.style.setProperty("--eq-col", b.color);

    const resetBtnHtml = b.id >= 1
      ? `<button type="button" class="eq-band-zero" title="Volver ganancia de esta banda a 0 dB">0 dB</button>`
      : "";
    card.innerHTML = `
      <div class="eq-band-head">
        <span class="eq-band-badge">${b.badge}</span>
        <div class="eq-band-title">${b.title}</div>
        ${resetBtnHtml}
      </div>
    `;
    if (b.id >= 1) {
      card.querySelector(".eq-band-zero")?.addEventListener("click", async () => {
        eqSyncCardSlider(b.gSel, 0);
        eqScheduleRedraw();
        await eqSendSelectors([[b.gSel, 0]]);
      });
    }
    card.addEventListener("pointerenter", () => {
      if (!_eqDragState) { eqHighlightBandCard(b.id); eqScheduleRedraw(); }
    });

    b.selectors.forEach((selId) => {
      const def = s.eq.find((x) => x.selector === selId);
      if (!def) return;
      const row = document.createElement("div");
      row.className = "eq-param-row";
      row.dataset.sel = String(selId);
      const isLog = def.unit === "Hz";
      const step = def.unit === "Q" ? 0.05 : (def.unit === "dB" ? 0.1 : 1);
      const shortName = def.name.includes("·") ? def.name.split("·")[1].trim() : def.name;

      row.innerHTML = `
        <div class="eq-param-top">
          <span class="hint">${shortName}</span>
          <strong class="eq-val" title="Click para tipear valor exacto">${eqFmtParam(selId, def, def.value)}</strong>
        </div>
        <input type="range" class="eq-studio-range" min="${isLog ? 0 : def.min}" max="${isLog ? 1000 : def.max}" step="${isLog ? 1 : step}" value="${isLog ? eqToSlider(def.value) : def.value}">
      `;
      const rng = row.querySelector("input");
      const vSpan = row.querySelector(".eq-val");

      // Click numeric readout to type exact value via keyboard (Pro-Q style)
      vSpan.addEventListener("click", () => {
        if (vSpan.querySelector("input")) return;
        const cur = Number(s.eqMap[selId] ?? def.value);
        const inp = document.createElement("input");
        inp.type = "text";
        inp.className = "eq-val-edit";
        inp.value = def.unit === "Hz" ? String(Math.round(cur)) : String(cur);
        vSpan.textContent = "";
        vSpan.appendChild(inp);
        inp.focus();
        inp.select();
        const commit = async (save) => {
          const rawStr = inp.value.trim().toLowerCase().replace(",", ".");
          let parsed = Number(rawStr.replace(/[^\d.+-]/g, ""));
          if (rawStr.endsWith("k") || rawStr.includes("khz")) parsed *= 1000;
          if (save && Number.isFinite(parsed)) {
            const clamped = Math.max(def.min, Math.min(def.max, parsed));
            eqSyncCardSlider(selId, clamped);
            vSpan.textContent = eqFmtParam(selId, def, clamped);
            eqScheduleRedraw();
            await eqSendSelectors([[selId, clamped]]);
          } else {
            vSpan.textContent = eqFmtParam(selId, def, Number(s.eqMap[selId] ?? def.value));
          }
        };
        inp.addEventListener("keydown", (e) => {
          if (e.key === "Enter") { e.preventDefault(); void commit(true); }
          else if (e.key === "Escape") { e.preventDefault(); void commit(false); }
        });
        inp.addEventListener("blur", () => void commit(true));
      });

      rng.addEventListener("input", () => {
        const realVal = isLog ? eqFromSlider(Number(rng.value), def) : Number(rng.value);
        vSpan.textContent = eqFmtParam(selId, def, realVal);
        s.eqMap[selId] = realVal;
        eqHighlightBandCard(b.id);
        eqScheduleRedraw();
        eqQueueLive([[selId, realVal]], false);
      });
      rng.addEventListener("change", () => {
        const realVal = isLog ? eqFromSlider(Number(rng.value), def) : Number(rng.value);
        eqQueueLive([[selId, realVal]], true);
      });
      rng.addEventListener("dblclick", async () => {
        const defVal = def.default ?? (def.unit === "dB" ? 0 : def.unit === "Q" ? 0.7 : selId === 1 ? 19 : selId === 28 ? 20001 : 100);
        eqSyncCardSlider(selId, defVal);
        eqScheduleRedraw();
        await eqSendSelectors([[selId, defVal]]);
      });
      card.appendChild(row);
    });
    grid.appendChild(card);
  });
}

function drawEqSvg(eqMap) {
  const svg = $("eqSvg");
  if (!svg || !eqMap) return;
  const W = Math.max(760, Math.round(svg.clientWidth || svg.parentElement?.clientWidth || 1240));
  const H = 280, padL = 44, padR = 26, padT = 26, padB = 28;
  svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
  const minLog = Math.log10(20), maxLog = Math.log10(20000);
  const xOf = (f) => padL + ((Math.log10(Math.max(20, Math.min(20000, f))) - minLog) / (maxLog - minLog)) * (W - padL - padR);
  const yOf = (db) => padT + ((20 - Math.max(-20, Math.min(20, db))) / 40) * (H - padT - padB);
  const yZero = yOf(0);

  const bands = EQ_BAND_META.slice(1).map((m) => ({
    id: m.id,
    color: m.color,
    f: Number(eqMap[m.fSel] || m.defF),
    g: Number(eqMap[m.gSel] || 0),
    q: Number(eqMap[m.qSel] || 0.7),
  }));
  const lowCut = Number(eqMap[1] || 19);
  const highCut = Number(eqMap[28] || 20001);

  const gainAt = (freq) => {
    let db = eqButterworthHpfDb(freq, lowCut) + eqButterworthLpfDb(freq, highCut);
    for (const b of bands) db += eqPeakingDb(freq, b.f, b.g, b.q);
    return Math.max(-20, Math.min(20, db));
  };

  const isLight = isLightTheme();
  const gridCol = isLight ? "rgba(28,24,18,0.13)" : "rgba(255,255,255,0.065)";
  const zeroCol = isLight ? "rgba(28,24,18,0.38)" : "rgba(255,255,255,0.24)";
  const txtCol = isLight ? "rgba(28,24,18,0.72)" : "rgba(255,255,255,0.44)";
  const zoneCol = isLight ? "rgba(28,24,18,0.48)" : "rgba(255,255,255,0.26)";
  const masterCol = isLight ? "#1c1812" : "#f8fafc";

  let gridSvg = "";
  const zones = [
    { f: 34, lbl: "SUB" }, { f: 90, lbl: "LOW" }, { f: 240, lbl: "WARMTH" },
    { f: 750, lbl: "MIDS" }, { f: 2800, lbl: "PRESENCE" }, { f: 10500, lbl: "AIR" },
  ];
  zones.forEach((z) => {
    gridSvg += `<text x="${xOf(z.f).toFixed(1)}" y="15" fill="${zoneCol}" font-family="Space Mono, monospace" font-size="9" font-weight="700" letter-spacing="1.2" text-anchor="middle">${z.lbl}</text>`;
  });

  for (const f of [30, 50, 100, 200, 500, 1000, 2000, 5000, 10000, 16000]) {
    const x = xOf(f);
    gridSvg += `<line x1="${x.toFixed(1)}" y1="${padT}" x2="${x.toFixed(1)}" y2="${H - padB}" stroke="${gridCol}"/>`;
    gridSvg += `<text x="${x.toFixed(1)}" y="${H - 8}" fill="${txtCol}" font-family="Space Mono, monospace" font-size="9.5" text-anchor="middle">${f >= 1000 ? f / 1000 + "k" : f}</text>`;
  }
  for (const db of [-18, -12, -6, 0, 6, 12, 18]) {
    const y = yOf(db);
    gridSvg += `<line x1="${padL}" y1="${y.toFixed(1)}" x2="${W - padR}" y2="${y.toFixed(1)}" stroke="${db === 0 ? zeroCol : gridCol}" ${db === 0 ? 'stroke-width="1.2"' : 'stroke-dasharray="3 4"'}/>`;
    if (db % 6 === 0 && Math.abs(db) <= 12) {
      gridSvg += `<text x="${padL - 7}" y="${(y + 3).toFixed(1)}" fill="${txtCol}" font-family="Space Mono, monospace" font-size="9" text-anchor="end">${db > 0 ? "+" + db : db}</text>`;
    }
  }

  let cutsSvg = "";
  if (lowCut > 20) {
    const lx = xOf(lowCut);
    cutsSvg += `<rect x="${padL}" y="${padT}" width="${Math.max(0, lx - padL).toFixed(1)}" height="${H - padT - padB}" fill="rgba(52,211,153,0.06)"/>`;
    cutsSvg += `<line x1="${lx.toFixed(1)}" y1="${padT}" x2="${lx.toFixed(1)}" y2="${H - padB}" stroke="rgba(52,211,153,0.45)" stroke-dasharray="4 3"/>`;
  }
  if (highCut < 20000) {
    const hx = xOf(highCut);
    cutsSvg += `<rect x="${hx.toFixed(1)}" y="${padT}" width="${Math.max(0, W - padR - hx).toFixed(1)}" height="${H - padT - padB}" fill="rgba(52,211,153,0.06)"/>`;
    cutsSvg += `<line x1="${hx.toFixed(1)}" y1="${padT}" x2="${hx.toFixed(1)}" y2="${H - padB}" stroke="rgba(52,211,153,0.45)" stroke-dasharray="4 3"/>`;
  }

  // High-resolution 320-point exact RBJ Biquad response curves
  const samples = 320;
  const freqs = new Float64Array(samples + 1);
  const xs = new Float64Array(samples + 1);
  for (let i = 0; i <= samples; i++) {
    const f = Math.pow(10, minLog + (i / samples) * (maxLog - minLog));
    freqs[i] = f;
    xs[i] = xOf(f);
  }

  let bellsSvg = "";
  bands.forEach((b) => {
    const isAct = _eqActiveBand === b.id || _eqHoverNode === b.id;
    if (Math.abs(b.g) < 0.05 && !isAct) return;
    const bPts = [];
    for (let i = 0; i <= samples; i++) {
      bPts.push(`${xs[i].toFixed(1)},${yOf(eqPeakingDb(freqs[i], b.f, b.g, b.q)).toFixed(1)}`);
    }
    const bPoly = `${xs[0].toFixed(1)},${yZero.toFixed(1)} ${bPts.join(" ")} ${xs[samples].toFixed(1)},${yZero.toFixed(1)}`;
    bellsSvg += `<polygon points="${bPoly}" fill="${b.color}" fill-opacity="${isAct ? "0.24" : "0.11"}"/>`;
    bellsSvg += `<polyline points="${bPts.join(" ")}" fill="none" stroke="${b.color}" stroke-opacity="${isAct ? "0.95" : "0.55"}" stroke-width="${isAct ? "1.9" : "1.2"}"/>`;
  });

  const pts = [];
  for (let i = 0; i <= samples; i++) {
    pts.push(`${xs[i].toFixed(1)},${yOf(gainAt(freqs[i])).toFixed(1)}`);
  }
  const areaPts = `${xs[0].toFixed(1)},${yZero.toFixed(1)} ${pts.join(" ")} ${xs[samples].toFixed(1)},${yZero.toFixed(1)}`;

  // Live precision crosshair on mouse hover/drag
  let crossSvg = "";
  if (_eqCursor) {
    const cx = _eqCursor.x.toFixed(1), cy = _eqCursor.y.toFixed(1);
    const chCol = isLight ? "rgba(28,24,18,0.22)" : "rgba(255,255,255,0.20)";
    crossSvg = `
      <g style="pointer-events:none;">
        <line x1="${cx}" y1="${padT}" x2="${cx}" y2="${H - padB}" stroke="${chCol}" stroke-dasharray="2 3"/>
        <line x1="${padL}" y1="${cy}" x2="${W - padR}" y2="${cy}" stroke="${chCol}" stroke-dasharray="2 3"/>
      </g>
    `;
  }

  // Draggable LC & HC diamonds positioned accurately at the -3 dB Butterworth knee when active
  const lcX = xOf(lowCut > 20 ? lowCut : 20);
  const lcY = yOf(lowCut > 20 ? -3 : 0);
  const hcX = xOf(highCut < 20000 ? highCut : 20000);
  const hcY = yOf(highCut < 20000 ? -3 : 0);
  let handlesSvg = `
    <g class="eq-svg-node" data-eq-node="lc" style="cursor:ew-resize;">
      <circle cx="${lcX}" cy="${lcY}" r="22" fill="transparent"/>
      <polygon points="${lcX},${lcY - 9} ${lcX + 9},${lcY} ${lcX},${lcY + 9} ${lcX - 9},${lcY}" fill="${lowCut > 20 ? "#34d399" : (isLight ? "#cbd5e1" : "#334155")}" stroke="${isLight ? "#fff" : "#090a0e"}" stroke-width="2"/>
      <text x="${lcX}" y="${lcY - 14}" fill="#34d399" font-family="Space Mono, monospace" font-size="9" font-weight="800" text-anchor="middle" style="pointer-events:none;">LC</text>
    </g>
    <g class="eq-svg-node" data-eq-node="hc" style="cursor:ew-resize;">
      <circle cx="${hcX}" cy="${hcY}" r="22" fill="transparent"/>
      <polygon points="${hcX},${hcY - 9} ${hcX + 9},${hcY} ${hcX},${hcY + 9} ${hcX - 9},${hcY}" fill="${highCut < 20000 ? "#34d399" : (isLight ? "#cbd5e1" : "#334155")}" stroke="${isLight ? "#fff" : "#090a0e"}" stroke-width="2"/>
      <text x="${hcX}" y="${hcY - 14}" fill="#34d399" font-family="Space Mono, monospace" font-size="9" font-weight="800" text-anchor="middle" style="pointer-events:none;">HC</text>
    </g>
  `;

  // Draggable circular band nodes 1..4 with generous 22px invisible hit targets
  bands.forEach((b) => {
    const x = xOf(b.f), y = yOf(b.g);
    const isAct = _eqActiveBand === b.id || _eqHoverNode === b.id;
    const r = isAct ? 11.5 : 9.5;
    handlesSvg += `
      <g class="eq-svg-node" data-eq-node="${b.id}" style="cursor:grab;">
        <circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="22" fill="transparent"/>
        <line x1="${x.toFixed(1)}" y1="${yZero.toFixed(1)}" x2="${x.toFixed(1)}" y2="${y.toFixed(1)}" stroke="${b.color}" stroke-opacity="${isAct ? "0.75" : "0.32"}" stroke-width="1.3" stroke-dasharray="2 2" style="pointer-events:none;"/>
        ${isAct ? `<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="17.5" fill="${b.color}" fill-opacity="0.24" style="pointer-events:none;"/>` : ""}
        <circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="${r}" fill="${b.color}" stroke="${isLight ? "#ffffff" : "#090a0e"}" stroke-width="2.2"/>
        <text x="${x.toFixed(1)}" y="${(y + 3.4).toFixed(1)}" fill="#090a0e" font-family="Space Mono, monospace" font-size="10" font-weight="800" text-anchor="middle" style="pointer-events:none;">${b.id}</text>
      </g>
    `;
  });

  svg.innerHTML = `
    <defs>
      <linearGradient id="eqMasterFill" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0%" stop-color="${masterCol}" stop-opacity="${isLight ? "0.14" : "0.16"}"/>
        <stop offset="100%" stop-color="${masterCol}" stop-opacity="0.01"/>
      </linearGradient>
      <filter id="eqGlow" x="-10%" y="-20%" width="120%" height="140%">
        <feGaussianBlur stdDeviation="2.0" result="blur"/>
        <feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>
      </filter>
    </defs>
    ${gridSvg}
    ${cutsSvg}
    ${bellsSvg}
    <polygon points="${areaPts}" fill="url(#eqMasterFill)"/>
    <polyline points="${pts.join(" ")}" fill="none" stroke="${masterCol}" stroke-width="2.3" stroke-linejoin="round" stroke-linecap="round" filter="url(#eqGlow)"/>
    ${crossSvg}
    ${handlesSvg}
  `;
}

function renderMidiCcTable(rows, query = "") {
  const body = $("midiCcBody");
  if (!body) return;
  body.innerHTML = "";
  const q = query.trim().toLowerCase();
  rows
    .filter((r) => !q || String(r.Controller).includes(q) || String(r.Meaning || "").toLowerCase().includes(q))
    .forEach((r) => {
      const cc = Number(r.Controller);
      const meaning = String(r.Meaning || "");
      const range = String(r.Range || "");
      const isToggle = /0-63/i.test(meaning) && /64-127/i.test(meaning);
      const canTrigger = cc !== 0 && cc !== 73 && cc !== 74;
      const tr = document.createElement("tr");
      tr.innerHTML = `
        <td>CC ${cc}</td>
        <td>${escHtml(range)}</td>
        <td>${escHtml(meaning)}</td>
        <td style="text-align:right;white-space:nowrap;"></td>
      `;
      const actTd = tr.lastElementChild;
      if (canTrigger && isToggle) {
        const bOn = document.createElement("button");
        bOn.type = "button";
        bOn.className = "btn btn-ghost btn-sm";
        bOn.style.padding = "3px 7px";
        bOn.textContent = "ON";
        bOn.addEventListener("click", () => sendLiveMidiCc(cc, 127, `CC ${cc} ON`));
        const bOff = document.createElement("button");
        bOff.type = "button";
        bOff.className = "btn btn-ghost btn-sm";
        bOff.style.padding = "3px 7px";
        bOff.style.marginLeft = "4px";
        bOff.textContent = "OFF";
        bOff.addEventListener("click", () => sendLiveMidiCc(cc, 0, `CC ${cc} OFF`));
        actTd.appendChild(bOn);
        actTd.appendChild(bOff);
      } else if (canTrigger) {
        const val = /0-100/.test(range) ? 50 : 127;
        const b = document.createElement("button");
        b.type = "button";
        b.className = "btn btn-ghost btn-sm";
        b.style.padding = "3px 8px";
        b.textContent = "Enviar";
        b.addEventListener("click", () => sendLiveMidiCc(cc, val, `CC ${cc}`));
        actTd.appendChild(b);
      }
      body.appendChild(tr);
    });
}

function renderDrum(s) {
  const d = s.drum;
  const sel = $("drumPatternSelect");
  sel.innerHTML = "";
  (s.drumPatterns || []).forEach((name, idx) => {
    const o = document.createElement("option");
    o.value = idx;
    o.textContent = `${String(idx + 1).padStart(3, "0")} · ${name}`;
    sel.appendChild(o);
  });
  sel.value = d.pattern;

  const btn = $("btnDrumPlay");
  btn.textContent = d.playing ? "■ Detener Ritmo" : "▶ Reproducir Ritmo";
  btn.className = "btn " + (d.playing ? "btn-danger" : "btn-accent");

  const wrap = $("drumKnobs");
  wrap.innerHTML = "";
  wrap.appendChild(createRotaryKnob({
    label: "Volumen", value: d.volume, min: 0, max: 100, step: 1, defaultVal: 50, unit: "%", color: "#d71921",
    onCommit: async (v) => {
      try { state.settings = await api("/api/settings/drum", { method: "POST", body: { volume: Math.round(v) } }); }
      catch (err) { toast(err.message, "error"); }
    },
  }));
  wrap.appendChild(createRotaryKnob({
    label: "Tempo", value: d.tempo, min: 40, max: 250, step: 1, defaultVal: 120, unit: "BPM", color: "#f2f2f2",
    onCommit: async (v) => {
      try { state.settings = await api("/api/settings/drum", { method: "POST", body: { tempo: Math.round(v) } }); }
      catch (err) { toast(err.message, "error"); }
    },
  }));

  // Mod 0.8.1: editor de patrón Drum Live
  const hasLive = ((s.system?.capabilities) || []).includes("DrumLive") && !state.device?.offlineMode;
  $("drumGridCard")?.classList.toggle("hidden", !hasLive);
  if (hasLive && state.drumGrid?.slotShown !== d.pattern && !state.drumGrid?.loading) loadDrumGrid();
}

/* ---- Drum Live (Mod 0.8.1): rejilla de pasos 1/16 ---- */
function drumFactoryMeter(slot) {
  if (slot >= 90 && slot <= 96) return { beats: slot - 89, unit: 4 };
  if (slot === 97) return { beats: 6, unit: 8 };
  if (slot === 98) return { beats: 7, unit: 8 };
  if (slot === 99) return { beats: 9, unit: 8 };
  if (slot === 29) return { beats: 5, unit: 4 };
  if ([43, 61, 79, 82, 83, 86].includes(slot)) return { beats: 3, unit: 4 };
  return { beats: 4, unit: 4 };
}

function setDrumGridStatus(text, kind = "") {
  const el = $("drumGridStatus");
  if (!el) return;
  el.textContent = text;
  el.className = "drum-grid-status " + kind;
}

async function loadDrumGrid() {
  state.drumGrid = { ...(state.drumGrid || {}), loading: true };
  setDrumGridStatus("Leyendo…");
  try {
    const r = await api("/api/drum/live");
    state.drumGrid = { data: r, slotShown: r.slot, loading: false, dirty: false };
    renderDrumGrid();
    setDrumGridStatus("Sincronizado", "ok");
  } catch (err) {
    state.drumGrid = { ...(state.drumGrid || {}), loading: false, slotShown: state.settings?.drum?.pattern };
    $("drumGrid").innerHTML = "";
    $("drumGridInfo").textContent = err.message || "No se pudo leer el patrón.";
    setDrumGridStatus("Sin lectura", "err");
  }
}

function renderDrumGrid() {
  const g = state.drumGrid?.data;
  const host = $("drumGrid");
  if (!g || !host) return;
  const pat = g.pattern;
  const meter = pat.meter || drumFactoryMeter(g.slot);
  const step = g.stepTicks || 30;
  const steps = Math.max(1, Math.round(pat.duration / step));
  const beatSteps = meter.unit === 8 ? 2 : 4;
  const barSteps = Math.max(1, beatSteps * meter.beats);
  const bars = Math.max(1, Math.round(steps / barSteps));
  const offGrid = pat.hits.filter((h) => h.tick % step !== 0).length;
  const total = pat.hits.length;
  $("drumGridInfo").textContent =
    `Patrón ${String(g.slot + 1).padStart(3, "0")} · ${meter.beats}/${meter.unit} · ${bars} compás(es) · ${total} golpes` +
    (offGrid ? ` · ${offGrid} fuera de rejilla (se conservan)` : "");

  // Controles DrumLength y DrumBank (Mod 0.8.1+)
  $("btnDrumBankSave")?.classList.toggle("hidden", !g.bankEditable);
  const lenBar = $("drumLengthBar");
  if (lenBar) {
    lenBar.classList.toggle("hidden", !g.lengthEditable);
    const selB = $("drumMeterBeats"), selU = $("drumMeterUnit"), selBars = $("drumMeterBars");
    if (selB && !selB.options.length) {
      for (let n = 1; n <= 12; n++) { const o = document.createElement("option"); o.value = o.textContent = String(n); selB.appendChild(o); }
    }
    if (selBars && !selBars.options.length) {
      for (let n = 1; n <= 16; n++) { const o = document.createElement("option"); o.value = o.textContent = String(n); selBars.appendChild(o); }
    }
    if (selB) selB.value = String(meter.beats);
    if (selU) selU.value = String(meter.unit);
    if (selBars) selBars.value = String(Math.min(16, bars));
  }

  host.style.gridTemplateColumns = steps <= 32
    ? `118px repeat(${steps}, minmax(28px, 1fr))`
    : `118px repeat(${steps}, 30px)`;
  const frag = document.createDocumentFragment();
  const mk = (cls, txt) => { const e = document.createElement("div"); e.className = cls; if (txt != null) e.textContent = txt; return e; };
  const voiceClass = (name) => {
    const n = String(name || "").toLowerCase();
    if (/kick|bd|bass/.test(n)) return "dv-kick";
    if (/snare|sd|rim|clap/.test(n)) return "dv-snare";
    if (/hh|hat/.test(n)) return "dv-hat";
    if (/crash|ride|cym|splash|china/.test(n)) return "dv-cym";
    if (/tom/.test(n)) return "dv-tom";
    return "dv-perc";
  };

  frag.appendChild(mk("dg-label dg-head-corner", "INSTRUMENTO"));
  for (let i = 0; i < steps; i++) {
    const isBeat = i % beatSteps === 0;
    const isAltBeat = (Math.floor((i % barSteps) / beatSteps) % 2) === 1;
    const barNum = Math.floor(i / barSteps) + 1;
    const beatNum = Math.floor((i % barSteps) / beatSteps) + 1;
    const labelTxt = isBeat ? (bars > 1 && beatNum === 1 ? `${barNum}.1` : String(beatNum)) : "·";
    const h = mk("dg-head" + (isBeat ? " beat" : "") + (isAltBeat ? " beat-alt" : "") + (i % barSteps === 0 && i > 0 ? " bar-start" : ""), labelTxt);
    frag.appendChild(h);
  }
  const byCell = new Map();
  pat.hits.forEach((h, idx) => { if (h.tick % step === 0) { const k = `${h.voice}|${h.tick / step}`; if (!byCell.has(k)) byCell.set(k, idx); } });

  g.voices.forEach((voice, vi) => {
    const vName = g.voiceNames[vi] || `Voz ${voice}`;
    const vCls = voiceClass(vName);
    frag.appendChild(mk(`dg-label ${vCls}`, vName));
    for (let i = 0; i < steps; i++) {
      const idx = byCell.get(`${voice}|${i}`);
      const hit = idx != null ? pat.hits[idx] : null;
      const isAltBeat = (Math.floor((i % barSteps) / beatSteps) % 2) === 1;
      const b = document.createElement("button");
      b.type = "button";
      b.className = `dg-cell ${vCls}` + (i % beatSteps === 0 ? " beat" : "") + (isAltBeat ? " beat-alt" : "") +
        (i % barSteps === 0 && i > 0 ? " bar-start" : "") +
        (hit ? " on" + (hit.value >= 110 ? " accent" : hit.value <= 70 ? " ghost" : "") : "");
      b.title = `${vName} · paso ${i + 1}` + (hit ? ` · vel ${hit.value}` : "");
      b.addEventListener("click", () => cycleDrumCell(voice, i));
      frag.appendChild(b);
    }
  });
  host.innerHTML = "";
  host.appendChild(frag);
}

function cycleDrumCell(voice, stepIdx) {
  const dg = state.drumGrid;
  if (!dg?.data) return;
  const pat = dg.data.pattern;
  const tick = stepIdx * (dg.data.stepTicks || 30);
  const i = pat.hits.findIndex((h) => h.voice === voice && h.tick === tick);
  if (i < 0) {
    const sameTick = pat.hits.filter((h) => h.tick === tick).length;
    if (sameTick >= 4) {
      toast("Máximo 4 golpes simultáneos en el mismo paso.", "error");
      return;
    }
    pat.hits.push({ tick, voice, value: 100 });
  } else {
    const v = pat.hits[i].value;
    if (v >= 110) pat.hits[i].value = 60;            // acento → suave
    else if (v <= 70) pat.hits.splice(i, 1);          // suave → quitar
    else pat.hits[i].value = 127;                     // normal → acento
  }
  pat.hits.sort((a, b) => a.tick - b.tick);
  renderDrumGrid();
  setDrumGridStatus("Aplicando…");
  clearTimeout(dg.timer);
  if (dg.saving) { dg.pending = true; return; }
  dg.timer = setTimeout(applyDrumGrid, 350);
}

async function applyDrumGrid() {
  const dg = state.drumGrid;
  if (!dg?.data) return;
  if (dg.saving) { dg.pending = true; return; }
  dg.saving = true;
  dg.pending = false;
  try {
    const r = await api("/api/drum/live/write", {
      method: "POST",
      body: { slot: dg.data.slot, revision: dg.data.revision, pattern: dg.data.pattern },
    });
    if (!dg.pending) {
      dg.data = r;
      renderDrumGrid();
      setDrumGridStatus("Aplicado en la GP-200", "ok");
    } else {
      dg.data.revision = r.revision;
    }
  } catch (err) {
    toast(err.message || "No se pudo aplicar el patrón", "error");
    dg.saving = false;
    dg.pending = false;
    await loadDrumGrid();
    return;
  }
  dg.saving = false;
  if (dg.pending) {
    dg.pending = false;
    dg.timer = setTimeout(applyDrumGrid, 150);
  }
}

async function applyDrumLength() {
  const dg = state.drumGrid;
  if (!dg?.data?.lengthEditable) return;
  const beats = Number($("drumMeterBeats")?.value || 4);
  const unit = Number($("drumMeterUnit")?.value || 4);
  const bars = Number($("drumMeterBars")?.value || 4);
  const barTicks = (unit === 8 ? 60 : 120) * beats;
  const newDur = barTicks * bars;
  const pat = dg.data.pattern;
  const dropped = pat.hits.filter((h) => h.tick >= newDur).length;
  if (dropped > 0 && !(await window.showConfirmModal({
    title: "Acortar patrón de batería",
    message: `Acortar a ${bars} compás(es) eliminará ${dropped} golpe(s) fuera del nuevo final.`,
    confirmLabel: "Continuar",
    danger: true,
  }))) return;
  pat.hits = pat.hits.filter((h) => h.tick < newDur);
  pat.duration = newDur;
  pat.meter = { beats, unit };
  renderDrumGrid();
  setDrumGridStatus("Aplicando duración…");
  clearTimeout(dg.timer);
  dg.timer = setTimeout(applyDrumGrid, 100);
}

async function saveDrumBank() {
  const dg = state.drumGrid;
  if (!dg?.data?.bankEditable) return;
  if (!(await window.showConfirmModal({
    title: "Grabar patrón en Flash",
    message: "Esto graba el patrón actual en la memoria Flash de la GP-200 (detené batería y looper antes). No apagues la pedalera hasta que termine.",
    confirmLabel: "Grabar patrón",
    danger: false,
  }))) return;
  const btn = $("btnDrumBankSave");
  if (btn) btn.disabled = true;
  setDrumGridStatus("Grabando Flash…");
  try {
    const res = await api("/api/drum/bank/save", {
      method: "POST",
      body: { slot: dg.data.slot, pattern: dg.data.pattern },
    });
    toast(res.changed ? "Banco de batería guardado y verificado en Flash." : "El patrón ya coincide con la Flash.", "ok");
    setDrumGridStatus("Guardado en Flash", "ok");
  } catch (err) {
    toast(err.message || "Error grabando banco de batería", "error");
    setDrumGridStatus("Error Flash", "err");
  } finally {
    if (btn) btn.disabled = false;
  }
}

/* ==================== NAM TAB ==================== */
async function loadNamSlots() {
  const prof = getFirmwareProfile();
  if (prof === "stock" || prof === "gpsnap") {
    return;
  }
  try {
    $("namStatusBox").textContent = "Leyendo los 32 slots NAM desde la GP-200...";
    const res = await api("/api/nam/slots");
    state.namSlots = res.slots;
    renderNamGrid();
    state.catalog = await api("/api/catalog");
    $("namBadge").textContent = `${state.namSlots.filter((s) => s.used).length}/32`;
    $("namStatusBox").textContent = "32 slots leídos correctamente. Elegí un slot disponible para cargar una captura .nam A2 Lite.";
  } catch (err) {
    $("namStatusBox").textContent = "Error: " + err.message;
    toast(err.message, "error");
  }
}

function syncNamSlotToolbar() {
  const sel = $("namSlotSelect");
  const idx = Number(sel?.value ?? 0);
  const slotObj = state.namSlots.find((s) => s.index === idx);
  const renameIn = $("namRenameInput");
  const renameBtn = $("btnRenameNamSlot");
  const exportBtn = $("btnExportNamSlot");
  if (renameIn && slotObj) {
    renameIn.value = slotObj.name || "";
  }
  if (renameBtn) {
    renameBtn.disabled = !slotObj || !slotObj.used || !slotObj.canLoad;
    renameBtn.title = !slotObj
      ? ""
      : (!slotObj.used ? "Slot vacío" : (!slotObj.canLoad ? `Bloqueado: ${slotObj.reason}` : "Renombrar este slot NAM en la GP-200"));
  }
  if (exportBtn) {
    exportBtn.disabled = !slotObj || !slotObj.used;
  }
}

function clearCachedHardwareSlots() {
  state.namSlots = [];
  state.userIrs = [];
  if ($("namBadge")) $("namBadge").textContent = "0/32";
  if ($("namRenameInput")) $("namRenameInput").value = "";
  if ($("namStatusBox")) $("namStatusBox").textContent = "Conectá tu GP-200 por USB para leer los 32 slots NAM reales.";
  if ($("namGrid")) renderNamGrid();
  try { if (typeof renderUserIrGrid === "function") renderUserIrGrid(); } catch (_) {}
}

function renderNamGrid() {
  const grid = $("namGrid");
  const sel = $("namSlotSelect");
  if (!grid || !sel) return;
  const prevSel = sel.value || "0";
  grid.innerHTML = "";
  sel.innerHTML = "";

  if (!state.namSlots.length) {
    if ($("namRenameInput")) $("namRenameInput").value = "";
    syncNamSlotToolbar();
    return;
  }

  state.namSlots.forEach((s) => {
    const o = document.createElement("option");
    o.value = s.index;
    o.textContent = `${s.slotLabel} · ${s.name || "Vacío"}${s.canLoad ? "" : " (" + s.reason + ")"}`;
    sel.appendChild(o);

    const card = document.createElement("div");
    card.className = "nam-slot" + (s.canLoad ? "" : " locked") + (String(s.index) === String(prevSel) ? " selected" : "");
    card.innerHTML = `
      <div class="nam-slot-num"><span>${s.slotLabel}</span><span class="nam-slot-st ${s.used ? "used" : ""}">${s.used ? "● usado" : (s.canLoad ? "libre" : s.reason)}</span></div>
      <div class="nam-slot-name ${s.used ? "nam-slot-used" : ""}">${escHtml(s.name || "— vacío —")}</div>
    `;
    card.addEventListener("click", () => {
      sel.value = s.index;
      document.querySelectorAll(".nam-slot").forEach((c) => c.classList.remove("selected"));
      card.classList.add("selected");
      syncNamSlotToolbar();
      if (!s.canLoad) toast(`Slot ${s.slotLabel}: ${s.reason} (solo lectura / exportación)`, "ok");
    });
    grid.appendChild(card);
  });
  sel.value = prevSel;
  syncNamSlotToolbar();
}

async function runBackupAllNams(triggerBtn) {
  if (triggerBtn) triggerBtn.disabled = true;
  if ($("namStatusBox")) {
    $("namStatusBox").textContent = "Leyendo todos los modelos NAM instalados en la GP-200... Esperá unos segundos sin desconectar.";
  }
  toast("Leyendo NAMs desde la GP-200...");
  try {
    const res = await api("/api/nam/backup-all", { method: "POST", body: {} });
    if (res.count === 0) {
      if ($("namStatusBox")) $("namStatusBox").textContent = "No se encontraron modelos NAM cargados en la GP-200.";
      toast("No hay NAMs instalados para respaldar", "error");
      return;
    }
    if ($("namStatusBox")) {
      $("namStatusBox").textContent = `¡Listo! ${res.count} NAMs respaldados en ${res.directory} y empaquetados en ${res.zipName}.`;
    }
    toast(`${res.count} NAMs respaldados (${res.zipName})`, "ok");
    await saveUrlWithFolderPicker(
      `/api/nam/backup-zip?name=${encodeURIComponent(res.zipName)}`,
      res.zipName,
      { desc: "Respaldo NAM GP-200 (.zip)", mime: "application/zip", ext: ".zip" }
    );
  } catch (err) {
    if ($("namStatusBox")) $("namStatusBox").textContent = "Error: " + err.message;
    toast(err.message, "error");
  } finally {
    if (triggerBtn) triggerBtn.disabled = false;
  }
}

function fileToBase64(file) {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => resolve(String(reader.result).split(",")[1]);
    reader.onerror = reject;
    reader.readAsDataURL(file);
  });
}

/* ==================== TONE3000 & LOCAL NAM LIBRARY ==================== */
let lastOpenedT3kToneId = null;

function escHtml(s) {
  return String(s ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}
const esc = escHtml;
window.prettyUserPath = function prettyUserPath(p) {
  return String(p || "")
    .replace(/^\/home\/[^/]+(?=\/|$)/i, "~")
    .replace(/^\/Users\/[^/]+(?=\/|$)/i, "~")
    .replace(/^[A-Za-z]:\\Users\\[^\\]+(?=\\|$)/i, "~");
};

async function loadNamLibrary() {
  const list = $("namLibList");
  const onlyCompat = $("namLibOnlyCompat")?.checked ?? true;
  try {
    const res = await api(`/api/nam/library?compatible=${onlyCompat ? 1 : 0}`);
    if ($("namLibDir")) $("namLibDir").textContent = "";
    list.innerHTML = "";
    if (!res.files || !res.files.length) {
      list.innerHTML = `<div class="hint">${onlyCompat
        ? "No hay archivos .nam compatibles con A2 Lite (48 kHz) en la carpeta todavía. Bajá uno desde TONE3000 o guardalo desde arriba."
        : "Tu biblioteca local está vacía. Guardá o descargá capturas .nam acá."}</div>`;
      return;
    }
    res.files.forEach((f) => {
      const row = document.createElement("div");
      row.className = "nam-lib-row";
      row.innerHTML = `
        <div class="nam-lib-info">
          <div>
            <strong>${escHtml(f.filename)}</strong>
            <span class="compat-badge ${f.compatible ? "ok" : "bad"}">${f.compatible ? "✓ A2 LITE 48kHz" : "✕ INCOMPATIBLE"}</span>
          </div>
          <div class="hint">${escHtml(f.detail)} · ${(f.size / 1024).toFixed(1)} KB</div>
        </div>
        <div class="nam-lib-actions">
          <input type="text" class="nam-lib-name-input" maxlength="16" value="${escHtml(f.suggestedName)}" title="Nombre en pantalla GP-200 (máx. 16)">
          <button class="btn ${f.compatible ? "btn-primary" : "btn-ghost"} btn-sm btn-lib-up" ${f.compatible ? "" : "disabled"}>Subir al slot elegido</button>
        </div>
      `;
      const nameIn = row.querySelector(".nam-lib-name-input");
      const upBtn = row.querySelector(".btn-lib-up");
      upBtn.addEventListener("click", async () => {
        const slot = Number($("namSlotSelect").value || 0);
        const name = nameIn.value.trim() || f.suggestedName;
        upBtn.disabled = true;
        $("namStatusBox").textContent = `Subiendo '${name}' desde biblioteca al slot NAM ${String(slot + 1).padStart(2, "0")}... No desconectes la GP-200.`;
        try {
          const r = await api("/api/nam/library/upload-to-device", {
            method: "POST",
            body: { filename: f.filename, slot, name },
          });
          state.namSlots = r.slots;
          renderNamGrid();
          state.catalog = await api("/api/catalog");
          $("namBadge").textContent = `${state.namSlots.filter((s) => s.used).length}/32`;
          $("namStatusBox").textContent = `¡Listo! '${r.name}' subido y verificado byte-a-byte en NAM ${String(slot + 1).padStart(2, "0")} (CRC ${r.crc}).\nBackup previo: ${r.backupFile}`;
          toast(`NAM '${r.name}' cargado en slot ${String(slot + 1).padStart(2, "0")}`, "ok");
        } catch (err) {
          $("namStatusBox").textContent = "Error: " + err.message;
          toast(err.message, "error");
        } finally {
          upBtn.disabled = !f.compatible;
        }
      });
      list.appendChild(row);
    });
  } catch (err) {
    list.innerHTML = `<div class="hint">Error leyendo biblioteca local: ${escHtml(err.message)}</div>`;
  }
}

async function loadT3kStatus(autoOpenSelected = false) {
  try {
    const st = await api("/api/tone3000/status");
    const pill = $("t3kConnPill");
    if (st.connected) {
      pill.textContent = "CONECTADO · NAM A2";
      pill.style.background = "var(--fg)";
      pill.style.color = "var(--ink)";
      $("btnT3kDisconnect").classList.remove("hidden");
    } else if (st.hasKey) {
      pill.textContent = "KEY GUARDADA";
      pill.style.background = "";
      pill.style.color = "";
      $("btnT3kDisconnect").classList.add("hidden");
    } else {
      pill.textContent = "SIN CONECTAR";
      pill.style.background = "";
      pill.style.color = "";
      $("btnT3kDisconnect").classList.add("hidden");
    }
    if (st.hasKey && !$("t3kKeyInput").value) {
      $("t3kKeyInput").placeholder = "Clave guardada (oculta)";
    }
    if (autoOpenSelected && st.connected && st.lastSelectedToneId && st.lastSelectedToneId !== lastOpenedT3kToneId) {
      lastOpenedT3kToneId = st.lastSelectedToneId;
      await openT3kModels(st.lastSelectedToneId);
    }
  } catch (err) {
    $("t3kStatusBox").textContent = "Error leyendo estado TONE3000: " + err.message;
  }
}

async function startT3kOauth(prompt = null) {
  try {
    const gear = $("t3kGear").value;
    const res = await api("/api/tone3000/oauth-start", { method: "POST", body: { prompt, gear } });
    window.open(res.authorizeUrl, "t3k_oauth", "width=560,height=740");
    $("t3kStatusBox").textContent = "Se abrió TONE3000 para autorizar / elegir captura NAM Architecture 2. Apenas confirmes, vuelve solo acá.";
  } catch (err) {
    $("t3kStatusBox").textContent = err.message;
    toast(err.message, "error");
  }
}

async function browseT3k(mode = "trending") {
  const q = $("t3kQuery").value.trim();
  const gear = $("t3kGear").value;
  if (mode === "search" && !q) {
    return toast("Escribí qué ampli o pedal querés buscar", "error");
  }
  $("t3kStatusBox").textContent = `Consultando TONE3000 (${mode}${q ? `: "${q}"` : ""})${$("t3kOnlyLite")?.checked ? " · Solo NAM A2 Lite" : " · Todos los resultados"}...`;
  const grid = $("t3kResults");
  grid.innerHTML = "";
  try {
    const onlyLite = $("t3kOnlyLite")?.checked ? "1" : "0";
    const params = new URLSearchParams({ mode, query: q, gear, page: "1", only_lite: onlyLite });
    const res = await api(`/api/tone3000/browse?${params.toString()}`);
    if (!res.tones || !res.tones.length) {
      $("t3kStatusBox").textContent = "No aparecieron resultados para esa búsqueda. Probá desactivar el filtro 'Solo NAM A2 Lite' o usar otro nombre.";
      return;
    }
    $("t3kStatusBox").textContent = `Encontrados ${res.tones.length} resultados en TONE3000. Hacé clic en "Ver modelos" para instalar en tu GP-200.`;
    res.tones.forEach((t) => {
      const card = document.createElement("div");
      card.className = "t3k-item";
      card.innerHTML = `
        <div>
          <div class="t3k-item-title">${escHtml(t.title)}</div>
          <div class="t3k-item-meta">
            ${t.gear ? `<span>${escHtml(t.gear.toUpperCase())}</span>` : ""}
            ${t.make ? `<span>· ${escHtml(t.make)}</span>` : ""}
            ${t.creator ? `<span>· @${escHtml(t.creator)}</span>` : ""}
            ${t.modelsCount ? `<span>· ${t.modelsCount} modelos</span>` : ""}
          </div>
          ${t.description ? `<div class="t3k-item-desc">${escHtml(t.description)}</div>` : ""}
        </div>
        <div class="t3k-item-foot">
          <a class="btn btn-ghost btn-sm" href="${escHtml(t.url)}" target="_blank" rel="noopener">Web ↗</a>
          <button class="btn btn-primary btn-sm btn-open-models">Ver modelos .nam</button>
        </div>
      `;
      card.querySelector(".btn-open-models").addEventListener("click", () => openT3kModels(t.id));
      const descEl = card.querySelector(".t3k-item-desc");
      if (descEl && t.description) autoTranslateT3kEl(descEl, t.description);
      grid.appendChild(card);
    });
  } catch (err) {
    $("t3kStatusBox").textContent = "Error TONE3000: " + err.message;
    toast(err.message, "error");
  }
}

const _t3kTransCache = new Map();
async function autoTranslateT3kEl(el, text) {
  // Direct browser fetch to translate.googleapis.com is blocked by CORS from localhost; keep original capture notes cleanly.
  void el;
  void text;
}

async function openT3kModels(toneId) {
  const box = $("t3kModelsBox");
  const onlyLite = $("t3kOnlyLite").checked;
  box.classList.remove("hidden");
  box.innerHTML = `<div class="hint">Cargando modelos .nam del tono #${escHtml(toneId)}...</div>`;
  try {
    const res = await api(`/api/tone3000/models?tone_id=${encodeURIComponent(toneId)}&only_lite=${onlyLite ? 1 : 0}`);
    const t = res.tone;
    box.innerHTML = `
      <div class="card-head" style="margin-bottom:6px;">
        <div>
          <h3>${escHtml(t.title)}</h3>
          <div class="subtitle">${t.creator ? `@${escHtml(t.creator)} · ` : ""}${escHtml(t.gear || "NAM A2")} · ${res.models.length} modelo(s)</div>
        </div>
        <div class="row-gap">
          <a class="btn btn-ghost btn-sm" href="${escHtml(t.url)}" target="_blank" rel="noopener">Abrir en TONE3000 ↗</a>
          <button class="btn btn-ghost btn-sm" id="btnCloseT3kModels">✕ Cerrar</button>
        </div>
      </div>
      <div id="t3kModelsList"></div>
    `;
    box.querySelector("#btnCloseT3kModels").addEventListener("click", () => box.classList.add("hidden"));
    const mList = box.querySelector("#t3kModelsList");
    if (!res.models.length) {
      mList.innerHTML = `<div class="hint">Este tono no trae modelos Architecture 2 publicados en el feed.</div>`;
      return;
    }
    res.models.forEach((m) => {
      const row = document.createElement("div");
      row.className = "t3k-model-row";
      const badgeTxt = m.isIr ? "CAB / IR" : (m.likelyA2Lite ? "NAM A2 LITE" : (m.size || "NAM → SnapTone"));
      const badgeCls = m.isIr ? "ok" : (m.likelyA2Lite ? "ok" : "");
      row.innerHTML = `
        <div>
          <strong>${escHtml(m.name)}</strong>
          <span class="compat-badge ${badgeCls}">${escHtml(badgeTxt)}</span>
        </div>
        <button class="btn btn-primary btn-sm btn-dl-model">Instalar en GP-200</button>
      `;
      const btn = row.querySelector(".btn-dl-model");
      btn.addEventListener("click", async () => {
        openSmartUploadDestinationModal({
          title: m.name,
          isIr: !!m.isIr,
          isA2Lite: !!m.likelyA2Lite,
          gear: m.gear || t.gear || "",
          onSelect: async (targetBlock, slotIdx) => {
            btn.disabled = true;
            btn.textContent = "Descargando e instalando...";
            try {
              const dl = await api("/api/tone3000/download", {
                method: "POST",
                body: { modelUrl: m.modelUrl, filename: m.name, toneTitle: t.title, targetBlock, slot: slotIdx },
              });
              const targetLabel = targetBlock === "ir" ? `IR ${String(slotIdx + 1).padStart(2, "0")}` : (targetBlock === "nam" ? `NAM ${String(slotIdx + 1).padStart(2, "0")}` : `SnapTone (${targetBlock.toUpperCase()} #${slotIdx + 1})`);
              const shortName = String(m.name || t.title || dl.filename || "TONE").replace(/\.[^.]+$/, "").slice(0, 16);
              if (state.connected && targetBlock === "nam") {
                await api("/api/nam/library/upload-to-device", {
                  method: "POST",
                  body: { filename: dl.filename, slot: slotIdx, name: shortName },
                });
                $("t3kStatusBox").textContent = `✓ Instalado en ${targetLabel}: ${dl.filename}`;
                toast(`✓ Instalado en ${targetLabel}: ${shortName}`, "ok");
                if (typeof refreshNamSlots === "function") refreshNamSlots().catch(() => {});
              } else if (state.connected && targetBlock === "ir") {
                await api("/api/ir/library/upload-to-device", {
                  method: "POST",
                  body: { filename: dl.filename, slot: slotIdx, name: shortName },
                });
                $("t3kStatusBox").textContent = `✓ Instalado en ${targetLabel}: ${dl.filename}`;
                toast(`✓ Instalado en ${targetLabel}: ${shortName}`, "ok");
                if (typeof refreshIrSlots === "function") refreshIrSlots().catch(() => {});
              } else {
                $("t3kStatusBox").textContent = `✓ Guardado para ${targetLabel}: ${dl.filename}\n${dl.message || ""}`;
                toast(`✓ Listo para ${targetLabel}: ${dl.filename}`, "ok");
              }
              await loadNamLibrary();
            } catch (err) {
              toast(err.message, "error");
            } finally {
              btn.disabled = false;
              btn.textContent = "Instalar en GP-200";
            }
          },
        });
      });
      mList.appendChild(row);
    });
    box.scrollIntoView({ behavior: "smooth", block: "nearest" });
  } catch (err) {
    box.innerHTML = `<div class="hint">Error cargando modelos: ${escHtml(err.message)}</div>`;
  }
}

function openSmartUploadDestinationModal({ title, isIr, isA2Lite, gear, onSelect }) {
  document.getElementById("smartUploadDestModal")?.remove();
  const bd = document.createElement("div");
  bd.id = "smartUploadDestModal";
  bd.className = "modal-backdrop";
  bd.style.zIndex = "130";

  const choices = [];
  if (isIr) {
    choices.push({ id: "ir", title: "Bloque CAB · Slots IR (01–20)", desc: "Captura de cabina / IR: solo se carga en el apartado de IRs.", slots: 20, prefix: "IR", recommended: true });
  } else {
    if (isA2Lite) {
      choices.push({ id: "nam", title: "Bloque NAM (Slots 01–32)", desc: "Compatible nativo NAM A2 Lite 48kHz en tu GP-200.", slots: 32, prefix: "NAM", recommended: true });
    }
    const isPedal = /pedal|od|dist|fuzz|drive/i.test(`${gear} ${title}`);
    choices.push({
      id: isPedal ? "dst" : "amp",
      title: isPedal ? "Bloque DST · SnapTone (1–5)" : "Bloque AMP · SnapTone (1–5)",
      desc: isA2Lite ? "Conversión automática a SnapTone para usar en bloque AMP/DST." : "No es NAM A2 Lite: el bloque NAM solo acepta A2 Lite. Se convierte automáticamente a SnapTone.",
      slots: 5,
      prefix: "SnapTone",
      recommended: !isA2Lite,
    });
    if (!isPedal) {
      choices.push({
        id: "dst",
        title: "Bloque DST · SnapTone (1–5)",
        desc: "Conversión automática a SnapTone en el bloque de distorsión/overdrive.",
        slots: 5,
        prefix: "SnapTone",
        recommended: false,
      });
    }
  }

  let selectedTarget = choices[0];
  bd.innerHTML = `
    <div class="modal glass-card" style="max-width:500px;width:92vw;">
      <div class="card-head" style="margin-bottom:10px;">
        <div>
          <span class="eyebrow">CARGAR EN LA GP-200</span>
          <h2 style="margin:2px 0 0;font-size:16px;">${escHtml(title)}</h2>
        </div>
        <button type="button" class="btn btn-ghost btn-sm" id="btnCloseSmartDest">✕</button>
      </div>
      ${!isIr && !isA2Lite ? `<div class="hint" style="margin-bottom:10px;padding:8px 10px;border-radius:10px;background:rgba(245,158,11,0.12);border:1px solid rgba(245,158,11,0.35);color:#fde68a;">${uiIco("alert")} El bloque <strong>NAM</strong> solo acepta <strong>NAM A2 Lite</strong>. Esta captura se convertirá automáticamente a <strong>SnapTone</strong>.</div>` : ""}
      <div id="smartDestChoices" style="display:flex;flex-direction:column;gap:8px;margin-bottom:12px;"></div>
      <div class="row-gap" style="justify-content:space-between;align-items:center;">
        <label style="font-size:12px;color:var(--grey);">Slot destino:
          <select id="smartDestSlot" style="margin-left:6px;"></select>
        </label>
        <button type="button" class="btn btn-primary" id="btnConfirmSmartDest">Cargar en pedalera</button>
      </div>
    </div>
  `;
  document.body.appendChild(bd);

  const listEl = bd.querySelector("#smartDestChoices");
  const slotSel = bd.querySelector("#smartDestSlot");
  const populateSlots = (ch) => {
    slotSel.innerHTML = Array.from({ length: ch.slots }, (_, i) =>
      `<option value="${i}">${ch.prefix} ${String(i + 1).padStart(2, "0")}</option>`
    ).join("");
  };
  const renderChoices = () => {
    listEl.innerHTML = "";
    choices.forEach((ch) => {
      const btn = document.createElement("button");
      btn.type = "button";
      const active = selectedTarget.id === ch.id;
      btn.style.cssText = `width:100%;text-align:left;padding:10px 12px;border-radius:12px;cursor:pointer;border:1.5px solid ${active ? "var(--accent, #22c55e)" : "var(--s3)"};background:${active ? "color-mix(in srgb, var(--accent, #22c55e) 14%, var(--s1))" : "var(--bg)"};color:var(--fg);`;
      btn.innerHTML = `<div style="font-weight:800;font-size:13px;">${escHtml(ch.title)} ${ch.recommended ? `<span class="compat-badge ok" style="margin-left:6px;">RECOMENDADO</span>` : ""}</div><div class="hint" style="margin-top:3px;">${escHtml(ch.desc)}</div>`;
      btn.addEventListener("click", () => { selectedTarget = ch; populateSlots(ch); renderChoices(); });
      listEl.appendChild(btn);
    });
  };
  populateSlots(selectedTarget);
  renderChoices();

  bd.querySelector("#btnCloseSmartDest").addEventListener("click", () => bd.remove());
  bd.addEventListener("click", (e) => { if (e.target === bd) bd.remove(); });
  bd.querySelector("#btnConfirmSmartDest").addEventListener("click", () => {
    const slotIdx = Number(slotSel.value) || 0;
    const targetId = selectedTarget.id;
    bd.remove();
    if (onSelect) onSelect(targetId, slotIdx);
  });
}

// Wire clean direct Capture (.nam) & IR (.wav) upload buttons + discreet TONE3000 auth toggle
document.getElementById("btnToggleT3kAuth")?.addEventListener("click", () => {
  document.getElementById("t3kAuthBarWrap")?.classList.toggle("hidden");
});
document.getElementById("btnQuickLoadCapture")?.addEventListener("click", () => document.getElementById("quickCaptureInput")?.click());
document.getElementById("btnQuickLoadIr")?.addEventListener("click", () => document.getElementById("quickIrInput")?.click());

document.getElementById("quickCaptureInput")?.addEventListener("change", async (e) => {
  const f = e.target.files?.[0];
  e.target.value = "";
  if (!f) return;
  const txt = await f.text().catch(() => "");
  const isA2Lite = /lite/i.test(f.name) || (/"architecture"\s*:\s*"WaveNet"/i.test(txt) && txt.length < 40000);
  openSmartUploadDestinationModal({
    title: f.name,
    isIr: false,
    isA2Lite,
    gear: "",
    onSelect: async (targetBlock, slotIdx) => {
      try {
        const shortName = f.name.replace(/\.[^.]+$/, "").replace(/[^A-Za-z0-9 _-]/g, "").slice(0, 16) || "CAPTURE";
        if (targetBlock === "nam") {
          if (!isA2Lite && window.LiveStudioNamConverter) {
            toast(`Destilando '${shortName}' a NAM A2 Lite (~12 s)...`, "ok");
            const conv = await window.LiveStudioNamConverter.convertToA2Lite({ namText: txt, quality: "fast" });
            await api("/api/nam/upload", { method: "POST", body: { slot: slotIdx, name: shortName, contentBase64: conv.namBase64, filename: f.name } });
            toast(`✓ '${shortName}' destilado (ESR ${conv.valEsr.toFixed(3)}) y cargado en NAM ${String(slotIdx + 1).padStart(2, "0")}`, "ok");
          } else {
            const bytes = new TextEncoder().encode(txt);
            let bin = "";
            for (let i = 0; i < bytes.length; i++) bin += String.fromCharCode(bytes[i]);
            await api("/api/nam/upload", { method: "POST", body: { slot: slotIdx, name: shortName, contentBase64: btoa(bin), filename: f.name } });
            toast(`✓ Captura '${shortName}' cargada en NAM ${String(slotIdx + 1).padStart(2, "0")}`, "ok");
          }
          await loadNamSlots?.();
        } else if (window.LiveStudioNamConverter) {
          const stSlot = targetBlock === "dst" ? (5 + (slotIdx % 5)) : (slotIdx % 5);
          toast(`Convirtiendo '${shortName}' a SnapTone GP-200...`, "ok");
          const conv = await window.LiveStudioNamConverter.convertToSnapTone({ namText: txt });
          await api("/api/snaptone/upload", { method: "POST", body: { slot: stSlot, name: shortName.slice(0, 15), blobBase64: conv.blobBase64 } });
          toast(`✓ '${shortName}' convertido y cargado en ${targetBlock.toUpperCase()} SnapTone #${(slotIdx % 5) + 1}`, "ok");
        } else {
          toast(`✓ Captura '${shortName}' lista para ${targetBlock.toUpperCase()} SnapTone #${slotIdx + 1}`, "ok");
        }
      } catch (err) { toast(err.message, "error"); }
    },
  });
});

document.getElementById("quickIrInput")?.addEventListener("change", async (e) => {
  const f = e.target.files?.[0];
  e.target.value = "";
  if (!f) return;
  openSmartUploadDestinationModal({
    title: f.name,
    isIr: true,
    isA2Lite: false,
    gear: "cab",
    onSelect: async (_targetBlock, slotIdx) => {
      try {
        const shortName = f.name.replace(/\.[^.]+$/, "").replace(/[^A-Za-z0-9 _-]/g, "").slice(0, 16) || "USER_IR";
        const buf = await f.arrayBuffer();
        const b64 = btoa(String.fromCharCode(...new Uint8Array(buf)));
        await api("/api/ir/upload", { method: "POST", body: { slot: slotIdx, name: shortName, wavBase64: b64, filename: f.name } });
        toast(`✓ IR '${shortName}' cargado en IR ${String(slotIdx + 1).padStart(2, "0")}`, "ok");
        await loadIrSlots?.();
      } catch (err) { toast(err.message, "error"); }
    },
  });
});

/* ==================== OFFLINE PRESETS LIBRARY ==================== */
let _offlineLibCache = [];

function formatOfflineTime(mtime) {
  if (!mtime) return "";
  const d = new Date(mtime * 1000);
  if (isNaN(d.getTime())) return "";
  const now = new Date();
  const hhmm = d.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
  const sameDay = d.toDateString() === now.toDateString();
  if (sameDay) return `Hoy ${hhmm}`;
  const yest = new Date(now.getTime() - 86400000);
  if (d.toDateString() === yest.toDateString()) return `Ayer ${hhmm}`;
  return d.toLocaleDateString([], { day: "2-digit", month: "2-digit" });
}

function buildOfflineSlotOptions() {
  let slotOpts = "";
  for (let i = 0; i < 256; i++) {
    const nm = state.presetNames[String(i)];
    slotOpts += `<option value="${i}">${slotLabel(i)}${nm ? " · " + escHtml(nm.slice(0, 14)) : ""}</option>`;
  }
  return slotOpts;
}

function renderOfflineLibraryCards(query = "") {
  const list = $("offlineLibList");
  const countEl = $("offlineLibCount");
  if (!list) return;
  const q = (query || "").trim().toLowerCase();
  const filtered = q
    ? _offlineLibCache.filter((p) => {
        const hay = `${p.name || ""} ${p.amp || ""} ${p.filename || ""} ${(p.activeFamilies || []).join(" ")}`.toLowerCase();
        return hay.includes(q);
      })
    : _offlineLibCache;

  if (countEl) {
    countEl.textContent = q && _offlineLibCache.length
      ? `${filtered.length} / ${_offlineLibCache.length}`
      : String(_offlineLibCache.length);
  }

  list.innerHTML = "";
  if (!_offlineLibCache.length) {
    list.innerHTML = `
      <div class="offline-empty-state">
        <strong>Todavía no tenés presets offline</strong>
        <span class="hint">Tocá <b>＋ Crear desde cero</b>, cloná tu sonido actual o importá un archivo <code>.prst</code> / <code>.json</code> para editar aunque la GP-200 no esté enchufada.</span>
      </div>`;
    return;
  }
  if (!filtered.length) {
    list.innerHTML = `
      <div class="offline-empty-state">
        <strong>Sin resultados para "${escHtml(query.trim())}"</strong>
        <span class="hint">Probá buscando por nombre, ampli o tipo de efecto (ej: AMP, DLY, RVB).</span>
      </div>`;
    return;
  }

  const hwOnline = Boolean(state.device?.connected && !state.device?.offlineMode);
  const activeOfflineFile = state.device?.offlineMode ? state.device?.offlineFilename : null;

  filtered.forEach((p) => {
    const card = document.createElement("div");
    card.className = "offline-card";
    if (activeOfflineFile && activeOfflineFile === p.filename) {
      card.style.borderColor = "var(--accent, var(--red))";
    }

    const fams = Array.isArray(p.activeFamilies) ? p.activeFamilies : [];
    const chipsHtml = fams.length
      ? fams.map((fam) => {
          const col = FAMILY_ACCENT[fam] || "#94a3b8";
          return `<span class="off-fam-chip" style="border-color:${col}66;color:${col};background:${col}18">${escHtml(fam)}</span>`;
        }).join("")
      : `<span class="hint" style="font-size:11px;">Cadena en bypass</span>`;

    const when = formatOfflineTime(p.mtime);

    card.innerHTML = `
      <div class="offline-card-top">
        <div class="offline-card-title">
          <strong>${escHtml(p.name)}</strong>
          ${p.hasNam ? `<span class="compat-badge ok">NAM A2</span>` : ""}
          ${p.dualChain ? `<span class="badge">DUAL</span>` : ""}
        </div>
        ${when ? `<span class="hint" style="font-size:11px;white-space:nowrap;">${escHtml(when)}</span>` : ""}
      </div>
      <div class="offline-card-sub">
        <span class="badge">${escHtml(p.amp || "Sin ampli")}</span>
        <span class="hint" style="font-size:11.5px;">Vol ${p.volume ?? 50} · ${p.tempo ?? 120} BPM</span>
      </div>
      <div class="offline-card-chips">${chipsHtml}</div>
      <div class="offline-card-actions">
        <button class="btn btn-primary btn-sm btn-off-open" style="flex:1;">${uiIco("edit")} Editar</button>
        <button class="btn btn-ghost btn-sm btn-off-live" title="${hwOnline ? "Probar ahora mismo en la GP-200 sin sobrescribir ningún slot" : "Conectá la GP-200 por USB para probarlo en vivo"}">▶ Probar</button>
        <button class="btn btn-ghost btn-sm btn-off-toggle-flash" title="Elegir un slot de la GP-200 y grabarlo">${uiIco("save")} Grabar ▾</button>
        <button class="btn btn-ghost btn-sm btn-off-export" title="Exportar archivo .prst eligiendo carpeta">${uiIco("download")}</button>
        <button class="btn btn-ghost btn-sm btn-del-soft btn-off-del" title="Eliminar preset de la biblioteca">${uiIco("trash")}</button>
      </div>
      <div class="offline-flash-bar hidden">
        <select class="offline-slot-sel" title="Slot destino en la GP-200"></select>
        <button class="btn btn-accent btn-sm btn-off-flash">Grabar</button>
      </div>
    `;

    card.querySelector(".btn-off-open").addEventListener("click", async () => {
      try {
        if (!state.catalog) state.catalog = await api("/api/catalog");
        state.device = await api("/api/offline/enter", { method: "POST", body: { mode: "open", filename: p.filename } });
        renderAll();
        switchTab("editor");
        toast(`Editando offline: ${p.name}`, "ok");
      } catch (err) { toast(err.message, "error"); }
    });

    card.querySelector(".btn-off-live").addEventListener("click", async () => {
      toast(`Enviando '${p.name}' en vivo a la GP-200...`);
      try {
        state.device = await api("/api/offline/push", { method: "POST", body: { filename: p.filename } });
        renderAll();
        switchTab("editor");
        toast(`'${p.name}' sonando en vivo en la GP-200`, "ok");
      } catch (err) { toast(err.message, "error"); }
    });

    const flashBar = card.querySelector(".offline-flash-bar");
    const slotSel = card.querySelector(".offline-slot-sel");
    const toggleFlashBtn = card.querySelector(".btn-off-toggle-flash");
    toggleFlashBtn.addEventListener("click", () => {
      const opening = flashBar.classList.contains("hidden");
      if (opening && !slotSel.options.length) {
        slotSel.innerHTML = buildOfflineSlotOptions();
        slotSel.value = String(state.currentSlot || 0);
      }
      flashBar.classList.toggle("hidden", !opening);
      toggleFlashBtn.innerHTML = opening ? "✕ Cerrar" : `${uiIco("save")} Grabar ▾`;
    });

    card.querySelector(".btn-off-flash").addEventListener("click", async () => {
      const slot = Number(slotSel.value);
      if (!(await window.showConfirmModal({
        title: "Guardar preset en GP-200",
        message: `Se grabará «${p.name}» en el slot ${slotLabel(slot)} de tu GP-200. Se guarda un backup automático del slot previo.`,
        confirmLabel: "Grabar en slot",
        danger: false,
      }))) return;
      toast(`Grabando '${p.name}' en ${slotLabel(slot)}...`);
      try {
        state.device = await api("/api/offline/push", { method: "POST", body: { filename: p.filename, saveSlot: slot } });
        renderAll();
        switchTab("editor");
        toast(`'${p.name}' grabado en ${slotLabel(slot)}`, "ok");
      } catch (err) { toast(err.message, "error"); }
    });

    card.querySelector(".btn-off-export")?.addEventListener("click", async () => {
      try {
        await saveUrlWithFolderPicker(
          `/api/presets/download-file?collection=offline&filename=${encodeURIComponent(p.filename)}`,
          p.filename,
          { desc: "Preset GP-200 (.prst)", mime: "application/octet-stream", ext: ".prst" }
        );
      } catch (err) { toast(err.message, "error"); }
    });

    card.querySelector(".btn-off-del")?.addEventListener("click", async () => {
      const ok = await window.showConfirmModal({
        title: "Eliminar preset guardado",
        message: "Se borrará este archivo .prst de tu biblioteca local y no se puede deshacer.",
        detail: `${p.name} · ${p.amp || "Sin ampli"} (${p.filename})`,
        confirmLabel: "Eliminar preset",
        cancelLabel: "Cancelar",
        danger: true,
      });
      if (!ok) return;
      try {
        const res = await api("/api/offline/delete", { method: "POST", body: { filename: p.filename } });
        _offlineLibCache = res.list || _offlineLibCache.filter((x) => x.filename !== p.filename);
        if (state.device?.offlineMode && state.device?.offlineFilename === p.filename) {
          state.device.offlineFilename = null;
        }
        renderOfflineLibraryCards($("offlineLibSearch")?.value || "");
        toast(`Preset "${p.name}" eliminado`, "ok");
      } catch (err) { toast(err.message, "error"); }
    });

    list.appendChild(card);
  });
}

async function loadOfflineLibrary() {
  const list = $("offlineLibList");
  if (!list) return;
  try {
    const res = await api("/api/offline/list");
    if ($("offlineLibDir")) $("offlineLibDir").textContent = "";
    _offlineLibCache = res.presets || [];
    renderOfflineLibraryCards($("offlineLibSearch")?.value || "");
  } catch (err) {
    list.innerHTML = `<div class="offline-empty-state"><strong>Error leyendo presets offline</strong><span class="hint">${escHtml(err.message)}</span></div>`;
  }
}

async function enterOfflineStudio(mode = "new", filename = null) {
  try {
    resetToneHistory();
    if (!state.catalog) state.catalog = await api("/api/catalog");
    state.device = await api("/api/offline/enter", { method: "POST", body: { mode, filename } });
    renderAll();
    switchTab("editor");
    toast(mode === "clone" ? "Preset clonado a Modo Offline Studio" : "Modo Offline Studio activo", "ok");
  } catch (err) { toast(err.message, "error"); }
}

async function saveCurrentOfflinePreset() {
  const name = $("presetName").value.trim() || state.device?.preset?.name || "Offline Preset";
  try {
    const res = await api("/api/offline/save", { method: "POST", body: { name } });
    if (state.device?.offlineMode) {
      state.device.offlineFilename = res.filename;
      state.device.preset.name = res.name;
      renderAll();
    }
    toast(`Guardado offline: ${res.filename}`, "ok");
    loadOfflineLibrary();
  } catch (err) { toast(err.message, "error"); }
}

/* ==================== USER IR MANAGER & FREQUENCY CURVE ==================== */
async function loadUserIrs() {
  try {
    const res = await api("/api/ir/slots");
    state.userIrs = res.slots || [];
    renderIrGrid();
  } catch (err) {
    $("irStatusBox").textContent = "Error leyendo User IRs: " + err.message;
  }
}

function renderIrGrid() {
  const grid = $("irGrid");
  const sel = $("irSlotSelect");
  if (!grid || !sel) return;
  const prev = sel.value || "0";
  grid.innerHTML = "";
  sel.innerHTML = "";
  state.userIrs.forEach((ir) => {
    const o = document.createElement("option");
    o.value = ir.slot;
    o.textContent = `${ir.label} · ${ir.name || "Vacío"}`;
    sel.appendChild(o);

    const card = document.createElement("div");
    card.className = "nam-slot" + (String(ir.slot) === String(prev) ? " selected" : "");
    card.innerHTML = `
      <div class="nam-slot-num"><span>${ir.label}</span><span>${ir.used ? "ocupado" : "libre"}</span></div>
      <div class="nam-slot-name ${ir.used ? "nam-slot-used" : ""}">${escHtml(ir.name || "— vacío —")}</div>
    `;
    card.addEventListener("click", () => {
      sel.value = ir.slot;
      if (ir.name) $("irNameInput").value = ir.name;
      grid.querySelectorAll(".nam-slot").forEach((c) => c.classList.remove("selected"));
      card.classList.add("selected");
    });
    grid.appendChild(card);
  });
  sel.value = prev;
}

function drawIrCurveSvg(curve) {
  if (curve && curve.length) state.lastIrCurve = curve;
  const svg = $("irCurveSvg");
  if (!svg) return;
  const W = 600, H = 135, padX = 24, padY = 14;
  const minLog = Math.log10(25), maxLog = Math.log10(20000);
  const xOf = (f) => padX + ((Math.log10(Math.max(25, Math.min(20000, f))) - minLog) / (maxLog - minLog)) * (W - 2 * padX);
  const yOf = (db) => padY + ((0 - Math.max(-48, Math.min(0, db))) / 48) * (H - 2 * padY - 12);

  let grid = "";
  for (const f of [50, 100, 250, 500, 1000, 2000, 5000, 10000]) {
    const x = xOf(f);
    grid += `<line x1="${x}" y1="${padY}" x2="${x}" y2="${H - 18}" stroke="rgba(148,163,184,0.12)"/>`;
    grid += `<text x="${x}" y="${H - 4}" fill="#777" font-size="9" text-anchor="middle">${f >= 1000 ? (f / 1000) + "k" : f}</text>`;
  }
  for (const db of [-36, -24, -12, 0]) {
    const y = yOf(db);
    grid += `<line x1="${padX}" y1="${y}" x2="${W - padX}" y2="${y}" stroke="rgba(148,163,184,0.12)"/>`;
  }
  if (!curve || !curve.length) {
    svg.innerHTML = grid;
    return;
  }
  const pts = curve.map((c) => `${xOf(c.hz).toFixed(1)},${yOf(c.db).toFixed(1)}`);
  const baseY = yOf(-48).toFixed(1);
  const area = `${xOf(curve[0].hz).toFixed(1)},${baseY} ${pts.join(" ")} ${xOf(curve[curve.length - 1].hz).toFixed(1)},${baseY}`;
  const isLight = isLightTheme();
  const col = currentAccentHex();
  svg.innerHTML = `
    <defs><linearGradient id="irGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="${col}" stop-opacity="0.28"/>
      <stop offset="100%" stop-color="${col}" stop-opacity="0.02"/>
    </linearGradient></defs>
    ${grid}
    <polygon points="${area}" fill="url(#irGrad)"/>
    <polyline points="${pts.join(" ")}" fill="none" stroke="${col}" stroke-width="2" stroke-linejoin="round"/>
  `;
}

/* ==================== UNDO / REDO, A/B COMPARE, AUTO-SYNC & TAP TEMPO ==================== */
function capturePresetDiffState(p) {
  if (!p) return null;
  const dc = state.device?.dualChain;
  return {
    name: p.name || "",
    volume: Number(p.volume ?? 50),
    tempo: Number(p.tempo ?? 120),
    chain: [...p.chain],
    dualChain: dc ? {
      enabled: !!dc.enabled,
      start: Number(dc.start ?? 0),
      split: Number(dc.split ?? 0),
      end: Number(dc.end ?? 0),
      blend: Number(dc.blend ?? 50),
      align: Number(dc.align ?? 0),
      inverted: !!dc.inverted,
    } : null,
    effects: p.effects.map((e) => ({
      module: e.module,
      family: e.family,
      ordinal: e.ordinal,
      enabled: !!e.enabled,
      parameters: (e.parameters || []).map((v) => (v === null || v === undefined ? 0 : Number(v))),
    })),
  };
}

function updateUndoButtons() {
  if ($("btnUndo")) $("btnUndo").disabled = state.undoStack.length === 0;
  if ($("btnRedo")) $("btnRedo").disabled = state.redoStack.length === 0;
}

function pushUndoSnapshot() {
  const snap = capturePresetDiffState(state.device?.preset);
  if (!snap) return;
  const serialized = JSON.stringify(snap);
  if (state.undoStack.length && state.undoStack[state.undoStack.length - 1]._key === serialized) return;
  snap._key = serialized;
  state.undoStack.push(snap);
  if (state.undoStack.length > 25) state.undoStack.shift();
  state.redoStack = [];
  updateUndoButtons();
}

async function applyPresetDiffState(targetSnap) {
  const cur = state.device?.preset;
  if (!cur || !targetSnap) return;
  for (let m = 0; m < 11; m++) {
    const a = cur.effects[m];
    const b = targetSnap.effects[m];
    const sameAlgo = a.family === b.family && a.ordinal === b.ordinal;
    const sameEnabled = !!a.enabled === !!b.enabled;
    const checkSlots = (a.paramDefs || []).map((pd) => pd.slot);
    const sameParams = checkSlots.every((s) => Math.abs((a.parameters[s] ?? 0) - (b.parameters[s] ?? 0)) < 0.001);
    if (!sameAlgo || !sameEnabled || !sameParams) {
      state.device = await api("/api/effect/paste", {
        method: "POST",
        body: {
          module: m,
          family: b.family,
          ordinal: b.ordinal,
          enabled: b.enabled,
          parameters: b.parameters,
        },
      });
    }
  }
  if (JSON.stringify(state.device.preset.chain) !== JSON.stringify(targetSnap.chain)) {
    state.device = await api("/api/chain/order", { method: "POST", body: { order: targetSnap.chain } });
  }
  const genChanged =
    (targetSnap.name != null && state.device.preset.name !== targetSnap.name) ||
    (targetSnap.volume != null && Number(state.device.preset.volume) !== Number(targetSnap.volume)) ||
    (targetSnap.tempo != null && Number(state.device.preset.tempo) !== Number(targetSnap.tempo));
  if (genChanged) {
    state.device = await api("/api/preset/general", {
      method: "POST",
      body: { name: targetSnap.name, volume: targetSnap.volume, tempo: targetSnap.tempo },
    });
  }
  if (targetSnap.dualChain && state.device?.dualChain) {
    const curDc = state.device.dualChain;
    const tDc = targetSnap.dualChain;
    const dcDiff =
      !!curDc.enabled !== !!tDc.enabled ||
      Number(curDc.start) !== Number(tDc.start) ||
      Number(curDc.split) !== Number(tDc.split) ||
      Number(curDc.end) !== Number(tDc.end) ||
      Math.abs(Number(curDc.blend ?? 50) - Number(tDc.blend ?? 50)) > 0.1 ||
      Number(curDc.align ?? 0) !== Number(tDc.align ?? 0) ||
      !!curDc.inverted !== !!tDc.inverted;
    if (dcDiff) {
      try {
        state.device = await api("/api/chain/dual", { method: "POST", body: tDc });
      } catch (_) {}
    }
  }
  rememberSnapshot(state.device);
  renderAll();
}

async function performUndo() {
  if (!state.undoStack.length) return;
  const cur = capturePresetDiffState(state.device?.preset);
  const prev = state.undoStack.pop();
  if (cur) state.redoStack.push(cur);
  updateUndoButtons();
  try {
    await applyPresetDiffState(prev);
    toast("Deshecho (Ctrl+Z)", "ok");
  } catch (err) { toast(err.message, "error"); }
}

async function performRedo() {
  if (!state.redoStack.length) return;
  const cur = capturePresetDiffState(state.device?.preset);
  const next = state.redoStack.pop();
  if (cur) state.undoStack.push(cur);
  updateUndoButtons();
  try {
    await applyPresetDiffState(next);
    toast("Rehecho (Ctrl+Y)", "ok");
  } catch (err) { toast(err.message, "error"); }
}

function updateAbUi() {
  if ($("btnAbToggle")) $("btnAbToggle").textContent = `A/B·${state.abActive}`;
  if ($("btnAbCopy")) $("btnAbCopy").textContent = state.abActive === "A" ? "A→B" : "B→A";
}

async function toggleAbCompare() {
  const curSnap = capturePresetDiffState(state.device?.preset);
  if (!curSnap) return;
  state.abBanks[state.abActive] = curSnap;
  const nextBank = state.abActive === "A" ? "B" : "A";
  if (!state.abBanks[nextBank]) {
    state.abBanks[nextBank] = JSON.parse(JSON.stringify(curSnap));
    state.abActive = nextBank;
    updateAbUi();
    return toast(`Banco ${nextBank} inicializado con tu tono actual. Editá y volvé a pulsar A/B para comparar.`, "ok");
  }
  state.abActive = nextBank;
  updateAbUi();
  try {
    await applyPresetDiffState(state.abBanks[nextBank]);
    toast(`Comparando Banco ${nextBank}`, "ok");
  } catch (err) { toast(err.message, "error"); }
}

function copyAbBank() {
  const curSnap = capturePresetDiffState(state.device?.preset);
  if (!curSnap) return;
  const other = state.abActive === "A" ? "B" : "A";
  state.abBanks[state.abActive] = curSnap;
  state.abBanks[other] = JSON.parse(JSON.stringify(curSnap));
  toast(`Tono copiado de ${state.abActive} → ${other}`, "ok");
}

async function triggerTapTempo() {
  const now = performance.now();
  if (state.tapTimes.length && now - state.tapTimes[state.tapTimes.length - 1] > 2000) {
    state.tapTimes = [];
  }
  state.tapTimes.push(now);
  if (state.tapTimes.length > 5) state.tapTimes.shift();
  if (state.tapTimes.length < 2) return toast("TAP Tempo · seguí marcando el pulso...");
  let sum = 0;
  for (let i = 1; i < state.tapTimes.length; i++) sum += state.tapTimes[i] - state.tapTimes[i - 1];
  const avgMs = sum / (state.tapTimes.length - 1);
  const bpm = Math.max(40, Math.min(250, Math.round(60000 / avgMs)));
  $("presetTempo").value = bpm;
  try {
    state.device = await api("/api/preset/general", { method: "POST", body: { tempo: bpm } });
    toast(`TAP Tempo · ${bpm} BPM`, "ok");
  } catch (err) { toast(err.message, "error"); }
}

let _pollHwInFlight = false;
async function pollLiveHardwareOnce() {
  if (_pollHwInFlight || _paramInFlight || _paramPending.size > 0 || !state.autoSync || document.hidden || state.isDraggingKnob || state.isDraggingBlock || state.dcBusy || state.dcFxDirty || state.device?.offlineMode) return;
  if (!$("tab-editor")?.classList.contains("active") && !$("tab-library")?.classList.contains("active")) return;
  if (
    ($("patchModal") && !$("patchModal").classList.contains("hidden")) ||
    ($("appearanceModal") && !$("appearanceModal").classList.contains("hidden")) ||
    ($("presetPickerMenu") && !$("presetPickerMenu").classList.contains("hidden"))
  ) return;
  const activeTag = document.activeElement?.tagName;
  if (activeTag === "INPUT" || activeTag === "SELECT" || activeTag === "TEXTAREA") return;
  _pollHwInFlight = true;
  try {
    const res = await api("/api/poll", { timeout: 4500 });
    if (res.disconnected) {
      if (state.device) state.device.connected = false;
      renderAll();
      toast("GP-200 desconectada del puerto USB", "error");
      return;
    }
    if (res.changed && res.fingerprint && res.state) {
      const slotChanged = state.device?.preset?.index !== res.state.preset?.index;
      if (state.lastPollFp === null && !slotChanged) {
        state.lastPollFp = res.fingerprint;
        return;
      }
      if (res.fingerprint !== state.lastPollFp || slotChanged) {
        state.lastPollFp = res.fingerprint;
        if (slotChanged) {
          resetToneHistory();
          markLivePresetDirty(false);
        }
        state.device = res.state;
        rememberSnapshot(res.state);
        renderAll();
      }
    }
  } catch (_) {
  } finally {
    _pollHwInFlight = false;
  }
}

/* ==================== APPEARANCE & UI CUSTOMIZER STUDIO ==================== */
function renderAppearanceStudio() {
  const pr = state.prefs;
  // Segmented controls
  document.querySelectorAll("#pcColorModeRow .seg-btn").forEach((b) => {
    b.classList.toggle("active", b.dataset.cmode === (pr.darkMode === false ? "light" : "dark"));
  });
  document.querySelectorAll("#knobStyleRow .seg-btn").forEach((b) => b.classList.toggle("active", b.dataset.knob === pr.knobStyle));
  document.querySelectorAll("#pedalStyleRow .seg-btn").forEach((b) => b.classList.toggle("active", b.dataset.pedal === pr.pedalStyle));
  document.querySelectorAll("#fontStyleRow .seg-btn").forEach((b) => b.classList.toggle("active", b.dataset.font === pr.font));
  document.querySelectorAll("#radiusStyleRow .seg-btn").forEach((b) => b.classList.toggle("active", b.dataset.radius === pr.radius));
  document.querySelectorAll("#densityStyleRow .seg-btn").forEach((b) => b.classList.toggle("active", b.dataset.density === pr.density));

  if ($("prefFitScreen")) $("prefFitScreen").checked = !!pr.fitScreen;
  if ($("prefShowGearInfo")) $("prefShowGearInfo").checked = !!pr.showGearInfo;
  if ($("prefShowScenes")) $("prefShowScenes").checked = pr.showScenes !== false;
  if ($("prefShowDsp")) $("prefShowDsp").checked = !!pr.showDsp;
  const isDev = (() => { try { return localStorage.getItem("gp200_dev_mode_v1") === "1"; } catch (_) { return false; } })();
  const demoBox = $("demoModeBox");
  const demoBtn = $("btnToggleDemoMode");
  const demoOn = !!state.device?.demoMode;
  if (demoBox) demoBox.classList.toggle("hidden", !isDev && !demoOn);
  if (demoBtn) {
    demoBtn.textContent = demoOn ? "● Demo Activo · Salir" : "Activar Demo";
    demoBtn.className = "btn btn-sm " + (demoOn ? "btn-primary" : "btn-ghost");
  }
  if ($("prefAmbientGlow")) $("prefAmbientGlow").checked = !!pr.ambientGlow;
  const sc = Math.max(75, Math.min(130, Number(pr.uiScale) || 100));
  if ($("uiScaleSlider")) $("uiScaleSlider").value = String(sc);
  if ($("uiScaleVal")) $("uiScaleVal").textContent = `${sc}%`;

  // Panel order drag-and-drop + up/down arrows
  const poList = $("panelOrderList");
  if (poList) {
    poList.innerHTML = "";
    let dragFrom = null;
    const order = [...(pr.panelOrder || DEFAULT_PANEL_ORDER)];
    order.forEach((key, idx) => {
      const meta = PANEL_META[key] || { name: key, sub: "" };
      const item = document.createElement("div");
      item.className = "panel-order-item";
      item.draggable = true;
      item.innerHTML = `
        <div class="panel-order-left">
          <span class="panel-drag-handle">⋮⋮</span>
          <div>
            <div class="panel-order-name">${idx + 1}. ${meta.name}</div>
            <div class="panel-order-sub">${meta.sub}</div>
          </div>
        </div>
        <div class="row-gap">
          <button type="button" class="btn btn-ghost btn-sm po-up" ${idx === 0 ? "disabled" : ""}>↑</button>
          <button type="button" class="btn btn-ghost btn-sm po-dn" ${idx === order.length - 1 ? "disabled" : ""}>↓</button>
        </div>
      `;
      const move = (from, to) => {
        if (to < 0 || to >= order.length || from === to) return;
        const next = [...order];
        const [m] = next.splice(from, 1);
        next.splice(to, 0, m);
        state.prefs.panelOrder = next;
        applyPrefs(false);
        renderAppearanceStudio();
      };
      item.querySelector(".po-up").addEventListener("click", () => move(idx, idx - 1));
      item.querySelector(".po-dn").addEventListener("click", () => move(idx, idx + 1));
      item.addEventListener("dragstart", (e) => {
        dragFrom = idx;
        item.classList.add("dragging");
        e.dataTransfer.effectAllowed = "move";
      });
      item.addEventListener("dragend", () => {
        dragFrom = null;
        item.classList.remove("dragging");
      });
      item.addEventListener("dragover", (e) => {
        if (dragFrom === null || dragFrom === idx) return;
        e.preventDefault();
      });
      item.addEventListener("drop", (e) => {
        e.preventDefault();
        if (dragFrom === null || dragFrom === idx) return;
        move(dragFrom, idx);
      });
      poList.appendChild(item);
    });
  }
}

function setAutoSync(enabled) {
  state.autoSync = !!enabled;
  localStorage.setItem("gp200_autosync_v2", state.autoSync ? "1" : "0");
  const btn = $("btnAutoSync");
  if (btn) {
    btn.innerHTML = `${uiIco("bolt")} ${state.autoSync ? "ON" : "Sync"}`;
    btn.classList.toggle("btn-primary", state.autoSync);
    btn.classList.toggle("btn-ghost", !state.autoSync);
  }
  clearInterval(state.autoSyncTimer);
  state.autoSyncTimer = null;
  if (state.autoSync) {
    state.autoSyncTimer = setInterval(pollLiveHardwareOnce, 450);
  }
}

/* ==================== QUICK IN / OUT CABLE POPOVER & DUAL CHAIN FLOATING POPOVER ==================== */
function closeDualPopover() {
  $("dualPanel")?.classList.add("hidden");
  $("btnToggleDualPanel")?.classList.remove("open");
  if (state.dcFxDirty) {
    state.dcFxDirty = false;
    state.dcFxPreview = null;
    if (state.device?.dualChain) {
      renderDualChain(state.device.dualChain, state.device.preset);
      renderChain(state.device.preset, state.device.dualChain);
    }
  }
}

function toggleDualPopover(anchorEl = null, forceOpen = false) {
  const panel = $("dualPanel");
  if (!panel) return;
  const wasOpen = !panel.classList.contains("hidden");
  if (wasOpen && !forceOpen) {
    closeDualPopover();
    return;
  }
  closeIoPopover();
  panel.classList.remove("hidden");
  $("btnToggleDualPanel")?.classList.add("open");

  const ref = (anchorEl && anchorEl.getBoundingClientRect().width > 0)
    ? anchorEl
    : $("btnToggleDualPanel");
  const rect = ref ? ref.getBoundingClientRect() : { left: 20, right: window.innerWidth - 20, top: 80, bottom: 110 };
  const panelW = Math.min(760, window.innerWidth - 24);
  const panelH = Math.min(panel.scrollHeight || 420, window.innerHeight - 24);
  let left = rect.right - panelW;
  if (left < 12) left = Math.max(12, Math.min(window.innerWidth - panelW - 12, rect.left));
  let top = rect.bottom + 8;
  if (top + panelH > window.innerHeight - 12) {
    top = Math.max(12, window.innerHeight - panelH - 12);
  }
  panel.style.left = `${Math.round(left)}px`;
  panel.style.top = `${Math.round(top)}px`;
}

function closeIoPopover() {
  $("ioPopoverMenu")?.classList.add("hidden");
  $("btnCableIn")?.classList.remove("open");
  $("btnCableOut")?.classList.remove("open");
  document.querySelectorAll("[data-quick-io].open").forEach((b) => b.classList.remove("open"));
}

function positionIoPopover(menu, kind, anchorEl, clientPt = null) {
  if (!menu) return;
  const rect = anchorEl ? anchorEl.getBoundingClientRect() : null;
  const hasRect = rect && (rect.width > 0 || rect.height > 0);
  const ax = hasRect ? (kind === "in" ? rect.left : rect.right) : (clientPt?.x ?? 20);
  const aTop = hasRect ? rect.top : (clientPt?.y ?? 80);
  const aBottom = hasRect ? rect.bottom : (clientPt?.y ?? 80);

  const menuW = Math.max(menu.offsetWidth || 0, Math.min(300, window.innerWidth - 24));
  const menuH = Math.max(menu.offsetHeight || 0, 220);

  let left = kind === "in" ? ax : ax - menuW;
  left = Math.max(12, Math.min(window.innerWidth - menuW - 12, left));
  let top = aBottom + 8;
  if (top + menuH > window.innerHeight - 12) {
    const above = aTop - menuH - 8;
    top = above >= 12 ? above : Math.max(12, window.innerHeight - menuH - 12);
  }
  menu.style.left = `${Math.round(left)}px`;
  menu.style.top = `${Math.round(top)}px`;
}

async function openIoPopover(kind, anchorEl, clientPt = null) {
  const menu = $("ioPopoverMenu");
  const body = $("ioPopBody");
  if (!menu || !body) return;

  const isSame = !menu.classList.contains("hidden") && menu.dataset.kind === kind && menu._anchor === anchorEl;
  closeIoPopover();
  if (isSame) return;

  closeDualPopover();
  menu.dataset.kind = kind;
  menu._anchor = anchorEl;
  menu.classList.remove("hidden");
  anchorEl?.classList.add("open");
  $("ioPopTitle").textContent = kind === "in" ? "ENTRADA · IN" : "SALIDA · OUT";
  positionIoPopover(menu, kind, anchorEl, clientPt);

  if (!state.settings && state.device?.connected && !state.device?.offlineMode) {
    body.innerHTML = `<div class="hint">Leyendo niveles desde la GP-200...</div>`;
    try { state.settings = await api("/api/settings"); } catch (err) {
      body.innerHTML = `<div class="hint">Error: ${escHtml(err.message)}</div>`;
      positionIoPopover(menu, kind, anchorEl, clientPt);
      return;
    }
  }

  const s = state.settings;
  const p = state.device?.preset;
  body.innerHTML = "";

  const addSlider = (label, val, min, max, unit, onCommit) => {
    const row = document.createElement("div");
    row.className = "io-pop-row";
    const fmt = (v) => `${unit === "dB" && v > 0 ? "+" : ""}${v}${unit ? " " + unit : ""}`;
    row.innerHTML = `
      <div class="io-pop-row-top"><span>${label}</span><strong class="io-pop-val">${fmt(val)}</strong></div>
      <input type="range" class="glyph-range" min="${min}" max="${max}" step="1" value="${val}">
    `;
    const rng = row.querySelector("input");
    const vEl = row.querySelector(".io-pop-val");
    rng.addEventListener("input", () => (vEl.textContent = fmt(Number(rng.value))));
    rng.addEventListener("change", () => onCommit(Number(rng.value)));
    body.appendChild(row);
  };

  const addSelect = (label, val, choices, onCommit) => {
    const row = document.createElement("div");
    row.className = "io-pop-row";
    row.innerHTML = `<div class="io-pop-row-top"><span>${label}</span></div><select>${choices.map((c, i) => `<option value="${i}">${c}</option>`).join("")}</select>`;
    const sel = row.querySelector("select");
    sel.value = String(val);
    sel.addEventListener("change", () => onCommit(Number(sel.value)));
    body.appendChild(row);
  };

  if (kind === "in") {
    if (!s) {
      body.innerHTML = `<div class="hint">Conectá la GP-200 para ajustar el nivel de entrada global.</div>`;
      return;
    }
    addSlider("Input Level", s.globalsMap?.[1] ?? 0, -20, 20, "dB", async (v) => {
      try { state.settings = await api("/api/settings/global", { method: "POST", body: { selector: 1, value: v } }); } catch (e) { toast(e.message, "error"); }
    });
    addSelect("Input Mode", s.globalsMap?.[2] ?? 1, ["A.GT (Acústica)", "E.GT (Eléctrica)", "Line"], async (v) => {
      try { state.settings = await api("/api/settings/global", { method: "POST", body: { selector: 2, value: v } }); } catch (e) { toast(e.message, "error"); }
    });
    addSlider("USB Rec Level", s.globalsMap?.[5] ?? 0, -20, 20, "dB", async (v) => {
      try { state.settings = await api("/api/settings/global", { method: "POST", body: { selector: 5, value: v } }); } catch (e) { toast(e.message, "error"); }
    });
  } else {
    if (p) {
      addSlider("Preset Volume", p.volume ?? 50, 0, 100, "", async (v) => {
        $("presetVol").value = v;
        try { state.device = await api("/api/preset/general", { method: "POST", body: { volume: v } }); } catch (e) { toast(e.message, "error"); }
      });
    }
    if (s) {
      addSlider("Master Volume (Global)", Math.round(s.eqMap?.[30] ?? 50), 0, 100, "%", async (v) => {
        try { state.settings = await api("/api/settings/eq", { method: "POST", body: { selector: 30, value: v } }); } catch (e) { toast(e.message, "error"); }
      });
      addSlider("USB Monitor", s.globalsMap?.[9] ?? 0, -20, 20, "dB", async (v) => {
        try { state.settings = await api("/api/settings/global", { method: "POST", body: { selector: 9, value: v } }); } catch (e) { toast(e.message, "error"); }
      });
      addSelect("No CAB L", s.globalsMap?.[3] ?? 0, ["OFF (con Cab)", "ON (sin Cab)"], async (v) => {
        try { state.settings = await api("/api/settings/global", { method: "POST", body: { selector: 3, value: v } }); } catch (e) { toast(e.message, "error"); }
      });
      addSelect("No CAB R", s.globalsMap?.[4] ?? 0, ["OFF (con Cab)", "ON (sin Cab)"], async (v) => {
        try { state.settings = await api("/api/settings/global", { method: "POST", body: { selector: 4, value: v } }); } catch (e) { toast(e.message, "error"); }
      });
      const eqBtn = document.createElement("button");
      eqBtn.type = "button";
      eqBtn.className = "btn btn-primary btn-sm";
      eqBtn.style.width = "100%";
      eqBtn.style.marginTop = "4px";
      eqBtn.innerHTML = `${uiIco("eq")} Abrir Global EQ (4 Bandas)`;
      eqBtn.addEventListener("click", () => {
        closeIoPopover();
        switchTab("global");
        switchGlobalSec("eq");
      });
      body.appendChild(eqBtn);
    }
  }
  requestAnimationFrame(() => positionIoPopover(menu, kind, anchorEl, clientPt));
}

function renderSelectedRemoteInterface() {
  const r = state.remoteData;
  if (!r) return;
  const ifaces = r.interfaces || [];
  let chosen = ifaces.find((x) => x.iface === state.selectedRemoteIface) || ifaces[0] || null;
  if (chosen) state.selectedRemoteIface = chosen.iface;

  const pills = $("remoteIfacePills");
  pills.innerHTML = "";
  if (ifaces.length) {
    ifaces.forEach((ifc) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "remote-iface-pill" + (chosen && ifc.iface === chosen.iface ? " active" : "");
      btn.innerHTML = `<span class="rif-badge">${escHtml(ifc.badge)}</span><span>${escHtml(ifc.label)}</span>`;
      btn.title = ifc.label;
      btn.addEventListener("click", () => {
        state.selectedRemoteIface = ifc.iface;
        renderSelectedRemoteInterface();
      });
      pills.appendChild(btn);
    });
  } else {
    pills.innerHTML = `<span class="hint">Sin interfaz de red activa (conectá Wi-Fi o red local).</span>`;
  }

  $("remoteIfaceLabel").textContent = chosen ? `RED LOCAL · ${chosen.label.toUpperCase()}` : "CONEXIÓN EN TU RED LOCAL";
  const rawUrl = chosen ? chosen.mobileUrl : (r.mobileUrl || "");
  const urlEl = $("remoteUrlText");
  urlEl.dataset.rawUrl = rawUrl;
  urlEl.textContent = rawUrl ? (state.revealRemoteUrl ? rawUrl : "Dirección oculta · usá QR o Copiar") : "—";
  if ($("btnToggleRevealRemoteUrl")) $("btnToggleRevealRemoteUrl").textContent = state.revealRemoteUrl ? "Ocultar" : "Ver";
  $("remotePinText").textContent = r.pin || "••••";
  $("remoteQrBox").innerHTML = chosen ? chosen.qrSvg : (r.qrSvg || "");
}

function renderRemoteHotspot() {
  const hs = state.remoteData?.hotspot;
  if (!hs) return;
  const active = !!hs.active;
  $("remoteHsStatusText").textContent = active
    ? `ACTIVO · Red "${hs.ssid}"`
    : `Apagado${hs.hasPrevWifi ? " (al apagar vuelve a tu Wi-Fi habitual)" : ""}`;
  const btn = $("btnToggleHotspot");
  btn.innerHTML = active
    ? `${uiIco("stop")} Apagar Hotspot y volver al Wi-Fi`
    : `${uiIco("hotspot")} Activar Hotspot GP-200`;
  btn.className = "btn btn-sm " + (active ? "btn-danger" : "btn-primary");

  if (document.activeElement !== $("remoteHsSsid")) $("remoteHsSsid").value = hs.ssid || "GP200-Stage";
  if (document.activeElement !== $("remoteHsPass")) $("remoteHsPass").value = hs.password || "gp200-2026";
  $("remoteHsWifiQrBox").innerHTML = hs.wifiQrSvg || "";

  const banner = $("remoteHsActiveBanner");
  if (active) {
    banner.classList.remove("hidden");
    banner.innerHTML = `
      <span>✓ <strong>Hotspot GP-200 activo</strong> · Conectá tu celular Android a <code>${escHtml(hs.ssid)}</code> y tocá <strong>Buscar mi PC</strong></span>
      <button type="button" class="btn btn-primary btn-sm" id="btnShowHsQr">Ver QR App</button>
    `;
    $("btnShowHsQr").addEventListener("click", () => {
      setRemoteModalTab("wifi");
      renderSelectedRemoteInterface();
    });
  } else {
    banner.classList.add("hidden");
  }
}

function setRemoteModalTab(mode) {
  document.querySelectorAll("#remoteModeTabs .mode-pill").forEach((b) => {
    b.classList.toggle("active", b.dataset.rmode === mode);
  });
  $("remotePaneWifi").classList.toggle("active", mode === "wifi");
  $("remotePaneHotspot").classList.toggle("active", mode === "hotspot");
}

function applyRemoteData(r) {
  if (!r) return;
  state.remoteData = r;
  state.remoteEnabled = !!r.enabled;
  $("remoteEnabledToggle").checked = state.remoteEnabled;
  if ($("remoteRequirePinToggle")) $("remoteRequirePinToggle").checked = !!r.requirePin;
  const activeModes = [];
  if (r.hotspot?.active) activeModes.push(`Hotspot ${r.hotspot.ssid}`);
  else if ((r.interfaces || []).some((x) => x.kind === "wifi")) activeModes.push("Wi-Fi");
  if ((r.interfaces || []).some((x) => x.kind === "usb")) activeModes.push("USB");
  const modeTxt = activeModes.length ? activeModes.join(" + ") : "red local";
  $("remoteStateLabel").textContent = state.remoteEnabled ? `Control Móvil ACTIVO (${modeTxt})` : "Control Móvil desactivado";
  $("remoteUfwCmd").textContent = r.ufwCmd || "";
  if (r.platform === "windows") {
    $("remoteFwTitle").textContent = "Firewall de Windows (ejecutá en CMD/PowerShell como Administrador si el celular no conecta):";
  } else if (r.platform === "macos") {
    $("remoteFwTitle").textContent = "Firewall de macOS:";
  } else {
    $("remoteFwTitle").textContent = r.ufwActive
      ? "Firewall ufw ACTIVO en Linux (requiere abrir el puerto 18420):"
      : "Firewall (ufw inactivo / opcional):";
  }
  $("btnRemoteModal").classList.toggle("btn-primary", state.remoteEnabled);
  $("btnRemoteModal").classList.toggle("btn-ghost", !state.remoteEnabled);
  renderSelectedRemoteInterface();
  renderRemoteHotspot();
  startStopRemoteSyncLoop(state.remoteEnabled);
}

async function loadRemoteStatus() {
  try {
    const r = await api("/api/remote/status");
    applyRemoteData(r);
  } catch (err) { toast(err.message, "error"); }
}

let _remoteSyncInFlight = false;
function startStopRemoteSyncLoop(active) {
  clearInterval(state.remoteSyncTimer);
  // Always keep lightweight /api/sync/version polling alive so mobile edits reflect immediately on PC (even in offline/demo mode)
  state.remoteSyncTimer = setInterval(async () => {
    if (_remoteSyncInFlight || document.hidden || state.isDraggingKnob || state.isDraggingBlock) return;
    const tag = document.activeElement?.tagName;
    if (tag === "INPUT" || tag === "SELECT" || tag === "TEXTAREA") return;
    _remoteSyncInFlight = true;
    try {
      const res = await api(`/api/sync/version?since=${state.uiRevision || 0}`);
      if (res.changed && res.state && res.uiRevision !== state.uiRevision) {
        state.uiRevision = res.uiRevision;
        state.device = res.state;
        rememberSnapshot(res.state);
        renderAll();
      }
    } catch (_) {
    } finally {
      _remoteSyncInFlight = false;
    }
  }, 650);
}
// Live Stage Unified Personalization (Always-On Atmospheric Glass Mode + 3-Language i18n)
(function initPcLiveStagePersonalization() {
  document.body.classList.add("glass-mode");

  // 3-Language i18n (Español / English / Português) — Full UI Coverage
  const LANG_KEY = "gp200_lang_v1";
  const PC_I18N = {
    es: {
      editor: "Editor", global: "Global", nam: "NAM", library: "Librería", firmware: "FW",
      save: "Guardar", saveGp: "Guardar en GP-200", connect: "Conectar", reconnect: "Reconectar",
      copy: "Copiar", paste: "Pegar", gearInfo: "Ficha", tap: "TAP",
      nameLbl: "NOMBRE", scenesLbl: "ESCENAS", chainLbl: "CADENA DE SEÑAL",
      gearTitle: "FICHA TÉCNICA · EMULACIÓN", toneLbl: "SONORIDAD", usageLbl: "USO IDEAL", tipLbl: "TIP PRÁCTICO",
      appearTitle: "Personalización", appearSub: "Elegí modo oscuro o claro, idioma y perillas — todo se aplica en vivo.",
      resetBtn: "↺ Restablecer", themeLbl: "MODO VISUAL", themeBadge: "",
      langLbl: "IDIOMA", pedalLbl: "ESTILO DE PEDALES", knobLbl: "ESTILO DE PERILLAS (KNOBS)",
      kLed: "Anillo LED", kHw: "Hardware", kClassic: "Clásico",
      activeBtn: "● ACTIVO", bypassBtn: "○ BYPASS",
      phrases: {
        "CADENA DE SEÑAL": "CADENA DE SEÑAL",
        "ESCENAS": "ESCENAS",
        "NOMBRE": "NOMBRE",
        "Capturas e IRs": "Capturas e IRs",
        "Solo NAM A2 Lite": "Solo NAM A2 Lite",
        "Buscar": "Buscar",
        "Ajustes Globales": "Ajustes Globales",
        "Librería Offline": "Librería Offline",
      },
    },
    en: {
      editor: "Editor", global: "Global", nam: "NAM", library: "Library", firmware: "FW",
      save: "Save", saveGp: "Save to GP-200", connect: "Connect", reconnect: "Reconnect",
      copy: "Copy", paste: "Paste", gearInfo: "Info", tap: "TAP",
      nameLbl: "NAME", scenesLbl: "SCENES", chainLbl: "SIGNAL CHAIN",
      gearTitle: "TECH SHEET · EMULATION", toneLbl: "TONE CHARACTER", usageLbl: "IDEAL USE", tipLbl: "PRO TIP",
      appearTitle: "Personalization", appearSub: "Pick dark or light mode, language & knobs — changes apply live.",
      resetBtn: "↺ Reset", themeLbl: "DISPLAY MODE", themeBadge: "",
      langLbl: "LANGUAGE", pedalLbl: "PEDAL STYLE", knobLbl: "KNOB STYLE",
      kLed: "LED Ring", kHw: "Hardware", kClassic: "Classic",
      activeBtn: "● ACTIVE", bypassBtn: "○ BYPASS",
      phrases: {
        "CADENA DE SEÑAL": "SIGNAL CHAIN",
        "ESCENAS": "SCENES",
        "NOMBRE": "NAME",
        "Capturas e IRs": "Captures & IRs",
        "Solo NAM A2 Lite": "NAM A2 Lite Only",
        "Buscar": "Search",
        "Ajustes Globales": "Global Settings",
        "Librería Offline": "Offline Library",
      },
    },
    pt: {
      editor: "Editor", global: "Global", nam: "NAM", library: "Biblioteca", firmware: "FW",
      save: "Salvar", saveGp: "Salvar na GP-200", connect: "Conectar", reconnect: "Reconectar",
      copy: "Copiar", paste: "Colar", gearInfo: "Ficha", tap: "TAP",
      nameLbl: "NOME", scenesLbl: "CENAS", chainLbl: "CADEIA DE SINAL",
      gearTitle: "FICHA TÉCNICA · EMULAÇÃO", toneLbl: "SONORIDADE", usageLbl: "USO IDEAL", tipLbl: "DICA PRÁTICA",
      appearTitle: "Personalização", appearSub: "Escolha modo escuro ou claro, idioma e knobs — tudo aplica ao vivo.",
      resetBtn: "↺ Redefinir", themeLbl: "MODO VISUAL", themeBadge: "",
      langLbl: "IDIOMA", pedalLbl: "ESTILO DOS PEDAIS", knobLbl: "ESTILO DOS KNOBS",
      kLed: "Anel LED", kHw: "Hardware", kClassic: "Clássico",
      activeBtn: "● ATIVO", bypassBtn: "○ BYPASS",
      phrases: {
        "CADENA DE SEÑAL": "CADEIA DE SINAL",
        "ESCENAS": "CENAS",
        "NOMBRE": "NOME",
        "Capturas e IRs": "Capturas e IRs",
        "Solo NAM A2 Lite": "Apenas NAM A2 Lite",
        "Buscar": "Buscar",
        "Ajustes Globales": "Ajustes Globais",
        "Librería Offline": "Biblioteca Offline",
      },
    },
  };
  const _setBtnLabel = (id, text) => {
    const el = document.getElementById(id);
    if (!el) return;
    const svg = el.querySelector("svg");
    if (svg) {
      el.innerHTML = "";
      el.appendChild(svg);
      el.appendChild(document.createTextNode(" " + text));
    } else {
      el.textContent = text;
    }
  };
  const applyPcLang = (lang) => {
    const code = PC_I18N[lang] ? lang : "es";
    const t = PC_I18N[code];
    window.__PC_LANG__ = code;
    document.documentElement.lang = code;
    try { localStorage.setItem(LANG_KEY, code); } catch (_) {}
    document.querySelectorAll("#pcLangRow .seg-btn").forEach((b) => b.classList.toggle("active", b.dataset.lang === code));
    const mapTab = { editor: t.editor, global: t.global, nam: t.nam, library: t.library, firmware: t.firmware };
    document.querySelectorAll(".topbar .tab[data-tab]").forEach((btn) => {
      const sp = btn.querySelector("span");
      if (sp && mapTab[btn.dataset.tab]) sp.textContent = mapTab[btn.dataset.tab];
    });
    const setTxt = (id, v) => { const el = document.getElementById(id); if (el) el.textContent = v; };
    setTxt("pcLangLbl", t.langLbl);
    setTxt("btnTapTempo", t.tap);
    _setBtnLabel("btnSavePreset", t.saveGp);
    _setBtnLabel("btnCopyBlock", t.copy);
    _setBtnLabel("btnPasteBlock", t.paste);
    _setBtnLabel("btnToggleGearInfo", t.gearInfo + (state.prefs.showGearInfo ? " ▴" : " ▾"));
    const reconBtn = document.getElementById("btnReconnect");
    if (reconBtn) reconBtn.textContent = state.device?.connected ? t.reconnect : t.connect;

    // Editor eyebrows & Gear Info labels
    const scenesEy = document.querySelector(".scenes-left .eyebrow");
    if (scenesEy) scenesEy.textContent = t.scenesLbl;
    const chainEy = document.querySelector('[data-panel="chain"] .eyebrow');
    if (chainEy) chainEy.textContent = t.chainLbl;
    const nameLbl = document.querySelector('label[for="presetNameInput"], .preset-field-name .eyebrow, .preset-field-name label');
    if (nameLbl) nameLbl.textContent = t.nameLbl;
    const giHead = document.querySelector("#gearInfoCard .gear-info-title-row .eyebrow");
    if (giHead) giHead.textContent = t.gearTitle;
    const giLbls = document.querySelectorAll("#gearInfoCard .gear-info-label");
    if (giLbls[0]) giLbls[0].textContent = t.toneLbl;
    if (giLbls[1]) giLbls[1].textContent = t.usageLbl;
    if (giLbls[2]) giLbls[2].textContent = t.tipLbl;

    // Appearance modal
    const apModal = document.querySelector("#appearanceModal .appear-modal");
    if (apModal) {
      const h2 = apModal.querySelector(".appear-head h2");
      const sub = apModal.querySelector(".appear-head .subtitle");
      if (h2) h2.textContent = t.appearTitle;
      if (sub) sub.textContent = t.appearSub;
      setTxt("btnResetAppearance", t.resetBtn);
      const secEy = apModal.querySelectorAll(".appear-section > .appear-sec-head .eyebrow, .appear-section > .eyebrow");
      if (secEy[0]) secEy[0].textContent = t.themeLbl;
      const badge = apModal.querySelector(".appear-sec-badge");
      if (badge) badge.textContent = t.themeBadge;
      const pedalEy = apModal.querySelector("#pedalStyleRow")?.previousElementSibling;
      if (pedalEy) pedalEy.textContent = t.pedalLbl;
      const knobEy = apModal.querySelector("#knobStyleRow")?.previousElementSibling;
      if (knobEy) knobEy.textContent = t.knobLbl;
      const kLed = apModal.querySelector('#knobStyleRow [data-knob="glyph"] span');
      const kHw = apModal.querySelector('#knobStyleRow [data-knob="hw"] span');
      const kCl = apModal.querySelector('#knobStyleRow [data-knob="classic"] span');
      if (kLed) kLed.textContent = t.kLed;
      if (kHw) kHw.textContent = t.kHw;
      if (kCl) kCl.textContent = t.kClassic;
    }

    // Generic phrase sweep for eyebrows & section titles across Global / NAM / Library
    const reverseMap = {};
    Object.values(PC_I18N).forEach((dict) => {
      Object.entries(dict.phrases).forEach(([k, val]) => { reverseMap[val] = k; });
    });
    document.querySelectorAll(".eyebrow, .mode-pill, .tab-sub-btn, h2, h3").forEach((el) => {
      if (el.children.length > 0) return;
      const raw = (el.textContent || "").trim();
      const canon = reverseMap[raw];
      if (canon && t.phrases[canon]) el.textContent = t.phrases[canon];
    });
    if (window.LiveStudioI18n) window.LiveStudioI18n.apply(code);
  };
  applyPcLang(localStorage.getItem(LANG_KEY) || "es");
  document.querySelectorAll("#pcLangRow .seg-btn").forEach((b) => b.addEventListener("click", () => applyPcLang(b.dataset.lang)));

  // Keep physical GP-200 hardware auto-sync active by default all the time
  if (!state.autoSyncTimer) {
    state.autoSync = true;
    state.autoSyncTimer = setInterval(pollLiveHardwareOnce, 450);
  }

  // Automatic USB plug-and-play connection watcher (runs immediately on load + every 2.5s when disconnected)
  let _usbAutoBusy = false;
  const tryUsbAutoConnect = async (silent = true) => {
    if (_usbAutoBusy || document.hidden || state.device?.offlineMode || (state.device && state.device.connected)) return;
    _usbAutoBusy = true;
    try {
      const res = await fetch("/api/connect", { method: "POST" });
      if (res.ok) {
        const d = await res.json();
        if (d && d.connected && !d.offlineMode) {
          state.device = d;
          if (!state.catalog) state.catalog = await api("/api/catalog").catch(() => null);
          rememberSnapshot(d);
          renderAll();
          if (!silent) toast("✓ Valeton GP-200 conectada automáticamente", "ok");
        }
      }
    } catch (_) {
    } finally {
      _usbAutoBusy = false;
    }
  };
  setTimeout(() => tryUsbAutoConnect(true), 250);
  setInterval(() => tryUsbAutoConnect(false), 2500);
})();

startStopRemoteSyncLoop(true);

/* ==================== LIBRARY & PRESET/BANK/SCENE ORGANIZER ==================== */
const libOrg = {
  active: true,
  clickPick: false,     // false = click loads preset & drag organizes; true = click source -> click target
  mode: "swap",         // "swap" | "move" | "copy"
  selectedSlot: null,
  selectedBank: null,
  selectedScene: null,
  dragKind: null,       // "slot" | "bank" | "scene" | null (kept in memory for WebView2 reliability!)
  dragVal: null,
  canUndo: false,
  justMovedSlots: new Set(),
  justMovedScenes: new Set(),
  busy: false,
};

function setLibOrgBusy(isBusy, msg = "") {
  libOrg.busy = !!isBusy;
  $("libOrganizerPanel")?.classList.toggle("org-busy", libOrg.busy);
  $("libOrgProgress")?.classList.toggle("hidden", !libOrg.busy);
  if (msg) setLibOrgHint(msg);
}

function updateLibOrgUndoBtn() {
  $("btnLibOrgUndo")?.classList.toggle("hidden", !libOrg.canUndo);
}

function cleanupOrgDragState() {
  libOrg.dragKind = null;
  libOrg.dragVal = null;
  document.body.classList.remove("org-is-dragging");
  document.querySelectorAll(".org-over, .org-dragging").forEach((el) => {
    el.classList.remove("org-over", "org-dragging");
  });
}

function renderLibOrgScenes() {
  const wrap = $("libOrgScenePills");
  const lbl = $("libOrgScenePresetLbl");
  if (!wrap) return;
  const p = state.device?.preset;
  const sc = state.device?.scenes;
  const gpSnapSc = state.device?.gpsnap?.scenes;
  const hasMx42 = Boolean(state.device?.capabilities?.includes("SceneSnapshot") && state.device?.capabilities?.includes("SceneRestore"));
  const hasGpSnap = Boolean(state.device?.gpsnap?.enabled);

  if (lbl) {
    if (p) {
      const eng = hasGpSnap ? "GP-Snap" : hasMx42 ? "MX42/MX43" : state.device?.demoMode ? "Demo" : "Stock (sin escenas)";
      lbl.textContent = `Preset actual: ${p.position || slotLabel(p.index || 0)} · ${p.name || ""} (${eng})`;
    } else {
      lbl.textContent = "Conectá la GP-200 para mover escenas del preset actual";
    }
  }

  wrap.innerHTML = "";
  const letters = ["A", "B", "C", "D"];
  for (let i = 0; i < 4; i++) {
    const isActive = sc && sc.activeScene === i;
    const isSaved = sc && Array.isArray(sc.saved) ? !!sc.saved[i] : false;
    const snapName = Array.isArray(gpSnapSc) && gpSnapSc[i]?.name ? gpSnapSc[i].name : "";
    const meta = snapName || (isActive ? "Activa" : isSaved ? "Guardada" : sc?.enabled ? "Lista" : "Inactiva");

    const pill = document.createElement("div");
    pill.className = "lib-scene-pill"
      + (isActive ? " active-scene" : "")
      + (libOrg.selectedScene === i ? " org-selected" : "")
      + (libOrg.justMovedScenes.has(i) ? " org-just-moved" : "");
    pill.draggable = true;
    pill.dataset.scene = String(i);
    pill.innerHTML = `<span class="lib-scene-pill-letter"><span class="lib-drag-grip">⋮⋮</span>${letters[i]}</span><span class="lib-scene-pill-meta">${escHtml(meta)}</span>`;

    pill.addEventListener("dragstart", (e) => {
      if (libOrg.busy) { e.preventDefault(); return; }
      e.stopPropagation();
      libOrg.dragKind = "scene";
      libOrg.dragVal = i;
      document.body.classList.add("org-is-dragging");
      pill.classList.add("org-dragging");
      try { e.dataTransfer.setData("text/plain", `scene:${i}`); e.dataTransfer.effectAllowed = "move"; } catch (_) {}
      makePcDragGhost(e, `Escena ${letters[i]}`);
    });
    pill.addEventListener("dragend", cleanupOrgDragState);
    pill.addEventListener("dragover", (e) => {
      if (libOrg.dragKind === "scene" && libOrg.dragVal !== i) {
        e.preventDefault();
        e.stopPropagation();
        pill.classList.add("org-over");
      }
    });
    pill.addEventListener("dragleave", (e) => {
      if (!pill.contains(e.relatedTarget)) pill.classList.remove("org-over");
    });
    pill.addEventListener("drop", (e) => {
      e.preventDefault();
      e.stopPropagation();
      const fs = libOrg.dragKind === "scene" ? libOrg.dragVal : null;
      cleanupOrgDragState();
      if (Number.isInteger(fs) && fs !== i) void executeSceneOrganize(libOrg.mode, fs, i);
    });
    pill.addEventListener("click", () => {
      if (libOrg.busy) return;
      libOrg.selectedSlot = null;
      libOrg.selectedBank = null;
      if (libOrg.selectedScene === null) {
        libOrg.selectedScene = i;
        setLibOrgHint(`Escena ${letters[i]} seleccionada · Tocá otra escena (A–D) para aplicar (${libOrg.mode}).`);
        renderLibOrgScenes();
      } else if (libOrg.selectedScene === i) {
        libOrg.selectedScene = null;
        setLibOrgHint("Selección de escena cancelada.");
        renderLibOrgScenes();
      } else {
        const fromSc = libOrg.selectedScene;
        libOrg.selectedScene = null;
        void executeSceneOrganize(libOrg.mode, fromSc, i);
      }
    });
    wrap.appendChild(pill);
  }
}

function makePcDragGhost(e, text) {
  try {
    const el = document.createElement("div");
    el.className = "pc-org-drag-ghost";
    const actIcon = libOrg.mode === "copy" ? "⧉" : libOrg.mode === "move" ? "↕" : "⇄";
    el.textContent = `${actIcon} ${text}`;
    document.body.appendChild(el);
    e.dataTransfer.setDragImage(el, 24, 18);
    setTimeout(() => el.remove(), 0);
  } catch (_) {}
}

function applyOptimisticNames(kind, action, a, b) {
  const names = state.presetNames || {};
  const backup = { ...names };
  const affected = [];
  if (kind === "preset") {
    if (action === "swap") {
      const t = names[String(a)];
      names[String(a)] = names[String(b)];
      names[String(b)] = t;
      affected.push(a, b);
    } else if (action === "copy") {
      names[String(b)] = names[String(a)];
      affected.push(b);
    } else if (action === "move") {
      const moved = names[String(a)];
      if (a < b) {
        for (let s = a; s < b; s++) { names[String(s)] = names[String(s + 1)]; affected.push(s); }
      } else {
        for (let s = a; s > b; s--) { names[String(s)] = names[String(s - 1)]; affected.push(s); }
      }
      names[String(b)] = moved;
      affected.push(b);
    }
  } else if (kind === "bank") {
    const bSlots = (bk) => [(bk - 1) * 4, (bk - 1) * 4 + 1, (bk - 1) * 4 + 2, (bk - 1) * 4 + 3];
    if (action === "swap") {
      const sa = bSlots(a), sb = bSlots(b);
      for (let k = 0; k < 4; k++) {
        const t = names[String(sa[k])];
        names[String(sa[k])] = names[String(sb[k])];
        names[String(sb[k])] = t;
        affected.push(sa[k], sb[k]);
      }
    } else if (action === "copy") {
      const sa = bSlots(a), sb = bSlots(b);
      for (let k = 0; k < 4; k++) { names[String(sb[k])] = names[String(sa[k])]; affected.push(sb[k]); }
    } else if (action === "move") {
      const moved = bSlots(a).map((s) => names[String(s)]);
      if (a < b) {
        for (let bk = a; bk < b; bk++) {
          const d = bSlots(bk), src = bSlots(bk + 1);
          for (let k = 0; k < 4; k++) { names[String(d[k])] = names[String(src[k])]; affected.push(d[k]); }
        }
      } else {
        for (let bk = a; bk > b; bk--) {
          const d = bSlots(bk), src = bSlots(bk - 1);
          for (let k = 0; k < 4; k++) { names[String(d[k])] = names[String(src[k])]; affected.push(d[k]); }
        }
      }
      const dest = bSlots(b);
      for (let k = 0; k < 4; k++) { names[String(dest[k])] = moved[k]; affected.push(dest[k]); }
    }
  }
  state.presetNames = names;
  return { backup, affected };
}

function populateLibOrganizerSelects() {
  renderLibOrgScenes();
}

function setLibOrgHint(msg) {
  const el = $("libOrgHint");
  if (el) el.textContent = msg;
}

function flashMovedSlots(slots) {
  libOrg.justMovedSlots = new Set((slots || []).map(Number));
  setTimeout(() => { libOrg.justMovedSlots.clear(); }, 1100);
}

function flashMovedScenes(scenes) {
  libOrg.justMovedScenes = new Set((scenes || []).map(Number));
  setTimeout(() => { libOrg.justMovedScenes.clear(); }, 1100);
}

async function executePresetOrganize(action, fromSlot, toSlot) {
  if (libOrg.busy) return;
  const fs = Number(fromSlot);
  const ts = Number(toSlot);
  if (!Number.isInteger(fs) || !Number.isInteger(ts) || fs === ts) {
    toast("Elegí dos presets distintos", "error");
    return;
  }
  const incScenes = Boolean($("libOrgIncludeScenes")?.checked ?? true);
  libOrg.selectedSlot = null;
  libOrg.selectedBank = null;
  libOrg.selectedScene = null;
  // 0ms optimistic visual reorder before MIDI round-trip!
  const opt = applyOptimisticNames("preset", action, fs, ts);
  flashMovedSlots(opt.affected);
  renderLibraryFromCacheOrLoad();
  const actLabel = action === "copy" ? "Copiando" : action === "move" ? "Moviendo" : "Intercambiando";
  setLibOrgBusy(true, `${actLabel} ${slotLabel(fs)} → ${slotLabel(ts)} en la GP-200...`);
  try {
    const res = await api("/api/presets/organize", {
      method: "POST",
      body: { action, fromSlot: fs, toSlot: ts, includeScenes: incScenes },
    });
    if (res.names) state.presetNames = res.names;
    state.presetCache = {};
    if (res.state) state.device = res.state;
    libOrg.canUndo = Boolean(res.canUndo);
    updateLibOrgUndoBtn();
    renderAll();
    renderLibOrgScenes();
    renderLibraryFromCacheOrLoad();
    const scTxt = res.scenesMoved ? ` · ${res.scenesMoved} con Escenas` : "";
    const verb = action === "copy" ? "Copiado" : action === "move" ? "Movido" : "Intercambiados";
    toast(`${verb}: ${slotLabel(fs)} → ${slotLabel(ts)} (${res.movedCount} slot${res.movedCount === 1 ? "" : "s"}${scTxt})`, "ok");
    setLibOrgHint("Listo · Respaldo automático guardado. Podés usar ↶ Deshacer si querés revertir.");
  } catch (err) {
    state.presetNames = opt.backup;
    renderLibraryFromCacheOrLoad();
    toast(err.message, "error");
    setLibOrgHint("Error: " + err.message);
  } finally {
    setLibOrgBusy(false);
  }
}

async function executeBankOrganize(action, fromBank, toBank) {
  if (libOrg.busy) return;
  const fb = Number(fromBank);
  const tb = Number(toBank);
  if (!Number.isInteger(fb) || !Number.isInteger(tb) || fb === tb) {
    toast("Elegí dos bancos distintos (01–64)", "error");
    return;
  }
  const incScenes = Boolean($("libOrgIncludeScenes")?.checked ?? true);
  const bStr = (n) => String(n).padStart(2, "0");
  libOrg.selectedSlot = null;
  libOrg.selectedBank = null;
  libOrg.selectedScene = null;
  // 0ms optimistic visual reorder before MIDI round-trip!
  const opt = applyOptimisticNames("bank", action, fb, tb);
  flashMovedSlots(opt.affected);
  renderLibraryFromCacheOrLoad();
  const actLabel = action === "copy" ? "Copiando" : action === "move" ? "Moviendo" : "Intercambiando";
  setLibOrgBusy(true, `${actLabel} Banco ${bStr(fb)} → Banco ${bStr(tb)} (4 presets por banco)...`);
  try {
    const res = await api("/api/banks/organize", {
      method: "POST",
      body: { action, fromBank: fb, toBank: tb, includeScenes: incScenes },
    });
    if (res.names) state.presetNames = res.names;
    state.presetCache = {};
    if (res.state) state.device = res.state;
    libOrg.canUndo = Boolean(res.canUndo);
    updateLibOrgUndoBtn();
    renderAll();
    renderLibOrgScenes();
    renderLibraryFromCacheOrLoad();
    const scTxt = res.scenesMoved ? ` · ${res.scenesMoved} con Escenas` : "";
    const verb = action === "copy" ? "Banco copiado" : action === "move" ? "Banco movido" : "Bancos intercambiados";
    toast(`${verb}: Banco ${bStr(fb)} → Banco ${bStr(tb)} (${res.movedCount} presets${scTxt})`, "ok");
    setLibOrgHint("Listo · Respaldo automático guardado. Podés usar ↶ Deshacer si querés revertir.");
  } catch (err) {
    state.presetNames = opt.backup;
    renderLibraryFromCacheOrLoad();
    toast(err.message, "error");
    setLibOrgHint("Error: " + err.message);
  } finally {
    setLibOrgBusy(false);
  }
}

async function executeSceneOrganize(action, fromScene, toScene) {
  if (libOrg.busy) return;
  const fs = Number(fromScene);
  const ts = Number(toScene);
  if (!Number.isInteger(fs) || !Number.isInteger(ts) || fs === ts) {
    toast("Elegí dos escenas distintas (A–D)", "error");
    return;
  }
  const L = ["A", "B", "C", "D"];
  libOrg.selectedScene = null;
  flashMovedScenes([fs, ts]);
  renderLibOrgScenes();
  const actLabel = action === "copy" ? "Copiando" : action === "move" ? "Moviendo" : "Intercambiando";
  setLibOrgBusy(true, `${actLabel} Escena ${L[fs]} → Escena ${L[ts]} en la GP-200...`);
  try {
    const res = await api("/api/scenes/organize", {
      method: "POST",
      body: { action, fromScene: fs, toScene: ts },
    });
    if (res.state) state.device = res.state;
    libOrg.canUndo = Boolean(res.canUndo);
    updateLibOrgUndoBtn();
    renderAll();
    renderLibOrgScenes();
    const verb = action === "copy" ? "Escena copiada" : action === "move" ? "Escena movida" : "Escenas intercambiadas";
    toast(`${verb}: ${L[fs]} → ${L[ts]}`, "ok");
    setLibOrgHint(`Listo · Escena ${L[fs]} → ${L[ts]} aplicada. Podés usar ↶ Deshacer.`);
  } catch (err) {
    toast(err.message, "error");
    setLibOrgHint("Error: " + err.message);
  } finally {
    setLibOrgBusy(false);
  }
}

async function executeOrganizerUndo() {
  if (libOrg.busy || !libOrg.canUndo) return;
  setLibOrgBusy(true, "Deshaciendo el último movimiento en la GP-200...");
  try {
    const res = await api("/api/organizer/undo", { method: "POST", body: {} });
    if (res.names) state.presetNames = res.names;
    state.presetCache = {};
    if (res.state) state.device = res.state;
    libOrg.canUndo = false;
    updateLibOrgUndoBtn();
    if (res.affectedSlots) flashMovedSlots(res.affectedSlots);
    renderAll();
    populateLibOrganizerSelects();
    renderLibraryFromCacheOrLoad();
    toast(`↶ Deshecho: ${res.undone || "último movimiento"}`, "ok");
    setLibOrgHint("Movimiento revertido correctamente.");
  } catch (err) {
    toast(err.message, "error");
    setLibOrgHint("Error al deshacer: " + err.message);
  } finally {
    setLibOrgBusy(false);
  }
}

function renderLibraryItems(presets, start) {
  const grid = $("libraryGrid");
  if (!grid) return;
  const savedScrollTop = grid.scrollTop;
  const frag = document.createDocumentFragment();
  const curIdx = state.device?.preset?.index ?? -1;
  grid.classList.toggle("org-banks-mode", libOrg.active);

  if (!libOrg.active) {
    presets.forEach((pr) => {
      const item = document.createElement("div");
      item.className = "lib-item" + (pr.slot === curIdx ? " current" : "");
      item.innerHTML = `<span class="lib-pos">${pr.position}</span><span class="lib-name">${escHtml(pr.name)}</span>`;
      item.addEventListener("click", async () => {
        try {
          resetToneHistory();
          state.device = await api("/api/preset/select", { method: "POST", body: { slot: pr.slot } });
          renderAll();
          toast(`Cargado ${pr.position} · ${state.device.preset.name}`, "ok");
          switchTab("editor");
        } catch (err) { toast(err.message, "error"); }
      });
      frag.appendChild(item);
    });
    grid.replaceChildren(frag);
    grid.scrollTop = savedScrollTop;
    return;
  }

  // Organizer mode: group visible slots into visual Bank cards (8 banks or all 64) with zero-flicker Drag & Drop
  const bySlot = new Map(presets.map((p) => [p.slot, p]));
  const bankCount = Math.max(1, Math.ceil(presets.length / 4));
  const firstBank = Math.floor(start / 4) + 1;
  for (let b = firstBank; b < firstBank + bankCount; b++) {
    const card = document.createElement("div");
    card.className = "lib-bank-card" + (libOrg.selectedBank === b ? " org-selected" : "");
    card.dataset.bank = String(b);

    const head = document.createElement("div");
    head.className = "lib-bank-head";
    head.draggable = true;
    const bLabel = `BANCO ${String(b).padStart(2, "0")}`;
    head.innerHTML = `<span class="lib-bank-title"><span class="lib-drag-grip">⋮⋮</span>${bLabel}</span><span class="lib-bank-badge">Arrastrá ⋮⋮</span>`;

    head.addEventListener("dragstart", (e) => {
      if (libOrg.busy) { e.preventDefault(); return; }
      libOrg.dragKind = "bank";
      libOrg.dragVal = b;
      document.body.classList.add("org-is-dragging");
      card.classList.add("org-dragging");
      try { e.dataTransfer.setData("text/plain", `bank:${b}`); e.dataTransfer.effectAllowed = "move"; } catch (_) {}
      makePcDragGhost(e, bLabel);
    });
    head.addEventListener("dragend", cleanupOrgDragState);
    head.addEventListener("contextmenu", (e) => {
      e.preventDefault();
      e.stopPropagation();
      openLibOrgModal({ scope: "bank", fromBank: b });
    });
    head.addEventListener("click", () => {
      if (libOrg.busy) return;
      libOrg.selectedSlot = null;
      libOrg.selectedScene = null;
      if (libOrg.selectedBank === null) {
        libOrg.selectedBank = b;
        setLibOrgHint(`Banco ${String(b).padStart(2, "0")} seleccionado como origen · Tocá otro banco para aplicar (${libOrg.mode}).`);
        renderLibraryItems(presets, start);
      } else if (libOrg.selectedBank === b) {
        libOrg.selectedBank = null;
        setLibOrgHint("Selección cancelada.");
        renderLibraryItems(presets, start);
      } else {
        void executeBankOrganize(libOrg.mode, libOrg.selectedBank, b);
      }
    });

    card.addEventListener("dragover", (e) => {
      if (libOrg.dragKind === "bank" && libOrg.dragVal !== b) {
        e.preventDefault();
        card.classList.add("org-over");
      }
    });
    card.addEventListener("dragleave", (e) => {
      if (!card.contains(e.relatedTarget)) card.classList.remove("org-over");
    });
    card.addEventListener("drop", (e) => {
      if (libOrg.dragKind !== "bank") return;
      e.preventDefault();
      const fb = libOrg.dragVal;
      cleanupOrgDragState();
      if (fb && fb !== b) void executeBankOrganize(libOrg.mode, fb, b);
    });

    const slotsWrap = document.createElement("div");
    slotsWrap.className = "lib-bank-slots";
    const s0 = (b - 1) * 4;
    const slotTagsMap = window.getSlotTagsMap?.() || {};
    const activeTagF = (window.__gp200ActiveTag || "").toLowerCase();
    let bankHasMatch = !activeTagF;
    for (let k = 0; k < 4; k++) {
      const s = s0 + k;
      const pr = bySlot.get(s) || { slot: s, position: slotLabel(s), name: "—" };
      const sTags = slotTagsMap[String(s)] || [];
      if (activeTagF && !sTags.some((t) => t.toLowerCase() === activeTagF)) {
        continue;
      }
      bankHasMatch = true;
      const item = document.createElement("div");
      item.className = "lib-item org-draggable"
        + (s === curIdx ? " current" : "")
        + (libOrg.selectedSlot === s ? " org-selected" : "")
        + (libOrg.justMovedSlots.has(s) ? " org-just-moved" : "");
      item.draggable = true;
      const tagChips = sTags.slice(0, 2).map((t) => (window.renderTagChipHtml ? window.renderTagChipHtml(t) : `<span class="tag-chip">${escHtml(t)}</span>`)).join("");
      item.innerHTML = `<span class="lib-drag-grip">⋮⋮</span><span class="lib-pos">${pr.position}</span><span class="lib-name">${escHtml(pr.name)}</span><span class="lib-item-tags">${tagChips}</span><button type="button" class="lib-item-tag-btn${sTags.length ? " has-tags" : ""}" title="Etiquetas de ${pr.position}"><svg class="ui-ico" viewBox="0 0 24 24"><path d="M20.59 13.41l-7.17 7.17a2 2 0 0 1-2.83 0L2 12V2h10l8.59 8.59a2 2 0 0 1 0 2.82z"/><line x1="7" y1="7" x2="7.01" y2="7"/></svg></button>`;
      item.querySelector(".lib-item-tag-btn")?.addEventListener("click", (ev) => {
        ev.stopPropagation();
        window.openPresetTagModal?.({ slot: s, label: `${pr.position} · ${pr.name}`, tags: sTags });
      });
      item.addEventListener("contextmenu", (ev) => {
        ev.preventDefault();
        ev.stopPropagation();
        openLibOrgModal({ scope: "preset", fromSlot: s });
      });

      item.addEventListener("dragstart", (e) => {
        if (libOrg.busy) { e.preventDefault(); return; }
        e.stopPropagation();
        libOrg.dragKind = "slot";
        libOrg.dragVal = s;
        document.body.classList.add("org-is-dragging");
        item.classList.add("org-dragging");
        try { e.dataTransfer.setData("text/plain", `slot:${s}`); e.dataTransfer.effectAllowed = "move"; } catch (_) {}
        makePcDragGhost(e, `${pr.position} · ${pr.name}`);
      });
      item.addEventListener("dragend", cleanupOrgDragState);
      item.addEventListener("dragover", (e) => {
        if (libOrg.dragKind === "slot" && libOrg.dragVal !== s) {
          e.preventDefault();
          e.stopPropagation();
          item.classList.add("org-over");
        }
      });
      item.addEventListener("dragleave", (e) => {
        if (!item.contains(e.relatedTarget)) item.classList.remove("org-over");
      });
      item.addEventListener("drop", (e) => {
        if (libOrg.dragKind !== "slot") return;
        e.preventDefault();
        e.stopPropagation();
        const fs = libOrg.dragVal;
        cleanupOrgDragState();
        if (Number.isInteger(fs) && fs !== s) void executePresetOrganize(libOrg.mode, fs, s);
      });
      item.dataset.slot = String(s);
      item.addEventListener("click", async () => {
        if (libOrg.busy) return;
        if (!libOrg.clickPick) {
          // Stay in Organizer view while auditioning/selecting presets!
          grid.querySelectorAll(".lib-item.current").forEach((el) => el.classList.remove("current"));
          item.classList.add("current");
          try {
            resetToneHistory();
            state.device = await api("/api/preset/select", { method: "POST", body: { slot: s } });
            renderAll();
            if (typeof renderLibOrgScenes === "function") renderLibOrgScenes();
            toast(`Activo ${pr.position} · ${state.device.preset.name} (seguís en Organizar)`, "ok");
          } catch (err) { toast(err.message, "error"); }
          return;
        }
        libOrg.selectedBank = null;
        libOrg.selectedScene = null;
        if (libOrg.selectedSlot === null) {
          libOrg.selectedSlot = s;
          setLibOrgHint(`Preset ${pr.position} seleccionado como origen · Tocá el destino para aplicar (${libOrg.mode}).`);
          renderLibraryItems(presets, start);
        } else if (libOrg.selectedSlot === s) {
          libOrg.selectedSlot = null;
          setLibOrgHint("Selección cancelada.");
          renderLibraryItems(presets, start);
        } else {
          void executePresetOrganize(libOrg.mode, libOrg.selectedSlot, s);
        }
      });
      item.addEventListener("dblclick", async () => {
        if (libOrg.busy) return;
        try {
          resetToneHistory();
          state.device = await api("/api/preset/select", { method: "POST", body: { slot: s } });
          renderAll();
          switchTab("editor");
        } catch (err) { toast(err.message, "error"); }
      });
      slotsWrap.appendChild(item);
    }

    if (!bankHasMatch) continue;
    card.appendChild(head);
    card.appendChild(slotsWrap);
    frag.appendChild(card);
  }
  if (!frag.childNodes.length && window.__gp200ActiveTag) {
    const empty = document.createElement("div");
    empty.className = "lib-hub-empty";
    empty.style.gridColumn = "1 / -1";
    empty.innerHTML = `<strong>Sin presets en este rango con la etiqueta «${escHtml(window.__gp200ActiveTag)}»</strong><span>Elegí «Todos los Bancos (01–64)» arriba o quitá el filtro de etiqueta.</span>`;
    frag.appendChild(empty);
  }
  grid.replaceChildren(frag);
  grid.scrollTop = savedScrollTop;
}

window.__gp200ActiveTag = "";
window.renderGp200TagFilterBar = function renderGp200TagFilterBar() {
  const bar = $("libSlotTagFilterBar");
  if (!bar) return;
  const map = window.getSlotTagsMap?.() || {};
  const used = new Set();
  Object.values(map).forEach((arr) => (arr || []).forEach((t) => used.add(t)));
  const tags = Array.from(used);
  bar.innerHTML = "";
  if (!tags.length) return;
  const allBtn = document.createElement("button");
  allBtn.type = "button";
  allBtn.className = `tag-chip tag-filter-btn${!window.__gp200ActiveTag ? " active" : ""}`;
  allBtn.textContent = "Todas las etiquetas";
  allBtn.addEventListener("click", () => {
    window.__gp200ActiveTag = "";
    window.renderGp200TagFilterBar();
    renderLibraryFromCacheOrLoad();
  });
  bar.appendChild(allBtn);
  tags.forEach((tag) => {
    const b = document.createElement("button");
    b.type = "button";
    const on = window.__gp200ActiveTag.toLowerCase() === tag.toLowerCase();
    b.className = `tag-chip tag-filter-btn${on ? " active" : ""}`;
    b.textContent = tag;
    b.addEventListener("click", () => {
      window.__gp200ActiveTag = on ? "" : tag;
      window.renderGp200TagFilterBar();
      renderLibraryFromCacheOrLoad();
    });
    bar.appendChild(b);
  });
};
window.renderGp200LibraryRefresh = () => {
  window.renderGp200TagFilterBar?.();
  renderLibraryFromCacheOrLoad();
};

/* ==================== RIGHT-CLICK ORGANIZER POPUP MODAL ==================== */
const orgModalState = {
  action: "swap",
  scope: "preset",
  fromSlot: 0,
  toSlot: 1,
  fromBank: 1,
  toBank: 2,
  selectedScene: null,
};

function renderOrgModalLists() {
  const fromList = $("orgFromList");
  const toList = $("orgToList");
  if (!fromList || !toList) return;
  const names = state.presetNames || {};
  const fq = ($("orgFromSearch")?.value || "").trim().toLowerCase();
  const tq = ($("orgToSearch")?.value || "").trim().toLowerCase();
  const isBank = orgModalState.scope === "bank";

  if ($("orgFromLbl")) $("orgFromLbl").textContent = isBank ? "BANCO ORIGEN (A MOVER)" : "PRESET ORIGEN (A MOVER)";
  if ($("orgToLbl")) $("orgToLbl").textContent = isBank ? "BANCO DESTINO" : "PRESET DESTINO";
  if ($("orgFromBadge")) $("orgFromBadge").textContent = isBank ? `Banco ${String(orgModalState.fromBank).padStart(2, "0")}` : slotLabel(orgModalState.fromSlot);
  if ($("orgToBadge")) $("orgToBadge").textContent = isBank ? `Banco ${String(orgModalState.toBank).padStart(2, "0")}` : slotLabel(orgModalState.toSlot);
  if ($("orgDualArrow")) $("orgDualArrow").textContent = orgModalState.action === "swap" ? "⇄" : (orgModalState.action === "copy" ? "⧉" : "→");
  if ($("btnOrgModalTagShortcut")) $("btnOrgModalTagShortcut").classList.toggle("hidden", isBank);

  const buildList = (container, query, selectedVal, onPick) => {
    const frag = document.createDocumentFragment();
    if (isBank) {
      for (let b = 1; b <= 64; b++) {
        const s0 = (b - 1) * 4;
        const preview = [0, 1, 2, 3].map((k) => names[s0 + k] || names[String(s0 + k)] || "—").join(" · ");
        const lbl = `Banco ${String(b).padStart(2, "0")}`;
        if (query && !`${lbl} ${preview}`.toLowerCase().includes(query)) continue;
        const btn = document.createElement("button");
        btn.type = "button";
        btn.className = `org-pick-row${selectedVal === b ? " active" : ""}`;
        btn.innerHTML = `<span class="org-pick-pos">B${String(b).padStart(2, "0")}</span><span style="overflow:hidden;text-overflow:ellipsis;white-space:nowrap;">${escHtml(preview)}</span>`;
        btn.addEventListener("click", () => { onPick(b); renderOrgModalLists(); });
        frag.appendChild(btn);
      }
    } else {
      for (let s = 0; s < 256; s++) {
        const pos = slotLabel(s);
        const nm = names[s] || names[String(s)] || "—";
        if (query && !`${pos} ${nm}`.toLowerCase().includes(query)) continue;
        const btn = document.createElement("button");
        btn.type = "button";
        btn.className = `org-pick-row${selectedVal === s ? " active" : ""}`;
        btn.innerHTML = `<span class="org-pick-pos">${pos}</span><span style="overflow:hidden;text-overflow:ellipsis;white-space:nowrap;">${escHtml(nm)}</span>`;
        btn.addEventListener("click", () => { onPick(s); renderOrgModalLists(); });
        frag.appendChild(btn);
      }
    }
    container.replaceChildren(frag);
    const act = container.querySelector(".org-pick-row.active");
    if (act) act.scrollIntoView({ block: "nearest" });
  };

  buildList(fromList, fq, isBank ? orgModalState.fromBank : orgModalState.fromSlot, (v) => {
    if (isBank) orgModalState.fromBank = v;
    else orgModalState.fromSlot = v;
  });
  buildList(toList, tq, isBank ? orgModalState.toBank : orgModalState.toSlot, (v) => {
    if (isBank) orgModalState.toBank = v;
    else orgModalState.toSlot = v;
  });
}

function renderOrgModalScenes() {
  const wrap = $("orgModalScenePills");
  if (!wrap) return;
  const sc = state.device?.scenes;
  const letters = ["A", "B", "C", "D"];
  wrap.innerHTML = "";
  letters.forEach((L, idx) => {
    const used = Array.isArray(sc?.captured) ? !!sc.captured[idx] : false;
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = `org-modal-scene-btn${orgModalState.selectedScene === idx ? " selected" : ""}`;
    btn.innerHTML = `<span>Escena ${L}</span><span class="hint" style="font-size:10px;">${used ? "Lista" : "Vacía"}</span>`;
    btn.addEventListener("click", async () => {
      if (orgModalState.selectedScene === null) {
        orgModalState.selectedScene = idx;
        if ($("orgModalSceneHint")) $("orgModalSceneHint").textContent = `Escena ${L} elegida · tocá otra escena para aplicar (${orgModalState.action})`;
        renderOrgModalScenes();
      } else if (orgModalState.selectedScene === idx) {
        orgModalState.selectedScene = null;
        if ($("orgModalSceneHint")) $("orgModalSceneHint").textContent = "Tocá dos escenas para intercambiarlas o copiarlas";
        renderOrgModalScenes();
      } else {
        const fromSc = orgModalState.selectedScene;
        orgModalState.selectedScene = null;
        await executeSceneOrganize(orgModalState.action, fromSc, idx);
        renderOrgModalScenes();
      }
    });
    wrap.appendChild(btn);
  });
}

function openLibOrgModal({ scope = "preset", fromSlot = null, fromBank = null, action = null } = {}) {
  const modal = $("libOrgModal");
  if (!modal) return;
  const curIdx = Number(state.device?.preset?.index ?? 0);
  orgModalState.scope = scope === "bank" ? "bank" : "preset";
  if (action) orgModalState.action = action;
  if (fromSlot != null) {
    orgModalState.fromSlot = Math.max(0, Math.min(255, Number(fromSlot)));
    orgModalState.toSlot = (orgModalState.fromSlot + 1) % 256;
  } else if (scope !== "bank") {
    orgModalState.fromSlot = curIdx;
    orgModalState.toSlot = (curIdx + 1) % 256;
  }
  if (fromBank != null) {
    orgModalState.fromBank = Math.max(1, Math.min(64, Number(fromBank)));
    orgModalState.toBank = orgModalState.fromBank < 64 ? orgModalState.fromBank + 1 : 1;
  } else {
    orgModalState.fromBank = Math.floor(orgModalState.fromSlot / 4) + 1;
    orgModalState.toBank = orgModalState.fromBank < 64 ? orgModalState.fromBank + 1 : 1;
  }
  orgModalState.selectedScene = null;

  document.querySelectorAll("#orgModalActionRow .seg-btn").forEach((b) => b.classList.toggle("active", b.dataset.omact === orgModalState.action));
  document.querySelectorAll("#orgModalScopeRow .seg-btn").forEach((b) => b.classList.toggle("active", b.dataset.omscope === orgModalState.scope));
  if ($("orgModalIncludeScenes") && $("libOrgIncludeScenes")) {
    $("orgModalIncludeScenes").checked = $("libOrgIncludeScenes").checked;
  }
  if ($("orgFromSearch")) $("orgFromSearch").value = "";
  if ($("orgToSearch")) $("orgToSearch").value = "";
  renderOrgModalLists();
  renderOrgModalScenes();
  modal.classList.remove("hidden");
}

function renderLibraryFromCacheOrLoad() {
  const grid = $("libraryGrid");
  if (!grid) return;
  const rawRange = $("libBankRange")?.value || "0";
  const isAll = rawRange === "all";
  const start = isAll ? 0 : Number(rawRange);
  const count = isAll ? 256 : 32;
  const names = state.presetNames || {};
  const hasRangeNames = Object.keys(names).some((k) => Number(k) >= start && Number(k) < start + count);
  if (libOrg.active) populateLibOrganizerSelects();
  if (hasRangeNames || isAll) {
    const presets = [];
    for (let s = start; s < start + count; s++) {
      presets.push({ slot: s, position: slotLabel(s), name: names[String(s)] || "—" });
    }
    renderLibraryItems(presets, start);
    return;
  }
  if (state.device?.connected && !state.device?.offlineMode) {
    void loadLibraryRange();
  }
}

async function loadLibraryRange() {
  const rawRange = $("libBankRange").value;
  const isAll = rawRange === "all";
  const start = isAll ? 0 : Number(rawRange);
  const count = isAll ? 256 : 32;
  const grid = $("libraryGrid");
  grid.innerHTML = `<div class="hint">Leyendo ${count} presets desde la GP-200...</div>`;
  try {
    const res = await api(`/api/library?start=${start}&count=${count}`);
    if (res.presets) {
      res.presets.forEach((pr) => { state.presetNames[String(pr.slot)] = pr.name; });
      if (libOrg.active) populateLibOrganizerSelects();
      renderLibraryItems(res.presets, start);
    }
  } catch (err) { grid.innerHTML = `<div class="hint">Error: ${escHtml(err.message)}</div>`; }
}

async function loadLocalFirmware() {
  try {
    const data = await api("/api/firmware/local");
    if ($("fwRootPath")) $("fwRootPath").textContent = "";
    const renderBins = (id, list, empty, category) => {
      const el = $(id);
      el.innerHTML = "";
      if (!list.length) { el.innerHTML = `<div class="hint">${empty}</div>`; return; }
      list.forEach((b) => {
        const div = document.createElement("div");
        div.className = "fw-item";
        const isBin = String(b.name || "").toLowerCase().endsWith(".bin");
        div.innerHTML = `
          <div>
            <strong>${escHtml(b.name)}</strong> <span class="badge">${(b.size / 1024 / 1024).toFixed(2)} MB</span>
            <div class="hint">${escHtml(b.detected || "")}</div>
            <div class="fw-meta">SHA-256: ${escHtml(b.sha256)}</div>
          </div>
          ${isBin ? `<button type="button" class="btn btn-accent btn-sm fw-load-flash-btn">${uiIco("bolt")} Cargar en flasher</button>` : ""}
        `;
        const loadBtn = div.querySelector(".fw-load-flash-btn");
        if (loadBtn) {
          loadBtn.addEventListener("click", () => inspectFirmwareForFlash({ category, filename: b.name }));
        }
        el.appendChild(div);
      });
    };
    renderBins("fwStockList", data.stock, "Todavía no guardaste tu firmware .bin Stock original acá.", "stock");
    renderBins("fwModList", data.mod, "Todavía no guardaste ningún firmware .bin Mod acá.", "mod");

    const pEl = $("fwPatchersList");
    if (pEl) {
      pEl.innerHTML = "";
      if (!data.patchers.length) {
        pEl.innerHTML = `<div class="hint">Sin patchers descargados todavía.</div>`;
      } else {
        data.patchers.forEach((p) => {
          const div = document.createElement("div");
          div.className = "fw-item";
          div.innerHTML = `<div><strong>${escHtml(p.name)}</strong> <span class="badge">${(p.size / 1024 / 1024).toFixed(2)} MB</span><div class="fw-meta">${escHtml(p.path)}</div></div><a class="btn btn-primary btn-sm" href="/firmware/patcher/${encodeURIComponent(p.name)}" target="_blank">Abrir Patcher</a>`;
          pEl.appendChild(div);
        });
      }
    }
  } catch (err) { toast(err.message, "error"); }
}

/* ==================== NATIVE LINUX FIRMWARE FLASHER ==================== */
const fwFlasher = {
  timer: null,
  mode: "mod",      // "mod" (default auto) | "stock" (auto) | "manual" (.bin)
  catalog: null,    // { latestMod, latestStock, cachedStock }
  source: null,     // { filename, contentBase64 } or { category, filename }
  summary: null,    // validated FRMW summary
  lastStatus: null,
  wasRunning: false,
};

function setFwFlashMode(mode) {
  fwFlasher.mode = mode;
  document.querySelectorAll(".fw-source-card").forEach((c) => {
    c.classList.toggle("active", c.dataset.fwsrc === mode);
  });
  const gpfReady = true;
  $("fwAutoModOpts")?.classList.toggle("hidden", mode !== "mod");
  $("fwGpForgeOpts")?.classList.toggle("hidden", mode !== "gpforge");
  $("fwGpSnapOpts")?.classList.toggle("hidden", mode !== "gpsnap");
  $("fwStockOpts")?.classList.toggle("hidden", mode !== "stock");
  $("fwDropzone")?.classList.toggle("hidden", mode !== "manual");
  if (mode !== "manual") $("fwInspectErr")?.classList.add("hidden");
  renderFwGpForgeStatus();
  updateFwFlashButtonState();
}

function renderFwGpForgeStatus() {
  const gpf = fwFlasher.catalog?.latestGpForge;
  const badge = $("fwOnlineGpForgeVer");
  const txt = $("fwGpForgeStatusText");
  const ver = gpf?.version || "v21";
  if (badge) {
    badge.textContent = `GP FORGE · ${ver}`;
    badge.classList.add("is-gpf-ready");
  }
  if (txt) {
    const fn = gpf?.filename || "GP200_GPForge_v21.bin";
    const mb = gpf?.size ? ` (${(gpf.size / (1024 * 1024)).toFixed(2)} MB · SHA-256 verificado)` : " (SHA-256 verificado)";
    txt.innerHTML = gpf?.localReady
      ? `<strong>✓ Imagen lista en caché:</strong> <code>${escHtml(fn)}</code>${mb} · Instalación directa en 1 clic.`
      : `<strong>✓ Descarga directa 1-clic:</strong> <code>${escHtml(fn)}</code>${mb} · Se descarga, verifica e instala automáticamente sin necesitar ningún .bin previo.`;
  }
  if ($("fwGpForgeDiscordLink") && gpf?.discordUrl) $("fwGpForgeDiscordLink").href = gpf.discordUrl;
  if ($("fwGpForgeSiteLink") && gpf?.siteUrl) $("fwGpForgeSiteLink").href = gpf.siteUrl;
}

async function loadFwOnlineCatalog() {
  try {
    const cat = await api("/api/firmware/online-catalog");
    fwFlasher.catalog = cat;
    const modEl = $("fwOnlineModVer");
    if (modEl) {
      if (cat.latestMod?.name) {
        const clean = cat.latestMod.name.replace(/\.html$/i, "");
        modEl.textContent = clean;
      } else {
        modEl.textContent = "Sin conexión";
      }
    }
    const gsEl = $("fwOnlineGpSnapVer");
    if (gsEl && cat.latestGpSnap?.version) {
      gsEl.textContent = `GP-SNAP · v${cat.latestGpSnap.version}`;
    }
    renderFwGpForgeStatus();
    if (fwFlasher.mode === "gpforge") {
      $("fwDropzone")?.classList.add("hidden");
    }
    const stkEl = $("fwOnlineStockVer");
    if (stkEl) {
      if (cat.latestStock?.version) {
        stkEl.textContent = cat.latestStock.version;
      } else if (cat.cachedStock?.name) {
        stkEl.textContent = "Local listo";
      } else {
        stkEl.textContent = "Sin conexión";
      }
    }
    updateFwFlashButtonState();
  } catch (_) {}
}

function updateFwFlashButtonState() {
  const btn = $("btnFwStartFlash");
  if (!btn) return;
  const st = fwFlasher.lastStatus;
  const usbBoot = !!st?.usb?.bootloaderReady;
  const usbNormal = !!st?.usb?.normalReady;
  const usbAny = usbBoot || usbNormal;
  const running = !!st?.running;
  const readyForMode = fwFlasher.mode === "manual" ? !!fwFlasher.summary : true;
  btn.disabled = running || !usbAny || !readyForMode;
  if (running) {
    btn.innerHTML = `${uiIco("loader", "ui-ico-spin")} Actualizando...`;
  } else if (fwFlasher.mode === "mod") {
    const v = fwFlasher.catalog?.latestMod?.name ? fwFlasher.catalog.latestMod.name.replace(/\.html$/i, "") : "Mod";
    btn.innerHTML = `${uiIco("bolt")} Actualizar a ${escHtml(v)}`;
  } else if (fwFlasher.mode === "gpforge") {
    const v = fwFlasher.catalog?.latestGpForge?.version || "v38";
    btn.innerHTML = `${uiIco("bolt")} Instalar GP Forge ${escHtml(v)}`;
  } else if (fwFlasher.mode === "gpsnap") {
    const v = fwFlasher.catalog?.latestGpSnap?.version || "1.0.0";
    btn.innerHTML = `${uiIco("bolt")} Instalar GP-Snap v${escHtml(v)}`;
  } else if (fwFlasher.mode === "stock") {
    const v = fwFlasher.catalog?.latestStock?.version || "Stock";
    btn.innerHTML = `${uiIco("bolt")} Instalar Stock oficial (${escHtml(v)})`;
  } else {
    btn.innerHTML = `${uiIco("bolt")} Actualizar con .bin seleccionado`;
  }
  if ($("btnFwProbeBoot")) $("btnFwProbeBoot").disabled = running || !usbBoot;
  if ($("btnFwCancelFlash")) $("btnFwCancelFlash").classList.toggle("hidden", !running);
  if ($("btnFwReconnectEditor")) {
    $("btnFwReconnectEditor").classList.toggle("hidden", !(st?.completed && !running));
  }
}

function fmtEta(sec) {
  if (sec === null || sec === undefined || !Number.isFinite(sec)) return "--";
  const s = Math.max(0, Math.round(sec));
  const m = Math.floor(s / 60);
  const r = s % 60;
  return m > 0 ? `${m}m ${String(r).padStart(2, "0")}s` : `${r}s`;
}

function friendlyFwPhase(st) {
  switch (st.phase) {
    case "downloading": return "Descargando y preparando firmware...";
    case "preflight": return "Preparando imagen...";
    case "entering_bootloader": return "Pasando la GP-200 a Modo Update...";
    case "waiting_bootloader": return "Esperando Modo Update (84EF:002B)...";
    case "identity": return "Verificando bootloader...";
    case "section_setup": return st.sectionLabel || "Preparando sección...";
    case "flashing": return st.sectionLabel || "Escribiendo firmware...";
    case "finalizing": return "Verificando cierre...";
    case "rebooting": return "Reiniciando GP-200...";
    case "waiting_reboot": return "Esperando reinicio en Modo Normal...";
    case "done": return "¡Actualización completada!";
    case "error": return "Actualización detenida";
    default: return "Listo";
  }
}

function renderFwFlasherStatus(st) {
  fwFlasher.lastStatus = st;
  const usb = st?.usb || {};
  const badge = $("fwUsbBadge");
  const banner = $("fwUsbStatusText");
  if (badge) {
    badge.classList.remove("boot", "normal", "off");
    if (usb.bootloaderReady) {
      badge.classList.add("boot");
      badge.textContent = "● MODO UPDATE";
    } else if (usb.normalReady) {
      badge.classList.add("normal");
      badge.textContent = "● GP-200 CONECTADA";
    } else {
      badge.classList.add("off");
      badge.textContent = usb.platformSupported === false ? "SOLO LINUX" : "DESCONECTADA";
    }
  }
  const topPill = $("connStatusPill");
  if (topPill && usb.bootloaderReady && !state.device?.connected) {
    topPill.classList.remove("is-offline", "is-live", "is-gpsnap", "is-gpforge");
    topPill.classList.add("is-boot");
    topPill.textContent = "● MODO UPDATE";
  } else if (topPill && !usb.bootloaderReady) {
    topPill.classList.remove("is-boot");
  }
  if (banner) {
    if (usb.bootloaderReady) {
      banner.textContent = `GP-200 en Modo Update (${usb.vidPid}) · Lista para escribir firmware.`;
    } else if (usb.normalReady) {
      banner.textContent = `GP-200 conectada por USB (${usb.vidPid}) · Elegí un .bin y tocá «Actualizar Firmware».`;
    } else {
      banner.textContent = usb.message || "Conectá tu Valeton GP-200 por USB.";
    }
  }

  const progWrap = $("fwProgressWrap");
  if (progWrap) {
    if (st.running) fwFlasher.startedInThisSession = true;
    const showProg = !!(st.running || st.error || (st.completed && fwFlasher.startedInThisSession));
    progWrap.classList.toggle("hidden", !showProg);
    if (showProg) {
      $("fwProgressSection").textContent = friendlyFwPhase(st);
      const pct = Number(st.percent || 0);
      $("fwProgressPct").textContent = `${pct.toFixed(pct === 100 || pct === 0 ? 0 : 1)}%`;
      $("fwProgressFill").style.width = `${Math.max(0, Math.min(100, pct))}%`;
      const rate = st.blocksPerSec ? ` · ${st.blocksPerSec} blk/s` : "";
      $("fwProgressBlocks").textContent = st.totalBlocks > 0
        ? `${Number(st.blocksSent || 0).toLocaleString()} / ${Number(st.totalBlocks || 0).toLocaleString()} bloques${rate}`
        : (st.phase === "waiting_bootloader" ? "Esperando bootloader 84EF:002B..." : "Iniciando...");
      $("fwProgressEta").textContent = st.completed ? "Completado ✓" : (st.etaSec != null ? `Restante: ${fmtEta(st.etaSec)}` : "");
    }
  }

  const statusBox = $("fwFlashStatusBox");
  if (statusBox && st.message) {
    statusBox.textContent = st.message;
  }

  if (fwFlasher.wasRunning && !st.running) {
    if (st.completed) toast("¡Firmware actualizado correctamente en la GP-200!", "ok");
    else if (st.error) toast(st.error, "error");
  }
  fwFlasher.wasRunning = !!st.running;
  updateFwFlashButtonState();
}

async function pollFwFlasherStatus() {
  try {
    const st = await api("/api/firmware/flasher/status", { allowErrorField: true });
    renderFwFlasherStatus(st);
    const delay = st.running ? 350 : 2000;
    const fwTabActive = $("tab-firmware")?.classList.contains("active");
    if (st.running || fwTabActive) {
      clearTimeout(fwFlasher.timer);
      fwFlasher.timer = setTimeout(pollFwFlasherStatus, delay);
    }
  } catch (_) {
    if ($("tab-firmware")?.classList.contains("active")) {
      clearTimeout(fwFlasher.timer);
      fwFlasher.timer = setTimeout(pollFwFlasherStatus, 2500);
    }
  }
}

function startFwFlasherPoll() {
  clearTimeout(fwFlasher.timer);
  pollFwFlasherStatus();
}

async function inspectFirmwareForFlash(payload) {
  setFwFlashMode("manual");
  const dz = $("fwDropzone");
  const errBox = $("fwInspectErr");
  if (errBox) { errBox.classList.add("hidden"); errBox.textContent = ""; }
  try {
    const res = await api("/api/firmware/flasher/inspect", { method: "POST", body: payload });
    fwFlasher.source = payload;
    fwFlasher.summary = res;
    if (dz) dz.classList.add("loaded");
    $("fwDropEmpty")?.classList.add("hidden");
    $("fwDropLoaded")?.classList.remove("hidden");
    if ($("fwFileName")) $("fwFileName").textContent = res.filename;
    if ($("fwFileVerBadge")) $("fwFileVerBadge").textContent = `${res.model} · ${res.versionPretty}`;
    if ($("fwFileDesc")) $("fwFileDesc").textContent = res.detectedLabel;
    if ($("fwFileMeta")) {
      $("fwFileMeta").textContent =
        `${(res.bytes / 1024 / 1024).toFixed(2)} MB · Checksum ${res.checksumByte} ✓ · ${Number(res.estimatedBlocks).toLocaleString()} bloques (~1m 45s) · SHA ${res.sha256.slice(0, 12)}…`;
    }
    $("fwLinuxFlasherCard")?.scrollIntoView({ behavior: "smooth", block: "nearest" });
    toast(`Listo para actualizar: ${res.filename}`, "ok");
  } catch (err) {
    fwFlasher.source = null;
    fwFlasher.summary = null;
    if (dz) dz.classList.remove("loaded");
    $("fwDropEmpty")?.classList.remove("hidden");
    $("fwDropLoaded")?.classList.add("hidden");
    if (errBox) {
      errBox.textContent = `✗ Archivo no válido: ${err.message}`;
      errBox.classList.remove("hidden");
    }
    toast(err.message, "error");
  } finally {
    updateFwFlashButtonState();
  }
}

async function checkFwUpdates() {
  const box = $("fwRemoteBox");
  if (!box) return;
  box.textContent = "Consultando GitHub (Goaltoday/GP-200-FIRMWARE-MODS)...";
  try {
    const res = await api("/api/firmware/updates");
    box.innerHTML = "";
    if (res.latestPatcher) {
      const top = document.createElement("div");
      top.className = "fw-item";
      top.style.marginBottom = "10px";
      top.innerHTML = `<div><strong>Último patcher: ${escHtml(res.latestPatcher.name)}</strong><div class="hint">${(res.latestPatcher.size / 1024 / 1024).toFixed(2)} MB · ${res.latestPatcher.downloaded ? "Ya descargado" : "Disponible"}</div></div><button class="btn btn-accent btn-sm" id="btnDlLatest">Descargar offline</button>`;
      box.appendChild(top);
      top.querySelector("#btnDlLatest").addEventListener("click", async () => {
        toast(`Descargando ${res.latestPatcher.name}...`);
        try {
          await api("/api/firmware/download-patcher", { method: "POST", body: { filename: res.latestPatcher.name } });
          toast(`${res.latestPatcher.name} descargado para uso offline`, "ok");
          await loadLocalFirmware();
        } catch (err) { toast(err.message, "error"); }
      });
    }
    if (res.changelog) {
      const pre = document.createElement("pre");
      pre.style.cssText = "margin:8px 0 0;white-space:pre-wrap;font-family:inherit;font-size:12px;max-height:210px;overflow:auto;";
      pre.textContent = res.changelog;
      box.appendChild(pre);
    }
  } catch (err) { box.textContent = "Error consultando GitHub (¿sin conexión?): " + err.message; }
}

async function runFullBackup(statusEl) {
  if (statusEl) {
    statusEl.classList.remove("hidden");
    statusEl.textContent = "Respaldando los 256 presets desde la GP-200 (~15–25 s)...";
  }
  toast("Iniciando backup de 256 presets...");
  try {
    const res = await api("/api/backup/presets", { method: "POST", body: { start: 0, count: 256 } });
    const msg = `Backup completo: ${res.count} presets guardados en ${res.directory}${res.zipName ? ` (${res.zipName})` : ""}`;
    if (statusEl) statusEl.textContent = msg;
    toast(msg, "ok");
    window.refreshLibraryHubs?.();
    if (res.zipName) {
      state.lastBackupZipName = res.zipName;
      state.lastBackupZipUrl = `/api/backups/download?id=${encodeURIComponent(res.zipName)}`;
      const dl = $("btnLibBackupDownload");
      if (dl) {
        $("libBackupBox")?.classList.remove("hidden");
        if ($("libBackupLabel")) $("libBackupLabel").textContent = `Respaldo completo: ${res.count} presets`;
        if ($("libBackupSub")) $("libBackupSub").textContent = `Guardado en ${res.directory} · Listo para exportar .zip`;
        if ($("libBackupPct")) $("libBackupPct").textContent = "100%";
        if ($("libBackupFill")) $("libBackupFill").style.width = "100%";
        dl.classList.remove("hidden");
      }
    }
    window.refreshLibraryHubs?.();
  } catch (err) {
    if (statusEl) statusEl.textContent = "Error: " + err.message;
    toast(err.message, "error");
  }
}
window.runFullBackup = runFullBackup;

/* ==================== NAVIGATION & EVENTS ==================== */
function switchTab(name) {
  document.body.dataset.activeTab = name;
  document.querySelectorAll(".tab").forEach((b) => b.classList.toggle("active", b.dataset.tab === name));
  document.querySelectorAll(".tab-panel").forEach((p) => p.classList.toggle("active", p.id === `tab-${name}`));
  if (name === "global") loadGlobalSettings();
  if (name === "nam") {
    if (state.namSlots.length === 0) {
      if (state.device?.connected) loadNamSlots();
      else $("namStatusBox").textContent = "GP-200 desconectada · Igual podés buscar en TONE3000 y guardar capturas A2 Lite en tu biblioteca local.";
    }
    loadNamLibrary();
    loadT3kStatus();
    loadUserIrs();
  }
  if (name === "library") {
    loadOfflineLibrary();
    window.refreshLibraryHubs?.();
    renderLibraryFromCacheOrLoad();
  }
  if (name === "firmware") {
    loadLocalFirmware();
    loadFwOnlineCatalog();
    startFwFlasherPoll();
    loadFxLabStatus(false);
  }
  if (typeof window.__onPcTabSwitch === "function") window.__onPcTabSwitch(name);
}

function switchGlobalSec(name) {
  document.querySelectorAll(".gnav-btn").forEach((b) => b.classList.toggle("active", b.dataset.gsec === name));
  document.querySelectorAll(".gsec").forEach((p) => p.classList.toggle("active", p.id === `gsec-${name}`));
  if (name === "eq") requestAnimationFrame(() => state.settings?.eqMap && drawEqSvg(state.settings.eqMap));
}

async function connectAndSync(manual = false) {
  try {
    $("connSubtitle").textContent = "Conectando a la GP-200 por USB-MIDI...";
    state.device = await api("/api/connect", { method: "POST" });
    state.catalog = await api("/api/catalog");
    rememberSnapshot(state.device);
    renderAll();
    window.refreshSavedPresetsUnified?.();
    toast(`Conectada · ${state.device.preset.position} ${state.device.preset.name}`, "ok");
  } catch (err) {
    $("connDot").classList.remove("online");
    const rawMsg = String(err?.message || "No se pudo conectar con la GP-200");
    const isActionableErr = /ocupad|timeout|bootloader|update|falló|código|permiso|sysex/i.test(rawMsg);
    // Auto-enter Offline Studio so the user can create/edit presets anywhere without the GP-200!
    try {
      state.catalog = await api("/api/catalog");
      const namesRes = await api("/api/presets/names");
      if (namesRes.names) state.presetNames = namesRes.names;
      state.device = await api("/api/offline/enter", { method: "POST", body: { mode: "new" } });
      renderAll();
      if (manual || isActionableErr) {
        $("connSubtitle").textContent = rawMsg;
        toast(rawMsg, "error");
      } else {
        toast("GP-200 no detectada · Modo Offline Studio listo para crear o editar presets", "ok");
      }
    } catch (_) {
      $("connSubtitle").textContent = "Desconectada: " + rawMsg;
      toast(rawMsg, "error");
    }
  }
}

function wireEvents() {
  document.querySelectorAll(".tab").forEach((b) => b.addEventListener("click", () => switchTab(b.dataset.tab)));
  document.querySelectorAll(".gnav-btn").forEach((b) => b.addEventListener("click", () => switchGlobalSec(b.dataset.gsec)));
  $("btnReloadGlobal").addEventListener("click", loadGlobalSettings);

  $("btnReconnect").addEventListener("click", () => connectAndSync(true));
  $("btnRefresh").addEventListener("click", async () => {
    try {
      state.device = await api("/api/state");
      renderAll();
      toast(state.device?.offlineMode ? "Estado Offline actualizado" : "Sincronizado con la GP-200", "ok");
    } catch (err) { toast(err.message, "error"); }
  });

  let presetReqSeq = 0;
  async function selectPresetFast(slot) {
    if (state.device?.offlineMode) return;
    if (!Number.isFinite(slot)) return;
    slot = ((Math.trunc(slot) % 256) + 256) % 256;
    resetToneHistory();
    state.lastPollFp = null;
    updatePresetPickerLabel(slot, state.presetNames[String(slot)] || "", false);
    if (state.presetCache[slot]) {
      state.device = JSON.parse(JSON.stringify(state.presetCache[slot]));
      renderAll();
    }
    const seq = ++presetReqSeq;
    try {
      const updated = await api("/api/preset/select", { method: "POST", body: { slot } });
      if (seq !== presetReqSeq) return;
      state.device = updated;
      rememberSnapshot(updated);
      renderAll();
    } catch (err) { toast(err.message, "error"); }
  }
  state._selectPresetFast = selectPresetFast;

  $("presetPickerBtn").addEventListener("click", (e) => {
    e.stopPropagation();
    const isOpen = !$("presetPickerMenu").classList.contains("hidden");
    if (isOpen) closePresetPicker();
    else openPresetPicker();
  });
  $("ppSearch").addEventListener("input", (e) => renderPresetPickerList(e.target.value));
  $("btnSyncAllNames").addEventListener("click", async (e) => {
    e.stopPropagation();
    const btn = $("btnSyncAllNames");
    btn.disabled = true;
    btn.textContent = "Leyendo...";
    toast("Leyendo los 256 nombres de presets desde la GP-200 (~8 s)...");
    try {
      const res = await api("/api/presets/names?refresh=1");
      state.presetNames = res.names || {};
      renderPresetPickerList($("ppSearch").value);
      updatePresetPickerLabel(state.currentSlot, state.device?.preset?.name, !!state.device?.offlineMode);
      toast(`${res.count} nombres leídos y guardados en caché`, "ok");
    } catch (err) { toast(err.message, "error"); }
    finally { btn.disabled = false; btn.textContent = "↻ 256"; }
  });
  document.addEventListener("click", (e) => {
    if (!e.target.closest("#presetPicker")) closePresetPicker();
    if (!e.target.closest("#themePicker")) closeThemePicker();
    if (!e.target.closest("#ioPopoverMenu") && !e.target.closest("#btnCableIn") && !e.target.closest("#btnCableOut") && !e.target.closest("[data-quick-io]")) closeIoPopover();
    if (!e.target.closest("#dualPanel") && !e.target.closest("#btnToggleDualPanel") && !e.target.closest("[data-open-dual]")) closeDualPopover();
    if (!e.target.closest("#blockPickerMenu") && !e.target.closest(".block-fam-btn") && !e.target.closest(".block-model-btn") && !e.target.closest("#inspFamilyPill") && !e.target.closest("#inspTitleBtn")) {
      closeBlockPicker();
    }
  });
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape") { closeIoPopover(); closeDualPopover(); }
  });
  $("btnCableIn").addEventListener("click", (e) => { e.stopPropagation(); openIoPopover("in", e.currentTarget, { x: e.clientX, y: e.clientY }); });
  $("btnCableOut").addEventListener("click", (e) => { e.stopPropagation(); openIoPopover("out", e.currentTarget, { x: e.clientX, y: e.clientY }); });
  $("btnCloseIoPop").addEventListener("click", closeIoPopover);

  /* Mobile Wi-Fi & Bluetooth PAN Remote Modal */
  $("btnRemoteModal").addEventListener("click", async () => {
    $("remoteModal").classList.remove("hidden");
    await loadRemoteStatus();
  });
  $("btnCloseRemoteModal").addEventListener("click", () => $("remoteModal").classList.add("hidden"));
  $("btnRefreshRemote").addEventListener("click", async () => {
    await loadRemoteStatus();
    toast("Interfaces y Bluetooth actualizados", "ok");
  });
  document.querySelectorAll("#remoteModeTabs .mode-pill").forEach((b) => {
    b.addEventListener("click", () => setRemoteModalTab(b.dataset.rmode));
  });
  $("remoteEnabledToggle").addEventListener("change", async (e) => {
    try {
      const r = await api("/api/remote/config", { method: "POST", body: { enabled: e.target.checked } });
      applyRemoteData(r);
      toast(e.target.checked ? "Control Móvil activado" : "Control Móvil desactivado", "ok");
    } catch (err) { toast(err.message, "error"); }
  });
  $("btnRegenPin").addEventListener("click", async () => {
    try {
      const r = await api("/api/remote/config", { method: "POST", body: { regeneratePin: true } });
      applyRemoteData(r);
      toast("Nuevo PIN generado", "ok");
    } catch (err) { toast(err.message, "error"); }
  });
  $("btnToggleRevealRemoteUrl")?.addEventListener("click", () => {
    state.revealRemoteUrl = !state.revealRemoteUrl;
    renderSelectedRemoteInterface();
  });
  $("btnCopyRemoteUrl").addEventListener("click", async () => {
    const url = ($("remoteUrlText").dataset.rawUrl || "").trim();
    if (!url) return;
    try {
      await navigator.clipboard.writeText(url);
      toast("Dirección copiada al portapapeles", "ok");
    } catch (_) { toast("No se pudo copiar al portapapeles", "error"); }
  });
  $("btnCopyUfwCmd").addEventListener("click", async (ev) => {
    ev.preventDefault();
    ev.stopPropagation();
    const cmd = $("remoteUfwCmd").textContent.trim();
    if (!cmd) return;
    try {
      await navigator.clipboard.writeText(cmd);
      toast("Comando ufw copiado. Pegalo en tu terminal.", "ok");
    } catch (_) { toast("Abrí la sección Firewall para copiarlo", "error"); }
  });
  $("btnToggleHotspot").addEventListener("click", async () => {
    const active = !!state.remoteData?.hotspot?.active;
    const btn = $("btnToggleHotspot");
    btn.disabled = true;
    btn.textContent = active ? "Apagando Hotspot..." : "Activando Hotspot...";
    try {
      const res = active
        ? await api("/api/remote/hotspot/stop", { method: "POST", body: {} })
        : await api("/api/remote/hotspot/start", {
            method: "POST",
            body: { ssid: $("remoteHsSsid").value.trim(), password: $("remoteHsPass").value.trim() },
          });
      applyRemoteData(res.remote);
      toast(res.message, "ok");
    } catch (err) {
      toast(err.message, "error");
      renderRemoteHotspot();
    } finally {
      btn.disabled = false;
    }
  });
  window.addEventListener("resize", () => requestAnimationFrame(positionInspectorPointer));
  $("chainStrip").addEventListener("scroll", () => requestAnimationFrame(positionInspectorPointer));

  const applyGeneralLive = async () => {
    try {
      state.device = await api("/api/preset/general", {
        method: "POST",
        body: { name: $("presetName").value, volume: Number($("presetVol").value), tempo: Number($("presetTempo").value) },
      });
      renderAll();
      toast("Nombre / Vol / BPM aplicados", "ok");
    } catch (err) { toast(err.message, "error"); }
  };
  ["presetName", "presetVol", "presetTempo"].forEach((id) => {
    $(id).addEventListener("change", applyGeneralLive);
    $(id).addEventListener("keydown", (e) => { if (e.key === "Enter") { e.target.blur(); } });
  });
  $("btnPrevPreset").addEventListener("click", () => selectPresetFast(state.currentSlot - 1));
  $("btnNextPreset").addEventListener("click", () => selectPresetFast(state.currentSlot + 1));

  /* Offline Studio Buttons */
  $("btnOffNew").addEventListener("click", () => enterOfflineStudio("new"));
  $("btnOffSave").addEventListener("click", saveCurrentOfflinePreset);
  $("btnOffExit").addEventListener("click", async () => {
    try {
      state.device = await api("/api/offline/exit", { method: "POST" });
      renderAll();
      toast("Volviste al modo en vivo con GP-200", "ok");
    } catch (err) { toast(err.message, "error"); }
  });
  $("btnOffPushLive").addEventListener("click", async () => {
    toast("Validando DSP y enviando preset offline en vivo a la GP-200...");
    try {
      state.device = await api("/api/offline/push", { method: "POST", body: {} });
      renderAll();
      toast(`'${state.device.preset.name}' enviado en vivo a la GP-200`, "ok");
    } catch (err) { toast(err.message, "error"); }
  });
  $("btnOffImportBtn").addEventListener("click", () => $("offImportFile").click());
  $("btnLibImportPrst").addEventListener("click", () => $("offImportFile").click());
  $("offImportFile").addEventListener("change", async (e) => {
    const f = e.target.files?.[0];
    if (!f) return;
    try {
      if (!state.catalog) state.catalog = await api("/api/catalog");
      const b64 = await fileToBase64(f);
      const res = await api("/api/offline/import", {
        method: "POST",
        body: { filename: f.name, contentBase64: b64, openNow: true },
      });
      if (res.state) {
        state.device = res.state;
        renderAll();
        switchTab("editor");
      }
      toast(`Importado en Modo Offline: ${res.name}`, "ok");
      loadOfflineLibrary();
    } catch (err) { toast(err.message, "error"); }
    finally { e.target.value = ""; }
  });
  $("btnLibNewOffline").addEventListener("click", () => enterOfflineStudio("new"));
  $("btnLibCloneOffline").addEventListener("click", () => enterOfflineStudio("clone"));
  $("btnRefreshOfflineLib").addEventListener("click", loadOfflineLibrary);
  $("offlineLibSearch")?.addEventListener("input", (e) => renderOfflineLibraryCards(e.target.value));

  $("btnApplyGeneral").addEventListener("click", async () => {
    try {
      state.device = await api("/api/preset/general", {
        method: "POST",
        body: { name: $("presetName").value, volume: Number($("presetVol").value), tempo: Number($("presetTempo").value) },
      });
      renderAll();
      toast("Nombre / Vol / BPM aplicados en vivo", "ok");
    } catch (err) { toast(err.message, "error"); }
  });

  $("btnRevertPreset")?.addEventListener("click", async () => {
    if (!state.device || state.device.offlineMode) return;
    const slot = Number(state.device.preset?.index ?? 0);
    try {
      resetToneHistory();
      state.device = await api("/api/preset/select", { method: "POST", body: { slot } });
      markLivePresetDirty(false);
      renderAll();
      toast(`Revertido al guardado (${slotLabel(slot)})`, "ok");
    } catch (err) { toast(err.message, "error"); }
  });
  $("btnDismissMissingDep")?.addEventListener("click", () => {
    const b = $("missingDepsBanner");
    if (b) { b.dataset.dismissed = "1"; b.classList.add("hidden"); }
  });
  $("btnFixMissingDep")?.addEventListener("click", () => {
    if (_pcMissingDepTargetMod != null) {
      state.selectedModule = _pcMissingDepTargetMod;
      renderAll();
      $("inspTitleBtn")?.click();
    } else {
      switchTab("nam");
    }
  });
  /* ---- PC Bank Level Mixer (A/B/C/D Volume Balancing) ---- */
  let _bankMixIdx = 0;
  let _bankMixDirty = new Map();

  async function loadBankMixer(bankIdx = null) {
    const grid = $("bankMixerGrid");
    if (!grid) return;
    grid.innerHTML = `<div class="hint" style="grid-column:1/-1;padding:24px;text-align:center;">Leyendo los 4 presets del banco...</div>`;
    try {
      const q = bankIdx == null ? "" : `?bank=${bankIdx}`;
      const res = await api(`/api/bank/levels${q}`);
      _bankMixIdx = Number(res.bank || 0);
      _bankMixDirty.clear();
      if ($("bankMixerTitle")) $("bankMixerTitle").textContent = res.bankLabel || `BANCO ${String(_bankMixIdx + 1).padStart(2, "0")}`;
      const frag = document.createDocumentFragment();
      (res.slots || []).forEach((s) => {
        const card = document.createElement("div");
        card.className = "glass-card";
        card.style.cssText = `padding:12px;display:flex;flex-direction:column;gap:10px;align-items:center;border-color:${s.active ? "rgba(227,168,87,0.75)" : "rgba(255,255,255,0.10)"};`;
        card.innerHTML = `
          <div style="display:flex;align-items:center;justify-content:space-between;width:100%;gap:6px;">
            <strong style="font-family:monospace;color:#e3a857;font-size:13px;">${escHtml(s.position)}</strong>
            <button type="button" class="btn btn-ghost btn-sm bm-audition" title="Escuchar este preset en vivo">▶</button>
          </div>
          <div style="font-size:12px;font-weight:800;text-align:center;max-width:100%;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;" title="${escHtml(s.name)}">${escHtml(s.name)}</div>
          <div class="bm-val" style="font-family:monospace;font-size:22px;font-weight:900;color:#f4c37b;">${s.volume}</div>
          <input type="range" class="bm-slider" min="0" max="100" step="1" value="${s.volume}" style="width:100%;accent-color:#e3a857;">
        `;
        const valEl = card.querySelector(".bm-val");
        const sl = card.querySelector(".bm-slider");
        let liveTimer = null;
        sl.addEventListener("input", () => {
          const v = Number(sl.value);
          valEl.textContent = String(v);
          _bankMixDirty.set(s.slot, v);
          if (s.slot === state.device?.preset?.index) {
            clearTimeout(liveTimer);
            liveTimer = setTimeout(() => {
              void api("/api/bank/level", { method: "POST", body: { slot: s.slot, volume: v, save: false } }).then((r) => {
                if (r?.state) { state.device = r.state; $("presetVol").value = v; }
              }).catch(() => {});
            }, 55);
          }
        });
        card.querySelector(".bm-audition").addEventListener("click", async () => {
          try {
            await selectPresetFast(s.slot);
            void loadBankMixer(_bankMixIdx);
          } catch (err) { toast(err.message, "error"); }
        });
        frag.appendChild(card);
      });
      grid.replaceChildren(frag);
    } catch (err) {
      grid.innerHTML = `<div class="hint" style="grid-column:1/-1;color:#f87171;">${escHtml(err.message)}</div>`;
    }
  }

  $("btnBankMixer")?.addEventListener("click", () => {
    if (state.device?.offlineMode) return toast("El Nivelador de Banco requiere la GP-200 conectada (o Modo Demo).", "error");
    $("bankMixerModal")?.classList.remove("hidden");
    void loadBankMixer(null);
  });
  $("btnCloseBankMixer")?.addEventListener("click", () => $("bankMixerModal")?.classList.add("hidden"));
  $("bankMixerModal")?.addEventListener("click", (e) => { if (e.target === $("bankMixerModal")) $("bankMixerModal").classList.add("hidden"); });
  $("btnBankMixerPrev")?.addEventListener("click", () => void loadBankMixer(Math.max(0, _bankMixIdx - 1)));
  $("btnBankMixerNext")?.addEventListener("click", () => void loadBankMixer(Math.min(63, _bankMixIdx + 1)));
  $("btnBankMixerSaveAll")?.addEventListener("click", async () => {
    if (!_bankMixDirty.size) return toast("No hay cambios de volumen pendientes en este banco.");
    const btn = $("btnBankMixerSaveAll");
    btn.disabled = true;
    try {
      for (const [slot, vol] of _bankMixDirty.entries()) {
        const r = await api("/api/bank/level", { method: "POST", body: { slot, volume: vol, save: true } });
        if (r?.state) state.device = r.state;
      }
      _bankMixDirty.clear();
      markLivePresetDirty(false);
      renderAll();
      toast("✓ Volúmenes del banco guardados en la GP-200", "ok");
    } catch (err) {
      toast(err.message, "error");
    } finally {
      btn.disabled = false;
    }
  });

  // Native WASM NAM -> SnapTone (.clo) & NAM A2 Lite Converter (PC)
  (function initPcNamConverter() {
    const modeSel = $("pcConvModeSel"), slotSel = $("pcConvSlotSel"), qualWrap = $("pcConvQualWrap"),
      qualSel = $("pcConvQualSel"), nameInp = $("pcConvNameInput"), infoBox = $("pcConvInfoBox"),
      btnUp = $("pcConvRunUpload"), btnDl = $("pcConvRunDownload"), progWrap = $("pcConvProgWrap"),
      progFill = $("pcConvProgFill"), progText = $("pcConvProgText");
    if (!modeSel || !slotSel) return;
    const st = { namText: "", filename: "", cabIrBytes: null, cabIrName: "", busy: false };

    const populateSlots = () => {
      const m = modeSel.value;
      qualWrap?.classList.toggle("hidden", m !== "a2lite");
      if (m === "snaptone") {
        slotSel.innerHTML = Array.from({ length: 10 }, (_, i) =>
          `<option value="${i}">${i < 5 ? "AMP" : "DST"} SnapTone ${(i % 5) + 1}</option>`
        ).join("");
      } else {
        slotSel.innerHTML = Array.from({ length: 32 }, (_, i) =>
          `<option value="${i}">NAM ${String(i + 1).padStart(2, "0")}</option>`
        ).join("");
      }
    };
    const updateBtns = () => {
      if (btnUp) btnUp.disabled = st.busy || !st.namText;
      if (btnDl) btnDl.disabled = st.busy || !st.namText;
    };
    populateSlots();
    modeSel.addEventListener("change", populateSlots);

    $("pcConvPickNam")?.addEventListener("click", () => $("pcConvNamInput")?.click());
    $("pcConvNamInput")?.addEventListener("change", async (e) => {
      const f = e.target.files?.[0];
      e.target.value = "";
      if (!f) return;
      const txt = await f.text();
      st.namText = txt;
      st.filename = f.name;
      if (nameInp && !nameInp.value.trim()) nameInp.value = f.name.replace(/\.[^.]+$/, "").replace(/[^A-Za-z0-9 _-]/g, "").slice(0, 15);
      if (window.LiveStudioNamConverter) {
        const info = await window.LiveStudioNamConverter.inspectNam(txt).catch((err) => ({ ok: false, label: err.message }));
        if (infoBox) {
          infoBox.innerHTML = info.ok
            ? `<strong>${escHtml(f.name)}</strong> · ${escHtml(info.label)}${st.cabIrName ? ` · Cab IR: <strong>${escHtml(st.cabIrName)}</strong>` : ""}`
            : `<span style="color:#f87171;">${escHtml(info.label || "Archivo .nam inválido")}</span>`;
        }
        if (!info.ok) st.namText = "";
      }
      updateBtns();
    });

    $("pcConvPickIr")?.addEventListener("click", () => $("pcConvIrInput")?.click());
    $("pcConvIrInput")?.addEventListener("change", async (e) => {
      const f = e.target.files?.[0];
      e.target.value = "";
      if (!f) return;
      st.cabIrBytes = new Uint8Array(await f.arrayBuffer());
      st.cabIrName = f.name;
      $("pcConvClearIr")?.classList.remove("hidden");
      toast(`Cab IR '${f.name}' listo para embeber en SnapTone`, "ok");
    });
    $("pcConvClearIr")?.addEventListener("click", () => {
      st.cabIrBytes = null; st.cabIrName = "";
      $("pcConvClearIr")?.classList.add("hidden");
    });

    const downloadBytes = (bytes, filename, mime) => {
      const blob = new Blob([bytes], { type: mime });
      const u = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = u; a.download = filename;
      document.body.appendChild(a); a.click(); a.remove();
      setTimeout(() => URL.revokeObjectURL(u), 2000);
    };

    async function runPcConv(upload) {
      if (!st.namText || st.busy || !window.LiveStudioNamConverter) return;
      st.busy = true;
      updateBtns();
      progWrap?.classList.remove("hidden");
      const onProgress = (pct, label) => {
        if (progFill) progFill.style.width = `${Math.max(2, Math.min(100, pct))}%`;
        if (progText) progText.textContent = `${pct}% · ${label}`;
      };
      const cleanName = (nameInp?.value || st.filename.replace(/\.[^.]+$/, "") || "Capture").replace(/[^A-Za-z0-9 _-]/g, "").trim().slice(0, 15) || "Capture";
      try {
        if (modeSel.value === "snaptone") {
          const slot = Number(slotSel.value || 0);
          const r = await window.LiveStudioNamConverter.convertToSnapTone({
            namText: st.namText,
            cabIrWavBytes: st.cabIrBytes,
            onProgress,
          });
          const sec = (r.elapsedMs / 1000).toFixed(1);
          if (upload) {
            onProgress(98, "Subiendo SnapTone a la GP-200...");
            await api("/api/snaptone/upload", { method: "POST", body: { slot, name: cleanName, blobBase64: r.blobBase64 } });
            const lbl = slot < 5 ? `AMP SnapTone ${slot + 1}` : `DST SnapTone ${slot - 4}`;
            onProgress(100, `Listo · ${lbl}`);
            if (infoBox) infoBox.textContent = `✓ '${cleanName}' convertido en ${sec} s y cargado en ${lbl}`;
            toast(`✓ SnapTone cargado en ${lbl}`, "ok");
          } else {
            const fn = `${cleanName.replace(/\s+/g, "_")}.clo`;
            downloadBytes(r.blob, fn, "application/octet-stream");
            onProgress(100, `Listo · ${fn}`);
            if (infoBox) infoBox.textContent = `✓ ${fn} descargado (${sec} s · 4.744 B GP-200 VTSI)`;
            toast(`✓ ${fn} descargado`, "ok");
          }
        } else {
          const slot = Number(slotSel.value || 0);
          const quality = qualSel?.value || "fast";
          const r = await window.LiveStudioNamConverter.convertToA2Lite({
            namText: st.namText,
            quality,
            onProgress,
          });
          const sec = (r.elapsedMs / 1000).toFixed(1);
          const esrTxt = r.extractedDirect ? "100% Original" : `ESR ${r.valEsr.toFixed(3)} · ${r.qualityLabel}`;
          if (upload) {
            onProgress(98, `Subiendo a NAM ${String(slot + 1).padStart(2, "0")}...`);
            await api("/api/nam/upload", { method: "POST", body: { slot, name: cleanName, contentBase64: r.namBase64, filename: `${cleanName}.nam` } });
            onProgress(100, `Listo · NAM ${String(slot + 1).padStart(2, "0")}`);
            if (infoBox) infoBox.textContent = `✓ '${cleanName}' (${esrTxt} · ${sec} s) cargado en NAM ${String(slot + 1).padStart(2, "0")}`;
            toast(`✓ NAM A2 Lite cargado en NAM ${String(slot + 1).padStart(2, "0")}`, "ok");
            await loadNamSlots?.();
          } else {
            const fn = `${cleanName.replace(/\s+/g, "_")}_A2Lite.nam`;
            downloadBytes(new TextEncoder().encode(r.namText), fn, "application/json");
            onProgress(100, `Listo · ${fn}`);
            if (infoBox) infoBox.textContent = `✓ ${fn} descargado (${sec} s · ${esrTxt})`;
            toast(`✓ ${fn} descargado`, "ok");
          }
        }
      } catch (err) {
        toast(err.message || "Error en la conversión", "error");
        if (progText) progText.textContent = `Error: ${err.message || err}`;
      } finally {
        st.busy = false;
        updateBtns();
      }
    }
    btnUp?.addEventListener("click", () => void runPcConv(true));
    btnDl?.addEventListener("click", () => void runPcConv(false));
  })();

  $("remoteRequirePinToggle")?.addEventListener("change", async (e) => {
    try {
      const st = await api("/api/remote/config", { method: "POST", body: { requirePin: e.target.checked } });
      if ($("remoteRequirePinToggle")) $("remoteRequirePinToggle").checked = !!st.requirePin;
      toast(st.requirePin ? "PIN Wi-Fi obligatorio activado" : "PIN Wi-Fi desactivado (acceso directo en red local)", "ok");
    } catch (err) { toast(err.message, "error"); }
  });

  $("btnSavePreset").addEventListener("click", async () => {
    if (state.device?.offlineMode) {
      return saveCurrentOfflinePreset();
    }
    const slot = state.device?.preset?.index ?? 0;
    const name = $("presetName").value.trim() || state.device?.preset?.name || "Preset";
    try {
      state.device = await api("/api/preset/save", { method: "POST", body: { slot, name } });
      renderAll();
      toast(`Guardado en ${slotLabel(slot)} (backup previo automático hecho)`, "ok");
    } catch (err) { toast(err.message, "error"); }
  });

  /* Patch Settings Modal */
  $("btnPatchSettings").addEventListener("click", openPatchSettingsModal);
  $("btnClosePatchModal").addEventListener("click", () => $("patchModal").classList.add("hidden"));
  $("btnApplyPatchOpts").addEventListener("click", async () => {
    const body = {
      pan: Number($("pmPan").value),
      sendLevel: Number($("pmSend").value),
      returnLevel: Number($("pmReturn").value),
    };
    if (!$("pmLoopMode").disabled) body.loopMode = Number($("pmLoopMode").value);
    try {
      state.device = await api("/api/preset/options", { method: "POST", body });
      renderAll();
      toast("Pan / FX Loop aplicados en vivo", "ok");
    } catch (err) { toast(err.message, "error"); }
  });

  /* Scenes */
  let sceneBusy = false;
  async function runSceneAction(body, successMsg = "") {
    if (sceneBusy) return;
    sceneBusy = true;
    const btns = document.querySelectorAll(".scene-btn, .scene-cap, #scenesToggle");
    btns.forEach((el) => (el.disabled = true));
    try {
      const updated = await api("/api/scenes/action", { method: "POST", body });
      state.device = updated;
      rememberSnapshot(updated);
      renderAll();
      if (updated?.scenes?.ehJustCreated) {
        toast("Escenas E–H activadas en este preset · Recordá pulsar 'Guardar en GP-200'.", "ok");
      } else if (successMsg) toast(successMsg, "ok");
    } catch (err) {
      if (state.device?.scenes) renderScenes(state.device.scenes);
      toast(err.message, "error");
    } finally {
      sceneBusy = false;
      btns.forEach((el) => (el.disabled = false));
    }
  }

  $("scenesToggle").addEventListener("change", (e) => {
    runSceneAction({ action: e.target.checked ? "on" : "off" }, e.target.checked ? "Modo Escenas activado" : "Modo Escenas desactivado");
  });
  $("btnSceneBase").addEventListener("click", () => {
    runSceneAction({ action: "base" }, "Escena BASE cargada");
  });
  async function promptRenameCustomScene(idx) {
    const sc = state.device?.scenes;
    if (!sc?.customSceneNames) return;
    const letter = "ABCDEFGH"[idx] || String(idx + 1);
    const cur = (Array.isArray(sc.sceneNames) && sc.sceneNames[idx]) ? sc.sceneNames[idx] : "";
    const next = window.prompt(
      `Nombre para Escena ${letter} (máx. 15 caracteres ASCII; vacío vuelve a "Scene ${letter}"):`,
      cur
    );
    if (next === null) return;
    try {
      const res = await api("/api/scenes/name", {
        method: "POST",
        body: { scene: idx, name: next.trim().slice(0, 15) },
      });
      if (res?.device) {
        state.device = res.device;
        renderAll();
      } else if (state.device?.scenes) {
        state.device.scenes.sceneNames = res.sceneNames || state.device.scenes.sceneNames;
        renderScenes(state.device.scenes);
      }
      toast(res?.name ? `Escena ${letter} → "${res.name}" guardada en GP-200` : `Escena ${letter} restaurada a "Scene ${letter}"`);
    } catch (err) {
      toast(err.message || "Error al renombrar escena", "error");
    }
  }

  document.querySelectorAll(".scene-btn[data-recall]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const idx = Number(btn.dataset.recall);
      runSceneAction({ action: "recall", scene: idx });
    });
    btn.addEventListener("dblclick", (e) => {
      if (!state.device?.scenes?.customSceneNames) return;
      e.preventDefault();
      e.stopPropagation();
      promptRenameCustomScene(Number(btn.dataset.recall));
    });
    btn.addEventListener("contextmenu", (e) => {
      if (!state.device?.scenes?.customSceneNames) return;
      e.preventDefault();
      e.stopPropagation();
      promptRenameCustomScene(Number(btn.dataset.recall));
    });
  });
  document.querySelectorAll(".scene-cap[data-capture]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const idx = Number(btn.dataset.capture);
      if (getFirmwareProfile() === "gpsnap" && typeof window.openGpSnapCaptureDialog === "function") {
        window.openGpSnapCaptureDialog(idx);
        return;
      }
      runSceneAction({ action: "capture", scene: idx }, `Escena ${"ABCDEFGH"[idx] || idx} capturada. Recordá pulsar "Guardar en GP-200".`);
    });
  });

  /* Quick Dark / Light Mode Toggle & Dual Chain */
  $("btnQuickColorMode")?.addEventListener("click", () => {
    state.prefs.darkMode = state.prefs.darkMode === false;
    applyPrefs(true);
    renderAppearanceStudio();
  });
  $("btnToggleDspDetail").addEventListener("click", () => {
    const panel = $("dspDetailPanel");
    panel.classList.toggle("hidden");
    $("btnToggleDspDetail").textContent = panel.classList.contains("hidden") ? "▾" : "▴";
    requestAnimationFrame(positionInspectorPointer);
  });
  if ($("dualPanel") && $("dualPanel").parentElement !== document.body) {
    document.body.appendChild($("dualPanel"));
  }
  $("btnToggleDualPanel").addEventListener("click", (e) => {
    e.stopPropagation();
    toggleDualPopover(e.currentTarget);
  });
  $("btnCloseDualPanel")?.addEventListener("click", (e) => {
    e.stopPropagation();
    closeDualPopover();
  });
  const syncDcMapPreview = () => {
    let s = Math.max(0, Math.min(11, Number($("dcStart").value || 0)));
    let sp = Math.max(0, Math.min(11, Number($("dcSplit").value || 0)));
    let en = Math.max(0, Math.min(11, Number($("dcEnd").value || 0)));
    if (sp < s) sp = s;
    if (en < sp) en = sp;
    $("dcStart").value = s;
    $("dcSplit").value = sp;
    $("dcEnd").value = en;
    renderDualVisualMap(state.device?.preset, {
      enabled: $("dcEnabled").checked,
      start: s,
      split: sp,
      end: en,
    });
  };
  document.querySelectorAll(".dc-step").forEach((b) => {
    b.addEventListener("click", () => {
      const inp = $(b.dataset.target);
      const next = Math.max(0, Math.min(11, Number(inp.value || 0) + Number(b.dataset.delta)));
      inp.value = next;
      if (b.dataset.target === "dcStart" && Number($("dcSplit").value) < next) $("dcSplit").value = next;
      if (b.dataset.target === "dcSplit" && Number($("dcStart").value) > next) $("dcStart").value = next;
      if (b.dataset.target === "dcSplit" && Number($("dcEnd").value) < next) $("dcEnd").value = next;
      if (b.dataset.target === "dcEnd" && Number($("dcSplit").value) > next) $("dcSplit").value = next;
      if (b.dataset.target === "dcEnd" && Number($("dcStart").value) > next) $("dcStart").value = next;
      syncDcMapPreview();
    });
  });
  let _dcQueuePending = null;
  let _dcQueueRunning = false;

  async function flushDualChainQueue() {
    if (_dcQueueRunning) return;
    _dcQueueRunning = true;
    state.dcBusy = true;
    try {
      while (_dcQueuePending) {
        const job = _dcQueuePending;
        _dcQueuePending = null;
        try {
          const updated = await api("/api/chain/dual", { method: "POST", body: job.body });
          state.device = updated;
          rememberSnapshot(updated);
          if (!_dcQueuePending) {
            renderDualChain(updated.dualChain, updated.preset);
            renderChain(updated.preset, updated.dualChain);
            if (job.msg) toast(job.msg, "ok");
          }
        } catch (err) {
          toast(err.message, "error");
          if (state.device) renderAll();
        }
      }
    } finally {
      _dcQueueRunning = false;
      state.dcBusy = false;
    }
  }

  function commitDualChainNow(overrides = {}, msg = "Dual Chain actualizado") {
    const body = {
      enabled: $("dcEnabled").checked,
      start: Number($("dcStart").value),
      split: Number($("dcSplit").value),
      end: Number($("dcEnd").value),
      blend: Number($("dcBlend").value),
      align: Number($("dcAlign").value),
      inverted: $("dcInvert").checked,
      ...overrides,
    };
    // Optimistic 0ms UI update for instant tactile feel
    if (state.device?.dualChain) {
      Object.assign(state.device.dualChain, {
        enabled: !!body.enabled,
        start: body.start,
        split: body.split,
        end: body.end,
        blend: body.blend,
        align: body.align,
        inverted: !!body.inverted,
      });
      if (!body.enabled) {
        state.dcFxDirty = false;
        state.dcFxPreview = null;
      }
      renderDualChain(state.device.dualChain, state.device.preset);
      renderChain(state.device.preset, state.device.dualChain);
    }
    _dcQueuePending = { body, msg };
    flushDualChainQueue();
  }

  ["dcStart", "dcSplit", "dcEnd"].forEach((id) => $(id)?.addEventListener("change", syncDcMapPreview));
  $("dcEnabled").addEventListener("change", () => {
    const on = $("dcEnabled").checked;
    // Ensure a sensible initial split if enabling from an empty split (e.g. 5|7|7)
    let st = Number($("dcStart").value);
    let sp = Number($("dcSplit").value);
    let en = Number($("dcEnd").value);
    if (on && (sp === st || en === sp)) {
      st = 3; sp = 6; en = 9;
      $("dcStart").value = st; $("dcSplit").value = sp; $("dcEnd").value = en;
    }
    commitDualChainNow({ enabled: on, start: st, split: sp, end: en }, on ? "Dual Chain activado · Arrastrá pedales entre A y B" : "Dual Chain desactivado");
  });
  $("dcBlend").addEventListener("input", (e) => ($("dcBlendVal").textContent = e.target.value));
  $("dcBlend").addEventListener("change", () => { if ($("dcEnabled").checked) commitDualChainNow({}, `Balance A/B: ${$("dcBlend").value}%`); });
  $("dcBlendResetBtn")?.addEventListener("click", () => {
    if (!$("dcEnabled").checked) return;
    $("dcBlend").value = "50"; $("dcBlendVal").textContent = "50";
    commitDualChainNow({ blend: 50 }, "Balance centrado (50/50)");
  });
  $("dcAlign").addEventListener("input", (e) => ($("dcAlignVal").textContent = e.target.value));
  $("dcAlign").addEventListener("change", () => { if ($("dcEnabled").checked) commitDualChainNow({}, `Alineación: ${$("dcAlign").value} smp`); });
  $("dcAlignResetBtn")?.addEventListener("click", () => {
    if (!$("dcEnabled").checked) return;
    $("dcAlign").value = "0"; $("dcAlignVal").textContent = "0";
    commitDualChainNow({ align: 0 }, "Alineación reiniciada (0 smp)");
  });
  $("btnDcInvertPill")?.addEventListener("click", () => {
    if (!$("dcEnabled").checked) return;
    const next = !$("dcInvert").checked;
    $("dcInvert").checked = next;
    $("btnDcInvertPill").classList.toggle("on", next);
    commitDualChainNow({ inverted: next }, next ? "Fase Cadena B invertida (Ø)" : "Fase Cadena B normal");
  });
  $("btnApplyDualChain")?.addEventListener("click", () => commitDualChainNow({}, "Cortes de Dual Chain aplicados"));

  /* Quick Dual Chain Templates */
  $("btnDcTplDualAmp")?.addEventListener("click", () => {
    $("dcEnabled").checked = true;
    $("dcStart").value = 3; $("dcSplit").value = 6; $("dcEnd").value = 9;
    commitDualChainNow({ enabled: true, start: 3, split: 6, end: 9, blend: 50 }, "Plantilla 2 Amplis (A/B) aplicada");
  });
  $("btnDcTplWetDry")?.addEventListener("click", () => {
    $("dcEnabled").checked = true;
    $("dcStart").value = 5; $("dcSplit").value = 8; $("dcEnd").value = 11;
    commitDualChainNow({ enabled: true, start: 5, split: 8, end: 11, blend: 45 }, "Plantilla Wet / Dry aplicada");
  });
  $("btnDcCenterPan")?.addEventListener("click", async () => {
    if (!$("dcEnabled").checked) return toast("Activá Dual Chain primero", "error");
    await commitBranchPan(0, 0);
    await commitBranchPan(1, 0);
  });

  /* Mod 0.8: Individual Pan A / Pan B */
  async function commitBranchPan(branch, value) {
    const val = Math.max(-100, Math.min(100, Math.round(Number(value) || 0)));
    if (state.device?.dualChain) {
      state.device.dualChain[branch === 0 ? "panA" : "panB"] = val;
      renderChain(state.device.preset, state.device.dualChain);
    }
    state.dcBusy = true;
    try {
      state.device = await api("/api/chain/pan", {
        method: "POST",
        body: { branch, value: val },
      });
      renderDualChain(state.device.dualChain, state.device.preset);
      renderChain(state.device.preset, state.device.dualChain);
      toast(`Pan ${branch === 0 ? "Chain A" : "Chain B"}: ${formatBranchPan(val)}`, "ok");
    } catch (err) {
      toast(err.message, "error");
      if (state.device?.dualChain) renderDualChain(state.device.dualChain, state.device.preset);
    } finally {
      state.dcBusy = false;
    }
  }
  function bindBranchPan(sliderId, valId, branch) {
    const sl = $(sliderId);
    const btn = $(valId);
    if (!sl) return;
    sl.addEventListener("input", () => {
      if (btn) btn.textContent = formatBranchPan(sl.value);
      const a = Number($("dcPanA")?.value || 0);
      const b = Number($("dcPanB")?.value || 0);
      if ($("dcPanStereoTip")) {
        $("dcPanStereoTip").classList.toggle("hidden", !($("dcEnabled").checked && (a !== 0 || b !== 0)));
      }
    });
    sl.addEventListener("change", () => commitBranchPan(branch, sl.value));
    if (btn) {
      btn.addEventListener("click", () => {
        if (sl.disabled) return;
        sl.value = "0";
        btn.textContent = "C";
        commitBranchPan(branch, 0);
      });
    }
  }
  bindBranchPan("dcPanA", "dcPanAVal", 0);
  bindBranchPan("dcPanB", "dcPanBVal", 1);

  /* Mod 0.8: Concurrent CHAIN + FX Loop (auto-validates SEND/RETURN & prevents poll clobber) */
  function autoFixChainFxPair(changedEnd = "send") {
    const start = Number($("dcStart").value);
    const split = Number($("dcSplit").value);
    const end = Number($("dcEnd").value);
    let sg = Number($("dcFxSendGroup").value);
    let rg = Number($("dcFxRetGroup").value);
    populateChainFxRankSelect($("dcFxSendRank"), sg, start, split, end, $("dcFxSendRank").value);
    populateChainFxRankSelect($("dcFxRetRank"), rg, start, split, end, $("dcFxRetRank").value);
    let sr = Number($("dcFxSendRank").value);
    let rr = Number($("dcFxRetRank").value);

    if (!chainFxValidPair(sg, sr, rg, rr)) {
      if (changedEnd === "send") {
        // Bump RETURN forward to match SEND
        rg = sg;
        $("dcFxRetGroup").value = String(rg);
        populateChainFxRankSelect($("dcFxRetRank"), rg, start, split, end, sr);
      } else {
        // Pull SEND back to match RETURN
        sg = rg;
        $("dcFxSendGroup").value = String(sg);
        populateChainFxRankSelect($("dcFxSendRank"), sg, start, split, end, rr);
      }
    }
  }

  function syncChainFxPreview(changedEnd = "send") {
    const start = Number($("dcStart").value);
    const split = Number($("dcSplit").value);
    const end = Number($("dcEnd").value);
    autoFixChainFxPair(changedEnd);
    const mode = $("dcFxMode").value || "off";
    state.dcFxDirty = true;
    state.dcFxPreview = {
      enabled: mode !== "off",
      mode,
      sendGroup: Number($("dcFxSendGroup").value),
      sendRank: Number($("dcFxSendRank").value),
      returnGroup: Number($("dcFxRetGroup").value),
      returnRank: Number($("dcFxRetRank").value),
    };
    updateChainFxUiState(start, split, end, $("dcEnabled").checked);
    if (state.device?.preset && state.device?.dualChain?.enabled) {
      renderChain(state.device.preset, state.device.dualChain);
    }
    renderDualVisualMap(state.device?.preset, null);
  }

  async function applyChainFxNow(overrideMode = null) {
    const btn = $("btnApplyChainFx");
    const mode = overrideMode ?? $("dcFxMode").value;
    const prevTxt = btn ? btn.textContent : "";
    if (btn) { btn.disabled = true; btn.textContent = "Aplicando en GP-200..."; }
    state.dcBusy = true;
    try {
      const updated = await api("/api/chain/fx-loop", {
        method: "POST",
        body: {
          mode,
          sendGroup: Number($("dcFxSendGroup").value),
          sendRank: Number($("dcFxSendRank").value),
          returnGroup: Number($("dcFxRetGroup").value),
          returnRank: Number($("dcFxRetRank").value),
        },
      });
      state.dcFxDirty = false;
      state.dcFxPreview = null;
      state.device = updated;
      rememberSnapshot(updated);
      renderDualChain(updated.dualChain, updated.preset);
      renderChain(updated.preset, updated.dualChain);
      toast(mode === "off" ? "FX Loop externo desactivado" : `CHAIN + FX Loop (${mode === "series" ? "Serie" : "Paralelo"}) aplicado`, "ok");
    } catch (err) {
      toast(err.message, "error");
    } finally {
      state.dcBusy = false;
      if (btn) { btn.disabled = false; btn.textContent = prevTxt || "Aplicar CHAIN + FX Loop"; }
    }
  }

  document.querySelectorAll(".dc-fx-seg-btn").forEach((b) => {
    b.addEventListener("click", () => {
      if (!$("dcEnabled").checked) return;
      const nextMode = b.dataset.fxmode || "off";
      const wasActive = !!state.device?.dualChain?.chainFx?.enabled;
      $("dcFxMode").value = nextMode;
      syncChainFxPreview("send");
      if (nextMode === "off" && wasActive) {
        applyChainFxNow("off");
      }
    });
  });
  ["dcFxSendGroup", "dcFxSendRank"].forEach((id) => {
    $(id)?.addEventListener("change", () => syncChainFxPreview("send"));
  });
  ["dcFxRetGroup", "dcFxRetRank"].forEach((id) => {
    $(id)?.addEventListener("change", () => syncChainFxPreview("ret"));
  });
  $("dcFxMode")?.addEventListener("change", () => syncChainFxPreview("send"));
  $("btnApplyChainFx")?.addEventListener("click", () => applyChainFxNow());

  /* Inspector */
  let algoReqSeq = 0;
  function applyAlgorithmOptimistic(modIdx, famId, ordinal) {
    const p = state.device?.preset;
    const fam = state.catalog?.families?.find((f) => f.id === Number(famId));
    const alg = fam?.algorithms?.find((a) => a.ordinal === Number(ordinal));
    if (!p || !fam || !alg) return;
    const ef = p.effects[modIdx];
    ef.family = fam.id;
    ef.familyName = fam.name;
    ef.ordinal = alg.ordinal;
    ef.isNone = !!alg.isNone;
    ef.algorithmName = alg.name;
    const prevParams = Array.isArray(ef.parameters) ? ef.parameters : [];
    const rawDefs = alg.parameters || [];
    ef.paramDefs = (Number(modIdx) === 10 && Number(fam.id) === 6 && Number(alg.ordinal) === 6)
      ? rawDefs.filter((pd) => Number(pd.slot) < 13)
      : rawDefs;
    const params = new Array(15).fill(0);
    ef.paramDefs.forEach((pd) => { params[pd.slot] = pd.default; });
    if (Number(modIdx) === 10) {
      if (prevParams.length > 13) params[13] = prevParams[13];
      if (prevParams.length > 14) params[14] = prevParams[14];
    }
    ef.parameters = params;
    renderChain(p, state.device.dualChain);
    renderInspector(p);
  }

  async function commitAlgorithm(modIdx, famId, ordinal, nativeCode = null) {
    pushUndoSnapshot();
    applyAlgorithmOptimistic(modIdx, famId, ordinal);
    const seq = ++algoReqSeq;
    try {
      const body = { module: modIdx, family: famId, ordinal };
      if (nativeCode && Number(nativeCode) > 0) body.nativeCode = Number(nativeCode) >>> 0;
      else {
        const famObj = state.catalog?.families?.find((f) => f.id === Number(famId));
        const algObj = famObj?.algorithms?.find((a) => a.ordinal === Number(ordinal));
        if (algObj && !algObj.isNone && algObj.nativeCode) body.nativeCode = Number(algObj.nativeCode) >>> 0;
      }
      const updated = await api("/api/effect/algorithm", {
        method: "POST",
        body,
      });
      if (seq !== algoReqSeq) return; // Ignore stale response if user picked another quickly
      state.device = updated;
      rememberSnapshot(updated);
      renderDsp(state.device.dsp);
      renderChain(state.device.preset, state.device.dualChain);
      renderDualVisualMap(state.device.preset, state.device.dualChain);
      renderInspector(state.device.preset);
    } catch (err) { toast(err.message, "error"); }
  }
  state._commitAlgorithm = commitAlgorithm;

  /* Inline Block Picker Popover Events */
  document.querySelectorAll(".bp-tab").forEach((b) => {
    b.addEventListener("click", () => {
      bpState.tab = b.dataset.bptab;
      renderBlockPickerBody();
      if (bpState.tab === "model") $("bpSearch").focus();
    });
  });
  $("bpSearch").addEventListener("input", renderBlockPickerBody);
  $("btnCloseBlockPicker").addEventListener("click", closeBlockPicker);
  $("inspFamilyPill").addEventListener("click", (e) => {
    e.stopPropagation();
    openBlockPicker(state.selectedModule, "family", e.currentTarget);
  });
  $("inspTitleBtn").addEventListener("click", (e) => {
    e.stopPropagation();
    openBlockPicker(state.selectedModule, "model", e.currentTarget);
  });
  const toggleSelectedBypass = async () => {
    const p = state.device?.preset;
    const ef = p?.effects?.[state.selectedModule];
    if (!ef) return;
    pushUndoSnapshot();
    const nextEnabled = !ef.enabled;
    ef.enabled = nextEnabled;
    const tile = document.querySelector(`.block-tile[data-mod-idx="${state.selectedModule}"]`);
    if (tile) {
      tile.classList.toggle("off", !nextEnabled);
      tile.querySelector(".led-btn")?.classList.toggle("on", nextEnabled);
    }
    renderInspector(p);
    try {
      state.device = await api("/api/effect/bypass", { method: "POST", body: { module: state.selectedModule, enabled: nextEnabled } });
      rememberSnapshot(state.device);
      renderDsp(state.device.dsp);
    } catch (err) { toast(err.message, "error"); }
  };
  $("inspBypassBtn").addEventListener("click", toggleSelectedBypass);
  $("pedalShowcase").addEventListener("click", toggleSelectedBypass);

  /* Copy / Paste Block, Undo / Redo, A/B Compare, TAP Tempo, Auto-Sync, Shortcuts */
  $("btnCopyBlock").addEventListener("click", () => {
    const ef = state.device?.preset?.effects?.[state.selectedModule];
    if (!ef) return;
    state.copiedBlock = {
      family: ef.family,
      ordinal: ef.ordinal,
      enabled: !!ef.enabled,
      parameters: [...(ef.parameters || [])],
      familyName: ef.familyName,
      algorithmName: ef.algorithmName,
    };
    $("btnPasteBlock").disabled = false;
    toast(`Copiado: ${ef.familyName} · ${ef.algorithmName}`, "ok");
  });
  $("btnPasteBlock").addEventListener("click", async () => {
    if (!state.copiedBlock) return;
    pushUndoSnapshot();
    const b = state.copiedBlock;
    try {
      state.device = await api("/api/effect/paste", {
        method: "POST",
        body: {
          module: state.selectedModule,
          family: b.family,
          ordinal: b.ordinal,
          enabled: b.enabled,
          parameters: b.parameters,
        },
      });
      rememberSnapshot(state.device);
      renderAll();
      toast(`Pegado ${b.familyName} · ${b.algorithmName} en slot ${state.selectedModule + 1}`, "ok");
    } catch (err) { toast(err.message, "error"); }
  });

  $("btnUndo").addEventListener("click", performUndo);
  $("btnRedo").addEventListener("click", performRedo);
  $("btnAbToggle").addEventListener("click", toggleAbCompare);
  $("btnAbCopy").addEventListener("click", copyAbBank);
  $("btnTapTempo").addEventListener("click", triggerTapTempo);
  $("btnAutoSync").addEventListener("click", () => setAutoSync(!state.autoSync));
  $("btnShortcuts").addEventListener("click", () => $("shortcutsModal").classList.toggle("hidden"));
  $("btnCloseShortcuts").addEventListener("click", () => $("shortcutsModal").classList.add("hidden"));

  /* ==================== GP-SNAP STUDIO MODAL (GROOVE GURUS) ==================== */
  const GS_COLORS = ["#22d3ee", "#f472b6", "#fbbf24", "#34d399"];
  const GS_CTRL_NAMES = ["CTRL 1 · BANK−", "CTRL 2 · BANK+", "CTRL 3 · CTRL", "CTRL 4 · TAP"];
  let _gsData = null;

  function renderGpSnapStudio(data) {
    _gsData = data;
    if (!data) return;
    $("gsVerBadge").textContent = `v${data.version || "1.0.0"}`;
    $("gsPresetSub").textContent = `${data.position} · ${data.presetName} — Editá nombres en LCD, 4 CTRLs por escena y Tap Tempo en vivo.`;
    const st = data.storage || { used: 0, total: 42 };
    $("gsStorageBadge").textContent = `${st.used} / ${st.total} presets con escenas`;
    const gCnt = (data.guests || []).length;
    $("gsGuestsLbl").textContent = `Bloques invitados (Delay/Reverb): ${gCnt} ${gCnt === 1 ? "activo" : "activos"}`;
    const slotsRow = $("gsSavedSlotsRow");
    if (slotsRow) {
      slotsRow.innerHTML = "";
      (data.presetsWithScenes || []).forEach((ps) => {
        const b = document.createElement("button");
        b.type = "button";
        b.className = "btn btn-sm " + (ps.slot === data.slot ? "btn-primary" : "btn-ghost");
        b.textContent = `${ps.position}${ps.name ? ` · ${ps.name.slice(0, 12)}` : ""}`;
        b.title = "Ir a este preset con escenas GP-Snap guardadas";
        b.addEventListener("click", async () => {
          try {
            state.device = await api("/api/preset/select", { method: "POST", body: { slot: ps.slot } });
            renderAll();
            const fresh = await api("/api/gpsnap/scenes");
            renderGpSnapStudio(fresh);
          } catch (err) { toast(err.message, "error"); }
        });
        slotsRow.appendChild(b);
      });
    }
    document.querySelectorAll("#gsTapSeg .gs-seg-btn").forEach((b) => {
      b.classList.toggle("active", b.dataset.gstap === data.tapTempo);
    });

    // Live Base -> Scene diff preview & dropped-change warning (matching GrooveGurus Scenes.tsx)
    const diffBox = $("gsDiffBox");
    if (diffBox) {
      const rows = data.diff?.rows || [];
      const dropped = data.diff?.dropped || [];
      if (!rows.length && !dropped.length) {
        diffBox.classList.add("hidden");
        diffBox.innerHTML = "";
      } else {
        diffBox.classList.remove("hidden");
        const chips = rows.slice(0, 12).map((r) =>
          `<span class="gs-diff-chip"><b>${escHtml(r.block)}</b> ${escHtml(r.param)}: <i>${escHtml(r.base)}</i> → <strong>${escHtml(r.now)}</strong></span>`
        ).join("");
        const more = rows.length > 12 ? `<span class="gs-diff-chip">+${rows.length - 12} más</span>` : "";
        const warn = dropped.length
          ? `<div class="gs-diff-warn">${uiIco("alert")} No se guarda en escena: ${dropped.map(escHtml).join(" · ")}</div>`
          : "";
        diffBox.innerHTML = `
          <div class="gs-diff-head"><span class="eyebrow">DIFERENCIAS EN VIVO VS BASE (${rows.length})</span><span class="hint">Esto se guardará al pulsar «● Capturar»</span></div>
          ${rows.length ? `<div class="gs-diff-chips">${chips}${more}</div>` : ""}
          ${warn}
        `;
      }
    }

    const grid = $("gsScenesGrid");
    grid.innerHTML = "";
    const blocks = data.blocks || [];
    const ctrl4Active = data.tapTempo === "disabled";

    (data.scenes || []).forEach((sc, idx) => {
      const col = GS_COLORS[idx] || "#38bdf8";
      const ctrlMasks = Array.isArray(sc.ctrl) && sc.ctrl.length === 4 ? sc.ctrl.slice() : [0, 0, 0, 0];
      const card = document.createElement("div");
      card.className = "gs-scene-card" + (sc.exists ? " saved" : " empty") + (data.activeScene === idx ? " active-now" : "");
      card.style.setProperty("--gs-col", col);

      const ctrlRowsHtml = GS_CTRL_NAMES.map((lbl, ci) => {
        const mask = ctrlMasks[ci] || 0;
        const pills = blocks.map((blk) => {
          const on = Boolean(mask & (1 << blk.slot));
          return `<button type="button" class="gs-blk-pill ${on ? "on" : ""}" data-ci="${ci}" data-bit="${blk.slot}" title="${escHtml(blk.family)}: ${escHtml(blk.name)}">${escHtml(blk.family)}</button>`;
        }).join("");
        return `
          <div class="gs-ctrl-row ${ci === 3 && !ctrl4Active ? "dimmed" : ""}">
            <span class="gs-ctrl-lbl">${lbl}</span>
            <div class="gs-blk-pills">${pills}</div>
          </div>
        `;
      }).join("");

      const metaTxt = sc.exists
        ? `${sc.paramCount} paráms diff${sc.volume != null ? ` · Vol ${sc.volume}` : ""}${sc.bpm != null ? ` · ${sc.bpm} BPM` : ""}${sc.hasReserve ? " · Reserva" : ""}`
        : "Sin guardar (usa Base)";

      card.innerHTML = `
        <div class="gs-sc-head">
          <span class="gs-sc-letter">${sc.letter}</span>
          <input type="text" class="gs-sc-name" maxlength="16" value="${escHtml(sc.name || `CENA ${sc.letter}`)}" placeholder="CENA ${sc.letter}">
          <span class="gs-sc-meta">${metaTxt}</span>
        </div>
        <div class="gs-ctrls-wrap">${ctrlRowsHtml}</div>
        <div class="gs-sc-actions">
          <button type="button" class="btn btn-ghost btn-sm gs-btn-recall">▶ Disparar</button>
          <button type="button" class="btn btn-ghost btn-sm gs-btn-capture">● Capturar</button>
          <button type="button" class="btn btn-primary btn-sm gs-btn-save">Guardar</button>
          ${sc.exists ? `<button type="button" class="btn btn-ghost btn-sm gs-btn-del" title="Borrar Escena ${sc.letter}">✕</button>` : ""}
        </div>
      `;

      card.querySelectorAll(".gs-blk-pill").forEach((pb) => {
        pb.addEventListener("click", () => {
          const ci = Number(pb.dataset.ci);
          const bit = Number(pb.dataset.bit);
          ctrlMasks[ci] ^= (1 << bit);
          pb.classList.toggle("on", Boolean(ctrlMasks[ci] & (1 << bit)));
        });
      });

      card.querySelector(".gs-btn-recall")?.addEventListener("click", async () => {
        try {
          state.device = await api("/api/scenes/action", { method: "POST", body: { action: "recall", sceneIndex: idx } });
          renderAll();
          const fresh = await api("/api/gpsnap/scenes");
          renderGpSnapStudio(fresh);
          toast(`✓ Escena ${sc.letter} activa en GP-Snap`, "ok");
        } catch (err) { toast(err.message, "error"); }
      });

      card.querySelector(".gs-btn-capture")?.addEventListener("click", async () => {
        const nameVal = card.querySelector(".gs-sc-name")?.value.trim() || `CENA ${sc.letter}`;
        try {
          state.device = await api("/api/scenes/action", {
            method: "POST",
            body: { action: "capture", scene: idx, name: nameVal, ctrl: ctrlMasks },
          });
          renderAll();
          const fresh = await api("/api/gpsnap/scenes");
          renderGpSnapStudio(fresh);
          toast(`✓ Escena ${sc.letter} («${nameVal}») capturada y guardada`, "ok");
        } catch (err) { toast(err.message, "error"); }
      });

      const saveThisScene = async () => {
        const nameVal = card.querySelector(".gs-sc-name")?.value.trim() || `CENA ${sc.letter}`;
        try {
          const fresh = await api("/api/gpsnap/scene", {
            method: "POST",
            body: { sceneIndex: idx, name: nameVal, ctrl: ctrlMasks },
          });
          renderGpSnapStudio(fresh);
          if (state.device?.scenes) {
            state.device.scenes.sceneNames = fresh.scenes.map((x) => (x.exists ? x.name : null));
            state.device.scenes.savedMask = fresh.scenes.reduce((m, x, i) => (x.exists ? (m | (1 << i)) : m), 0);
            renderScenes(state.device.scenes);
          }
          toast(`✓ Escena ${sc.letter} («${nameVal}») guardada en GP-Snap`, "ok");
        } catch (err) { toast(err.message, "error"); }
      };
      card.querySelector(".gs-btn-save")?.addEventListener("click", saveThisScene);
      card.querySelector(".gs-sc-name")?.addEventListener("keydown", (e) => {
        if (e.key === "Enter") { e.preventDefault(); void saveThisScene(); }
      });

      card.querySelector(".gs-btn-del")?.addEventListener("click", async () => {
        if (!(await window.showConfirmModal({
          title: "Borrar escena GP-Snap",
          message: `¿Borrar la Escena ${sc.letter} de este preset en GP-Snap?`,
          confirmLabel: "Borrar escena",
          danger: true,
        }))) return;
        try {
          const fresh = await api("/api/gpsnap/scene", {
            method: "POST",
            body: { sceneIndex: idx, delete: true },
          });
          renderGpSnapStudio(fresh);
          toast(`Escena ${sc.letter} borrada`, "ok");
        } catch (err) { toast(err.message, "error"); }
      });

      grid.appendChild(card);
    });
  }
  window.renderGpSnapStudio = renderGpSnapStudio;

  async function openGpSnapStudio() {
    $("gpSnapModal")?.classList.remove("hidden");
    try {
      const data = await api("/api/gpsnap/scenes");
      renderGpSnapStudio(data);
    } catch (err) {
      toast(err.message || "No se pudieron leer las escenas de GP-Snap", "error");
    }
  }
  $("btnOpenGpSnapStudio")?.addEventListener("click", openGpSnapStudio);
  $("btnReloadGpSnap")?.addEventListener("click", openGpSnapStudio);
  $("btnCloseGpSnap")?.addEventListener("click", () => $("gpSnapModal")?.classList.add("hidden"));
  $("gpSnapModal")?.addEventListener("click", (e) => { if (e.target.id === "gpSnapModal") $("gpSnapModal").classList.add("hidden"); });

  /* Quick Name-on-Capture Dialog for GP-Snap (triggered by ● in Scenes Bar) */
  let _gsCapTargetIdx = 0;
  async function openGpSnapCaptureDialog(idx) {
    _gsCapTargetIdx = idx;
    const letter = "ABCD"[idx] || "A";
    const col = GS_COLORS[idx] || "#22d3ee";
    const curNames = state.device?.scenes?.sceneNames || [];
    const existingName = curNames[idx] || `CENA ${letter}`;
    const badge = $("gsCapBadge");
    if (badge) { badge.textContent = letter; badge.style.background = col; }
    if ($("gsCapTitle")) $("gsCapTitle").textContent = `Capturar Escena ${letter}`;
    const inp = $("gsCapNameInp");
    if (inp) inp.value = existingName;
    const diffBox = $("gsCapDiffBox");
    if (diffBox) { diffBox.classList.add("hidden"); diffBox.innerHTML = ""; }
    $("gsCaptureModal")?.classList.remove("hidden");
    setTimeout(() => { inp?.focus(); inp?.select(); }, 30);
    try {
      const data = await api("/api/gpsnap/scenes");
      const scObj = data.scenes?.[idx];
      if (inp && scObj?.exists && scObj.name) {
        inp.value = scObj.name;
        inp.select();
      }
      const rows = data.diff?.rows || [];
      const dropped = data.diff?.dropped || [];
      if (diffBox && (rows.length || dropped.length)) {
        diffBox.classList.remove("hidden");
        const chips = rows.slice(0, 8).map((r) =>
          `<span class="gs-diff-chip"><b>${escHtml(r.block)}</b> ${escHtml(r.param)}: <i>${escHtml(r.base)}</i> → <strong>${escHtml(r.now)}</strong></span>`
        ).join("");
        const warn = dropped.length ? `<div class="gs-diff-warn">${uiIco("alert")} ${dropped.map(escHtml).join(" · ")}</div>` : "";
        diffBox.innerHTML = `
          <div class="gs-diff-head"><span class="eyebrow">CAMBIOS VS BASE (${rows.length})</span></div>
          ${rows.length ? `<div class="gs-diff-chips">${chips}</div>` : ""}
          ${warn}
        `;
      }
    } catch (_) {}
  }
  window.openGpSnapCaptureDialog = openGpSnapCaptureDialog;

  async function confirmGpSnapCapture() {
    const idx = _gsCapTargetIdx;
    const letter = "ABCD"[idx] || "A";
    const nameVal = $("gsCapNameInp")?.value.trim() || `CENA ${letter}`;
    const btn = $("btnConfirmGsCap");
    if (btn) btn.disabled = true;
    try {
      state.device = await api("/api/scenes/action", {
        method: "POST",
        body: { action: "capture", scene: idx, name: nameVal },
      });
      renderAll();
      $("gsCaptureModal")?.classList.add("hidden");
      toast(`✓ Escena ${letter} («${nameVal}») capturada y guardada en GP-Snap`, "ok");
    } catch (err) {
      toast(err.message || "Error guardando escena en GP-Snap", "error");
    } finally {
      if (btn) btn.disabled = false;
    }
  }
  $("btnConfirmGsCap")?.addEventListener("click", confirmGpSnapCapture);
  $("btnCloseGsCap")?.addEventListener("click", () => $("gsCaptureModal")?.classList.add("hidden"));
  $("btnCancelGsCap")?.addEventListener("click", () => $("gsCaptureModal")?.classList.add("hidden"));
  $("gsCaptureModal")?.addEventListener("click", (e) => { if (e.target.id === "gsCaptureModal") $("gsCaptureModal").classList.add("hidden"); });
  $("gsCapNameInp")?.addEventListener("keydown", (e) => {
    if (e.key === "Enter") { e.preventDefault(); void confirmGpSnapCapture(); }
    else if (e.key === "Escape") $("gsCaptureModal")?.classList.add("hidden");
  });
  document.querySelectorAll("#gsTapSeg .gs-seg-btn").forEach((b) => {
    b.addEventListener("click", async () => {
      const mode = b.dataset.gstap;
      try {
        await api("/api/gpsnap/settings", { method: "POST", body: { tapTempo: mode } });
        if (_gsData) {
          _gsData.tapTempo = mode;
          renderGpSnapStudio(_gsData);
        }
        toast(`✓ Tap Tempo GP-Snap: ${b.textContent}`, "ok");
      } catch (err) { toast(err.message, "error"); }
    });
  });

  /* Appearance Studio Modal */
  $("btnAppearance").addEventListener("click", () => {
    renderAppearanceStudio();
    $("appearanceModal").classList.remove("hidden");
  });
  $("btnCloseAppearance").addEventListener("click", () => $("appearanceModal").classList.add("hidden"));
  $("btnResetAppearance").addEventListener("click", () => {
    state.prefs = { ...DEFAULT_PREFS, panelOrder: [...DEFAULT_PANEL_ORDER], fsColors: [...DEFAULT_PREFS.fsColors] };
    document.body.classList.add("glass-mode");
    applyPrefs(true);
    renderAppearanceStudio();
    toast("Apariencia restablecida a fábrica", "ok");
  });
  $("btnToggleGearInfo")?.addEventListener("click", () => {
    state.prefs.showGearInfo = !state.prefs.showGearInfo;
    applyPrefs(false);
  });
  $("prefFitScreen")?.addEventListener("change", (e) => { state.prefs.fitScreen = e.target.checked; applyPrefs(false); });
  $("prefShowScenes")?.addEventListener("change", (e) => { state.prefs.showScenes = e.target.checked; applyPrefs(false); });
  $("btnResetPanelOrder")?.addEventListener("click", () => {
    state.prefs.panelOrder = [...DEFAULT_PANEL_ORDER];
    applyPrefs(false);
    renderAppearanceStudio();
    toast("Orden de paneles restablecido", "ok");
  });
  document.querySelectorAll("#accentSwatches .swatch-btn, #accentSwatches .swatch-dot").forEach((el) => {
    el.addEventListener("click", () => {
      state.prefs.accent = el.dataset.accent || "";
      applyPrefs(true);
      renderAppearanceStudio();
    });
  });
  $("customAccentPicker")?.addEventListener("input", (e) => {
    state.prefs.accent = e.target.value;
    applyPrefs(true);
    document.querySelectorAll("#accentSwatches .swatch-btn, #accentSwatches .swatch-dot").forEach((el) => el.classList.remove("active"));
  });
  document.querySelectorAll("#pcColorModeRow .seg-btn").forEach((b) => b.addEventListener("click", () => {
    state.prefs.darkMode = b.dataset.cmode !== "light";
    applyPrefs(true);
    renderAppearanceStudio();
  }));
  document.querySelectorAll("#knobStyleRow .seg-btn").forEach((b) => b.addEventListener("click", () => { state.prefs.knobStyle = b.dataset.knob; applyPrefs(true); renderAppearanceStudio(); }));
  $("btnToggleDemoMode")?.addEventListener("click", async () => {
    const want = !state.device?.demoMode;
    try {
      const res = await api("/api/demo/toggle", { method: "POST", body: { enabled: want } });
      state.catalog = await api("/api/catalog");
      if (res.demoMode && res.state) {
        state.device = res.state;
        if (res.state.presetNames) state.presetNames = res.state.presetNames;
        state.settings = null;
        renderAll();
        if (document.getElementById("tab-global")?.classList.contains("active")) void loadGlobalSettings(true);
        toast("Modo Demostración activado · GP-200 Virtual (MX42)", "ok");
      } else {
        state.settings = null;
        clearCachedHardwareSlots();
        await connectAndSync();
        toast("Modo Demostración desactivado", "ok");
      }
      renderAppearanceStudio();
    } catch (err) { toast(err.message, "error"); }
  });
  // Secret 7-click Developer Mode unlock on topbar brand (mirrors Android)
  (() => {
    const brand = document.querySelector(".topbar .brand");
    if (!brand) return;
    let taps = 0, lastT = 0;
    brand.addEventListener("click", async () => {
      const now = Date.now();
      taps = (now - lastT < 1600) ? taps + 1 : 1;
      lastT = now;
      if (taps === 5) toast("Faltan 2 toques para Modo Desarrollador...");
      else if (taps === 6) toast("Falta 1 toque para Modo Desarrollador...");
      else if (taps >= 7) {
        taps = 0;
        const next = localStorage.getItem("gp200_dev_mode_v1") === "1" ? "0" : "1";
        try { localStorage.setItem("gp200_dev_mode_v1", next); } catch (_) {}
        if (next !== "1" && state.device?.demoMode) {
          try { await api("/api/demo/toggle", { method: "POST", body: { enabled: false } }); clearCachedHardwareSlots(); await connectAndSync(); } catch (_) {}
        }
        renderAppearanceStudio();
        toast(next === "1" ? "Modo Desarrollador activado (Modo Demo disponible en Ajustes)" : "Modo Desarrollador desactivado", "ok");
      }
    });
  })();
  document.querySelectorAll("#pedalStyleRow .seg-btn").forEach((b) => b.addEventListener("click", () => { state.prefs.pedalStyle = b.dataset.pedal; applyPrefs(true); renderAppearanceStudio(); }));
  document.querySelectorAll("#fontStyleRow .seg-btn").forEach((b) => b.addEventListener("click", () => { state.prefs.font = b.dataset.font; applyPrefs(false); renderAppearanceStudio(); }));
  document.querySelectorAll("#radiusStyleRow .seg-btn").forEach((b) => b.addEventListener("click", () => { state.prefs.radius = b.dataset.radius; applyPrefs(false); renderAppearanceStudio(); }));
  document.querySelectorAll("#densityStyleRow .seg-btn").forEach((b) => b.addEventListener("click", () => { state.prefs.density = b.dataset.density; applyPrefs(false); renderAppearanceStudio(); }));
  $("prefShowGearInfo")?.addEventListener("change", (e) => { state.prefs.showGearInfo = e.target.checked; applyPrefs(false); });
  $("prefShowDsp")?.addEventListener("change", (e) => { state.prefs.showDsp = e.target.checked; applyPrefs(false); });
  $("prefAmbientGlow")?.addEventListener("change", (e) => { state.prefs.ambientGlow = e.target.checked; applyPrefs(false); });
  $("btnResetFsColors")?.addEventListener("click", () => {
    state.prefs.fsColors = [...DEFAULT_PREFS.fsColors];
    saveUiPrefs();
    renderAppearanceStudio();
    if (state.settings) renderGlobalSettings();
    toast("Colores de footswitches restablecidos", "ok");
  });

  /* Patch Modal sub-tabs */
  document.querySelectorAll("#pmTabs .mode-pill").forEach((b) => {
    b.addEventListener("click", () => {
      document.querySelectorAll("#pmTabs .mode-pill").forEach((x) => x.classList.toggle("active", x === b));
      document.querySelectorAll(".pm-sec").forEach((s) => s.classList.toggle("active", s.id === `pmsec-${b.dataset.pmsec}`));
    });
  });

  /* NAM / User IR sub-tabs */
  document.querySelectorAll("[data-namsec]").forEach((b) => {
    b.addEventListener("click", () => {
      document.querySelectorAll("[data-namsec]").forEach((x) => x.classList.toggle("active", x === b));
      document.querySelectorAll(".nam-subsec").forEach((s) => s.classList.toggle("active", s.id === `namsec-${b.dataset.namsec}`));
      if (b.dataset.namsec === "ir-main") {
        loadUserIrs();
        drawIrCurveSvg([]);
      } else if (b.dataset.namsec === "nam-slots") {
        if (!state.namSlots.length && state.device?.connected && !state.device?.offlineMode) {
          loadNamSlots();
        }
      }
    });
  });

  /* Scenes .gpscene import */
  $("btnImportScene").addEventListener("click", () => $("sceneImportFile").click());
  $("sceneImportFile").addEventListener("change", async (e) => {
    const f = e.target.files?.[0];
    if (!f) return;
    if (!(await window.showConfirmModal({
      title: "Restaurar escenas",
      message: `¿Restaurar las 4 escenas de «${f.name}» sobre el preset activo de la GP-200?`,
      confirmLabel: "Restaurar escenas",
      danger: false,
    }))) {
      e.target.value = "";
      return;
    }
    toast(`Restaurando paquete .gpscene '${f.name}'...`);
    try {
      const b64 = await fileToBase64(f);
      state.device = await api("/api/scenes/import", { method: "POST", body: { contentBase64: b64 } });
      rememberSnapshot(state.device);
      renderAll();
      toast("Escenas .gpscene restauradas. Recordá Guardar en GP-200.", "ok");
    } catch (err) { toast(err.message, "error"); }
    finally { e.target.value = ""; }
  });

  /* User IRs (.wav preview, upload, rename, clear) */
  $("btnRefreshIr").addEventListener("click", loadUserIrs);
  $("irFileInput").addEventListener("change", async (e) => {
    const f = e.target.files?.[0];
    if (!f) return;
    if (!$("irNameInput").value.trim()) {
      $("irNameInput").value = f.name.replace(/\.wav$/i, "").replace(/[^A-Za-z0-9 _.-]/g, "_").slice(0, 16);
    }
    $("irMetaText").textContent = "Analizando .wav y calculando curva de frecuencia...";
    try {
      const b64 = await fileToBase64(f);
      const pv = await api("/api/ir/preview", { method: "POST", body: { contentBase64: b64, name: $("irNameInput").value || f.name } });
      $("irMetaText").textContent = `${pv.sourceRate} Hz · ${pv.sourceBits}-bit · ${pv.sourceChannels === 1 ? "Mono" : "Estéreo (L)"} · ${pv.retainedFrames}/1024 smp`;
      drawIrCurveSvg(pv.curve);
    } catch (err) {
      $("irMetaText").textContent = "Error: " + err.message;
      toast(err.message, "error");
    }
  });
  $("btnUploadIr").addEventListener("click", async () => {
    const f = $("irFileInput").files?.[0];
    const slot = Number($("irSlotSelect").value || 0);
    const name = $("irNameInput").value.trim();
    if (!f) return toast("Elegí un archivo .wav primero", "error");
    if (!name) return toast("Escribí un nombre (1–16 caracteres)", "error");
    $("btnUploadIr").disabled = true;
    $("irStatusBox").textContent = `Resampleando a 44.1 kHz / 1024 smp y subiendo '${name}' a IR ${String(slot + 1).padStart(2, "0")}...`;
    try {
      const b64 = await fileToBase64(f);
      const res = await api("/api/ir/upload", {
        method: "POST",
        body: { slot, name, filename: f.name, contentBase64: b64 },
      });
      state.userIrs = res.irs || [];
      renderIrGrid();
      drawIrCurveSvg(res.curve);
      state.catalog = await api("/api/catalog");
      $("irStatusBox").textContent = `¡Listo! '${res.name}' subido a IR ${String(slot + 1).padStart(2, "0")} (${res.confirmed ? "confirmado por GP-200" : "enviado"}).\nCopia local: ${res.savedWav}`;
      toast(`User IR '${res.name}' cargado en IR ${String(slot + 1).padStart(2, "0")}`, "ok");
    } catch (err) {
      $("irStatusBox").textContent = "Error: " + err.message;
      toast(err.message, "error");
    } finally { $("btnUploadIr").disabled = false; }
  });
  $("btnSaveIrOffline")?.addEventListener("click", async () => {
    const f = $("irFileInput")?.files?.[0];
    if (!f) return toast("Elegí un archivo .wav primero", "error");
    try {
      const b64 = await fileToBase64(f);
      const res = await api("/api/ir/library/save", { method: "POST", body: { filename: f.name, contentBase64: b64 } });
      $("irStatusBox").textContent = `✓ '${res.filename}' guardado en tu biblioteca offline de IRs (ir-library).`;
      toast(`✓ IR '${res.filename}' guardado offline`, "ok");
    } catch (err) { toast(err.message, "error"); }
  });
  $("btnRenameIr").addEventListener("click", async () => {
    const slot = Number($("irSlotSelect").value || 0);
    const name = $("irNameInput").value.trim();
    if (!name) return toast("Escribí el nuevo nombre (1–16 caracteres)", "error");
    try {
      const res = await api("/api/ir/rename", { method: "POST", body: { slot, name } });
      state.userIrs = res.irs || [];
      renderIrGrid();
      state.catalog = await api("/api/catalog");
      toast(`IR ${String(slot + 1).padStart(2, "0")} renombrado a '${res.name}'`, "ok");
    } catch (err) { toast(err.message, "error"); }
  });
  $("btnClearIr").addEventListener("click", async () => {
    const slot = Number($("irSlotSelect").value || 0);
    if (!(await window.showConfirmModal({
      title: "Vaciar slot User IR",
      message: `¿Vaciar el slot User IR ${String(slot + 1).padStart(2, "0")} en tu GP-200?`,
      confirmLabel: "Vaciar slot",
      danger: true,
    }))) return;
    try {
      const res = await api("/api/ir/clear", { method: "POST", body: { slot } });
      state.userIrs = res.irs || [];
      renderIrGrid();
      state.catalog = await api("/api/catalog");
      toast(`Slot IR ${String(slot + 1).padStart(2, "0")} limpiado`, "ok");
    } catch (err) { toast(err.message, "error"); }
  });

  /* Native Desktop Feel: suppress browser context menu outside editable inputs (Shift+RightClick keeps devtools) */
  document.addEventListener("contextmenu", (e) => {
    if (e.shiftKey) return;
    const t = e.target;
    if (t && (t.tagName === "INPUT" || t.tagName === "TEXTAREA" || t.isContentEditable || t.closest?.("input, textarea, [contenteditable='true']"))) {
      return;
    }
    e.preventDefault();
  });

  /* Global Keyboard Shortcuts */
  document.addEventListener("keydown", (e) => {
    const kLow = (e.key || "").toLowerCase();
    // Block browser-only shortcuts (Print, View Source, Find Next, accidental F5 reload)
    if (((e.ctrlKey || e.metaKey) && (kLow === "p" || kLow === "u" || kLow === "g")) || e.key === "F3" || (e.key === "F5" && !e.ctrlKey && !e.shiftKey)) {
      e.preventDefault();
      return;
    }
    if (e.key === "Escape") {
      $("patchModal").classList.add("hidden");
      $("shortcutsModal").classList.add("hidden");
      $("appearanceModal").classList.add("hidden");
      $("remoteModal").classList.add("hidden");
      document.getElementById("pcUpdClose")?.click();
      document.getElementById("pcShareModal")?.remove();
      closePresetPicker();
      closeThemePicker();
      closeBlockPicker();
      closeIoPopover();
      return;
    }
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "s") {
      e.preventDefault();
      const modalOpen = ["patchModal", "shortcutsModal", "appearanceModal", "remoteModal"].some(
        (id) => !$(id).classList.contains("hidden")
      ) || !!document.querySelector("#pcUpdateModal, #pcShareModal, .pro-mp-overlay:not(.hidden), .pro-mp-backdrop:not(.hidden)");
      if (!modalOpen && $("tab-editor").classList.contains("active")) {
        $("btnSavePreset").click();
      }
      return;
    }
    const tag = document.activeElement?.tagName;
    if (tag === "INPUT" || tag === "SELECT" || tag === "TEXTAREA") return;
    const anyModalOpen =
      !$("patchModal").classList.contains("hidden") ||
      !$("shortcutsModal").classList.contains("hidden") ||
      !$("appearanceModal").classList.contains("hidden") ||
      !$("remoteModal").classList.contains("hidden") ||
      !$("presetPickerMenu").classList.contains("hidden") ||
      !$("blockPickerMenu").classList.contains("hidden") ||
      !$("ioPopoverMenu").classList.contains("hidden") ||
      !!document.querySelector("#pcUpdateModal, #pcShareModal, .pro-mp-overlay:not(.hidden), .pro-mp-backdrop:not(.hidden)");
    if (e.key === "?") {
      e.preventDefault();
      $("shortcutsModal").classList.toggle("hidden");
      return;
    }
    if (anyModalOpen) return;

    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "z") {
      e.preventDefault();
      if (e.shiftKey) performRedo();
      else performUndo();
      return;
    }
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "y") {
      e.preventDefault();
      performRedo();
      return;
    }
    if (!document.querySelector("#tab-editor.active")) return;

    if (e.code === "Space") {
      e.preventDefault();
      triggerTapTempo();
      const tb = $("btnTapTempo");
      if (tb) { tb.classList.add("btn-primary"); clearTimeout(tb._fl); tb._fl = setTimeout(() => tb.classList.remove("btn-primary"), 160); }
    } else if (e.key.toLowerCase() === "b" && !e.ctrlKey && !e.metaKey && !e.altKey) {
      e.preventDefault();
      toggleSelectedBypass();
    } else if (e.key.toLowerCase() === "t" && !e.ctrlKey && !e.metaKey && !e.altKey) {
      e.preventDefault();
      triggerTapTempo();
    } else if (e.key === "0" && !state.device?.offlineMode) {
      $("btnSceneBase").click();
    } else if (["1", "2", "3", "4"].includes(e.key) && !state.device?.offlineMode) {
      const idx = Number(e.key) - 1;
      document.querySelector(`.scene-btn[data-recall="${idx}"]`)?.click();
    } else if (e.key === "ArrowLeft") {
      e.preventDefault();
      if (e.altKey) {
        const ch = state.device?.preset?.chain || [];
        const pIdx = ch.indexOf(state.selectedModule);
        if (pIdx > 0) {
          state.selectedModule = ch[pIdx - 1];
          renderChain(state.device.preset, state.device.dualChain);
          renderInspector(state.device.preset);
        }
      } else if (!state.device?.offlineMode) {
        selectPresetFast(state.currentSlot - 1);
      }
    } else if (e.key === "ArrowRight") {
      e.preventDefault();
      if (e.altKey) {
        const ch = state.device?.preset?.chain || [];
        const pIdx = ch.indexOf(state.selectedModule);
        if (pIdx >= 0 && pIdx < ch.length - 1) {
          state.selectedModule = ch[pIdx + 1];
          renderChain(state.device.preset, state.device.dualChain);
          renderInspector(state.device.preset);
        }
      } else if (!state.device?.offlineMode) {
        selectPresetFast(state.currentSlot + 1);
      }
    }
  });

  /* Global Footswitch Mode / Reset / EQ / MIDI Search / Drum */
  document.querySelectorAll("#fsModePills .mode-pill").forEach((b) => {
    b.addEventListener("click", async () => {
      const m = Number(b.dataset.fsmode);
      try {
        state.settings = await api("/api/settings/footswitch-mode", { method: "POST", body: { mode: m } });
        renderGlobalSettings();
        toast(`Modo Footswitch cambiado a ${b.textContent.trim()}`, "ok");
      } catch (err) { toast(err.message, "error"); }
    });
  });
  $("gFsMode").addEventListener("change", async (e) => {
    try {
      state.settings = await api("/api/settings/global", { method: "POST", body: { selector: 35, value: Number(e.target.value) } });
      renderGlobalSettings();
      toast("FS Mode actualizado", "ok");
    } catch (err) { toast(err.message, "error"); }
  });
  $("btnResetFsTemplate").addEventListener("click", async () => {
    const mode = state.settings?.activeFootswitchMode ?? 0;
    if (mode > 2) return;
    if (!(await window.showConfirmModal({
      title: "Restablecer Footswitches",
      message: "¿Restablecer esta plantilla de Footswitches a fábrica? Se guarda un backup previo automático.",
      confirmLabel: "Restablecer",
      danger: true,
    }))) return;
    try {
      state.settings = await api("/api/settings/footswitch-reset", { method: "POST", body: { template: mode } });
      renderGlobalSettings();
      toast("Plantilla restablecida (backup previo guardado)", "ok");
    } catch (err) { toast(err.message, "error"); }
  });
  $("gEqToggle").addEventListener("change", async (e) => {
    try {
      state.settings = await api("/api/settings/global", { method: "POST", body: { selector: 30, value: e.target.checked ? 1 : 0 } });
      renderGlobalSystemInfo(state.settings);
      toast(`Global EQ ${e.target.checked ? "ON" : "OFF"}`, "ok");
    } catch (err) { toast(err.message, "error"); }
  });
  $("btnResetGlobalEq")?.addEventListener("click", async () => {
    if (!(await window.showConfirmModal({
      title: "Restablecer Global EQ",
      message: "¿Restablecer todas las bandas del Global EQ a plano (0 dB)? Mantiene tu Master Volume.",
      confirmLabel: "Restablecer",
      danger: false,
    }))) return;
    try {
      state.settings = await api("/api/settings/eq-reset", { method: "POST", body: {} });
      renderGlobalSettings();
      toast("Global EQ restablecido a plano", "ok");
    } catch (err) { toast(err.message, "error"); }
  });
  $("gMasterVolSlider")?.addEventListener("input", (e) => {
    if ($("gMasterVolVal")) $("gMasterVolVal").textContent = `${e.target.value}%`;
  });
  $("gMasterVolSlider")?.addEventListener("change", async (e) => {
    try {
      state.settings = await api("/api/settings/eq", { method: "POST", body: { selector: 30, value: Number(e.target.value) } });
      renderGlobalSettings();
      toast(`Master Volume = ${e.target.value}%`, "ok");
    } catch (err) { toast(err.message, "error"); }
  });
  $("btnEnableUsbMidi")?.addEventListener("click", async () => {
    try {
      state.settings = await api("/api/settings/global", { method: "POST", body: { selector: 14, value: 2 } });
      renderGlobalSettings();
      toast("MIDI In Source → Mixed (DIN + USB)", "ok");
    } catch (err) { toast(err.message, "error"); }
  });
  $("btnGlobalOpenPatchSettings")?.addEventListener("click", () => {
    if (typeof openPatchSettingsModal === "function") openPatchSettingsModal();
  });
  $("btnGlobalGoFw")?.addEventListener("click", () => switchTab("firmware"));

  // Live Hardware MIDI CC controls (Tuner, Looper, Tap Tempo, EXP1, CTRL 1-8)
  document.querySelectorAll("#gsec-live [data-cc]").forEach((btn) => {
    btn.addEventListener("click", () => {
      sendLiveMidiCc(btn.dataset.cc, btn.dataset.val, btn.dataset.label || btn.textContent.trim());
    });
  });
  $("gLiveBpmSlider")?.addEventListener("input", (e) => {
    if ($("gLiveBpmVal")) $("gLiveBpmVal").textContent = `${e.target.value} BPM`;
  });
  $("btnSendLiveBpm")?.addEventListener("click", async () => {
    const bpm = Math.max(40, Math.min(250, Number($("gLiveBpmSlider")?.value || 120)));
    const msb = bpm >= 128 ? 1 : 0;
    const lsb = bpm >= 128 ? bpm - 128 : bpm;
    try {
      await api("/api/midi/cc", {
        method: "POST",
        body: { messages: [{ cc: 73, value: msb }, { cc: 74, value: lsb }] },
      });
      toast(`Tempo global → ${bpm} BPM`, "ok");
    } catch (err) { toast(err.message, "error"); }
  });
  const wireCcSlider = (sliderId, valId, cc, label) => {
    const sl = $(sliderId);
    const vl = $(valId);
    if (!sl) return;
    sl.addEventListener("input", () => { if (vl) vl.textContent = `${sl.value}%`; });
    sl.addEventListener("change", () => sendLiveMidiCc(cc, Number(sl.value), `${label} ${sl.value}%`));
  };
  wireCcSlider("gLooperRecVol", "gLooperRecVolVal", 66, "Looper Rec Vol");
  wireCcSlider("gLooperPlayVol", "gLooperPlayVolVal", 67, "Looper Play Vol");
  wireCcSlider("gLiveExp1", "gLiveExp1Val", 11, "EXP 1");
  wireCcSlider("gLivePatchVol", "gLivePatchVolVal", 7, "Volumen Preset");
  $("midiCcSearch").addEventListener("input", (e) => {
    if (state.settings) renderMidiCcTable(state.settings.midiCcList || [], e.target.value);
  });
  $("drumPatternSelect").addEventListener("change", async (e) => {
    try {
      state.settings = await api("/api/settings/drum", { method: "POST", body: { pattern: Number(e.target.value) } });
      if (state.drumGrid) state.drumGrid.slotShown = null;
      renderDrum(state.settings);
    }
    catch (err) { toast(err.message, "error"); }
  });
  $("btnDrumGridReload")?.addEventListener("click", loadDrumGrid);
  $("btnDrumLengthApply")?.addEventListener("click", applyDrumLength);
  $("btnDrumBankSave")?.addEventListener("click", saveDrumBank);
  $("btnDrumPlay").addEventListener("click", async () => {
    const playing = !(state.settings?.drum?.playing);
    try {
      state.settings = await api("/api/settings/drum", { method: "POST", body: { playing } });
      renderDrum(state.settings);
    } catch (err) { toast(err.message, "error"); }
  });

  /* NAM */
  $("btnRefreshNam").addEventListener("click", loadNamSlots);
  $("namSlotSelect")?.addEventListener("change", () => {
    const idx = String($("namSlotSelect").value);
    document.querySelectorAll(".nam-slot").forEach((c, i) => {
      c.classList.toggle("selected", String(state.namSlots[i]?.index) === idx);
    });
    syncNamSlotToolbar();
  });
  $("btnRenameNamSlot")?.addEventListener("click", async () => {
    const slot = Number($("namSlotSelect").value);
    const slotObj = state.namSlots.find((s) => s.index === slot);
    const newName = ($("namRenameInput")?.value || "").trim();
    if (!slotObj || !slotObj.used) return toast("Elegí un slot NAM ocupado primero", "error");
    if (!slotObj.canLoad) return toast(`Slot ${slotObj.slotLabel} bloqueado: ${slotObj.reason}`, "error");
    if (!newName || newName.length > 16) return toast("Escribí un nombre ASCII de 1 a 16 caracteres", "error");
    if (newName === slotObj.name) return toast("El slot ya tiene ese nombre", "ok");
    if (!(await window.showConfirmModal({
      title: `Renombrar ${slotObj.slotLabel}`,
      message: `Se renombrará de «${slotObj.name}» a «${newName}» con respaldo previo y verificación byte a byte.`,
      confirmLabel: "Renombrar",
      danger: false,
    }))) return;
    const btn = $("btnRenameNamSlot");
    btn.disabled = true;
    $("namStatusBox").textContent = `Respaldando y renombrando ${slotObj.slotLabel} a «${newName}»... No desconectes la GP-200.`;
    try {
      const res = await api("/api/nam/rename", { method: "POST", body: { slot, name: newName } });
      state.namSlots = res.slots;
      renderNamGrid();
      state.catalog = await api("/api/catalog");
      $("namBadge").textContent = `${state.namSlots.filter((s) => s.used).length}/32`;
      $("namStatusBox").textContent = `¡Listo! ${slotObj.slotLabel} renombrado a «${res.name}» y verificado (CRC ${res.crc}). Backup: ${res.backupFile}`;
      toast(`NAM renombrado a «${res.name}»`, "ok");
    } catch (err) {
      $("namStatusBox").textContent = "Error: " + err.message;
      toast(err.message, "error");
    } finally {
      btn.disabled = false;
      syncNamSlotToolbar();
    }
  });
  $("btnExportNamSlot")?.addEventListener("click", () => {
    const slot = Number($("namSlotSelect").value);
    const slotObj = state.namSlots.find((s) => s.index === slot);
    if (!slotObj || !slotObj.used) return toast("Elegí un slot NAM ocupado para exportar", "error");
    const a = document.createElement("a");
    a.href = `/api/nam/export-slot?slot=${encodeURIComponent(slot)}`;
    document.body.appendChild(a);
    a.click();
    a.remove();
    toast(`Descargando ${slotObj.slotLabel} (${slotObj.name})...`, "ok");
  });
  $("btnBackupAllNams")?.addEventListener("click", () => runBackupAllNams($("btnBackupAllNams")));
  $("btnBackupAllNamsQuick")?.addEventListener("click", () => runBackupAllNams($("btnBackupAllNamsQuick")));
  $("namFileInput").addEventListener("change", (e) => {
    const f = e.target.files?.[0];
    if (f && !$("namNameInput").value.trim()) {
      $("namNameInput").value = f.name.replace(/\.nam$/i, "").replace(/[^A-Za-z0-9 _-]/g, "_").slice(0, 16);
    }
  });
  $("btnUploadNam").addEventListener("click", async () => {
    const f = $("namFileInput").files?.[0];
    const slot = Number($("namSlotSelect").value);
    const name = $("namNameInput").value.trim();
    if (!f) return toast("Elegí un archivo .nam primero", "error");
    if (!name) return toast("Escribí un nombre (1–16 caracteres)", "error");
    $("btnUploadNam").disabled = true;
    $("namStatusBox").textContent = `Validando A2 Lite, respaldando slot ${slot + 1} y subiendo '${name}'... No desconectes la GP-200.`;
    try {
      const b64 = await fileToBase64(f);
      const res = await api("/api/nam/upload", { method: "POST", body: { slot, name, contentBase64: b64 } });
      state.namSlots = res.slots;
      renderNamGrid();
      state.catalog = await api("/api/catalog");
      $("namBadge").textContent = `${state.namSlots.filter((s) => s.used).length}/32`;
      $("namStatusBox").textContent = `¡Listo! '${res.name}' subido y verificado byte-a-byte en NAM ${String(slot + 1).padStart(2, "0")} (CRC ${res.crc}).\nBackup previo: ${res.backupFile}`;
      toast(`NAM '${res.name}' cargado y verificado`, "ok");
    } catch (err) {
      $("namStatusBox").textContent = "Error: " + err.message;
      toast(err.message, "error");
    } finally { $("btnUploadNam").disabled = false; }
  });

  $("btnSaveNamToLib").addEventListener("click", async () => {
    const f = $("namFileInput").files?.[0];
    if (!f) return toast("Elegí un archivo .nam primero", "error");
    try {
      const b64 = await fileToBase64(f);
      const res = await api("/api/nam/library/save", { method: "POST", body: { filename: f.name, contentBase64: b64 } });
      toast(res.compatible ? `Guardado en biblioteca (✓ A2 Lite): ${res.filename}` : `Guardado (no es A2 Lite 48kHz): ${res.filename}`, res.compatible ? "ok" : "error");
      await loadNamLibrary();
    } catch (err) { toast(err.message, "error"); }
  });

  /* TONE3000 & Local NAM Library */
  $("btnPcSaveNamOffline")?.addEventListener("click", () => $("pcSaveNamOfflineInput")?.click());
  $("pcSaveNamOfflineInput")?.addEventListener("change", async (e) => {
    const files = Array.from(e.target.files || []);
    e.target.value = "";
    if (!files.length) return;
    let saved = 0;
    for (const f of files) {
      try {
        const b64 = await fileToBase64(f);
        await api("/api/nam/library/save", { method: "POST", body: { filename: f.name, contentBase64: b64 } });
        saved++;
      } catch (err) { toast(`${f.name}: ${err.message}`, "error"); }
    }
    if (saved > 0) {
      toast(`✓ ${saved} archivo(s) .nam guardado(s) en tu biblioteca offline`, "ok");
      await loadNamLibrary();
    }
  });
  $("btnRefreshNamLib").addEventListener("click", loadNamLibrary);
  $("namLibOnlyCompat").addEventListener("change", loadNamLibrary);

  $("btnT3kSaveKey").addEventListener("click", async () => {
    try {
      await api("/api/tone3000/key", { method: "POST", body: { key: $("t3kKeyInput").value } });
      $("t3kKeyInput").value = "";
      await loadT3kStatus();
      toast("Publishable Key guardada", "ok");
    } catch (err) { toast(err.message, "error"); }
  });
  $("btnT3kConnect").addEventListener("click", () => startT3kOauth(null));
  $("btnT3kSelectFlow").addEventListener("click", () => startT3kOauth("select_tone"));
  $("btnT3kDisconnect").addEventListener("click", async () => {
    try {
      await api("/api/tone3000/disconnect", { method: "POST" });
      await loadT3kStatus();
      toast("Desconectado de TONE3000", "ok");
    } catch (err) { toast(err.message, "error"); }
  });
  $("btnT3kSearch").addEventListener("click", () => browseT3k("search"));
  $("t3kQuery").addEventListener("keydown", (e) => {
    if (e.key === "Enter") browseT3k("search");
  });
  document.querySelectorAll(".t3k-feed-btn").forEach((b) => {
    b.addEventListener("click", () => browseT3k(b.dataset.mode));
  });
  window.addEventListener("message", (ev) => {
    if (ev.data && ev.data.type === "t3k-callback") {
      if (ev.data.ok) {
        toast("TONE3000 autorizado", "ok");
        loadT3kStatus(true);
      } else {
        toast("Error en autorización de TONE3000", "error");
      }
    }
  });

  /* Library & Firmware */
  $("btnLoadLibRange").addEventListener("click", loadLibraryRange);
  $("libBankRange")?.addEventListener("change", renderLibraryFromCacheOrLoad);
  $("btnLibOrganizeToggle")?.addEventListener("click", () => {
    openLibOrgModal({ scope: "preset", fromSlot: Number(state.device?.preset?.index ?? 0) });
  });
  document.querySelectorAll("#orgModalActionRow .seg-btn").forEach((b) => {
    b.addEventListener("click", () => {
      orgModalState.action = b.dataset.omact || "swap";
      libOrg.mode = orgModalState.action;
      document.querySelectorAll("#orgModalActionRow .seg-btn").forEach((x) => x.classList.toggle("active", x === b));
      renderOrgModalLists();
    });
  });
  document.querySelectorAll("#orgModalScopeRow .seg-btn").forEach((b) => {
    b.addEventListener("click", () => {
      orgModalState.scope = b.dataset.omscope || "preset";
      document.querySelectorAll("#orgModalScopeRow .seg-btn").forEach((x) => x.classList.toggle("active", x === b));
      renderOrgModalLists();
    });
  });
  $("orgModalIncludeScenes")?.addEventListener("change", () => {
    if ($("libOrgIncludeScenes")) $("libOrgIncludeScenes").checked = $("orgModalIncludeScenes").checked;
  });
  $("orgFromSearch")?.addEventListener("input", renderOrgModalLists);
  $("orgToSearch")?.addEventListener("input", renderOrgModalLists);
  $("btnCloseOrgModal")?.addEventListener("click", () => $("libOrgModal")?.classList.add("hidden"));
  $("btnOrgModalCancel")?.addEventListener("click", () => $("libOrgModal")?.classList.add("hidden"));
  $("libOrgModal")?.addEventListener("click", (e) => { if (e.target.id === "libOrgModal") $("libOrgModal")?.classList.add("hidden"); });
  $("btnOrgModalUndo")?.addEventListener("click", async () => {
    await executeOrganizerUndo();
    renderOrgModalLists();
  });
  $("btnOrgModalTagShortcut")?.addEventListener("click", () => {
    const s = orgModalState.fromSlot;
    const nm = state.presetNames?.[s] || state.presetNames?.[String(s)] || "—";
    const sTags = (window.getSlotTagsMap?.() || {})[String(s)] || [];
    $("libOrgModal")?.classList.add("hidden");
    window.openPresetTagModal?.({ slot: s, label: `${slotLabel(s)} · ${nm}`, tags: sTags });
  });
  $("btnOrgModalApply")?.addEventListener("click", async () => {
    if ($("libOrgIncludeScenes") && $("orgModalIncludeScenes")) {
      $("libOrgIncludeScenes").checked = $("orgModalIncludeScenes").checked;
    }
    const btn = $("btnOrgModalApply");
    if (btn) btn.disabled = true;
    try {
      if (orgModalState.scope === "bank") {
        await executeBankOrganize(orgModalState.action, orgModalState.fromBank, orgModalState.toBank);
      } else {
        await executePresetOrganize(orgModalState.action, orgModalState.fromSlot, orgModalState.toSlot);
      }
      renderOrgModalLists();
      $("libOrgModal")?.classList.add("hidden");
    } finally {
      if (btn) btn.disabled = false;
    }
  });
  $("btnLibOrgClickMode")?.addEventListener("click", () => {
    libOrg.clickPick = !libOrg.clickPick;
    libOrg.selectedSlot = null;
    libOrg.selectedBank = null;
    $("btnLibOrgClickMode")?.classList.toggle("active", libOrg.clickPick);
    setLibOrgHint(
      libOrg.clickPick
        ? "Modo Clic→Clic activo: hacé clic en el preset o banco origen y luego en el destino."
        : "Clic en un preset lo carga · Arrastrá cualquier preset o banco (⋮⋮) sobre otro para reorganizar."
    );
    renderLibraryFromCacheOrLoad();
  });
  document.querySelectorAll(".lib-org-mode").forEach((btn) => {
    btn.addEventListener("click", () => {
      libOrg.mode = btn.dataset.orgmode || "swap";
      document.querySelectorAll(".lib-org-mode").forEach((b) => b.classList.toggle("active", b === btn));
    });
  });
  $("btnLibOrgPresetGo")?.addEventListener("click", () => {
    void executePresetOrganize(
      $("libOrgPresetAct")?.value || "swap",
      $("libOrgFromSlot")?.value,
      $("libOrgToSlot")?.value
    );
  });
  $("btnLibOrgBankGo")?.addEventListener("click", () => {
    void executeBankOrganize(
      $("libOrgBankAct")?.value || "swap",
      $("libOrgFromBank")?.value,
      $("libOrgToBank")?.value
    );
  });
  $("btnLibOrgSceneGo")?.addEventListener("click", () => {
    void executeSceneOrganize(
      $("libOrgSceneAct")?.value || "swap",
      $("libOrgFromScene")?.value,
      $("libOrgToScene")?.value
    );
  });
  $("btnLibOrgUndo")?.addEventListener("click", () => void executeOrganizerUndo());
  $("btnFullBackup")?.addEventListener("click", () => runFullBackup(null));

  /* Native Presets + Scenes Full Backup with live progress & ZIP */
  function renderLibBackupStatus(st) {
    const box = $("libBackupBox");
    if (!box || !st) return;
    box.classList.remove("hidden");
    const pct = Math.max(0, Math.min(100, Number(st.pct || 0)));
    $("libBackupPct").textContent = `${pct}%`;
    $("libBackupFill").style.width = `${pct}%`;
    $("libBackupLabel").textContent = st.running
      ? `Respaldando ${st.current}/${st.total} · ${st.currentLabel || "..."}`
      : (st.error ? `Error: ${st.error}` : (st.currentLabel || "Respaldo finalizado"));
    $("libBackupSub").textContent = st.running
      ? `Con Escenas (.gpscene) · Detectadas con escenas activas: ${st.scenesFound || 0} · No desconectes la GP-200`
      : (st.done
        ? `Guardado en ${st.directory} (${st.scenesFound || 0} presets con Escenas activas)`
        : (st.cancelled ? "Respaldo parcial guardado en tu biblioteca local" : ""));
    $("btnLibBackupCancel")?.classList.toggle("hidden", !st.running);
    const dl = $("btnLibBackupDownload");
    if (dl) {
      dl.classList.toggle("hidden", !st.hasZip);
      if (st.zipName) {
        state.lastBackupZipName = st.zipName;
        state.lastBackupZipUrl = `/api/backup/presets-scenes/download?name=${encodeURIComponent(st.zipName)}`;
      }
    }
    if ($("btnFullBackupScenes")) $("btnFullBackupScenes").disabled = !!st.running;
  }

  $("btnLibBackupDownload")?.addEventListener("click", async () => {
    const url = state.lastBackupZipUrl || "/api/backup/presets-scenes/download";
    const name = state.lastBackupZipName || "GP200_Backup.zip";
    try {
      await saveUrlWithFolderPicker(url, name, {
        desc: "Respaldo GP-200 (.zip)",
        mime: "application/zip",
        ext: ".zip",
      });
    } catch (err) {
      toast(err.message || "No se pudo guardar el archivo .zip", "error");
    }
  });

  async function pollLibBackupStatus() {
    clearTimeout(state.libBackupTimer);
    try {
      const st = await api("/api/backup/presets-scenes/status", { allowErrorField: true });
      renderLibBackupStatus(st);
      if (st.running) {
        state.libBackupTimer = setTimeout(pollLibBackupStatus, 450);
      } else if (st.done) {
        toast(`Respaldo completo: ${st.total} presets + ${st.scenesFound} con Escenas`, "ok");
        window.refreshLibraryHubs?.();
      } else if (st.error) {
        toast(st.error, "error");
      }
    } catch (_) {
      state.libBackupTimer = setTimeout(pollLibBackupStatus, 1000);
    }
  }

  $("btnFullBackupScenes")?.addEventListener("click", async () => {
    if (!state.device?.connected || state.device?.offlineMode) {
      return toast("Conectá la GP-200 en vivo para respaldar Presets + Escenas.", "error");
    }
    if (!(await window.showConfirmModal({
      title: "Respaldar Presets + Escenas",
      message: "Se respaldarán los 256 presets junto con sus 4 Escenas (.prst + .gpscene + .zip). Tarda ~25 segundos y al terminar vuelve automáticamente a tu preset actual.",
      confirmLabel: "Iniciar respaldo",
      danger: false,
    }))) return;
    try {
      const st = await api("/api/backup/presets-scenes/start", {
        method: "POST",
        body: { start: 0, count: 256, includeScenes: true },
      });
      renderLibBackupStatus(st);
      pollLibBackupStatus();
    } catch (err) {
      toast(err.message, "error");
    }
  });
  $("btnLibBackupCancel")?.addEventListener("click", async () => {
    try {
      const st = await api("/api/backup/presets-scenes/cancel", { method: "POST", body: {} });
      renderLibBackupStatus(st);
    } catch (err) { toast(err.message, "error"); }
  });
  $("btnCheckFwUpdates")?.addEventListener("click", checkFwUpdates);
  $("btnPreFlashBackup")?.addEventListener("click", () => runFullBackup(null));
  $("btnUploadBin").addEventListener("click", async () => {
    const f = $("fwFileInput").files?.[0];
    if (!f) return toast("Elegí un archivo .bin o .zip", "error");
    try {
      const b64 = await fileToBase64(f);
      const res = await api("/api/firmware/upload-bin", {
        method: "POST",
        body: { category: $("fwUploadCat").value, filename: f.name, contentBase64: b64 },
      });
      toast(`Guardado: ${res.name} (SHA-256 verificado)`, "ok");
      await loadLocalFirmware();
    } catch (err) { toast(err.message, "error"); }
  });

  /* Native Linux Firmware Flasher (Auto Mod / Auto Stock / Manual .bin) */
  document.querySelectorAll(".fw-source-card").forEach((card) => {
    card.addEventListener("click", () => {
      if (fwFlasher.lastStatus?.running) return;
      setFwFlashMode(card.dataset.fwsrc || "mod");
    });
  });
  async function handleFwPickedFile(f) {
    if (!f) return;
    try {
      const b64 = await fileToBase64(f);
      if (fwFlasher.mode === "gpforge") {
        $("fwInspectErr")?.classList.add("hidden");
        const res = await api("/api/firmware/gpforge/import", {
          method: "POST",
          body: { filename: f.name, contentBase64: b64 },
        });
        if (res.catalog) fwFlasher.catalog = res.catalog;
        renderFwGpForgeStatus();
        $("fwDropzone")?.classList.add("hidden");
        updateFwFlashButtonState();
        toast(`✓ ${res.saved?.name || f.name} verificado y listo para instalar`, "ok");
        void loadFirmwareList();
        return;
      }
      await inspectFirmwareForFlash({ filename: f.name, contentBase64: b64 });
    } catch (err) {
      if (fwFlasher.mode === "gpforge" && $("fwInspectErr")) {
        $("fwInspectErr").textContent = err.message;
        $("fwInspectErr").classList.remove("hidden");
      }
      toast(err.message, "error");
    }
  }
  $("btnFwGpForgePick")?.addEventListener("click", () => {
    if (!fwFlasher.lastStatus?.running) $("fwFlashFileInput")?.click();
  });
  const fwDz = $("fwDropzone");
  if (fwDz) {
    fwDz.addEventListener("click", (e) => {
      if (e.target.closest("#btnFwChangeFile")) return;
      if (fwFlasher.lastStatus?.running) return;
      $("fwFlashFileInput")?.click();
    });
    fwDz.addEventListener("keydown", (e) => {
      if ((e.key === "Enter" || e.key === " ") && !fwFlasher.lastStatus?.running) {
        e.preventDefault();
        $("fwFlashFileInput")?.click();
      }
    });
    ["dragenter", "dragover"].forEach((ev) => {
      fwDz.addEventListener(ev, (e) => {
        e.preventDefault();
        if (!fwFlasher.lastStatus?.running) fwDz.classList.add("dragover");
      });
    });
    ["dragleave", "drop"].forEach((ev) => {
      fwDz.addEventListener(ev, (e) => {
        e.preventDefault();
        fwDz.classList.remove("dragover");
      });
    });
    fwDz.addEventListener("drop", (e) => {
      if (fwFlasher.lastStatus?.running) return;
      const f = e.dataTransfer?.files?.[0];
      if (f) handleFwPickedFile(f);
    });
  }
  $("btnFwChangeFile")?.addEventListener("click", (e) => {
    e.stopPropagation();
    if (!fwFlasher.lastStatus?.running) $("fwFlashFileInput")?.click();
  });
  $("fwFlashFileInput")?.addEventListener("change", (e) => {
    const f = e.target.files?.[0];
    e.target.value = "";
    if (f) handleFwPickedFile(f);
  });
  $("btnFwBackupQuick")?.addEventListener("click", () => {
    switchTab("library");
    window.openLibrarySubMode?.("backups");
  });
  $("btnFwRefreshUsb")?.addEventListener("click", () => {
    startFwFlasherPoll();
    toast("Escaneando puertos USB-MIDI...", "ok");
  });
  $("btnFwProbeBoot")?.addEventListener("click", async () => {
    const btn = $("btnFwProbeBoot");
    const out = $("fwProbeResult");
    btn.disabled = true;
    if (out) out.textContent = "Consultando bootloader en modo solo lectura (F0 7E 48 01 F7)...";
    try {
      const res = await api("/api/firmware/flasher/probe", { method: "POST", body: {} });
      const id = res.identity;
      if (out) {
        out.innerHTML = `<strong style="color:#34d399;">✓ Bootloader respondió OK (0 bytes escritos)</strong> · Producto: <code>${escHtml(id.product)}</code> · Bootloader: <code>${escHtml(id.version)}</code> · Chunk negociado: <code>${id.chunkBytes} B</code>`;
      }
      toast(`Bootloader OK: ${id.product} (chunk ${id.chunkBytes}B)`, "ok");
    } catch (err) {
      if (out) out.textContent = "Error: " + err.message;
      toast(err.message, "error");
    } finally {
      updateFwFlashButtonState();
    }
  });
  $("btnFwStartFlash")?.addEventListener("click", async () => {
    if (fwFlasher.mode === "manual") {
      if (!fwFlasher.source || !fwFlasher.summary) return toast("Elegí un archivo .bin primero", "error");
      const s = fwFlasher.summary;
      const msg =
        `¿Actualizar tu Valeton GP-200 ahora?\n\n` +
        `• Archivo: ${s.filename}\n` +
        `• Imagen: ${s.detectedLabel}\n` +
        `• Tiempo estimado: ~1 min 45 seg\n\n` +
        `No desconectes la fuente ni el cable USB hasta que reinicie.`;
      if (!(await window.showConfirmModal({
        title: "Confirmar instalación de firmware",
        message: msg,
        confirmLabel: "Instalar firmware",
        danger: true,
      }))) return;
      try {
        $("btnFwStartFlash").disabled = true;
        const st = await api("/api/firmware/flasher/start", { method: "POST", body: fwFlasher.source });
        renderFwFlasherStatus(st);
        startFwFlasherPoll();
        toast("Actualización iniciada · No desconectes la GP-200", "ok");
      } catch (err) {
        toast(err.message, "error");
        updateFwFlashButtonState();
      }
      return;
    }

    const isMod = fwFlasher.mode === "mod";
    const isGpForge = fwFlasher.mode === "gpforge";
    const isGpSnap = fwFlasher.mode === "gpsnap";
    const preserveNams = isMod && !!$("fwPreserveNamsChk")?.checked;
    const label = isMod
      ? (fwFlasher.catalog?.latestMod?.name?.replace(/\.html$/i, "") || "Mod Goaltoday (último)")
      : isGpForge
        ? `GP Forge (${fwFlasher.catalog?.latestGpForge?.filename || "GP200_GPForge.bin"})`
        : isGpSnap
          ? `GP-Snap v${fwFlasher.catalog?.latestGpSnap?.version || "1.0.0"} (Groove Gurus)`
          : `Stock Oficial Valeton (${fwFlasher.catalog?.latestStock?.version || "último"})`;
    const msg =
      `¿Instalar este firmware en tu Valeton GP-200 ahora?\n\n` +
      `• Destino: ${label}\n` +
      (isMod
        ? `• Conservar NAMs instalados: ${preserveNams ? "Sí" : "No"}\n`
        : isGpForge
          ? "• Imagen local verificada (FRMW + MX42 + 72 efectos GPF1)\n• Recordá tener tu backup de presets antes de grabar\n"
          : isGpSnap
            ? "• Parchea localmente Valeton Stock V1.8.2 con GSP1 oficial (doble verificación SHA-256)\n"
            : "• Vuelve al firmware de fábrica oficial de valeton.net\n") +
      `• Tiempo estimado: ~2 minutos\n\n` +
      `No desconectes la fuente ni el cable USB hasta que reinicie.`;
    if (!(await window.showConfirmModal({
      title: "Confirmar actualización automática",
      message: msg,
      confirmLabel: "Actualizar GP-200",
      danger: true,
    }))) return;
    try {
      $("btnFwStartFlash").disabled = true;
      const st = await api("/api/firmware/flasher/auto-update", {
        method: "POST",
        body: { target: fwFlasher.mode, preserveNams },
      });
      renderFwFlasherStatus(st);
      startFwFlasherPoll();
      toast(`Actualización automática iniciada (${label})`, "ok");
    } catch (err) {
      toast(err.message, "error");
      updateFwFlashButtonState();
    }
  });
  $("btnFwCancelFlash")?.addEventListener("click", async () => {
    if (!(await window.showConfirmModal({
      title: "Detener actualización",
      message: "¿Detener la actualización de firmware ahora?",
      confirmLabel: "Detener",
      danger: true,
    }))) return;
    try {
      const st = await api("/api/firmware/flasher/cancel", { method: "POST", body: {}, allowErrorField: true });
      renderFwFlasherStatus(st);
    } catch (err) { toast(err.message, "error"); }
  });
  $("btnFwReconnectEditor")?.addEventListener("click", async () => {
    switchTab("editor");
    await connectAndSync();
  });
}

applyPrefs(false);
setAutoSync(localStorage.getItem("gp200_autosync_v2") !== "0");
wireEvents();
renderAppearanceStudio();

window.GP200PC = {
  getState: () => state,
  api,
  toast,
  switchTab,
  markDirty: (v) => markLivePresetDirty(v),
  selectPreset: (slot) => (typeof state._selectPresetFast === "function" ? state._selectPresetFast(slot) : Promise.resolve()),
  selectScene: async (sceneKey) => {
    const idxMap = { base: -1, A: 0, B: 1, C: 2, D: 3 };
    const idx = idxMap[String(sceneKey)] ?? -1;
    try {
      const body = idx < 0 ? { action: "base" } : { action: "recall", scene: idx };
      const updated = await api("/api/scenes/action", { method: "POST", body });
      state.device = updated;
      renderAll();
    } catch (_) {}
  },
  slotCode: (slot) => {
    const s = Math.max(0, Math.min(255, Number(slot) || 0));
    const bank = Math.floor(s / 4) + 1;
    const ch = ["A", "B", "C", "D"][s % 4];
    return `${String(bank).padStart(2, "0")}${ch}`;
  },
};

// PC UI Zoom / Scale controls (75% - 130% — Native WebKit2GTK + Chromium/Edge + Firefox)
function setPcUiScale(nextScale, showBadge = false) {
  const clamped = Math.max(75, Math.min(130, Math.round(Number(nextScale))));
  state.prefs.uiScale = clamped;
  applyPrefs(false);
  if (showBadge && !window.__LIVE_STUDIO_NATIVE__) toast(`Zoom UI: ${clamped}%`);
}
window.setPcUiScale = setPcUiScale;

/* Native Desktop Frameless Window Controls (Windows WebView2 pywebview.api) */
let _nativeWinControlsWired = false;
window.initNativeWindowControls = function initNativeWindowControls() {
  if (_nativeWinControlsWired) return;
  _nativeWinControlsWired = true;
  const apiCall = (fn) => {
    try {
      const p = window.pywebview?.api?.[fn]?.();
      if (p && typeof p.catch === "function") p.catch(() => {});
      return p;
    } catch (_) {}
    return null;
  };
  const syncMaxIcon = (isMax) => {
    const b = document.getElementById("btnWinMax");
    if (!b) return;
    b.title = isMax ? "Restaurar" : "Maximizar";
    b.innerHTML = isMax
      ? `<svg viewBox="0 0 12 12"><rect x="3.4" y="1.8" width="6.8" height="6.8" rx="0.9"/><rect x="1.8" y="3.4" width="6.8" height="6.8" rx="0.9" fill="var(--bg, #0b0e14)"/></svg>`
      : `<svg viewBox="0 0 12 12"><rect x="2.2" y="2.2" width="7.6" height="7.6" rx="1"/></svg>`;
  };
  document.getElementById("btnWinMin")?.addEventListener("click", () => apiCall("minimize"));
  document.getElementById("btnWinMax")?.addEventListener("click", async () => {
    const res = await apiCall("toggle_maximize");
    if (typeof res === "boolean") syncMaxIcon(res);
  });
  document.getElementById("btnWinClose")?.addEventListener("click", () => apiCall("close"));
  document.querySelector("header.topbar")?.addEventListener("dblclick", async (ev) => {
    if (!document.body.classList.contains("native-frameless")) return;
    if (ev.target.closest("button, a, input, select, .top-actions, .tabs")) return;
    const res = await apiCall("toggle_maximize");
    if (typeof res === "boolean") syncMaxIcon(res);
  });
  // Suppress raw browser context menu on native desktop outside editable fields
  document.addEventListener("contextmenu", (ev) => {
    if (!window.__LIVE_STUDIO_NATIVE__) return;
    if (ev.target.closest("input, textarea, [contenteditable='true'], .lib-item")) return;
    ev.preventDefault();
  });
};
if (document.readyState === "loading") {
  document.addEventListener("DOMContentLoaded", () => window.initNativeWindowControls());
} else {
  window.initNativeWindowControls();
}

const _uiScaleSlider = $("uiScaleSlider");
if (_uiScaleSlider) {
  const startZoomPreview = () => $("appearanceModal")?.classList.add("zoom-previewing");
  const endZoomPreview = () => $("appearanceModal")?.classList.remove("zoom-previewing");
  _uiScaleSlider.addEventListener("pointerdown", startZoomPreview);
  _uiScaleSlider.addEventListener("mousedown", startZoomPreview);
  _uiScaleSlider.addEventListener("touchstart", startZoomPreview, { passive: true });
  window.addEventListener("pointerup", endZoomPreview);
  window.addEventListener("pointercancel", endZoomPreview);
  window.addEventListener("mouseup", endZoomPreview);
  window.addEventListener("touchend", endZoomPreview);
  window.addEventListener("blur", endZoomPreview);
  _uiScaleSlider.addEventListener("input", (e) => setPcUiScale(e.target.value, false));
  _uiScaleSlider.addEventListener("change", (e) => { setPcUiScale(e.target.value, false); endZoomPreview(); });
}
$("btnUiScaleDown")?.addEventListener("click", () => setPcUiScale((state.prefs.uiScale || 100) - 5, false));
$("btnUiScaleUp")?.addEventListener("click", () => setPcUiScale((state.prefs.uiScale || 100) + 5, false));
$("btnUiScaleReset")?.addEventListener("click", () => setPcUiScale(100, false));
window.addEventListener("keydown", (e) => {
  if (!(e.ctrlKey || e.metaKey) || e.altKey) return;
  const k = e.key || "";
  const c = e.code || "";
  if (k === "+" || k === "=" || c === "NumpadAdd" || c === "Equal") {
    e.preventDefault();
    setPcUiScale((state.prefs.uiScale || 100) + 5, true);
  } else if (k === "-" || k === "_" || c === "NumpadSubtract" || c === "Minus") {
    e.preventDefault();
    setPcUiScale((state.prefs.uiScale || 100) - 5, true);
  } else if (k === "0" || c === "Digit0" || c === "Numpad0") {
    e.preventDefault();
    setPcUiScale(100, true);
  }
}, true);
window.addEventListener("wheel", (e) => {
  if (!e.ctrlKey) return;
  e.preventDefault();
  setPcUiScale((state.prefs.uiScale || 100) + (e.deltaY < 0 ? 5 : -5), false);
}, { passive: false });

connectAndSync().then(() => loadRemoteStatus().catch(() => {}));

/* ==================== UNIFIED SHARE & MULTI-SELECT CENTER (PC · HYBRID CONTEXTUAL) ==================== */
(function initPcShareCenter() {
  const modal = $("pcShareModal");
  if (!modal) return;
  const sh = { scope: "universal", mode: "quick", items: [], selected: new Set(), busy: false };
  const SCOPE_CFG = {
    universal: { title: "Centro de Compartir", sub: "Compartí el sonido actual o armá un paquete seleccionando varios elementos.", tabs: ["quick", "presets", "banks", "offline", "captures", "irs"], def: "quick" },
    library:   { title: "Compartir desde Librería", sub: "Tildá los presets o bancos de tu GP-200 (con opción de incluir sus escenas).", tabs: ["presets", "banks"], def: "presets" },
    offline:   { title: "Compartir Presets Offline", sub: "Seleccioná uno o varios presets offline para exportar juntos.", tabs: ["offline"], def: "offline" },
    captures:  { title: "Compartir Capturas (NAM & SnapTone)", sub: "Elegí slots NAM de tu GP-200 o archivos locales .nam y .clo.", tabs: ["captures"], def: "captures" },
    irs:       { title: "Compartir Cabinas User IR (.wav)", sub: "Elegí uno o varios impulsos .wav de tu biblioteca local.", tabs: ["irs"], def: "irs" },
  };
  const CHK_SVG = `<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 6 9 17 4 12"/></svg>`;

  function b64ToBlob(b64, mime) {
    const bin = atob(b64);
    const bytes = new Uint8Array(bin.length);
    for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
    return new Blob([bytes], { type: mime || "application/octet-stream" });
  }

  function triggerBlobDownload(filename, mime, b64) {
    const blob = b64ToBlob(b64, mime);
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 4000);
  }

  async function runShareBundle(body, label = "Preparando archivo...") {
    if (sh.busy) return;
    sh.busy = true;
    const runBtn = $("pcShareRunBtn");
    if (runBtn) { runBtn.disabled = true; runBtn.textContent = label; }
    toast(label, "ok");
    try {
      const res = await api("/api/share/bundle", { method: "POST", body, timeout: 90000 });
      if (!res?.base64 || !res?.filename) throw new Error("Respuesta inválida al preparar el archivo.");
      triggerBlobDownload(res.filename, res.mime, res.base64);
      toast(`✓ Listo: ${res.filename} (${res.count || 1})`, "ok");
      modal.classList.add("hidden");
    } catch (err) {
      toast(err.message || "No se pudo compartir", "error");
    } finally {
      sh.busy = false;
      updateShareFooter();
    }
  }

  function updateShareFooter() {
    const n = sh.selected.size;
    if ($("pcShareCountLbl")) $("pcShareCountLbl").textContent = `${n} seleccionado${n === 1 ? "" : "s"}`;
    const btn = $("pcShareRunBtn");
    if (btn) {
      btn.disabled = sh.busy || n === 0;
      btn.textContent = n > 0 ? `Exportar / Compartir (${n})` : "Seleccioná al menos 1 elemento";
    }
  }

  function renderShareList() {
    const list = $("pcShareList");
    if (!list) return;
    const q = ($("pcShareSearch")?.value || "").trim().toLowerCase();
    const visible = sh.items.filter((it) => !q || it.search.includes(q));
    if (!visible.length) {
      list.innerHTML = `<div class="hint" style="grid-column:1/-1;padding:24px 12px;text-align:center;">No hay elementos disponibles para compartir en esta carpeta.</div>`;
      updateShareFooter();
      return;
    }
    const frag = document.createDocumentFragment();
    visible.forEach((it) => {
      const lbl = document.createElement("label");
      const checked = sh.selected.has(it.key);
      lbl.className = "pc-sh-item" + (checked ? " selected" : "");
      lbl.innerHTML = `<input type="checkbox" ${checked ? "checked" : ""}><span class="pc-sh-chk">${CHK_SVG}</span>${it.tag ? `<span class="pc-sh-tag">${escHtml(it.tag)}</span>` : ""}<div class="pc-sh-meta"><div class="pc-sh-title">${escHtml(it.title)}</div>${it.sub ? `<div class="pc-sh-sub">${escHtml(it.sub)}</div>` : ""}</div>`;
      lbl.querySelector("input").addEventListener("change", (e) => {
        if (e.target.checked) sh.selected.add(it.key);
        else sh.selected.delete(it.key);
        lbl.classList.toggle("selected", e.target.checked);
        updateShareFooter();
      });
      frag.appendChild(lbl);
    });
    list.replaceChildren(frag);
    updateShareFooter();
  }

  async function setShareMode(mode) {
    sh.mode = mode;
    sh.selected.clear();
    sh.items = [];
    if ($("pcShareSearch")) $("pcShareSearch").value = "";
    document.querySelectorAll("#pcShareTabs .pc-sh-tab").forEach((b) => {
      b.classList.toggle("active", b.dataset.shmode === mode);
    });
    const isQuick = mode === "quick";
    $("pcShareQuickPane")?.classList.toggle("hidden", !isQuick);
    $("pcShareMultiPane")?.classList.toggle("hidden", isQuick);
    if (isQuick) {
      const p = state.device?.preset;
      const pos = p ? slotLabel(Number(p.index || 0)) : "01-A";
      const bankNum = p ? Math.floor(Number(p.index || 0) / 4) + 1 : 1;
      if ($("pcShQuickPrstSub")) $("pcShQuickPrstSub").textContent = p ? `${pos} · ${p.name || "Preset"}` : "Archivo .prst individual";
      if ($("pcShQuickBankSub")) $("pcShQuickBankSub").textContent = `Banco ${String(bankNum).padStart(2, "0")} (${String(bankNum).padStart(2, "0")}-A a ${String(bankNum).padStart(2, "0")}-D + escenas)`;
      return;
    }

    const optsRow = $("pcShareOptsRow");
    const noteEl = $("pcShareHintNote");
    const showIncScenes = mode === "presets" || mode === "banks";
    if (optsRow) optsRow.classList.toggle("hidden", !showIncScenes && mode !== "irs");
    if ($("pcShareIncScenes")?.parentElement) $("pcShareIncScenes").parentElement.style.display = showIncScenes ? "inline-flex" : "none";
    if (noteEl) noteEl.textContent = mode === "irs" ? "Se comparten desde tu carpeta ir-library (.wav)." : "";
    $("pcShareList").innerHTML = `<div class="hint" style="grid-column:1/-1;padding:24px;text-align:center;">Cargando...</div>`;

    try {
      let names = state.device?.presetNames || {};
      if (!Object.keys(names).length) {
        const vs = await api("/api/vault/status", { timeout: 6000 }).catch(() => null);
        if (vs?.names) names = vs.names;
      }
      if (mode === "presets" || mode === "scenes") {
        for (let s = 0; s < 256; s++) {
          const pos = slotLabel(s);
          const nm = names[String(s)] || `Preset ${String(s + 1).padStart(3, "0")}`;
          sh.items.push({ key: `slot:${s}`, slot: s, tag: pos, title: nm, sub: `Banco ${String(Math.floor(s / 4) + 1).padStart(2, "0")}`, search: `${pos} ${nm} banco ${Math.floor(s / 4) + 1}`.toLowerCase() });
        }
        sh.selected.add(`slot:${Number(state.device?.preset?.index ?? 0)}`);
      } else if (mode === "banks") {
        for (let b = 0; b < 64; b++) {
          const bTag = `B${String(b + 1).padStart(2, "0")}`;
          const preview = [0, 1, 2, 3].map((k) => names[String(b * 4 + k)] || `${String(b + 1).padStart(2, "0")}-${"ABCD"[k]}`).join(" · ");
          sh.items.push({ key: `bank:${b}`, bank: b, tag: bTag, title: `Banco ${String(b + 1).padStart(2, "0")}`, sub: preview, search: `banco ${b + 1} ${bTag} ${preview}`.toLowerCase() });
        }
        sh.selected.add(`bank:${Math.floor(Number(state.device?.preset?.index ?? 0) / 4)}`);
      } else if (mode === "offline") {
        const res = await api("/api/offline/list", { timeout: 8000 });
        (res.presets || []).forEach((pr) => {
          sh.items.push({ key: `off:${pr.filename}`, filename: pr.filename, tag: "PRST", title: pr.name || pr.filename, sub: pr.filename, search: `${pr.name || ""} ${pr.filename}`.toLowerCase() });
        });
      } else if (mode === "captures") {
        const [devNams, libNams, libSnap, vaultSt] = await Promise.all([
          api("/api/nam/slots", { timeout: 6000 }).catch(() => ({ slots: [] })),
          api("/api/nam/library?compatible=0", { timeout: 8000 }).catch(() => ({ files: [] })),
          api("/api/snaptone/library", { timeout: 8000 }).catch(() => ({ files: [] })),
          api("/api/vault/status", { timeout: 6000 }).catch(() => ({ nams: [] })),
        ]);
        const devSlots = Array.isArray(devNams) ? devNams : (devNams.slots || []);
        const seenNamSlots = new Set();
        devSlots.filter((s) => s.used && s.name).forEach((s) => {
          const idx = Number(s.index ?? s.slot ?? 0);
          seenNamSlots.add(idx);
          sh.items.push({ key: `namslot:${idx}`, namSlot: idx, tag: `N${String(idx + 1).padStart(2, "0")}`, title: s.name, sub: "En tu GP-200 (.bin)", search: `nam ${idx + 1} ${s.name} gp200`.toLowerCase() });
        });
        (vaultSt?.nams || []).forEach((s) => {
          const idx = Number(s.slot ?? 0);
          if (seenNamSlots.has(idx)) return;
          seenNamSlots.add(idx);
          sh.items.push({ key: `namslot:${idx}`, namSlot: idx, tag: `N${String(idx + 1).padStart(2, "0")}`, title: s.name, sub: "Guardado en tu Bóveda (.bin)", search: `nam ${idx + 1} ${s.name} boveda`.toLowerCase() });
        });
        (libNams.files || []).forEach((f) => {
          sh.items.push({ key: `namfile:${f.filename}`, namFile: f.filename, tag: "NAM", title: f.suggestedName || f.filename, sub: f.filename, search: `${f.filename} ${f.suggestedName || ""} nam`.toLowerCase() });
        });
        (libSnap.files || []).forEach((f) => {
          sh.items.push({ key: `stfile:${f.filename}`, stFile: f.filename, tag: "CLO", title: f.suggestedName || f.filename, sub: `SnapTone · ${f.filename}`, search: `${f.filename} ${f.suggestedName || ""} snaptone clo`.toLowerCase() });
        });
      } else if (mode === "irs") {
        const libIr = await api("/api/ir/library", { timeout: 8000 }).catch(() => ({ files: [] }));
        (libIr.files || []).forEach((f) => {
          sh.items.push({ key: `irfile:${f.filename}`, irFile: f.filename, tag: "WAV", title: f.suggestedName || f.filename, sub: `${Math.max(1, Math.round((f.size || 0) / 1024))} KB · ${f.filename}`, search: `${f.filename} ${f.suggestedName || ""} ir wav`.toLowerCase() });
        });
      }
    } catch (err) {
      toast(err.message || "Error cargando lista", "error");
    }
    renderShareList();
  }

  function openPcShareModal(scope = "universal") {
    const cfg = SCOPE_CFG[scope] || SCOPE_CFG.universal;
    sh.scope = scope;
    if ($("pcShareTitle")) $("pcShareTitle").textContent = cfg.title;
    if ($("pcShareSub")) $("pcShareSub").textContent = cfg.sub;
    const tabsWrap = $("pcShareTabs");
    const allowed = new Set(cfg.tabs);
    document.querySelectorAll("#pcShareTabs .pc-sh-tab").forEach((b) => {
      b.style.display = allowed.has(b.dataset.shmode) ? "" : "none";
    });
    if (tabsWrap) tabsWrap.classList.toggle("hidden", cfg.tabs.length <= 1);
    modal.classList.remove("hidden");
    void setShareMode(cfg.def);
  }

  $("btnEditorShareMenu")?.addEventListener("click", () => openPcShareModal("universal"));
  $("btnLibShareMulti")?.addEventListener("click", () => openPcShareModal("library"));
  $("btnPcVaultShare")?.addEventListener("click", () => openPcShareModal("universal"));
  $("btnOfflineShareMulti")?.addEventListener("click", () => openPcShareModal("offline"));
  $("btnNamShareMulti")?.addEventListener("click", () => openPcShareModal("captures"));
  $("btnIrShareMulti")?.addEventListener("click", () => openPcShareModal("irs"));

  // Persistent Offline GP-200 Vault UI (PC)
  let _pcVaultCache = null;
  function renderPcVaultGrid() {
    const grid = $("pcVaultGrid");
    if (!grid) return;
    const v = _pcVaultCache;
    if (!v || !Array.isArray(v.presets) || !v.presets.length) {
      grid.innerHTML = `<div class="hint" style="grid-column:1/-1;padding:12px 4px;">Todavía no sincronizaste tu GP-200. Conectala una vez y tocá <strong>Sincronizar mi GP-200</strong> para guardar tus presets, escenas y NAMs en esta PC y poder editarlos o compartirlos sin pedalera.</div>`;
      return;
    }
    const q = ($("pcVaultSearch")?.value || "").trim().toLowerCase();
    const list = v.presets.filter((p) => !q || `${p.position} ${p.name}`.toLowerCase().includes(q));
    const frag = document.createDocumentFragment();
    list.slice(0, 128).forEach((p) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "pc-vault-slot";
      btn.innerHTML = `<span class="pc-sh-tag">${escHtml(p.position)}</span><div class="pc-sh-meta"><div class="pc-sh-title">${escHtml(p.name)}</div><div class="pc-sh-sub">${p.hasScene ? "Con Escenas · Clic para editar offline" : "Clic para editar offline"}</div></div>`;
      btn.addEventListener("click", async () => {
        try {
          state.device = await api("/api/vault/open-preset", { method: "POST", body: { slot: p.slot } });
          renderAll();
          switchTab("editor");
          toast(`Editando ${p.position} · ${p.name} en Modo Offline`, "ok");
        } catch (err) { toast(err.message, "error"); }
      });
      frag.appendChild(btn);
    });
    grid.replaceChildren(frag);
  }
  let _pcSlotVaultTab = "ir";
  let _pcSlotLinkPending = null;
  function renderPcSlotVault() {
    const grid = $("pcSlotVaultGrid");
    const v = _pcVaultCache;
    if (!grid || !v) return;
    const sumEl = $("pcVaultSlotSummary");
    if (sumEl) {
      sumEl.textContent = `IR ${v.irSlotCount || 0}/20 · SnapTone ${v.snaptoneSlotCount || 0}/10 · NAM ${v.namCount || 0}/32 · Globales ${v.hasGlobals ? "✓" : "—"}`;
    }
    document.querySelectorAll("#pcSlotVaultTabs button[data-svtab]").forEach((b) => {
      const active = b.dataset.svtab === _pcSlotVaultTab;
      b.classList.toggle("btn-primary", active);
      b.classList.toggle("btn-ghost", !active);
    });
    const list = _pcSlotVaultTab === "ir"
      ? (v.irSlots || [])
      : (_pcSlotVaultTab === "snaptone" ? (v.snaptoneSlots || []) : (v.namSlots || []));
    const frag = document.createDocumentFragment();
    list.forEach((item) => {
      const card = document.createElement("div");
      card.style.cssText = "display:flex;align-items:center;justify-content:space-between;gap:8px;padding:8px 10px;border-radius:11px;border:1px solid var(--border,rgba(255,255,255,0.1));background:var(--surface-2,rgba(255,255,255,0.03));";
      const badgeHtml = item.verified
        ? `<span class="badge" style="background:rgba(16,185,129,0.18);color:#34d399;border-color:rgba(16,185,129,0.4);">✓ Verificado</span>`
        : (item.archived
          ? `<span class="badge" style="background:rgba(217,144,68,0.16);color:#f0b26b;border-color:rgba(217,144,68,0.35);">En Bóveda</span>`
          : `<span class="hint" style="font-size:11px;">Sin archivo</span>`);
      const titleTxt = item.archived ? (item.name || item.filename || item.label) : (item.hwUsed && item.hwName ? item.hwName : "Vacío");
      const subTxt = item.archived && item.hwUsed && item.hwName && item.hwName !== item.name
        ? `GP-200: ${item.hwName}`
        : (item.archived ? (item.filename || "Guardado en Bóveda") : (item.hwUsed ? "En GP-200 · sin respaldo local" : "Slot vacío"));
      card.innerHTML = `
        <div style="min-width:0;flex:1;">
          <div style="display:flex;align-items:center;gap:6px;flex-wrap:wrap;">
            <strong style="font-size:11px;font-family:ui-monospace,monospace;opacity:.85;">${escHtml(item.label)}</strong>
            ${badgeHtml}
          </div>
          <div style="font-size:12.5px;font-weight:700;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;margin-top:2px;">${escHtml(titleTxt)}</div>
          <div class="hint" style="font-size:11px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">${escHtml(subTxt)}</div>
        </div>
        <div style="display:flex;gap:4px;flex-shrink:0;">
          <button type="button" class="btn btn-ghost btn-sm sv-link" style="padding:4px 8px;font-size:11px;" title="Vincular archivo local a este slot">Vincular</button>
          ${item.archived ? `<button type="button" class="btn btn-primary btn-sm sv-up" style="padding:4px 8px;font-size:11px;" title="Subir este archivo al slot de la GP-200">Subir</button><button type="button" class="btn btn-ghost btn-sm sv-del" style="padding:4px 7px;font-size:11px;" title="Quitar de la Bóveda">✕</button>` : ""}
        </div>
      `;
      card.querySelector(".sv-link")?.addEventListener("click", () => {
        _pcSlotLinkPending = { kind: _pcSlotVaultTab, slot: item.slot, label: item.label };
        const inp = $("pcSlotLinkInput");
        if (!inp) return;
        inp.value = "";
        inp.accept = _pcSlotVaultTab === "ir" ? ".wav,audio/wav" : (_pcSlotVaultTab === "snaptone" ? ".clo,.snt,.snaptone" : ".nam,.json,.bin");
        inp.click();
      });
      card.querySelector(".sv-up")?.addEventListener("click", async () => {
        try {
          const ep = _pcSlotVaultTab === "ir" ? "/api/vault/restore-ir" : (_pcSlotVaultTab === "snaptone" ? "/api/vault/restore-snaptone" : "/api/vault/restore-nam");
          toast(`Subiendo ${item.label} a tu GP-200...`);
          await api(ep, { method: "POST", body: { slot: item.slot }, timeout: 45000 });
          toast(`✓ ${item.label} restaurado en tu GP-200`, "ok");
          await loadPcVaultStatus();
        } catch (err) { toast(err.message, "error"); }
      });
      card.querySelector(".sv-del")?.addEventListener("click", async () => {
        try {
          const ep = _pcSlotVaultTab === "ir" ? "/api/vault/unlink-ir" : (_pcSlotVaultTab === "snaptone" ? "/api/vault/unlink-snaptone" : "/api/vault/unlink-nam");
          await api(ep, { method: "POST", body: { slot: item.slot } });
          toast(`${item.label} quitado de la Bóveda`, "ok");
          await loadPcVaultStatus();
        } catch (err) { toast(err.message, "error"); }
      });
      frag.appendChild(card);
    });
    grid.replaceChildren(frag);
  }
  document.querySelectorAll("#pcSlotVaultTabs button[data-svtab]").forEach((b) => {
    b.addEventListener("click", () => { _pcSlotVaultTab = b.dataset.svtab; renderPcSlotVault(); });
  });
  $("pcSlotLinkInput")?.addEventListener("change", async (e) => {
    const f = e.target.files?.[0];
    const p = _pcSlotLinkPending;
    if (!f || !p) return;
    try {
      const b64 = await new Promise((res, rej) => {
        const r = new FileReader();
        r.onload = () => res(String(r.result || "").split(",")[1] || "");
        r.onerror = () => rej(new Error("No se pudo leer el archivo"));
        r.readAsDataURL(f);
      });
      const ep = p.kind === "ir" ? "/api/vault/link-ir" : (p.kind === "snaptone" ? "/api/vault/link-snaptone" : "/api/vault/link-nam");
      const out = await api(ep, { method: "POST", body: { slot: p.slot, name: f.name.replace(/\.[^.]+$/, ""), filename: f.name, contentBase64: b64 }, timeout: 30000 });
      if (out?.vault) _pcVaultCache = out.vault;
      renderPcSlotVault();
      if (p.kind === "ir" && out?.verified) {
        toast(`✓ ${p.label} vinculado y verificado con la GP-200`, "ok");
      } else {
        toast(`✓ ${p.label} archivado en la Bóveda`, "ok");
      }
    } catch (err) { toast(err.message, "error"); }
  });
  $("btnPcSnapGlobals")?.addEventListener("click", async () => {
    try {
      const out = await api("/api/vault/snapshot-globals", { method: "POST", body: {} });
      if (out?.vault) _pcVaultCache = out.vault;
      renderPcSlotVault();
      toast("✓ Ajustes Globales, EQ y Footswitches guardados en la Bóveda", "ok");
    } catch (err) { toast(err.message, "error"); }
  });
  $("btnPcRigExport")?.addEventListener("click", () => {
    const a = document.createElement("a");
    a.href = "/api/vault/rig-export";
    a.download = "";
    document.body.appendChild(a);
    a.click();
    a.remove();
    toast("Exportando Rig Completo (.zip)...", "ok");
  });
  $("btnPcRigImport")?.addEventListener("click", () => {
    const inp = $("pcRigImportInput");
    if (inp) { inp.value = ""; inp.click(); }
  });
  $("pcRigImportInput")?.addEventListener("change", async (e) => {
    const f = e.target.files?.[0];
    if (!f) return;
    try {
      toast("Importando Rig Completo a la Bóveda...");
      const b64 = await new Promise((res, rej) => {
        const r = new FileReader();
        r.onload = () => res(String(r.result || "").split(",")[1] || "");
        r.onerror = () => rej(new Error("No se pudo leer el archivo"));
        r.readAsDataURL(f);
      });
      const out = await api("/api/vault/rig-import", { method: "POST", body: { filename: f.name, contentBase64: b64 }, timeout: 60000 });
      if (out?.vault) _pcVaultCache = out.vault;
      await loadPcVaultStatus();
      const c = out?.imported || {};
      toast(`✓ Rig importado: ${c.presets || 0} presets · ${c.irSlots || 0} IR · ${c.snaptoneSlots || 0} SnapTone · ${c.nams || 0} NAM`, "ok");
    } catch (err) { toast(err.message, "error"); }
  });
  $("btnPcRigRestoreToggle")?.addEventListener("click", () => $("pcRigRestorePanel")?.classList.toggle("hidden"));
  $("btnPcRigRestoreClose")?.addEventListener("click", () => $("pcRigRestorePanel")?.classList.add("hidden"));
  $("btnPcRigRestoreCancel")?.addEventListener("click", async () => {
    await api("/api/vault/rig-restore/cancel", { method: "POST", body: {} }).catch(() => {});
  });
  $("btnPcRigRestoreStart")?.addEventListener("click", async () => {
    const body = {
      globals: !!$("pcRigChkGlobals")?.checked,
      irs: !!$("pcRigChkIrs")?.checked,
      snaptones: !!$("pcRigChkSnaptones")?.checked,
      nams: !!$("pcRigChkNams")?.checked,
      presets: !!$("pcRigChkPresets")?.checked,
      scenes: !!$("pcRigChkPresets")?.checked,
    };
    if (!(await window.showConfirmModal({
      title: "Restaurar Rig en la GP-200",
      message: "¿Restaurar las secciones seleccionadas desde la Bóveda en tu GP-200? Esto sobrescribirá esos slots en la pedalera.",
      confirmLabel: "Iniciar restauración",
      danger: true,
    }))) return;
    const startBtn = $("btnPcRigRestoreStart");
    const cancelBtn = $("btnPcRigRestoreCancel");
    const wrap = $("pcRigRestoreProgWrap");
    const fill = $("pcRigRestoreFill");
    const txt = $("pcRigRestoreText");
    if (startBtn) startBtn.disabled = true;
    cancelBtn?.classList.remove("hidden");
    wrap?.classList.remove("hidden");
    try {
      await api("/api/vault/rig-restore/start", { method: "POST", body });
      while (true) {
        await new Promise((r) => setTimeout(r, 450));
        const st = await api("/api/vault/rig-restore/status");
        if (fill) fill.style.width = `${Math.max(4, st.pct || 0)}%`;
        if (txt) txt.textContent = st.detail ? `${st.stage} · ${st.detail}` : (st.stage || "Restaurando...");
        if (!st.running) {
          if (st.error) toast(st.error, "error");
          else if (st.cancelled) toast("Restauración cancelada", "ok");
          else toast(st.stage || "✓ Restauración del Rig completada", "ok");
          break;
        }
      }
    } catch (err) {
      toast(err.message, "error");
    } finally {
      if (startBtn) startBtn.disabled = false;
      cancelBtn?.classList.add("hidden");
    }
  });
  async function loadPcVaultStatus() {
    try {
      const v = await api("/api/vault/status", { timeout: 6000 });
      _pcVaultCache = v;
      if ($("pcVaultCountBadge")) $("pcVaultCountBadge").textContent = `${v.presetCount || 0} presets · ${v.namCount || 0} NAM · ${v.irSlotCount || 0} IR`;
      if ($("tabVaultCount")) $("tabVaultCount").textContent = String(v.presetCount || 0);
      if ($("pcVaultSub") && v.syncedAt) {
        const dt = v.syncedAt === "demo" ? "Modo Demo" : new Date(v.syncedAt).toLocaleString();
        $("pcVaultSub").textContent = `Última copia: ${dt} · ${v.scenesCount || 0} presets con escenas · Disponible aunque la GP-200 esté desenchufada.`;
      }
      renderPcSlotVault();
      renderPcVaultGrid();
    } catch (_) {}
  }
  $("pcVaultSearch")?.addEventListener("input", renderPcVaultGrid);
  let _pcVaultCancel = false;
  $("btnPcVaultCancel")?.addEventListener("click", () => {
    _pcVaultCancel = true;
    const pt = $("pcVaultProgText");
    if (pt) pt.textContent = "Cancelando al terminar el bloque actual...";
  });
  $("btnPcVaultSync")?.addEventListener("click", async () => {
    const btn = $("btnPcVaultSync");
    const cBtn = $("btnPcVaultCancel");
    const pWrap = $("pcVaultProgWrap");
    const pFill = $("pcVaultProgFill");
    const pText = $("pcVaultProgText");
    _pcVaultCancel = false;
    if (btn) { btn.disabled = true; btn.textContent = "Sincronizando..."; }
    cBtn?.classList.remove("hidden");
    pWrap?.classList.remove("hidden");
    const CHUNK = 32;
    const TOTAL = 256;
    let syncedPresets = 0;
    try {
      for (let start = 0; start < TOTAL; start += CHUNK) {
        if (_pcVaultCancel) break;
        const count = Math.min(CHUNK, TOTAL - start);
        const isLast = (start + count) >= TOTAL;
        const pct = Math.round((start / TOTAL) * 100);
        if (pFill) pFill.style.width = `${Math.max(4, pct)}%`;
        if (pText) pText.textContent = isLast
          ? `Leyendo presets ${start + 1}–${start + count} de ${TOTAL} + capturas NAM...`
          : `Leyendo presets ${start + 1}–${start + count} de ${TOTAL} (con escenas)...`;
        await api("/api/vault/sync", {
          method: "POST",
          body: { start, count, includeScenes: true, includeNams: isLast },
          timeout: 90000,
        });
        syncedPresets = start + count;
        if (pFill) pFill.style.width = `${Math.round((syncedPresets / TOTAL) * 100)}%`;
        await loadPcVaultStatus();
      }
      if (_pcVaultCancel) {
        toast(`Sincronización detenida (${syncedPresets}/${TOTAL} presets guardados en Bóveda)`, "ok");
      } else {
        if (pFill) pFill.style.width = "100%";
        if (pText) pText.textContent = "✓ Sincronización completa (256 presets + escenas + NAMs)";
        toast("✓ Tu GP-200 quedó guardada en Guardados", "ok");
        window.refreshSavedPresetsUnified?.();
      }
    } catch (err) {
      toast(err.message || "Error sincronizando Bóveda", "error");
    } finally {
      if (btn) { btn.disabled = false; btn.textContent = "↻ Sincronizar mi GP-200"; }
      cBtn?.classList.add("hidden");
      setTimeout(() => pWrap?.classList.add("hidden"), 1800);
    }
  });
  setTimeout(() => void loadPcVaultStatus(), 1100);

  // === Google Drive Personal Rig Sync (PC · Shared Live Stage Firebase Auth + Optional Custom PKCE) ===
  const LS_FIREBASE_GDRIVE_CFG = {
    apiKey: "AIzaSyClxUvVyktkhBuCeDxZ2fWxZW80Yv9jSZ8",
    authDomain: "live-stage-e29de.firebaseapp.com",
    projectId: "live-stage-e29de",
    storageBucket: "live-stage-e29de.firebasestorage.app",
    messagingSenderId: "715680114318",
    appId: "1:715680114318:web:99ea9e943a7322f2c34bdf",
  };
  let _pcGdriveSt = null;
  function _loadScriptOnce(src) {
    return new Promise((res, rej) => {
      if (document.querySelector(`script[src="${src}"]`)) return res();
      const s = document.createElement("script");
      s.src = src;
      s.onload = () => res();
      s.onerror = () => rej(new Error("Sin conexión para cargar Google Sign-In."));
      document.head.appendChild(s);
    });
  }
  async function _signInGdriveViaFirebase() {
    await _loadScriptOnce("https://www.gstatic.com/firebasejs/10.12.5/firebase-app-compat.js");
    await _loadScriptOnce("https://www.gstatic.com/firebasejs/10.12.5/firebase-auth-compat.js");
    if (!window.firebase.apps.length) window.firebase.initializeApp(LS_FIREBASE_GDRIVE_CFG);
    const auth = window.firebase.auth();
    const provider = new window.firebase.auth.GoogleAuthProvider();
    provider.addScope("https://www.googleapis.com/auth/drive.file");
    provider.setCustomParameters({ prompt: "select_account" });
    const res = await auth.signInWithPopup(provider);
    const accessToken = res?.credential?.accessToken || "";
    if (!accessToken) throw new Error("Google no devolvió permiso de Google Drive (drive.file).");
    const u = res.user || {};
    const st = await api("/api/gdrive/session", {
      method: "POST",
      body: { accessToken, email: u.email || "", name: u.displayName || "", picture: u.photoURL || "", expiresIn: 3500 },
    });
    return st;
  }
  function fmtBytesPc(b) {
    const n = Number(b || 0);
    if (n >= 1024 ** 3) return `${(n / (1024 ** 3)).toFixed(2)} GB`;
    if (n >= 1024 ** 2) return `${(n / (1024 ** 2)).toFixed(1)} MB`;
    return `${Math.max(1, Math.round(n / 1024))} KB`;
  }
  function setPcGdriveProg(show, pct = 0, text = "") {
    const wrap = $("pcGdriveProgWrap");
    if (!wrap) return;
    wrap.classList.toggle("hidden", !show);
    if (show) {
      const p = Math.max(2, Math.min(100, Math.round(pct)));
      if ($("pcGdriveProgFill")) $("pcGdriveProgFill").style.width = `${p}%`;
      if ($("pcGdriveProgPct")) $("pcGdriveProgPct").textContent = `${p}%`;
      if ($("pcGdriveProgText") && text) $("pcGdriveProgText").textContent = text;
    }
  }
  async function pollPcGdriveOp() {
    while (true) {
      await new Promise((r) => setTimeout(r, 250));
      const st = await api("/api/gdrive/op-status", { timeout: 5000 });
      setPcGdriveProg(true, st.pct || 0, st.stage || "Sincronizando...");
      if (!st.running) {
        if (st.error) throw new Error(st.error);
        return st.result || {};
      }
    }
  }
  async function runPcGdrivePull(fileId = null, openRestoreAfter = false) {
    setPcGdriveProg(true, 4, "Conectando con Google Drive...");
    try {
      await api("/api/gdrive/pull-start", { method: "POST", body: fileId ? { fileId } : {} });
      const r = await pollPcGdriveOp();
      if (r?.status) renderPcGdriveStatus(r.status);
      await loadPcVaultStatus();
      const c = r?.imported || {};
      toast(`✓ Rig traído de Google Drive: ${c.presets || 0} presets · ${c.irSlots || 0} IR · ${c.snaptoneSlots || 0} SnapTone · ${c.nams || 0} NAM`, "ok");
      if (openRestoreAfter) $("pcRigRestorePanel")?.classList.remove("hidden");
    } catch (err) {
      toast(err.message, "error");
    } finally {
      setTimeout(() => setPcGdriveProg(false), 1200);
    }
  }
  function renderFwModBadge(tag, modeLabel, filename) {
    let t = String(tag || "").trim().toUpperCase();
    if (!t && filename) {
      const m = String(filename).toUpperCase().match(/(?:^|[_\-.])(GPF|GPS|GT|STK|MOD)(?:[_\-.]|$)/);
      if (m) t = m[1];
    }
    if (!t && modeLabel) {
      const ml = String(modeLabel).toLowerCase();
      if (ml.includes("forge") || ml.includes("gpf1")) t = "GPF";
      else if (ml.includes("snap") || ml.includes("gsp1")) t = "GPS";
      else if (ml.includes("goaltoday") || ml.includes("mx42") || ml.includes("mx43")) t = "GT";
      else if (ml.includes("stock") || ml.includes("valeton")) t = "STK";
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
    const tip = modeLabel ? `${st.label} · ${modeLabel}` : st.label;
    return `<span class="fw-mod-tag" title="${escHtml(tip)}" style="display:inline-flex;align-items:center;padding:1px 6px;border-radius:6px;font-size:10px;font-weight:800;letter-spacing:.04em;font-family:ui-monospace,monospace;color:${st.fg};background:${st.bg};border:1px solid ${st.bd};line-height:1.45;">${escHtml(t)}</span>`;
  }
  window.renderFwModBadge = renderFwModBadge;

  function shortDevicePc(src) {
    const s = String(src || "").trim().toLowerCase();
    if (!s) return "";
    if (s.includes("android")) return "Android";
    if (s.includes("windows")) return "Windows";
    if (s.includes("darwin") || s.includes("mac")) return "Mac";
    if (s.includes("linux")) return "PC";
    return String(src).split("(")[0].trim();
  }
  function fmtShortDatePc(iso) {
    if (!iso) return "";
    const d = new Date(iso);
    if (Number.isNaN(d.getTime())) return String(iso);
    const pad = (x) => String(x).padStart(2, "0");
    return `${pad(d.getDate())}/${pad(d.getMonth() + 1)}/${d.getFullYear()} ${pad(d.getHours())}:${pad(d.getMinutes())}`;
  }
  function renderPcGdriveStatus(st) {
    if (!st) return;
    _pcGdriveSt = st;
    const badge = $("pcGdriveBadge");
    const sub = $("pcGdriveSub");
    const cBtn = $("btnPcGdriveConnect");
    const pushBtn = $("btnPcGdrivePush");
    const discBtn = $("btnPcGdriveDisconnect");
    const refBtn = $("btnPcGdriveRefresh");
    const qWrap = $("pcGdriveQuotaWrap");
    const hWrap = $("pcGdriveHistoryWrap");
    const localNote = $("pcLocalBackupNote");
    const localTxt = $("pcLocalBackupText");
    const lb = st.localBackup || {};
    if (st.connected) {
      if (badge) { badge.textContent = st.email || "Conectado"; badge.style.color = "#34d399"; }
      const backups = Array.isArray(st.backups) ? st.backups : [];
      const maxB = Number(st.maxBackups || 5);
      if (sub) {
        sub.textContent = backups.length
          ? `Sincronizado con tu Google Drive · Se conservan las últimas ${maxB} copias en la nube.`
          : "Conectado a Google Drive · Tocá «Respaldar datos» para guardar tu GP-200 y tu biblioteca local.";
      }
      cBtn?.classList.add("hidden");
      pushBtn?.classList.remove("hidden");
      discBtn?.classList.remove("hidden");
      refBtn?.classList.remove("hidden");
      localNote?.classList.add("hidden");
      const q = st.quota;
      if (qWrap && q) {
        qWrap.classList.remove("hidden");
        const limit = Number(q.limit || 0);
        const usage = Number(q.usage || 0);
        const lsB = Number(q.liveStudioBytes || 0);
        const otherB = Math.max(0, usage - lsB);
        const freeB = Math.max(0, Number(q.free || (limit > 0 ? limit - usage : 0)));
        if ($("pcGdriveQuotaLs")) $("pcGdriveQuotaLs").textContent = `Live Studio: ${fmtBytesPc(lsB)}`;
        if ($("pcGdriveQuotaFree")) $("pcGdriveQuotaFree").textContent = limit > 0 ? `${fmtBytesPc(freeB)} libres` : "Ilimitado";
        if ($("pcGdriveQuotaTotal")) $("pcGdriveQuotaTotal").textContent = limit > 0
          ? `Usado total: ${fmtBytesPc(usage)} de ${fmtBytesPc(limit)} en tu Google Drive`
          : `Ocupado por Live Studio: ${fmtBytesPc(lsB)}`;
        const lsPct = limit > 0 ? Math.min(100, Math.max(lsB > 0 ? 1.5 : 0, (lsB / limit) * 100)) : (lsB > 0 ? 4 : 0);
        const othPct = limit > 0 ? Math.min(100 - lsPct, (otherB / limit) * 100) : 0;
        if ($("pcGdriveBarLs")) $("pcGdriveBarLs").style.width = `${lsPct.toFixed(2)}%`;
        if ($("pcGdriveBarOther")) $("pcGdriveBarOther").style.width = `${othPct.toFixed(2)}%`;
      } else {
        qWrap?.classList.add("hidden");
      }
      const hList = $("pcGdriveHistoryList");
      if (hWrap && hList) {
        hWrap.classList.remove("hidden");
        if ($("pcGdriveHistCount")) $("pcGdriveHistCount").textContent = `${backups.length} / ${maxB} copias`;
        if (!backups.length) {
          hList.innerHTML = `<div class="hint" style="font-size:12px;">Todavía no hay copias en tu Google Drive.</div>`;
        } else {
          const frag = document.createDocumentFragment();
          backups.forEach((bk, idx) => {
            const dt = bk.modifiedTime ? fmtShortDatePc(bk.modifiedTime) : bk.name;
            const c = bk.counts || {};
            const parts = [];
            if (c.presets) parts.push(`${c.presets} presets`);
            if (c.irSlots) parts.push(`${c.irSlots} IR`);
            if (c.snaptoneSlots) parts.push(`${c.snaptoneSlots} ST`);
            if (c.nams) parts.push(`${c.nams} NAM`);
            if (c.globals) parts.push("Globales");
            const dev = shortDevicePc(bk.sourceDevice);
            const metaLine = [fmtBytesPc(bk.size), ...parts, dev].filter(Boolean).join(" · ");
            const card = document.createElement("div");
            card.style.cssText = "display:flex;align-items:center;justify-content:space-between;gap:10px;padding:9px 11px;border-radius:11px;border:1px solid var(--border,rgba(255,255,255,0.1));background:var(--surface-1,rgba(255,255,255,0.02));";
            card.innerHTML = `
              <div style="min-width:0;flex:1;">
                <div style="display:flex;align-items:center;gap:6px;flex-wrap:wrap;">
                  ${renderFwModBadge(bk.firmwareTag, bk.firmwareMode, bk.name)}
                  <strong style="font-size:12.5px;">${escHtml(dt)}</strong>
                  ${idx === 0 ? `<span class="badge" style="color:#34d399;border-color:rgba(16,185,129,0.4);">Más reciente</span>` : ""}
                </div>
                <div class="hint" style="font-size:11px;line-height:1.4;margin-top:3px;white-space:normal;">${escHtml(metaLine)}</div>
              </div>
              <div style="display:flex;gap:5px;flex-shrink:0;">
                <button type="button" class="btn btn-primary btn-sm pgd-rest" style="padding:5px 10px;font-size:11px;">Restaurar</button>
                <button type="button" class="btn btn-ghost btn-sm pgd-del" style="padding:5px 8px;font-size:11px;" title="Eliminar de Drive">✕</button>
              </div>
            `;
            card.querySelector(".pgd-rest")?.addEventListener("click", () => void runPcGdrivePull(bk.id, true));
            card.querySelector(".pgd-del")?.addEventListener("click", async () => {
              if (!(await window.showConfirmModal({
                title: "Eliminar backup de Google Drive",
                message: "Se eliminará este archivo de respaldo de tu Google Drive y no se puede deshacer.",
                confirmLabel: "Eliminar",
                danger: true,
              }))) return;
              try {
                const out = await api("/api/gdrive/delete", { method: "POST", body: { fileId: bk.id } });
                if (out?.status) renderPcGdriveStatus(out.status);
                toast("Backup eliminado de Google Drive", "ok");
              } catch (err) { toast(err.message, "error"); }
            });
            frag.appendChild(card);
          });
          hList.replaceChildren(frag);
        }
      }
    } else {
      if (badge) { badge.textContent = "Sin cuenta"; badge.style.color = ""; }
      if (sub) sub.textContent = "Sin cuenta vinculada: tus respaldos se guardan localmente y se subirán y fusionarán sin duplicados cuando conectes Google Drive.";
      cBtn?.classList.remove("hidden");
      pushBtn?.classList.add("hidden");
      discBtn?.classList.add("hidden");
      refBtn?.classList.add("hidden");
      qWrap?.classList.add("hidden");
      hWrap?.classList.add("hidden");
      if (localNote && lb.exists) {
        localNote.classList.remove("hidden");
        const c = lb.counts || {};
        const parts = [];
        if (c.presets) parts.push(`${c.presets} presets`);
        if (c.scenes) parts.push(`${c.scenes} escenas`);
        if (c.nams) parts.push(`${c.nams} NAM`);
        if (c.irSlots) parts.push(`${c.irSlots} IR`);
        if (c.snaptoneSlots) parts.push(`${c.snaptoneSlots} ST`);
        const dtStr = lb.savedAt ? fmtShortDatePc(lb.savedAt) : "";
        if (localTxt) localTxt.textContent = `Respaldo local guardado${dtStr ? ` (${dtStr})` : ""}${parts.length ? ` · ${parts.join(" · ")}` : ""}. Al vincular Google Drive se subirá y fusionará automáticamente.`;
      } else {
        localNote?.classList.add("hidden");
      }
    }
  }
  async function loadPcGdriveStatus(refreshRemote = false) {
    try {
      const st = await api("/api/gdrive/status", { timeout: 6000 });
      renderPcGdriveStatus(st);
      if (refreshRemote && st.connected) {
        const ref = await api("/api/gdrive/refresh", { timeout: 15000 }).catch(() => null);
        if (ref?.status) renderPcGdriveStatus(ref.status);
      }
    } catch (_) {}
  }
  $("btnPcGdriveCfgToggle")?.addEventListener("click", () => $("pcGdriveCfgPanel")?.classList.toggle("hidden"));
  $("btnPcGdriveSaveCfg")?.addEventListener("click", async () => {
    try {
      const st = await api("/api/gdrive/config", {
        method: "POST",
        body: { clientId: ($("pcGdriveClientId")?.value || "").trim(), clientSecret: ($("pcGdriveClientSecret")?.value || "").trim() },
      });
      renderPcGdriveStatus(st);
      $("pcGdriveCfgPanel")?.classList.add("hidden");
      toast("✓ Configuración de Google Drive guardada", "ok");
    } catch (err) { toast(err.message, "error"); }
  });
  let _pcGdriveSmartSyncRunning = false;
  async function runPcGdriveSmartSync() {
    if (_pcGdriveSmartSyncRunning) return;
    _pcGdriveSmartSyncRunning = true;
    const b1 = $("btnPcBackupAll");
    const b2 = $("btnPcSyncToGp200");
    if (b1) b1.disabled = true;
    if (b2) b2.disabled = true;
    setPcGdriveProg(true, 6, "Analizando respaldos locales y en Google Drive...");
    try {
      await api("/api/gdrive/smart-sync", { method: "POST", body: {} });
      const r = await pollPcGdriveOp();
      if (r?.status) renderPcGdriveStatus(r.status);
      await loadPcVaultStatus();
      window.refreshSavedPresetsUnified?.();
      const mode = r?.mode || "";
      if (mode === "uploaded_local") {
        toast("✓ Tu respaldo local se subió a Google Drive", "ok");
      } else if (mode === "restored_cloud") {
        toast("✓ Tu respaldo de Google Drive se restauró en este equipo", "ok");
      } else if (mode === "merged_uploaded") {
        toast(`✓ Sincronizado con prioridad Nube: ${r.deduped || 0} duplicado(s) limpiado(s) y ${r.added || 0} archivo(s) nuevo(s) subido(s)`, "ok");
      } else if (mode === "merged_clean") {
        toast(`✓ Sincronizado con tu respaldo en la Nube${r.deduped ? ` (${r.deduped} duplicado(s) limpiado(s))` : ""}`, "ok");
      }
    } catch (err) {
      toast(err.message || "Error sincronizando con Google Drive", "error");
    } finally {
      _pcGdriveSmartSyncRunning = false;
      if (b1) b1.disabled = false;
      if (b2) b2.disabled = false;
      setTimeout(() => setPcGdriveProg(false), 1400);
    }
  }
  let _pcGdrivePollTimer = null;
  function _startGdriveLoginPoll() {
    clearInterval(_pcGdrivePollTimer);
    let tries = 0;
    _pcGdrivePollTimer = setInterval(async () => {
      tries++;
      if (tries > 90) { clearInterval(_pcGdrivePollTimer); return; }
      try {
        const st = await api("/api/gdrive/status", { timeout: 4000 });
        if (st?.connected) {
          clearInterval(_pcGdrivePollTimer);
          renderPcGdriveStatus(st);
          toast(`✓ Conectado a Google Drive${st.email ? ` (${st.email})` : ""}`, "ok");
          void runPcGdriveSmartSync();
        }
      } catch (_) {}
    }, 1500);
  }
  $("btnPcGdriveConnect")?.addEventListener("click", async () => {
    const b = $("btnPcGdriveConnect");
    if (b) b.disabled = true;
    try {
      await api("/api/gdrive/open-login", { method: "POST", body: {} });
      toast("Se abrió Google en tu navegador · Completá el inicio de sesión ahí", "ok");
      _startGdriveLoginPoll();
    } catch (err) {
      toast(err.message || "Error conectando Google Drive", "error");
    } finally {
      if (b) b.disabled = false;
    }
  });
  $("btnPcGdriveRefresh")?.addEventListener("click", () => {
    toast("Actualizando historial y cuota de Google Drive...");
    void loadPcGdriveStatus(true);
  });
  $("btnPcBackupAll")?.addEventListener("click", async () => {
    const b1 = $("btnPcBackupAll");
    const b2 = $("btnPcSyncToGp200");
    if (b1) b1.disabled = true;
    if (b2) b2.disabled = true;
    setPcGdriveProg(true, 4, "Iniciando respaldo completo...");
    try {
      await api("/api/gdrive/backup-all", { method: "POST", body: {} });
      const r = await pollPcGdriveOp();
      if (r?.status) renderPcGdriveStatus(r.status);
      await loadPcVaultStatus();
      window.refreshSavedPresetsUnified?.();
      if (r?.uploadedToCloud) {
        toast(`✓ Respaldo completo guardado en Google Drive (${fmtBytesPc(r.size || 0)})`, "ok");
      } else {
        toast("✓ Respaldo guardado localmente · Conectá Google Drive para subirlo a la nube", "ok");
      }
    } catch (err) {
      toast(err.message || "Error respaldando datos", "error");
    } finally {
      if (b1) b1.disabled = false;
      if (b2) b2.disabled = false;
      setTimeout(() => setPcGdriveProg(false), 1600);
    }
  });
  $("btnPcSyncToGp200")?.addEventListener("click", async () => {
    const b2 = $("btnPcSyncToGp200");
    if (b2) b2.disabled = true;
    try {
      if (_pcGdriveSt?.connected) {
        const ref = await api("/api/gdrive/refresh", { timeout: 15000 }).catch(() => null);
        if (ref?.status) renderPcGdriveStatus(ref.status);
        const backups = _pcGdriveSt?.backups || [];
        if (backups.length > 0) {
          await runPcGdrivePull(backups[0].id, true);
          $("pcRigRestorePanel")?.scrollIntoView({ behavior: "smooth", block: "nearest" });
          return;
        }
      }
      await loadPcVaultStatus();
      const hasLocal = (_pcVaultCache?.presetCount || 0) > 0 || (_pcVaultCache?.namCount || 0) > 0 || (_pcVaultCache?.irSlotCount || 0) > 0 || !!_pcVaultCache?.hasGlobals;
      if (!hasLocal) {
        toast("Todavía no tenés un respaldo guardado. Tocá «Respaldar datos» primero.", "error");
        return;
      }
      $("pcRigRestorePanel")?.classList.remove("hidden");
      $("pcRigRestorePanel")?.scrollIntoView({ behavior: "smooth", block: "nearest" });
    } catch (err) {
      toast(err.message || "Error preparando sincronización de GP-200", "error");
    } finally {
      if (b2) b2.disabled = false;
    }
  });
  $("btnPcGdrivePush")?.addEventListener("click", () => $("btnPcBackupAll")?.click());
  $("btnPcGdrivePull")?.addEventListener("click", () => void runPcGdrivePull(null, true));
  $("btnPcGdriveDisconnect")?.addEventListener("click", async () => {
    try {
      const st = await api("/api/gdrive/disconnect", { method: "POST", body: {} });
      renderPcGdriveStatus(st);
      toast("Desconectado de Google Drive", "ok");
    } catch (err) { toast(err.message, "error"); }
  });
  window.addEventListener("message", (ev) => {
    if (ev?.data?.type === "gdrive-callback") {
      if (ev.data.ok) {
        clearInterval(_pcGdrivePollTimer);
        toast(ev.data.msg || "✓ Conectado a Google Drive", "ok");
        void runPcGdriveSmartSync();
      } else {
        toast(ev.data.msg || "Error conectando Google Drive", "error");
      }
    }
  });
  window.refreshPcBackupsCenter = () => {
    void loadPcVaultStatus();
    void loadPcGdriveStatus(false);
  };
  setTimeout(() => void loadPcGdriveStatus(false), 1500);
  $("btnClosePcShare")?.addEventListener("click", () => modal.classList.add("hidden"));
  modal.addEventListener("click", (e) => { if (e.target === modal) modal.classList.add("hidden"); });

  document.querySelectorAll("#pcShareTabs .pc-sh-tab").forEach((b) => {
    b.addEventListener("click", () => void setShareMode(b.dataset.shmode));
  });
  $("pcShareSearch")?.addEventListener("input", renderShareList);
  $("pcShareSelAll")?.addEventListener("click", () => {
    const q = ($("pcShareSearch")?.value || "").trim().toLowerCase();
    sh.items.filter((it) => !q || it.search.includes(q)).forEach((it) => sh.selected.add(it.key));
    renderShareList();
  });
  $("pcShareSelNone")?.addEventListener("click", () => { sh.selected.clear(); renderShareList(); });

  $("pcShQuickPrst")?.addEventListener("click", () => {
    modal.classList.add("hidden");
    $("btnExportPrst")?.click();
  });
  $("pcShQuickPack")?.addEventListener("click", () => {
    modal.classList.add("hidden");
    $("btnExportPack")?.click();
  });
  $("pcShQuickScene")?.addEventListener("click", () => {
    const slot = Number(state.device?.preset?.index ?? 0);
    void runShareBundle({ kind: "scenes", slots: [slot] }, "Exportando Escenas (.gpscene)...");
  });
  $("pcShQuickBank")?.addEventListener("click", () => {
    const bank = Math.floor(Number(state.device?.preset?.index ?? 0) / 4);
    void runShareBundle({ kind: "bank", banks: [bank], includeScenes: true }, `Exportando Banco ${String(bank + 1).padStart(2, "0")} (.zip)...`);
  });

  $("pcShareRunBtn")?.addEventListener("click", () => {
    const chosen = sh.items.filter((it) => sh.selected.has(it.key));
    if (!chosen.length) return;
    const incSc = !!$("pcShareIncScenes")?.checked;
    if (sh.mode === "presets") {
      void runShareBundle({ kind: "presets", slots: chosen.map((x) => x.slot), includeScenes: incSc }, `Empaquetando ${chosen.length} preset(s)...`);
    } else if (sh.mode === "banks") {
      void runShareBundle({ kind: "bank", banks: chosen.map((x) => x.bank), includeScenes: incSc }, `Empaquetando ${chosen.length} banco(s)...`);
    } else if (sh.mode === "scenes") {
      void runShareBundle({ kind: "scenes", slots: chosen.map((x) => x.slot) }, `Exportando escenas de ${chosen.length} preset(s)...`);
    } else if (sh.mode === "offline") {
      void runShareBundle({ kind: "offline_presets", files: chosen.map((x) => x.filename) }, `Empaquetando ${chosen.length} preset(s) offline...`);
    } else if (sh.mode === "captures") {
      const slots = chosen.filter((x) => x.namSlot != null).map((x) => x.namSlot);
      const files = chosen.filter((x) => x.namFile).map((x) => x.namFile);
      const snaptoneFiles = chosen.filter((x) => x.stFile).map((x) => x.stFile);
      void runShareBundle({ kind: "captures", slots, files, snaptoneFiles }, `Empaquetando ${chosen.length} captura(s)...`);
    } else if (sh.mode === "irs") {
      void runShareBundle({ kind: "irs", files: chosen.map((x) => x.irFile) }, `Empaquetando ${chosen.length} User IR(s)...`);
    }
  });
})();

/* ==================== GOALTODAY 0.8.4 FX LAB PANEL ==================== */
let _fxLabPendingB64 = "";
let _fxLabPendingPkg = null;

async function loadFxLabStatus(refresh = false) {
  const stEl = $("fxLabStatusText");
  const listEl = $("fxLabInstalledList");
  const fileEl = $("fxLabFileInput");
  const selEl = $("fxLabTargetSelect");
  const btnEl = $("btnFxLabInstall");
  if (!stEl || !listEl) return;
  try {
    const res = await api(`/api/fxlab/status${refresh ? "?refresh=1" : ""}`);
    if (!res?.supported) {
      stEl.textContent = "Conectá tu GP-200 con Goaltoday Mod v0.8.4+ para ver e instalar efectos personalizados .fxlab por USB.";
      listEl.innerHTML = "";
      if (btnEl) btnEl.disabled = true;
      if (selEl) selEl.disabled = true;
      return;
    }
    const inst = Array.isArray(res.installed) ? res.installed : [];
    stEl.textContent = `FX Lab v0.8.4 activo (gen #${res.generation || 0}) · ${inst.length} efecto(s) personalizado(s) instalado(s) · ${res.targets?.length || 0} destinos disponibles.`;
    if (!inst.length) {
      listEl.innerHTML = '<div class="hint">Todavía no hay efectos .fxlab instalados en tu GP-200.</div>';
    } else {
      listEl.innerHTML = inst
        .map(
          (fx) =>
            `<div class="fw-item"><div><strong>${escHtml(fx.name)}</strong> <span class="badge">FX LAB</span><div class="hint">Destino #${fx.targetKey} · ID ${escHtml(fx.idHex)} · ${(fx.parameters || []).length} parámetros</div></div></div>`
        )
        .join("");
    }
    if (fileEl && !fileEl.dataset.fxlabWired) {
      fileEl.dataset.fxlabWired = "1";
      fileEl.addEventListener("change", async () => {
        const f = fileEl.files?.[0];
        const pv = $("fxLabPkgPreview");
        if (!f) return;
        _fxLabPendingB64 = "";
        _fxLabPendingPkg = null;
        if (btnEl) btnEl.disabled = true;
        if (selEl) {
          selEl.disabled = true;
          selEl.innerHTML = '<option value="">Analizando .fxlab...</option>';
        }
        try {
          const b64 = await fileToBase64(f);
          const insp = await api("/api/fxlab/inspect", { method: "POST", body: { contentBase64: b64 } });
          const pkg = insp.package;
          const compat = insp.compatibleTargets || [];
          _fxLabPendingB64 = b64;
          _fxLabPendingPkg = pkg;
          if (pv) {
            pv.textContent = `Paquete válido: "${pkg.name}" · ${pkg.length} B (requiere ${pkg.required} B) · CRC ${pkg.revisionHex} · ${compat.length} destinos compatibles.`;
          }
          if (selEl) {
            selEl.innerHTML = compat.length
              ? compat
                  .map(
                    (t) =>
                      `<option value="${t.key}">#${t.key} · ${escHtml(t.familyName)}: ${escHtml(t.stockName)} (${t.capacity} B)${t.installed ? ` [actual: ${escHtml(t.installed.name)}]` : ""}</option>`
                  )
                  .join("")
              : '<option value="">No hay destinos libres con capacidad suficiente</option>';
            selEl.disabled = compat.length === 0;
          }
          if (btnEl) btnEl.disabled = compat.length === 0;
        } catch (err) {
          if (pv) pv.textContent = `Error: ${err.message}`;
          toast(err.message || "Archivo .fxlab inválido", "error");
        }
      });
    }
    const refBtn = $("btnFxLabRefresh");
    if (refBtn && !refBtn.dataset.fxlabWired) {
      refBtn.dataset.fxlabWired = "1";
      refBtn.addEventListener("click", () => loadFxLabStatus(true));
    }
    if (btnEl && !btnEl.dataset.fxlabWired) {
      btnEl.dataset.fxlabWired = "1";
      btnEl.addEventListener("click", async () => {
        const targetKey = Number(selEl?.value || 0);
        if (!_fxLabPendingB64 || !targetKey) return toast("Elegí un archivo .fxlab y un destino primero", "error");
        const ok = await window.showConfirmModal?.({
          title: "Instalar efecto FX Lab",
          message: `¿Instalar "${_fxLabPendingPkg?.name || "FX Lab"}" en el destino #${targetKey} de tu GP-200? Mantené el USB y la alimentación conectados durante la escritura (5–15 s).`,
          confirmLabel: "Instalar por USB",
        });
        if (ok === false) return;
        btnEl.disabled = true;
        try {
          toast("Subiendo y guardando efecto FX Lab en Flash...", "ok");
          const out = await api("/api/fxlab/install", {
            method: "POST",
            body: { contentBase64: _fxLabPendingB64, targetKey },
          });
          state.catalog = await api("/api/catalog");
          if (out.state) {
            state.device = out.state;
            renderAll();
          }
          await loadFxLabStatus(false);
          toast(`✓ FX Lab "${out.name}" instalado en destino #${out.targetKey} (${out.wireIdHex})`, "ok");
        } catch (err) {
          toast(err.message || "Error instalando paquete FX Lab", "error");
        } finally {
          btnEl.disabled = false;
        }
      });
    }
  } catch (err) {
    stEl.textContent = `FX Lab no disponible: ${err.message}`;
  }
}
