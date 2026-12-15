"""High-level GP-200 device controller with MX42/MX43 Goaltoday Custom Firmware support."""
import base64
import datetime
import io
import json
import math
import os
import struct
import threading
import time
import zipfile
from urllib.parse import quote

from .catalog import FAMILIES, MODULES, NAM_RECORD_SIZE, Mx42Catalog
from . import ir as ir_mod
from .preset import (
    PresetDocument,
    chain_fx_decode,
    chain_fx_encode,
    chain_fx_group_len,
    slot_label,
)
from .protocol import (
    CAP_FLAGS,
    MXE_SVC_DRUM,
    RawMidiTransport,
    build_read_request,
    crc32_bytes,
)
from .settings import (
    EQ_BY_SELECTOR,
    GLOBAL_BY_SELECTOR,
    parse_state_records,
)

BACKUP_ROOT = os.path.expanduser("~/Documentos/GP200/backups")
OFFLINE_PRESETS_DIR = os.path.expanduser("~/Documentos/GP200/offline-presets")
SCENES_DIR = os.path.expanduser("~/Documentos/GP200/scenes")
PRESET_NAMES_CACHE = os.path.expanduser("~/.config/gp200-mod-studio/preset-names.json")


class Gp200Device:
    def __init__(self, data_dir: str, artwork_root: str | None = None):
        self.catalog = Mx42Catalog(data_dir)
        self.artwork_root = artwork_root
        self._art_index: dict[str, dict[str, str]] | None = None
        self.midi = RawMidiTransport()
        self.connected = False
        self.dev_path: str | None = None
        self.format_code: int = 0
        self.capabilities: int = 0
        self.cap_list: list[str] = []
        self.max_chunk: int = 1024
        self.auto_cab_match: bool = False
        self.last_preset: PresetDocument | None = None
        self.last_chain: dict | None = None
        self.last_branch_pan: dict | None = None
        self.last_scene_info: dict | None = None
        self.last_scene_status: int | None = None
        self.last_scene_rev: int = 0
        self._last_scene_cmd_at: float = 0.0
        self.nam_slots_cache: list[dict] = []
        self.user_ir_cache: list[dict] = []
        self._last_admission_key: tuple[int, ...] | None = None
        self._last_admission_res: dict | None = None
        self.preset_names: dict[str, str] = self._load_preset_names_cache()
        self.offline_mode: bool = False
        self.offline_doc: PresetDocument | None = None
        self.offline_chain: dict = {
            "enabled": False,
            "start": 5,
            "split": 7,
            "end": 7,
            "blend": 50.0,
            "align": 0,
            "inverted": False,
            "panA": 0,
            "panB": 0,
            "panActive": False,
            "branchPanSupported": True,
            "revision": 0,
        }
        self.offline_filename: str | None = None
        self.ui_revision: int = 1
        self._last_state_cache: dict | None = None
        self._last_poll_fp: str | None = None
        self._backup_lock = threading.RLock()
        self._backup_cancel = threading.Event()
        self._backup_state: dict = {
            "running": False,
            "done": False,
            "cancelled": False,
            "error": None,
            "current": 0,
            "total": 0,
            "pct": 0,
            "currentLabel": "",
            "scenesFound": 0,
            "directory": "",
            "zipPath": "",
            "zipName": "",
        }

    def _bump_revision(self, payload: dict | None = None) -> dict | None:
        self.ui_revision += 1
        if payload is not None:
            payload["uiRevision"] = self.ui_revision
            self._last_state_cache = payload
        return payload

    def get_sync_update(self, since: int = 0) -> dict:
        if since == self.ui_revision and self._last_state_cache is not None:
            return {"changed": False, "uiRevision": self.ui_revision}
        if self._last_state_cache is not None:
            return {"changed": True, "uiRevision": self.ui_revision, "state": self._last_state_cache}
        return {"changed": False, "uiRevision": self.ui_revision}

    @staticmethod
    def _load_preset_names_cache() -> dict[str, str]:
        if os.path.isfile(PRESET_NAMES_CACHE):
            try:
                with open(PRESET_NAMES_CACHE, "r", encoding="utf-8") as f:
                    d = json.load(f)
                    if isinstance(d, dict):
                        return {str(k): str(v) for k, v in d.items()}
            except Exception:
                pass
        return {}

    def _save_preset_names_cache(self):
        try:
            os.makedirs(os.path.dirname(PRESET_NAMES_CACHE), exist_ok=True)
            with open(PRESET_NAMES_CACHE, "w", encoding="utf-8") as f:
                json.dump(self.preset_names, f, indent=2, ensure_ascii=False)
        except Exception:
            pass

    def _remember_preset_name(self, slot: int, name: str, flush: bool = True):
        key = str(int(slot))
        if self.preset_names.get(key) != name:
            self.preset_names[key] = name
            if flush:
                self._save_preset_names_cache()

    def get_preset_names(self, refresh: bool = False, start: int | None = None, count: int | None = None) -> dict:
        if refresh and self.connected:
            s0 = 0 if start is None else max(0, min(255, int(start)))
            cnt = 256 if count is None else max(1, min(256 - s0, int(count)))
            with self.midi.lock:
                for s in range(s0, s0 + cnt):
                    doc = self._read_saved_doc(s)
                    self.preset_names[str(s)] = doc.name
            self._save_preset_names_cache()
        return {"names": dict(self.preset_names), "count": len(self.preset_names)}

    def _build_art_index(self) -> dict[str, dict[str, str]]:
        idx: dict[str, dict[str, str]] = {}
        if not self.artwork_root:
            return idx
        bg_root = os.path.join(self.artwork_root, "effects_bg")
        if not os.path.isdir(bg_root):
            return idx
        for fam in os.listdir(bg_root):
            fdir = os.path.join(bg_root, fam)
            if not os.path.isdir(fdir):
                continue
            fmap: dict[str, str] = {}
            for fn in os.listdir(fdir):
                if fn.lower().endswith(".png"):
                    stem = os.path.splitext(fn)[0]
                    fmap[stem.lower()] = f"effects_bg/{fam}/{fn}"
            idx[fam.upper()] = fmap
        return idx

    def resolve_artwork(self, family_name: str, resource_name: str, algo_name: str, is_none: bool) -> str | None:
        if is_none or not self.artwork_root:
            return None
        if self._art_index is None or not self._art_index:
            self._art_index = self._build_art_index()
        fam_map = self._art_index.get(family_name.upper(), {})
        if not fam_map:
            return None
        candidates = []
        if family_name.upper() == "NAM":
            if resource_name:
                candidates.append(f"nam_{resource_name}".lower())
            candidates.append("nam_snaptone")
            if fam_map:
                # Fallback to the single NAM artwork in effects_bg/NAM/
                rel = next(iter(fam_map.values()))
                return "/artwork/" + quote(rel, safe="/")
        if resource_name:
            candidates.append(resource_name.lower())
        if algo_name:
            candidates.append(algo_name.lower())
        for c in candidates:
            if c in fam_map:
                return "/artwork/" + quote(fam_map[c], safe="/")
        return None

    def supports(self, bit: int) -> bool:
        return (self.capabilities & bit) == bit

    def _wait_idle(self, timeout: float = 3.0):
        if not self.supports(16):  # SceneSnapshot
            time.sleep(0.08)
            return
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            st, _, _, _, _ = self.midi.mxe_request(2, 0)
            if st == 0:
                return
            if st not in (1, 3):
                raise IOError(f"MX42 readiness rechazado (status={st}).")
            time.sleep(0.01)
        raise TimeoutError("MX42 no quedó listo tras la operación.")

    def _read_state_records(self) -> list[tuple[int, bytes]]:
        frames = build_read_request("state")
        return self.midi.exchange_frames(
            frames,
            match_fn=lambda rs: any(t == 0x1007 and len(v) == 72 for t, v in rs)
            and any(t == 0x1004 and len(v) == 124 for t, v in rs),
            timeout=2.5,
        )

    def _read_global_state(self) -> tuple[int, int, bool]:
        recs = self._read_state_records()
        g72 = next(v for t, v in recs if t == 0x1007 and len(v) == 72)
        fmt = struct.unpack_from("<H", g72, 0)[0]
        cur_preset = struct.unpack_from("<H", g72, 4)[0]
        auto_cab = struct.unpack_from("<h", g72, 70)[0] != 0
        return fmt, cur_preset, auto_cab

    def _read_active_doc(self) -> PresetDocument:
        frames = build_read_request("active_preset")

        def match_active(rs):
            has_ctx = any(t == 0 and len(v) == 4 and struct.unpack_from("<H", v, 0)[0] == 0 for t, v in rs)
            has_gen = any(t == 2 and len(v) == 88 for t, v in rs)
            eff_cnt = sum(1 for t, v in rs if t == 20 and len(v) == 68)
            return has_ctx and has_gen and eff_cnt == 11

        recs = self.midi.exchange_frames(frames, match_fn=match_active, timeout=3.0)
        return PresetDocument.from_snapshot(recs, self.format_code)

    def _read_saved_doc(self, slot: int) -> PresetDocument:
        frames = build_read_request("saved_preset", slot)

        def match_saved(rs):
            has_ctx = any(t == 0 and len(v) == 4 and struct.unpack_from("<H", v, 0)[0] == 1 for t, v in rs)
            has_gen = any(t == 2 and len(v) == 88 and struct.unpack_from("<H", v, 0)[0] == slot for t, v in rs)
            eff_cnt = sum(1 for t, v in rs if t == 20 and len(v) == 68)
            return has_ctx and has_gen and eff_cnt == 11

        recs = self.midi.exchange_frames(frames, match_fn=match_saved, timeout=3.0)
        return PresetDocument.from_snapshot(recs, self.format_code)

    def _read_chain_usb(self) -> dict | None:
        if not self.supports(8):
            return None
        st, rev, _, _, p = self.midi.mxe_request(1, 0)
        if st != 0 or len(p) != 32:
            return None
        en, c_start, c_split, c_end, blend_u, align_u, inv, crc = struct.unpack("<7II", p)
        if crc != crc32_bytes(p[:28]):
            return None
        blend = struct.unpack("<f", struct.pack("<I", blend_u))[0]
        align = struct.unpack("<i", struct.pack("<I", align_u))[0]
        self.last_chain = {
            "enabled": bool(en),
            "start": c_start,
            "split": c_split,
            "end": c_end,
            "blend": round(float(blend), 2),
            "align": int(align),
            "inverted": bool(inv),
            "revision": rev,
        }
        return self.last_chain

    def _read_branch_pan_usb(self, expected_slot: int | None = None) -> dict | None:
        if not self.supports(4096):
            self.last_branch_pan = None
            return None
        try:
            st, rev, a0, a1, p = self.midi.mxe_request(1, 2)
        except Exception:
            self.last_branch_pan = None
            return None
        if st == 4:
            self.last_branch_pan = None
            return None
        if st != 0 or len(p) != 4 or p[3] != 0 or a0 != 0 or a1 != 0 or rev != 0:
            self.last_branch_pan = None
            return None
        slot, pan_a, pan_b, _ = struct.unpack("<BbbB", p)
        if abs(pan_a) > 100 or abs(pan_b) > 100:
            self.last_branch_pan = None
            return None
        if expected_slot is not None and slot != expected_slot:
            return None
        self.last_branch_pan = {"slot": slot, "panA": int(pan_a), "panB": int(pan_b)}
        return self.last_branch_pan

    def _enrich_chain_payload(
        self,
        doc: PresetDocument,
        chain: dict | None,
        pan: dict | None = None,
        is_offline: bool = False,
    ) -> dict | None:
        if chain is None:
            return None
        out = dict(chain)
        out["chainFx"] = doc.extract_chain_fx_local()
        out["branchPanSupported"] = True if is_offline else self.supports(4096)
        if pan is not None:
            out["panA"] = int(pan["panA"])
            out["panB"] = int(pan["panB"])
            out["panActive"] = True
        elif is_offline:
            out["panA"] = int(out.get("panA", 0))
            out["panB"] = int(out.get("panB", 0))
            out["panActive"] = bool(out.get("enabled"))
        else:
            out["panA"] = 0
            out["panB"] = 0
            out["panActive"] = False
        return out

    def _scene_cooldown(self, min_gap: float = 0.52):
        wait = (self._last_scene_cmd_at + min_gap) - time.monotonic()
        if wait > 0:
            time.sleep(wait)

    def _scene_mailbox(self, slot: int, vol_code: int, cmd: int) -> int:
        if cmd != 0:
            self._scene_cooldown()
        val = bytearray(12)
        val[0] = 10
        val[1] = 15
        struct.pack_into("<II", val, 4, vol_code & 0xFFFFFFFF, 0x53430000 | ((slot & 0xFF) << 8) | (cmd & 0xFF))

        def is_scene_reply(t: int, v: bytes) -> bool:
            return (
                t == 5
                and len(v) == 12
                and v[0] == 10
                and v[1] == 15
                and v[9] == (slot & 0xFF)
                and v[11] == 0x53
                and v[10] in (0x43, 0x52)
                and v[8] <= 5
            )

        recs = self.midi.write_records(
            [(0, bytes(4)), (5, bytes(val))],
            match_fn=lambda rs: any(is_scene_reply(t, v) for t, v in rs),
            timeout=3.0,
        )
        if cmd != 0:
            self._last_scene_cmd_at = time.monotonic()
        matched = [v for t, v in recs if is_scene_reply(t, v)]
        return matched[-1][8]

    def _scene_info_from_code(self, code: int) -> dict:
        info = {
            "supported": self.supports(16),
            "baseSupported": self.supports(64),
            "status": code,
            "enabled": code != 4,
            "activeScene": "BASE" if code == 5 else (code if 0 <= code <= 3 else None),
            "hasScenes": code != 4,
            "hasBase": code != 4,
            "revision": self.last_scene_rev,
        }
        self.last_scene_status = code
        self.last_scene_info = info
        return info

    def _read_scene_state(self, doc: PresetDocument) -> dict:
        if not self.supports(16):
            info = {
                "supported": False,
                "baseSupported": False,
                "status": None,
                "enabled": False,
                "activeScene": None,
                "hasScenes": False,
                "hasBase": False,
                "revision": 0,
            }
            self.last_scene_info = info
            return info
        vol_code = doc.get_effect(10)["code"]
        code = self._scene_mailbox(doc.index, vol_code, 0)
        return self._scene_info_from_code(code)

    def _refresh_user_ir_names(self):
        """Read all 20 User IR slot names from GP-200 via TLV 0x1009 (IrService.Catalog)."""
        slots = []
        for slot in range(20):
            q = bytearray(24)
            struct.pack_into("<H", q, 0, slot)
            q[2] = 1
            frames = self.midi.exchange_frames(
                # Command 0x11 read query for TLV 0x1009
                __import__("gp200.protocol", fromlist=["encode_frames"]).encode_frames(0x11, [(0x1009, bytes(q))]),
                match_fn=lambda rs, s=slot: any(
                    t == 0x1009 and len(v) == 24 and struct.unpack_from("<H", v, 0)[0] == s for t, v in rs
                ),
                timeout=1.5,
                frame_delay=0.001,
            )
            rec = next(v for t, v in frames if t == 0x1009 and len(v) == 24 and struct.unpack_from("<H", v, 0)[0] == slot)
            state_val = struct.unpack_from("<H", rec, 2)[0]
            checksum = struct.unpack_from("<I", rec, 4)[0]
            name = rec[8:24].split(b"\x00")[0].decode("latin-1", errors="replace").strip()
            slots.append({"index": slot, "state": state_val, "checksum": checksum, "name": name})
        self.user_ir_cache = slots
        self.catalog.set_user_ir_names(slots)

    def _refresh_nam_names(self):
        if not self.supports(128):
            return
        names = []
        slots = []
        for s in range(32):
            st, _, _, _, p = self.midi.mxe_request(3, 0, arg0=s)
            if st == 0 and len(p) == 48:
                _, used, _, _ = struct.unpack_from("<4I", p, 0)
                nm = p[16:48].split(b"\x00")[0].decode("ascii", errors="replace") if used else ""
                names.append(nm)
                slots.append({"index": s, "name": nm, "used": bool(used)})
            else:
                names.append("")
                slots.append({"index": s, "name": "", "used": False})
        self.catalog.set_nam_names(names)
        self.nam_slots_cache = slots

    def connect(self) -> dict:
        with self.midi.lock:
            self.dev_path = self.midi.open(force=True)
            # 1. Identity
            id_frames = build_read_request("identity")
            self.midi.exchange_frames(id_frames, match_fn=lambda rs: any(t == 0x2001 for t, _ in rs), timeout=2.0)
            # 2. Global state
            self.format_code, cur_slot, self.auto_cab_match = self._read_global_state()
            # 3. MXE1 Probe
            self.capabilities = 0
            self.cap_list = []
            try:
                st, _, _, _, p = self.midi.mxe_request(0, 0, timeout=1.0)
                if st == 0 and len(p) == 32:
                    ver, flags, nam_slots, fsw, scene_bytes, chunk, families, layout_id = struct.unpack("<8I", p)
                    if ver == 1 and layout_id == 0x3149584D:
                        self.capabilities = flags
                        self.max_chunk = chunk
                        self.cap_list = [name for bit, name in CAP_FLAGS.items() if flags & bit]
            except Exception:
                pass

            # 4. CAB map, User IR names & NAM names
            if self.supports(2048):
                try:
                    st, _, cnt, _, p = self.midi.mxe_request(3, 1)
                    if st == 0 and len(p) == cnt * 4:
                        ids = list(struct.unpack(f"<{cnt}I", p))
                        self.catalog.apply_cab_map(ids)
                except Exception:
                    pass
            try:
                self._refresh_user_ir_names()
            except Exception:
                pass
            if self.supports(128):
                self._refresh_nam_names()

            self.connected = True
            self.offline_mode = False
            self._last_admission_key = None
            self._last_admission_res = None
            return self.get_full_state()

    def _check_admission(self, doc: PresetDocument) -> dict:
        if not self.supports(256):  # PresetAdmission
            return {"supported": False, "admitted": True, "status": 0}
        codes = tuple(int(doc.get_effect(m)["code"]) for m in range(11))
        if codes == self._last_admission_key and self._last_admission_res is not None:
            return self._last_admission_res
        try:
            payload = struct.pack("<11I", *codes)
            st, _, _, _, _ = self.midi.mxe_request(4, 0, payload=payload, timeout=0.6)
            res = {"supported": True, "admitted": st == 0, "status": int(st)}
            self._last_admission_key = codes
            self._last_admission_res = res
            return res
        except Exception:
            return {"supported": True, "admitted": True, "status": -1}

    @staticmethod
    def _estimate_block_dsp(ef: dict) -> tuple[float, float, bool]:
        """Estimate per-block DSP % calibrated against Goaltoday MX42/MX43 firmware budgets.
        Returns (active_pct, bypassed_pct, heavy_even_bypassed)."""
        if ef.get("isNone"):
            return 0.0, 0.0, False
        fam = ef.get("familyName", "")
        name = (ef.get("algorithmName") or "").lower()

        if fam == "NAM":
            # Goaltoday README: NAM A2 Lite uses ~55% of DSP budget when active; keeps small base overhead when bypassed
            return 55.0, 4.0, True

        # Goaltoday README explicitly flags these as consuming DSP resources even when switched off
        if fam == "DST":
            if "snaptone" in name or "snap" in name:
                return 22.0, 12.0, True
            if any(k in name for k in ("empire", "revolt", "bass hammer", "flagman")):
                return 14.0, 8.0, True
            return 4.0, 0.5, False

        if fam == "DLY":
            if any(k in name for k in ("broken", "ice")):
                return 11.0, 6.5, True
            if any(k in name for k in ("shimmer", "reverse", "multi", "galaxy", "dual")):
                return 7.5, 0.5, False
            return 5.5, 0.5, False

        if fam == "RVB":
            if any(k in name for k in ("tube spring", "amp spring")):
                return 11.0, 6.5, True
            if any(k in name for k in ("shimmer", "nebula", "cloud", "lofi", "church", "mod")):
                return 8.0, 0.5, False
            return 6.0, 0.5, False

        if fam == "AMP":
            if any(k in name for k in ("rect", "5150", "ev", "slo", "dizzy", "engl", "fire", "dual", "bog")):
                return 11.0, 0.5, False
            if any(k in name for k in ("bass", "acoust", "pre")):
                return 8.5, 0.5, False
            return 9.5, 0.5, False

        if fam == "CAB":
            if "ir " in name or "user" in name:
                return 8.0, 0.5, False
            return 6.0, 0.5, False

        if fam == "PRE":
            if any(k in name for k in ("pitch", "poly", "oct", "synth", "harmon", "wham")):
                return 7.0, 0.5, False
            return 3.0, 0.3, False

        if fam == "WAH":
            if "hammy" in name or "pitch" in name:
                return 6.0, 0.5, False
            return 3.0, 0.3, False

        if fam == "MOD":
            if any(k in name for k in ("rotary", "vibe", "detune", "pitch")):
                return 5.5, 0.5, False
            return 4.0, 0.3, False

        if fam == "EQ":
            return 2.0, 0.2, False
        if fam == "NR":
            return 1.5, 0.2, False
        if fam == "VOL":
            return 1.0, 0.1, False
        return 3.5, 0.3, False

    def _compute_dsp_report(self, preset_dict: dict, chain: dict | None, admission: dict) -> dict:
        blocks = []
        total_live = 0.0
        total_peak = 0.0
        has_nam = False
        heavy_bypassed_names = []

        for ef in preset_dict.get("effects", []):
            on_pct, off_pct, heavy_byp = self._estimate_block_dsp(ef)
            enabled = bool(ef.get("enabled"))
            cur_pct = on_pct if enabled else off_pct
            if ef.get("familyName") == "NAM" and not ef.get("isNone"):
                has_nam = True
            if heavy_byp and ef.get("familyName") != "NAM":
                heavy_bypassed_names.append(f"{ef['familyName']}: {ef['algorithmName']}")
            total_live += cur_pct
            total_peak += on_pct
            blocks.append({
                "module": ef["module"],
                "familyName": ef["familyName"],
                "algorithmName": ef["algorithmName"],
                "enabled": enabled,
                "isNone": bool(ef.get("isNone")),
                "pct": round(cur_pct, 1),
                "peakPct": round(on_pct, 1),
                "heavyEvenBypassed": heavy_byp,
            })

        dual_overhead = 2.5 if (chain and chain.get("enabled")) else 0.0
        total_live += dual_overhead
        total_peak += dual_overhead

        warnings = []
        if admission.get("supported") and not admission.get("admitted"):
            warnings.append("La GP-200 rechazó esta combinación en PresetAdmission (límite de DSP/RAM excedido o slot NAM inválido).")
        if has_nam and heavy_bypassed_names:
            warnings.append(
                "Con NAM A2 Lite en el preset, evitá estos bloques porque consumen DSP incluso apagados: "
                + ", ".join(heavy_bypassed_names)
            )
        elif total_live >= 88:
            warnings.append("Carga de DSP en vivo muy alta: apagá o poné en NONE algún bloque para dejar margen.")

        blocks.sort(key=lambda b: (b["pct"], b["peakPct"]), reverse=True)
        live_int = int(round(total_live))
        peak_int = int(round(total_peak))
        return {
            "estimatedPct": live_int,
            "activePct": live_int,
            "peakPct": peak_int,
            "headroomPct": max(0, 100 - live_int),
            "dualOverheadPct": dual_overhead,
            "hasNam": has_nam,
            "admission": admission,
            "warnings": warnings,
            "blocks": blocks,
        }

    def _build_offline_payload(self, bump_revision: bool = True) -> dict:
        if self.offline_doc is None:
            self.offline_doc = PresetDocument.create_blank(self.catalog, "New Offline", 0)
            self.offline_chain = self.offline_doc.extract_dual_chain_local()
        preset_dict = self.offline_doc.to_dict(self.catalog, artwork_resolver=self.resolve_artwork)
        enriched_chain = self._enrich_chain_payload(self.offline_doc, self.offline_chain, is_offline=True)
        admission = {"supported": False, "admitted": True, "status": 0}
        dsp = self._compute_dsp_report(preset_dict, enriched_chain, admission)
        payload = {
            "connected": self.connected,
            "offlineMode": True,
            "offlineFilename": self.offline_filename,
            "devicePath": "OFFLINE STUDIO",
            "isCustomFirmware": True,
            "capabilities": self.cap_list or list(CAP_FLAGS.values()),
            "capabilitiesMask": self.capabilities or 0xFFFF,
            "autoCabMatch": False,
            "preset": preset_dict,
            "dualChain": enriched_chain,
            "scenes": {"enabled": False, "activeScene": None, "status": 0, "revision": 0},
            "dsp": dsp,
            "namCount": sum(1 for s in self.nam_slots_cache if s.get("used")),
            "presetNames": dict(self.preset_names),
        }
        if bump_revision:
            return self._bump_revision(payload)
        payload["uiRevision"] = self.ui_revision
        return payload

    def _build_state_payload(
        self,
        doc: PresetDocument,
        chain: dict | None,
        scene: dict | None,
        pan: dict | None = None,
        bump_revision: bool = True,
    ) -> dict:
        preset_dict = doc.to_dict(self.catalog, artwork_resolver=self.resolve_artwork)
        self._remember_preset_name(preset_dict["index"], preset_dict["name"])
        use_pan = pan if pan is not None else (
            self.last_branch_pan
            if (self.last_branch_pan and self.last_branch_pan.get("slot") == doc.index and chain and chain.get("enabled"))
            else None
        )
        enriched_chain = self._enrich_chain_payload(doc, chain, pan=use_pan, is_offline=False)
        admission = self._check_admission(doc)
        dsp = self._compute_dsp_report(preset_dict, enriched_chain, admission)
        payload = {
            "connected": True,
            "offlineMode": False,
            "offlineFilename": None,
            "devicePath": self.dev_path,
            "isCustomFirmware": self.capabilities != 0,
            "capabilities": self.cap_list,
            "capabilitiesMask": self.capabilities,
            "autoCabMatch": self.auto_cab_match,
            "preset": preset_dict,
            "dualChain": enriched_chain,
            "scenes": scene,
            "dsp": dsp,
            "namCount": sum(1 for s in self.nam_slots_cache if s.get("used")),
            "presetNames": dict(self.preset_names),
        }
        if bump_revision:
            return self._bump_revision(payload)
        payload["uiRevision"] = self.ui_revision
        return payload

    def get_full_state(self) -> dict:
        if self.offline_mode:
            return self._build_offline_payload()
        with self.midi.lock:
            if not self.connected:
                return self.connect()
            doc = self._read_active_doc()
            self.last_preset = doc
            chain = self._read_chain_usb()
            pan = (
                self._read_branch_pan_usb(doc.index)
                if (chain and chain.get("enabled") and self.supports(4096))
                else None
            )
            if not (chain and chain.get("enabled")):
                self.last_branch_pan = None
            scene = self._read_scene_state(doc)
            return self._build_state_payload(doc, chain, scene, pan=pan)

    def _get_fast_state(self) -> dict:
        """Fast readback of active preset only, reusing cached Dual Chain & Scene status."""
        doc = self._read_active_doc()
        self.last_preset = doc
        return self._build_state_payload(doc, self.last_chain, self.last_scene_info)

    def set_auto_cab_match(self, enabled: bool) -> dict:
        with self.midi.lock:
            val = struct.pack("<HH", 36, 1 if enabled else 0)
            self.midi.write_records([(0x1008, val)])
            time.sleep(0.05)
            _, _, self.auto_cab_match = self._read_global_state()
            return {"autoCabMatch": self.auto_cab_match}

    def select_preset(self, slot: int) -> dict:
        if self.offline_mode:
            raise RuntimeError("Estás en Modo Offline Studio. Salí del Modo Offline para cambiar presets en la GP-200.")
        if not (0 <= slot <= 255):
            raise ValueError("Preset fuera de rango (0..255).")
        with self.midi.lock:
            self.midi.write_records([(0x1008, struct.pack("<HH", 0, slot))])
            self._wait_idle()
            doc = self._read_active_doc()
            self.last_preset = doc
            # Only read Dual Chain if extended routing mode is active on this preset (saves ~80ms on normal presets)
            pan = None
            if self.supports(8) and doc.fx_loop_mode >= 0x80:
                chain = self._read_chain_usb()
                if chain and chain.get("enabled") and self.supports(4096):
                    pan = self._read_branch_pan_usb(doc.index)
            else:
                chain = {
                    "enabled": False,
                    "start": 5,
                    "split": 7,
                    "end": 7,
                    "blend": 50.0,
                    "align": 0,
                    "inverted": False,
                    "revision": self.last_chain["revision"] if self.last_chain else 0,
                }
                self.last_chain = chain
                self.last_branch_pan = None
            scene = self._read_scene_state(doc)
            return self._build_state_payload(doc, chain, scene, pan=pan)

    def save_preset(self, slot: int, name: str) -> dict:
        if self.offline_mode:
            raise RuntimeError("Estás en Modo Offline: usá 'Guardar Offline' para guardar el archivo .prst.")
        if not (0 <= slot <= 255):
            raise ValueError("Slot fuera de rango (0..255).")
        clean = name.strip()
        if not (1 <= len(clean) <= 16) or any(ord(c) < 32 or ord(c) > 126 for c in clean):
            raise ValueError("El nombre debe tener 1–16 caracteres ASCII imprimibles.")
        with self.midi.lock:
            # Backup target slot before overwriting
            ts = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
            bdir = os.path.join(BACKUP_ROOT, "auto-save")
            os.makedirs(bdir, exist_ok=True)
            try:
                old_doc = self._read_saved_doc(slot)
                with open(os.path.join(bdir, f"{ts}_{slot_label(slot)}_before.prst"), "wb") as f:
                    f.write(old_doc.to_bytes())
            except Exception:
                pass
            # Send name update first if active slot matches
            name_val = bytearray(20)
            struct.pack_into("<H", name_val, 0, slot)
            name_b = clean.encode("ascii")
            name_val[4 : 4 + len(name_b)] = name_b
            self.midi.write_records([(0x2003, bytes(name_val))])
            self._wait_idle()
            self._last_admission_key = None
            self._remember_preset_name(slot, clean)
            return self.get_full_state()

    def set_general(self, name: str | None = None, volume: int | None = None, tempo: int | None = None) -> dict:
        if self.offline_mode and self.offline_doc is not None:
            if name is not None:
                clean = name.strip()
                if not (1 <= len(clean) <= 16) or any(ord(c) < 32 or ord(c) > 126 for c in clean):
                    raise ValueError("Nombre inválido (1–16 caracteres ASCII).")
                self.offline_doc.patch_general_local(name=clean)
            if volume is not None:
                self.offline_doc.patch_general_local(volume=max(0, min(100, int(volume))))
            if tempo is not None:
                self.offline_doc.patch_general_local(tempo=max(40, min(250, int(tempo))))
            return self._build_offline_payload()
        with self.midi.lock:
            doc = self.last_preset or self._read_active_doc()
            if name is not None:
                clean = name.strip()
                if not (1 <= len(clean) <= 16) or any(ord(c) < 32 or ord(c) > 126 for c in clean):
                    raise ValueError("Nombre inválido (1–16 caracteres ASCII).")
                v = bytearray(20)
                struct.pack_into("<H", v, 0, doc.index)
                nb = clean.encode("ascii")
                v[4 : 4 + len(nb)] = nb
                self.midi.write_records([(0, bytes(4)), (7, bytes(v))])
                doc.patch_general_local(name=clean)
            if volume is not None:
                vol = max(0, min(100, int(volume)))
                self.midi.write_records([(0, bytes(4)), (6, struct.pack("<HH", 0, vol))])
                doc.patch_general_local(volume=vol)
            if tempo is not None:
                tmp = max(40, min(250, int(tempo)))
                self.midi.write_records([(0, bytes(4)), (6, struct.pack("<HH", 1, tmp))])
                doc.patch_general_local(tempo=tmp)
            self.last_preset = doc
            return self._build_state_payload(doc, self.last_chain, self.last_scene_info)

    def set_bypass(self, module: int, enabled: bool) -> dict:
        if not (0 <= module <= 10):
            raise ValueError("Módulo fuera de rango (0..10).")
        if self.offline_mode and self.offline_doc is not None:
            self.offline_doc.patch_bypass_local(module, enabled)
            return self._build_offline_payload()
        with self.midi.lock:
            doc = self.last_preset or self._read_active_doc()
            val = bytes([module, 1 if enabled else 0, 0, 0])
            self.midi.write_records([(0, bytes(4)), (0x15, val)])
            doc.patch_bypass_local(module, enabled)
            self.last_preset = doc
            return self._build_state_payload(doc, self.last_chain, self.last_scene_info)

    def set_param(self, module: int, param_slot: int, value: float) -> dict:
        if not (0 <= module <= 10 and 0 <= param_slot <= 14):
            raise ValueError("Módulo o parámetro fuera de rango.")
        if not math.isfinite(value):
            raise ValueError("Valor no finito.")
        if self.offline_mode and self.offline_doc is not None:
            self.offline_doc.patch_param_local(module, param_slot, float(value))
            self._build_offline_payload()
            return {"ok": True, "module": module, "slot": param_slot, "value": float(value), "uiRevision": self.ui_revision}
        with self.midi.lock:
            doc = self.last_preset or self._read_active_doc()
            code = doc.get_effect(module)["code"]
            val = struct.pack("<BBHIf", module, param_slot, 0, code, float(value))
            self.midi.write_records([(0, bytes(4)), (5, val)])
            doc.patch_param_local(module, param_slot, float(value))
            self._build_state_payload(doc, self.last_chain, self.last_scene_info)
            return {"ok": True, "module": module, "slot": param_slot, "value": float(value), "uiRevision": self.ui_revision}

    def set_algorithm(self, module: int, family: int, ordinal: int) -> dict:
        if not (0 <= module <= 10 and 0 <= family <= 11):
            raise ValueError("Módulo o familia fuera de rango.")
        if self.offline_mode and self.offline_doc is not None:
            new_code = self.catalog.wire_code(module, family, ordinal)
            new_ident = self.catalog.identity(module, new_code)
            if new_ident["family"] == 11 and not new_ident["isNone"]:
                for m in range(11):
                    if m == module:
                        continue
                    old_id = self.catalog.identity(m, self.offline_doc.get_effect(m)["code"])
                    if old_id["family"] == 11 and not old_id["isNone"]:
                        self.offline_doc.patch_algorithm_local(m, self.catalog.wire_code(m, 11, 32), [])
            alg = self.catalog.find_algorithm(module, new_code)
            self.offline_doc.patch_algorithm_local(module, new_code, alg.get("parameters", []) if alg else [])
            return self._build_offline_payload()
        with self.midi.lock:
            if self.auto_cab_match:
                self.set_auto_cab_match(False)

            doc = self.last_preset or self._read_active_doc()
            new_code = self.catalog.wire_code(module, family, ordinal)
            new_ident = self.catalog.identity(module, new_code)

            # Enforce single-NAM limit: if activating a NAM in a different slot, release old NAM slot first
            if new_ident["family"] == 11 and not new_ident["isNone"]:
                for m in range(11):
                    if m == module:
                        continue
                    old_id = self.catalog.identity(m, doc.get_effect(m)["code"])
                    if old_id["family"] == 11 and not old_id["isNone"]:
                        none_nam = self.catalog.wire_code(m, 11, 32)
                        rel_val = struct.pack("<BBHI", m, 0, 0, none_nam)
                        self.midi.write_records([(0, bytes(4)), (0x16, rel_val)])
                        self._wait_idle()

            sel_val = struct.pack("<BBHI", module, 0, 0, new_code)
            self.midi.write_records([(0, bytes(4)), (0x16, sel_val)])
            self._wait_idle()
            return self._get_fast_state()

    def set_chain_order(self, order: list[int]) -> dict:
        if sorted(order) != list(range(11)):
            raise ValueError("La cadena debe contener exactamente los 11 bloques (0..10).")
        if self.offline_mode and self.offline_doc is not None:
            self.offline_doc.patch_chain_local(order)
            return self._build_offline_payload()
        with self.midi.lock:
            doc = self._read_active_doc()
            rec_val = bytearray(doc.get_chain_record_value())
            if self.last_chain and self.last_chain.get("enabled"):
                rec_val[2] = int(self.last_chain["start"]) & 0x0F
                rec_val[3] = int(self.last_chain["end"]) & 0x0F
            rec_val[4:15] = bytes(order)
            self.midi.write_records([(0, bytes(4)), (8, bytes(rec_val))])
            self._wait_idle()
            doc.patch_chain_local(order)
            self.last_preset = doc
            return self._build_state_payload(doc, self.last_chain, self.last_scene_info)

    def set_dual_chain(
        self,
        enabled: bool,
        start: int,
        split: int,
        end: int,
        blend: float,
        align: int,
        inverted: bool,
    ) -> dict:
        if not (0 <= start <= split <= end <= 11):
            raise ValueError("Los cortes Start <= Split <= End deben estar entre 0 y 11.")
        if not (0.0 <= blend <= 100.0):
            raise ValueError("Blend debe estar entre 0 y 100.")
        if not (-32 <= align <= 32):
            raise ValueError("Align debe estar entre -32 y +32 samples.")
        if self.offline_mode and self.offline_doc is not None:
            self.offline_doc.patch_dual_chain_local(enabled, start, split, end, blend, align, inverted)
            self.offline_chain = {
                "enabled": enabled,
                "start": start,
                "split": split,
                "end": end,
                "blend": round(float(blend), 1),
                "align": int(align),
                "inverted": bool(inverted),
                "panA": int(self.offline_chain.get("panA", 0)),
                "panB": int(self.offline_chain.get("panB", 0)),
                "panActive": bool(enabled),
                "branchPanSupported": True,
                "revision": 0,
            }
            return self._build_offline_payload()
        if not self.supports(8):
            raise RuntimeError("Este firmware no expone el servicio USB de Dual Chain.")
        with self.midi.lock:
            cur = self._read_chain_usb()
            if cur is None:
                raise IOError("No se pudo leer el estado actual de Dual Chain.")
            blend_u = struct.unpack("<I", struct.pack("<f", float(blend)))[0]
            align_u = struct.unpack("<I", struct.pack("<i", int(align)))[0]
            body = struct.pack(
                "<7I",
                1 if enabled else 0,
                start,
                split,
                end,
                blend_u,
                align_u,
                1 if inverted else 0,
            )
            payload = body + struct.pack("<I", crc32_bytes(body))
            st, _, _, _, reply_p = self.midi.mxe_request(1, 1, revision=cur["revision"], payload=payload)
            if st == 4:
                time.sleep(0.06)
                self._wait_idle()
                cur2 = self._read_chain_usb()
                if cur2 is not None:
                    st, _, _, _, reply_p = self.midi.mxe_request(1, 1, revision=cur2["revision"], payload=payload)
            if st != 0:
                hint = " (revisá si el DSP o un cambio de Escena estaba en curso, o si los cortes chocan con el FX Loop)" if st == 4 else ""
                raise IOError(f"Dual Chain rechazado por la GP-200 (status={st}){hint}.")
            self._wait_idle()
            doc = self._read_active_doc()
            self.last_preset = doc
            chain = self._read_chain_usb() or doc.extract_dual_chain_local()
            self.last_chain = chain
            pan = self._read_branch_pan_usb(doc.index) if (chain and chain.get("enabled") and self.supports(4096)) else None
            self.last_branch_pan = pan
            return self._build_state_payload(doc, chain, self.last_scene_info, pan=pan)

    def set_dual_chain_move(
        self,
        order: list[int],
        start: int,
        split: int,
        end: int,
        blend: float,
        align: int,
        inverted: bool,
    ) -> dict:
        """Atomic Dual Chain cuts + chain order commit following exact MX42 LiveEditing order."""
        if sorted(order) != list(range(11)):
            raise ValueError("La cadena debe contener exactamente los 11 bloques (0..10).")
        if not (0 <= start <= split <= end <= 11):
            raise ValueError("Los cortes Start <= Split <= End deben estar entre 0 y 11.")
        if self.offline_mode and self.offline_doc is not None:
            self.offline_doc.patch_chain_local(order)
            self.offline_doc.patch_dual_chain_local(True, start, split, end, blend, align, inverted)
            self.offline_chain = {
                "enabled": True,
                "start": start,
                "split": split,
                "end": end,
                "blend": round(float(blend), 1),
                "align": int(align),
                "inverted": bool(inverted),
                "panA": int(self.offline_chain.get("panA", 0)),
                "panB": int(self.offline_chain.get("panB", 0)),
                "panActive": True,
                "branchPanSupported": True,
                "revision": 0,
            }
            return self._build_offline_payload()
        if not self.supports(8):
            raise RuntimeError("Este firmware no expone el servicio USB de Dual Chain.")
        with self.midi.lock:
            cur = self._read_chain_usb()
            if cur is None:
                raise IOError("No se pudo leer el estado actual de Dual Chain.")
            cuts_changed = (
                not cur.get("enabled")
                or cur.get("start") != start
                or cur.get("split") != split
                or cur.get("end") != end
                or round(float(cur.get("blend", 0.5)), 2) != round(float(blend), 2)
                or int(cur.get("align", 0)) != int(align)
                or bool(cur.get("inverted", False)) != bool(inverted)
            )
            # 1. Apply MX42 CHAIN cuts FIRST (matches Goaltoday LiveEditing.ApplyCore order!)
            if cuts_changed:
                blend_u = struct.unpack("<I", struct.pack("<f", float(blend)))[0]
                align_u = struct.unpack("<I", struct.pack("<i", int(align)))[0]
                body = struct.pack(
                    "<7I",
                    1,
                    start,
                    split,
                    end,
                    blend_u,
                    align_u,
                    1 if inverted else 0,
                )
                payload = body + struct.pack("<I", crc32_bytes(body))
                st, _, _, _, _ = self.midi.mxe_request(1, 1, revision=cur["revision"], payload=payload)
                if st == 4:
                    time.sleep(0.06)
                    self._wait_idle()
                    cur2 = self._read_chain_usb()
                    if cur2 is not None:
                        st, _, _, _, _ = self.midi.mxe_request(1, 1, revision=cur2["revision"], payload=payload)
                if st != 0:
                    hint = " (el firmware rechazó el cambio de cortes en este estado)" if st == 4 else ""
                    raise IOError(f"Dual Chain rechazado por la GP-200 (status={st}){hint}.")
                self._wait_idle()

            # 2. Apply Record 8 chain order AFTER cuts, preserving the exact Start/End bytes!
            doc = self._read_active_doc()
            if doc.chain != order:
                rec_val = bytearray(doc.get_chain_record_value())
                rec_val[2] = start & 0x0F
                rec_val[3] = end & 0x0F
                rec_val[4:15] = bytes(order)
                self.midi.write_records([(0, bytes(4)), (8, bytes(rec_val))])
                self._wait_idle()
                doc.patch_chain_local(order)

            self.last_preset = doc
            chain = self._read_chain_usb() or {
                **cur,
                "enabled": True,
                "start": start,
                "split": split,
                "end": end,
            }
            self.last_chain = chain
            return self._build_state_payload(doc, chain, self.last_scene_info, pan=self.last_branch_pan)

    def set_branch_pan(self, branch: int, value: int) -> dict:
        """Goaltoday Firmware v0.8: Individual Pan A (branch=0) / Pan B (branch=1), -100..+100."""
        if branch not in (0, 1):
            raise ValueError("Rama inválida (0 = Chain A, 1 = Chain B).")
        val = int(value)
        if not (-100 <= val <= 100):
            raise ValueError("Pan A/B debe estar entre -100 (L) y +100 (R).")
        if self.offline_mode and self.offline_doc is not None:
            if not self.offline_chain.get("enabled"):
                raise RuntimeError("Activá Dual Chain antes de ajustar Pan A/B.")
            self.offline_chain["panA" if branch == 0 else "panB"] = val
            return self._build_offline_payload()
        if not self.supports(4096):
            raise RuntimeError("Tu firmware actual no expone Pan A/B (requiere Goaltoday Custom Firmware v0.8+).")
        with self.midi.lock:
            doc = self._read_active_doc()
            self.last_preset = doc
            slot = doc.index
            payload = struct.pack("<BBbB", slot & 0xFF, branch & 0xFF, val, 0)
            st, rev, a0, a1, p = self.midi.mxe_request(1, 3, payload=payload)
            if st != 0 or len(p) != 4 or p[3] != 0 or a0 != 0 or a1 != 0 or rev != 0:
                raise IOError(f"Pan A/B rechazado por la GP-200 (status={st}).")
            ack_slot, ack_a, ack_b, _ = struct.unpack("<BbbB", p)
            actual = self._read_branch_pan_usb(slot)
            if (
                actual is None
                or ack_slot != slot
                or (ack_a if branch == 0 else ack_b) != val
                or (actual["panA"] if branch == 0 else actual["panB"]) != val
            ):
                raise IOError("No se pudo confirmar el cambio de Pan A/B en la GP-200.")
            return self._build_state_payload(doc, self.last_chain, self.last_scene_info, pan=actual)

    @staticmethod
    def _build_replacement_records(slot: int, doc: PresetDocument) -> list[tuple[int, bytes]]:
        recs = list(doc.snapshot_records())
        out_recs: list[tuple[int, bytes]] = []
        ctrls: dict[int, bytes] = {}
        for rtype, val in recs:
            buf = bytearray(val)
            if rtype in (2, 8):
                struct.pack_into("<H", buf, 0, slot & 0xFFFF)
            if rtype == 15:
                ctrls[buf[0]] = bytes(buf)
                continue
            out_recs.append((rtype, bytes(buf)))
        for idx in range(8):
            if idx in ctrls:
                out_recs.append((15, ctrls[idx]))
            else:
                blank = bytearray(8)
                blank[0] = idx
                out_recs.append((15, bytes(blank)))
        ctx = struct.pack("<BBH", 1, 0, slot & 0xFFFF)
        rng = struct.pack("<HH", slot & 0xFFFF, slot & 0xFFFF)
        return [(0, ctx), (1, rng)] + out_recs

    @classmethod
    def _patch_scene_snapshot_loop(cls, snap: bytes, pan_word: int, loop_word: int) -> bytes:
        """Matches Goaltoday Mx42SceneSnapshot.WithLoopRouting(pan, loop)."""
        patched = bytearray(snap)
        has_base = struct.unpack_from("<I", patched, 32)[0] == 1
        states = [3480]  # SceneLayout.LiveWords
        if has_base:
            states.append(2816)  # SceneLayout.BaseWords
        for st_off in states:
            struct.pack_into("<I", patched, st_off + 13 * 4, pan_word & 0xFFFFFFFF)
            struct.pack_into("<I", patched, st_off + (15 + 13) * 4, loop_word & 0xFFFFFFFF)
        new_crc = cls._scene_snapshot_crc(bytes(patched))
        struct.pack_into("<I", patched, 36, new_crc)
        return bytes(patched)

    def set_chain_fx_loop(
        self,
        mode: str,
        send_group: int = 2,
        send_rank: int = 0,
        ret_group: int = 2,
        ret_rank: int = 0,
    ) -> dict:
        """Goaltoday Firmware v0.8: Concurrent CHAIN + FX Loop (Series / Parallel / Off) with SEND & RETURN endpoints."""
        if self.offline_mode and self.offline_doc is not None:
            if not self.offline_chain.get("enabled"):
                raise RuntimeError("Activá Dual Chain antes de configurar CHAIN + FX Loop.")
            self.offline_doc.patch_chain_fx_local(
                mode=mode,
                send_group=int(send_group),
                send_rank=int(send_rank),
                ret_group=int(ret_group),
                ret_rank=int(ret_rank),
                start=int(self.offline_chain["start"]),
                split=int(self.offline_chain["split"]),
                end=int(self.offline_chain["end"]),
            )
            return self._build_offline_payload()
        if not self.connected:
            raise RuntimeError("Conectá la GP-200 para aplicar CHAIN + FX Loop.")
        with self.midi.lock:
            latest = self._read_active_doc()
            slot = latest.index
            cur_chain = self._read_chain_usb() or latest.extract_dual_chain_local()
            if latest.fx_loop_mode < 0x80 and cur_chain and cur_chain.get("enabled"):
                self._wait_idle()
                latest = self._read_active_doc()
            if latest.fx_loop_mode < 0x80 and not (cur_chain and cur_chain.get("enabled")):
                raise RuntimeError("Activá Dual Chain en el preset antes de usar CHAIN + FX Loop.")

            st_cut = int(cur_chain["start"])
            sp_cut = int(cur_chain["split"])
            en_cut = int(cur_chain["end"])
            sg = max(0, min(3, int(send_group)))
            rg = max(0, min(3, int(ret_group)))
            sr = max(0, min(chain_fx_group_len(st_cut, sp_cut, en_cut, sg), int(send_rank)))
            rr = max(0, min(chain_fx_group_len(st_cut, sp_cut, en_cut, rg), int(ret_rank)))

            desired = chain_fx_encode(
                mode=mode,
                send_group=sg,
                send_rank=sr,
                ret_group=rg,
                ret_rank=rr,
                start=st_cut,
                split=sp_cut,
                end=en_cut,
            )
            # Preflight backup before touching stored slot / scenes
            ts = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
            bdir = os.path.join(BACKUP_ROOT, "chain-fx-loop", f"{ts}_{slot_label(slot)}")
            os.makedirs(bdir, exist_ok=True)
            try:
                stored_before = self._read_saved_doc(slot)
                with open(os.path.join(bdir, "stored-before.prst"), "wb") as f:
                    f.write(stored_before.to_bytes())
            except Exception:
                pass
            with open(os.path.join(bdir, "working-before.prst"), "wb") as f:
                f.write(latest.to_bytes())

            snap_before = None
            snap_mode_before = None
            orig_global_24 = None
            if self.supports(16):
                try:
                    snap_before, _ = self._read_full_scene_snapshot_bytes()
                    snap_mode_before = struct.unpack_from("<I", snap_before, 20)[0]
                    with open(os.path.join(bdir, "scenes-before.bin"), "wb") as f:
                        f.write(snap_before)
                except Exception:
                    snap_before = None
            try:
                st_recs = self._read_state_records()
                orig_global_24 = parse_state_records(st_recs)["globalsMap"].get(24)
            except Exception:
                orig_global_24 = None

            # Patch RoutingWord(1) on active preset copy and write full preset to slot
            latest.set_routing_word(1, desired)
            repl_records = self._build_replacement_records(slot, latest)
            self.midi.write_records(repl_records)
            time.sleep(0.18)

            # Reload slot into active RAM so DSP adopts new CHAIN + FX Loop routing
            self.midi.write_records([(0x1008, struct.pack("<HH", 0, slot))])
            self._wait_idle()

            # Preserve Scenes bank + updated pan/loop words if supported
            if snap_before is not None and self.supports(32):
                snap_presence = struct.unpack_from("<I", snap_before, 24)[0] if len(snap_before) >= 28 else 0
                try:
                    patched_snap = self._patch_scene_snapshot_loop(
                        snap_before,
                        pan_word=latest.routing_word(0),
                        loop_word=desired,
                    )
                    _, live_rev = self._read_full_scene_snapshot_bytes()
                    st, _, _, token, _ = self.midi.mxe_request(2, 2, revision=live_rev, arg0=len(patched_snap))
                    if st == 0 and token != 0:
                        for off in range(0, len(patched_snap), self.max_chunk):
                            part = patched_snap[off : off + self.max_chunk]
                            cst, _, _, _, _ = self.midi.mxe_request(
                                2, 3, revision=live_rev, arg0=off, arg1=token, payload=part
                            )
                            if cst != 0:
                                raise IOError(f"Error restaurando Escenas tras CHAIN+FX (offset {off}, status={cst}).")
                        mst, _, _, _, _ = self.midi.mxe_request(2, 4, revision=live_rev, arg0=0, arg1=token)
                        if mst != 0:
                            raise IOError(f"Commit de Escenas tras CHAIN+FX rechazado (status={mst}).")
                        self._wait_idle()
                    try:
                        restored_snap, _ = self._read_full_scene_snapshot_bytes()
                        restored_mode = struct.unpack_from("<I", restored_snap, 20)[0]
                        if restored_mode == 3 and snap_mode_before is not None and snap_mode_before != 3:
                            self._scene_mailbox(slot, latest.get_effect(10)["code"], 1)
                            self._wait_idle()
                    except Exception:
                        pass
                except Exception:
                    if snap_presence != 0:
                        raise
                if orig_global_24 is not None:
                    try:
                        cur_g24 = parse_state_records(self._read_state_records())["globalsMap"].get(24)
                        if cur_g24 != orig_global_24:
                            self.midi.write_records([(0x1008, struct.pack("<Hh", 24, int(orig_global_24)))])
                            time.sleep(0.06)
                    except Exception:
                        pass

            # Verify readback matches desired word
            final_doc = self._read_active_doc()
            saved_doc = self._read_saved_doc(slot)
            if desired == 0:
                ok_active = not chain_fx_decode(final_doc.routing_word(1))["enabled"]
                ok_saved = not chain_fx_decode(saved_doc.routing_word(1))["enabled"]
            else:
                ok_active = final_doc.routing_word(1) == desired
                ok_saved = saved_doc.routing_word(1) == desired
            if not (ok_active and ok_saved):
                raise IOError(
                    f"La lectura posterior de CHAIN + FX Loop no coincide con lo enviado. Respaldo en: {bdir}"
                )
            self._last_admission_key = None
            self.last_preset = final_doc
            final_chain = self._read_chain_usb() or final_doc.extract_dual_chain_local()
            self.last_chain = final_chain
            pan = self._read_branch_pan_usb(slot) if self.supports(4096) else None
            self.last_branch_pan = pan
            return self._build_state_payload(final_doc, final_chain, self.last_scene_info, pan=pan)

    def scene_action(self, action: str, scene_index: int | None = None) -> dict:
        if self.offline_mode:
            raise RuntimeError("Las Escenas solo están disponibles con la GP-200 conectada en vivo.")
        if not self.dev_path:
            self.connect()
        if not self.supports(16):
            raise RuntimeError("El firmware no soporta Escenas por USB.")
        with self.midi.lock:
            # Always read fresh active preset so slot & module-10 code match hardware even after footswitch changes
            doc = self._read_active_doc()
            self.last_preset = doc
            vol_code = doc.get_effect(10)["code"]

            def ensure_scenes_enabled() -> int:
                cur_code = self._scene_mailbox(doc.index, vol_code, 0)
                if cur_code == 4:
                    cur_code = self._scene_mailbox(doc.index, vol_code, 2)
                    self._wait_idle()
                    if cur_code == 4:
                        raise IOError("La GP-200 no confirmó activar el Modo Escenas.")
                return cur_code

            if action == "off":
                code = self._scene_mailbox(doc.index, vol_code, 1)
                self._wait_idle()
                if code != 4:
                    # Retry once after cooldown in case firmware was still settling from a previous scene command
                    self._scene_cooldown(0.55)
                    code = self._scene_mailbox(doc.index, vol_code, 1)
                    self._wait_idle()
                if code != 4:
                    raise IOError(f"La GP-200 no confirmó apagar Escenas (status={code}).")
                doc = self._read_active_doc()
                self.last_preset = doc
                scene_info = self._scene_info_from_code(code)
                return self._build_state_payload(doc, self.last_chain, scene_info)

            elif action == "on":
                code = self._scene_mailbox(doc.index, vol_code, 2)
                self._wait_idle()
                if code == 4:
                    raise IOError("La GP-200 no confirmó activar Escenas.")
                doc = self._read_active_doc()
                self.last_preset = doc
                scene_info = self._scene_info_from_code(code)
                return self._build_state_payload(doc, self.last_chain, scene_info)

            elif action == "capture":
                if scene_index not in (0, 1, 2, 3):
                    raise ValueError("Escena debe ser 0..3 (A..D).")
                ensure_scenes_enabled()
                code = self._scene_mailbox(doc.index, vol_code, 7 + scene_index)
                self._wait_idle()
                if code != scene_index:
                    raise IOError(f"La GP-200 no confirmó la captura en Escena {'ABCD'[scene_index]} (status={code}).")
                doc = self._read_active_doc()
                self.last_preset = doc
                scene_info = self._scene_info_from_code(code)
                return self._build_state_payload(doc, self.last_chain, scene_info)

            elif action == "recall":
                if scene_index not in (0, 1, 2, 3):
                    raise ValueError("Escena debe ser 0..3 (A..D).")
                ensure_scenes_enabled()
                code = self._scene_mailbox(doc.index, vol_code, 3 + scene_index)
                self._wait_idle()
                if code != scene_index:
                    raise IOError(f"La GP-200 no confirmó el cambio a Escena {'ABCD'[scene_index]} (status={code}).")
                doc = self._read_active_doc()
                self.last_preset = doc
                scene_info = self._scene_info_from_code(code)
                return self._build_state_payload(doc, self.last_chain, scene_info)

            elif action == "base":
                if not self.supports(64):
                    raise RuntimeError("Recall BASE no soportado por este firmware.")
                cur_code = ensure_scenes_enabled()
                if cur_code == 5:
                    # Already in BASE — avoid firmware status=6 rejection when BASE is already active
                    doc = self._read_active_doc()
                    self.last_preset = doc
                    return self._build_state_payload(doc, self.last_chain, self._scene_info_from_code(5))
                self._scene_cooldown()
                st, rev, _, _, _ = self.midi.mxe_request(2, 0)
                if st != 0:
                    raise IOError(f"No se pudo leer revisión de escena (status={st}).")
                st2, _, _, _, _ = self.midi.mxe_request(2, 5, revision=rev)
                if st2 == 6:
                    # Firmware returns status=6 when no BASE snapshot is stored yet for this preset topology;
                    # fall back gracefully by toggling off/on scenes so user returns cleanly to BASE!
                    self._scene_cooldown(0.52)
                    self._scene_mailbox(doc.index, vol_code, 1)
                    self._wait_idle()
                    self._scene_cooldown(0.52)
                    code = self._scene_mailbox(doc.index, vol_code, 2)
                    self._wait_idle()
                    doc = self._read_active_doc()
                    self.last_preset = doc
                    return self._build_state_payload(doc, self.last_chain, self._scene_info_from_code(code if code != 4 else 5))
                if st2 != 0:
                    raise IOError(f"Recall BASE rechazado (status={st2}).")
                self._last_scene_cmd_at = time.monotonic()
                self._wait_idle()
                code = self._scene_mailbox(doc.index, vol_code, 0)
                doc = self._read_active_doc()
                self.last_preset = doc
                scene_info = self._scene_info_from_code(code if code != 4 else 5)
                return self._build_state_payload(doc, self.last_chain, scene_info)

            else:
                raise ValueError(f"Acción de escena desconocida: {action}")

    def get_scene_footswitches(self) -> dict:
        with self.midi.lock:
            return self.midi.sfu_exchange(op=0)

    def set_scene_footswitch(self, slot: int, action: int) -> dict:
        if not (0 <= slot <= 15 and 0 <= action <= 31):
            raise ValueError("Slot (0..15) o acción (0..31) fuera de rango.")
        with self.midi.lock:
            cur = self.midi.sfu_exchange(op=0)
            if cur["status"] != 0:
                raise IOError("No se pudo leer tabla SFU1 antes de editar.")
            ack = self.midi.sfu_exchange(op=1, slot=slot, action=action, revision=cur["revision"])
            if ack["status"] != 0:
                raise IOError(f"Asignación de footswitch rechazada (status={ack['status']}).")
            return self.midi.sfu_exchange(op=0)

    # --- NAM A2 Lite 32 slots ---
    def list_nam_slots(self) -> list[dict]:
        if not self.dev_path:
            self.connect()
        if not self.supports(512):
            raise RuntimeError("Este firmware no soporta subida directa de NAM por USB.")
        with self.midi.lock:
            slots = []
            raw_names = []
            for s in range(32):
                st, rev, sz, flags, p = self.midi.mxe_request(5, 0, arg0=s)
                if st != 0 or sz != NAM_RECORD_SIZE:
                    raise IOError(f"Error leyendo info NAM slot {s+1} (status={st}).")
                nm = self.catalog.parse_nam_header(p, s)
                raw_names.append(nm)
                reason = (
                    "seleccionado en preset"
                    if (flags & 1)
                    else ("aún cargado" if (flags & 2) else ("GP-200 ocupada" if (flags & 4) else "disponible"))
                )
                slots.append(
                    {
                        "index": s,
                        "slotLabel": f"NAM {s+1:02d}",
                        "name": nm,
                        "used": bool(nm),
                        "revision": rev,
                        "flags": flags,
                        "canLoad": flags == 0,
                        "reason": reason,
                    }
                )
            self.catalog.set_nam_names(raw_names)
            self.nam_slots_cache = slots
            return slots

    def upload_nam(self, slot: int, name: str, nam_json_bytes: bytes) -> dict:
        slot = int(slot)
        if not (0 <= slot <= 31):
            raise ValueError("Slot NAM inválido (debe ser 0..31).")
        if not self.supports(512) or not self.supports(1024):
            raise RuntimeError("El firmware no expone NamUpload + NamRecovery.")
        weights = self.catalog.parse_nam_a2_lite(nam_json_bytes)
        record = self.catalog.build_nam_record(slot, name, weights)
        rec_crc = crc32_bytes(record)

        with self.midi.lock:
            doc = self._read_active_doc()
            target_code = 0xEA0B0000 | slot
            if any(doc.get_effect(m)["code"] == target_code for m in range(11)):
                raise RuntimeError(
                    f"El slot NAM {slot+1:02d} está seleccionado en el preset activo (incluso si está en bypass). "
                    "Elegí otro modelo o slot antes de sobrescribirlo."
                )

            st, info_rev, sz, flags, _ = self.midi.mxe_request(5, 0, arg0=slot)
            if st != 0 or sz != NAM_RECORD_SIZE or flags != 0:
                raise RuntimeError(f"El slot NAM {slot+1:02d} no está libre para escritura (status={st}, flags={flags}).")

            # Backup previous slot contents to disk before touching flash
            prev = bytearray(NAM_RECORD_SIZE)
            for off in range(0, NAM_RECORD_SIZE, self.max_chunk):
                rst, rrev, ra0, ra1, rp = self.midi.mxe_request(5, 5, revision=info_rev, arg0=slot, arg1=off)
                if rst != 0 or rrev != info_rev or ra0 != slot or ra1 != off:
                    raise IOError("Falló el backup previo del slot NAM. No se inició la subida.")
                prev[off : off + len(rp)] = rp
            ts = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
            bdir = os.path.join(BACKUP_ROOT, "NAM")
            os.makedirs(bdir, exist_ok=True)
            backup_file = os.path.join(bdir, f"{ts}_NAM{slot+1:02d}_prev.bin")
            with open(backup_file, "wb") as f:
                f.write(prev)

            # BEGIN
            bst, brev, ba0, token, _ = self.midi.mxe_request(5, 1, revision=info_rev, arg0=slot, arg1=NAM_RECORD_SIZE)
            if bst != 0 or brev != info_rev or ba0 != NAM_RECORD_SIZE or token == 0:
                raise IOError(f"NAM BEGIN rechazado (status={bst}).")

            # CHUNKS
            for off in range(0, NAM_RECORD_SIZE, self.max_chunk):
                part = record[off : off + self.max_chunk]
                cst, crev, ca0, ca1, _ = self.midi.mxe_request(
                    5, 2, revision=info_rev, arg0=off, arg1=token, payload=part
                )
                if cst != 0 or crev != info_rev or ca0 != off + len(part) or ca1 != token:
                    raise IOError(f"NAM CHUNK rechazado en offset {off} (status={cst}).")

            # COMMIT (single shot, 15s timeout, NO automatic retry)
            mst, mrev, ma0, ma1, mp = self.midi.mxe_request(
                5, 3, revision=info_rev, arg0=slot, arg1=token, timeout=15.0
            )
            if mst != 0 or mrev != rec_crc or ma0 != NAM_RECORD_SIZE or ma1 != slot or mp != record[:64]:
                raise IOError(
                    f"NAM COMMIT no confirmó el registro exacto (status={mst}). No repitas la subida sin refrescar primero."
                )

            # READBACK VERIFICATION
            verify = bytearray(NAM_RECORD_SIZE)
            for off in range(0, NAM_RECORD_SIZE, self.max_chunk):
                vst, vrev, va0, va1, vp = self.midi.mxe_request(5, 5, revision=rec_crc, arg0=slot, arg1=off)
                if vst != 0 or vrev != rec_crc or va0 != slot or va1 != off:
                    raise IOError("Error en verificación readback del NAM.")
                verify[off : off + len(vp)] = vp
            if bytes(verify) != record:
                raise IOError("La lectura posterior (readback) del NAM difiere. Revisá el slot.")

            self._refresh_nam_names()
            return {
                "ok": True,
                "slot": slot,
                "name": name.strip(),
                "crc": f"0x{rec_crc:08X}",
                "backupFile": backup_file,
                "slots": self.list_nam_slots(),
            }

    def _read_nam_record_locked(self, slot: int) -> tuple[str, int, int, bytes]:
        """Read complete 7,548-byte NAM record from GP-200 (caller holds self.midi.lock)."""
        if not (0 <= slot <= 31):
            raise ValueError("Slot NAM fuera de rango (0..31).")
        st, info_rev, sz, flags, hdr = self.midi.mxe_request(5, 0, arg0=slot)
        if st != 0 or sz != NAM_RECORD_SIZE:
            raise IOError(f"No se pudo leer info del slot NAM {slot+1:02d} (status={st}).")
        cur_name = self.catalog.parse_nam_header(hdr, slot)
        buf = bytearray(NAM_RECORD_SIZE)
        for off in range(0, NAM_RECORD_SIZE, self.max_chunk):
            rst, rrev, ra0, ra1, rp = self.midi.mxe_request(5, 5, revision=info_rev, arg0=slot, arg1=off)
            if rst != 0 or rrev != info_rev or ra0 != slot or ra1 != off:
                raise IOError(f"Error leyendo slot NAM {slot+1:02d} en offset {off} (status={rst}).")
            buf[off : off + len(rp)] = rp
        return cur_name, info_rev, flags, bytes(buf)

    def rename_nam_slot(self, slot: int, name: str) -> dict:
        """Goaltoday Firmware v0.8: Rename an installed NAM slot safely with backup & full readback verification."""
        if not self.supports(512) or not self.supports(1024):
            raise RuntimeError("El firmware no expone NamUpload + NamRecovery.")
        clean_name = name.strip()
        if not (0 <= slot <= 31):
            raise ValueError("Slot NAM fuera de rango (0..31).")
        with self.midi.lock:
            doc = self._read_active_doc()
            target_code = 0xEA0B0000 | slot
            if any(doc.get_effect(m)["code"] == target_code for m in range(11)):
                raise RuntimeError(
                    f"El slot NAM {slot+1:02d} está seleccionado en el preset activo (incluso si está en bypass). "
                    "Elegí otro modelo antes de renombrarlo."
                )
            cur_name, info_rev, flags, prev = self._read_nam_record_locked(slot)
            if flags != 0:
                raise RuntimeError(
                    f"El slot NAM {slot+1:02d} está en uso o en transición (flags={flags}); no se renombró."
                )
            if not cur_name:
                raise RuntimeError(f"El slot NAM {slot+1:02d} está vacío.")
            record = self.catalog.rename_nam_record(prev, slot, clean_name)
            if record == prev:
                raise ValueError("El NAM ya tiene exactamente ese nombre.")
            rec_crc = crc32_bytes(record)

            ts = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
            bdir = os.path.join(BACKUP_ROOT, "NAM")
            os.makedirs(bdir, exist_ok=True)
            backup_file = os.path.join(bdir, f"{ts}_NAM{slot+1:02d}_rename_prev.bin")
            with open(backup_file, "wb") as f:
                f.write(prev)

            # BEGIN
            bst, brev, ba0, token, _ = self.midi.mxe_request(5, 1, revision=info_rev, arg0=slot, arg1=NAM_RECORD_SIZE)
            if bst != 0 or brev != info_rev or ba0 != NAM_RECORD_SIZE or token == 0:
                raise IOError(f"NAM BEGIN (renombrado) rechazado (status={bst}).")

            # CHUNKS
            for off in range(0, NAM_RECORD_SIZE, self.max_chunk):
                part = record[off : off + self.max_chunk]
                cst, crev, ca0, ca1, _ = self.midi.mxe_request(
                    5, 2, revision=info_rev, arg0=off, arg1=token, payload=part
                )
                if cst != 0 or crev != info_rev or ca0 != off + len(part) or ca1 != token:
                    raise IOError(f"NAM CHUNK (renombrado) rechazado en offset {off} (status={cst}).")

            # COMMIT (single shot, 15s timeout, NO automatic retry)
            mst, mrev, ma0, ma1, mp = self.midi.mxe_request(
                5, 3, revision=info_rev, arg0=slot, arg1=token, timeout=15.0
            )
            if mst != 0 or mrev != rec_crc or ma0 != NAM_RECORD_SIZE or ma1 != slot or mp != record[:64]:
                raise IOError(
                    f"NAM COMMIT (renombrado) no confirmó el registro exacto (status={mst}). Respaldo en: {backup_file}"
                )

            # READBACK VERIFICATION
            verify = bytearray(NAM_RECORD_SIZE)
            for off in range(0, NAM_RECORD_SIZE, self.max_chunk):
                vst, vrev, va0, va1, vp = self.midi.mxe_request(5, 5, revision=rec_crc, arg0=slot, arg1=off)
                if vst != 0 or vrev != rec_crc or va0 != slot or va1 != off:
                    raise IOError("Error en verificación readback tras renombrar el NAM.")
                verify[off : off + len(vp)] = vp
            if bytes(verify) != record:
                raise IOError(f"La lectura posterior tras renombrar el NAM difiere. Respaldo en: {backup_file}")

            self._refresh_nam_names()
            return {
                "ok": True,
                "slot": slot,
                "oldName": cur_name,
                "name": clean_name,
                "crc": f"0x{rec_crc:08X}",
                "backupFile": backup_file,
                "slots": self.list_nam_slots(),
            }

    def export_nam_slot(self, slot: int) -> tuple[str, bytes]:
        """Read-only export of an installed NAM slot (.bin record) directly from the GP-200."""
        if not self.connected or self.offline_mode:
            raise RuntimeError("Conectá la GP-200 para leer los NAM instalados.")
        if not self.supports(512):
            raise RuntimeError("Este firmware no soporta lectura directa de NAM por USB.")
        with self.midi.lock:
            cur_name, _, _, raw = self._read_nam_record_locked(slot)
            if not cur_name:
                raise ValueError(f"El slot NAM {slot+1:02d} está vacío.")
            safe = "".join(c if c.isalnum() or c in " _-" else "_" for c in cur_name).strip() or f"NAM{slot+1:02d}"
            return f"NAM{slot+1:02d}_{safe}.bin", raw

    def backup_all_nams(self) -> dict:
        """Goaltoday v0.8 style backup: read all installed NAM models from GP-200 into folder + downloadable ZIP."""
        if not self.connected or self.offline_mode:
            raise RuntimeError("Conectá la GP-200 para respaldar los NAM instalados.")
        if not self.supports(512):
            raise RuntimeError("Este firmware no soporta lectura directa de NAM por USB.")
        with self.midi.lock:
            ts = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
            nam_root = os.path.join(BACKUP_ROOT, "NAM")
            bdir = os.path.join(nam_root, f"gp200_nams_{ts}")
            os.makedirs(bdir, exist_ok=True)
            exported = []
            zip_name = f"gp200_nams_{ts}.zip"
            zip_path = os.path.join(nam_root, zip_name)
            with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
                for s in range(32):
                    st, info_rev, sz, flags, hdr = self.midi.mxe_request(5, 0, arg0=s)
                    if st != 0 or sz != NAM_RECORD_SIZE:
                        continue
                    nm = self.catalog.parse_nam_header(hdr, s)
                    if not nm:
                        continue
                    buf = bytearray(NAM_RECORD_SIZE)
                    for off in range(0, NAM_RECORD_SIZE, self.max_chunk):
                        rst, rrev, ra0, ra1, rp = self.midi.mxe_request(5, 5, revision=info_rev, arg0=s, arg1=off)
                        if rst != 0 or rrev != info_rev or ra0 != s or ra1 != off:
                            raise IOError(f"Error leyendo NAM {s+1:02d} ({nm}) en offset {off}.")
                        buf[off : off + len(rp)] = rp
                    raw = bytes(buf)
                    safe = "".join(c if c.isalnum() or c in " _-" else "_" for c in nm).strip() or f"NAM{s+1:02d}"
                    fname = f"NAM{s+1:02d}_{safe}.bin"
                    with open(os.path.join(bdir, fname), "wb") as f:
                        f.write(raw)
                    zf.writestr(fname, raw)
                    exported.append(
                        {
                            "slot": s,
                            "slotLabel": f"NAM {s+1:02d}",
                            "name": nm,
                            "file": fname,
                            "crc": f"0x{crc32_bytes(raw):08X}",
                        }
                    )
                manifest = {
                    "schema": "gp200-live-studio-nam-backup/v1",
                    "createdAt": ts,
                    "count": len(exported),
                    "slots": exported,
                }
                manifest_json = json.dumps(manifest, indent=2, ensure_ascii=False)
                with open(os.path.join(bdir, "manifest.json"), "w", encoding="utf-8") as f:
                    f.write(manifest_json)
                zf.writestr("manifest.json", manifest_json)
            return {
                "ok": True,
                "count": len(exported),
                "directory": bdir,
                "zipName": zip_name,
                "slots": exported,
            }

    def read_all_nam_records(self) -> list[tuple[int, str, bytes]]:
        """Read-only dump of all occupied 7,548-byte NAM slots from the connected GP-200."""
        if not self.connected or self.offline_mode or not self.supports(512):
            return []
        found: list[tuple[int, str, bytes]] = []
        with self.midi.lock:
            for s in range(32):
                st, info_rev, sz, _, hdr = self.midi.mxe_request(5, 0, arg0=s)
                if st != 0 or sz != NAM_RECORD_SIZE:
                    continue
                nm = self.catalog.parse_nam_header(hdr, s)
                if not nm:
                    continue
                buf = bytearray(NAM_RECORD_SIZE)
                for off in range(0, NAM_RECORD_SIZE, self.max_chunk):
                    rst, rrev, ra0, ra1, rp = self.midi.mxe_request(5, 5, revision=info_rev, arg0=s, arg1=off)
                    if rst != 0 or rrev != info_rev or ra0 != s or ra1 != off:
                        raise IOError(f"Error leyendo NAM {s+1:02d} ({nm}) en offset {off}.")
                    buf[off : off + len(rp)] = rp
                found.append((s, nm, bytes(buf)))
        return found

    # --- Library & Backups ---
    def read_library_range(self, start: int = 0, count: int = 32) -> list[dict]:
        start = max(0, min(255, start))
        end = min(256, start + max(1, min(256, count)))
        with self.midi.lock:
            out = []
            for s in range(start, end):
                doc = self._read_saved_doc(s)
                self._remember_preset_name(s, doc.name, flush=False)
                out.append(
                    {
                        "slot": s,
                        "position": slot_label(s),
                        "name": doc.name,
                        "tempo": doc.tempo,
                        "volume": doc.volume,
                    }
                )
            self._save_preset_names_cache()
            return out

    def backup_presets(self, start: int = 0, count: int = 256) -> dict:
        start = max(0, min(255, start))
        end = min(256, start + max(1, min(256, count)))
        ts = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
        bdir = os.path.join(BACKUP_ROOT, f"full-backup-{ts}")
        os.makedirs(bdir, exist_ok=True)
        with self.midi.lock:
            saved = []
            for s in range(start, end):
                doc = self._read_saved_doc(s)
                safe_name = "".join(c if c.isalnum() or c in " _-" else "_" for c in doc.name).strip() or "Preset"
                fname = f"{slot_label(s)}_{safe_name}.prst"
                with open(os.path.join(bdir, fname), "wb") as f:
                    f.write(doc.to_bytes())
                saved.append({"slot": s, "position": slot_label(s), "name": doc.name, "file": fname})
            manifest = {
                "createdAt": ts,
                "count": len(saved),
                "capabilities": self.cap_list,
                "presets": saved,
            }
            with open(os.path.join(bdir, "manifest.json"), "w", encoding="utf-8") as f:
                json.dump(manifest, f, indent=2, ensure_ascii=False)
            return {"ok": True, "directory": bdir, "count": len(saved)}

    # --- Native Presets + Scenes Full Backup (Background Job with Progress + ZIP) ---
    def is_backup_running(self) -> bool:
        with self._backup_lock:
            return bool(self._backup_state.get("running"))

    def get_presets_scenes_backup_status(self) -> dict:
        with self._backup_lock:
            st = dict(self._backup_state)
        st["hasZip"] = bool(st.get("zipPath") and os.path.isfile(st["zipPath"]))
        st.pop("zipPath", None)
        return st

    def cancel_presets_scenes_backup(self) -> dict:
        self._backup_cancel.set()
        return self.get_presets_scenes_backup_status()

    def get_presets_scenes_backup_zip(self, name: str | None = None) -> tuple[str, bytes]:
        if name:
            safe = os.path.basename(name)
            fp = os.path.join(BACKUP_ROOT, safe)
        else:
            with self._backup_lock:
                fp = str(self._backup_state.get("zipPath") or "")
                safe = os.path.basename(fp)
        if not safe.lower().endswith(".zip") or not fp or not os.path.isfile(fp):
            raise FileNotFoundError("Archivo ZIP de respaldo Presets + Escenas no encontrado.")
        with open(fp, "rb") as f:
            return safe, f.read()

    def start_presets_scenes_backup(
        self,
        start: int = 0,
        count: int = 256,
        include_scenes: bool = True,
    ) -> dict:
        if self.offline_mode:
            raise RuntimeError("Conectá la GP-200 en vivo para hacer el respaldo de Presets y Escenas.")
        if not self.connected:
            self.connect()
        start = max(0, min(255, int(start)))
        end = min(256, start + max(1, min(256, int(count))))
        total = end - start
        scenes_ok = bool(include_scenes and self.supports(16))

        with self._backup_lock:
            if self._backup_state.get("running"):
                return self.get_presets_scenes_backup_status()
            self._backup_cancel.clear()
            self._backup_state = {
                "running": True,
                "done": False,
                "cancelled": False,
                "error": None,
                "current": 0,
                "total": total,
                "pct": 0,
                "currentLabel": "Iniciando respaldo...",
                "scenesFound": 0,
                "includeScenes": scenes_ok,
                "directory": "",
                "zipPath": "",
                "zipName": "",
            }

        def worker():
            ts = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
            bdir = os.path.join(BACKUP_ROOT, f"presets-scenes-{ts}")
            zip_name = f"GP200_Presets_Escenas_{ts}.zip"
            zip_path = os.path.join(BACKUP_ROOT, zip_name)
            os.makedirs(bdir, exist_ok=True)
            orig_slot = None
            saved_entries = []
            scenes_found = 0
            try:
                with self.midi.lock:
                    orig_slot = self._read_active_doc().index

                for idx_i, s in enumerate(range(start, end), start=1):
                    if self._backup_cancel.is_set():
                        with self._backup_lock:
                            self._backup_state.update({
                                "running": False,
                                "cancelled": True,
                                "currentLabel": f"Cancelado en {slot_label(s)} ({idx_i - 1}/{total}).",
                                "directory": bdir,
                            })
                        return

                    with self.midi.lock:
                        doc = self._read_saved_doc(s)
                        pos = slot_label(s)
                        safe_name = "".join(c if c.isalnum() or c in " _-" else "_" for c in doc.name).strip() or "Preset"
                        prst_fname = f"{pos}_{safe_name}.prst"
                        prst_bytes = doc.to_bytes()
                        with open(os.path.join(bdir, prst_fname), "wb") as f:
                            f.write(prst_bytes)

                        scene_fname = None
                        has_scenes = False
                        if scenes_ok:
                            try:
                                self.midi.write_records([(0x1008, struct.pack("<HH", 0, s))])
                                self._wait_idle()
                                snap_bytes, rev = self._read_full_scene_snapshot_bytes()
                                presence = struct.unpack_from("<I", snap_bytes, 24)[0] if len(snap_bytes) >= 28 else 0
                                has_scenes = presence != 0
                                if has_scenes:
                                    scenes_found += 1
                                bundle = {
                                    "schema": "gp200-mod-studio-scene/v1",
                                    "exportedAt": datetime.datetime.now().isoformat(timespec="seconds"),
                                    "slot": s,
                                    "position": pos,
                                    "name": doc.name,
                                    "revision": rev,
                                    "hasScenes": has_scenes,
                                    "scenePresenceMask": presence,
                                    "prstBase64": base64.b64encode(prst_bytes).decode("ascii"),
                                    "sceneSnapshotBase64": base64.b64encode(snap_bytes).decode("ascii"),
                                }
                                scene_fname = f"{pos}_{safe_name}.gpscene"
                                with open(os.path.join(bdir, scene_fname), "w", encoding="utf-8") as sf:
                                    json.dump(bundle, sf, indent=2, ensure_ascii=False)
                            except Exception:
                                scene_fname = None

                    saved_entries.append({
                        "slot": s,
                        "position": pos,
                        "name": doc.name,
                        "prstFile": prst_fname,
                        "sceneFile": scene_fname,
                        "hasScenes": has_scenes,
                    })
                    pct = int(round((idx_i / total) * 100))
                    with self._backup_lock:
                        self._backup_state.update({
                            "current": idx_i,
                            "pct": pct,
                            "currentLabel": f"{pos} · {doc.name}",
                            "scenesFound": scenes_found,
                            "directory": bdir,
                        })

                manifest = {
                    "schema": "gp200-mod-studio-full-backup/v1",
                    "createdAt": ts,
                    "start": start,
                    "count": len(saved_entries),
                    "includeScenes": scenes_ok,
                    "presetsWithScenes": scenes_found,
                    "capabilities": self.cap_list,
                    "presets": saved_entries,
                }
                manifest_path = os.path.join(bdir, "manifest.json")
                with open(manifest_path, "w", encoding="utf-8") as mf:
                    json.dump(manifest, mf, indent=2, ensure_ascii=False)

                with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
                    for fname in sorted(os.listdir(bdir)):
                        fpath = os.path.join(bdir, fname)
                        if os.path.isfile(fpath):
                            zf.write(fpath, arcname=fname)

                with self._backup_lock:
                    self._backup_state.update({
                        "running": False,
                        "done": True,
                        "pct": 100,
                        "currentLabel": f"Completado: {len(saved_entries)} presets · {scenes_found} con Escenas activas",
                        "scenesFound": scenes_found,
                        "directory": bdir,
                        "zipPath": zip_path,
                        "zipName": zip_name,
                    })
            except Exception as e:
                with self._backup_lock:
                    self._backup_state.update({
                        "running": False,
                        "error": str(e),
                        "currentLabel": f"Error: {e}",
                        "directory": bdir,
                    })
            finally:
                if orig_slot is not None and scenes_ok:
                    try:
                        with self.midi.lock:
                            self.midi.write_records([(0x1008, struct.pack("<HH", 0, orig_slot))])
                            self._wait_idle()
                            self.last_preset = self._read_active_doc()
                    except Exception:
                        pass

        threading.Thread(target=worker, daemon=True, name="gp200-presets-scenes-backup").start()
        return self.get_presets_scenes_backup_status()

    def export_active_prst(self) -> tuple[str, bytes]:
        if self.offline_mode and self.offline_doc is not None:
            safe = "".join(c if c.isalnum() or c in " _-" else "_" for c in self.offline_doc.name).strip() or "Preset"
            return f"OFFLINE_{safe}.prst", self.offline_doc.to_bytes()
        with self.midi.lock:
            doc = self._read_active_doc()
            safe = "".join(c if c.isalnum() or c in " _-" else "_" for c in doc.name).strip() or "Preset"
            return f"{slot_label(doc.index)}_{safe}.prst", doc.to_bytes()

    # --- Global Settings, Global EQ, Footswitches (Templates + SFU1 Scenes), Drum, Preset CTRL/Loop ---
    # --- Drum Live (Mod 0.8.1+): patrón activo en RAM, edición verificada por relectura ---
    def _drum_read_active(self, expected_slot: int | None = None) -> dict:
        from . import drum as drum_mod

        for _ in range(8):
            st, rev, a0, a1, payload = self.midi.mxe_request(MXE_SVC_DRUM, 0)
            if st == 4:
                time.sleep(0.012)
                continue
            if st != 0 or a0 >= 100 or a1 > 1 or rev == 0 or len(payload) > drum_mod.CAPACITY:
                raise IOError("Respuesta Drum Live inválida.")
            if expected_slot is not None and a0 != expected_slot:
                raise IOError("Cambió el patrón activo. Volvé a leer.")
            pat = drum_mod.decode_pattern(payload)
            return {
                "slot": a0,
                "revision": rev,
                "playing": a1 == 1,
                "bytes": len(payload),
                "pattern": pat,
                "voices": drum_mod.VOICES,
                "voiceNames": drum_mod.VOICE_NAMES,
                "stepTicks": drum_mod.STEP_TICKS,
                "lengthEditable": self.supports(32768),
                "bankEditable": self.supports(16384),
            }
        raise IOError("Secuenciador ocupado. Volvé a leer.")

    def drum_live_read(self) -> dict:
        if self.offline_mode or not self.connected:
            raise RuntimeError("Conectá la GP-200 para editar el patrón de batería.")
        if not self.supports(8192):
            raise RuntimeError("Tu firmware no incluye Drum Live (requiere Goaltoday Mod 0.8.1+).")
        with self.midi.lock:
            return self._drum_read_active()

    def drum_live_write(self, slot: int, revision: int, pattern: dict) -> dict:
        from . import drum as drum_mod

        if self.offline_mode or not self.connected:
            raise RuntimeError("Conectá la GP-200 para editar el patrón de batería.")
        if not self.supports(8192):
            raise RuntimeError("Tu firmware no incluye Drum Live (requiere Goaltoday Mod 0.8.1+).")
        desired = drum_mod.encode_pattern(pattern)
        if pattern.get("meter") and not self.supports(32768):
            raise RuntimeError("La duración variable requiere firmware Drum Length.")
        with self.midi.lock:
            before = self._drum_read_active(int(slot))
            if before["revision"] != int(revision):
                raise IOError("El patrón cambió en la pedalera. Volvé a leer.")
            st, rev, a0, a1, payload = self.midi.mxe_request(
                MXE_SVC_DRUM, 1, revision=int(revision), arg0=int(slot), payload=desired
            )
            if st == 4:
                raise IOError("Pedalera ocupada. Detené el looper antes de cambiar la duración.")
            if st != 0 or a0 != int(slot) or rev != int(revision) or a1 != 0 or payload:
                raise IOError("Edición rechazada. Volvé a leer la GP-200.")
            after = self._drum_read_active(int(slot))
            if after["revision"] == int(revision) or drum_mod.encode_pattern(after["pattern"]) != desired:
                raise IOError("La verificación de RAM no coincide. Volvé a leer.")
            return after

    def _drum_bank_info(self, after_commit: bool = False) -> tuple[int, int, int]:
        for i in range(16 if after_commit else 1):
            st, rev, a0, a1, payload = self.midi.mxe_request(MXE_SVC_DRUM, 2)
            if after_commit and st == 4 and i < 15:
                time.sleep(0.04)
                continue
            if st == 4:
                raise IOError("Detené primero la batería y el looper.")
            if st != 0 or a0 > 2 or a1 > 1 or (a0 == 0) != (rev == 0) or payload:
                raise IOError(f"Error de verificación del banco de batería (status={st}).")
            return rev, a0, a1
        raise IOError("El banco de batería no respondió tras grabar.")

    def _drum_bank_read_all(self, info_rev: int) -> bytearray:
        from . import drum as drum_mod

        count = 100
        cap = drum_mod.CAPACITY
        pair = 2 * cap
        buf = bytearray(count * cap)
        for i in range(0, count, 2):
            st, rev, a0, a1, payload = self.midi.mxe_request(MXE_SVC_DRUM, 3, revision=info_rev, arg0=i)
            if st == 4:
                raise IOError("Detené primero la batería y el looper.")
            if st != 0 or rev != info_rev or a0 != i or a1 != 0 or len(payload) != pair:
                raise IOError(f"Error leyendo banco de batería en slot {i} (status={st}).")
            buf[i * cap : (i + 2) * cap] = payload
        return buf

    def drum_bank_save_slot(self, slot: int, pattern: dict) -> dict:
        from . import drum as drum_mod

        slot = int(slot)
        if not (0 <= slot < 100):
            raise ValueError("Slot de batería inválido (0..99).")
        if self.offline_mode or not self.connected:
            raise RuntimeError("Conectá la GP-200 para guardar el banco de batería.")
        if not self.supports(16384):
            raise RuntimeError("Tu firmware no incluye Drum Bank (requiere Goaltoday Mod 0.8.1+).")
        if pattern.get("meter") and not self.supports(32768):
            raise RuntimeError("La duración variable requiere firmware Drum Length.")

        desired = drum_mod.encode_pattern(pattern)
        padded = desired.ljust(drum_mod.CAPACITY, b"\x00")
        count = 100
        cap = drum_mod.CAPACITY
        pair = 2 * cap

        with self.midi.lock:
            g, bank_id, idle = self._drum_bank_info()
            if idle != 1:
                raise IOError("Detené primero la batería y el looper antes de guardar en Flash.")
            old = self._drum_bank_read_all(g)
            wanted = bytearray(old)
            wanted[slot * cap : (slot + 1) * cap] = padded
            if wanted == old:
                return {"ok": True, "changed": False, "slot": slot, "revision": g}

            crc = crc32_bytes(wanted)
            st, rev, a0, token, payload = self.midi.mxe_request(MXE_SVC_DRUM, 4, revision=g, arg0=crc)
            if st == 4:
                raise IOError("Detené primero la batería y el looper.")
            if st != 0 or rev != g or a0 != 0 or token == 0 or payload:
                raise IOError(f"No se pudo iniciar la grabación del banco (status={st}).")

            for i in range(0, count, 2):
                chunk = bytes(wanted[i * cap : (i + 2) * cap])
                st, rev, a0, a1, payload = self.midi.mxe_request(
                    MXE_SVC_DRUM, 5, revision=g, arg0=i, arg1=token, payload=chunk
                )
                if st == 4:
                    raise IOError("Detené primero la batería y el looper.")
                if st != 0 or rev != g or a0 != i + 2 or a1 != token or payload:
                    raise IOError(f"Error enviando bloque {i} del banco (status={st}).")

            st, ack_rev, ack_a0, ack_crc, payload = self.midi.mxe_request(
                MXE_SVC_DRUM, 6, revision=g, arg0=count, arg1=token
            )
            next_id = 2 if bank_id == 1 else 1
            if st != 0 or ack_rev != g + 1 or ack_a0 != next_id or ack_crc != crc or payload:
                raise IOError(f"Error confirmando grabación del banco (status={st}).")

            after_rev, after_id, _ = self._drum_bank_info(after_commit=True)
            if after_rev != ack_rev or after_id != next_id:
                raise IOError("Verificación post-grabación del banco falló.")
            readback = self._drum_bank_read_all(after_rev)
            if readback != wanted:
                raise IOError("La verificación byte a byte del banco no coincide.")
            return {"ok": True, "changed": True, "slot": slot, "revision": after_rev}

    def get_settings(self) -> dict:
        with self.midi.lock:
            if not self.connected:
                self.connect()
            recs = self._read_state_records()
            parsed = parse_state_records(recs)
            scene_fs = None
            scene_status = None
            if self.supports(16):
                try:
                    scene_fs = self.midi.sfu_exchange(op=0)
                except Exception:
                    scene_fs = None
                try:
                    doc = self._read_active_doc()
                    scene_status = self._scene_mailbox(doc.index, doc.get_effect(10)["code"], 0)
                except Exception:
                    scene_status = None
            stock_tpl = parsed["globalsMap"].get(24, 0)
            active_tpl = 3 if scene_status in (0, 1, 2, 3, 5) else stock_tpl
            parsed["activeFootswitchMode"] = active_tpl
            parsed["sceneFootswitches"] = scene_fs
            parsed["scenesSupported"] = self.supports(16)
            self._usb_midi_in_ch = int(parsed["globalsMap"].get(16, 0))
            parsed["system"] = {
                "devPath": self.dev_path or "",
                "firmwareMode": "Mod Goaltoday (MX42)" if self.capabilities else "Stock Valeton",
                "capsMask": self.capabilities,
                "capabilities": [name for bit, name in sorted(CAP_FLAGS.items()) if self.capabilities & bit],
                "scenesSupported": self.supports(16),
                "dualChainSupported": self.supports(8),
                "branchPanSupported": self.supports(4096),
                "namUploadSupported": self.supports(512),
                "autoCabMatch": bool(parsed["globalsMap"].get(36, 0)),
            }
            # Include MIDI CC reference list
            cc_path = os.path.join(self.catalog.data_dir, "midi-control-list.json")
            if os.path.isfile(cc_path):
                with open(cc_path, "r", encoding="utf-8") as f:
                    parsed["midiCcList"] = json.load(f)
            else:
                parsed["midiCcList"] = []
            return parsed

    def set_global_setting(self, selector: int, value: int) -> dict:
        if selector not in GLOBAL_BY_SELECTOR:
            raise ValueError(f"Selector global no soportado: {selector}")
        _, _, name, _, mn, mx, _ = GLOBAL_BY_SELECTOR[selector]
        if not (mn <= value <= mx):
            raise ValueError(f"{name} fuera de rango ({mn}..{mx}).")
        with self.midi.lock:
            payload = struct.pack("<Hh", selector, int(value))
            self.midi.write_records([(0x1008, payload)])
            time.sleep(0.06)
            res = self.get_settings()
            if selector == 36:
                self.auto_cab_match = bool(res["globalsMap"].get(36, 0))
            return res

    def set_eq_setting(self, selector: int, value: float) -> dict:
        if selector not in EQ_BY_SELECTOR:
            raise ValueError(f"Selector EQ no soportado: {selector}")
        _, name, mn, mx, _, _ = EQ_BY_SELECTOR[selector]
        if not math.isfinite(value) or not (mn <= value <= mx):
            raise ValueError(f"EQ {name} fuera de rango ({mn}..{mx}).")
        with self.midi.lock:
            payload = struct.pack("<HHf", selector, 0, float(value))
            self.midi.write_records([(0x1005, payload)])
            time.sleep(0.05)
            return self.get_settings()

    def reset_eq_flat(self) -> dict:
        """Reset Global EQ bands & cuts to flat factory defaults (preserves Master Volume)."""
        defaults = [
            (1, 19.0),
            (8, 100.0), (10, 0.0), (9, 0.7),
            (12, 500.0), (14, 0.0), (13, 0.7),
            (16, 1000.0), (18, 0.0), (17, 0.7),
            (20, 5000.0), (22, 0.0), (21, 0.7),
            (28, 20001.0),
        ]
        with self.midi.lock:
            if not self.connected:
                self.connect()
            for sel, val in defaults:
                payload = struct.pack("<HHf", sel, 0, float(val))
                self.midi.write_records([(0x1005, payload)])
                time.sleep(0.018)
            time.sleep(0.05)
            return self.get_settings()

    def send_midi_cc(self, cc: int, value: int, channel: int | None = None) -> dict:
        if not (0 <= int(cc) <= 127 and 0 <= int(value) <= 127):
            raise ValueError("MIDI CC y valor deben estar entre 0 y 127.")
        with self.midi.lock:
            if not self.connected:
                self.connect()
            if channel is None:
                usb_ch = getattr(self, "_usb_midi_in_ch", 0)
                ch0 = (usb_ch - 1) if 1 <= usb_ch <= 16 else 0
            else:
                ch0 = max(0, min(15, int(channel) - 1))
            self.midi.send_cc(int(cc), int(value), ch0)
            return {"ok": True, "cc": int(cc), "value": int(value), "channel": ch0 + 1}

    def send_midi_cc_batch(self, messages: list[dict], channel: int | None = None) -> dict:
        sent = []
        with self.midi.lock:
            if not self.connected:
                self.connect()
            if channel is None:
                usb_ch = getattr(self, "_usb_midi_in_ch", 0)
                ch0 = (usb_ch - 1) if 1 <= usb_ch <= 16 else 0
            else:
                ch0 = max(0, min(15, int(channel) - 1))
            for m in messages:
                cc = int(m["cc"])
                val = int(m["value"])
                if not (0 <= cc <= 127 and 0 <= val <= 127):
                    raise ValueError("MIDI CC y valor deben estar entre 0 y 127.")
                self.midi.send_cc(cc, val, ch0)
                sent.append({"cc": cc, "value": val})
                time.sleep(0.008)
            return {"ok": True, "channel": ch0 + 1, "sent": sent}

    def set_footswitch_mode(self, mode: int) -> dict:
        """mode: 0=Patch, 1=Stomp, 2=User, 3=Scenes (Goaltoday MX42)."""
        if mode not in (0, 1, 2, 3):
            raise ValueError("Modo footswitch inválido (0..3).")
        with self.midi.lock:
            if self.supports(16):
                doc = self._read_active_doc()
                vol_code = doc.get_effect(10)["code"]
                self._scene_mailbox(doc.index, vol_code, 2 if mode == 3 else 1)
                self._wait_idle()
            if mode < 3:
                payload = struct.pack("<Hh", 24, mode)
                self.midi.write_records([(0x1008, payload)])
                time.sleep(0.08)
            return self.get_settings()

    def set_global_footswitch(self, template: int, slot: int, action: int) -> dict:
        if not (0 <= template <= 2 and 0 <= slot <= 19 and 0 <= action <= 26):
            raise ValueError("Parámetros de footswitch global fuera de rango.")
        with self.midi.lock:
            payload = struct.pack("<HBB", template, slot, action)
            self.midi.write_records([(0x100F, payload)])
            time.sleep(0.06)
            return self.get_settings()

    def reset_footswitch_template(self, template: int) -> dict:
        if template not in (0, 1, 2):
            raise ValueError("Solo se pueden resetear las plantillas 0, 1 o 2.")
        with self.midi.lock:
            # Backup current settings before reset
            ts = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
            bdir = os.path.join(BACKUP_ROOT, "footswitch-reset")
            os.makedirs(bdir, exist_ok=True)
            before = self.get_settings()
            with open(os.path.join(bdir, f"{ts}_tpl{template}_before.json"), "w", encoding="utf-8") as f:
                json.dump(before["footswitchTemplates"], f, indent=2)
            self.midi.write_records([(0x1008, struct.pack("<HBB", 39, template, 0))])
            time.sleep(0.12)
            return self.get_settings()

    def set_drum(
        self,
        pattern: int | None = None,
        volume: int | None = None,
        tempo: int | None = None,
        playing: bool | None = None,
    ) -> dict:
        with self.midi.lock:
            if pattern is not None:
                p = max(0, min(99, int(pattern)))
                self.midi.write_records([(0x1001, struct.pack("<HH", 0, p))])
            if volume is not None:
                v = max(0, min(100, int(volume)))
                self.midi.write_records([(0x1001, struct.pack("<HH", 1, v))])
            if tempo is not None:
                t = max(40, min(250, int(tempo)))
                self.midi.write_records([(0x1001, struct.pack("<HH", 2, t))])
            if playing is not None:
                self.midi.write_records([(0x1011, bytes([0, 0, 1 if playing else 0, 0]))])
            time.sleep(0.06)
            return self.get_settings()

    def set_preset_ctrl(self, slot: int, mask: int) -> dict:
        if not (0 <= slot <= 7 and 0 <= mask <= 0x7FF):
            raise ValueError("CTRL slot (0..7) o máscara (0..0x7FF) fuera de rango.")
        if self.offline_mode and self.offline_doc is not None:
            self.offline_doc.patch_ctrl_local(slot, mask)
            return self._build_offline_payload()
        with self.midi.lock:
            val = struct.pack("<B3xI", slot, mask & 0x7FF)
            self.midi.write_records([(0, bytes(4)), (15, val)])
            self._wait_idle()
            return self.get_full_state()

    def set_preset_patch_options(
        self,
        pan: int | None = None,
        send_level: int | None = None,
        return_level: int | None = None,
        loop_mode: int | None = None,
    ) -> dict:
        if self.offline_mode and self.offline_doc is not None:
            self.offline_doc.patch_options_local(
                pan=pan, send_level=send_level, return_level=return_level, loop_mode=loop_mode
            )
            return self._build_offline_payload()
        with self.midi.lock:
            if pan is not None:
                p = max(-100, min(100, int(pan)))
                self.midi.write_records([(0, bytes(4)), (6, struct.pack("<Hh", 6, p))])
            if send_level is not None:
                s = max(0, min(100, int(send_level)))
                self.midi.write_records([(0, bytes(4)), (6, struct.pack("<HH", 3, s))])
            if return_level is not None:
                r = max(0, min(100, int(return_level)))
                self.midi.write_records([(0, bytes(4)), (6, struct.pack("<HH", 4, r))])
            if loop_mode is not None:
                lm = 1 if int(loop_mode) else 0
                self.midi.write_records([(0, bytes(4)), (6, struct.pack("<HH", 5, lm))])
            self._wait_idle()
            return self.get_full_state()

    # --- OFFLINE PRESET STUDIO (Create/Edit .prst without GP-200 + Push/Import later) ---
    def list_offline_presets(self) -> dict:
        os.makedirs(OFFLINE_PRESETS_DIR, exist_ok=True)
        items = []
        for fn in sorted(os.listdir(OFFLINE_PRESETS_DIR)):
            if not fn.lower().endswith(".prst"):
                continue
            full = os.path.join(OFFLINE_PRESETS_DIR, fn)
            if not os.path.isfile(full):
                continue
            try:
                with open(full, "rb") as f:
                    doc = PresetDocument(f.read())
                d = doc.to_dict(self.catalog)
                amp_ef = next((e for e in d["effects"] if e["familyName"] in ("NAM", "AMP") and not e["isNone"]), None)
                items.append({
                    "filename": fn,
                    "name": d["name"],
                    "tempo": d["tempo"],
                    "volume": d["volume"],
                    "amp": amp_ef["algorithmName"] if amp_ef else "—",
                    "activeFamilies": [
                        e["familyName"] for e in d["effects"] if e.get("enabled") and not e.get("isNone")
                    ],
                    "hasNam": any(e["familyName"] == "NAM" and not e["isNone"] for e in d["effects"]),
                    "dualChain": doc.fx_loop_mode >= 0x80,
                    "mtime": int(os.path.getmtime(full)),
                    "size": os.path.getsize(full),
                })
            except Exception as e:
                items.append({
                    "filename": fn,
                    "name": fn,
                    "tempo": 120,
                    "volume": 50,
                    "amp": f"Error: {str(e)[:40]}",
                    "hasNam": False,
                    "dualChain": False,
                    "mtime": int(os.path.getmtime(full)),
                    "size": os.path.getsize(full),
                })
        items.sort(key=lambda x: x["mtime"], reverse=True)
        return {"dir": OFFLINE_PRESETS_DIR, "presets": items}

    def enter_offline(self, mode: str = "new", filename: str | None = None, name: str | None = None) -> dict:
        os.makedirs(OFFLINE_PRESETS_DIR, exist_ok=True)
        if mode == "open" and filename:
            clean = os.path.basename(filename)
            full = os.path.join(OFFLINE_PRESETS_DIR, clean)
            if not os.path.isfile(full):
                raise FileNotFoundError(f"Preset offline no encontrado: {clean}")
            with open(full, "rb") as f:
                self.offline_doc = PresetDocument(f.read())
            self.offline_chain = self.offline_doc.extract_dual_chain_local()
            self.offline_filename = clean
        elif mode == "clone" and self.last_preset is not None:
            self.offline_doc = PresetDocument(self.last_preset.to_bytes())
            self.offline_chain = dict(self.last_chain) if self.last_chain else self.offline_doc.extract_dual_chain_local()
            self.offline_filename = None
        else:
            self.offline_doc = PresetDocument.create_blank(self.catalog, name or "New Offline", 0)
            self.offline_chain = self.offline_doc.extract_dual_chain_local()
            self.offline_filename = None
        self.offline_mode = True
        return self._build_offline_payload()

    def exit_offline(self) -> dict:
        self.offline_mode = False
        if self.connected:
            return self.get_full_state()
        return self.connect()

    def save_offline(self, filename: str | None = None, name: str | None = None) -> dict:
        os.makedirs(OFFLINE_PRESETS_DIR, exist_ok=True)
        doc = self.offline_doc if (self.offline_mode and self.offline_doc is not None) else self.last_preset
        if doc is None:
            raise RuntimeError("No hay ningún preset abierto para guardar.")
        if name is not None and name.strip():
            clean_name = name.strip()[:16]
            if any(ord(c) < 32 or ord(c) > 126 for c in clean_name):
                raise ValueError("El nombre debe tener 1–16 caracteres ASCII imprimibles.")
            doc.patch_general_local(name=clean_name)
        if filename:
            fname = os.path.basename(filename.strip())
        elif self.offline_filename:
            fname = self.offline_filename
        else:
            safe = "".join(c if c.isalnum() or c in " _-" else "_" for c in doc.name).strip() or "Offline_Preset"
            fname = f"{safe}.prst"
        if not fname.lower().endswith(".prst"):
            fname += ".prst"
        full = os.path.join(OFFLINE_PRESETS_DIR, fname)
        with open(full, "wb") as f:
            f.write(doc.to_bytes())
        if self.offline_mode:
            self.offline_filename = fname
        return {
            "ok": True,
            "filename": fname,
            "path": full,
            "name": doc.name,
            "list": self.list_offline_presets()["presets"],
        }

    def import_offline_prst(self, filename: str, raw_bytes: bytes, open_now: bool = True) -> dict:
        doc = PresetDocument(raw_bytes)  # validates TSRP/2-PG + checksum
        os.makedirs(OFFLINE_PRESETS_DIR, exist_ok=True)
        clean = os.path.basename(filename.strip()) or f"{doc.name}.prst"
        clean = "".join(c if c.isalnum() or c in "._- " else "_" for c in clean)
        if not clean.lower().endswith(".prst"):
            clean += ".prst"
        full = os.path.join(OFFLINE_PRESETS_DIR, clean)
        with open(full, "wb") as f:
            f.write(doc.to_bytes())
        state_payload = None
        if open_now:
            self.offline_doc = doc
            self.offline_chain = doc.extract_dual_chain_local()
            self.offline_filename = clean
            self.offline_mode = True
            state_payload = self._build_offline_payload()
        return {
            "ok": True,
            "filename": clean,
            "name": doc.name,
            "state": state_payload,
            "list": self.list_offline_presets()["presets"],
        }

    def read_offline_preset_dict(self, filename: str) -> dict:
        clean = os.path.basename((filename or "").strip())
        full = os.path.join(OFFLINE_PRESETS_DIR, clean)
        if not clean or not os.path.isfile(full):
            raise FileNotFoundError(f"Preset offline no encontrado: {clean}")
        with open(full, "rb") as f:
            doc = PresetDocument(f.read())
        return {"filename": clean, "preset": doc.to_dict(self.catalog)}

    def save_mobile_offline_presets(self, presets: list[dict]) -> dict:
        """Convert one or more mobile offline JSON presets into genuine binary GP-200 .prst files."""
        os.makedirs(OFFLINE_PRESETS_DIR, exist_ok=True)
        saved: list[dict] = []
        for item in presets:
            if not isinstance(item, dict):
                continue
            raw_name = str(item.get("name") or "Mobile Preset").strip()[:16]
            clean_name = "".join(c if 32 <= ord(c) <= 126 else "_" for c in raw_name).strip() or "Mobile Preset"
            doc = PresetDocument.create_blank(self.catalog, clean_name, 0)
            vol = max(0, min(100, int(round(float(item.get("volume", 50))))))
            tempo = max(40, min(250, int(round(float(item.get("tempo", 120))))))
            doc.patch_general_local(name=clean_name, volume=vol, tempo=tempo)

            chain = item.get("chain")
            if isinstance(chain, list) and len(chain) == 11 and sorted(int(x) for x in chain) == list(range(11)):
                doc.patch_chain_local([int(x) for x in chain])

            effects = item.get("effects")
            if isinstance(effects, list):
                for idx, ef in enumerate(effects):
                    if not isinstance(ef, dict):
                        continue
                    mod = int(ef.get("module", idx))
                    if not (0 <= mod < 11):
                        continue
                    fam = int(ef.get("family", mod))
                    ordinal = int(ef.get("ordinal", 0))
                    code = self.catalog.wire_code(mod, fam, ordinal)
                    alg = self.catalog.find_algorithm(mod, code)
                    doc.patch_algorithm_local(mod, code, alg.get("parameters") if alg else None)
                    doc.patch_bypass_local(mod, bool(ef.get("enabled", False)))
                    params = ef.get("parameters")
                    if isinstance(params, list):
                        for pslot, pval in enumerate(params[:15]):
                            if pval is not None:
                                doc.patch_param_local(mod, pslot, float(pval))

            req_fn = str(item.get("pcFilename") or item.get("filename") or "").strip()
            if req_fn:
                fname = os.path.basename(req_fn)
                fname = "".join(c if c.isalnum() or c in "._- " else "_" for c in fname).strip()
            else:
                safe = "".join(c if c.isalnum() or c in " _-" else "_" for c in clean_name).strip() or "Mobile_Preset"
                fname = f"{safe}.prst"
            if not fname.lower().endswith(".prst"):
                fname += ".prst"
            full = os.path.join(OFFLINE_PRESETS_DIR, fname)
            with open(full, "wb") as f:
                f.write(doc.to_bytes())
            saved.append({"id": item.get("id"), "filename": fname, "name": clean_name})

        return {
            "ok": True,
            "count": len(saved),
            "saved": saved,
            "list": self.list_offline_presets()["presets"],
        }

    def push_offline_to_device(self, filename: str | None = None, save_slot: int | None = None) -> dict:
        """Apply an offline .prst safely to the live GP-200 buffer using MX42/MX43 native live commands,
        and optionally commit it to save_slot (with automatic pre-backup)."""
        if filename:
            clean = os.path.basename(filename)
            full = os.path.join(OFFLINE_PRESETS_DIR, clean)
            if not os.path.isfile(full):
                raise FileNotFoundError(f"Preset offline no encontrado: {clean}")
            with open(full, "rb") as f:
                src = PresetDocument(f.read())
            src_chain = src.extract_dual_chain_local()
        elif self.offline_doc is not None:
            src = PresetDocument(self.offline_doc.to_bytes())
            src_chain = dict(self.offline_chain)
        else:
            raise RuntimeError("No hay ningún preset offline seleccionado.")

        # Exit offline mode and ensure fresh hardware connection (handles USB replug cleanly)
        self.offline_mode = False
        if not self.connected or not self.midi.is_open:
            self.connect()
        else:
            try:
                self._wait_idle(timeout=0.8)
            except Exception:
                self.connect()

        with self.midi.lock:
            # 1. Pre-check hardware DSP/RAM admission BEFORE modifying anything on the GP-200
            if self.supports(256):
                codes = tuple(int(src.get_effect(m)["code"]) for m in range(11))
                st, _, _, _, _ = self.midi.mxe_request(4, 0, payload=struct.pack("<11I", *codes), timeout=1.0)
                if st != 0:
                    raise RuntimeError(
                        f"La GP-200 rechazó este preset en PresetAdmission (status={st}): revisá límite DSP/RAM o si el slot NAM elegido está vacío en la pedalera."
                    )

            # 2. If saving to a specific slot, switch to it first so edits apply directly onto it
            if save_slot is not None:
                slot = int(save_slot)
                if not (0 <= slot <= 255):
                    raise ValueError("Slot destino fuera de rango (0..255).")
                self.midi.write_records([(0x1008, struct.pack("<HH", 0, slot))])
                self._wait_idle()

            if self.auto_cab_match:
                val = struct.pack("<HH", 36, 0)
                self.midi.write_records([(0x1008, val)])
                time.sleep(0.05)
                self.auto_cab_match = False

            cur_doc = self._read_active_doc()

            # 3. Release any currently active NAM slot first to respect single-NAM admission
            released_nam_slots = set()
            for m in range(11):
                cur_id = self.catalog.identity(m, cur_doc.get_effect(m)["code"])
                if cur_id["family"] == 11 and not cur_id["isNone"]:
                    none_nam = self.catalog.wire_code(m, 11, 32)
                    self.midi.write_records([(0, bytes(4)), (0x16, struct.pack("<BBHI", m, 0, 0, none_nam))])
                    self._wait_idle()
                    released_nam_slots.add(m)

            # 4. Set algorithms for changed blocks (non-NAM first, NAM after)
            for m in range(11):
                want_code = src.get_effect(m)["code"]
                cur_code = cur_doc.get_effect(m)["code"]
                if cur_code != want_code or m in released_nam_slots:
                    self.midi.write_records([(0, bytes(4)), (0x16, struct.pack("<BBHI", m, 0, 0, want_code))])
                    self._wait_idle()

            # 5. Send parameters and bypass for all 11 blocks
            for m in range(11):
                want_ef = src.get_effect(m)
                want_code = want_ef["code"]
                alg = self.catalog.find_algorithm(m, want_code)
                if alg:
                    for pd in alg.get("parameters", []):
                        pslot = pd["slot"]
                        val = want_ef["parameters"][pslot]
                        if val is not None and math.isfinite(val):
                            self.midi.write_records([
                                (0, bytes(4)),
                                (5, struct.pack("<BBHIf", m, pslot, 0, want_code, float(val))),
                            ])
                self.midi.write_records([(0, bytes(4)), (0x15, bytes([m, 1 if want_ef["enabled"] else 0, 0, 0]))])

            # 6. Chain order
            rec_val = bytearray(cur_doc.get_chain_record_value())
            rec_val[4:15] = bytes(src.chain)
            self.midi.write_records([(0, bytes(4)), (8, bytes(rec_val))])

            # 7. General (name, volume, tempo, pan, fx loop)
            target_idx = cur_doc.index
            v_name = bytearray(20)
            struct.pack_into("<H", v_name, 0, target_idx)
            clean_src_name = (src.name.strip() or "Preset")[:16]
            nb = clean_src_name.encode("ascii", errors="replace")[:16]
            v_name[4 : 4 + len(nb)] = nb
            self.midi.write_records([(0, bytes(4)), (7, bytes(v_name))])
            self.midi.write_records([(0, bytes(4)), (6, struct.pack("<HH", 0, max(0, min(100, src.volume))))])
            self.midi.write_records([(0, bytes(4)), (6, struct.pack("<HH", 1, max(40, min(250, src.tempo))))])
            self.midi.write_records([(0, bytes(4)), (6, struct.pack("<Hh", 6, max(-100, min(100, src.pan))))])
            self.midi.write_records([(0, bytes(4)), (6, struct.pack("<HH", 3, max(0, min(100, src.fx_send_level))))])
            self.midi.write_records([(0, bytes(4)), (6, struct.pack("<HH", 4, max(0, min(100, src.fx_return_level))))])
            if src.fx_loop_mode <= 1:
                self.midi.write_records([(0, bytes(4)), (6, struct.pack("<HH", 5, src.fx_loop_mode))])

            # 8. CTRL 1..8
            for c in src.controls:
                self.midi.write_records([(0, bytes(4)), (15, struct.pack("<B3xI", c["slot"], c["mask"] & 0x7FF))])

            self._wait_idle()

            # 9. Dual Chain if supported
            if self.supports(8):
                try:
                    cur_ch = self._read_chain_usb()
                    if cur_ch is not None:
                        blend_u = struct.unpack("<I", struct.pack("<f", float(src_chain["blend"])))[0]
                        align_u = struct.unpack("<I", struct.pack("<i", int(src_chain["align"])))[0]
                        body = struct.pack(
                            "<7I",
                            1 if src_chain["enabled"] else 0,
                            int(src_chain["start"]),
                            int(src_chain["split"]),
                            int(src_chain["end"]),
                            blend_u,
                            align_u,
                            1 if src_chain["inverted"] else 0,
                        )
                        payload = body + struct.pack("<I", crc32_bytes(body))
                        self.midi.mxe_request(1, 1, revision=cur_ch["revision"], payload=payload)
                        self._wait_idle()
                except Exception:
                    pass

            # 10. Optional permanent save to target slot (with automatic backup of previous slot!)
            if save_slot is not None:
                slot = int(save_slot)
                ts = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
                bdir = os.path.join(BACKUP_ROOT, "auto-save")
                os.makedirs(bdir, exist_ok=True)
                try:
                    old_doc = self._read_saved_doc(slot)
                    with open(os.path.join(bdir, f"{ts}_{slot_label(slot)}_before_import.prst"), "wb") as f:
                        f.write(old_doc.to_bytes())
                except Exception:
                    pass
                save_val = bytearray(20)
                struct.pack_into("<H", save_val, 0, slot)
                save_val[4 : 4 + len(nb)] = nb
                self.midi.write_records([(0x2003, bytes(save_val))])
                self._wait_idle()

            return self.get_full_state()

    # --- EXP 1/2, Quick Knobs, Block Paste, Auto-Sync Poll, User IRs, .gpscene Export/Restore ---
    def set_preset_expression(
        self,
        slot: int,
        module: int,
        parameter: int,
        min_val: float | None = None,
        max_val: float | None = None,
    ) -> dict:
        valid_slots = {0, 1, 2, 16, 17, 18, 32, 33, 34}
        if slot not in valid_slots:
            raise ValueError(f"Slot EXP inválido: {slot}")
        if module != 255 and not (0 <= module <= 10 and 0 <= parameter <= 14):
            raise ValueError("Módulo (0..10 o 255=OFF) o parámetro (0..14) fuera de rango.")
        if self.offline_mode and self.offline_doc is not None:
            self.offline_doc.patch_expression_local(slot, module, parameter, min_val, max_val)
            return self._build_offline_payload()
        with self.midi.lock:
            # TLV 13: destination [slot, module, param, 0]
            self.midi.write_records([(0, bytes(4)), (13, bytes([slot, module & 0xFF, parameter & 0xFF, 0]))])
            if module != 255:
                if max_val is not None and math.isfinite(max_val):
                    self.midi.write_records([(0, bytes(4)), (14, struct.pack("<BBHf", 1, slot, 0, float(max_val)))])
                if min_val is not None and math.isfinite(min_val):
                    self.midi.write_records([(0, bytes(4)), (14, struct.pack("<BBHf", 0, slot, 0, float(min_val)))])
            self._wait_idle()
            return self._get_fast_state()

    def set_preset_quick(self, slot: int, module: int, parameter: int) -> dict:
        if not (0 <= slot <= 2):
            raise ValueError("Quick Knob slot fuera de rango (0..2).")
        if module not in (255, 11, 12) and not (0 <= module <= 10 and 0 <= parameter <= 14):
            raise ValueError("Destino Quick Knob inválido.")
        param_u16 = 255 if module in (11, 12) else (0 if module == 255 else parameter)
        if self.offline_mode and self.offline_doc is not None:
            self.offline_doc.patch_quick_local(slot, module, param_u16)
            return self._build_offline_payload()
        with self.midi.lock:
            self.midi.write_records([(0, bytes(4)), (16, struct.pack("<BBH", slot, module & 0xFF, param_u16))])
            self._wait_idle()
            return self._get_fast_state()

    def apply_block_snapshot(
        self,
        module: int,
        family: int,
        ordinal: int,
        enabled: bool,
        parameters: list[float | None],
    ) -> dict:
        """Apply a complete block (family + ordinal + bypass + all parameters) — used by Paste Block."""
        if not (0 <= module <= 10 and 0 <= family <= 11):
            raise ValueError("Módulo o familia fuera de rango.")
        new_code = self.catalog.wire_code(module, family, ordinal)
        alg = self.catalog.find_algorithm(module, new_code)
        if self.offline_mode and self.offline_doc is not None:
            self.offline_doc.patch_algorithm_local(module, new_code, alg.get("parameters", []) if alg else [])
            for pd in (alg.get("parameters", []) if alg else []):
                ps = pd["slot"]
                if ps < len(parameters) and parameters[ps] is not None and math.isfinite(float(parameters[ps])):
                    self.offline_doc.patch_param_local(module, ps, float(parameters[ps]))
            self.offline_doc.patch_bypass_local(module, bool(enabled))
            return self._build_offline_payload()

        with self.midi.lock:
            doc = self.last_preset or self._read_active_doc()
            new_ident = self.catalog.identity(module, new_code)
            if new_ident["family"] == 11 and not new_ident["isNone"]:
                for m in range(11):
                    if m == module:
                        continue
                    old_id = self.catalog.identity(m, doc.get_effect(m)["code"])
                    if old_id["family"] == 11 and not old_id["isNone"]:
                        none_nam = self.catalog.wire_code(m, 11, 32)
                        self.midi.write_records([(0, bytes(4)), (0x16, struct.pack("<BBHI", m, 0, 0, none_nam))])
                        self._wait_idle()
            self.midi.write_records([(0, bytes(4)), (0x16, struct.pack("<BBHI", module, 0, 0, new_code))])
            self._wait_idle()
            for pd in (alg.get("parameters", []) if alg else []):
                ps = pd["slot"]
                if ps < len(parameters) and parameters[ps] is not None and math.isfinite(float(parameters[ps])):
                    val = struct.pack("<BBHIf", module, ps, 0, new_code, float(parameters[ps]))
                    self.midi.write_records([(0, bytes(4)), (5, val)])
            self.midi.write_records([(0, bytes(4)), (0x15, bytes([module, 1 if enabled else 0, 0, 0]))])
            self._wait_idle()
            return self._get_fast_state()

    def poll_live_state(self) -> dict:
        """Lightweight readback for Auto-Sync with physical GP-200 footswitches & knobs."""
        if self.offline_mode or not self.connected or not self.midi.is_open:
            return {"changed": False, "offlineMode": self.offline_mode, "connected": self.connected}
        if not self.midi.lock.acquire(blocking=False):
            return {"changed": False, "busy": True}
        try:
            doc = self._read_active_doc()
            self.last_preset = doc
            pan = None
            if self.supports(8) and doc.fx_loop_mode >= 0x80:
                chain = self._read_chain_usb()
                if chain and chain.get("enabled") and self.supports(4096):
                    pan = self._read_branch_pan_usb(doc.index)
            else:
                chain = {
                    "enabled": False,
                    "start": 5,
                    "split": 7,
                    "end": 7,
                    "blend": 50.0,
                    "align": 0,
                    "inverted": False,
                    "revision": self.last_chain["revision"] if self.last_chain else 0,
                }
                self.last_chain = chain
                self.last_branch_pan = None
            scene = self._read_scene_state(doc)
            payload = self._build_state_payload(doc, chain, scene, pan=pan, bump_revision=False)
            # Semantic fingerprint of actual preset state (avoids phantom redraws from volatile raw firmware bytes)
            pr = payload.get("preset") or {}
            ef_sig = [
                (
                    e.get("module"),
                    e.get("code"),
                    bool(e.get("enabled")),
                    [round(float(v), 2) if isinstance(v, (int, float)) else v for v in (e.get("parameters") or [])],
                )
                for e in (pr.get("effects") or [])
            ]
            semantic_blob = json.dumps(
                {
                    "idx": doc.index,
                    "name": pr.get("name"),
                    "vol": round(float(pr.get("volume", 0) or 0), 2),
                    "tempo": round(float(pr.get("tempo", 0) or 0), 2),
                    "order": pr.get("order"),
                    "fxMode": pr.get("fxLoopMode"),
                    "fxSend": pr.get("fxLoopSend"),
                    "fxRet": pr.get("fxLoopReturn"),
                    "rw1": doc.routing_word(1),
                    "scene": scene.get("status") if scene else -1,
                    "dc": {
                        "en": bool(chain and chain.get("enabled")),
                        "st": chain.get("start") if chain else None,
                        "sp": chain.get("split") if chain else None,
                        "ed": chain.get("end") if chain else None,
                        "bl": round(float(chain.get("blend", 50.0) or 50.0), 2) if chain else None,
                        "al": chain.get("align") if chain else None,
                        "inv": bool(chain.get("inverted")) if chain else None,
                    },
                    "pan": [round(float(pan["panA"]), 2), round(float(pan["panB"]), 2)] if pan else None,
                    "ef": ef_sig,
                },
                sort_keys=True,
                separators=(",", ":"),
            ).encode("utf-8")
            fp = f"{doc.index}:{crc32_bytes(semantic_blob):08x}"
            changed = fp != self._last_poll_fp
            if changed:
                self._last_poll_fp = fp
                self._bump_revision(payload)
                return {"changed": True, "fingerprint": fp, "state": payload}
            return {"changed": False, "fingerprint": fp}
        except Exception as e:
            return {"changed": False, "error": str(e)}
        finally:
            self.midi.lock.release()

    # --- User IRs (20 slots) ---
    def list_user_irs(self) -> dict:
        slots = []
        if self.connected and not self.offline_mode:
            with self.midi.lock:
                self._refresh_user_ir_names()
                slots = list(self.user_ir_cache)
        else:
            slots = list(self.user_ir_cache)
        if not slots:
            slots = [{"index": i, "state": 1, "name": ""} for i in range(20)]
        return {
            "slots": [
                {
                    "slot": s.get("index", s.get("slot", 0)),
                    "label": f"IR {s.get('index', s.get('slot', 0)) + 1:02d}",
                    "name": s["name"],
                    "used": s["state"] == 0 and bool(s["name"]),
                    "state": s["state"],
                }
                for s in slots
            ],
            "libraryDir": ir_mod.IR_LIB_DIR,
            "localFiles": ir_mod.list_local_irs(),
        }

    def preview_user_ir(self, wav_bytes: bytes, name: str = "User_IR") -> dict:
        parsed = ir_mod.parse_wav_for_gp200(wav_bytes, 0, name)
        return {
            "name": parsed["name"],
            "sourceRate": parsed["sourceRate"],
            "sourceBits": parsed["sourceBits"],
            "sourceChannels": parsed["sourceChannels"],
            "sourceFrames": parsed["sourceFrames"],
            "retainedFrames": parsed["retainedFrames"],
            "curve": parsed["curve"],
        }

    def upload_user_ir(self, slot: int, name: str, wav_bytes: bytes, filename: str = "ir.wav") -> dict:
        if not self.connected:
            raise RuntimeError("Conectá la GP-200 por USB para subir un User IR.")
        parsed = ir_mod.parse_wav_for_gp200(wav_bytes, slot, name)
        saved_wav = ir_mod.save_ir_backup_wav(filename or f"{parsed['name']}.wav", wav_bytes)
        with self.midi.lock:
            self.midi.write_records([(0x100A, parsed["payload"])])
            deadline = time.monotonic() + 3.0
            confirmed = False
            while time.monotonic() < deadline:
                time.sleep(0.18)
                self._refresh_user_ir_names()
                match = next((s for s in self.user_ir_cache if s.get("index", s.get("slot")) == slot), None)
                if match and match["state"] == 0 and match["name"].rstrip(" ") == parsed["name"].rstrip(" "):
                    confirmed = True
                    break
            return {
                "ok": True,
                "confirmed": confirmed,
                "slot": slot,
                "name": parsed["name"],
                "savedWav": saved_wav,
                "sourceRate": parsed["sourceRate"],
                "sourceBits": parsed["sourceBits"],
                "curve": parsed["curve"],
                "irs": self.list_user_irs()["slots"],
            }

    def rename_user_ir(self, slot: int, name: str) -> dict:
        if not (0 <= slot < 20):
            raise ValueError("Slot User IR fuera de rango (0..19).")
        clean = ir_mod.sanitize_ir_name(name)
        val = bytearray(20)
        struct.pack_into("<H", val, 0, slot)
        nb = clean.encode("ascii")[:16]
        val[4 : 4 + len(nb)] = nb
        with self.midi.lock:
            self.midi.write_records([(0x100C, bytes(val))])
            time.sleep(0.15)
            self._refresh_user_ir_names()
            return {"ok": True, "slot": slot, "name": clean, "irs": self.list_user_irs()["slots"]}

    def clear_user_ir(self, slot: int) -> dict:
        if not (0 <= slot < 20):
            raise ValueError("Slot User IR fuera de rango (0..19).")
        with self.midi.lock:
            self.midi.write_records([(0x1008, struct.pack("<HH", 23, slot))])
            time.sleep(0.2)
            self._refresh_user_ir_names()
            return {"ok": True, "slot": slot, "irs": self.list_user_irs()["slots"]}

    # --- Scenes .gpscene Snapshot Export & Restore (MXE1 Service 2) ---
    @staticmethod
    def _scene_snapshot_crc(buf: bytes) -> int:
        tmp = bytearray(buf)
        tmp[36:40] = b"\x00\x00\x00\x00"
        return crc32_bytes(bytes(tmp))

    def _read_full_scene_snapshot_bytes(self) -> tuple[bytes, int]:
        if not self.supports(16):
            raise RuntimeError("Este firmware no soporta snapshot completo de Escenas (Service 2).")
        st, rev, size, token, _ = self.midi.mxe_request(2, 0)
        if st != 0 or size != 4144 or token == 0:
            raise IOError(f"No se pudo iniciar lectura de snapshot de Escenas (status={st}, size={size}).")
        buf = bytearray(size)
        for off in range(0, size, self.max_chunk):
            cst, crev, ca0, _, part = self.midi.mxe_request(2, 1, revision=rev, arg0=off, arg1=token)
            if cst != 0 or crev != rev or ca0 != off or len(part) != min(self.max_chunk, size - off):
                raise IOError(f"Error leyendo bloque de Escenas en offset {off} (status={cst}).")
            buf[off : off + len(part)] = part
        calc_crc = self._scene_snapshot_crc(bytes(buf))
        if calc_crc != rev:
            raise IOError(f"CRC del snapshot de Escenas no coincide (calc={calc_crc:#x} != rev={rev:#x}).")
        return bytes(buf), rev

    def export_scene_bundle(self) -> tuple[str, bytes]:
        if not self.connected or self.offline_mode:
            raise RuntimeError("Conectá la GP-200 en vivo para exportar el paquete de Escenas (.gpscene).")
        with self.midi.lock:
            doc = self._read_active_doc()
            snap_bytes, rev = self._read_full_scene_snapshot_bytes()
            bundle = {
                "schema": "gp200-mod-studio-scene/v1",
                "exportedAt": datetime.datetime.now().isoformat(timespec="seconds"),
                "slot": doc.index,
                "position": slot_label(doc.index),
                "name": doc.name,
                "revision": rev,
                "prstBase64": base64.b64encode(doc.to_bytes()).decode("ascii"),
                "sceneSnapshotBase64": base64.b64encode(snap_bytes).decode("ascii"),
            }
            safe = "".join(c if c.isalnum() or c in " _-" else "_" for c in doc.name).strip() or "Preset"
            fname = f"{slot_label(doc.index)}_{safe}.gpscene"
            raw = json.dumps(bundle, indent=2, ensure_ascii=False).encode("utf-8")
            os.makedirs(SCENES_DIR, exist_ok=True)
            with open(os.path.join(SCENES_DIR, fname), "wb") as f:
                f.write(raw)
            return fname, raw

    def import_scene_bundle(self, raw_bytes: bytes) -> dict:
        if not self.connected or self.offline_mode:
            raise RuntimeError("Conectá la GP-200 en vivo para restaurar un paquete .gpscene.")
        if not self.supports(32):
            raise RuntimeError("Este firmware no soporta restauración de Escenas (SceneRestore).")
        bundle = json.loads(raw_bytes.decode("utf-8"))
        snap_b64 = bundle.get("sceneSnapshotBase64")
        if not snap_b64:
            raise ValueError("Archivo .gpscene inválido (falta sceneSnapshotBase64).")
        snap = base64.b64decode(snap_b64)
        if len(snap) != 4144:
            raise ValueError(f"Tamaño de snapshot .gpscene inválido ({len(snap)} bytes, se esperaban 4144).")
        stored_rev = struct.unpack_from("<I", snap, 36)[0]
        if self._scene_snapshot_crc(snap) != stored_rev:
            raise ValueError("CRC interno del snapshot .gpscene corrupto.")

        with self.midi.lock:
            # First get live revision & slot from device
            cur_snap, live_rev = self._read_full_scene_snapshot_bytes()
            live_slot = struct.unpack_from("<I", cur_snap, 16)[0]
            # Adapt slot header in snapshot to active slot & recompute CRC if needed
            patched = bytearray(snap)
            struct.pack_into("<I", patched, 16, live_slot)
            struct.pack_into("<H", patched, 64, live_slot & 0xFFFF)
            new_crc = self._scene_snapshot_crc(bytes(patched))
            struct.pack_into("<I", patched, 36, new_crc)
            final_snap = bytes(patched)

            # Begin restore (Service 2, Op 2)
            st, _, _, token, _ = self.midi.mxe_request(2, 2, revision=live_rev, arg0=len(final_snap))
            if st != 0 or token == 0:
                raise IOError(
                    f"La GP-200 rechazó iniciar la restauración de Escenas (status={st}). Asegurate de tener el mismo preset/bloques cargados."
                )
            for off in range(0, len(final_snap), self.max_chunk):
                part = final_snap[off : off + self.max_chunk]
                cst, _, _, _, _ = self.midi.mxe_request(2, 3, revision=live_rev, arg0=off, arg1=token, payload=part)
                if cst != 0:
                    raise IOError(f"Chunk de Escenas rechazado en offset {off} (status={cst}).")
            mst, _, _, _, _ = self.midi.mxe_request(2, 4, revision=live_rev, arg0=0, arg1=token)
            if mst != 0:
                raise IOError(f"Commit de Escenas rechazado por la GP-200 (status={mst}).")
            self._wait_idle()
            return self.get_full_state()
