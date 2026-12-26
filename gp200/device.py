"""High-level GP-200 device controller with MX42/MX43 Goaltoday Custom Firmware support."""
import base64
import datetime
import io
import json
import math
import os
import re
import struct
import threading
import time
import zipfile
from urllib.parse import quote

from .catalog import FAMILIES, MODULES, NAM_RECORD_SIZE, Mx42Catalog
from . import fxlab as fxlab_mod
from . import ir as ir_mod
from . import saved_presets as SAVED_PRESETS
from .preset import (
    PresetDocument,
    chain_fx_decode,
    chain_fx_encode,
    chain_fx_group_len,
    slot_label,
)
from .protocol import (
    CAP_FLAGS,
    MBS2_MAGIC,
    MXE_SVC_DRUM,
    MXE_SVC_SCENES_V2,
    RawMidiTransport,
    build_read_request,
    crc32_bytes,
    encode_frames,
)
from .settings import (
    EQ_BY_SELECTOR,
    GLOBAL_BY_SELECTOR,
    SFU2_ACTIONS,
    SFU2_POSITIONS,
    parse_state_records,
)

from .paths import BACKUP_ROOT, CLOUD_PRESETS_DIR, IR_LIB_DIR, NAM_LIB_DIR, OFFLINE_PRESETS_DIR, SCENES_DIR, SNAPTONE_LIB_DIR, VAULT_DIR, atomic_replace
PRESET_NAMES_CACHE = os.path.expanduser("~/.config/gp200-mod-studio/preset-names.json")


class Gp200Device:
    def __init__(self, data_dir: str, artwork_root: str | None = None):
        for _d in (BACKUP_ROOT, OFFLINE_PRESETS_DIR, CLOUD_PRESETS_DIR, SCENES_DIR):
            try:
                os.makedirs(_d, exist_ok=True)
            except Exception:
                pass
        self.catalog = Mx42Catalog(data_dir)
        self.artwork_root = artwork_root
        self._art_index: dict[str, dict[str, str]] | None = None
        self.midi = RawMidiTransport()
        self.midi.on_unsolicited = self._handle_unsolicited_records
        self.connected = False
        self.dev_path: str | None = None
        self.format_code: int = 0
        self.identity_hex: str = ""
        self.capabilities: int = 0
        self.cap_list: list[str] = []
        self.mxe_info: dict | None = None
        self.gpforge_info: dict | None = None
        self.mbs2_supported: bool = False
        self.sfu2_supported: bool = False
        self.fxlab_info: dict | None = None
        self._fxlab_targets: list[dict] = fxlab_mod.load_fxlab_targets(data_dir)
        self.ls_scene_names_info: dict | None = None
        self._ls_scene_names_cache: dict[int, list[str | None]] = {}
        self._tuner_until: float = 0.0
        self.gpsnap_info: dict | None = None
        self.gpsnap_settings: dict | None = None
        self.gpsnap_guests: list[dict] = []
        self.gpsnap_guests_by_block: dict[int, list[dict]] = {}
        self.gpsnap_scene_mode: bool = False
        self.gpsnap_active_scene: int | None = None
        self.gpsnap_scenes_cache: dict | None = None
        self._gpsnap_dirty_scenes: bool = False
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
        self._rig_restore_lock = threading.Lock()
        self._rig_restore_cancel = threading.Event()
        self._rig_restore_state: dict = {"running": False, "pct": 0, "stage": "", "detail": "", "done": False, "error": None}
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
        self._last_organizer_undo: dict | None = None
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
        self._restore_lock = threading.RLock()
        self._restore_cancel = threading.Event()
        self._restore_state: dict = {
            "running": False,
            "done": False,
            "cancelled": False,
            "error": None,
            "backupId": "",
            "current": 0,
            "total": 0,
            "pct": 0,
            "currentLabel": "",
            "scenesRestored": 0,
            "errors": 0,
            "restoreScenes": True,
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

    def _handle_unsolicited_records(self, recs: list[tuple[int, bytes]]):
        """Follow physical pedal actions from GP-Snap unsolicited 0x200C OP_NOTIFY packets."""
        from . import gpsnap as gpsnap_mod

        for rtype, rdata in recs:
            if rtype != gpsnap_mod.SERVICE_TYPE:
                continue
            ev = gpsnap_mod.decode_notify(rdata)
            if not ev:
                continue
            self.gpsnap_scene_mode = bool(ev["sceneMode"])
            self.gpsnap_active_scene = ev["activeScene"]
            if ev["events"] & 0x06:  # RECORD or SETTINGS changed on pedal
                self._gpsnap_dirty_scenes = True

    def supports(self, bit: int) -> bool:
        return (self.capabilities & bit) == bit

    def _wait_idle(self, timeout: float = 3.0):
        if not self.supports(16):  # SceneSnapshot
            time.sleep(0.025)
            return
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            st, _, _, _, _ = self.midi.mxe_request(2, 0)
            if st == 0:
                return
            if st not in (1, 3):
                raise IOError(f"MX42 readiness rechazado (status={st}).")
            time.sleep(0.003)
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

    def _gpf_ver(self) -> int:
        if isinstance(self.gpforge_info, dict):
            return int(self.gpforge_info.get("version") or 0)
        return 0

    def _scene_mailbox(self, slot: int, vol_code: int, cmd: int, fast: bool = False) -> int:
        if cmd not in (0, 19):
            self._scene_cooldown(0.12 if (fast and cmd in (3, 4, 5, 6, 11, 12, 13, 14)) else 0.52)
        val = bytearray(12)
        val[0] = 10
        val[1] = 15
        struct.pack_into("<II", val, 4, vol_code & 0xFFFFFFFF, 0x53430000 | ((slot & 0xFF) << 8) | (cmd & 0xFF))

        def is_scene_reply(t: int, v: bytes) -> bool:
            if not (
                t == 5
                and len(v) == 12
                and v[0] == 10
                and v[1] == 15
                and v[9] == (slot & 0xFF)
                and v[11] == 0x53
                and v[10] in (0x43, 0x52)
            ):
                return False
            if cmd == 19:
                return (v[8] >> 2) == 8
            return v[8] <= 5 or (v[8] >> 2) == 2

        recs = self.midi.write_records(
            [(0, bytes(4)), (5, bytes(val))],
            match_fn=lambda rs: any(is_scene_reply(t, v) for t, v in rs),
            timeout=3.0,
        )
        if cmd not in (0, 19):
            self._last_scene_cmd_at = time.monotonic()
        matched = [v for t, v in recs if is_scene_reply(t, v)]
        return matched[-1][8]

    def _lsn1_max_scenes(self) -> int:
        return int((self.ls_scene_names_info or {}).get("maxScenes", 0))

    def _scene_info_from_code(self, code: int, has_eh: bool | None = None) -> dict:
        gpf_v = self._gpf_ver()
        lsn_max = self._lsn1_max_scenes()
        max_sc = 8 if (self.mbs2_supported or gpf_v >= 2030 or lsn_max >= 8) else 4
        if code == 5:
            act = "BASE"
        elif 0 <= code <= 3:
            act = code
        elif 8 <= code <= 11:
            act = code - 4
        else:
            act = None
        prev_eh = bool((self.last_scene_info or {}).get("hasEH"))
        eff_eh = prev_eh if has_eh is None else bool(has_eh)
        if lsn_max >= 8 or (isinstance(act, int) and act >= 4):
            eff_eh = True
        info = {
            "supported": self.supports(16),
            "baseSupported": self.supports(64) or self.mbs2_supported,
            "mbs2": self.mbs2_supported,
            "maxScenes": max_sc,
            "hasEH": eff_eh,
            "status": code,
            "enabled": code != 4,
            "activeScene": act,
            "hasScenes": code != 4,
            "hasBase": code != 4,
            "revision": self.last_scene_rev,
        }
        if self.ls_scene_names_info and self.last_preset is not None:
            cached_names = self._ls_scene_names_cache.get(int(self.last_preset.index) & 0xFF)
            if cached_names is not None:
                info["customSceneNames"] = True
                info["sceneNames"] = list(cached_names)
        self.last_scene_status = code
        self.last_scene_info = info
        return info

    def _read_mbs2_header_locked(self) -> tuple[int, int, int, int] | None:
        """Fast read of MBS2 header (slot, mode, presence, active) via 7/0 + single 7/1 chunk 0."""
        try:
            st, rev, size, token, _ = self.midi.mxe_request(MXE_SVC_SCENES_V2, 0, timeout=0.6)
            if st != 0 or size != 6800 or token == 0:
                return None
            cst, crev, ca0, _, part = self.midi.mxe_request(
                MXE_SVC_SCENES_V2, 1, revision=rev, arg0=0, arg1=token, timeout=0.8
            )
            if cst != 0 or crev != rev or ca0 != 0 or len(part) < 40:
                return None
            mg, ver, plen, _gen, sl, mode, pres, act, _hb = struct.unpack_from("<9I", part, 0)
            if mg != MBS2_MAGIC or ver != 2 or plen != 6800:
                return None
            self.last_scene_rev = rev
            return int(sl), int(mode), int(pres), int(act)
        except Exception:
            return None

    def _read_mbs2_snapshot_locked(self) -> tuple[bytes, int]:
        """Read full 6800-byte MBS2 snapshot via MXE1 service 7 (7/0 + 7/1 chunks) and verify CRC32."""
        st, rev, size, token, _ = self.midi.mxe_request(MXE_SVC_SCENES_V2, 0, timeout=1.5)
        if st != 0 or size != 6800 or token == 0:
            raise IOError(f"No se pudo iniciar lectura MBS2 de 8 Escenas (status={st}, size={size}).")
        buf = bytearray(size)
        chunk = 1024 if self.max_chunk >= 1024 else self.max_chunk
        for off in range(0, size, chunk):
            cst, crev, ca0, _, part = self.midi.mxe_request(
                MXE_SVC_SCENES_V2, 1, revision=rev, arg0=off, arg1=token, timeout=2.0
            )
            expected_n = min(chunk, size - off)
            if cst != 0 or crev != rev or ca0 != off or len(part) != expected_n:
                raise IOError(f"Error leyendo bloque MBS2 en offset {off} (status={cst}).")
            buf[off : off + expected_n] = part
        mg, ver, plen = struct.unpack_from("<3I", buf, 0)
        if mg != MBS2_MAGIC or ver != 2 or plen != 6800:
            raise IOError("Cabecera MBS2 (6800B) inválida.")
        calc_crc = self._scene_snapshot_crc(bytes(buf))
        if calc_crc != rev:
            raise IOError(f"CRC del snapshot MBS2 no coincide (calc={calc_crc:#x} != rev={rev:#x}).")
        self.last_scene_rev = rev
        return bytes(buf), rev

    def _write_mbs2_snapshot_locked(self, snap: bytes, dest_rev: int) -> None:
        """Write full 6800-byte MBS2 snapshot to RAM via MXE1 service 7 (7/2 -> 7/3 -> 7/4)."""
        if len(snap) != 6800:
            raise ValueError(f"Snapshot MBS2 debe medir 6800 bytes (recibido {len(snap)}).")
        st, _, _, token, _ = self.midi.mxe_request(MXE_SVC_SCENES_V2, 2, revision=dest_rev, arg0=6800, timeout=2.0)
        if st != 0 or token == 0:
            raise IOError(f"La GP-200 rechazó iniciar escritura MBS2 (status={st}).")
        chunk = 1024 if self.max_chunk >= 1024 else self.max_chunk
        try:
            for off in range(0, 6800, chunk):
                part = snap[off : off + chunk]
                cst, _, _, _, _ = self.midi.mxe_request(
                    MXE_SVC_SCENES_V2, 3, revision=dest_rev, arg0=off, arg1=token, payload=part, timeout=2.0
                )
                if cst != 0:
                    raise IOError(f"Chunk MBS2 rechazado en offset {off} (status={cst}).")
            mst, _, _, _, _ = self.midi.mxe_request(MXE_SVC_SCENES_V2, 4, revision=dest_rev, arg0=0, arg1=token, timeout=3.0)
            if mst != 0:
                if mst == 7:
                    raise IOError("El banco de 8 Escenas excede el límite de 380 bytes en la GP-200.")
                raise IOError(f"Commit MBS2 (7/4) rechazado por la GP-200 (status={mst}).")
        except Exception:
            try:
                self.midi.mxe_request(MXE_SVC_SCENES_V2, 6, timeout=1.0)
            except Exception:
                pass
            raise

    def _read_scene_state(self, doc: PresetDocument) -> dict:
        if not self.supports(16):
            info = {
                "supported": False,
                "baseSupported": False,
                "mbs2": False,
                "maxScenes": 4,
                "hasEH": False,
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
        has_eh = False
        if self.mbs2_supported and code != 4:
            hdr = self._read_mbs2_header_locked()
            if hdr is not None:
                sl, mode, pres, act = hdr
                if sl == doc.index:
                    has_eh = pres == 255
                    if mode != 3:
                        code = 4
                    elif act == 255:
                        code = 5
                    elif 0 <= act <= 3:
                        code = act
                    elif 4 <= act <= 7:
                        code = act + 4
        elif self._gpf_ver() >= 2030 and code != 4:
            try:
                q19 = self._scene_mailbox(doc.index, vol_code, 19)
                has_eh = bool(q19 & 1)
            except Exception:
                has_eh = False
        elif self._lsn1_max_scenes() >= 8 and code != 4:
            has_eh = True
            try:
                st_l, _, _, _, p_l = self.midi.mxe_request(0x45, 0, payload=b"LSN1\x00\x00\x00\x00", timeout=0.35)
                if st_l == 0 and len(p_l) >= 10 and p_l[:4] == b"LSN1" and p_l[4] == 0:
                    cur_sc = int(p_l[8])
                    if 4 <= cur_sc <= 7:
                        code = cur_sc + 4
            except Exception:
                pass
        info = self._scene_info_from_code(code, has_eh=has_eh)
        if self.ls_scene_names_info:
            names = self._read_lsn1_scene_names_locked(doc.index)
            info["customSceneNames"] = True
            info["sceneNames"] = names
            self.last_scene_info = info
        return info

    def _read_lsn1_scene_names_locked(self, slot: int) -> list[str | None]:
        s = int(slot) & 0xFF
        try:
            req_p = b"LSN1" + bytes([1, s, 0, 0])
            st, _, _, _, p = self.midi.mxe_request(0x45, 1, payload=req_p, timeout=0.6)
            if st == 0 and len(p) >= 8 + 128 and p[:4] == b"LSN1" and p[4] == 1:
                names: list[str | None] = []
                for sc in range(8):
                    raw = p[8 + sc * 16 : 8 + (sc + 1) * 16].split(b"\x00", 1)[0]
                    nm = raw.decode("ascii", errors="ignore").strip()
                    names.append(nm if nm else None)
                self._ls_scene_names_cache[s] = names
                return list(names)
        except Exception:
            pass
        return list(self._ls_scene_names_cache.get(s, [None] * 8))

    def get_lsn1_scene_names(self, slot: int | None = None) -> dict:
        with self.midi.lock:
            if not self.connected or not self.ls_scene_names_info:
                return {"supported": False, "slot": None, "names": [None] * 8}
            target_slot = int(slot) if slot is not None else (int(self.last_preset.index) if self.last_preset else 0)
            names = self._read_lsn1_scene_names_locked(target_slot)
            return {
                "supported": True,
                "slot": target_slot,
                "maxScenes": int(self.ls_scene_names_info.get("maxScenes", 4)),
                "tag": self.ls_scene_names_info.get("tag", ""),
                "names": names,
            }

    def set_lsn1_scene_name(self, scene: int, name: str, slot: int | None = None) -> dict:
        with self.midi.lock:
            if not self.connected or not self.ls_scene_names_info:
                raise RuntimeError("El firmware conectado no soporta nombres de escena LSN1 (MXE1 0x45).")
            sc = int(scene)
            if not (0 <= sc < 8):
                raise ValueError("Índice de escena inválido (0..7).")
            target_slot = int(slot) if slot is not None else (int(self.last_preset.index) if self.last_preset else 0)
            target_slot &= 0xFF
            clean = "".join(ch for ch in str(name or "") if 0x20 <= ord(ch) <= 0x7E).strip()[:15]
            raw16 = clean.encode("ascii") + b"\x00" * (16 - len(clean))
            req_p = b"LSN1" + bytes([2, target_slot, sc, 0]) + raw16
            st, _, _, _, p = self.midi.mxe_request(0x45, 2, payload=req_p, timeout=1.0)
            if st != 0 or len(p) < 8 or p[:4] != b"LSN1" or p[7] != 0:
                raise RuntimeError(f"Error guardando nombre de escena en GP-200 (st={st}).")
            cur_list = list(self._ls_scene_names_cache.get(target_slot, [None] * 8))
            cur_list[sc] = clean if clean else None
            self._ls_scene_names_cache[target_slot] = cur_list
            if self.last_preset and int(self.last_preset.index) == target_slot and isinstance(self.last_scene_info, dict):
                self.last_scene_info["customSceneNames"] = True
                self.last_scene_info["sceneNames"] = list(cur_list)
            dev_payload = (
                self._build_state_payload(
                    self.last_preset,
                    self.last_chain,
                    self.last_scene_info,
                    bump_revision=True,
                )
                if self.last_preset is not None
                else None
            )
            return {
                "ok": True,
                "slot": target_slot,
                "scene": sc,
                "name": clean,
                "sceneNames": cur_list,
                "device": dev_payload,
            }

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
            # 1. Identity (0x2001) — capture 4-byte hardware/fw identity tag
            self.identity_hex = ""
            id_frames = build_read_request("identity")
            id_recs = self.midi.exchange_frames(id_frames, match_fn=lambda rs: any(t == 0x2001 for t, _ in rs), timeout=2.0)
            for rt, rv in (id_recs or []):
                if rt == 0x2001 and rv:
                    self.identity_hex = rv.hex()
                    break
            # 2. Global state (format_code 0x0200 on V1.8.x, current slot, auto cab match)
            self.format_code, cur_slot, self.auto_cab_match = self._read_global_state()
            # 3. Clean reset of ALL mod states before multi-attempt probing
            self.capabilities = 0
            self.cap_list = []
            self.mxe_info = None
            self.gpforge_info = None
            self.mbs2_supported = False
            self.sfu2_supported = False
            self.fxlab_info = None
            self.catalog.set_pre_32_mode(False)
            self.catalog.set_fxlab_catalog(None)
            self.ls_scene_names_info = None
            self._ls_scene_names_cache = {}
            self.gpsnap_info = None
            self.gpsnap_settings = None
            self.gpsnap_guests = []
            self.gpsnap_guests_by_block = {}
            self.gpsnap_scene_mode = False
            self.gpsnap_active_scene = None
            self.gpsnap_scenes_cache = None
            self._gpsnap_dirty_scenes = False
            self.nam_slots_cache = []
            self.user_ir_cache = []
            self.last_branch_pan = None

            # 3a. Goaltoday MXE1 / GP Forge probe (2 attempts on timeout or BUSY status=4)
            for attempt_timeout in (0.22, 0.34):
                try:
                    st, _, _, _, p = self.midi.mxe_request(0, 0, timeout=attempt_timeout)
                    if st == 0 and len(p) >= 32:
                        ver, flags, nam_slots, fsw, scene_bytes, chunk, families, layout_id = struct.unpack_from("<8I", p, 0)
                        if ver == 1 and layout_id == 0x3149584D:
                            self.capabilities = flags
                            self.max_chunk = chunk if 64 <= chunk <= 1024 else 1024
                            self.cap_list = [name for bit, name in CAP_FLAGS.items() if flags & bit]
                            self.mxe_info = {
                                "version": int(ver),
                                "namSlots": int(nam_slots),
                                "footswitches": int(fsw),
                                "sceneBytes": int(scene_bytes),
                                "maxChunk": int(self.max_chunk),
                                "families": int(families),
                                "modVersion": self._infer_goaltoday_version(flags),
                            }
                            break
                    elif st is not None and st != 4:
                        break
                except Exception:
                    pass
                time.sleep(0.05)

            # 3b. GP Forge MXE1 service 0x47 ("GPF1") probe (2 attempts on timeout or BUSY)
            if self.capabilities:
                gpf_detected = False
                gpf_ver_det = 0
                for attempt_timeout in (0.18, 0.28):
                    try:
                        st_gpf, _, _, _, p_gpf = self.midi.mxe_request(0x47, 0, timeout=attempt_timeout)
                        if st_gpf == 0 and len(p_gpf) >= 20 and struct.unpack_from("<I", p_gpf, 0)[0] == 0x31465047:
                            gpf_ver_det = int(struct.unpack_from("<I", p_gpf, 4)[0])
                            gpf_dsp = int(struct.unpack_from("<I", p_gpf, 16)[0])
                            info_gpf: dict = {
                                "version": gpf_ver_det,
                                "dspPermille": gpf_dsp,
                                "nam3BandEq": gpf_ver_det >= 2022,
                                "scenes8": gpf_ver_det >= 2030,
                                "fsScenes8": gpf_ver_det >= 2031,
                                "dualSlot": gpf_ver_det >= 2030,
                                "splitCd": gpf_ver_det >= 2035,
                                "ampPerScene": gpf_ver_det >= 2036,
                                "noDrum": gpf_ver_det >= 2034,
                            }
                            if gpf_ver_det >= 2021 and len(p_gpf) >= 56:
                                info_gpf["blockDsp"] = [int(struct.unpack_from("<H", p_gpf, 32 + 2 * m)[0]) for m in range(11)]
                                info_gpf["skippedBlocks"] = int(struct.unpack_from("<H", p_gpf, 54)[0])
                            self.gpforge_info = info_gpf
                            gpf_detected = True
                            break
                        elif st_gpf is not None and st_gpf != 4:
                            break
                    except Exception:
                        pass
                    time.sleep(0.04)
                self.catalog.load_gpforge_overlay(gpf_detected, gpf_ver=gpf_ver_det)

                # 3b-ls. Live Studio JS082 Scene Names MXE1 service 0x45 ("LSN1") probe
                for attempt_timeout in (0.16, 0.24):
                    try:
                        st_lsn, _, _, _, p_lsn = self.midi.mxe_request(
                            0x45, 0, payload=b"LSN1\x00\x00\x00\x00", timeout=attempt_timeout
                        )
                        if st_lsn == 0 and len(p_lsn) >= 14 and p_lsn[:4] == b"LSN1" and p_lsn[4] == 0:
                            lsn_ver = int(p_lsn[5])
                            lsn_max = int(p_lsn[6])
                            lsn_tag = p_lsn[10:].split(b"\x00", 1)[0].decode("ascii", errors="replace").strip()
                            self.ls_scene_names_info = {
                                "version": lsn_ver,
                                "maxScenes": lsn_max,
                                "tag": lsn_tag or "LS-JS082",
                            }
                            break
                        elif st_lsn is not None and st_lsn != 4:
                            break
                    except Exception:
                        pass
                    time.sleep(0.03)

                # 3b-084. Goaltoday Custom 0.8.4 discovery: MBS2 (7/7), FX Lab (6/9 + 6/8), SFU2 & 32-model PRE (Drop Tune)
                if not gpf_detected:
                    if self.supports(16):
                        try:
                            st7, _, _, _, p7 = self.midi.mxe_request(MXE_SVC_SCENES_V2, 7, timeout=0.28)
                            if st7 == 0 and len(p7) == 20:
                                mg7, sz7, cap7, _var7, cnt7 = struct.unpack_from("<5I", p7, 0)
                                if mg7 == MBS2_MAGIC and sz7 == 6800 and cap7 == 380 and cnt7 == 8:
                                    self.mbs2_supported = True
                        except Exception:
                            pass
                    try:
                        fxl = fxlab_mod.probe_and_read_fxlab(self.midi, self._fxlab_targets, timeout=0.25)
                        if fxl is not None:
                            self.fxlab_info = fxl
                            self.catalog.set_fxlab_catalog(fxl)
                    except Exception:
                        pass
                    try:
                        s2 = self.midi.sfu2_exchange(op=0)
                        if isinstance(s2, dict) and s2.get("backend") == "sfu2":
                            self.sfu2_supported = True
                    except Exception:
                        pass
                    is_084 = self.mbs2_supported or bool(self.fxlab_info) or self.sfu2_supported
                    if is_084:
                        self.catalog.set_pre_32_mode(True)
                        if isinstance(self.mxe_info, dict):
                            self.mxe_info["modVersion"] = "0.8.4"
                            self.mxe_info["mbs2"] = self.mbs2_supported
                            self.mxe_info["sfu2"] = self.sfu2_supported
                            self.mxe_info["fxLab"] = bool(self.fxlab_info)
                            self.mxe_info["pre32DropTune"] = True
            else:
                self.catalog.load_gpforge_overlay(False, gpf_ver=0)

            # 3c. GP-Snap (Groove Gurus 0x200C) probe — only if not MXE1 (2 attempts on timeout)
            if not self.capabilities:
                try:
                    from . import gpsnap as gpsnap_mod

                    info = None
                    for attempt_timeout in (0.22, 0.34):
                        info = gpsnap_mod.probe_hello(self.midi, timeout=attempt_timeout)
                        if info:
                            break
                        time.sleep(0.05)
                    if info:
                        self.gpsnap_info = info
                        self.gpsnap_settings = gpsnap_mod.read_settings(self.midi)
                        self.gpsnap_guests_by_block = gpsnap_mod.read_all_guests_by_block(self.midi)
                        self.gpsnap_guests = [g for lst in self.gpsnap_guests_by_block.values() for g in lst]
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
            "fwProfile": "offline",
            "firmwareMode": "Modo Offline Studio",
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
            "irCount": sum(1 for s in self.user_ir_cache if s.get("state") == 0 and s.get("name")),
            "catalogRevision": self.catalog.catalog_revision(),
            "presetNames": dict(self.preset_names),
        }
        if bump_revision:
            return self._bump_revision(payload)
        payload["uiRevision"] = self.ui_revision
        return payload

    @staticmethod
    def _infer_goaltoday_version(flags: int) -> str:
        if flags & 131072:
            return "0.8.2+"
        if flags & 8192:
            return "0.8.1+"
        if flags & 4096:
            return "0.8.0"
        if flags & 512:
            return "0.7.x"
        return "MX42"

    def _firmware_profile(self) -> str:
        if self.offline_mode:
            return "offline"
        if self.gpforge_info:
            return "gpforge"
        if self.capabilities:
            return "goaltoday"
        if self.gpsnap_info:
            return "gpsnap"
        return "stock"

    def _firmware_mod_version(self) -> str:
        if self.gpforge_info:
            v = int(self.gpforge_info.get("version") or 0)
            if v >= 2000:
                return f"v{v - 2000}"
            if v >= 100:
                return f"g0.{v // 100}.{v % 100}" if (v % 100) else f"g0.{v // 100}"
            return f"v{v}" if v else "v21"
        if self.capabilities:
            if self.mbs2_supported or self.fxlab_info or self.sfu2_supported:
                return "0.8.4"
            return self._infer_goaltoday_version(self.capabilities)
        if self.gpsnap_info:
            return str(self.gpsnap_info.get("version") or "1.0.0")
        if self.format_code >= 0x0200:
            return "V1.8.x"
        return ""

    @staticmethod
    def firmware_tag_from_info(
        mode: str = "",
        profile: str = "",
        caps: list[str] | None = None,
        filename: str = "",
        has_scenes: bool = False,
        has_nams: bool = False,
    ) -> str:
        """Normalize firmware/mod origin to a short badge code: GT, GPF, GPS, STK, or MOD."""
        fn = str(filename or "")
        if fn:
            m = re.search(r"(?:^|[_\-.])(GPF|GPS|GT|STK|MOD)(?:[_\-.]|$)", fn.upper())
            if m:
                return m.group(1)
        p = str(profile or "").strip().lower()
        md = str(mode or "").strip().lower()
        if p in ("gpforge", "forge", "gpf") or "forge" in md or "gpf1" in md or "neural" in md:
            return "GPF"
        if p in ("gpsnap", "snap", "gps") or "gp-snap" in md or "gpsnap" in md or "gsp1" in md or "groove gurus" in md:
            return "GPS"
        if p in ("goaltoday", "gt") or "goaltoday" in md or "mx42" in md or "mx43" in md:
            return "GT"
        if caps:
            cap_set = {str(c).strip().lower() for c in caps}
            if any(k in cap_set for k in ("namupload", "dualchain", "scenes", "drumlive", "autocabmatch")):
                return "GT"
            return "MOD"
        if p == "stock" or "stock" in md or "valeton" in md or "v1.8" in md:
            return "STK"
        if has_nams or has_scenes:
            return "GT"
        if p and p != "offline":
            return "MOD"
        return ""

    def current_firmware_tag(self) -> tuple[str, str]:
        """Return (shortTag, humanModeLabel) for the active GP-200 or last synced Rig Vault."""
        if self.connected and not self.offline_mode:
            prof = self._firmware_profile()
            mode_lbl = self._firmware_mode_label()
            tag = self.firmware_tag_from_info(mode=mode_lbl, profile=prof, caps=self.cap_list) or "STK"
            return tag, mode_lbl
        meta = self._vault_load_meta()
        saved_tag = str(meta.get("firmwareTag") or "").strip().upper()
        saved_mode = str(meta.get("firmwareMode") or "").strip()
        if saved_tag in ("GT", "GPF", "GPS", "STK", "MOD"):
            return saved_tag, saved_mode
        if saved_mode:
            inferred = self.firmware_tag_from_info(mode=saved_mode)
            if inferred:
                return inferred, saved_mode
        _, _, gl_path = self._vault_slot_dirs()
        if os.path.isfile(gl_path):
            try:
                with open(gl_path, "r", encoding="utf-8") as gf:
                    gobj = json.load(gf)
                gt = str(gobj.get("firmwareTag") or "").strip().upper()
                gm = str(gobj.get("firmwareMode") or "").strip()
                if gt in ("GT", "GPF", "GPS", "STK", "MOD"):
                    return gt, gm
                inferred = self.firmware_tag_from_info(mode=gm)
                if inferred:
                    return inferred, gm
            except Exception:
                pass
        if (meta.get("nams") or {}) or (meta.get("scenes") or []):
            return "GT", "Mod Goaltoday"
        return "STK", "Valeton GP-200 Stock"

    def _firmware_mode_label(self) -> str:
        if self.gpforge_info:
            vtxt = self._firmware_mod_version()
            return f"GP Forge ({vtxt} · MX42)"
        if self.capabilities:
            gv = self._firmware_mod_version()
            return f"Mod Goaltoday v{gv} (MX42)" if gv and gv != "MX42" else "Mod Goaltoday (MX42)"
        if self.gpsnap_info:
            ver = self.gpsnap_info.get("version") or "1.0.0"
            return f"GP-Snap v{ver} (Groove Gurus)"
        if self.format_code >= 0x0200:
            return "Valeton GP-200 Stock (V1.8.x)"
        return "Stock Valeton"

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
        if self.gpforge_info and isinstance(self.gpforge_info.get("dspPermille"), int):
            hw_pct = round(max(0.0, min(100.0, self.gpforge_info["dspPermille"] / 10.0)), 1)
            dsp["estimatedPct"] = hw_pct
            dsp["activePct"] = hw_pct
            dsp["headroomPct"] = round(max(0.0, 100.0 - hw_pct), 1)
            dsp["hwRealDsp"] = True
            dsp["badge"] = "GPF REAL"
        eff_scene = scene
        if self.gpsnap_info and not self.supports(16):
            act_sc = self.gpsnap_active_scene if self.gpsnap_active_scene is not None else ("BASE" if self.gpsnap_scene_mode else None)
            meta = self.gpsnap_scenes_cache if (self.gpsnap_scenes_cache and self.gpsnap_scenes_cache.get("slot") == doc.index) else None
            ctrls_all = meta.get("ctrls") if meta else [[0, 0, 0, 0]] * 4
            act_ctrls = ctrls_all[self.gpsnap_active_scene] if (isinstance(self.gpsnap_active_scene, int) and 0 <= self.gpsnap_active_scene < 4) else [0, 0, 0, 0]
            eff_scene = {
                "supported": True,
                "backend": "gpsnap",
                "enabled": bool(self.gpsnap_scene_mode),
                "activeScene": act_sc,
                "sceneNames": meta["names"] if meta else [None, None, None, None],
                "savedMask": meta["savedMask"] if meta else 0,
                "activeCtrls": act_ctrls,
                "tapTempo": (self.gpsnap_settings or {}).get("tapTempo", "preset"),
                "status": self.gpsnap_active_scene if self.gpsnap_active_scene is not None else (5 if self.gpsnap_scene_mode else 4),
                "revision": self.last_scene_rev,
            }
        payload = {
            "connected": True,
            "offlineMode": False,
            "offlineFilename": None,
            "devicePath": self.dev_path,
            "fwProfile": self._firmware_profile(),
            "fwModVersion": self._firmware_mod_version(),
            "formatCode": self.format_code,
            "identityHex": self.identity_hex,
            "mxeInfo": self.mxe_info,
            "isCustomFirmware": (self.capabilities != 0) or bool(self.gpsnap_info),
            "firmwareMode": self._firmware_mode_label(),
            "activeModProfile": self.catalog.active_mod_profile,
            "gpforge": self.gpforge_info,
            "mbs2Supported": self.mbs2_supported,
            "sfu2Supported": self.sfu2_supported,
            "fxlab": (
                {
                    "supported": True,
                    "ready": bool(self.fxlab_info.get("ready")),
                    "generation": int(self.fxlab_info.get("generation") or 0),
                    "installedCount": len(self.fxlab_info.get("installed") or []),
                }
                if self.fxlab_info
                else None
            ),
            "liveStudioMod": self.ls_scene_names_info,
            "gpforgeExt": doc.extract_gpforge_extensions(self.catalog, self._gpf_ver()),
            "gpsnap": self.gpsnap_info,
            "gpsnapGuestFamilies": sorted({int(g["fromBlock"]) for g in self.gpsnap_guests}),
            "gpsnapGuestsByBlock": {
                str(blk): [int(g["fxid"]) for g in lst]
                for blk, lst in self.gpsnap_guests_by_block.items()
                if lst
            },
            "modProfile": self.catalog.active_mod_profile,
            "capabilities": self.cap_list + (["GpSnapScenes"] if self.gpsnap_info else []),
            "capabilitiesMask": self.capabilities,
            "autoCabMatch": self.auto_cab_match,
            "preset": preset_dict,
            "dualChain": enriched_chain,
            "scenes": eff_scene,
            "dsp": dsp,
            "namCount": sum(1 for s in self.nam_slots_cache if s.get("used")),
            "irCount": sum(1 for s in self.user_ir_cache if s.get("state") == 0 and s.get("name")),
            "catalogRevision": self.catalog.catalog_revision(),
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
            if self.gpsnap_info:
                self._refresh_gpsnap_slot_cache(doc.index)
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

    def select_preset(self, slot: int, fast: bool = False) -> dict:
        if self.offline_mode:
            raise RuntimeError("Estás en Modo Offline Studio. Salí del Modo Offline para cambiar presets en la GP-200.")
        if not (0 <= slot <= 255):
            raise ValueError("Preset fuera de rango (0..255).")
        with self.midi.lock:
            self._tuner_until = 0.0
            self.midi.write_records([(0x1008, struct.pack("<HH", 0, slot))])
            self._wait_idle()
            doc = self._read_active_doc()
            self.last_preset = doc
            if self.gpsnap_info:
                self.gpsnap_active_scene = None
                self._refresh_gpsnap_slot_cache(doc.index)
            # In fast Gig Mode, skip Dual Chain / Pan reads (not shown in Gig View)
            pan = None
            if (not fast) and self.supports(8) and doc.fx_loop_mode >= 0x80:
                chain = self._read_chain_usb()
                if chain and chain.get("enabled") and self.supports(4096):
                    pan = self._read_branch_pan_usb(doc.index)
            else:
                chain = self.last_chain if (fast and self.last_chain) else {
                    "enabled": False,
                    "start": 5,
                    "split": 7,
                    "end": 7,
                    "blend": 50.0,
                    "align": 0,
                    "inverted": False,
                    "revision": self.last_chain["revision"] if self.last_chain else 0,
                }
                if not fast:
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
        if module == 10 and param_slot in (13, 14):
            raise ValueError("En el bloque físico VOL (10) los slots 13 y 14 están reservados para CHAIN/BLEND.")
        if not math.isfinite(value):
            raise ValueError("Valor no finito.")
        if self.offline_mode and self.offline_doc is not None:
            self.offline_doc.patch_param_local(module, param_slot, float(value))
            self._build_offline_payload()
            return {"ok": True, "module": module, "slot": param_slot, "value": float(value), "uiRevision": self.ui_revision}
        with self.midi.lock:
            doc = self.last_preset or self._read_active_doc()
            ef_cur = doc.get_effect(module)
            code = ef_cur["code"]
            recs_to_send = [(0, bytes(4))]
            # GP Forge v22+: enable NAM 3-band EQ by stamping NAMEQM (18197.0) at param slot 14
            if param_slot in (2, 3, 4) and self._gpf_ver() >= 2022:
                ident_m = self.catalog.identity(module, code)
                if ident_m.get("family") == 11 and ef_cur["parameters"][14] != 18197.0:
                    recs_to_send.append((5, struct.pack("<BBHIf", module, 14, 0, code, 18197.0)))
                    doc.patch_param_local(module, 14, 18197.0)
            val = struct.pack("<BBHIf", module, param_slot, 0, code, float(value))
            recs_to_send.append((5, val))
            self.midi.write_records(recs_to_send)
            doc.patch_param_local(module, param_slot, float(value))
            self.last_preset = doc
            self.ui_revision += 1
            if isinstance(self._last_state_cache, dict):
                try:
                    efs = self._last_state_cache.get("preset", {}).get("effects")
                    if isinstance(efs, list) and 0 <= module < len(efs):
                        params = efs[module].get("parameters")
                        if isinstance(params, list) and 0 <= param_slot < len(params):
                            params[param_slot] = float(value)
                    self._last_state_cache["uiRevision"] = self.ui_revision
                except Exception:
                    pass
            return {"ok": True, "module": module, "slot": param_slot, "value": float(value), "uiRevision": self.ui_revision}

    def set_algorithm(self, module: int, family: int, ordinal: int, native_code: int | None = None) -> dict:
        if not (0 <= module <= 10 and 0 <= family <= 11):
            raise ValueError("Módulo o familia fuera de rango.")
        ordinal = self.catalog.resolve_ordinal(family, ordinal, native_code)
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
            use_native_auto_cab = (
                family == 3
                and self.auto_cab_match
                and self.supports(2)
                and self.supports(131072)
            )
            if self.auto_cab_match and not use_native_auto_cab:
                self.set_auto_cab_match(False)

            doc = self.last_preset or self._read_active_doc()
            if self.gpsnap_info and not self.capabilities and family != module and (family, ordinal) in self.catalog.algorithms:
                # GP-Snap Guest effects use real Valeton nativeCode rather than Goaltoday's 0xE9 universal wire code
                new_code = int(self.catalog.algorithms[(family, ordinal)]["nativeCode"])
            else:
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

            if use_native_auto_cab:
                # Goaltoday 1.2.6 (bits 1 + 17): tag bytes 1..3 = AC FF FF so GP-200 applies Auto CAB Match natively
                sel_val = struct.pack("<BBHI", module, 0xAC, 0xFFFF, new_code)
            else:
                sel_val = struct.pack("<BBHI", module, 0, 0, new_code)
            self.midi.write_records([(0, bytes(4)), (0x16, sel_val)])
            self._wait_idle()
            # GP Forge v22+: initialize NAM 3-band EQ marker (NAMEQM = 18197.0) on param slot 14
            if new_ident["family"] == 11 and not new_ident["isNone"] and self._gpf_ver() >= 2022:
                eq_recs = [(0, bytes(4)), (5, struct.pack("<BBHIf", module, 14, 0, new_code, 18197.0))]
                for eq_s in (2, 3, 4):
                    eq_recs.append((5, struct.pack("<BBHIf", module, eq_s, 0, new_code, 0.0)))
                self.midi.write_records(eq_recs)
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

    def get_gpsnap_scenes(self) -> dict:
        """Read full GP-Snap (Groove Gurus) 0x200C scene record, names, CTRLs, tapTempo and guests."""
        from . import gpsnap as gpsnap_mod

        if not self.gpsnap_info:
            raise RuntimeError("La pedalera conectada no tiene GP-Snap (Groove Gurus) activo.")
        with self.midi.lock:
            doc = self._read_active_doc()
            self.last_preset = doc
            owner_ref, raw = gpsnap_mod.read_scene_record_raw(self.midi, doc.index)
            rec = gpsnap_mod.decode_scene_record(raw) if raw else {"owner": owner_ref, "scenes": [None, None, None, None], "pre2": None}
            self._refresh_gpsnap_slot_cache(doc.index, rec)
            hello = gpsnap_mod.probe_hello(self.midi, timeout=0.4) or self.gpsnap_info
            self.gpsnap_info = hello
            settings = gpsnap_mod.read_settings(self.midi) or self.gpsnap_settings or {"tapTempo": "preset"}
            self.gpsnap_settings = settings
            guests = gpsnap_mod.read_guests(self.midi, block=0)
            self.gpsnap_guests = guests
            sc_list = gpsnap_mod.read_scene_list(self.midi)
            presets_with_scenes = []
            for r in sc_list.get("records", []):
                sl = r.get("slot")
                if sl is not None and 0 <= sl <= 255:
                    pos = f"{sl // 4 + 1:02d}-{'ABCD'[sl % 4]}"
                    presets_with_scenes.append({
                        "slot": sl,
                        "position": pos,
                        "name": self.preset_names.get(str(sl), ""),
                        "scenesMask": r.get("scenesMask", 0),
                    })
            preset_dict = doc.to_dict(self.catalog, artwork_resolver=self.resolve_artwork)
            blocks = [
                {"slot": i, "family": ef["familyName"], "name": ef["algorithmName"], "enabled": bool(ef["enabled"])}
                for i, ef in enumerate(preset_dict["effects"])
            ]
            scenes_out = []
            for k in range(4):
                sc = rec["scenes"][k]
                if sc:
                    scenes_out.append(
                        {
                            "index": k,
                            "letter": "ABCD"[k],
                            "exists": True,
                            "name": sc.get("name") or f"CENA {'ABCD'[k]}",
                            "mask": sc.get("mask"),
                            "volume": sc.get("volume"),
                            "bpm": sc.get("bpm"),
                            "paramCount": len(sc.get("params") or []),
                            "hasReserve": bool(sc.get("reserve")),
                            "ctrl": list(sc.get("ctrl") or [0, 0, 0, 0]),
                        }
                    )
                else:
                    scenes_out.append(
                        {
                            "index": k,
                            "letter": "ABCD"[k],
                            "exists": False,
                            "name": f"CENA {'ABCD'[k]}",
                            "mask": None,
                            "volume": None,
                            "bpm": None,
                            "paramCount": 0,
                            "hasReserve": False,
                            "ctrl": [0, 0, 0, 0],
                        }
                    )
            base_doc = self._read_saved_doc(doc.index)
            diff_preview = self._compute_gpsnap_diff(doc, base_doc)
            return {
                "slot": doc.index,
                "owner": owner_ref,
                "position": preset_dict["position"],
                "presetName": preset_dict["name"],
                "version": hello.get("version", "1.0.0"),
                "maxFormat": int(hello.get("maxFormat") or 3),
                "storage": hello.get("scenes") or {"used": 0, "free": 42, "total": 42},
                "tapTempo": settings.get("tapTempo", "preset"),
                "activeScene": self.gpsnap_active_scene,
                "sceneMode": self.gpsnap_scene_mode,
                "blocks": blocks,
                "guests": guests,
                "presetsWithScenes": presets_with_scenes,
                "diff": diff_preview,
                "scenes": scenes_out,
            }

    def update_gpsnap_scene(
        self,
        scene_index: int,
        name: str | None = None,
        ctrl: list[int] | None = None,
        delete: bool = False,
    ) -> dict:
        """Update name/CTRLs or delete a single GP-Snap scene on the active preset."""
        from . import gpsnap as gpsnap_mod

        if not self.gpsnap_info:
            raise RuntimeError("La pedalera conectada no tiene GP-Snap activo.")
        if scene_index not in (0, 1, 2, 3):
            raise ValueError("sceneIndex debe ser 0..3 (A..D).")
        max_fmt = int(self.gpsnap_info.get("maxFormat") or 3)
        with self.midi.lock:
            doc = self._read_active_doc()
            self.last_preset = doc
            owner_ref, raw = gpsnap_mod.read_scene_record_raw(self.midi, doc.index)
            rec = (
                gpsnap_mod.decode_scene_record(raw)
                if raw
                else {"owner": owner_ref, "scenes": [None, None, None, None], "pre2": None}
            )
            if delete:
                rec["scenes"][scene_index] = None
                if not any(rec["scenes"]) and not rec.get("pre2"):
                    gpsnap_mod.delete_scene_record(self.midi, doc.index)
                else:
                    encoded = gpsnap_mod.encode_scene_record(owner_ref, rec["scenes"], pre2=rec.get("pre2"))
                    gpsnap_mod.write_scene_record_raw(self.midi, doc.index, encoded)
                if self.gpsnap_active_scene == scene_index:
                    self.gpsnap_active_scene = None
            else:
                sc = rec["scenes"][scene_index]
                if not sc:
                    mask = 0
                    for blk in range(11):
                        if doc.get_effect(blk)["enabled"]:
                            mask |= 1 << blk
                    sc = {
                        "name": f"CENA {'ABCD'[scene_index]}",
                        "mask": mask,
                        "volume": None,
                        "bpm": None,
                        "params": [],
                        "reserve": {},
                        "pre2": None,
                        "ctrl": None,
                    }
                if name is not None:
                    clean_nm = "".join(ch if 32 <= ord(ch) < 127 else "?" for ch in str(name)).strip()[:16]
                    sc["name"] = clean_nm or f"CENA {'ABCD'[scene_index]}"
                if ctrl is not None:
                    if not isinstance(ctrl, list) or len(ctrl) != 4:
                        raise ValueError("ctrl debe ser una lista de 4 máscaras de 11 bits.")
                    masks = [int(m) & 0x7FF for m in ctrl]
                    sc["ctrl"] = masks if any(masks) else None
                rec["scenes"][scene_index] = sc
                encoded = gpsnap_mod.encode_scene_record(owner_ref, rec["scenes"], pre2=rec.get("pre2"))
                try:
                    gpsnap_mod.write_scene_record_raw(self.midi, doc.index, encoded)
                except IOError:
                    # Fallback to format <=3 (without CTRL masks) for older GP-Snap 0.8.x builds
                    if sc.get("ctrl") is not None:
                        sc["ctrl"] = None
                        encoded = gpsnap_mod.encode_scene_record(owner_ref, rec["scenes"], pre2=rec.get("pre2"))
                        gpsnap_mod.write_scene_record_raw(self.midi, doc.index, encoded)
                    else:
                        raise
        return self.get_gpsnap_scenes()

    def _refresh_gpsnap_slot_cache(self, slot: int, rec: dict | None = None):
        from . import gpsnap as gpsnap_mod

        if rec is None:
            try:
                owner_ref, raw = gpsnap_mod.read_scene_record_raw(self.midi, slot)
                rec = gpsnap_mod.decode_scene_record(raw) if raw else {"owner": owner_ref, "scenes": [None, None, None, None], "pre2": None}
            except Exception:
                rec = {"owner": slot + 2, "scenes": [None, None, None, None], "pre2": None}
        names = []
        ctrls = []
        saved_mask = 0
        for k in range(4):
            sc = rec["scenes"][k] if k < len(rec["scenes"]) else None
            if sc:
                names.append(sc.get("name") or f"CENA {'ABCD'[k]}")
                ctrls.append(list(sc.get("ctrl") or [0, 0, 0, 0]))
                saved_mask |= 1 << k
            else:
                names.append(None)
                ctrls.append([0, 0, 0, 0])
        self.gpsnap_scenes_cache = {"slot": slot, "names": names, "ctrls": ctrls, "savedMask": saved_mask}
        return rec

    def _compute_gpsnap_diff(self, cur_doc: PresetDocument, base_doc: PresetDocument) -> dict:
        """Compute human-readable Base -> Live differences and unsupported changes for GP-Snap scenes."""
        rows = []
        dropped = []
        if int(cur_doc.volume) != int(base_doc.volume):
            rows.append({"block": "PRESET", "param": "Volumen", "base": str(int(base_doc.volume)), "now": str(int(cur_doc.volume))})
        if int(cur_doc.tempo) != int(base_doc.tempo):
            rows.append({"block": "PRESET", "param": "Tempo (BPM)", "base": str(int(base_doc.tempo)), "now": str(int(cur_doc.tempo))})
        for blk in range(11):
            cur_ef = cur_doc.get_effect(blk)
            base_ef = base_doc.get_effect(blk)
            cur_alg = self.catalog.find_algorithm(blk, cur_ef["code"])
            base_alg = self.catalog.find_algorithm(blk, base_ef["code"])
            fam_lbl = MODULES[blk]
            if bool(cur_ef["enabled"]) != bool(base_ef["enabled"]):
                rows.append({
                    "block": fam_lbl,
                    "param": "Estado",
                    "base": "ON" if base_ef["enabled"] else "OFF",
                    "now": "ON" if cur_ef["enabled"] else "OFF",
                })
            if int(cur_ef["code"]) != int(base_ef["code"]):
                b_nm = base_alg["name"] if base_alg else hex(base_ef["code"])
                c_nm = cur_alg["name"] if cur_alg else hex(cur_ef["code"])
                if blk in (0, 3, 5) and cur_ef["enabled"]:
                    rows.append({"block": fam_lbl, "param": "Modelo (Reserva)", "base": b_nm, "now": c_nm})
                    continue
                if blk not in (0, 3, 5):
                    dropped.append(f"{fam_lbl}: cambio de modelo ({b_nm} → {c_nm}) solo se guarda en PRE, AMP o CAB")
                else:
                    dropped.append(f"{fam_lbl}: reserva de modelo ({c_nm}) requiere el bloque encendido")
                continue
            pdefs = {int(p["slot"]): p["name"] for p in (cur_alg.get("parameters") if cur_alg else [])}
            cur_p = cur_ef["parameters"]
            base_p = base_ef["parameters"]
            for sl in range(15):
                cv = float(cur_p[sl]) if cur_p[sl] is not None else 0.0
                bv = float(base_p[sl]) if base_p[sl] is not None else 0.0
                if abs(cv - bv) > 1e-2:
                    rows.append({
                        "block": fam_lbl,
                        "param": pdefs.get(sl, f"P{sl + 1}"),
                        "base": f"{bv:.1f}".rstrip("0").rstrip("."),
                        "now": f"{cv:.1f}".rstrip("0").rstrip("."),
                    })
        return {"rows": rows[:40], "dropped": dropped}

    def _gpsnap_apply_live_scene(self, cur_doc: PresetDocument, base_doc: PresetDocument, scene: dict | None):
        """Apply BASE or BASE+scene differences directly into the live GP-200 edit buffer."""
        target_codes = [base_doc.get_effect(b)["code"] for b in range(11)]
        target_en = [bool(base_doc.get_effect(b)["enabled"]) for b in range(11)]
        target_params = [
            [float(v) if v is not None else 0.0 for v in base_doc.get_effect(b)["parameters"]]
            for b in range(11)
        ]
        target_vol = int(base_doc.volume)
        target_bpm = int(base_doc.tempo)

        if scene:
            if scene.get("mask") is not None:
                m = int(scene["mask"])
                for b in range(11):
                    target_en[b] = bool((m >> b) & 1)
            if scene.get("volume") is not None:
                target_vol = int(scene["volume"])
            if scene.get("bpm") is not None:
                target_bpm = int(scene["bpm"])
            for p in (scene.get("params") or []):
                b, sl = int(p["block"]), int(p["slot"])
                if 0 <= b < 11 and 0 <= sl < 15:
                    target_params[b][sl] = struct.unpack("<f", struct.pack("<I", int(p["bits"]) & 0xFFFFFFFF))[0]
            for b_key, r in (scene.get("reserve") or {}).items():
                b = int(b_key)
                if 0 <= b < 11:
                    target_codes[b] = int(r["fxid"])
                    rparams = r.get("params") or []
                    for sl in range(min(15, len(rparams))):
                        target_params[b][sl] = struct.unpack("<f", struct.pack("<I", int(rparams[sl]) & 0xFFFFFFFF))[0]

        # 1. Apply any model changes first (reserves on PRE/AMP/CAB)
        for b in range(11):
            cur_ef = cur_doc.get_effect(b)
            if int(cur_ef["code"]) != int(target_codes[b]):
                sel_val = struct.pack("<BBHI", b, 0, 0, int(target_codes[b]))
                self.midi.write_records([(0, bytes(4)), (0x16, sel_val)])
                time.sleep(0.02)

        # 2. Batch ALL bypass toggles, changed float32 parameters, volume & BPM into ONE atomic SysEx burst!
        batch: list[tuple[int, bytes]] = [(0, bytes(4))]
        for b in range(11):
            cur_ef = cur_doc.get_effect(b)
            code = int(target_codes[b])
            if bool(cur_ef["enabled"]) != target_en[b]:
                batch.append((0x15, bytes([b, 1 if target_en[b] else 0, 0, 0])))
            model_changed = int(cur_ef["code"]) != code
            cur_p = cur_ef["parameters"]
            for sl in range(15):
                cv = float(cur_p[sl]) if cur_p[sl] is not None else 0.0
                tv = float(target_params[b][sl])
                if model_changed or abs(cv - tv) > 1e-3:
                    batch.append((5, struct.pack("<BBHIf", b, sl, 0, code, tv)))

        if int(cur_doc.volume) != target_vol:
            batch.append((6, struct.pack("<HH", 0, max(0, min(100, target_vol)))))
        if int(cur_doc.tempo) != target_bpm:
            batch.append((6, struct.pack("<HH", 1, max(40, min(250, target_bpm)))))

        if len(batch) > 1:
            self.midi.write_records(batch)

    def _gpsnap_scene_action(
        self,
        action: str,
        scene_index: int | None = None,
        name: str | None = None,
        ctrl: list[int] | None = None,
    ) -> dict:
        """Execute scene recall/base/toggle/capture on a GP-Snap (Groove Gurus) pedal via live SysEx + 0x200C."""
        from . import gpsnap as gpsnap_mod

        with self.midi.lock:
            doc = self._read_active_doc()
            self.last_preset = doc
            base_doc = self._read_saved_doc(doc.index)
            owner_ref, raw_existing = gpsnap_mod.read_scene_record_raw(self.midi, doc.index)
            rec = (
                gpsnap_mod.decode_scene_record(raw_existing)
                if raw_existing
                else {"owner": owner_ref, "scenes": [None, None, None, None], "pre2": None}
            )

            if action == "on":
                if not self.gpsnap_scene_mode:
                    try:
                        self.send_midi_cc(gpsnap_mod.CC_SCENE_MODE, 127)
                    except Exception:
                        pass
                self.gpsnap_scene_mode = True
                if self.gpsnap_active_scene is None:
                    self._gpsnap_apply_live_scene(doc, base_doc, None)
            elif action == "off":
                if self.gpsnap_scene_mode:
                    try:
                        self.send_midi_cc(gpsnap_mod.CC_SCENE_MODE, 127)
                    except Exception:
                        pass
                self.gpsnap_scene_mode = False
                self.gpsnap_active_scene = None
                self._gpsnap_apply_live_scene(doc, base_doc, None)
            elif action == "recall":
                if scene_index not in (0, 1, 2, 3):
                    raise ValueError("Escena debe ser 0..3 (A..D).")
                try:
                    if not self.gpsnap_scene_mode:
                        self.send_midi_cc(gpsnap_mod.CC_SCENE_MODE, 127)
                        time.sleep(0.03)
                    self.send_midi_cc(gpsnap_mod.CC_SCENE_A + scene_index, 127)
                except Exception:
                    pass
                self.gpsnap_scene_mode = True
                self.gpsnap_active_scene = scene_index
                sc = rec["scenes"][scene_index]
                self._gpsnap_apply_live_scene(doc, base_doc, sc)
            elif action == "base":
                try:
                    if self.gpsnap_active_scene in (0, 1, 2, 3):
                        self.send_midi_cc(gpsnap_mod.CC_SCENE_A + self.gpsnap_active_scene, 127)
                except Exception:
                    pass
                self.gpsnap_scene_mode = True
                self.gpsnap_active_scene = None
                self._gpsnap_apply_live_scene(doc, base_doc, None)
            elif action == "capture":
                if scene_index not in (0, 1, 2, 3):
                    raise ValueError("Escena debe ser 0..3 (A..D).")
                mask = 0
                params_diff = []
                reserves: dict[int, dict] = {}
                for blk in range(11):
                    cur_ef = doc.get_effect(blk)
                    base_ef = base_doc.get_effect(blk)
                    if cur_ef["enabled"]:
                        mask |= 1 << blk
                    if int(cur_ef["code"]) != int(base_ef["code"]) and blk in (0, 3, 5) and cur_ef["enabled"]:
                        reserves[blk] = {
                            "fxid": int(cur_ef["code"]),
                            "params": [
                                struct.unpack("<I", struct.pack("<f", float(x) if x is not None else 0.0))[0]
                                for x in cur_ef["parameters"][:15]
                            ],
                        }
                        continue
                    cur_p = cur_ef["parameters"]
                    base_p = base_ef["parameters"]
                    for sl in range(15):
                        cv = float(cur_p[sl]) if cur_p[sl] is not None else 0.0
                        bv = float(base_p[sl]) if base_p[sl] is not None else 0.0
                        if abs(cv - bv) > 1e-4:
                            bits = struct.unpack("<I", struct.pack("<f", cv))[0]
                            params_diff.append({"block": blk, "slot": sl, "bits": bits})
                prev_sc = rec["scenes"][scene_index] or {}
                if name is not None:
                    clean_nm = "".join(ch if 32 <= ord(ch) < 127 else "?" for ch in str(name)).strip()[:16]
                    final_nm = clean_nm or prev_sc.get("name") or f"CENA {'ABCD'[scene_index]}"
                else:
                    final_nm = prev_sc.get("name") or f"CENA {'ABCD'[scene_index]}"
                if isinstance(ctrl, list) and len(ctrl) == 4:
                    masks = [int(m) & 0x7FF for m in ctrl]
                    final_ctrl = masks if any(masks) else None
                else:
                    final_ctrl = prev_sc.get("ctrl")
                rec["scenes"][scene_index] = {
                    "name": final_nm,
                    "mask": mask,
                    "volume": int(doc.volume) if int(doc.volume) != int(base_doc.volume) else None,
                    "bpm": int(doc.tempo) if int(doc.tempo) != int(base_doc.tempo) else None,
                    "params": params_diff[:255],
                    "reserve": reserves,
                    "pre2": prev_sc.get("pre2"),
                    "ctrl": final_ctrl,
                }
                encoded = gpsnap_mod.encode_scene_record(owner_ref, rec["scenes"], pre2=rec.get("pre2"))
                try:
                    gpsnap_mod.write_scene_record_raw(self.midi, doc.index, encoded)
                except IOError:
                    if rec["scenes"][scene_index].get("ctrl") is not None:
                        rec["scenes"][scene_index]["ctrl"] = None
                        encoded = gpsnap_mod.encode_scene_record(owner_ref, rec["scenes"], pre2=rec.get("pre2"))
                        gpsnap_mod.write_scene_record_raw(self.midi, doc.index, encoded)
                    else:
                        raise
                self.gpsnap_scene_mode = True
                self.gpsnap_active_scene = scene_index

            self._refresh_gpsnap_slot_cache(doc.index, rec)
            time.sleep(0.06)
            doc = self._read_active_doc()
            self.last_preset = doc
            return self._build_state_payload(doc, self.last_chain, None)

    def scene_action(
        self,
        action: str,
        scene_index: int | None = None,
        name: str | None = None,
        ctrl: list[int] | None = None,
        fast: bool = False,
    ) -> dict:
        if self.offline_mode:
            raise RuntimeError("Las Escenas solo están disponibles con la GP-200 conectada en vivo.")
        if not self.dev_path:
            self.connect()
        if self.gpsnap_info and not self.supports(16):
            return self._gpsnap_scene_action(action, scene_index, name=name, ctrl=ctrl)
        if not self.supports(16):
            raise RuntimeError("El firmware no soporta Escenas por USB.")
        with self.midi.lock:
            self._tuner_until = 0.0
            # In fast Gig Mode, reuse cached last_preset for module-10 vol_code (saves a full ~100ms SysEx read!)
            doc = self.last_preset if (fast and self.last_preset is not None) else self._read_active_doc()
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
                    self._scene_cooldown(0.42)
                    code = self._scene_mailbox(doc.index, vol_code, 2)
                    self._wait_idle()
                if code == 4:
                    raise IOError("La GP-200 no confirmó activar Escenas.")
                doc = self._read_active_doc()
                self.last_preset = doc
                scene_info = self._scene_info_from_code(code)
                return self._build_state_payload(doc, self.last_chain, scene_info)

            elif action == "capture":
                lsn8 = self._lsn1_max_scenes() >= 8
                max_sc = 8 if (self.mbs2_supported or self._gpf_ver() >= 2030 or lsn8) else 4
                if scene_index is None or not (0 <= scene_index < max_sc):
                    raise ValueError(f"Escena debe ser 0..{max_sc - 1} ({'A..H' if max_sc == 8 else 'A..D'}).")
                ensure_scenes_enabled()
                # Goaltoday 0.8.4 MBS2 8-scene capture (for E..H or whenever already in an 8-scene bank)
                if self.mbs2_supported and (scene_index >= 4 or (self.last_scene_info or {}).get("hasEH")):
                    try:
                        snap, dest_rev = self._read_mbs2_snapshot_locked()
                    except Exception:
                        # Empty bank: seed a valid 4-scene bank first so BASE is established, then read MBS2
                        self._scene_mailbox(doc.index, vol_code, 7)
                        self._wait_idle()
                        snap, dest_rev = self._read_mbs2_snapshot_locked()
                    patched = bytearray(snap)
                    pres = struct.unpack_from("<I", patched, 24)[0]
                    base_slice = bytes(patched[5472:6136])
                    live_slice = bytes(patched[6136:6800])
                    if pres != 255:
                        # Expanding 4-scene -> 8-scene bank: initialize unassigned E..H slots from BASE
                        for extra_i in range(4, 8):
                            off_e = 160 + extra_i * 664
                            patched[off_e : off_e + 664] = base_slice
                    dst_off = 160 + scene_index * 664
                    patched[dst_off : dst_off + 664] = live_slice
                    struct.pack_into("<I", patched, 24, 255 if (scene_index >= 4 or pres == 255) else 15)
                    struct.pack_into("<I", patched, 28, int(scene_index))
                    struct.pack_into("<I", patched, 36, self._scene_snapshot_crc(bytes(patched)))
                    self._write_mbs2_snapshot_locked(bytes(patched), dest_rev)
                    self._last_scene_cmd_at = time.monotonic()
                    self._wait_idle()
                    doc = self._read_active_doc()
                    self.last_preset = doc
                    want_st = scene_index if scene_index < 4 else (scene_index + 4)
                    scene_info = self._scene_info_from_code(want_st, has_eh=(scene_index >= 4 or pres == 255))
                    return self._build_state_payload(doc, self.last_chain, scene_info)
                if lsn8 and scene_index >= 4:
                    req_p = b"LSN1" + bytes([5, doc.index & 0xFF, scene_index, 0])
                    st_l, _, _, _, p_l = self.midi.mxe_request(0x45, 5, payload=req_p, timeout=0.8)
                    if st_l != 0 or len(p_l) < 8 or p_l[:4] != b"LSN1" or p_l[7] != 0:
                        raise IOError(f"La GP-200 no confirmó la captura en Escena {'ABCDEFGH'[scene_index]} (lsn st={st_l}).")
                    time.sleep(0.14)
                    doc = self._read_active_doc()
                    self.last_preset = doc
                    scene_info = self._scene_info_from_code(scene_index + 4, has_eh=True)
                    return self._build_state_payload(doc, self.last_chain, scene_info)
                cap_cmd = (7 + scene_index) if scene_index < 4 else (11 + scene_index)
                want_st = scene_index if scene_index < 4 else (scene_index + 4)
                code = self._scene_mailbox(doc.index, vol_code, cap_cmd)
                self._wait_idle()
                if code != want_st:
                    raise IOError(f"La GP-200 no confirmó la captura en Escena {'ABCDEFGH'[scene_index]} (status={code}).")
                doc = self._read_active_doc()
                self.last_preset = doc
                scene_info = self._scene_info_from_code(code, has_eh=(True if scene_index >= 4 else None))
                return self._build_state_payload(doc, self.last_chain, scene_info)

            elif action == "recall":
                lsn8 = self._lsn1_max_scenes() >= 8
                max_sc = 8 if (self.mbs2_supported or self._gpf_ver() >= 2030 or lsn8) else 4
                if scene_index is None or not (0 <= scene_index < max_sc):
                    raise ValueError(f"Escena debe ser 0..{max_sc - 1} ({'A..H' if max_sc == 8 else 'A..D'}).")
                if not (fast and self.last_scene_info and self.last_scene_info.get("enabled")):
                    ensure_scenes_enabled()
                # Goaltoday 0.8.4 MBS2 recall via CC 80 (A..D = 1..4, BASE = 5, E..H = 6..9)
                if self.mbs2_supported and scene_index >= 4:
                    eh_just_created = False
                    hdr = self._read_mbs2_header_locked()
                    if hdr is None or hdr[2] != 255:
                        # Auto-expand 4-scene bank to 8 scenes (initializing E..H from BASE) so recall never fails
                        try:
                            snap, dest_rev = self._read_mbs2_snapshot_locked()
                        except Exception:
                            self._scene_mailbox(doc.index, vol_code, 7)
                            self._wait_idle()
                            snap, dest_rev = self._read_mbs2_snapshot_locked()
                        patched = bytearray(snap)
                        base_slice = bytes(patched[5472:6136])
                        for extra_i in range(4, 8):
                            off_e = 160 + extra_i * 664
                            patched[off_e : off_e + 664] = base_slice
                        struct.pack_into("<I", patched, 24, 255)
                        struct.pack_into("<I", patched, 28, int(scene_index))
                        struct.pack_into("<I", patched, 36, self._scene_snapshot_crc(bytes(patched)))
                        self._write_mbs2_snapshot_locked(bytes(patched), dest_rev)
                        eh_just_created = True
                    midi_ch = (self._usb_midi_in_ch - 1) if 1 <= self._usb_midi_in_ch <= 16 else 0
                    cc_val = 6 + (scene_index - 4)  # E=6, F=7, G=8, H=9
                    self.midi.send_cc(80, cc_val, channel=midi_ch)
                    self._last_scene_cmd_at = time.monotonic()
                    time.sleep(0.08 if fast else 0.12)
                    doc = self._read_active_doc()
                    self.last_preset = doc
                    scene_info = self._scene_info_from_code(scene_index + 4, has_eh=True)
                    if eh_just_created:
                        scene_info["ehJustCreated"] = True
                    return self._build_state_payload(doc, self.last_chain, scene_info)
                if lsn8 and scene_index >= 4:
                    req_p = b"LSN1" + bytes([4, doc.index & 0xFF, scene_index, 0])
                    st_l, _, _, _, p_l = self.midi.mxe_request(0x45, 4, payload=req_p, timeout=0.8)
                    if st_l != 0 or len(p_l) < 8 or p_l[:4] != b"LSN1" or p_l[7] != 0:
                        raise IOError(f"La GP-200 no confirmó el cambio a Escena {'ABCDEFGH'[scene_index]} (lsn st={st_l}).")
                    time.sleep(0.10)
                    doc = self._read_active_doc()
                    self.last_preset = doc
                    scene_info = self._scene_info_from_code(scene_index + 4, has_eh=True)
                    return self._build_state_payload(doc, self.last_chain, scene_info)
                rec_cmd = (3 + scene_index) if scene_index < 4 else (7 + scene_index)
                want_st = scene_index if scene_index < 4 else (scene_index + 4)
                code = self._scene_mailbox(doc.index, vol_code, rec_cmd, fast=fast)
                self._wait_idle()
                if code == 4:
                    ensure_scenes_enabled()
                    code = self._scene_mailbox(doc.index, vol_code, rec_cmd, fast=fast)
                    self._wait_idle()
                eh_just_created = False
                if code != want_st and scene_index >= 4:
                    # GP Forge v30+: E-H scenes do not exist in a preset until captured at least once (cmd 15..18).
                    # Auto-initialize E-H from the current sound (leaves A-D untouched) and switch straight into the requested scene!
                    cap_cmd = 11 + scene_index
                    self._scene_cooldown(0.32)
                    code = self._scene_mailbox(doc.index, vol_code, cap_cmd, fast=False)
                    self._wait_idle()
                    if code == want_st:
                        eh_just_created = True
                if code != want_st:
                    self._scene_cooldown(0.38)
                    code = self._scene_mailbox(doc.index, vol_code, rec_cmd, fast=False)
                    self._wait_idle()
                if code != want_st:
                    raise IOError(f"La GP-200 no confirmó el cambio a Escena {'ABCDEFGH'[scene_index]} (status={code}).")
                doc = self._read_active_doc()
                self.last_preset = doc
                scene_info = self._scene_info_from_code(code, has_eh=(True if scene_index >= 4 else None))
                if eh_just_created:
                    scene_info["ehJustCreated"] = True
                return self._build_state_payload(doc, self.last_chain, scene_info)

            elif action == "base":
                if not (self.supports(64) or self.mbs2_supported):
                    raise RuntimeError("Recall BASE no soportado por este firmware.")
                if fast and self.last_scene_info and self.last_scene_info.get("enabled") and self.last_scene_info.get("activeScene") != "BASE":
                    cur_code = self.last_scene_status if self.last_scene_status is not None else 0
                else:
                    cur_code = ensure_scenes_enabled()
                if cur_code == 5:
                    # Already in BASE — avoid firmware status=6 rejection when BASE is already active
                    doc = self._read_active_doc()
                    self.last_preset = doc
                    return self._build_state_payload(doc, self.last_chain, self._scene_info_from_code(5))
                if self.mbs2_supported:
                    # Goaltoday 0.8.4 (Protocol 1.4.0 Ch. 10): CC 80 value 5 recalls BASE directly (works for both 4- and 8-scene banks!)
                    midi_ch = (self._usb_midi_in_ch - 1) if 1 <= self._usb_midi_in_ch <= 16 else 0
                    self.midi.send_cc(80, 5, channel=midi_ch)
                    self._last_scene_cmd_at = time.monotonic()
                    time.sleep(0.08 if fast else 0.12)
                    doc = self._read_active_doc()
                    self.last_preset = doc
                    scene_info = self._scene_info_from_code(5)
                    return self._build_state_payload(doc, self.last_chain, scene_info)

                # Retry MXE1 (2, 0) + (2, 5) with progressive backoff because MX42 returns status=4 (BUSY)
                # for ~400-500ms right after a previous scene recall!
                st2 = -1
                for wait_s in (0.22 if fast else 0.48, 0.36, 0.50):
                    self._scene_cooldown(wait_s)
                    st, rev, _, _, _ = self.midi.mxe_request(2, 0)
                    if st == 4:
                        time.sleep(0.18)
                        continue
                    if st != 0:
                        st2 = st
                        break
                    st2, _, _, _, _ = self.midi.mxe_request(2, 5, revision=rev)
                    if st2 == 0 or st2 == 6:
                        break
                    if st2 == 4:
                        time.sleep(0.20)
                        continue
                    break

                if st2 != 0:
                    # Guaranteed fallback when firmware has no BASE snapshot (status=6) or remained BUSY:
                    # toggle scenes OFF -> ON so hardware cleanly reloads preset BASE!
                    self._scene_cooldown(0.52)
                    self._scene_mailbox(doc.index, vol_code, 1)
                    self._wait_idle()
                    self._scene_cooldown(0.52)
                    code = self._scene_mailbox(doc.index, vol_code, 2)
                    self._wait_idle()
                    doc = self._read_active_doc()
                    self.last_preset = doc
                    return self._build_state_payload(doc, self.last_chain, self._scene_info_from_code(code if code != 4 else 5))

                self._last_scene_cmd_at = time.monotonic()
                self._wait_idle()
                code = 5 if fast else self._scene_mailbox(doc.index, vol_code, 0)
                doc = self._read_active_doc()
                self.last_preset = doc
                scene_info = self._scene_info_from_code(code if code != 4 else 5)
                return self._build_state_payload(doc, self.last_chain, scene_info)

            else:
                raise ValueError(f"Acción de escena desconocida: {action}")

    def get_scene_footswitches(self) -> dict:
        with self.midi.lock:
            if self.sfu2_supported:
                try:
                    return self.midi.sfu2_exchange(op=0)
                except Exception:
                    pass
            if self._gpf_ver() >= 2031:
                res = self._read_gpf_scene_footswitches_locked()
                if res is not None:
                    return res
            return self.midi.sfu_exchange(op=0)

    def _read_gpf_scene_footswitches_locked(self) -> dict | None:
        """Read GP Forge v31+ Scenes footswitch table (16 slots) via TLV 0x100F template 3."""
        frames = encode_frames(0x11, [(0x100F, bytes([3, 0, 0, 0]))])
        recs = self.midi.exchange_frames(
            frames,
            match_fn=lambda rs: any(t == 0x100F and len(v) >= 20 and v[0] == 3 for t, v in rs),
            timeout=2.0,
        )
        for t, v in recs:
            if t == 0x100F and len(v) >= 20 and v[0] == 3:
                return {"actions": list(v[4:20]), "revision": 0, "status": 0, "backend": "gpforge-100f"}
        return None

    def set_scene_footswitch(self, slot: int, action: int) -> dict:
        if self.sfu2_supported:
            if not (0 <= slot <= 21) or int(action) not in SFU2_ACTIONS:
                raise ValueError(f"Slot SFU2 (0..21) o acción ({action}) fuera de rango.")
            if int(action) == 31 and slot >= 16:
                raise ValueError("La acción Capture en SFU2 solo se admite en FS1..FS8 (posiciones 0..15).")
            with self.midi.lock:
                cur = self.midi.sfu2_exchange(op=0)
                if cur["status"] != 0:
                    raise IOError("No se pudo leer tabla SFU2 antes de editar.")
                ack = self.midi.sfu2_exchange(op=1, slot=slot, action=int(action), revision=cur["revision"])
                if ack["status"] != 0:
                    raise IOError(f"Asignación de footswitch SFU2 rechazada (status={ack['status']}).")
                return self.midi.sfu2_exchange(op=0)
        gpf_v = self._gpf_ver()
        lsn8 = self._lsn1_max_scenes() >= 8
        max_act = 35 if (gpf_v >= 2031 or lsn8) else 31
        if not (0 <= slot <= 15 and ((0 <= action <= max_act) or (gpf_v >= 2031 and action == 255))):
            raise ValueError(f"Slot (0..15) o acción (0..{max_act} / 255) fuera de rango.")
        with self.midi.lock:
            if gpf_v >= 2031:
                payload = struct.pack("<HBB", 3, slot & 0xFF, action & 0xFF)
                self.midi.write_records([(0x100F, payload)])
                time.sleep(0.06)
                res = self._read_gpf_scene_footswitches_locked()
                if res is not None:
                    return res
                return {"actions": [], "revision": 0, "status": 0, "backend": "gpforge-100f"}
            cur = self.midi.sfu_exchange(op=0)
            if cur["status"] != 0:
                raise IOError("No se pudo leer tabla SFU1 antes de editar.")
            ack = self.midi.sfu_exchange(op=1, slot=slot, action=action, revision=cur["revision"])
            if ack["status"] != 0:
                raise IOError(f"Asignación de footswitch rechazada (status={ack['status']}).")
            return self.midi.sfu_exchange(op=0)

    # --- GP Forge v30-v38 VOL 5-Slot Extension Writers (2nd Effect per Slot 0x48 + Split C/D 0x49) ---
    def _write_vol_words_locked(self, doc: PresetDocument, new_words: list[int]) -> None:
        old_words = doc.get_vol_words()
        vol_code = doc.get_effect(10)["code"]
        changed = [k for k in range(10) if int(old_words[k]) != int(new_words[k])]
        if not changed:
            return

        def send_w(k: int, w: int) -> None:
            val = struct.pack("<BBHII", 10, 1 + k, 0, vol_code & 0xFFFFFFFF, int(w) & 0xFFFFFFFF)
            self.midi.write_records([(0, bytes(4)), (5, val)])

        # Exact GP Forge dupManda order: clear old headers -> write values -> write new headers reversed
        for k in changed:
            if k % 2 == 0 and old_words[k]:
                send_w(k, 0)
        for k in changed:
            if k % 2 == 1:
                send_w(k, new_words[k])
        for k in reversed(changed):
            if k % 2 == 0 and new_words[k]:
                send_w(k, new_words[k])
        doc.set_vol_words(new_words)

    @staticmethod
    def _encode_dup_values(dup_spec: list, params: list[float] | None = None) -> list[int]:
        w = [0, 0, 0]
        q = 0
        for item in dup_spec:
            pi, lo, st, mx, dflt = int(item[0]), float(item[1]), float(item[2]), int(item[3]), float(item[4])
            val = float(params[pi]) if (params is not None and 0 <= pi < len(params)) else dflt
            steps = max(0, min(mx, int(round((val - lo) / st)))) if st else 0
            bits = 1 if mx < 2 else int(mx).bit_length()
            for b in range(bits):
                if (steps >> b) & 1:
                    w[q // 30] |= 1 << (q % 30)
                q += 1
        return w if q > 30 else w[:1]

    def set_gpforge_dual_effect(
        self,
        module: int,
        action: str = "set",
        family: int | None = None,
        ordinal: int | None = None,
        enabled: bool | None = None,
        linked: bool | None = None,
        alternating: bool | None = None,
        param_slot: int | None = None,
        value: float | None = None,
    ) -> dict:
        if not (0 <= module <= 9):
            raise ValueError("El 2° efecto solo está disponible en los slots 0..9 (no en VOL).")
        gpf_v = self._gpf_ver()
        if gpf_v < 2030:
            raise RuntimeError("El 2° efecto en el mismo slot requiere GP Forge v30 o superior (v38).")
        dup_tab = getattr(self.catalog, "gpforge_dup", None) or {}
        with self.midi.lock:
            doc = self.last_preset or self._read_active_doc()
            words = list(doc.get_vol_words())
            ext = doc.extract_gpforge_extensions(self.catalog, gpf_v)
            cur_dual = (ext.get("dualEffects") or {}).get(str(module))

            if action == "remove":
                if cur_dual:
                    j0 = int(cur_dual["volSlot"])
                    sp0 = int(cur_dual["slotsUsed"])
                    for idx_w in range(2 * j0, min(10, 2 * (j0 + sp0))):
                        words[idx_w] = 0
                    self._write_vol_words_locked(doc, words)
                    self.last_preset = doc
                return self._build_state_payload(doc, self.last_chain, self.last_scene_info)

            if action == "set":
                if family is None or ordinal is None:
                    raise ValueError("Falta family y ordinal del 2° efecto.")
                key = f"{int(family)}:{int(ordinal)}"
                spec = dup_tab.get(key)
                if not spec:
                    raise ValueError("Ese efecto no está habilitado como 2° efecto en GP Forge (NAM, Delays, Reverbs y Cabs solo van como principal).")
                # Clear existing 2nd effect for this module first
                if cur_dual:
                    j0 = int(cur_dual["volSlot"])
                    sp0 = int(cur_dual["slotsUsed"])
                    for idx_w in range(2 * j0, min(10, 2 * (j0 + sp0))):
                        words[idx_w] = 0
                enc_vals = self._encode_dup_values(spec, None)
                need_slots = 2 if len(enc_vals) > 1 else 1
                # Compact occupied slots to verify capacity (max 5 slots)
                occupied_words: list[int] = []
                used_slots = 0
                q_s = 0
                while q_s < 5:
                    sp = doc._vol_slot_span(words, q_s, dup_tab, gpf_v)
                    if sp:
                        occupied_words.extend(words[2 * q_s : 2 * (q_s + sp)])
                        used_slots += sp
                        q_s += sp
                    else:
                        q_s += 1
                if used_slots + need_slots > 5:
                    raise ValueError("Sin espacio en el preset (máx. 5 ranuras entre 2° efectos y Split C/D). Quitá un 2° efecto o Split C/D.")
                # Find contiguous free slot or compact
                free_j = -1
                for cand in range(0, 6 - need_slots):
                    ok_slot = True
                    q_c = 0
                    while q_c < 5:
                        sp = doc._vol_slot_span(words, q_c, dup_tab, gpf_v)
                        if sp and cand < q_c + sp and cand + need_slots > q_c:
                            ok_slot = False
                            break
                        q_c += sp or 1
                    if ok_slot:
                        free_j = cand
                        break
                if free_j < 0:
                    words = occupied_words + [0] * (10 - len(occupied_words))
                    free_j = len(occupied_words) // 2
                # Auto-enable alternating (Amp per Scene) when adding a 2nd AMP to an AMP/NAM slot on v36+
                main_id = self.catalog.identity(module, doc.get_effect(module)["code"])
                auto_alt = bool(
                    gpf_v >= 2036
                    and int(family) == 3
                    and main_id.get("known")
                    and not main_id.get("isNone")
                    and main_id.get("family") in (3, 11)
                )
                eff_alt = auto_alt if alternating is None else bool(alternating and gpf_v >= 2036)
                eff_on = True if enabled is None else bool(enabled)
                eff_jun = True if linked is None else bool(linked)
                hdr = (
                    0x48000000
                    | ((module & 0x0F) << 20)
                    | ((1 if eff_on else 0) << 19)
                    | ((1 if eff_jun else 0) << 18)
                    | ((int(family) & 0x0F) << 14)
                    | ((int(ordinal) & 0x7F) << 7)
                    | ((1 if eff_alt else 0) << 1)
                    | (1 if need_slots == 2 else 0)
                ) & 0xFFFFFFFF
                words[2 * free_j] = hdr
                for idx_v, vw in enumerate(enc_vals):
                    words[2 * free_j + 1 + idx_v] = vw
                self._write_vol_words_locked(doc, words)
                self.last_preset = doc
                return self._build_state_payload(doc, self.last_chain, self.last_scene_info)

            # Update existing 2nd effect (bypass / linked / alternating / parameter)
            if not cur_dual:
                raise ValueError("No hay ningún 2° efecto activo en este slot.")
            j0 = int(cur_dual["volSlot"])
            f0 = int(cur_dual["family"])
            o0 = int(cur_dual["ordinal"])
            spec = dup_tab.get(f"{f0}:{o0}") or []
            params = list(cur_dual["parameters"])
            if param_slot is not None and value is not None and 0 <= int(param_slot) < 15:
                params[int(param_slot)] = float(value)
            eff_on = bool(cur_dual["enabled"]) if enabled is None else bool(enabled)
            eff_jun = bool(cur_dual["linked"]) if linked is None else bool(linked)
            eff_alt = bool(cur_dual["alternating"]) if alternating is None else bool(alternating and gpf_v >= 2036)
            enc_vals = self._encode_dup_values(spec, params)
            need_slots = 2 if len(enc_vals) > 1 else 1
            hdr = (
                0x48000000
                | ((module & 0x0F) << 20)
                | ((1 if eff_on else 0) << 19)
                | ((1 if eff_jun else 0) << 18)
                | ((f0 & 0x0F) << 14)
                | ((o0 & 0x7F) << 7)
                | ((1 if eff_alt else 0) << 1)
                | (1 if need_slots == 2 else 0)
            ) & 0xFFFFFFFF
            words[2 * j0] = hdr
            for idx_v, vw in enumerate(enc_vals):
                words[2 * j0 + 1 + idx_v] = vw
            self._write_vol_words_locked(doc, words)
            self.last_preset = doc
            return self._build_state_payload(doc, self.last_chain, self.last_scene_info)

    def set_gpforge_split_cd(
        self,
        enabled: bool,
        start: int | None = None,
        split: int | None = None,
        end: int | None = None,
        blend: float = 50.0,
        pan_c: int = 0,
        pan_d: int = 0,
        delay_ms: float = 0.0,
        inverted: bool = False,
    ) -> dict:
        gpf_v = self._gpf_ver()
        if gpf_v < 2035:
            raise RuntimeError("El segundo Split (C/D) requiere GP Forge v35 o superior (v38).")
        dup_tab = getattr(self.catalog, "gpforge_dup", None) or {}
        with self.midi.lock:
            doc = self.last_preset or self._read_active_doc()
            chain_ab = self.last_chain or doc.extract_dual_chain_local()
            if enabled and not chain_ab.get("enabled"):
                raise ValueError("Activá primero el Split principal (A/B) para poder usar el segundo Split (C/D).")
            ab_end = int(chain_ab.get("end", 7))
            s = ab_end if start is None else max(ab_end, min(10, int(start)))
            r = min(11, max(s + 1, 11 if end is None else int(end)))
            b = max(s, min(r, (s + r) // 2 if split is None else int(split)))
            if enabled and (s >= r or r > 11 or s < ab_end):
                raise ValueError("No hay bloques libres después del Mix A/B para el Split C/D. Mové al menos un pedal después del Mix A/B.")

            words = list(doc.get_vol_words())
            slot_j = next((q for q in range(5) if ((words[2 * q] >> 24) & 0xFF) == 0x49), -1)
            if slot_j < 0:
                q = 0
                while q < 5:
                    sp = doc._vol_slot_span(words, q, dup_tab, gpf_v)
                    if not sp:
                        slot_j = q
                        break
                    q += sp
            if slot_j < 0:
                raise ValueError("Sin espacio en el preset para el Split C/D (máx. 5 ranuras compartidas con 2° efectos).")

            bl = max(0, min(100, int(round(blend))))
            pc5 = max(-16, min(15, int(round(pan_c / 5.0)))) & 31
            pd5 = max(-16, min(15, int(round(pan_d / 5.0)))) & 31
            ms2 = max(0, min(63, int(round(max(0.0, delay_ms) * 2.0))))
            w0 = (
                0x49000000
                | ((s & 0x0F) << 20)
                | ((b & 0x0F) << 16)
                | ((r & 0x0F) << 12)
                | ((1 if inverted else 0) << 11)
                | ((1 if enabled else 0) << 10)
                | bl
            ) & 0xFFFFFFFF
            w1 = ((ms2 << 10) | (pd5 << 5) | pc5) & 0xFFFFFFFF
            words[2 * slot_j] = w0
            words[2 * slot_j + 1] = w1
            self._write_vol_words_locked(doc, words)
            self.last_preset = doc
            return self._build_state_payload(doc, self.last_chain, self.last_scene_info)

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
        # Accept either a raw 7552-byte NAM1 record (.bin from Vault/Backup) OR standard .nam JSON
        if len(nam_json_bytes) == NAM_RECORD_SIZE and nam_json_bytes[:4] == b"NAM1":
            rec_buf = bytearray(nam_json_bytes)
            struct.pack_into("<I", rec_buf, 4, slot)
            if name and name.strip():
                clean_nm = re.sub(r"[^A-Za-z0-9 _-]", "_", name.strip())[:16].strip() or f"NAM_{slot + 1:02d}"
                rec_buf[16:48] = clean_nm.encode("ascii", errors="ignore").ljust(32, b"\x00")
            else:
                clean_nm = bytes(rec_buf[16:48]).split(b"\x00", 1)[0].decode("ascii", errors="ignore").strip() or f"NAM_{slot + 1:02d}"
            record = bytes(rec_buf)
            name = clean_nm
        else:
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
            self._vault_save_nam_bytes(slot, name.strip(), record)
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
            self._vault_save_nam_bytes(slot, name.strip(), record)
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
            fw_tag, fw_mode = self.current_firmware_tag()
            nam_root = os.path.join(BACKUP_ROOT, "NAM")
            bdir = os.path.join(nam_root, f"gp200_nams_{fw_tag}_{ts}")
            os.makedirs(bdir, exist_ok=True)
            exported = []
            zip_name = f"gp200_nams_{fw_tag}_{ts}.zip"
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
                    "firmwareTag": fw_tag,
                    "firmwareMode": fw_mode,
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
                "firmwareTag": fw_tag,
                "firmwareMode": fw_mode,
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
        fw_tag, fw_mode = self.current_firmware_tag()
        bdir = os.path.join(BACKUP_ROOT, f"full-backup-{fw_tag}-{ts}")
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
                "schema": "gp200-mod-studio-presets-backup/v1",
                "createdAt": ts,
                "firmwareTag": fw_tag,
                "firmwareMode": fw_mode,
                "count": len(saved),
                "capabilities": self.cap_list,
                "presets": saved,
            }
            with open(os.path.join(bdir, "manifest.json"), "w", encoding="utf-8") as f:
                json.dump(manifest, f, indent=2, ensure_ascii=False)
            zip_name = f"GP200_Presets_{fw_tag}_{ts}.zip"
            zip_path = os.path.join(BACKUP_ROOT, zip_name)
            with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
                for fn in sorted(os.listdir(bdir)):
                    fp = os.path.join(bdir, fn)
                    if os.path.isfile(fp):
                        zf.write(fp, arcname=fn)
            return {
                "ok": True,
                "directory": bdir,
                "count": len(saved),
                "zipName": zip_name,
                "firmwareTag": fw_tag,
                "firmwareMode": fw_mode,
                "hasZip": True,
            }

    # --- Native Presets + Scenes Full Backup (Background Job with Progress + ZIP) ---
    def is_backup_running(self) -> bool:
        with self._backup_lock:
            b_run = bool(self._backup_state.get("running"))
        with self._restore_lock:
            r_run = bool(self._restore_state.get("running"))
        return b_run or r_run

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
            return self.get_backup_zip(name)
        with self._backup_lock:
            fp = str(self._backup_state.get("zipPath") or "")
            safe = os.path.basename(fp)
        if safe and fp and os.path.isfile(fp):
            with open(fp, "rb") as f:
                return safe, f.read()
        # Fallback to newest .zip in BACKUP_ROOT if backup state was cleared after restart
        bks = self.list_backups().get("backups", [])
        for bk in bks:
            if bk.get("zipName"):
                return self.get_backup_zip(bk["zipName"])
        raise FileNotFoundError("Archivo ZIP de respaldo no encontrado.")

    @staticmethod
    def _format_backup_ts(ts_str: str, fallback_mtime: float) -> str:
        m = re.search(r"(\d{4})(\d{2})(\d{2})-(\d{2})(\d{2})(\d{2})", ts_str or "")
        if m:
            y, mo, d, hh, mm, _ss = m.groups()
            return f"{d}/{mo}/{y} {hh}:{mm}"
        dt = datetime.datetime.fromtimestamp(fallback_mtime)
        return dt.strftime("%d/%m/%Y %H:%M")

    def list_backups(self) -> dict:
        """List all saved GP-200 backups inside BACKUP_ROOT (~/Documentos/GP200/backups)."""
        os.makedirs(BACKUP_ROOT, exist_ok=True)
        items: list[dict] = []
        used_zips: set[str] = set()
        skip_dirs = {"auto-save", "flash-logs", "chain-fx-loop", "footswitch-reset", "NAM"}

        for entry in sorted(os.listdir(BACKUP_ROOT)):
            full = os.path.join(BACKUP_ROOT, entry)
            if os.path.isdir(full):
                if entry in skip_dirs:
                    continue
                if not (entry.startswith("presets-scenes-") or entry.startswith("full-backup-")):
                    continue
                is_scenes = entry.startswith("presets-scenes-")
                m_ts = re.search(r"(\d{8}-\d{6})", entry)
                ts_part = m_ts.group(1) if m_ts else entry.replace("presets-scenes-", "").replace("full-backup-", "")
                manifest_path = os.path.join(full, "manifest.json")
                preset_count = 0
                scenes_count = 0
                created_at = ts_part
                fw_tag = ""
                fw_mode = ""
                man_caps = None
                if os.path.isfile(manifest_path):
                    try:
                        with open(manifest_path, "r", encoding="utf-8") as mf:
                            man = json.load(mf)
                        preset_count = int(man.get("count") or len(man.get("presets") or []))
                        scenes_count = int(man.get("presetsWithScenes") or 0)
                        created_at = str(man.get("createdAt") or ts_part)
                        fw_tag = str(man.get("firmwareTag") or "").strip().upper()
                        fw_mode = str(man.get("firmwareMode") or "").strip()
                        man_caps = man.get("capabilities") if isinstance(man.get("capabilities"), list) else None
                    except Exception:
                        pass
                if preset_count == 0:
                    try:
                        preset_count = sum(1 for fn in os.listdir(full) if fn.lower().endswith(".prst"))
                    except Exception:
                        pass
                if not fw_tag:
                    fw_tag = self.firmware_tag_from_info(
                        mode=fw_mode,
                        caps=man_caps,
                        filename=entry,
                        has_scenes=scenes_count > 0,
                    )
                    if not fw_tag and man_caps == []:
                        fw_tag = "STK"
                cand_zips = []
                if fw_tag:
                    cand_zips.append(f"GP200_Presets_Escenas_{fw_tag}_{ts_part}.zip" if is_scenes else f"GP200_Presets_{fw_tag}_{ts_part}.zip")
                cand_zips.extend([
                    f"GP200_Presets_Escenas_{ts_part}.zip" if is_scenes else f"GP200_Presets_{ts_part}.zip",
                    f"{entry}.zip",
                ])
                # Also match any tagged zip sharing the same timestamp and kind
                prefix_want = "GP200_Presets_Escenas_" if is_scenes else "GP200_Presets_"
                try:
                    for fn in os.listdir(BACKUP_ROOT):
                        if fn.startswith(prefix_want) and fn.endswith(f"_{ts_part}.zip") and fn not in cand_zips:
                            cand_zips.append(fn)
                except Exception:
                    pass
                zip_name = ""
                zip_size = 0
                for cz in cand_zips:
                    zp = os.path.join(BACKUP_ROOT, cz)
                    if os.path.isfile(zp):
                        zip_name = cz
                        zip_size = os.path.getsize(zp)
                        used_zips.add(cz)
                        break
                if not fw_tag and zip_name:
                    fw_tag = self.firmware_tag_from_info(filename=zip_name)
                mtime = os.path.getmtime(full)
                default_zip = (
                    (f"GP200_Presets_Escenas_{fw_tag}_{ts_part}.zip" if fw_tag else f"GP200_Presets_Escenas_{ts_part}.zip")
                    if is_scenes
                    else (f"GP200_Presets_{fw_tag}_{ts_part}.zip" if fw_tag else f"GP200_Presets_{ts_part}.zip")
                )
                items.append({
                    "id": entry,
                    "kind": "presets-scenes" if is_scenes else "presets",
                    "kindLabel": "Presets + Escenas" if is_scenes else "Solo Presets",
                    "firmwareTag": fw_tag,
                    "firmwareMode": fw_mode,
                    "dateLabel": self._format_backup_ts(created_at, mtime),
                    "createdAt": created_at,
                    "mtime": int(mtime),
                    "presetCount": preset_count,
                    "scenesCount": scenes_count,
                    "zipName": zip_name or default_zip,
                    "hasZip": bool(zip_name),
                    "zipSize": zip_size,
                    "directory": full,
                })

        # Standalone .zip files in BACKUP_ROOT (e.g. manually copied backups)
        for entry in sorted(os.listdir(BACKUP_ROOT)):
            if not entry.lower().endswith(".zip") or entry in used_zips:
                continue
            full = os.path.join(BACKUP_ROOT, entry)
            if not os.path.isfile(full):
                continue
            mtime = os.path.getmtime(full)
            preset_count = 0
            scenes_count = 0
            nams_count = 0
            fw_tag = self.firmware_tag_from_info(filename=entry)
            fw_mode = ""
            try:
                with zipfile.ZipFile(full, "r") as zf:
                    names = zf.namelist()
                    preset_count = sum(1 for n in names if n.lower().endswith(".prst"))
                    scenes_count = sum(1 for n in names if n.lower().endswith(".gpscene"))
                    nams_count = sum(1 for n in names if n.lower().startswith("nams/") and n.lower().endswith(".bin"))
                    for mf_name in ("rig-manifest.json", "manifest.json"):
                        if mf_name in names:
                            try:
                                man = json.loads(zf.read(mf_name).decode("utf-8"))
                                if not fw_tag:
                                    fw_tag = str(man.get("firmwareTag") or "").strip().upper()
                                if not fw_mode:
                                    fw_mode = str(man.get("firmwareMode") or "").strip()
                                if not fw_tag:
                                    fw_tag = self.firmware_tag_from_info(
                                        mode=fw_mode,
                                        caps=man.get("capabilities") if isinstance(man.get("capabilities"), list) else None,
                                        has_scenes=scenes_count > 0,
                                        has_nams=nams_count > 0,
                                    )
                            except Exception:
                                pass
                            break
            except Exception:
                pass
            if not fw_tag and (scenes_count > 0 or nams_count > 0):
                fw_tag = "GT"
            items.append({
                "id": entry,
                "kind": "zip",
                "kindLabel": "Archivo ZIP",
                "firmwareTag": fw_tag,
                "firmwareMode": fw_mode,
                "dateLabel": self._format_backup_ts(entry, mtime),
                "createdAt": entry,
                "mtime": int(mtime),
                "presetCount": preset_count,
                "scenesCount": scenes_count,
                "zipName": entry,
                "hasZip": True,
                "zipSize": os.path.getsize(full),
                "directory": BACKUP_ROOT,
            })

        items.sort(key=lambda x: x["mtime"], reverse=True)
        return {"dir": BACKUP_ROOT, "backups": items}

    def _resolve_backup_source(self, backup_id: str) -> tuple[str, str]:
        safe = os.path.basename((backup_id or "").strip())
        if not safe:
            raise ValueError("ID de backup inválido.")
        full = os.path.join(BACKUP_ROOT, safe)
        if os.path.isdir(full):
            return "dir", full
        if safe.lower().endswith(".zip") and os.path.isfile(full):
            return "zip", full
        raise FileNotFoundError(f"Backup no encontrado: {safe}")

    def get_backup_zip(self, backup_id_or_name: str) -> tuple[str, bytes]:
        """Return (zip_filename, bytes) for any backup zip or directory (auto-zipping legacy folders on the fly)."""
        os.makedirs(BACKUP_ROOT, exist_ok=True)
        safe = os.path.basename((backup_id_or_name or "").strip())
        if not safe:
            raise ValueError("Nombre de backup inválido.")
        direct = os.path.join(BACKUP_ROOT, safe)
        if safe.lower().endswith(".zip") and os.path.isfile(direct):
            with open(direct, "rb") as f:
                return safe, f.read()

        # If safe is a backup directory, find or create its ZIP inside BACKUP_ROOT
        if os.path.isdir(direct):
            is_scenes = safe.startswith("presets-scenes-")
            ts_part = safe.replace("presets-scenes-", "").replace("full-backup-", "")
            zip_name = (
                f"GP200_Presets_Escenas_{ts_part}.zip"
                if is_scenes
                else f"GP200_Presets_{ts_part}.zip"
                if safe.startswith("full-backup-")
                else f"{safe}.zip"
            )
            zip_path = os.path.join(BACKUP_ROOT, zip_name)
            if not os.path.isfile(zip_path):
                with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
                    for fn in sorted(os.listdir(direct)):
                        fp = os.path.join(direct, fn)
                        if os.path.isfile(fp):
                            zf.write(fp, arcname=fn)
            with open(zip_path, "rb") as f:
                return zip_name, f.read()

        # If caller passed expected zipName (e.g. GP200_Presets_20261125-024211.zip) before zip was materialized
        m = re.match(r"^GP200_Presets(?:_Escenas)?_(\d{8}-\d{6})\.zip$", safe)
        if m:
            ts_part = m.group(1)
            for prefix in ("presets-scenes-", "full-backup-"):
                cand_dir = os.path.join(BACKUP_ROOT, f"{prefix}{ts_part}")
                if os.path.isdir(cand_dir):
                    return self.get_backup_zip(f"{prefix}{ts_part}")

        raise FileNotFoundError(f"Archivo ZIP de respaldo no encontrado: {safe}")

    @staticmethod
    def _slot_from_prst_name(filename: str, fallback_idx: int) -> int:
        base = os.path.basename(filename or "")
        m = re.match(r"^(\d{2})-([ABCD])\b", base, re.I)
        if m:
            bank = int(m.group(1)) - 1
            letter = "ABCD".index(m.group(2).upper())
            slot = bank * 4 + letter
            if 0 <= slot <= 255:
                return slot
        return max(0, min(255, int(fallback_idx)))

    def list_backup_presets(self, backup_id: str) -> dict:
        """List all presets (and scene files) stored inside a backup folder or .zip."""
        kind, path = self._resolve_backup_source(backup_id)
        entries: list[dict] = []
        if kind == "dir":
            man_path = os.path.join(path, "manifest.json")
            if os.path.isfile(man_path):
                try:
                    with open(man_path, "r", encoding="utf-8") as mf:
                        man = json.load(mf)
                    for p in man.get("presets") or []:
                        pf = p.get("prstFile") or p.get("file") or ""
                        if not pf:
                            continue
                        entries.append({
                            "slot": int(p.get("slot", 0)),
                            "position": str(p.get("position") or slot_label(int(p.get("slot", 0)))),
                            "name": str(p.get("name") or pf),
                            "prstFile": pf,
                            "sceneFile": p.get("sceneFile"),
                            "hasScenes": bool(p.get("hasScenes")),
                        })
                except Exception:
                    entries = []
            if not entries:
                files = set(os.listdir(path))
                for idx, fn in enumerate(sorted(f for f in files if f.lower().endswith(".prst"))):
                    base = fn[:-5]
                    sc = f"{base}.gpscene" if f"{base}.gpscene" in files else None
                    slot = self._slot_from_prst_name(fn, idx)
                    pos = slot_label(slot)
                    entries.append({
                        "slot": slot,
                        "position": pos,
                        "name": base[5:] if len(base) > 5 and base[4] == "_" else base,
                        "prstFile": fn,
                        "sceneFile": sc,
                        "hasScenes": bool(sc),
                    })
        else:
            with zipfile.ZipFile(path, "r") as zf:
                names = set(zf.namelist())
                if "manifest.json" in names:
                    try:
                        man = json.loads(zf.read("manifest.json").decode("utf-8"))
                        for p in man.get("presets") or []:
                            pf = p.get("prstFile") or p.get("file") or ""
                            if pf and pf in names:
                                entries.append({
                                    "slot": int(p.get("slot", 0)),
                                    "position": str(p.get("position") or slot_label(int(p.get("slot", 0)))),
                                    "name": str(p.get("name") or pf),
                                    "prstFile": pf,
                                    "sceneFile": p.get("sceneFile") if p.get("sceneFile") in names else None,
                                    "hasScenes": bool(p.get("hasScenes")),
                                })
                    except Exception:
                        entries = []
                if not entries:
                    for idx, fn in enumerate(sorted(f for f in names if f.lower().endswith(".prst"))):
                        base = os.path.basename(fn)[:-5]
                        sc = f"{fn[:-5]}.gpscene" if f"{fn[:-5]}.gpscene" in names else None
                        slot = self._slot_from_prst_name(fn, idx)
                        entries.append({
                            "slot": slot,
                            "position": slot_label(slot),
                            "name": base[5:] if len(base) > 5 and base[4] == "_" else base,
                            "prstFile": fn,
                            "sceneFile": sc,
                            "hasScenes": bool(sc),
                        })
        entries.sort(key=lambda e: int(e.get("slot", 0)))
        return {"id": os.path.basename(path), "count": len(entries), "presets": entries}

    def save_uploaded_backup_zip(self, filename: str, raw_bytes: bytes) -> dict:
        """Validate and store an external GP-200 backup .zip inside BACKUP_ROOT for browsing or full restore."""
        if not raw_bytes or len(raw_bytes) < 64:
            raise ValueError("Archivo .zip vacío o inválido.")
        if len(raw_bytes) > 64 * 1024 * 1024:
            raise ValueError("El archivo .zip supera el tamaño máximo permitido (64 MB).")
        import io
        try:
            with zipfile.ZipFile(io.BytesIO(raw_bytes), "r") as zf:
                prst_members = [n for n in zf.namelist() if n.lower().endswith(".prst") and not n.startswith("__MACOSX/")]
                if not prst_members:
                    raise ValueError("El .zip no contiene ningún archivo .prst válido de GP-200.")
                PresetDocument(zf.read(prst_members[0]))
        except zipfile.BadZipFile as exc:
            raise ValueError("El archivo no es un .zip válido.") from exc

        os.makedirs(BACKUP_ROOT, exist_ok=True)
        ts = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
        stem = os.path.splitext(os.path.basename(filename or "backup.zip"))[0]
        clean = "".join(c if c.isalnum() or c in "_-" else "_" for c in stem).strip("_")[:48] or "Backup"
        dest_name = f"imported-{ts}_{clean}.zip"
        dest_path = os.path.join(BACKUP_ROOT, dest_name)
        with open(dest_path, "wb") as f:
            f.write(raw_bytes)
        listed = self.list_backup_presets(dest_name)
        scenes_cnt = sum(1 for p in listed["presets"] if p.get("hasScenes"))
        return {
            "ok": True,
            "id": dest_name,
            "count": listed["count"],
            "scenesCount": scenes_cnt,
            "presets": listed["presets"],
        }

    def get_backup_restore_status(self) -> dict:
        with self._restore_lock:
            return dict(self._restore_state)

    def cancel_backup_restore(self) -> dict:
        self._restore_cancel.set()
        return self.get_backup_restore_status()

    def start_backup_restore_all(
        self,
        backup_id: str,
        restore_scenes: bool = True,
        bank_only: int | None = None,
    ) -> dict:
        """Restore all banks/presets (and optional MX42/GP-Snap scenes) from a saved backup folder or .zip."""
        if self.offline_mode:
            raise RuntimeError("Conectá la GP-200 en vivo para restaurar bancos del backup.")
        if not self.connected:
            self.connect()
        if self.is_backup_running():
            with self._restore_lock:
                if self._restore_state.get("running"):
                    return self.get_backup_restore_status()
            raise RuntimeError("Hay un respaldo o restauración en curso. Esperá a que termine o cancelalo.")

        kind, src_path = self._resolve_backup_source(backup_id)
        listed = self.list_backup_presets(backup_id)
        entries = list(listed.get("presets") or [])
        if bank_only is not None:
            b = int(bank_only)
            if not (1 <= b <= 64):
                raise ValueError("Banco fuera de rango (1..64).")
            lo, hi = (b - 1) * 4, (b - 1) * 4 + 3
            entries = [e for e in entries if lo <= int(e.get("slot", -1)) <= hi]
        if not entries:
            raise ValueError("El backup seleccionado no contiene presets para restaurar.")

        total = len(entries)
        want_scenes = bool(restore_scenes)
        with self._restore_lock:
            self._restore_cancel.clear()
            self._restore_state = {
                "running": True,
                "done": False,
                "cancelled": False,
                "error": None,
                "backupId": os.path.basename(src_path),
                "current": 0,
                "total": total,
                "pct": 0,
                "currentLabel": "Preparando restauración...",
                "scenesRestored": 0,
                "errors": 0,
                "restoreScenes": want_scenes,
            }

        def worker():
            orig_slot = None
            scenes_restored = 0
            err_count = 0
            zf_obj = None
            zf_names: dict[str, str] = {}
            try:
                if kind != "dir":
                    zf_obj = zipfile.ZipFile(src_path, "r")
                    for n in zf_obj.namelist():
                        zf_names[n] = n
                        zf_names.setdefault(os.path.basename(n), n)

                with self.midi.lock:
                    try:
                        orig_slot = self._read_active_doc().index
                    except Exception:
                        orig_slot = 0

                for idx_i, entry in enumerate(entries, start=1):
                    if self._restore_cancel.is_set():
                        with self._restore_lock:
                            self._restore_state.update({
                                "running": False,
                                "cancelled": True,
                                "currentLabel": f"Cancelado ({idx_i - 1}/{total}).",
                            })
                        return

                    target_slot = max(0, min(255, int(entry.get("slot", idx_i - 1))))
                    pos = slot_label(target_slot)
                    pf = str(entry.get("prstFile") or "")
                    sf = entry.get("sceneFile")
                    try:
                        if kind == "dir":
                            prst_fp = os.path.join(src_path, os.path.basename(pf))
                            with open(prst_fp, "rb") as f:
                                prst_bytes = f.read()
                            scene_bytes = None
                            if want_scenes:
                                sc_cand = os.path.join(src_path, os.path.basename(sf)) if sf else os.path.join(src_path, os.path.basename(pf)[:-5] + ".gpscene")
                                if os.path.isfile(sc_cand):
                                    with open(sc_cand, "rb") as sfd:
                                        scene_bytes = sfd.read()
                        else:
                            assert zf_obj is not None
                            member = zf_names.get(pf) or zf_names.get(os.path.basename(pf))
                            if not member:
                                raise FileNotFoundError(pf)
                            prst_bytes = zf_obj.read(member)
                            scene_bytes = None
                            if want_scenes:
                                sc_key = sf or (member[:-5] + ".gpscene")
                                sc_member = zf_names.get(sc_key) or zf_names.get(os.path.basename(sc_key))
                                if sc_member:
                                    scene_bytes = zf_obj.read(sc_member)

                        doc = PresetDocument(prst_bytes)
                        snap_bytes = None
                        if scene_bytes:
                            try:
                                bundle = json.loads(scene_bytes.decode("utf-8"))
                                b64 = bundle.get("sceneSnapshotBase64")
                                if b64 and bundle.get("hasScenes", True):
                                    snap_bytes = base64.b64decode(b64)
                            except Exception:
                                snap_bytes = None

                        with self.midi.lock:
                            last_slot_err = None
                            for _att in range(2):
                                try:
                                    sc_ok = self._write_slot_package_locked(
                                        target_slot,
                                        {"doc": doc, "sceneSnap": snap_bytes},
                                        include_scenes=bool(want_scenes and snap_bytes is not None),
                                    )
                                    if sc_ok:
                                        scenes_restored += 1
                                    last_slot_err = None
                                    break
                                except Exception as se:
                                    last_slot_err = se
                                    time.sleep(0.12)
                            if last_slot_err is not None:
                                raise last_slot_err
                            time.sleep(0.03)
                    except Exception:
                        err_count += 1

                    pct = int(round((idx_i / total) * 100))
                    with self._restore_lock:
                        self._restore_state.update({
                            "current": idx_i,
                            "pct": pct,
                            "currentLabel": f"{pos} · {entry.get('name') or pos}",
                            "scenesRestored": scenes_restored,
                            "errors": err_count,
                        })

                try:
                    self._save_name_cache()
                except Exception:
                    pass
                if orig_slot is not None:
                    try:
                        with self.midi.lock:
                            self.midi.write_records([(0x1008, struct.pack("<HH", 0, orig_slot))])
                            self._wait_idle(timeout=2.0)
                    except Exception:
                        pass
                self._last_state_cache = None
                self.ui_revision += 1

                with self._restore_lock:
                    self._restore_state.update({
                        "running": False,
                        "done": True,
                        "pct": 100,
                        "scenesRestored": scenes_restored,
                        "errors": err_count,
                        "currentLabel": f"✓ Restaurados {total - err_count}/{total} presets" + (f" ({scenes_restored} con Escenas)" if scenes_restored else ""),
                    })
            except Exception as e:
                with self._restore_lock:
                    self._restore_state.update({
                        "running": False,
                        "done": False,
                        "error": str(e),
                        "currentLabel": f"Error: {e}",
                    })
            finally:
                if zf_obj is not None:
                    try:
                        zf_obj.close()
                    except Exception:
                        pass

        threading.Thread(target=worker, name="gp200-backup-restore", daemon=True).start()
        return self.get_backup_restore_status()

    def import_backup_preset(
        self,
        backup_id: str,
        prst_file: str,
        mode: str = "push",
        save_slot: int | None = None,
        restore_scenes: bool = True,
    ) -> dict:
        """Load a preset (and optional .gpscene) from a saved backup into Editor, Offline library, or live GP-200."""
        kind, path = self._resolve_backup_source(backup_id)
        safe_prst = os.path.basename((prst_file or "").strip())
        if not safe_prst or not safe_prst.lower().endswith(".prst"):
            raise ValueError("Archivo .prst inválido.")
        scene_bytes: bytes | None = None
        if kind == "dir":
            prst_path = os.path.join(path, safe_prst)
            if not os.path.isfile(prst_path):
                raise FileNotFoundError(f"Preset no encontrado en el backup: {safe_prst}")
            with open(prst_path, "rb") as f:
                prst_bytes = f.read()
            sc_path = os.path.join(path, safe_prst[:-5] + ".gpscene")
            if restore_scenes and os.path.isfile(sc_path):
                with open(sc_path, "rb") as sf:
                    scene_bytes = sf.read()
        else:
            with zipfile.ZipFile(path, "r") as zf:
                target_member = next((n for n in zf.namelist() if os.path.basename(n) == safe_prst), None)
                if not target_member:
                    raise FileNotFoundError(f"Preset no encontrado en el ZIP: {safe_prst}")
                prst_bytes = zf.read(target_member)
                sc_member = target_member[:-5] + ".gpscene"
                if restore_scenes and sc_member in zf.namelist():
                    scene_bytes = zf.read(sc_member)

        doc = PresetDocument(prst_bytes)
        mode = (mode or "push").strip().lower()
        if mode == "editor":
            self.offline_doc = doc
            self.offline_chain = doc.extract_dual_chain_local()
            self.offline_filename = safe_prst
            self.offline_mode = True
            return {"ok": True, "mode": "editor", "name": doc.name, "state": self._build_offline_payload()}
        if mode == "offline":
            return self.import_offline_prst(safe_prst, prst_bytes, open_now=False)

        # mode == "push": send live (and optionally save to target slot + restore scenes if present)
        state = self._push_doc_to_device(doc, doc.extract_dual_chain_local(), save_slot=save_slot)
        scenes_restored = False
        if scene_bytes and self.supports(32):
            try:
                bundle = json.loads(scene_bytes.decode("utf-8"))
                if bundle.get("hasScenes") and bundle.get("sceneSnapshotBase64"):
                    state = self.import_scene_bundle(scene_bytes)
                    scenes_restored = True
            except Exception:
                pass
        return {
            "ok": True,
            "mode": "push",
            "name": doc.name,
            "scenesRestored": scenes_restored,
            "state": state,
        }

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
            fw_tag, fw_mode = self.current_firmware_tag()
            bdir = os.path.join(BACKUP_ROOT, f"presets-scenes-{fw_tag}-{ts}")
            zip_name = f"GP200_Presets_Escenas_{fw_tag}_{ts}.zip"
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
                    "firmwareTag": fw_tag,
                    "firmwareMode": fw_mode,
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
                        "firmwareTag": fw_tag,
                        "firmwareMode": fw_mode,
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
            # Safety backup of the current 100-slot drum bank before flashing
            try:
                ts = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
                bdir = os.path.join(BACKUP_ROOT, "drum-banks")
                os.makedirs(bdir, exist_ok=True)
                with open(os.path.join(bdir, f"drum_bank_{ts}_before_slot{slot:02d}.bin"), "wb") as bf:
                    bf.write(old)
            except OSError:
                pass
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
                    if self.sfu2_supported:
                        scene_fs = self.midi.sfu2_exchange(op=0)
                    elif self._gpf_ver() >= 2031:
                        scene_fs = self._read_gpf_scene_footswitches_locked()
                    if scene_fs is None:
                        scene_fs = self.midi.sfu_exchange(op=0)
                except Exception:
                    scene_fs = None
                try:
                    doc = self._read_active_doc()
                    scene_status = self._scene_mailbox(doc.index, doc.get_effect(10)["code"], 0)
                except Exception:
                    scene_status = None
            stock_tpl = parsed["globalsMap"].get(24, 0)
            active_tpl = 3 if scene_status in (0, 1, 2, 3, 5, 8, 9, 10, 11) else stock_tpl
            parsed["activeFootswitchMode"] = active_tpl
            parsed["sceneFootswitches"] = scene_fs
            parsed["scenesSupported"] = self.supports(16) or bool(self.gpsnap_info)
            if self.sfu2_supported:
                parsed["sfu2Actions"] = {str(k): v for k, v in SFU2_ACTIONS.items()}
                parsed["sfu2Positions"] = list(SFU2_POSITIONS)
            if self.ls_scene_names_info:
                std_acts = list(parsed.get("standardActions") or [])
                sc_acts = list(parsed.get("sceneActions") or [])
                ls_overrides = {6: "Modo Stomp", 18: "Modo Patch", 19: "Modo Escenas", 22: "Vista Escenas"}
                for idx_a, lbl_a in ls_overrides.items():
                    if idx_a < len(std_acts):
                        std_acts[idx_a] = lbl_a
                    if idx_a < len(sc_acts):
                        sc_acts[idx_a] = lbl_a
                parsed["standardActions"] = std_acts
                parsed["sceneActions"] = sc_acts
            self._usb_midi_in_ch = int(parsed["globalsMap"].get(16, 0))
            parsed["system"] = {
                "devPath": self.dev_path or "",
                "fwProfile": self._firmware_profile(),
                "fwModVersion": self._firmware_mod_version(),
                "formatCode": self.format_code,
                "identityHex": self.identity_hex,
                "mxeInfo": self.mxe_info,
                "firmwareMode": self._firmware_mode_label(),
                "gpsnap": self.gpsnap_info,
                "gpsnapSettings": self.gpsnap_settings,
                "gpsnapGuestsCount": len(self.gpsnap_guests),
                "modProfile": self.catalog.active_mod_profile,
                "capsMask": self.capabilities,
                "capabilities": [name for bit, name in sorted(CAP_FLAGS.items()) if self.capabilities & bit]
                + (["GpSnapScenes", "GpSnapCtrl", "GpSnapGuests"] if self.gpsnap_info else []),
                "scenesSupported": self.supports(16) or bool(self.gpsnap_info),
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
            if not self.connected:
                self.connect()
            payload = struct.pack("<Hh", selector, int(value))
            self.midi.write_records([(0x1008, payload)])
            time.sleep(0.06)
            res = self.get_settings()
            if selector == 36:
                self.auto_cab_match = bool(res["globalsMap"].get(36, 0))
            return res

    def set_eq_setting(self, selector: int, value: float) -> dict:
        return self.set_eq_batch([(selector, value)], fast=False)

    def set_eq_batch(self, items: list[tuple[int, float]], fast: bool = False) -> dict:
        """Write one or more Global EQ float32 parameters in a single atomic SysEx burst.
        When fast=True (live dragging), skips the full get_settings() dump for ~5ms response.
        """
        records = []
        for selector, value in items:
            sel = int(selector)
            val = float(value)
            if sel not in EQ_BY_SELECTOR:
                raise ValueError(f"Selector EQ no soportado: {sel}")
            _, name, mn, mx, _, _ = EQ_BY_SELECTOR[sel]
            if not math.isfinite(val):
                raise ValueError(f"EQ {name} valor inválido.")
            val = max(mn, min(mx, val))
            records.append((0x1005, struct.pack("<HHf", sel, 0, val)))
        if not records:
            return {"ok": True} if fast else self.get_settings()
        with self.midi.lock:
            if not self.connected:
                self.connect()
            self.midi.write_records(records)
            if fast:
                return {"ok": True}
            time.sleep(0.04)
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
        # Pause SysEx hardware polling while GP-200 hardware tuner (CC 58) is open so
        # closing the tuner (CC 58 = 0) never waits behind a SysEx poll timeout!
        if int(cc) == 58:
            self._tuner_until = (time.monotonic() + 90.0) if int(value) >= 64 else 0.0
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
            if not self.connected:
                self.connect()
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
            if not self.connected:
                self.connect()
            payload = struct.pack("<HBB", template, slot, action)
            self.midi.write_records([(0x100F, payload)])
            time.sleep(0.06)
            return self.get_settings()

    def reset_footswitch_template(self, template: int) -> dict:
        if template not in (0, 1, 2):
            raise ValueError("Solo se pueden resetear las plantillas 0, 1 o 2.")
        with self.midi.lock:
            if not self.connected:
                self.connect()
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
            if not self.connected:
                self.connect()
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

    def _summarize_prst_file(self, full: str, fn: str) -> dict:
        try:
            with open(full, "rb") as f:
                doc = PresetDocument(f.read())
            d = doc.to_dict(self.catalog)
            amp_ef = next((e for e in d["effects"] if e["familyName"] in ("NAM", "AMP") and not e["isNone"]), None)
            return {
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
            }
        except Exception as e:
            return {
                "filename": fn,
                "name": fn,
                "tempo": 120,
                "volume": 50,
                "amp": f"Error: {str(e)[:40]}",
                "activeFamilies": [],
                "hasNam": False,
                "dualChain": False,
                "mtime": int(os.path.getmtime(full)),
                "size": os.path.getsize(full),
            }

    # --- OFFLINE / CLOUD / UNIFIED SAVED PRESETS (Single folder: ~/Documentos/GP200/saved-presets) ---
    def list_offline_presets(self) -> dict:
        data = SAVED_PRESETS.list_saved_presets(self)
        items = [p for p in data["presets"] if p.get("origin") == "offline"]
        items.sort(key=lambda x: x.get("mtime", 0), reverse=True)
        return {"dir": data["dir"], "presets": items}

    def list_cloud_downloads(self) -> dict:
        data = SAVED_PRESETS.list_saved_presets(self)
        items = [p for p in data["presets"] if p.get("origin") == "cloud"]
        items.sort(key=lambda x: x.get("mtime", 0), reverse=True)
        return {"dir": data["dir"], "presets": items}

    def import_cloud_prst(
        self,
        filename: str,
        raw_bytes: bytes,
        meta: dict | None = None,
        open_now: bool = True,
    ) -> dict:
        """Save a cloud-downloaded .prst directly into the unified SAVED_PRESETS_DIR with metadata."""
        doc = PresetDocument(raw_bytes)  # validates TSRP/2-PG + checksum
        clean = SAVED_PRESETS.sanitize_filename(filename or doc.name, fallback="Cloud_Preset")
        raw_cloud = doc.to_bytes()
        saved_meta = dict(meta) if isinstance(meta, dict) else {}
        saved_meta.setdefault("title", doc.name)
        rec = SAVED_PRESETS.record_saved_preset(clean, raw_cloud, origin="cloud", meta=saved_meta)
        clean = rec["filename"]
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
            "dir": SAVED_PRESETS.SAVED_PRESETS_DIR,
            "name": doc.name,
            "state": state_payload,
            "list": self.list_cloud_downloads()["presets"],
        }

    def open_cloud_preset(self, filename: str) -> dict:
        return self.open_saved_preset(filename)

    def push_cloud_to_device(self, filename: str, save_slot: int | None = None) -> dict:
        return self.push_saved_preset(filename, save_slot=save_slot)

    def delete_cloud_preset(self, filename: str) -> dict:
        clean = os.path.basename((filename or "").replace("\\", "/").strip())
        if not clean or not SAVED_PRESETS.delete_saved_preset(clean):
            raise FileNotFoundError(f"Preset descargado de la nube no encontrado: {clean}")
        if self.offline_filename == clean:
            self.offline_filename = None
        return {"ok": True, "deleted": clean, "list": self.list_cloud_downloads()["presets"]}

    def delete_offline_preset(self, filename: str) -> dict:
        clean = os.path.basename((filename or "").replace("\\", "/").strip())
        if not clean or not SAVED_PRESETS.delete_saved_preset(clean):
            raise FileNotFoundError(f"Preset offline no encontrado: {clean}")
        if self.offline_filename == clean:
            self.offline_filename = None
        return {"ok": True, "deleted": clean, "list": self.list_offline_presets()["presets"]}

    def read_collection_prst_bytes(self, collection: str, filename: str) -> tuple[str, bytes]:
        try:
            return SAVED_PRESETS.read_saved_prst_bytes(filename)
        except FileNotFoundError:
            col = (collection or "offline").strip().lower()
            base_dir = CLOUD_PRESETS_DIR if col == "cloud" else OFFLINE_PRESETS_DIR
            clean = os.path.basename((filename or "").strip())
            full = os.path.join(base_dir, clean)
            if not clean or not clean.lower().endswith(".prst") or not os.path.isfile(full):
                raise FileNotFoundError(f"Preset guardado no encontrado: {clean}")
            with open(full, "rb") as f:
                return clean, f.read()

    def open_saved_preset(self, filename: str) -> dict:
        clean, raw = SAVED_PRESETS.read_saved_prst_bytes(filename)
        self.offline_doc = PresetDocument(raw)
        self.offline_chain = self.offline_doc.extract_dual_chain_local()
        self.offline_filename = clean
        self.offline_mode = True
        return self._build_offline_payload()

    def push_saved_preset(self, filename: str, save_slot: int | None = None) -> dict:
        clean, raw = SAVED_PRESETS.read_saved_prst_bytes(filename)
        src = PresetDocument(raw)
        res = self._push_doc_to_device(src, src.extract_dual_chain_local(), save_slot=save_slot)
        if save_slot is not None:
            try:
                SAVED_PRESETS.mark_uploaded_to_slot(clean, int(save_slot), raw)
            except Exception:
                pass
        return res

    def enter_offline(self, mode: str = "new", filename: str | None = None, name: str | None = None) -> dict:
        if mode == "open" and filename:
            return self.open_saved_preset(filename)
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
        raw_saved = doc.to_bytes()
        rec = SAVED_PRESETS.record_saved_preset(fname, raw_saved, origin="offline")
        fname = rec["filename"]
        if self.offline_mode:
            self.offline_filename = fname
        return {
            "ok": True,
            "filename": fname,
            "path": rec["path"],
            "name": doc.name,
            "list": self.list_offline_presets()["presets"],
        }

    def import_offline_prst(self, filename: str, raw_bytes: bytes, open_now: bool = True) -> dict:
        doc = PresetDocument(raw_bytes)  # validates TSRP/2-PG + checksum
        clean = SAVED_PRESETS.sanitize_filename(filename or doc.name, fallback="Offline_Preset")
        raw_imp = doc.to_bytes()
        rec = SAVED_PRESETS.record_saved_preset(clean, raw_imp, origin="offline")
        clean = rec["filename"]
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
        clean, raw = SAVED_PRESETS.read_saved_prst_bytes(filename)
        doc = PresetDocument(raw)
        return {"filename": clean, "preset": doc.to_dict(self.catalog)}

    def save_mobile_offline_presets(self, presets: list[dict]) -> dict:
        """Convert one or more mobile offline JSON presets into genuine binary GP-200 .prst files in unified saved-presets."""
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
            fname = SAVED_PRESETS.sanitize_filename(req_fn or clean_name, fallback="Mobile_Preset")
            orig = str(item.get("origin") or "offline").strip().lower()
            if orig not in ("offline", "cloud", "gp200"):
                orig = "offline"
            meta = {
                "artist": item.get("artist") or "",
                "sourceLabel": item.get("sourceLabel") or "",
                "title": item.get("title") or "",
            }
            rec = SAVED_PRESETS.record_saved_preset(
                fname,
                doc.to_bytes(),
                origin=orig,
                source_slot=item.get("sourceSlot") if isinstance(item.get("sourceSlot"), int) else None,
                meta=meta,
            )
            saved.append({"id": item.get("id"), "filename": rec["filename"], "name": clean_name})

        return {
            "ok": True,
            "count": len(saved),
            "saved": saved,
            "list": self.list_offline_presets()["presets"],
        }

    def push_offline_to_device(self, filename: str | None = None, save_slot: int | None = None) -> dict:
        """Apply a saved/offline .prst safely to the live GP-200 buffer using MX42/MX43 native live commands,
        and optionally commit it to save_slot (with automatic pre-backup)."""
        if filename:
            return self.push_saved_preset(filename, save_slot=save_slot)
        elif self.offline_doc is not None:
            src = PresetDocument(self.offline_doc.to_bytes())
            src_chain = dict(self.offline_chain)
        else:
            raise RuntimeError("No hay ningún preset offline seleccionado.")
        return self._push_doc_to_device(src, src_chain, save_slot=save_slot)

    def _push_doc_to_device(self, src: PresetDocument, src_chain: dict, save_slot: int | None = None) -> dict:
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
        ordinal = self.catalog.resolve_ordinal(family, ordinal)
        if self.gpsnap_info and not self.capabilities and family != module and (family, ordinal) in self.catalog.algorithms:
            new_code = int(self.catalog.algorithms[(family, ordinal)]["nativeCode"])
        else:
            new_code = self.catalog.wire_code(module, family, ordinal)
        alg = self.catalog.find_algorithm(module, new_code)
        if self.offline_mode and self.offline_doc is not None:
            self.offline_doc.patch_algorithm_local(module, new_code, alg.get("parameters", []) if alg else [])
            for pd in (alg.get("parameters", []) if alg else []):
                ps = pd["slot"]
                if module == 10 and ps in (13, 14):
                    continue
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
                if module == 10 and ps in (13, 14):
                    continue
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
        if self._tuner_until > time.monotonic():
            return {"changed": False, "tunerActive": True}
        if not self.midi.lock.acquire(blocking=False):
            return {"changed": False, "busy": True}
        try:
            doc = self._read_active_doc()
            self.last_preset = doc
            if self.gpforge_info:
                try:
                    st_gpf, _, _, _, p_gpf = self.midi.mxe_request(0x47, 0, timeout=0.08)
                    if st_gpf == 0 and len(p_gpf) >= 20 and struct.unpack_from("<I", p_gpf, 0)[0] == 0x31465047:
                        self.gpforge_info["dspPermille"] = int(struct.unpack_from("<I", p_gpf, 16)[0])
                except Exception:
                    pass
            if self.gpsnap_info and (
                self._gpsnap_dirty_scenes
                or not self.gpsnap_scenes_cache
                or self.gpsnap_scenes_cache.get("slot") != doc.index
            ):
                if not self.gpsnap_scenes_cache or self.gpsnap_scenes_cache.get("slot") != doc.index:
                    self.gpsnap_active_scene = None
                self._gpsnap_dirty_scenes = False
                self._refresh_gpsnap_slot_cache(doc.index)
                try:
                    from . import gpsnap as gpsnap_mod

                    self.gpsnap_settings = gpsnap_mod.read_settings(self.midi) or self.gpsnap_settings
                except Exception:
                    pass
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
                    "order": pr.get("chain"),
                    "fxMode": pr.get("fxLoopMode"),
                    "fxSend": pr.get("fxSendLevel"),
                    "fxRet": pr.get("fxReturnLevel"),
                    "rw1": doc.routing_word(1),
                    "scene": (payload.get("scenes") or {}).get("status", -1),
                    "sceneSaved": (payload.get("scenes") or {}).get("savedMask", 0),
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
            err_l = str(e).lower()
            if (not self.midi.is_open) or any(
                k in err_l
                for k in (
                    "desconect",
                    "cerrad",
                    "no such device",
                    "broken pipe",
                    "timeout escribiendo",
                    "enodev",
                    "winmm",
                    "midiout",
                    "midiin",
                    "puerto midi",
                    "inválido",
                )
            ):
                try:
                    self.midi.close()
                except Exception:
                    pass
                self.connected = False
                return {"changed": True, "connected": False, "disconnected": True, "error": str(e)}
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
                    "checksum": int(s.get("checksum", 0)),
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
            self._vault_save_ir_slot(slot, parsed["name"], wav_bytes, filename or f"{parsed['name']}.wav", parsed["checksum"], source="upload")
            return {
                "ok": True,
                "confirmed": confirmed,
                "slot": slot,
                "name": parsed["name"],
                "checksum": int(parsed["checksum"]),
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
            self._vault_update_ir_slot_name(slot, clean)
            return {"ok": True, "slot": slot, "name": clean, "irs": self.list_user_irs()["slots"]}

    def clear_user_ir(self, slot: int) -> dict:
        if not (0 <= slot < 20):
            raise ValueError("Slot User IR fuera de rango (0..19).")
        with self.midi.lock:
            self.midi.write_records([(0x1008, struct.pack("<HH", 23, slot))])
            time.sleep(0.2)
            self._refresh_user_ir_names()
            self._vault_remove_ir_slot(slot)
            return {"ok": True, "slot": slot, "irs": self.list_user_irs()["slots"]}

    # --- GP-200 Native SnapTone Slots (10 slots: 0-4 AMP 1-5, 5-9 DST 1-5; records 0x1012-0x1015 & 0x1008 id 41) ---
    @staticmethod
    def _validate_snaptone_blob(blob: bytes) -> None:
        if len(blob) != 0x1288 or blob[:4] != b"VTSI":
            raise ValueError(f"Blob SnapTone GP-200 inválido ({len(blob)} bytes, esperado 4744 bytes VTSI).")
        sz = struct.unpack_from("<I", blob, 4)[0]
        if sz != 0x1288:
            raise ValueError(f"Tamaño de cabecera SnapTone inválido ({sz}).")

    def _query_snaptone_slot_locked(self, slot: int) -> dict:
        q = bytearray(24)
        struct.pack_into("<H", q, 0, slot)
        q[2] = 1
        recs = self.midi.query_records(
            [(0x1012, bytes(q))],
            match_fn=lambda rs: any(t == 0x1012 and len(v) >= 24 and struct.unpack_from("<H", v, 0)[0] == slot for t, v in rs),
            timeout=0.35,
        )
        rv = next((v for t, v in recs if t == 0x1012 and len(v) >= 24 and struct.unpack_from("<H", v, 0)[0] == slot), None)
        if rv is None:
            return {"slot": slot, "state": 1, "name": ""}
        st_val = struct.unpack_from("<H", rv, 2)[0]
        nm = rv[8:24].split(b"\x00", 1)[0].decode("latin-1", errors="ignore").strip()
        return {"slot": slot, "state": st_val, "name": nm}

    def list_snaptones(self) -> dict:
        out = []
        if self.connected and not self.offline_mode:
            with self.midi.lock:
                misses = 0
                for s in range(10):
                    try:
                        item = self._query_snaptone_slot_locked(s)
                        misses = 0
                    except Exception:
                        item = {"slot": s, "state": 1, "name": ""}
                        misses += 1
                    block = "AMP" if s < 5 else "DST"
                    num = (s % 5) + 1
                    used = item["state"] == 0 and bool(item["name"])
                    out.append({
                        "slot": s,
                        "block": block,
                        "label": f"{block} SnapTone {num}",
                        "name": item["name"],
                        "used": used,
                        "state": item["state"],
                    })
                    if misses >= 3:
                        for rest in range(s + 1, 10):
                            blk = "AMP" if rest < 5 else "DST"
                            out.append({"slot": rest, "block": blk, "label": f"{blk} SnapTone {(rest % 5) + 1}", "name": "", "used": False, "state": 1})
                        break
        else:
            for s in range(10):
                blk = "AMP" if s < 5 else "DST"
                out.append({"slot": s, "block": blk, "label": f"{blk} SnapTone {(s % 5) + 1}", "name": "", "used": False, "state": 1})
        return {"slots": out}

    def upload_snaptone(self, slot: int, name: str, blob: bytes) -> dict:
        slot = int(slot)
        if not (0 <= slot < 10):
            raise ValueError("Slot SnapTone fuera de rango (0..9: 0-4 AMP, 5-9 DST).")
        if not self.connected:
            raise RuntimeError("Conectá la GP-200 por USB para subir un SnapTone.")
        self._validate_snaptone_blob(blob)
        clean = ir_mod.sanitize_ir_name(name or f"SnapTone_{slot + 1}")[:15].strip() or f"SnapTone_{slot + 1}"
        field = bytearray(0x2000)
        field[: len(blob)] = blob
        byte_sum = sum(field) & 0xFFFFFFFF
        payload = bytearray(24 + 0x2000)
        struct.pack_into("<HHI", payload, 0, slot, 0, byte_sum)
        nb = clean.encode("ascii", errors="ignore")[:15]
        payload[8 : 8 + len(nb)] = nb
        payload[24:] = field
        with self.midi.lock:
            self.midi.write_records([(0x1013, bytes(payload))])
            deadline = time.monotonic() + 5.0
            confirmed = False
            while time.monotonic() < deadline:
                time.sleep(0.22)
                try:
                    item = self._query_snaptone_slot_locked(slot)
                    if item["state"] == 0 and item["name"].rstrip(" ") == clean.rstrip(" "):
                        confirmed = True
                        break
                except Exception:
                    pass
        self._vault_save_snaptone_slot(slot, clean, blob, f"{clean}.clo", source="upload")
        return {"ok": True, "confirmed": confirmed, "slot": slot, "name": clean, "slots": self.list_snaptones()["slots"]}

    def rename_snaptone(self, slot: int, name: str) -> dict:
        slot = int(slot)
        if not (0 <= slot < 10):
            raise ValueError("Slot SnapTone fuera de rango (0..9).")
        clean = ir_mod.sanitize_ir_name(name or f"SnapTone_{slot + 1}")[:15].strip() or f"SnapTone_{slot + 1}"
        val = bytearray(20)
        struct.pack_into("<H", val, 0, slot)
        nb = clean.encode("ascii", errors="ignore")[:15]
        val[4 : 4 + len(nb)] = nb
        with self.midi.lock:
            self.midi.write_records([(0x1015, bytes(val))])
            time.sleep(0.18)
        self._vault_update_snaptone_slot_name(slot, clean)
        return {"ok": True, "slot": slot, "name": clean, "slots": self.list_snaptones()["slots"]}

    def clear_snaptone(self, slot: int) -> dict:
        slot = int(slot)
        if not (0 <= slot < 10):
            raise ValueError("Slot SnapTone fuera de rango (0..9).")
        with self.midi.lock:
            self.midi.write_records([(0x1008, struct.pack("<HH", 41, slot))])
            time.sleep(0.22)
        self._vault_remove_snaptone_slot(slot)
        return {"ok": True, "slot": slot, "slots": self.list_snaptones()["slots"]}

    # --- Scenes .gpscene Snapshot Export & Restore (MXE1 Service 2) ---
    @staticmethod
    def _scene_snapshot_crc(buf: bytes) -> int:
        tmp = bytearray(buf)
        tmp[36:40] = b"\x00\x00\x00\x00"
        return crc32_bytes(bytes(tmp))

    def _read_full_scene_snapshot_bytes(self) -> tuple[bytes, int]:
        if not self.supports(16):
            raise RuntimeError("Este firmware no soporta snapshot completo de Escenas (Service 2/7).")
        st, rev, size, token, _ = self.midi.mxe_request(2, 0)
        # Goaltoday 0.8.4 (Ch. 10): Service 2 returns status=8 when preset has an 8-Scene MBS2 bank -> use Service 7!
        if st == 8 and self.mbs2_supported:
            return self._read_mbs2_snapshot_locked()
        if st != 0 or size != 4144 or token == 0:
            if self.mbs2_supported:
                return self._read_mbs2_snapshot_locked()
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

    @classmethod
    def _prepare_mx42_scene_restore_bytes(cls, cur_snap: bytes, bak_snap: bytes, target_slot: int) -> bytes:
        """Build a firmware-accepted 4144-byte MBS1 or 6800-byte MBS2 restore snapshot from live cur_snap + backup scenes.

        Goaltoday MX42 Service 2/7 Op 4 (Commit) rejects with status=5 if Generation, Mode, Active,
        Identity/Ownership, or LiveWords (e.g. physical EXP pedal M10.p0) deviate from the live DSP.
        Starting from cur_snap and merging Scenes + Presence guarantees status=0!
        """
        is_mbs2 = len(cur_snap) == 6800
        patched = bytearray(cur_snap)
        bak_pres = struct.unpack_from("<I", bak_snap, 24)[0]
        struct.pack_into("<I", patched, 16, int(target_slot))
        struct.pack_into("<H", patched, 64, int(target_slot) & 0xFFFF)
        if is_mbs2:
            bak_cnt = 8 if (len(bak_snap) == 6800 and bak_pres == 255) else (4 if bak_pres in (15, 255) else 0)
            base_slice = bytes(patched[5472:6136])
            for sc_i in range(bak_cnt):
                base = 160 + sc_i * 664
                patched[base : base + 10 * 60] = bak_snap[base : base + 10 * 60]
                patched[base + 10 * 60 + 4 : base + 664] = bak_snap[base + 10 * 60 + 4 : base + 664]
            if bak_cnt == 4:
                for sc_i in range(4, 8):
                    base = 160 + sc_i * 664
                    patched[base : base + 664] = base_slice
            struct.pack_into("<I", patched, 24, 255 if bak_cnt == 8 else 15)
        elif bak_pres in (15, 255):
            # Copy Scenes A..D (M0..M9 params + bypass mask; preserve M10 live vol/exp word if needed)
            for sc_i in range(4):
                base = 160 + sc_i * 664
                patched[base : base + 10 * 60] = bak_snap[base : base + 10 * 60]
                # Copy M10 non-EXP params (p1..p14) + bypass mask at +660, keeping live M10.p0
                patched[base + 10 * 60 + 4 : base + 664] = bak_snap[base + 10 * 60 + 4 : base + 664]
            struct.pack_into("<I", patched, 24, 15)
        else:
            patched[160:2816] = bytes(2816 - 160)
            struct.pack_into("<I", patched, 24, 0)
            struct.pack_into("<I", patched, 28, 255)
        struct.pack_into("<I", patched, 36, cls._scene_snapshot_crc(bytes(patched)))
        return bytes(patched)

    def _persist_slot_to_flash_locked(self, slot: int, name: str | None = None) -> None:
        """Persist the active slot's RAM preset + MX42 scene bank permanently into GP-200 Flash (TLV 0x2003)."""
        clean = (name or "").strip()
        if not clean:
            try:
                clean = self._read_active_doc().name.strip()
            except Exception:
                clean = f"Preset {int(slot) + 1:03d}"
        clean = "".join(c for c in clean if 32 <= ord(c) <= 126)[:16] or "Preset"
        name_val = bytearray(20)
        struct.pack_into("<H", name_val, 0, int(slot) & 0xFFFF)
        name_b = clean.encode("ascii")
        name_val[4 : 4 + len(name_b)] = name_b
        self.midi.write_records([(0x2003, bytes(name_val))])
        self._wait_idle()
        self._remember_preset_name(int(slot), clean, flush=False)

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
        if len(snap) not in (4144, 6800):
            raise ValueError(f"Tamaño de snapshot .gpscene inválido ({len(snap)} bytes, se esperaban 4144 o 6800).")
        if len(snap) == 6800 and not self.mbs2_supported:
            raise RuntimeError("Este archivo .gpscene contiene 8 Escenas (MBS2 · 6800B) y requiere Goaltoday Mod v0.8.4+.")
        stored_rev = struct.unpack_from("<I", snap, 36)[0]
        if self._scene_snapshot_crc(snap) != stored_rev:
            raise ValueError("CRC interno del snapshot .gpscene corrupto.")

        with self.midi.lock:
            if len(snap) == 6800:
                cur_snap, live_rev = self._read_mbs2_snapshot_locked()
            else:
                cur_snap, live_rev = self._read_full_scene_snapshot_bytes()
            live_slot = struct.unpack_from("<I", cur_snap, 16)[0]
            final_snap = self._prepare_mx42_scene_restore_bytes(cur_snap, snap, live_slot)

            if len(final_snap) == 6800:
                self._write_mbs2_snapshot_locked(final_snap, live_rev)
            else:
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
            self._persist_slot_to_flash_locked(live_slot)
            return self.get_full_state()

    # ---------- GOALTODAY 0.8.4 FX LAB (MXE1 Service 6) ----------
    def get_fxlab_status(self, refresh: bool = False) -> dict:
        if not self.connected or self.offline_mode:
            return {"supported": False, "ready": False, "installed": [], "targets": []}
        with self.midi.lock:
            if refresh or self.fxlab_info is None:
                try:
                    info = fxlab_mod.probe_and_read_fxlab(self.midi, self._fxlab_targets, timeout=0.4)
                    self.fxlab_info = info
                    self.catalog.set_fxlab_catalog(info)
                except Exception:
                    pass
            info = self.fxlab_info
            if not info or not info.get("supported"):
                return {"supported": False, "ready": False, "installed": [], "targets": []}
            active_slots: set[tuple[int, int]] = set()
            if self.last_preset is not None:
                for m in range(11):
                    ef = self.last_preset.get_effect(m)
                    ident = self.catalog.identity(m, ef["code"])
                    if ident.get("known") and not ident.get("isNone"):
                        active_slots.add((int(ident["family"]), int(ident["ordinal"])))
            disabled = set(info.get("disabledKeys") or [])
            by_slot = info.get("bySlot") or {}
            targets_out = []
            for t in self._fxlab_targets:
                k, fam, ord_i, cap = t["key"], t["family"], t["ordinal"], t["capacity"]
                if k in disabled:
                    continue
                stock_alg = self.catalog.algorithms.get((fam, ord_i))
                stock_name = stock_alg["name"] if stock_alg else f"{FAMILIES[fam]} #{ord_i}"
                inst = by_slot.get((fam, ord_i))
                targets_out.append(
                    {
                        "key": k,
                        "family": fam,
                        "familyName": FAMILIES[fam],
                        "ordinal": ord_i,
                        "stockName": stock_name,
                        "capacity": cap,
                        "inUseActive": (fam, ord_i) in active_slots,
                        "installed": (
                            {"name": inst["name"], "idHex": inst["idHex"], "revisionHex": inst["revisionHex"]}
                            if isinstance(inst, dict)
                            else None
                        ),
                    }
                )
            return {
                "supported": True,
                "ready": bool(info.get("ready")),
                "generation": int(info.get("generation") or 0),
                "installed": list(info.get("installed") or []),
                "targets": targets_out,
            }

    def inspect_fxlab_package(self, raw: bytes) -> dict:
        pkg = fxlab_mod.inspect_fxlab_package(raw)
        st = self.get_fxlab_status(refresh=False)
        compatible = [
            t for t in (st.get("targets") or [])
            if t["capacity"] >= pkg["required"] and not t["inUseActive"]
        ]
        return {"ok": True, "package": pkg, "compatibleTargets": compatible, "fxlab": st}

    def install_fxlab_package(self, raw: bytes, target_key: int) -> dict:
        if not self.connected or self.offline_mode:
            raise RuntimeError("Conectá la GP-200 por USB en modo normal para instalar un paquete FX Lab.")
        if not self.fxlab_info or not self.fxlab_info.get("supported"):
            raise RuntimeError("Este firmware no soporta FX Lab (requiere Goaltoday Custom Mod v0.8.4+).")
        k = int(target_key)
        target = next((t for t in self._fxlab_targets if t["key"] == k), None)
        if target is None:
            raise ValueError(f"Destino FX Lab inválido: {k}.")
        with self.midi.lock:
            doc = self._read_active_doc()
            self.last_preset = doc
            for m in range(11):
                ef = doc.get_effect(m)
                ident = self.catalog.identity(m, ef["code"])
                if ident.get("known") and not ident.get("isNone"):
                    if int(ident["family"]) == target["family"] and int(ident["ordinal"]) == target["ordinal"]:
                        raise RuntimeError(
                            f"El destino #{k} está actualmente usado en el preset activo (bloque {MODULES[m]}). "
                            "Cambiá de preset o reemplazá ese bloque antes de instalar."
                        )
            res = fxlab_mod.install_fxlab_package(
                self.midi, raw, k, self._fxlab_targets, max_chunk=self.max_chunk
            )
            # Refresh FX Lab catalog immediately and return updated state
            info = fxlab_mod.probe_and_read_fxlab(self.midi, self._fxlab_targets, timeout=0.6)
            self.fxlab_info = info
            self.catalog.set_fxlab_catalog(info)
            res["fxlab"] = self.get_fxlab_status(refresh=False)
            res["state"] = self.get_full_state()
            return res

    # ---------- PRESET, BANK & SCENE ORGANIZER ----------
    def _backup_organizer_packages(self, pkgs: list[dict], tag: str) -> str:
        ts = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
        bdir = os.path.join(BACKUP_ROOT, "organizer", f"{ts}_{tag}")
        try:
            os.makedirs(bdir, exist_ok=True)
            for pkg in pkgs:
                s = int(pkg["slot"])
                doc: PresetDocument = pkg["doc"]
                safe = "".join(c if c.isalnum() or c in " _-" else "_" for c in (doc.name or "Preset")).strip() or "Preset"
                base = f"{slot_label(s)}_{safe}"
                with open(os.path.join(bdir, f"{base}.prst"), "wb") as f:
                    f.write(doc.to_bytes())
                if pkg.get("sceneSnap"):
                    with open(os.path.join(bdir, f"{base}.scenes.bin"), "wb") as sf:
                        sf.write(pkg["sceneSnap"])
                if pkg.get("gpsnapRaw"):
                    with open(os.path.join(bdir, f"{base}.gpsnap.bin"), "wb") as gf:
                        gf.write(pkg["gpsnapRaw"])
        except Exception:
            return ""
        return bdir

    def _read_saved_doc_retry(self, slot: int, attempts: int = 2) -> PresetDocument:
        last_err: Exception | None = None
        for i in range(max(1, attempts)):
            try:
                return self._read_saved_doc(slot)
            except Exception as e:
                last_err = e
                time.sleep(0.06 * (i + 1))
        raise last_err if last_err else IOError(f"No se pudo leer el preset en slot {slot}.")

    def _commit_mx42_scene_snapshot_locked(self, target_slot: int, snap: bytes, preset_name: str | None = None) -> bool:
        if not (self.supports(16) and self.supports(32)) or len(snap) != 4144:
            return False
        try:
            self.midi.write_records([(0x1008, struct.pack("<HH", 0, target_slot))])
            self._wait_idle()
            time.sleep(0.04)
            cur_snap, live_rev = self._read_full_scene_snapshot_bytes()
            final_snap = self._prepare_mx42_scene_restore_bytes(cur_snap, snap, int(target_slot))
            st, _, _, token, _ = self.midi.mxe_request(2, 2, revision=live_rev, arg0=len(final_snap))
            if st != 0 or token == 0:
                return False
            for off in range(0, len(final_snap), self.max_chunk):
                part = final_snap[off : off + self.max_chunk]
                cst, _, _, _, _ = self.midi.mxe_request(2, 3, revision=live_rev, arg0=off, arg1=token, payload=part)
                if cst != 0:
                    return False
            mst, _, _, _, _ = self.midi.mxe_request(2, 4, revision=live_rev, arg0=0, arg1=token)
            if mst != 0:
                return False
            self._wait_idle()
            # CRITICAL: TLV 0x2003 flushes the restored MX42 RAM scene bank permanently into GP-200 Flash!
            self._persist_slot_to_flash_locked(int(target_slot), preset_name)
            return True
        except Exception:
            return False

    def _read_slot_package_locked(self, slot: int, include_scenes: bool) -> dict:
        doc = self._read_saved_doc_retry(slot, attempts=2)
        snap_bytes: bytes | None = None
        gpsnap_raw: bytes | None = None
        if include_scenes and self.supports(16) and self.supports(32):
            try:
                # Select target slot FIRST so MX42 mailbox & snapshot correspond to `slot` (not the previously active slot!)
                self.midi.write_records([(0x1008, struct.pack("<HH", 0, slot))])
                self._wait_idle()
                vol_code = doc.get_effect(10)["code"]
                mb_code = self._scene_mailbox(slot, vol_code, 0)
                # In MX42: 0..3 = Scene A..D, 5 = BASE, 4 = Scenes OFF
                if mb_code != 4:
                    raw_snap, _ = self._read_full_scene_snapshot_bytes()
                    presence = struct.unpack_from("<I", raw_snap, 24)[0] if len(raw_snap) >= 28 else 0
                    if presence != 0:
                        snap_bytes = raw_snap
            except Exception:
                snap_bytes = None
        elif include_scenes and self.gpsnap_info is not None:
            try:
                from . import gpsnap as gpsnap_mod

                _, raw = gpsnap_mod.read_scene_record_raw(self.midi, slot)
                if raw:
                    gpsnap_raw = raw
            except Exception:
                gpsnap_raw = None
        return {"slot": int(slot), "doc": doc, "sceneSnap": snap_bytes, "gpsnapRaw": gpsnap_raw}

    def _write_slot_package_locked(self, target_slot: int, pkg: dict, include_scenes: bool) -> bool:
        doc: PresetDocument = pkg["doc"]
        repl = self._build_replacement_records(target_slot, doc)
        last_err: Exception | None = None
        for attempt in range(2):
            try:
                self.midi.write_records(repl)
                if self.supports(16):
                    self._wait_idle(timeout=4.5)
                    time.sleep(0.015)
                else:
                    time.sleep(0.10)
                last_err = None
                break
            except Exception as e:
                last_err = e
                time.sleep(0.10)
        if last_err is not None:
            raise last_err
        self._remember_preset_name(target_slot, doc.name, flush=False)
        snap = pkg.get("sceneSnap")
        if include_scenes and snap and self.supports(16) and self.supports(32):
            return self._commit_mx42_scene_snapshot_locked(target_slot, snap, preset_name=doc.name)
        if include_scenes and self.gpsnap_info is not None:
            try:
                from . import gpsnap as gpsnap_mod

                graw = pkg.get("gpsnapRaw")
                if graw:
                    dec = gpsnap_mod.decode_scene_record(graw)
                    re_enc = gpsnap_mod.encode_scene_record(int(target_slot) + 2, dec["scenes"], dec.get("pre2"))
                    gpsnap_mod.write_scene_record_raw(self.midi, target_slot, re_enc)
                    self._refresh_gpsnap_slot_cache(target_slot)
                    return True
                else:
                    try:
                        gpsnap_mod.delete_scene_record(self.midi, target_slot)
                    except Exception:
                        pass
            except Exception:
                return False
        return False

    def organize_presets(self, action: str, from_slot: int, to_slot: int, include_scenes: bool = True) -> dict:
        """Swap, copy, or shift-move presets across GP-200 flash slots with automatic pre-backup and 1-click Undo."""
        if not self.connected or self.offline_mode:
            raise RuntimeError("Conectá la GP-200 en vivo para mover o intercambiar presets.")
        act = (action or "swap").strip().lower()
        if act not in ("swap", "copy", "move"):
            raise ValueError("Acción inválida (usá swap, copy o move).")
        src = int(from_slot)
        dst = int(to_slot)
        if not (0 <= src <= 255 and 0 <= dst <= 255):
            raise ValueError("Slot fuera de rango (0..255).")
        if src == dst:
            raise ValueError("El preset de origen y el de destino son el mismo.")
        if act == "move" and abs(dst - src) > 32:
            raise ValueError("Para mover desplazando más de 32 presets usá 'Intercambiar' o mové por bancos.")

        with self.midi.lock:
            if act == "swap":
                read_slots = [src, dst]
                plan = [(dst, src), (src, dst)]
            elif act == "copy":
                read_slots = [src, dst]
                plan = [(dst, src)]
            else:  # move (insert + shift)
                if src < dst:
                    span = list(range(src, dst + 1))
                    read_slots = span
                    plan = [(s, s + 1) for s in range(src, dst)] + [(dst, src)]
                else:
                    span = list(range(dst, src + 1))
                    read_slots = span
                    plan = [(dst, src)] + [(s, s - 1) for s in range(dst + 1, src + 1)]

            pkgs: dict[int, dict] = {}
            for s in read_slots:
                pkgs[s] = self._read_slot_package_locked(s, include_scenes=bool(include_scenes))

            backup_dir = self._backup_organizer_packages(
                list(pkgs.values()),
                f"preset_{act}_{slot_label(src)}_to_{slot_label(dst)}",
            )

            self._last_organizer_undo = {
                "kind": "slots",
                "label": f"preset {act} {slot_label(src)}→{slot_label(dst)}",
                "includeScenes": bool(include_scenes),
                "selectSlot": src,
                "packages": {s: pkgs[s] for s in read_slots},
            }

            scenes_moved = 0
            affected_slots = []
            for target_slot, source_slot in plan:
                affected_slots.append(target_slot)
                if self._write_slot_package_locked(target_slot, pkgs[source_slot], include_scenes=bool(include_scenes)):
                    scenes_moved += 1

            self._save_preset_names_cache()
            # Reload destination slot into active RAM so pedal UI matches flash immediately
            self.midi.write_records([(0x1008, struct.pack("<HH", 0, dst))])
            self._wait_idle()
            state = self.get_full_state()
            return {
                "ok": True,
                "action": act,
                "fromSlot": src,
                "toSlot": dst,
                "fromLabel": slot_label(src),
                "toLabel": slot_label(dst),
                "movedCount": len(plan),
                "affectedSlots": affected_slots,
                "scenesMoved": scenes_moved,
                "canUndo": True,
                "backupDir": backup_dir,
                "names": dict(self.preset_names),
                "state": state,
            }

    def organize_banks(self, action: str, from_bank: int, to_bank: int, include_scenes: bool = True) -> dict:
        """Swap, copy, or shift-move whole 4-preset banks (1..64) with automatic pre-backup and 1-click Undo."""
        if not self.connected or self.offline_mode:
            raise RuntimeError("Conectá la GP-200 en vivo para mover o intercambiar bancos.")
        act = (action or "swap").strip().lower()
        if act not in ("swap", "copy", "move"):
            raise ValueError("Acción inválida (usá swap, copy o move).")
        fb = int(from_bank)
        tb = int(to_bank)
        if not (1 <= fb <= 64 and 1 <= tb <= 64):
            raise ValueError("Número de banco fuera de rango (1..64).")
        if fb == tb:
            raise ValueError("El banco de origen y el de destino son el mismo.")
        if act == "move" and abs(tb - fb) > 8:
            raise ValueError("Para mover desplazando más de 8 bancos (32 presets) usá 'Intercambiar bancos'.")

        def bank_slots(b: int) -> list[int]:
            base = (b - 1) * 4
            return [base, base + 1, base + 2, base + 3]

        with self.midi.lock:
            if act == "swap":
                banks_to_read = [fb, tb]
                bank_plan = [(tb, fb), (fb, tb)]
            elif act == "copy":
                banks_to_read = [fb, tb]
                bank_plan = [(tb, fb)]
            else:  # move (insert bank + shift intermediate banks)
                if fb < tb:
                    banks_to_read = list(range(fb, tb + 1))
                    bank_plan = [(b, b + 1) for b in range(fb, tb)] + [(tb, fb)]
                else:
                    banks_to_read = list(range(tb, fb + 1))
                    bank_plan = [(tb, fb)] + [(b, b - 1) for b in range(tb + 1, fb + 1)]

            pkgs: dict[int, dict] = {}
            for b in banks_to_read:
                for s in bank_slots(b):
                    pkgs[s] = self._read_slot_package_locked(s, include_scenes=bool(include_scenes))

            backup_dir = self._backup_organizer_packages(
                list(pkgs.values()),
                f"bank_{act}_{fb:02d}_to_{tb:02d}",
            )

            self._last_organizer_undo = {
                "kind": "slots",
                "label": f"banco {act} {fb:02d}→{tb:02d}",
                "includeScenes": bool(include_scenes),
                "selectSlot": (fb - 1) * 4,
                "packages": dict(pkgs),
            }

            slot_plan: list[tuple[int, int]] = []
            for dst_b, src_b in bank_plan:
                for dst_s, src_s in zip(bank_slots(dst_b), bank_slots(src_b)):
                    slot_plan.append((dst_s, src_s))

            scenes_moved = 0
            affected_slots = []
            for dst_s, src_s in slot_plan:
                affected_slots.append(dst_s)
                if self._write_slot_package_locked(dst_s, pkgs[src_s], include_scenes=bool(include_scenes)):
                    scenes_moved += 1

            self._save_preset_names_cache()
            target_first = (tb - 1) * 4
            self.midi.write_records([(0x1008, struct.pack("<HH", 0, target_first))])
            self._wait_idle()
            state = self.get_full_state()
            return {
                "ok": True,
                "action": act,
                "fromBank": fb,
                "toBank": tb,
                "movedCount": len(slot_plan),
                "affectedSlots": affected_slots,
                "scenesMoved": scenes_moved,
                "canUndo": True,
                "backupDir": backup_dir,
                "names": dict(self.preset_names),
                "state": state,
            }

    def organize_scenes(self, action: str, from_scene: int, to_scene: int, slot: int | None = None) -> dict:
        """Swap, copy, or shift-move Scenes (A=0..D=3) inside a preset (Goaltoday MX42/MX43 & GP-Snap)."""
        if not self.connected or self.offline_mode:
            raise RuntimeError("Conectá la GP-200 en vivo para mover o intercambiar Escenas.")
        act = (action or "swap").strip().lower()
        if act not in ("swap", "copy", "move"):
            raise ValueError("Acción inválida (usá swap, copy o move).")
        fs = int(from_scene)
        ts = int(to_scene)
        if not (0 <= fs <= 3 and 0 <= ts <= 3):
            raise ValueError("Índice de escena fuera de rango (0..3 / A..D).")
        if fs == ts:
            raise ValueError("La escena de origen y destino son la misma.")

        def _reorder_list(items: list):
            arr = list(items)
            if act == "swap":
                arr[fs], arr[ts] = arr[ts], arr[fs]
            elif act == "copy":
                arr[ts] = arr[fs]
            else:  # move (insert + shift)
                picked = arr.pop(fs)
                arr.insert(ts, picked)
            return arr

        def _remap_active(cur_act: int) -> int:
            if cur_act not in (0, 1, 2, 3):
                return cur_act
            if act == "swap":
                if cur_act == fs:
                    return ts
                if cur_act == ts:
                    return fs
                return cur_act
            if act == "copy":
                return cur_act
            # move
            order = [0, 1, 2, 3]
            picked = order.pop(fs)
            order.insert(ts, picked)
            return order.index(cur_act)

        with self.midi.lock:
            if slot is not None:
                t_slot = max(0, min(255, int(slot)))
                if self.last_preset is None or self.last_preset.index != t_slot:
                    self.midi.write_records([(0x1008, struct.pack("<HH", 0, t_slot))])
                    self._wait_idle()
            doc = self._read_active_doc()
            cur_slot = doc.index

            # Path 1: Goaltoday MX42 / MX43 (exact 4144-byte SceneLayout: FirstScene=160, SceneBytes=664)
            if self.supports(16) and self.supports(32):
                snap, live_rev = self._read_full_scene_snapshot_bytes()
                presence = struct.unpack_from("<I", snap, 24)[0]
                if presence == 0:
                    raise RuntimeError("Este preset todavía no tiene Escenas activas. Activá Escenas primero en el Editor.")
                # Save pre-backup
                ts_str = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
                bdir = os.path.join(BACKUP_ROOT, "organizer", f"{ts_str}_scenes_{slot_label(cur_slot)}_{act}")
                try:
                    os.makedirs(bdir, exist_ok=True)
                    with open(os.path.join(bdir, f"{slot_label(cur_slot)}_scenes_before.bin"), "wb") as bf:
                        bf.write(snap)
                except Exception:
                    bdir = ""

                self._last_organizer_undo = {
                    "kind": "mx42_scenes",
                    "slot": cur_slot,
                    "label": f"escenas {slot_label(cur_slot)} {'ABCD'[fs]}→{'ABCD'[ts]}",
                    "snap": snap,
                }

                scene_chunks = [snap[160 + k * 664 : 160 + (k + 1) * 664] for k in range(4)]
                new_chunks = _reorder_list(scene_chunks)
                patched = bytearray(snap)
                for k in range(4):
                    patched[160 + k * 664 : 160 + (k + 1) * 664] = new_chunks[k]
                # Remap presence bitmask (offset 24, bits 0..3) so moved/copied scenes stay marked present in firmware!
                pres_bits = [(presence >> k) & 1 for k in range(4)]
                new_pres_bits = _reorder_list(pres_bits)
                new_presence = (presence & ~0xF) | sum((b << k) for k, b in enumerate(new_pres_bits))
                struct.pack_into("<I", patched, 24, new_presence)
                cur_active = struct.unpack_from("<I", snap, 28)[0]
                new_active = _remap_active(cur_active)
                struct.pack_into("<I", patched, 28, new_active)
                struct.pack_into("<I", patched, 36, self._scene_snapshot_crc(bytes(patched)))
                final_snap = bytes(patched)

                st, _, _, token, _ = self.midi.mxe_request(2, 2, revision=live_rev, arg0=len(final_snap))
                if st != 0 or token == 0:
                    raise IOError(f"La GP-200 rechazó actualizar las Escenas (status={st}).")
                for off in range(0, len(final_snap), self.max_chunk):
                    part = final_snap[off : off + self.max_chunk]
                    cst, _, _, _, _ = self.midi.mxe_request(2, 3, revision=live_rev, arg0=off, arg1=token, payload=part)
                    if cst != 0:
                        raise IOError(f"Chunk de Escenas rechazado en offset {off} (status={cst}).")
                mst, _, _, _, _ = self.midi.mxe_request(2, 4, revision=live_rev, arg0=0, arg1=token)
                if mst != 0:
                    raise IOError(f"Commit de Escenas rechazado (status={mst}).")
                self._wait_idle()
                self._persist_slot_to_flash_locked(cur_slot)
                return {
                    "ok": True,
                    "kind": "scenes",
                    "engine": "mx42",
                    "action": act,
                    "slot": cur_slot,
                    "fromScene": fs,
                    "toScene": ts,
                    "fromLetter": "ABCD"[fs],
                    "toLetter": "ABCD"[ts],
                    "canUndo": True,
                    "backupDir": bdir,
                    "state": self.get_full_state(),
                }

            # Path 2: GP-Snap (Groove Gurus 0x200C GPSC record)
            if self.gpsnap_info is not None:
                from . import gpsnap as gpsnap_mod

                owner, raw = gpsnap_mod.read_scene_record_raw(self.midi, cur_slot)
                if not raw:
                    raise RuntimeError("Este preset todavía no tiene Escenas guardadas en GP-Snap.")
                dec = gpsnap_mod.decode_scene_record(raw)
                scenes_list = list(dec["scenes"])
                if not any(scenes_list):
                    raise RuntimeError("No hay Escenas guardadas en este preset.")
                self._last_organizer_undo = {
                    "kind": "gpsnap_scenes",
                    "slot": cur_slot,
                    "label": f"escenas GP-Snap {slot_label(cur_slot)} {'ABCD'[fs]}→{'ABCD'[ts]}",
                    "raw": raw,
                }
                new_scenes = _reorder_list(scenes_list)
                # Deep-copy copied scene dict so edits remain independent
                if act == "copy" and new_scenes[ts] is not None:
                    new_scenes[ts] = json.loads(json.dumps(new_scenes[ts]))
                new_raw = gpsnap_mod.encode_scene_record(owner, new_scenes, dec.get("pre2"))
                gpsnap_mod.write_scene_record_raw(self.midi, cur_slot, new_raw)
                self._refresh_gpsnap_slot_cache(cur_slot)
                return {
                    "ok": True,
                    "kind": "scenes",
                    "engine": "gpsnap",
                    "action": act,
                    "slot": cur_slot,
                    "fromScene": fs,
                    "toScene": ts,
                    "fromLetter": "ABCD"[fs],
                    "toLetter": "ABCD"[ts],
                    "canUndo": True,
                    "state": self.get_full_state(),
                }

            raise RuntimeError("Tu firmware actual (Stock) no soporta Escenas. Se requiere Goaltoday MX42/MX43 o GP-Snap.")

    def undo_last_organize(self) -> dict:
        """1-click Undo for the last preset, bank, or scene organizer operation."""
        if not self.connected or self.offline_mode:
            raise RuntimeError("Conectá la GP-200 en vivo para deshacer.")
        u = self._last_organizer_undo
        if not u:
            raise RuntimeError("No hay ningún movimiento reciente del organizador para deshacer.")

        with self.midi.lock:
            kind = u.get("kind")
            if kind == "slots":
                inc = bool(u.get("includeScenes", True))
                pkgs: dict[int, dict] = u.get("packages") or {}
                restored = 0
                for s, pkg in pkgs.items():
                    self._write_slot_package_locked(int(s), pkg, include_scenes=inc)
                    restored += 1
                self._save_preset_names_cache()
                sel = int(u.get("selectSlot", 0))
                self.midi.write_records([(0x1008, struct.pack("<HH", 0, sel))])
                self._wait_idle()
                self._last_organizer_undo = None
                return {
                    "ok": True,
                    "undone": u.get("label", ""),
                    "restoredCount": restored,
                    "affectedSlots": [int(s) for s in pkgs.keys()],
                    "canUndo": False,
                    "names": dict(self.preset_names),
                    "state": self.get_full_state(),
                }
            if kind == "mx42_scenes":
                s = int(u["slot"])
                ok = self._commit_mx42_scene_snapshot_locked(s, u["snap"])
                if not ok:
                    raise IOError("No se pudo restaurar el snapshot anterior de Escenas.")
                self._last_organizer_undo = None
                return {
                    "ok": True,
                    "undone": u.get("label", ""),
                    "canUndo": False,
                    "state": self.get_full_state(),
                }
            if kind == "gpsnap_scenes":
                from . import gpsnap as gpsnap_mod

                s = int(u["slot"])
                gpsnap_mod.write_scene_record_raw(self.midi, s, u["raw"])
                self._refresh_gpsnap_slot_cache(s)
                self._last_organizer_undo = None
                return {
                    "ok": True,
                    "undone": u.get("label", ""),
                    "canUndo": False,
                    "state": self.get_full_state(),
                }
            raise RuntimeError("Tipo de deshacer desconocido.")

    # --- Bank Level Mixer (A/B/C/D Volume Balancing) ---
    def get_bank_levels(self, bank: int | None = None) -> dict:
        if self.offline_mode:
            raise RuntimeError("El Nivelador de Banco requiere la GP-200 conectada en vivo.")
        if not self.dev_path:
            self.connect()
        with self.midi.lock:
            cur_doc = self.last_preset or self._read_active_doc()
            cur_slot = int(cur_doc.index)
            b = (cur_slot // 4) if bank is None else max(0, min(63, int(bank)))
            base = b * 4
            out = []
            for k in range(4):
                s = base + k
                if s == cur_slot:
                    d = cur_doc
                else:
                    d = self._read_saved_doc_retry(s, attempts=2)
                out.append({
                    "slot": s,
                    "letter": "ABCD"[k],
                    "position": slot_label(s),
                    "name": d.name,
                    "volume": int(d.volume),
                    "active": s == cur_slot,
                })
            return {"bank": b, "bankLabel": f"BANCO {b + 1:02d}", "activeSlot": cur_slot, "slots": out}

    def set_bank_level(self, slot: int, volume: int, save: bool = False) -> dict:
        if self.offline_mode:
            raise RuntimeError("El Nivelador de Banco requiere la GP-200 conectada en vivo.")
        s = max(0, min(255, int(slot)))
        vol = max(0, min(100, int(volume)))
        if not self.dev_path:
            self.connect()
        with self.midi.lock:
            cur_doc = self.last_preset or self._read_active_doc()
            if s == int(cur_doc.index):
                # Live update active preset volume immediately
                cur_doc.patch_general_local(volume=vol)
                self.midi.write_records([(0, bytes(4)), (2, cur_doc.raw_rec2)])
                self.last_preset = cur_doc
                if save:
                    repl = self._build_replacement_records(s, cur_doc)
                    self.midi.write_records(repl)
                    self._wait_idle(timeout=4.5)
                st = self._build_state_payload(cur_doc, self.last_chain, self.last_scene_info)
                return {"ok": True, "slot": s, "volume": vol, "saved": bool(save), "state": st}
            # Non-active slot: read saved doc, patch volume and write back to Flash
            doc = self._read_saved_doc_retry(s, attempts=2)
            doc.patch_general_local(volume=vol)
            repl = self._build_replacement_records(s, doc)
            self.midi.write_records(repl)
            if self.supports(16):
                self._wait_idle(timeout=4.5)
            else:
                time.sleep(0.10)
            return {"ok": True, "slot": s, "volume": vol, "saved": True}

    # --- Complete Preset + Scenes Pack (.gp200pack.zip) ---
    def export_preset_pack(self) -> tuple[str, bytes]:
        import io
        import zipfile

        prst_name, prst_bytes = self.export_active_prst()
        base = re.sub(r"\.prst$", "", prst_name, flags=re.I) or "GP200_Preset"
        scene_name: str | None = None
        scene_bytes: bytes | None = None
        if not self.offline_mode and self.connected:
            try:
                scene_name, scene_bytes = self.export_scene_bundle()
            except Exception:
                scene_name, scene_bytes = None, None
        manifest = {
            "format": "live-studio-pack-v1",
            "presetFile": prst_name,
            "sceneFile": scene_name,
            "hasScenes": bool(scene_bytes),
            "exportedAt": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        }
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            zf.writestr("manifest.json", json.dumps(manifest, indent=2, ensure_ascii=False))
            zf.writestr(prst_name, prst_bytes)
            if scene_name and scene_bytes:
                zf.writestr(scene_name, scene_bytes)
        return f"{base}.gp200pack.zip", buf.getvalue()

    def export_share_bundle(
        self,
        kind: str,
        slots: list[int] | None = None,
        banks: list[int] | None = None,
        include_scenes: bool = True,
    ) -> tuple[str, str, bytes, int]:
        """Export one or many presets, banks, scenes, or installed NAM slots as a single file or ZIP.
        Returns (filename, mime, raw_bytes, count)."""
        import io
        import zipfile

        k = str(kind or "presets").strip().lower()
        target_slots: list[int] = []
        seen: set[int] = set()
        for b in (banks or []):
            bi = int(b)
            if 0 <= bi <= 63:
                for off in range(4):
                    s = bi * 4 + off
                    if s not in seen:
                        seen.add(s)
                        target_slots.append(s)
        for s in (slots or []):
            si = int(s)
            if 0 <= si <= 255 and si not in seen:
                seen.add(si)
                target_slots.append(si)

        if k in ("nam", "nams"):
            nam_slots = [s for s in target_slots if 0 <= s < 32]
            if not nam_slots:
                raise ValueError("Seleccioná al menos un slot NAM para compartir.")
            if not self.connected and not self.offline_mode:
                try:
                    self.connect()
                except Exception:
                    pass
            items: list[tuple[str, bytes]] = []
            if self.connected and not self.offline_mode and self.supports(512):
                with self.midi.lock:
                    for s in nam_slots:
                        cur_name, _, _, raw = self._read_nam_record_locked(s)
                        if not cur_name:
                            continue
                        self._vault_save_nam_bytes(s, cur_name, raw)
                        safe = "".join(c if c.isalnum() or c in " _-" else "_" for c in cur_name).strip() or f"NAM{s+1:02d}"
                        items.append((f"NAM{s+1:02d}_{safe}.bin", raw))
            else:
                # Offline fallback: read from persistent GP-200 Vault!
                meta = self._vault_load_meta()
                _, _, nams_dir = self._vault_dirs()
                for s in nam_slots:
                    fp = os.path.join(nams_dir, f"{s:02d}.bin")
                    if os.path.isfile(fp):
                        with open(fp, "rb") as nf:
                            raw = nf.read()
                        nm = str((meta.get("nams") or {}).get(str(s)) or f"NAM{s+1:02d}")
                        safe = "".join(c if c.isalnum() or c in " _-" else "_" for c in nm).strip() or f"NAM{s+1:02d}"
                        items.append((f"NAM{s+1:02d}_{safe}.bin", raw))
            if not items:
                raise ValueError("Los slots NAM seleccionados están vacíos (o sincronizá tu GP-200 a la Bóveda primero).")
            if len(items) == 1:
                return items[0][0], "application/octet-stream", items[0][1], 1
            buf = io.BytesIO()
            with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
                for fn, raw in items:
                    zf.writestr(fn, raw)
            return f"GP200_NAM_{len(items)}_Capturas.zip", "application/zip", buf.getvalue(), len(items)

        if not self.connected and not self.offline_mode:
            try:
                self.connect()
            except Exception:
                pass
        if not self.connected or self.offline_mode:
            return self._export_share_bundle_from_vault(k, target_slots, banks=banks, include_scenes=include_scenes)

        if not target_slots:
            if self.last_preset is not None:
                target_slots = [int(self.last_preset.index)]
            else:
                target_slots = [0]

        if k in ("scene", "scenes"):
            if len(target_slots) == 1 and self.last_preset is not None and target_slots[0] == int(self.last_preset.index):
                fn, data = self.export_scene_bundle()
                return fn, "application/json", data, 1
            if not (self.supports(16) or self.gpsnap_info):
                raise RuntimeError("Tu firmware actual (Stock) no tiene soporte de Escenas.")
            items_sc: list[tuple[str, bytes]] = []
            orig_slot = int(self.last_preset.index) if self.last_preset is not None else None
            with self.midi.lock:
                try:
                    for s in target_slots:
                        pkg = self._read_slot_package_locked(s, include_scenes=True)
                        doc = pkg["doc"]
                        safe = "".join(c if c.isalnum() or c in " _-" else "_" for c in (doc.name or "Preset")).strip() or "Preset"
                        pos = slot_label(s)
                        if pkg.get("mx42_snap"):
                            bundle = {
                                "format": "gp200-mx42-scene-v1",
                                "presetName": doc.name,
                                "slot": s,
                                "sceneSnapshotBase64": base64.b64encode(pkg["mx42_snap"]).decode("ascii"),
                            }
                            items_sc.append((f"{pos}_{safe}.gpscene", json.dumps(bundle, indent=2, ensure_ascii=False).encode("utf-8")))
                        elif pkg.get("gpsnap_raw"):
                            bundle = {
                                "format": "gp200-gpsnap-scene-v1",
                                "presetName": doc.name,
                                "slot": s,
                                "gpsnapRecordBase64": base64.b64encode(pkg["gpsnap_raw"]).decode("ascii"),
                            }
                            items_sc.append((f"{pos}_{safe}.gpscene", json.dumps(bundle, indent=2, ensure_ascii=False).encode("utf-8")))
                finally:
                    if orig_slot is not None and (len(target_slots) > 1 or (target_slots and target_slots[0] != orig_slot)):
                        try:
                            self.midi.write_records([(0x1008, struct.pack("<HH", 0, orig_slot))])
                            self._wait_idle(timeout=3.0)
                        except Exception:
                            pass
            if not items_sc:
                raise ValueError("Ninguno de los presets seleccionados tiene Escenas guardadas.")
            if len(items_sc) == 1:
                return items_sc[0][0], "application/json", items_sc[0][1], 1
            buf = io.BytesIO()
            with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
                for fn, raw in items_sc:
                    zf.writestr(fn, raw)
            return f"GP200_Escenas_{len(items_sc)}.zip", "application/zip", buf.getvalue(), len(items_sc)

        # Default: presets / banks (with optional scenes)
        inc_sc = bool(include_scenes) and (self.supports(16) or bool(self.gpsnap_info))
        if len(target_slots) == 1 and not inc_sc:
            with self.midi.lock:
                doc = self._read_saved_doc(target_slots[0])
            safe = "".join(c if c.isalnum() or c in " _-" else "_" for c in (doc.name or "Preset")).strip() or "Preset"
            return f"{slot_label(target_slots[0])}_{safe}.prst", "application/octet-stream", doc.to_bytes(), 1

        orig_slot = int(self.last_preset.index) if self.last_preset is not None else None
        buf = io.BytesIO()
        manifest_items = []
        scenes_found = 0
        with self.midi.lock:
            try:
                with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
                    for s in target_slots:
                        pkg = self._read_slot_package_locked(s, include_scenes=inc_sc)
                        doc = pkg["doc"]
                        safe = "".join(c if c.isalnum() or c in " _-" else "_" for c in (doc.name or "Preset")).strip() or "Preset"
                        pos = slot_label(s)
                        prst_fn = f"{pos}_{safe}.prst"
                        zf.writestr(prst_fn, doc.to_bytes())
                        sc_fn = None
                        if pkg.get("mx42_snap"):
                            sc_fn = f"{pos}_{safe}.gpscene"
                            sc_obj = {
                                "format": "gp200-mx42-scene-v1",
                                "presetName": doc.name,
                                "slot": s,
                                "sceneSnapshotBase64": base64.b64encode(pkg["mx42_snap"]).decode("ascii"),
                            }
                            zf.writestr(sc_fn, json.dumps(sc_obj, indent=2, ensure_ascii=False).encode("utf-8"))
                            scenes_found += 1
                        elif pkg.get("gpsnap_raw"):
                            sc_fn = f"{pos}_{safe}.gpscene"
                            sc_obj = {
                                "format": "gp200-gpsnap-scene-v1",
                                "presetName": doc.name,
                                "slot": s,
                                "gpsnapRecordBase64": base64.b64encode(pkg["gpsnap_raw"]).decode("ascii"),
                            }
                            zf.writestr(sc_fn, json.dumps(sc_obj, indent=2, ensure_ascii=False).encode("utf-8"))
                            scenes_found += 1
                        manifest_items.append({"slot": s, "position": pos, "name": doc.name, "presetFile": prst_fn, "sceneFile": sc_fn})
                    manifest = {
                        "format": "live-studio-share-bundle-v1",
                        "kind": k,
                        "count": len(manifest_items),
                        "scenesCount": scenes_found,
                        "exportedAt": datetime.datetime.now(datetime.timezone.utc).isoformat(),
                        "items": manifest_items,
                    }
                    zf.writestr("manifest.json", json.dumps(manifest, indent=2, ensure_ascii=False))
            finally:
                if inc_sc and orig_slot is not None:
                    try:
                        self.midi.write_records([(0x1008, struct.pack("<HH", 0, orig_slot))])
                        self._wait_idle(timeout=3.0)
                    except Exception:
                        pass

        if banks and len(banks) == 1 and not slots:
            zip_name = f"GP200_Banco_{int(banks[0]) + 1:02d}.zip"
        elif banks and not slots:
            zip_name = f"GP200_{len(banks)}_Bancos.zip"
        elif len(target_slots) == 1:
            safe0 = "".join(c if c.isalnum() or c in "_-" else "_" for c in (manifest_items[0]["name"] or "Preset")).strip("_") or "Preset"
            zip_name = f"{manifest_items[0]['position']}_{safe0}.gp200pack.zip"
        else:
            zip_name = f"GP200_{len(target_slots)}_Presets.zip"
        return zip_name, "application/zip", buf.getvalue(), len(target_slots)

    # ==================== PERSISTENT OFFLINE GP-200 VAULT ("MI GP-200 GUARDADA") ====================
    @staticmethod
    def _vault_dirs() -> tuple[str, str, str]:
        p_dir = os.path.join(VAULT_DIR, "presets")
        s_dir = os.path.join(VAULT_DIR, "scenes")
        n_dir = os.path.join(VAULT_DIR, "nams")
        ir_s_dir = os.path.join(VAULT_DIR, "ir-slots")
        st_s_dir = os.path.join(VAULT_DIR, "snaptone-slots")
        for d in (VAULT_DIR, p_dir, s_dir, n_dir, ir_s_dir, st_s_dir):
            os.makedirs(d, exist_ok=True)
        return p_dir, s_dir, n_dir

    @staticmethod
    def _vault_slot_dirs() -> tuple[str, str, str]:
        ir_s_dir = os.path.join(VAULT_DIR, "ir-slots")
        st_s_dir = os.path.join(VAULT_DIR, "snaptone-slots")
        gl_path = os.path.join(VAULT_DIR, "globals.json")
        for d in (VAULT_DIR, ir_s_dir, st_s_dir):
            os.makedirs(d, exist_ok=True)
        return ir_s_dir, st_s_dir, gl_path

    def _vault_save_ir_slot(self, slot: int, name: str, wav_bytes: bytes, filename: str, checksum: int, source: str = "upload") -> None:
        try:
            s = int(slot)
            if not (0 <= s < 20):
                return
            ir_s_dir, _, _ = self._vault_slot_dirs()
            with open(os.path.join(ir_s_dir, f"{s:02d}.wav"), "wb") as f:
                f.write(wav_bytes)
            meta = self._vault_load_meta()
            ir_map = dict(meta.get("irSlots") or {})
            ir_map[str(s)] = {
                "slot": s,
                "name": str(name or f"IR {s + 1:02d}").strip()[:16],
                "filename": os.path.basename(filename or f"IR_{s + 1:02d}.wav"),
                "checksum": int(checksum) & 0xFFFFFFFF,
                "size": len(wav_bytes),
                "source": source,
                "updatedAt": datetime.datetime.now(datetime.timezone.utc).isoformat(),
            }
            meta["irSlots"] = ir_map
            meta["syncedAt"] = datetime.datetime.now(datetime.timezone.utc).isoformat()
            self._vault_save_meta(meta)
        except Exception:
            pass

    def _vault_update_ir_slot_name(self, slot: int, name: str) -> None:
        try:
            meta = self._vault_load_meta()
            ir_map = dict(meta.get("irSlots") or {})
            if str(slot) in ir_map:
                ir_map[str(slot)]["name"] = str(name).strip()[:16]
                meta["irSlots"] = ir_map
                self._vault_save_meta(meta)
        except Exception:
            pass

    def _vault_remove_ir_slot(self, slot: int) -> None:
        try:
            ir_s_dir, _, _ = self._vault_slot_dirs()
            fp = os.path.join(ir_s_dir, f"{int(slot):02d}.wav")
            if os.path.isfile(fp):
                os.unlink(fp)
            meta = self._vault_load_meta()
            ir_map = dict(meta.get("irSlots") or {})
            if str(slot) in ir_map:
                ir_map.pop(str(slot), None)
                meta["irSlots"] = ir_map
                self._vault_save_meta(meta)
        except Exception:
            pass

    def _vault_save_snaptone_slot(self, slot: int, name: str, blob: bytes, filename: str, source: str = "upload") -> None:
        try:
            s = int(slot)
            if not (0 <= s < 10):
                return
            _, st_s_dir, _ = self._vault_slot_dirs()
            with open(os.path.join(st_s_dir, f"{s:02d}.clo"), "wb") as f:
                f.write(blob)
            meta = self._vault_load_meta()
            st_map = dict(meta.get("snaptoneSlots") or {})
            st_map[str(s)] = {
                "slot": s,
                "block": "AMP" if s < 5 else "DST",
                "name": str(name or f"SnapTone {s + 1:02d}").strip()[:15],
                "filename": os.path.basename(filename or f"SnapTone_{s + 1:02d}.clo"),
                "size": len(blob),
                "source": source,
                "updatedAt": datetime.datetime.now(datetime.timezone.utc).isoformat(),
            }
            meta["snaptoneSlots"] = st_map
            meta["syncedAt"] = datetime.datetime.now(datetime.timezone.utc).isoformat()
            self._vault_save_meta(meta)
        except Exception:
            pass

    def _vault_update_snaptone_slot_name(self, slot: int, name: str) -> None:
        try:
            meta = self._vault_load_meta()
            st_map = dict(meta.get("snaptoneSlots") or {})
            if str(slot) in st_map:
                st_map[str(slot)]["name"] = str(name).strip()[:15]
                meta["snaptoneSlots"] = st_map
                self._vault_save_meta(meta)
        except Exception:
            pass

    def _vault_remove_snaptone_slot(self, slot: int) -> None:
        try:
            _, st_s_dir, _ = self._vault_slot_dirs()
            fp = os.path.join(st_s_dir, f"{int(slot):02d}.clo")
            if os.path.isfile(fp):
                os.unlink(fp)
            meta = self._vault_load_meta()
            st_map = dict(meta.get("snaptoneSlots") or {})
            if str(slot) in st_map:
                st_map.pop(str(slot), None)
                meta["snaptoneSlots"] = st_map
                self._vault_save_meta(meta)
        except Exception:
            pass

    def _vault_save_globals_snapshot(self, settings_dict: dict) -> dict:
        _, _, gl_path = self._vault_slot_dirs()
        fw_tag, fw_mode_live = self.current_firmware_tag()
        fw_mode = (settings_dict.get("system") or {}).get("firmwareMode") or fw_mode_live
        snap = {
            "format": "gp200-globals-v1",
            "savedAt": datetime.datetime.now(datetime.timezone.utc).isoformat(),
            "firmwareTag": fw_tag,
            "firmwareMode": fw_mode,
            "globalsMap": settings_dict.get("globalsMap") or {},
            "eqMap": settings_dict.get("eqMap") or {},
            "footswitchTemplates": settings_dict.get("footswitchTemplates") or [],
            "sceneFootswitches": settings_dict.get("sceneFootswitches"),
            "drum": settings_dict.get("drum") or {},
            "tunerConfig": settings_dict.get("tunerConfig"),
        }
        tmp = f"{gl_path}.{os.getpid()}.tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(snap, f, indent=2, ensure_ascii=False)
        atomic_replace(tmp, gl_path)
        meta = self._vault_load_meta()
        meta["globalsSavedAt"] = snap["savedAt"]
        meta["firmwareTag"] = fw_tag
        meta["firmwareMode"] = fw_mode
        self._vault_save_meta(meta)
        return snap

    def vault_snapshot_globals(self) -> dict:
        if not self.connected or self.offline_mode:
            raise RuntimeError("Conectá la GP-200 por USB para respaldar los Ajustes Globales.")
        s = self.get_settings()
        snap = self._vault_save_globals_snapshot(s)
        return {"ok": True, "globals": snap, "vault": self.get_vault_status()}

    def vault_link_ir_slot(self, slot: int, name: str, wav_bytes: bytes, filename: str = "User_IR.wav") -> dict:
        s = int(slot)
        if not (0 <= s < 20):
            raise ValueError("Slot User IR fuera de rango (0..19).")
        parsed = ir_mod.parse_wav_for_gp200(wav_bytes, s, name or os.path.splitext(filename)[0] or f"IR_{s + 1:02d}")
        ir_mod.save_ir_backup_wav(filename or f"{parsed['name']}.wav", wav_bytes)
        self._vault_save_ir_slot(s, parsed["name"], wav_bytes, filename or f"{parsed['name']}.wav", parsed["checksum"], source="manual")
        # Compare against cached/live hardware checksum for that slot
        hw_slot = next((x for x in self.user_ir_cache if x.get("index", x.get("slot")) == s), None)
        hw_sum = int(hw_slot.get("checksum", 0)) if hw_slot else 0
        verified = bool(hw_sum and hw_sum == int(parsed["checksum"]))
        return {
            "ok": True,
            "slot": s,
            "name": parsed["name"],
            "checksum": int(parsed["checksum"]),
            "hwChecksum": hw_sum,
            "verified": verified,
            "vault": self.get_vault_status(),
        }

    def vault_unlink_ir_slot(self, slot: int) -> dict:
        s = int(slot)
        if not (0 <= s < 20):
            raise ValueError("Slot User IR fuera de rango (0..19).")
        self._vault_remove_ir_slot(s)
        return {"ok": True, "slot": s, "vault": self.get_vault_status()}

    def vault_link_snaptone_slot(self, slot: int, name: str, raw_bytes: bytes, filename: str = "SnapTone.clo") -> dict:
        s = int(slot)
        if not (0 <= s < 10):
            raise ValueError("Slot SnapTone fuera de rango (0..9).")
        blob = raw_bytes[:0x1288] if len(raw_bytes) >= 0x1288 else raw_bytes
        self._validate_snaptone_blob(blob)
        clean = ir_mod.sanitize_ir_name(name or os.path.splitext(filename)[0] or f"SnapTone_{s + 1}")[:15].strip() or f"SnapTone_{s + 1}"
        try:
            os.makedirs(SNAPTONE_LIB_DIR, exist_ok=True)
            safe_fn = re.sub(r"[^A-Za-z0-9._-]+", "_", clean).strip("_") or f"snaptone_{s + 1}"
            with open(os.path.join(SNAPTONE_LIB_DIR, f"{safe_fn}.clo"), "wb") as sf:
                sf.write(blob)
        except Exception:
            pass
        self._vault_save_snaptone_slot(s, clean, blob, filename or f"{clean}.clo", source="manual")
        return {"ok": True, "slot": s, "name": clean, "vault": self.get_vault_status()}

    def vault_unlink_snaptone_slot(self, slot: int) -> dict:
        s = int(slot)
        if not (0 <= s < 10):
            raise ValueError("Slot SnapTone fuera de rango (0..9).")
        self._vault_remove_snaptone_slot(s)
        return {"ok": True, "slot": s, "vault": self.get_vault_status()}

    def vault_link_nam_slot(self, slot: int, name: str, raw_bytes: bytes, filename: str = "Capture.nam") -> dict:
        s = int(slot)
        if not (0 <= s < 32):
            raise ValueError("Slot NAM fuera de rango (0..31).")
        if len(raw_bytes) == NAM_RECORD_SIZE and raw_bytes[:4] == b"NAM1":
            rec = bytearray(raw_bytes)
            struct.pack_into("<I", rec, 4, s)
            clean = re.sub(r"[^A-Za-z0-9 _-]", "_", (name or "").strip())[:16].strip()
            if clean:
                rec[16:48] = clean.encode("ascii", errors="ignore").ljust(32, b"\x00")
            else:
                clean = bytes(rec[16:48]).split(b"\x00", 1)[0].decode("ascii", errors="ignore").strip() or f"NAM_{s + 1:02d}"
            record = bytes(rec)
        else:
            clean = re.sub(r"[^A-Za-z0-9 _-]", "_", (name or os.path.splitext(filename)[0]).strip())[:16].strip() or f"NAM_{s + 1:02d}"
            weights = self.catalog.parse_nam_a2_lite(raw_bytes)
            record = self.catalog.build_nam_record(s, clean, weights)
        self._vault_save_nam_bytes(s, clean, record)
        return {"ok": True, "slot": s, "name": clean, "vault": self.get_vault_status()}

    def vault_unlink_nam_slot(self, slot: int) -> dict:
        s = int(slot)
        if not (0 <= s < 32):
            raise ValueError("Slot NAM fuera de rango (0..31).")
        _, _, n_dir = self._vault_dirs()
        fp = os.path.join(n_dir, f"{s:02d}.bin")
        if os.path.isfile(fp):
            os.unlink(fp)
        meta = self._vault_load_meta()
        n_map = dict(meta.get("nams") or {})
        n_map.pop(str(s), None)
        meta["nams"] = n_map
        self._vault_save_meta(meta)
        return {"ok": True, "slot": s, "vault": self.get_vault_status()}

    def vault_restore_ir_slot(self, slot: int) -> dict:
        s = int(slot)
        ir_s_dir, _, _ = self._vault_slot_dirs()
        fp = os.path.join(ir_s_dir, f"{s:02d}.wav")
        if not os.path.isfile(fp):
            raise FileNotFoundError(f"No hay archivo .wav en la Bóveda para IR {s + 1:02d}.")
        meta = self._vault_load_meta()
        entry = (meta.get("irSlots") or {}).get(str(s)) or {}
        with open(fp, "rb") as f:
            wav_bytes = f.read()
        return self.upload_user_ir(s, entry.get("name") or f"IR_{s + 1:02d}", wav_bytes, entry.get("filename") or f"IR_{s + 1:02d}.wav")

    def vault_restore_snaptone_slot(self, slot: int) -> dict:
        s = int(slot)
        _, st_s_dir, _ = self._vault_slot_dirs()
        fp = os.path.join(st_s_dir, f"{s:02d}.clo")
        if not os.path.isfile(fp):
            raise FileNotFoundError(f"No hay archivo .clo en la Bóveda para SnapTone {s + 1:02d}.")
        meta = self._vault_load_meta()
        entry = (meta.get("snaptoneSlots") or {}).get(str(s)) or {}
        with open(fp, "rb") as f:
            blob = f.read()
        return self.upload_snaptone(s, entry.get("name") or f"SnapTone_{s + 1:02d}", blob)

    def vault_restore_nam_slot(self, slot: int) -> dict:
        s = int(slot)
        _, _, n_dir = self._vault_dirs()
        fp = os.path.join(n_dir, f"{s:02d}.bin")
        if not os.path.isfile(fp):
            raise FileNotFoundError(f"No hay captura NAM en la Bóveda para NAM {s + 1:02d}.")
        meta = self._vault_load_meta()
        nm = (meta.get("nams") or {}).get(str(s)) or f"NAM_{s + 1:02d}"
        with open(fp, "rb") as f:
            raw = f.read()
        return self.upload_nam(s, nm, raw)

    def vault_restore_globals(self, snap: dict | None = None) -> dict:
        if not self.connected or self.offline_mode:
            raise RuntimeError("Conectá la GP-200 por USB para restaurar Ajustes Globales.")
        if snap is None:
            _, _, gl_path = self._vault_slot_dirs()
            if not os.path.isfile(gl_path):
                raise FileNotFoundError("No hay snapshot de Ajustes Globales guardado en la Bóveda.")
            with open(gl_path, "r", encoding="utf-8") as f:
                snap = json.load(f)
        g_map = snap.get("globalsMap") or {}
        applied_g = 0
        for sel_s, val in g_map.items():
            try:
                sel = int(sel_s)
                self.set_global_setting(sel, int(val))
                applied_g += 1
            except Exception:
                continue
        eq_map = snap.get("eqMap") or {}
        eq_items = []
        for sel_s, val in eq_map.items():
            try:
                eq_items.append((int(sel_s), float(val)))
            except Exception:
                continue
        if eq_items:
            try:
                self.set_eq_batch(eq_items, fast=True)
            except Exception:
                pass
        templates = snap.get("footswitchTemplates") or []
        for t_idx, acts in enumerate(templates[:3]):
            if isinstance(acts, list):
                for slot_i, act in enumerate(acts[:20]):
                    try:
                        self.set_global_footswitch(t_idx, slot_i, int(act))
                    except Exception:
                        continue
        sfu = snap.get("sceneFootswitches")
        if isinstance(sfu, dict) and isinstance(sfu.get("actions"), list) and self.supports(16):
            for slot_i, act in enumerate(sfu["actions"][:16]):
                try:
                    self.set_scene_footswitch(slot_i, int(act))
                except Exception:
                    continue
        drum = snap.get("drum") or {}
        if isinstance(drum, dict) and any(k in drum for k in ("pattern", "tempo", "volume")):
            try:
                self.set_drum(
                    pattern=int(drum["pattern"]) if "pattern" in drum else None,
                    tempo=int(drum["tempo"]) if "tempo" in drum else None,
                    volume=int(drum["volume"]) if "volume" in drum else None,
                )
            except Exception:
                pass
        return {"ok": True, "globalsApplied": applied_g, "eqApplied": len(eq_items)}

    def export_rig_vault_zip(self) -> tuple[str, bytes]:
        import io
        import zipfile

        p_dir, s_dir, n_dir = self._vault_dirs()
        ir_s_dir, st_s_dir, gl_path = self._vault_slot_dirs()
        status = self.get_vault_status()
        meta = self._vault_load_meta()
        buf = io.BytesIO()
        counts = {
            "presets": 0, "scenes": 0, "nams": 0, "irSlots": 0, "snaptoneSlots": 0,
            "phoneNamLib": 0, "phoneIrLib": 0, "globals": False,
        }
        with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            exported_slots: set[int] = set()
            for fn in sorted(os.listdir(p_dir)):
                if fn.endswith(".prst"):
                    zf.write(os.path.join(p_dir, fn), f"presets/{fn}")
                    counts["presets"] += 1
                    try:
                        exported_slots.add(int(fn[:3]))
                    except Exception:
                        pass
            # Fallback: if gp200-vault/presets is empty or partial, fill missing GP-200 slots from unified saved-presets/
            if counts["presets"] < 256:
                try:
                    sp_data = SAVED_PRESETS.list_saved_presets(None)
                    for item in sp_data.get("presets") or []:
                        if item.get("origin") == "gp200" and isinstance(item.get("sourceSlot"), int):
                            sl = item["sourceSlot"]
                            if 0 <= sl <= 255 and sl not in exported_slots:
                                _, raw = SAVED_PRESETS.read_saved_prst_bytes(item["filename"])
                                zf.writestr(f"presets/{sl:03d}.prst", raw)
                                exported_slots.add(sl)
                                counts["presets"] += 1
                                if str(sl) not in (meta.get("names") or {}):
                                    meta.setdefault("names", {})[str(sl)] = item.get("name") or f"Preset {sl + 1:03d}"
                except Exception:
                    pass
            for fn in sorted(os.listdir(s_dir)):
                if fn.endswith(".gpscene"):
                    zf.write(os.path.join(s_dir, fn), f"scenes/{fn}")
                    counts["scenes"] += 1
            for fn in sorted(os.listdir(n_dir)):
                if fn.endswith((".bin", ".nam")):
                    zf.write(os.path.join(n_dir, fn), f"nams/{fn}")
                    counts["nams"] += 1
            for fn in sorted(os.listdir(ir_s_dir)):
                if fn.endswith(".wav"):
                    zf.write(os.path.join(ir_s_dir, fn), f"ir-slots/{fn}")
                    counts["irSlots"] += 1
            for fn in sorted(os.listdir(st_s_dir)):
                if fn.endswith(".clo"):
                    zf.write(os.path.join(st_s_dir, fn), f"snaptone-slots/{fn}")
                    counts["snaptoneSlots"] += 1
            # Include PC offline NAM, IR & SnapTone libraries for 100% PC <-> Android Drive parity
            from .paths import NAM_LIB_DIR, IR_LIB_DIR, SNAPTONE_LIB_DIR
            counts["phoneSnaptoneLib"] = 0
            if os.path.isdir(NAM_LIB_DIR):
                for fn in sorted(os.listdir(NAM_LIB_DIR)):
                    fp = os.path.join(NAM_LIB_DIR, fn)
                    if os.path.isfile(fp) and not fn.startswith(".") and fn.lower().endswith((".nam", ".clo", ".bin", ".json")):
                        zf.write(fp, f"library/nam-library/{fn}")
                        counts["phoneNamLib"] += 1
            if os.path.isdir(IR_LIB_DIR):
                for fn in sorted(os.listdir(IR_LIB_DIR)):
                    fp = os.path.join(IR_LIB_DIR, fn)
                    if os.path.isfile(fp) and not fn.startswith(".") and fn.lower().endswith((".wav", ".ir")):
                        zf.write(fp, f"library/ir-library/{fn}")
                        counts["phoneIrLib"] += 1
            if os.path.isdir(SNAPTONE_LIB_DIR):
                for fn in sorted(os.listdir(SNAPTONE_LIB_DIR)):
                    fp = os.path.join(SNAPTONE_LIB_DIR, fn)
                    if os.path.isfile(fp) and not fn.startswith(".") and fn.lower().endswith((".clo", ".snt", ".snaptone")):
                        zf.write(fp, f"library/snaptone-library/{fn}")
                        counts["phoneSnaptoneLib"] += 1
            if os.path.isfile(gl_path):
                zf.write(gl_path, "globals.json")
                counts["globals"] = True
            # Include unified Saved Presets (Offline + Cloud + local edits + Tags) & Android offline-presets.json
            try:
                sp_entries, sp_counts = SAVED_PRESETS.export_for_rig_zip(catalog=self.catalog)
                for arcname, raw_bytes in sp_entries:
                    zf.writestr(arcname, raw_bytes)
                counts["savedPresets"] = sp_counts.get("savedPresets", 0)
                counts["slotTags"] = sp_counts.get("slotTags", 0)
            except Exception:
                pass
            fw_tag, fw_mode = self.current_firmware_tag()
            manifest = {
                "format": "live-studio-rig-v1",
                "exportedAt": datetime.datetime.now(datetime.timezone.utc).isoformat(),
                "firmwareTag": fw_tag,
                "firmwareMode": fw_mode,
                "counts": counts,
                "names": meta.get("names") or {},
                "scenes": meta.get("scenes") or [],
                "nams": meta.get("nams") or {},
                "irSlots": meta.get("irSlots") or {},
                "snaptoneSlots": meta.get("snaptoneSlots") or {},
                "hwIrNames": meta.get("hwIrNames") or {},
                "hwSnaptoneNames": meta.get("hwSnaptoneNames") or {},
                "globalsSavedAt": meta.get("globalsSavedAt"),
            }
            zf.writestr("rig-manifest.json", json.dumps(manifest, indent=2, ensure_ascii=False))
        ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        return f"GP200_Rig_Completo_{fw_tag}_{ts}.zip", buf.getvalue()

    def import_rig_vault_zip(self, raw_zip_bytes: bytes) -> dict:
        import io
        import zipfile

        p_dir, s_dir, n_dir = self._vault_dirs()
        ir_s_dir, st_s_dir, gl_path = self._vault_slot_dirs()
        imported = {"presets": 0, "scenes": 0, "nams": 0, "irSlots": 0, "snaptoneSlots": 0, "globals": False}
        meta = self._vault_load_meta()
        with zipfile.ZipFile(io.BytesIO(raw_zip_bytes), "r") as zf:
            names_in_zip = set(zf.namelist())
            manifest = {}
            if "rig-manifest.json" in names_in_zip:
                try:
                    manifest = json.loads(zf.read("rig-manifest.json").decode("utf-8"))
                except Exception:
                    manifest = {}
            for member in zf.namelist():
                if member.endswith("/") or ".." in member:
                    continue
                base = os.path.basename(member)
                if member.startswith("presets/") and base.endswith(".prst") and len(base) >= 8 and base[:3].isdigit():
                    s = int(base[:3])
                    if 0 <= s <= 255:
                        raw = zf.read(member)
                        with open(os.path.join(p_dir, f"{s:03d}.prst"), "wb") as f:
                            f.write(raw)
                        try:
                            nm = (manifest.get("names") or {}).get(str(s)) or PresetDocument(raw).name
                        except Exception:
                            nm = f"Preset {s + 1:03d}"
                        meta.setdefault("names", {})[str(s)] = nm
                        try:
                            SAVED_PRESETS.record_gp200_slot_hash(s, raw, sync_into_saved=True, name=nm)
                        except Exception:
                            pass
                        imported["presets"] += 1
                elif member.startswith("scenes/") and base.endswith(".gpscene") and len(base) >= 11 and base[:3].isdigit():
                    s = int(base[:3])
                    if 0 <= s <= 255:
                        with open(os.path.join(s_dir, f"{s:03d}.gpscene"), "wb") as f:
                            f.write(zf.read(member))
                        sc_set = set(int(x) for x in (meta.get("scenes") or []))
                        sc_set.add(s)
                        meta["scenes"] = sorted(sc_set)
                        imported["scenes"] += 1
                elif member.startswith("nams/") and base.endswith((".bin", ".nam")) and len(base) >= 6 and base[:2].isdigit():
                    s = int(base[:2])
                    if 0 <= s < 32:
                        raw = zf.read(member)
                        nm = (manifest.get("nams") or {}).get(str(s)) or f"NAM {s + 1:02d}"
                        if base.endswith(".bin") and len(raw) == NAM_RECORD_SIZE and raw[:4] == b"NAM1":
                            with open(os.path.join(n_dir, f"{s:02d}.bin"), "wb") as f:
                                f.write(raw)
                            nm = (manifest.get("nams") or {}).get(str(s)) or bytes(raw[16:48]).split(b"\x00", 1)[0].decode("ascii", errors="ignore").strip() or nm
                            meta.setdefault("nams", {})[str(s)] = nm
                            imported["nams"] += 1
                        elif base.endswith(".nam") and raw:
                            try:
                                parsed_nam = self.catalog.parse_nam_a2_lite(raw)
                                rec = self.catalog.build_nam_record(parsed_nam, nm)
                                with open(os.path.join(n_dir, f"{s:02d}.bin"), "wb") as f:
                                    f.write(rec)
                            except Exception:
                                with open(os.path.join(n_dir, f"{s:02d}.nam"), "wb") as f:
                                    f.write(raw)
                            meta.setdefault("nams", {})[str(s)] = nm
                            imported["nams"] += 1
                elif member.startswith("library/nam-library/") and base and not base.startswith("."):
                    from .paths import NAM_LIB_DIR
                    os.makedirs(NAM_LIB_DIR, exist_ok=True)
                    with open(os.path.join(NAM_LIB_DIR, base), "wb") as f:
                        f.write(zf.read(member))
                elif member.startswith("library/ir-library/") and base and not base.startswith("."):
                    from .paths import IR_LIB_DIR
                    os.makedirs(IR_LIB_DIR, exist_ok=True)
                    with open(os.path.join(IR_LIB_DIR, base), "wb") as f:
                        f.write(zf.read(member))
                elif member.startswith("library/snaptone-library/") and base and not base.startswith("."):
                    from .paths import SNAPTONE_LIB_DIR
                    os.makedirs(SNAPTONE_LIB_DIR, exist_ok=True)
                    with open(os.path.join(SNAPTONE_LIB_DIR, base), "wb") as f:
                        f.write(zf.read(member))
                elif member.startswith("ir-slots/") and base.endswith(".wav") and len(base) >= 6 and base[:2].isdigit():
                    s = int(base[:2])
                    if 0 <= s < 20:
                        raw = zf.read(member)
                        m_entry = (manifest.get("irSlots") or {}).get(str(s)) or {}
                        nm = m_entry.get("name") or f"IR {s + 1:02d}"
                        try:
                            parsed = ir_mod.parse_wav_for_gp200(raw, s, nm)
                            csum = parsed["checksum"]
                            nm = parsed["name"]
                        except Exception:
                            csum = int(m_entry.get("checksum", 0))
                        with open(os.path.join(ir_s_dir, f"{s:02d}.wav"), "wb") as f:
                            f.write(raw)
                        meta.setdefault("irSlots", {})[str(s)] = {
                            "slot": s,
                            "name": nm,
                            "filename": m_entry.get("filename") or f"IR_{s + 1:02d}.wav",
                            "checksum": csum,
                            "size": len(raw),
                            "source": "rig-import",
                            "updatedAt": datetime.datetime.now(datetime.timezone.utc).isoformat(),
                        }
                        imported["irSlots"] += 1
                elif member.startswith("snaptone-slots/") and base.endswith(".clo") and len(base) >= 6 and base[:2].isdigit():
                    s = int(base[:2])
                    if 0 <= s < 10:
                        raw = zf.read(member)
                        blob = raw[:0x1288] if len(raw) >= 0x1288 else raw
                        self._validate_snaptone_blob(blob)
                        m_entry = (manifest.get("snaptoneSlots") or {}).get(str(s)) or {}
                        nm = m_entry.get("name") or f"SnapTone {s + 1:02d}"
                        with open(os.path.join(st_s_dir, f"{s:02d}.clo"), "wb") as f:
                            f.write(blob)
                        meta.setdefault("snaptoneSlots", {})[str(s)] = {
                            "slot": s,
                            "block": "AMP" if s < 5 else "DST",
                            "name": nm,
                            "filename": m_entry.get("filename") or f"SnapTone_{s + 1:02d}.clo",
                            "size": len(blob),
                            "source": "rig-import",
                            "updatedAt": datetime.datetime.now(datetime.timezone.utc).isoformat(),
                        }
                        imported["snaptoneSlots"] += 1
                elif member == "globals.json":
                    g_raw = zf.read(member)
                    g_obj = json.loads(g_raw.decode("utf-8"))
                    with open(gl_path, "wb") as f:
                        f.write(g_raw)
                    meta["globalsSavedAt"] = g_obj.get("savedAt") or datetime.datetime.now(datetime.timezone.utc).isoformat()
                    if g_obj.get("firmwareTag"):
                        meta["firmwareTag"] = str(g_obj.get("firmwareTag")).strip().upper()
                    if g_obj.get("firmwareMode"):
                        meta["firmwareMode"] = str(g_obj.get("firmwareMode")).strip()
                    imported["globals"] = True
            try:
                sp_imp = SAVED_PRESETS.import_from_rig_zip(zf, device=self)
                imported["savedPresets"] = sp_imp.get("savedPresets", 0)
                imported["slotTags"] = sp_imp.get("slotTags", 0)
            except Exception:
                pass
        if manifest.get("firmwareTag"):
            meta["firmwareTag"] = str(manifest.get("firmwareTag")).strip().upper()
        if manifest.get("firmwareMode"):
            meta["firmwareMode"] = str(manifest.get("firmwareMode")).strip()
        meta["syncedAt"] = datetime.datetime.now(datetime.timezone.utc).isoformat()
        self._vault_save_meta(meta)
        return {"ok": True, "imported": imported, "vault": self.get_vault_status()}

    def has_local_rig_data(self) -> bool:
        """Return True if local Vault, Saved Presets, or local NAM/IR/SnapTone libraries contain any user data."""
        vs = self.get_vault_status()
        if (
            vs.get("presetCount", 0) > 0
            or vs.get("scenesCount", 0) > 0
            or vs.get("namCount", 0) > 0
            or vs.get("irSlotCount", 0) > 0
            or vs.get("snaptoneSlotCount", 0) > 0
            or vs.get("hasGlobals")
            or vs.get("namLibCount", 0) > 0
            or vs.get("irCount", 0) > 0
            or vs.get("snaptoneCount", 0) > 0
        ):
            return True
        try:
            sp = SAVED_PRESETS.list_saved_presets(None)
            if len(sp.get("presets") or []) > 0:
                return True
        except Exception:
            pass
        return os.path.isfile(os.path.join(VAULT_DIR, "local_rig_backup.zip"))

    def _auto_match_vault_ir_snaptone_slots(self, meta: dict) -> None:
        """Auto-recognize hardware IR (01..20) & SnapTone (01..10) slots from local libraries by checksum or name."""
        ir_s_dir, st_s_dir, _ = self._vault_slot_dirs()
        hw_irs = meta.get("hwIrNames") or {}
        if hw_irs and os.path.isdir(IR_LIB_DIR):
            lib_irs: list[tuple[str, bytes, int, str]] = []
            for fn in sorted(os.listdir(IR_LIB_DIR)):
                if not fn.lower().endswith((".wav", ".ir")):
                    continue
                fp = os.path.join(IR_LIB_DIR, fn)
                if not os.path.isfile(fp):
                    continue
                try:
                    with open(fp, "rb") as f:
                        raw = f.read()
                    stem = os.path.splitext(fn)[0].strip().lower()
                    csum = 0
                    try:
                        parsed = ir_mod.parse_wav_for_gp200(raw, 0, stem)
                        csum = int(parsed.get("checksum", 0))
                    except Exception:
                        pass
                    lib_irs.append((fn, raw, csum, stem))
                except Exception:
                    continue
            for sk, hw in hw_irs.items():
                if not isinstance(hw, dict) or not hw.get("used"):
                    continue
                try:
                    s = int(sk)
                except ValueError:
                    continue
                if not (0 <= s < 20):
                    continue
                dst = os.path.join(ir_s_dir, f"{s:02d}.wav")
                if os.path.isfile(dst):
                    continue
                hw_csum = int(hw.get("checksum") or 0)
                hw_nm = str(hw.get("name") or "").strip().lower()
                match = None
                if hw_csum:
                    match = next((x for x in lib_irs if x[2] and x[2] == hw_csum), None)
                if not match and hw_nm:
                    match = next((x for x in lib_irs if x[3] == hw_nm or hw_nm in x[3] or x[3] in hw_nm), None)
                if match:
                    fn, raw, csum, _ = match
                    with open(dst, "wb") as wf:
                        wf.write(raw)
                    meta.setdefault("irSlots", {})[str(s)] = {
                        "slot": s,
                        "name": hw.get("name") or os.path.splitext(fn)[0],
                        "filename": fn,
                        "checksum": csum or hw_csum,
                        "size": len(raw),
                        "source": "auto-match",
                        "updatedAt": datetime.datetime.now(datetime.timezone.utc).isoformat(),
                    }

        hw_sts = meta.get("hwSnaptoneNames") or {}
        if hw_sts and os.path.isdir(SNAPTONE_LIB_DIR):
            lib_sts: list[tuple[str, bytes, str]] = []
            for fn in sorted(os.listdir(SNAPTONE_LIB_DIR)):
                if not fn.lower().endswith((".clo", ".snt", ".snaptone")):
                    continue
                fp = os.path.join(SNAPTONE_LIB_DIR, fn)
                if not os.path.isfile(fp):
                    continue
                try:
                    with open(fp, "rb") as f:
                        raw = f.read()
                    lib_sts.append((fn, raw, os.path.splitext(fn)[0].strip().lower()))
                except Exception:
                    continue
            for sk, hw in hw_sts.items():
                if not isinstance(hw, dict) or not hw.get("used"):
                    continue
                try:
                    s = int(sk)
                except ValueError:
                    continue
                if not (0 <= s < 10):
                    continue
                dst = os.path.join(st_s_dir, f"{s:02d}.clo")
                if os.path.isfile(dst):
                    continue
                hw_nm = str(hw.get("name") or "").strip().lower()
                if not hw_nm:
                    continue
                match = next((x for x in lib_sts if x[2] == hw_nm or hw_nm in x[2] or x[2] in hw_nm), None)
                if match:
                    fn, raw, _ = match
                    blob = raw[:0x1288] if len(raw) >= 0x1288 else raw
                    with open(dst, "wb") as wf:
                        wf.write(blob)
                    meta.setdefault("snaptoneSlots", {})[str(s)] = {
                        "slot": s,
                        "block": "AMP" if s < 5 else "DST",
                        "name": hw.get("name") or os.path.splitext(fn)[0],
                        "filename": fn,
                        "size": len(blob),
                        "source": "auto-match",
                        "updatedAt": datetime.datetime.now(datetime.timezone.utc).isoformat(),
                    }

    def smart_merge_cloud_rig_zip(self, raw_zip_bytes: bytes) -> dict:
        """Merge Cloud backup with existing local data using Cloud-priority SHA-256 deduplication.

        Rules:
        - Cloud items are ALWAYS authoritative.
        - Local files whose SHA-256 (or canonical preset paramHash) already exist in Cloud are deduplicated
          (duplicate local copies with different filenames are removed so Cloud stays canonical).
        - Local items NOT present in Cloud are preserved (renamed safely on filename collision) and counted in `added`
          so the caller can re-upload a clean merged backup to Google Drive.
        """
        import hashlib
        import io
        import zipfile
        from .paths import NAM_LIB_DIR, IR_LIB_DIR, SNAPTONE_LIB_DIR, SAVED_PRESETS_DIR

        def _sha(b: bytes) -> str:
            return hashlib.sha256(b).hexdigest()

        def _unique_local_path(folder: str, fn: str) -> str:
            stem, ext = os.path.splitext(fn)
            idx = 1
            while True:
                cand = f"{stem}_local{'' if idx == 1 else f'_{idx}'}{ext}"
                if not os.path.exists(os.path.join(folder, cand)):
                    return cand
                idx += 1

        p_dir, s_dir, n_dir = self._vault_dirs()
        ir_s_dir, st_s_dir, gl_path = self._vault_slot_dirs()

        cloud_nam_hashes: set[str] = set()
        cloud_nam_names: dict[str, str] = {}
        cloud_ir_hashes: set[str] = set()
        cloud_ir_names: dict[str, str] = {}
        cloud_st_hashes: set[str] = set()
        cloud_st_names: dict[str, str] = {}
        cloud_saved_hashes: set[str] = set()
        cloud_saved_phashes: set[str] = set()
        cloud_saved_names: dict[str, str] = {}
        cloud_preset_slots: set[int] = set()
        cloud_scene_slots: set[int] = set()
        cloud_nam_slots: set[int] = set()
        cloud_ir_slots: set[int] = set()
        cloud_st_slots: set[int] = set()
        cloud_has_globals = False

        with zipfile.ZipFile(io.BytesIO(raw_zip_bytes), "r") as zf:
            for member in zf.namelist():
                if member.endswith("/") or ".." in member:
                    continue
                base = os.path.basename(member)
                if not base or base.startswith("."):
                    continue
                if member.startswith("library/nam-library/"):
                    h = _sha(zf.read(member))
                    cloud_nam_hashes.add(h)
                    cloud_nam_names[base] = h
                elif member.startswith("library/ir-library/"):
                    h = _sha(zf.read(member))
                    cloud_ir_hashes.add(h)
                    cloud_ir_names[base] = h
                elif member.startswith("library/snaptone-library/"):
                    h = _sha(zf.read(member))
                    cloud_st_hashes.add(h)
                    cloud_st_names[base] = h
                elif member.startswith("saved-presets/") and base.lower().endswith(".prst"):
                    raw = zf.read(member)
                    h = _sha(raw)
                    cloud_saved_hashes.add(h)
                    cloud_saved_names[SAVED_PRESETS.sanitize_filename(base)] = h
                    try:
                        cloud_saved_phashes.add(SAVED_PRESETS.compute_prst_param_hash(raw))
                    except Exception:
                        pass
                elif member.startswith("presets/") and base.endswith(".prst") and len(base) >= 8 and base[:3].isdigit():
                    s = int(base[:3])
                    if 0 <= s <= 255:
                        cloud_preset_slots.add(s)
                        try:
                            raw = zf.read(member)
                            cloud_saved_hashes.add(_sha(raw))
                            cloud_saved_phashes.add(SAVED_PRESETS.compute_prst_param_hash(raw))
                        except Exception:
                            pass
                elif member.startswith("scenes/") and base.endswith(".gpscene") and len(base) >= 11 and base[:3].isdigit():
                    cloud_scene_slots.add(int(base[:3]))
                elif member.startswith("nams/") and base.endswith((".bin", ".nam")) and len(base) >= 6 and base[:2].isdigit():
                    cloud_nam_slots.add(int(base[:2]))
                elif member.startswith("ir-slots/") and base.endswith(".wav") and len(base) >= 6 and base[:2].isdigit():
                    cloud_ir_slots.add(int(base[:2]))
                elif member.startswith("snaptone-slots/") and base.endswith(".clo") and len(base) >= 6 and base[:2].isdigit():
                    cloud_st_slots.add(int(base[:2]))
                elif member == "globals.json":
                    cloud_has_globals = True

        deduped = 0
        added = 0

        # 1. Deduplicate & preserve unique local library files (NAM, IR, SnapTone)
        def _merge_lib_dir(folder: str, exts: tuple[str, ...], c_hashes: set[str], c_names: dict[str, str]) -> None:
            nonlocal deduped, added
            if not os.path.isdir(folder):
                return
            for fn in sorted(os.listdir(folder)):
                if fn.startswith(".") or not fn.lower().endswith(exts):
                    continue
                fp = os.path.join(folder, fn)
                if not os.path.isfile(fp):
                    continue
                try:
                    with open(fp, "rb") as rf:
                        lh = _sha(rf.read())
                except Exception:
                    continue
                if lh in c_hashes:
                    # Already present in Cloud: Cloud is authoritative. Remove duplicate copy if filename differs!
                    deduped += 1
                    if fn not in c_names or c_names.get(fn) != lh:
                        try:
                            os.unlink(fp)
                        except OSError:
                            pass
                else:
                    # Unique local file not in Cloud -> keep & schedule upload
                    added += 1
                    if fn in c_names and c_names[fn] != lh:
                        new_fn = _unique_local_path(folder, fn)
                        try:
                            os.rename(fp, os.path.join(folder, new_fn))
                        except OSError:
                            pass

        _merge_lib_dir(NAM_LIB_DIR, (".nam", ".clo", ".bin", ".json"), cloud_nam_hashes, cloud_nam_names)
        _merge_lib_dir(IR_LIB_DIR, (".wav", ".ir"), cloud_ir_hashes, cloud_ir_names)
        _merge_lib_dir(SNAPTONE_LIB_DIR, (".clo", ".snt", ".snaptone"), cloud_st_hashes, cloud_st_names)

        # 2. Deduplicate & preserve unique local Saved Presets (.prst)
        SAVED_PRESETS.ensure_migrated()
        with SAVED_PRESETS._LOCK:
            sp_idx = SAVED_PRESETS._load_index()
            files_map = sp_idx.get("files") or {}
            idx_changed = False
            if os.path.isdir(SAVED_PRESETS_DIR):
                for fn in sorted(os.listdir(SAVED_PRESETS_DIR)):
                    if not fn.lower().endswith(".prst"):
                        continue
                    fp = os.path.join(SAVED_PRESETS_DIR, fn)
                    if not os.path.isfile(fp):
                        continue
                    rec = files_map.get(fn) or {}
                    # GP-200 slot mirrors are governed by vault slot precedence below
                    if rec.get("origin") == "gp200" and rec.get("sourceSlot") is not None:
                        slot_num = int(rec["sourceSlot"])
                        if slot_num in cloud_preset_slots:
                            continue
                    try:
                        with open(fp, "rb") as rf:
                            raw = rf.read()
                        lh = _sha(raw)
                        ph = SAVED_PRESETS.compute_prst_param_hash(raw)
                    except Exception:
                        continue
                    is_dup = (lh in cloud_saved_hashes) or (ph in cloud_saved_phashes)
                    if is_dup:
                        deduped += 1
                        if fn not in cloud_saved_names or cloud_saved_names.get(fn) != lh:
                            try:
                                os.unlink(fp)
                            except OSError:
                                pass
                            if fn in files_map:
                                del files_map[fn]
                                idx_changed = True
                    else:
                        added += 1
                        if fn in cloud_saved_names and cloud_saved_names[fn] != lh:
                            new_fn = _unique_local_path(SAVED_PRESETS_DIR, fn)
                            try:
                                os.rename(fp, os.path.join(SAVED_PRESETS_DIR, new_fn))
                                if fn in files_map:
                                    files_map[new_fn] = files_map.pop(fn)
                                    idx_changed = True
                            except OSError:
                                pass
            if idx_changed:
                SAVED_PRESETS._save_index(sp_idx)

        # 3. Count any local-only Vault slots not present in Cloud (preserved automatically by import_rig_vault_zip!)
        for fn in os.listdir(p_dir):
            if fn.endswith(".prst") and len(fn) >= 8 and fn[:3].isdigit() and int(fn[:3]) not in cloud_preset_slots:
                added += 1
        for fn in os.listdir(s_dir):
            if fn.endswith(".gpscene") and len(fn) >= 11 and fn[:3].isdigit() and int(fn[:3]) not in cloud_scene_slots:
                added += 1
        for fn in os.listdir(n_dir):
            if fn.endswith((".bin", ".nam")) and len(fn) >= 6 and fn[:2].isdigit() and int(fn[:2]) not in cloud_nam_slots:
                added += 1
        for fn in os.listdir(ir_s_dir):
            if fn.endswith(".wav") and len(fn) >= 6 and fn[:2].isdigit() and int(fn[:2]) not in cloud_ir_slots:
                added += 1
        for fn in os.listdir(st_s_dir):
            if fn.endswith(".clo") and len(fn) >= 6 and fn[:2].isdigit() and int(fn[:2]) not in cloud_st_slots:
                added += 1
        if os.path.isfile(gl_path) and not cloud_has_globals:
            added += 1

        # 4. Authoritatively import Cloud ZIP (Cloud overwrites matching slots/files; unique local items remain intact)
        imp = self.import_rig_vault_zip(raw_zip_bytes)
        return {
            "ok": True,
            "deduped": deduped,
            "added": added,
            "imported": imp.get("imported") or {},
            "vault": imp.get("vault"),
        }

    def get_rig_restore_status(self) -> dict:
        with self._rig_restore_lock:
            return dict(self._rig_restore_state)

    def cancel_rig_restore(self) -> dict:
        self._rig_restore_cancel.set()
        return self.get_rig_restore_status()

    def start_rig_restore(
        self,
        restore_globals: bool = True,
        restore_irs: bool = True,
        restore_snaptones: bool = True,
        restore_nams: bool = True,
        restore_presets: bool = True,
        restore_scenes: bool = True,
    ) -> dict:
        if not self.connected or self.offline_mode:
            raise RuntimeError("Conectá tu GP-200 por USB para restaurar el Rig.")
        with self._rig_restore_lock:
            if self._rig_restore_state.get("running"):
                return dict(self._rig_restore_state)
            self._rig_restore_cancel.clear()
            self._rig_restore_state = {
                "running": True,
                "done": False,
                "cancelled": False,
                "pct": 0,
                "stage": "Preparando restauración del Rig...",
                "detail": "",
                "errors": [],
                "restored": {"globals": False, "irs": 0, "snaptones": 0, "nams": 0, "presets": 0, "scenes": 0},
            }

        def _worker():
            p_dir, s_dir, n_dir = self._vault_dirs()
            ir_s_dir, st_s_dir, gl_path = self._vault_slot_dirs()
            meta = self._vault_load_meta()
            tasks: list[tuple[str, int]] = []
            if restore_globals and os.path.isfile(gl_path):
                tasks.append(("globals", 0))
            if restore_irs:
                for s in range(20):
                    if os.path.isfile(os.path.join(ir_s_dir, f"{s:02d}.wav")):
                        tasks.append(("ir", s))
            if restore_snaptones:
                for s in range(10):
                    if os.path.isfile(os.path.join(st_s_dir, f"{s:02d}.clo")):
                        tasks.append(("snaptone", s))
            if restore_nams and self.supports(512) and self.supports(1024):
                for s in range(32):
                    if os.path.isfile(os.path.join(n_dir, f"{s:02d}.bin")):
                        tasks.append(("nam", s))
            if restore_presets:
                for s in range(256):
                    if os.path.isfile(os.path.join(p_dir, f"{s:03d}.prst")):
                        tasks.append(("preset", s))

            total = max(1, len(tasks))
            done_n = 0
            errs: list[str] = []
            restored = {"globals": False, "irs": 0, "snaptones": 0, "nams": 0, "presets": 0, "scenes": 0}
            orig_slot = int(self.last_preset.index) if self.last_preset is not None else None
            try:
                for kind, slot in tasks:
                    if self._rig_restore_cancel.is_set():
                        with self._rig_restore_lock:
                            self._rig_restore_state.update({"running": False, "done": True, "cancelled": True, "stage": "Restauración cancelada"})
                        return
                    try:
                        if kind == "globals":
                            with self._rig_restore_lock:
                                self._rig_restore_state.update({"stage": "Restaurando Ajustes Globales, EQ y Footswitches...", "detail": "globals.json"})
                            self.vault_restore_globals()
                            restored["globals"] = True
                        elif kind == "ir":
                            nm = ((meta.get("irSlots") or {}).get(str(slot)) or {}).get("name") or f"IR {slot + 1:02d}"
                            with self._rig_restore_lock:
                                self._rig_restore_state.update({"stage": f"Subiendo User IR {slot + 1:02d}/20...", "detail": nm})
                            self.vault_restore_ir_slot(slot)
                            restored["irs"] += 1
                        elif kind == "snaptone":
                            nm = ((meta.get("snaptoneSlots") or {}).get(str(slot)) or {}).get("name") or f"SnapTone {slot + 1:02d}"
                            with self._rig_restore_lock:
                                self._rig_restore_state.update({"stage": f"Subiendo SnapTone {slot + 1:02d}/10...", "detail": nm})
                            self.vault_restore_snaptone_slot(slot)
                            restored["snaptones"] += 1
                        elif kind == "nam":
                            nm = (meta.get("nams") or {}).get(str(slot)) or f"NAM {slot + 1:02d}"
                            with self._rig_restore_lock:
                                self._rig_restore_state.update({"stage": f"Subiendo NAM {slot + 1:02d}/32...", "detail": nm})
                            self.vault_restore_nam_slot(slot)
                            restored["nams"] += 1
                        elif kind == "preset":
                            pos = slot_label(slot)
                            nm = (meta.get("names") or {}).get(str(slot)) or pos
                            with self._rig_restore_lock:
                                self._rig_restore_state.update({"stage": f"Restaurando presets ({pos})...", "detail": f"{pos} · {nm}"})
                            with open(os.path.join(p_dir, f"{slot:03d}.prst"), "rb") as pf:
                                doc = PresetDocument(pf.read())
                            snap_bytes = None
                            sc_fp = os.path.join(s_dir, f"{slot:03d}.gpscene")
                            if restore_scenes and os.path.isfile(sc_fp):
                                try:
                                    with open(sc_fp, "rb") as sf:
                                        bundle = json.loads(sf.read().decode("utf-8"))
                                    b64 = bundle.get("sceneSnapshotBase64")
                                    if b64:
                                        snap_bytes = base64.b64decode(b64)
                                except Exception:
                                    snap_bytes = None
                            with self.midi.lock:
                                sc_ok = self._write_slot_package_locked(
                                    slot,
                                    {"doc": doc, "sceneSnap": snap_bytes},
                                    include_scenes=bool(restore_scenes and snap_bytes is not None),
                                )
                                if sc_ok:
                                    restored["scenes"] += 1
                            restored["presets"] += 1
                            time.sleep(0.025)
                    except Exception as ex:
                        errs.append(f"{kind}#{slot}: {ex}")
                    done_n += 1
                    with self._rig_restore_lock:
                        self._rig_restore_state.update({
                            "pct": int(round((done_n / total) * 100)),
                            "restored": dict(restored),
                            "errors": list(errs[-12:]),
                        })
                if orig_slot is not None and restore_presets:
                    try:
                        with self.midi.lock:
                            self.midi.write_records([(0x1008, struct.pack("<HH", 0, orig_slot))])
                            self._wait_idle(timeout=2.0)
                    except Exception:
                        pass
                with self._rig_restore_lock:
                    self._rig_restore_state.update({
                        "running": False,
                        "done": True,
                        "pct": 100,
                        "stage": "✓ Restauración del Rig completada",
                        "detail": f"Presets: {restored['presets']} · IRs: {restored['irs']} · SnapTones: {restored['snaptones']} · NAMs: {restored['nams']}",
                        "restored": dict(restored),
                        "errors": list(errs[-12:]),
                    })
            except Exception as ex:
                with self._rig_restore_lock:
                    self._rig_restore_state.update({"running": False, "done": True, "error": str(ex), "stage": f"Error: {ex}"})

        threading.Thread(target=_worker, daemon=True, name="gp200-rig-restore").start()
        return self.get_rig_restore_status()

    @classmethod
    def _vault_meta_path(cls) -> str:
        return os.path.join(VAULT_DIR, "vault-meta.json")

    @classmethod
    def _vault_load_meta(cls) -> dict:
        fp = cls._vault_meta_path()
        try:
            if os.path.isfile(fp):
                with open(fp, "r", encoding="utf-8") as f:
                    d = json.load(f)
                if isinstance(d, dict):
                    return d
        except Exception:
            pass
        return {"names": {}, "scenes": [], "nams": {}, "syncedAt": None}

    _vault_lock = threading.Lock()

    @classmethod
    def _vault_save_meta(cls, meta: dict) -> None:
        with cls._vault_lock:
            cls._vault_dirs()
            fp = cls._vault_meta_path()
            tmp = f"{fp}.{os.getpid()}.{threading.get_ident()}.tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(meta, f, indent=2, ensure_ascii=False)
            atomic_replace(tmp, fp)

    def _vault_save_preset_bytes(self, slot: int, name: str, prst_bytes: bytes, scene_bytes: bytes | None = None) -> None:
        try:
            s = int(slot)
            if not (0 <= s <= 255):
                return
            p_dir, s_dir, _ = self._vault_dirs()
            with open(os.path.join(p_dir, f"{s:03d}.prst"), "wb") as f:
                f.write(prst_bytes)
            meta = self._vault_load_meta()
            meta.setdefault("names", {})[str(s)] = str(name or f"Preset {s + 1:03d}").strip()
            sc_set = set(int(x) for x in (meta.get("scenes") or []))
            if scene_bytes:
                with open(os.path.join(s_dir, f"{s:03d}.gpscene"), "wb") as sf:
                    sf.write(scene_bytes)
                sc_set.add(s)
            meta["scenes"] = sorted(sc_set)
            meta["syncedAt"] = datetime.datetime.now(datetime.timezone.utc).isoformat()
            self._vault_save_meta(meta)
            try:
                SAVED_PRESETS.record_gp200_slot_hash(s, prst_bytes, sync_into_saved=True, name=str(name or ""))
            except Exception:
                pass
        except Exception:
            pass

    def _vault_save_nam_bytes(self, slot: int, name: str, raw_bin: bytes) -> None:
        try:
            s = int(slot)
            if not (0 <= s < 32):
                return
            _, _, n_dir = self._vault_dirs()
            with open(os.path.join(n_dir, f"{s:02d}.bin"), "wb") as f:
                f.write(raw_bin)
            meta = self._vault_load_meta()
            meta.setdefault("nams", {})[str(s)] = str(name or f"NAM {s + 1:02d}").strip()
            meta["syncedAt"] = datetime.datetime.now(datetime.timezone.utc).isoformat()
            self._vault_save_meta(meta)
        except Exception:
            pass

    def get_vault_status(self) -> dict:
        p_dir, s_dir, n_dir = self._vault_dirs()
        meta = self._vault_load_meta()
        names = dict(meta.get("names") or {})
        presets_list = []
        for fn in sorted(os.listdir(p_dir)):
            if not fn.endswith(".prst") or len(fn) < 8:
                continue
            try:
                s = int(fn[:3])
            except ValueError:
                continue
            if 0 <= s <= 255:
                has_sc = os.path.isfile(os.path.join(s_dir, f"{s:03d}.gpscene"))
                presets_list.append({
                    "slot": s,
                    "position": slot_label(s),
                    "name": names.get(str(s)) or f"Preset {s + 1:03d}",
                    "hasScene": has_sc,
                })
        nams_list = []
        nam_names = dict(meta.get("nams") or {})
        for fn in sorted(os.listdir(n_dir)):
            if not fn.endswith(".bin") or len(fn) < 6:
                continue
            try:
                s = int(fn[:2])
            except ValueError:
                continue
            if 0 <= s < 32:
                nams_list.append({"slot": s, "name": nam_names.get(str(s)) or f"NAM {s + 1:02d}"})
        ir_s_dir, st_s_dir, gl_path = self._vault_slot_dirs()
        ir_map = dict(meta.get("irSlots") or {})
        st_map = dict(meta.get("snaptoneSlots") or {})
        hw_ir_map = dict(meta.get("hwIrNames") or {})
        hw_st_map = dict(meta.get("hwSnaptoneNames") or {})
        # Overlay live hardware cache when available
        for hw in self.user_ir_cache:
            idx = int(hw.get("index", hw.get("slot", -1)))
            if 0 <= idx < 20:
                hw_ir_map[str(idx)] = {
                    "name": hw.get("name") or "",
                    "used": hw.get("state") == 0 and bool(hw.get("name")),
                    "checksum": int(hw.get("checksum", 0)),
                }
        ir_slots = []
        for s in range(20):
            v_entry = ir_map.get(str(s)) or {}
            archived = os.path.isfile(os.path.join(ir_s_dir, f"{s:02d}.wav"))
            hw = hw_ir_map.get(str(s)) or {}
            v_sum = int(v_entry.get("checksum", 0)) if archived else 0
            hw_sum = int(hw.get("checksum", 0))
            ir_slots.append({
                "slot": s,
                "label": f"IR {s + 1:02d}",
                "archived": archived,
                "name": v_entry.get("name") or "" if archived else "",
                "filename": v_entry.get("filename") or "" if archived else "",
                "checksum": v_sum,
                "size": int(v_entry.get("size", 0)) if archived else 0,
                "updatedAt": v_entry.get("updatedAt") if archived else None,
                "hwUsed": bool(hw.get("used")),
                "hwName": hw.get("name") or "",
                "hwChecksum": hw_sum,
                "verified": bool(archived and v_sum and hw_sum and v_sum == hw_sum),
            })
        snaptone_slots = []
        for s in range(10):
            v_entry = st_map.get(str(s)) or {}
            archived = os.path.isfile(os.path.join(st_s_dir, f"{s:02d}.clo"))
            hw = hw_st_map.get(str(s)) or {}
            blk = "AMP" if s < 5 else "DST"
            snaptone_slots.append({
                "slot": s,
                "block": blk,
                "label": f"{blk} {(s % 5) + 1}",
                "archived": archived,
                "name": v_entry.get("name") or "" if archived else "",
                "filename": v_entry.get("filename") or "" if archived else "",
                "size": int(v_entry.get("size", 0)) if archived else 0,
                "updatedAt": v_entry.get("updatedAt") if archived else None,
                "hwUsed": bool(hw.get("used")),
                "hwName": hw.get("name") or "",
            })
        hw_nam_by_idx = {int(x.get("index", -1)): x for x in self.nam_slots_cache}
        nam_slots_full = []
        for s in range(32):
            archived = os.path.isfile(os.path.join(n_dir, f"{s:02d}.bin"))
            hw = hw_nam_by_idx.get(s) or {}
            nam_slots_full.append({
                "slot": s,
                "label": f"NAM {s + 1:02d}",
                "archived": archived,
                "name": nam_names.get(str(s)) or (f"NAM {s + 1:02d}" if archived else ""),
                "hwUsed": bool(hw.get("used")),
                "hwName": hw.get("name") or "",
            })
        has_globals = os.path.isfile(gl_path)
        ir_count = len([f for f in os.listdir(IR_LIB_DIR) if f.lower().endswith((".wav", ".ir"))]) if os.path.isdir(IR_LIB_DIR) else 0
        nam_lib_count = len([f for f in os.listdir(NAM_LIB_DIR) if f.lower().endswith((".nam", ".json", ".bin"))]) if os.path.isdir(NAM_LIB_DIR) else 0
        st_count = len([f for f in os.listdir(SNAPTONE_LIB_DIR) if f.lower().endswith((".clo", ".snt", ".snaptone"))]) if os.path.isdir(SNAPTONE_LIB_DIR) else 0
        return {
            "ok": True,
            "syncedAt": meta.get("syncedAt"),
            "presetCount": len(presets_list),
            "scenesCount": sum(1 for p in presets_list if p["hasScene"]),
            "namCount": len(nams_list),
            "namLibCount": nam_lib_count,
            "snaptoneCount": st_count,
            "irCount": ir_count,
            "irSlotCount": sum(1 for x in ir_slots if x["archived"]),
            "snaptoneSlotCount": sum(1 for x in snaptone_slots if x["archived"]),
            "hasGlobals": has_globals,
            "globalsSavedAt": meta.get("globalsSavedAt") if has_globals else None,
            "presets": presets_list,
            "nams": nams_list,
            "namSlots": nam_slots_full,
            "irSlots": ir_slots,
            "snaptoneSlots": snaptone_slots,
            "names": names,
        }

    def sync_vault_from_device(
        self,
        start: int = 0,
        count: int = 256,
        include_scenes: bool = True,
        include_nams: bool = True,
    ) -> dict:
        """Mirror GP-200 presets, scenes, and installed NAMs to persistent offline Vault on disk."""
        if not self.connected and not self.offline_mode:
            self.connect()
        if not self.connected or self.offline_mode:
            raise RuntimeError("Conectá la GP-200 para sincronizar tu pedalera con la Bóveda offline.")
        st_slot = max(0, min(255, int(start)))
        end_slot = min(256, st_slot + max(1, min(256, int(count))))
        inc_sc = bool(include_scenes) and (self.supports(16) or bool(self.gpsnap_info))
        p_dir, s_dir, n_dir = self._vault_dirs()
        meta = self._vault_load_meta()
        names = dict(meta.get("names") or {})
        sc_set = set(int(x) for x in (meta.get("scenes") or []))
        nam_map = dict(meta.get("nams") or {})
        orig_slot = int(self.last_preset.index) if self.last_preset is not None else None

        with self.midi.lock:
            try:
                for s in range(st_slot, end_slot):
                    pkg = self._read_slot_package_locked(s, include_scenes=inc_sc)
                    doc = pkg["doc"]
                    raw_prst = doc.to_bytes()
                    with open(os.path.join(p_dir, f"{s:03d}.prst"), "wb") as f:
                        f.write(raw_prst)
                    names[str(s)] = doc.name
                    self._remember_preset_name(s, doc.name)
                    try:
                        SAVED_PRESETS.record_gp200_slot_hash(s, raw_prst, sync_into_saved=True, name=doc.name)
                    except Exception:
                        pass
                    if pkg.get("mx42_snap"):
                        sc_obj = {
                            "format": "gp200-mx42-scene-v1",
                            "presetName": doc.name,
                            "slot": s,
                            "sceneSnapshotBase64": base64.b64encode(pkg["mx42_snap"]).decode("ascii"),
                        }
                        with open(os.path.join(s_dir, f"{s:03d}.gpscene"), "wb") as sf:
                            sf.write(json.dumps(sc_obj, indent=2, ensure_ascii=False).encode("utf-8"))
                        sc_set.add(s)
                    elif pkg.get("gpsnap_raw"):
                        sc_obj = {
                            "format": "gp200-gpsnap-scene-v1",
                            "presetName": doc.name,
                            "slot": s,
                            "gpsnapRecordBase64": base64.b64encode(pkg["gpsnap_raw"]).decode("ascii"),
                        }
                        with open(os.path.join(s_dir, f"{s:03d}.gpscene"), "wb") as sf:
                            sf.write(json.dumps(sc_obj, indent=2, ensure_ascii=False).encode("utf-8"))
                        sc_set.add(s)
                    elif inc_sc:
                        stale_sc = os.path.join(s_dir, f"{s:03d}.gpscene")
                        if os.path.isfile(stale_sc):
                            try:
                                os.unlink(stale_sc)
                            except OSError:
                                pass
                        sc_set.discard(s)
                if include_nams and self.supports(512):
                    for ns in range(32):
                        try:
                            cur_name, _, _, raw = self._read_nam_record_locked(ns)
                            if cur_name and raw:
                                with open(os.path.join(n_dir, f"{ns:02d}.bin"), "wb") as nf:
                                    nf.write(raw)
                                nam_map[str(ns)] = cur_name
                            else:
                                stale_n = os.path.join(n_dir, f"{ns:02d}.bin")
                                if os.path.isfile(stale_n):
                                    try:
                                        os.unlink(stale_n)
                                    except OSError:
                                        pass
                                nam_map.pop(str(ns), None)
                        except Exception:
                            continue
            finally:
                if inc_sc and orig_slot is not None:
                    try:
                        self.midi.write_records([(0x1008, struct.pack("<HH", 0, orig_slot))])
                        self._wait_idle(timeout=3.0)
                    except Exception:
                        pass

        meta["names"] = names
        meta["scenes"] = sorted(sc_set)
        meta["nams"] = nam_map
        fw_tag, fw_mode = self.current_firmware_tag()
        meta["firmwareTag"] = fw_tag
        meta["firmwareMode"] = fw_mode
        meta["syncedAt"] = datetime.datetime.now(datetime.timezone.utc).isoformat()
        # On final/full sync chunk, also snapshot IR/SnapTone hardware slot names + Global settings
        if include_nams:
            try:
                ir_list = self.list_user_irs().get("slots") or []
                meta["hwIrNames"] = {
                    str(x["slot"]): {"name": x.get("name") or "", "used": bool(x.get("used")), "checksum": int(x.get("checksum", 0))}
                    for x in ir_list
                }
            except Exception:
                pass
            try:
                st_list = self.list_snaptones().get("slots") or []
                meta["hwSnaptoneNames"] = {
                    str(x["slot"]): {"name": x.get("name") or "", "used": bool(x.get("used"))}
                    for x in st_list
                }
            except Exception:
                pass
            try:
                self._auto_match_vault_ir_snaptone_slots(meta)
            except Exception:
                pass
            self._vault_save_meta(meta)
            try:
                self._vault_save_globals_snapshot(self.get_settings())
            except Exception:
                pass
        else:
            self._vault_save_meta(meta)
        self._save_preset_names_cache()
        return self.get_vault_status()

    def open_vault_preset_offline(self, slot: int) -> dict:
        """Open a saved GP-200 Vault preset directly in Offline Editor without hardware."""
        s = max(0, min(255, int(slot)))
        p_dir, _, _ = self._vault_dirs()
        fp = os.path.join(p_dir, f"{s:03d}.prst")
        if not os.path.isfile(fp):
            raise FileNotFoundError(f"El preset {slot_label(s)} no está guardado en la Bóveda todavía.")
        with open(fp, "rb") as f:
            raw = f.read()
        doc = PresetDocument(raw)
        self.offline_mode = True
        self.offline_doc = doc
        self.offline_filename = f"{slot_label(s)}_{re.sub(r'[^A-Za-z0-9._-]+', '_', doc.name or 'Preset')}.prst"
        self.offline_chain = doc.extract_dual_chain_local()
        return self._build_offline_payload()

    def _export_share_bundle_from_vault(
        self,
        kind: str,
        target_slots: list[int],
        banks: list[int] | None = None,
        include_scenes: bool = True,
    ) -> tuple[str, str, bytes, int]:
        import io
        import zipfile

        p_dir, s_dir, _ = self._vault_dirs()
        meta = self._vault_load_meta()
        names = dict(meta.get("names") or {})
        if not target_slots:
            target_slots = [0]

        if kind in ("scene", "scenes"):
            items_sc: list[tuple[str, bytes]] = []
            for s in target_slots:
                sfp = os.path.join(s_dir, f"{s:03d}.gpscene")
                if os.path.isfile(sfp):
                    with open(sfp, "rb") as sf:
                        nm = names.get(str(s)) or f"Preset_{s+1:03d}"
                        safe = "".join(c if c.isalnum() or c in " _-" else "_" for c in nm).strip() or "Preset"
                        items_sc.append((f"{slot_label(s)}_{safe}.gpscene", sf.read()))
            if not items_sc:
                raise ValueError("No hay escenas guardadas en la Bóveda para los slots seleccionados.")
            if len(items_sc) == 1:
                return items_sc[0][0], "application/json", items_sc[0][1], 1
            buf = io.BytesIO()
            with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
                for fn, raw in items_sc:
                    zf.writestr(fn, raw)
            return f"GP200_Escenas_{len(items_sc)}.zip", "application/zip", buf.getvalue(), len(items_sc)

        found_slots = [s for s in target_slots if os.path.isfile(os.path.join(p_dir, f"{s:03d}.prst"))]
        if not found_slots:
            raise RuntimeError("No tenés esos presets guardados en tu Bóveda todavía. Enchufá tu GP-200 una vez y tocá 'Sincronizar mi GP-200'.")

        if len(found_slots) == 1 and not include_scenes:
            s = found_slots[0]
            with open(os.path.join(p_dir, f"{s:03d}.prst"), "rb") as pf:
                raw = pf.read()
            nm = names.get(str(s)) or f"Preset_{s+1:03d}"
            safe = "".join(c if c.isalnum() or c in " _-" else "_" for c in nm).strip() or "Preset"
            return f"{slot_label(s)}_{safe}.prst", "application/octet-stream", raw, 1

        buf = io.BytesIO()
        manifest_items = []
        scenes_found = 0
        with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            for s in found_slots:
                with open(os.path.join(p_dir, f"{s:03d}.prst"), "rb") as pf:
                    praw = pf.read()
                nm = names.get(str(s)) or f"Preset_{s+1:03d}"
                safe = "".join(c if c.isalnum() or c in " _-" else "_" for c in nm).strip() or "Preset"
                pos = slot_label(s)
                prst_fn = f"{pos}_{safe}.prst"
                zf.writestr(prst_fn, praw)
                sc_fn = None
                if include_scenes:
                    sfp = os.path.join(s_dir, f"{s:03d}.gpscene")
                    if os.path.isfile(sfp):
                        sc_fn = f"{pos}_{safe}.gpscene"
                        with open(sfp, "rb") as sf:
                            zf.writestr(sc_fn, sf.read())
                        scenes_found += 1
                manifest_items.append({"slot": s, "position": pos, "name": nm, "presetFile": prst_fn, "sceneFile": sc_fn})
            zf.writestr("manifest.json", json.dumps({
                "format": "live-studio-share-bundle-v1",
                "source": "gp200-vault",
                "count": len(manifest_items),
                "scenesCount": scenes_found,
                "items": manifest_items,
            }, indent=2, ensure_ascii=False))
        if banks and len(banks) == 1 and len(found_slots) <= 4:
            zip_name = f"GP200_Banco_{int(banks[0]) + 1:02d}.zip"
        elif len(found_slots) == 1:
            safe0 = "".join(c if c.isalnum() or c in "_-" else "_" for c in (manifest_items[0]["name"] or "Preset")).strip("_") or "Preset"
            zip_name = f"{manifest_items[0]['position']}_{safe0}.gp200pack.zip"
        else:
            zip_name = f"GP200_{len(found_slots)}_Presets.zip"
        return zip_name, "application/zip", buf.getvalue(), len(found_slots)
