"""In-memory Valeton GP-200 (Goaltoday MX42) Demonstration Mode simulator.

Allows users to explore every Live Studio screen (Editor, Scenes A-D, Dual Chain,
NAM/IR slots, Global Settings, Pro-Q Global EQ, Footswitches & Drum Live 1/16)
without a physical pedal connected. Never writes to hardware or user flash.
"""
from __future__ import annotations

import copy
import json
import os
import struct

from . import drum as drum_mod
from . import settings as gset
from .preset import PresetDocument, slot_label

DEMO_IRS = {
    0: "York Mesa 412",
    1: "Match DC 30",
    2: "Celestion Green 412",
    3: "Fender Twin 212",
    4: "Vox Blue Alnico",
}
DEMO_NAMS = {
    0: "Fender 65 Deluxe",
    1: "Marshall JCM800",
    2: "Matchless DC30",
    3: "Dumble ODS Clean",
    4: "Mesa Dual Recto",
    5: "Klon Centaur Gold",
}

_BANK_SPECS = [
    (0, "Boutique Clean",  118, 72, [(0,0,1,True), (2,2,4,True), (3,3,4,True), (4,4,0,True), (5,5,71,True), (6,6,0,False), (7,7,1,True), (8,8,4,True), (9,9,3,True)]),
    (1, "Match DC30 Edge", 124, 76, [(0,0,1,True), (2,2,0,True), (3,11,2,True), (4,4,0,True), (5,5,71,True), (7,7,0,True), (8,8,2,True), (9,9,4,True)]),
    (2, "Brit Plexi Lead", 132, 80, [(0,0,0,False), (2,2,1,True), (3,3,16,True), (4,4,0,True), (5,5,12,True), (6,6,0,True), (8,8,5,True), (9,9,2,True)]),
    (3, "Ambient Worship", 74,  70, [(0,0,1,True), (2,2,4,True), (3,3,3,True), (5,5,71,True), (7,7,1,True), (8,8,8,True), (9,9,7,True)]),
    (4, "Modern Metal",    148, 82, [(2,2,0,True), (3,3,38,True), (4,4,0,True), (5,5,70,True), (6,6,0,True), (8,8,2,False), (9,9,1,True)]),
    (5, "Studio Acoustic", 108, 68, [(0,0,1,True), (3,3,50,True), (6,6,0,True), (7,7,1,True), (8,8,4,True), (9,9,4,True)]),
    (6, "Blues Tweed",     96,  74, [(0,0,1,True), (2,2,1,True), (3,3,0,True), (5,5,73,True), (8,8,3,True), (9,9,0,True)]),
    (7, "Dual Stereo Rig", 122, 75, [(0,0,1,True), (2,2,4,True), (3,3,4,True), (5,5,71,True), (7,7,1,True), (8,8,4,True), (9,9,4,True)]),
]


class DemoDeviceProxy:
    """Transparent proxy wrapping Gp200Device that switches cleanly between real USB and Demo Mode."""

    def __init__(self, real_device):
        self._real = real_device
        self.demo_enabled = False
        self._initialized = False
        self._presets: dict[int, PresetDocument] = {}
        self._names: dict[str, str] = {}
        self._slot = 0
        self._doc: PresetDocument | None = None
        self._dual: dict = {}
        self._scene_mode = False
        self._active_scene = "BASE"
        self._saved_scenes = [True, True, True, False]
        self._ui_rev = 1
        self._settings: dict = {}
        self._drum_live: dict = {}
        self._saved_ir_names = None
        self._saved_nam_names = None

    def _init_demo_data(self):
        if self._initialized:
            return
        cat = self._real.catalog
        self._names = {str(s): f"User Patch {s + 1:03d}" for s in range(256)}
        self._presets = {}
        for slot, name, bpm, vol, mods in _BANK_SPECS:
            doc = PresetDocument.create_blank(cat, name, slot)
            doc.patch_general_local(name=name, volume=vol, tempo=bpm)
            for m in range(11):
                doc.patch_bypass_local(m, False)
            for m, fam, ord_i, en in mods:
                o = cat.resolve_ordinal(fam, ord_i)
                code = cat.wire_code(m, fam, o)
                alg = cat.find_algorithm(m, code)
                doc.patch_algorithm_local(m, code, alg.get("parameters", []) if alg else [])
                doc.patch_bypass_local(m, en)
            self._presets[slot] = doc
            self._names[str(slot)] = name

        self._slot = 0
        self._doc = PresetDocument(self._presets[0].to_bytes())
        self._dual = {
            "enabled": False,
            "start": 3,
            "split": 6,
            "end": 9,
            "blend": 50.0,
            "align": 0,
            "inverted": False,
            "panA": -25,
            "panB": 25,
            "branchPanSupported": True,
            "chainFx": {"enabled": False, "mode": "off", "sendGroup": 2, "sendRank": 0, "returnGroup": 2, "returnRank": 0},
        }
        self._scene_mode = False
        self._active_scene = "BASE"
        self._saved_scenes = [True, True, True, False]

        g72 = bytearray(72)
        g72[8] = 1
        g72[58] = 1
        g72[28] = 2
        g72[38] = 4
        g72[48] = 0
        struct.pack_into("<h", g72, 6, 0)
        struct.pack_into("<h", g72, 14, -4)
        struct.pack_into("<h", g72, 16, 1)
        struct.pack_into("<h", g72, 18, 1)
        struct.pack_into("<h", g72, 20, 1)
        struct.pack_into("<h", g72, 22, 0)

        eq124 = bytearray(124)
        for sel, _nm, _mn, _mx, dv, _u in gset.EQ_DEFS:
            struct.pack_into("<f", eq124, sel * 4, dv if sel != 30 else 78.0)
        struct.pack_into("<f", eq124, 1 * 4, 80.0)
        struct.pack_into("<f", eq124, 8 * 4, 125.0)
        struct.pack_into("<f", eq124, 10 * 4, 1.5)
        struct.pack_into("<f", eq124, 12 * 4, 340.0)
        struct.pack_into("<f", eq124, 14 * 4, -2.0)
        struct.pack_into("<f", eq124, 16 * 4, 2200.0)
        struct.pack_into("<f", eq124, 18 * 4, 2.2)
        struct.pack_into("<f", eq124, 20 * 4, 5400.0)
        struct.pack_into("<f", eq124, 22 * 4, 1.0)
        struct.pack_into("<f", eq124, 28 * 4, 9200.0)

        fs_tpls = [
            bytes(20) + bytes([12, 10, 11, 9, 1, 5, 8, 7, 13, 0, 14, 0, 15, 0, 16, 0, 0, 0, 0, 21]),
            bytes(20) + bytes([12, 0, 11, 0, 6, 0, 8, 7, 1, 7, 2, 0, 3, 0, 4, 0, 0, 0, 0, 21]),
            bytes(20) + bytes([10, 0, 9, 0, 1, 15, 8, 7, 13, 0, 14, 0, 15, 0, 16, 0, 17, 1, 1, 4]),
        ]
        st = gset.parse_state_records([(0x1007, bytes(g72)), (0x1004, bytes(eq124))] + [(0x100E, t) for t in fs_tpls])
        st["activeFootswitchMode"] = 0
        st["scenesSupported"] = True
        st["sceneFootswitches"] = {"actions": [10, 0, 9, 0, 1, 15, 8, 7, 27, 0, 28, 0, 29, 0, 30, 0], "revision": 1, "status": 0}
        cc_path = os.path.join(cat.data_dir, "midi-control-list.json")
        st["midiCcList"] = json.load(open(cc_path, encoding="utf-8")) if os.path.isfile(cc_path) else []
        st["system"] = {
            "devPath": "DEMO · GP-200 Virtual",
            "fwProfile": "goaltoday",
            "firmwareMode": "Mod Goaltoday (MX42)",
            "gpsnap": None,
            "gpsnapSettings": None,
            "gpsnapGuestsCount": 0,
            "modProfile": "",
            "capsMask": 65535,
            "capabilities": [
                "CoherentActive", "UniversalSlotSix", "Chain", "SceneSnapshot", "SceneRestore",
                "SceneBase", "NamNames", "NamUpload", "CabMap", "BranchPan", "DrumLive", "DrumBank", "DrumLength",
            ],
            "scenesSupported": True,
            "dualChainSupported": True,
            "branchPanSupported": True,
            "namUploadSupported": True,
            "autoCabMatch": False,
        }
        self._settings = st
        self._drum_live = {
            "slot": 0,
            "revision": 1,
            "stepTicks": 30,
            "bankEditable": True,
            "lengthEditable": True,
            "voices": list(drum_mod.VOICES),
            "voiceNames": list(drum_mod.VOICE_NAMES),
            "pattern": {
                "duration": 480,
                "meter": {"beats": 4, "unit": 4},
                "hits": [
                    {"tick": 0, "voice": 1, "value": 120}, {"tick": 0, "voice": 6, "value": 96},
                    {"tick": 60, "voice": 6, "value": 72}, {"tick": 120, "voice": 5, "value": 115}, {"tick": 120, "voice": 6, "value": 96},
                    {"tick": 180, "voice": 6, "value": 72}, {"tick": 240, "voice": 1, "value": 118}, {"tick": 240, "voice": 6, "value": 96},
                    {"tick": 300, "voice": 1, "value": 92}, {"tick": 300, "voice": 6, "value": 72},
                    {"tick": 360, "voice": 5, "value": 120}, {"tick": 360, "voice": 6, "value": 96}, {"tick": 420, "voice": 8, "value": 88},
                ],
            },
        }
        self._initialized = True

    def set_demo_enabled(self, enabled: bool) -> dict:
        want = bool(enabled)
        cat = self._real.catalog
        if want and not self.demo_enabled:
            self._init_demo_data()
            cat.set_user_ir_names([{"index": i, "name": DEMO_IRS.get(i, ""), "state": 0 if i in DEMO_IRS else 1} for i in range(20)])
            cat.set_nam_names([DEMO_NAMS.get(i, "") for i in range(32)])
            self.demo_enabled = True
            self._ui_rev += 1
        elif not want and self.demo_enabled:
            self.demo_enabled = False
            cat.set_user_ir_names([{"index": i, "name": "", "state": 1} for i in range(20)])
            cat.set_nam_names(["" for _ in range(32)])
        return {"ok": True, "demoMode": self.demo_enabled, "state": self._build_state() if self.demo_enabled else None}

    @property
    def connected(self) -> bool:
        return True if self.demo_enabled else self._real.connected

    def __getattr__(self, name: str):
        return getattr(self._real, name)

    def _build_state(self) -> dict:
        cat = self._real.catalog
        pd = self._doc.to_dict(cat)
        dsp = 14
        for ef in pd["effects"]:
            if ef["enabled"]:
                dsp += 16 if ef["family"] == 11 else (11 if ef["family"] in (3, 5) else 5)
        dsp = min(88, dsp)
        return {
            "connected": True,
            "demoMode": True,
            "offlineMode": False,
            "fwProfile": "goaltoday",
            "firmwareMode": "Mod Goaltoday (MX42)",
            "devicePath": "DEMO · GP-200 Virtual",
            "devPath": "DEMO · GP-200 Virtual",
            "isCustomFirmware": True,
            "capabilitiesMask": 65535,
            "capabilities": self._settings["system"]["capabilities"],
            "catalogRevision": cat.catalog_revision(),
            "namCount": len(DEMO_NAMS),
            "irCount": len(DEMO_IRS),
            "dsp": {
                "estimatedPct": dsp,
                "percent": dsp,
                "estimated": True,
                "admission": {"supported": True, "admitted": True},
                "blocks": [],
            },
            "preset": pd,
            "presetNames": self._names,
            "dualChain": copy.deepcopy(self._dual),
            "scenes": {
                "enabled": self._scene_mode,
                "supported": True,
                "activeScene": self._active_scene,
                "savedMask": sum((1 << i) for i, ok in enumerate(self._saved_scenes) if ok),
                "saved": list(self._saved_scenes),
                "names": ["Rhythm", "Crunch", "Lead Solo", "Ambient"],
            },
            "uiRevision": self._ui_rev,
        }

    def _bump(self) -> dict:
        self._ui_rev += 1
        return self._build_state()

    # Delegated methods (use real hardware when demo_enabled is False)
    def connect(self):
        return self._build_state() if self.demo_enabled else self._real.connect()

    def get_full_state(self):
        return self._build_state() if self.demo_enabled else self._real.get_full_state()

    def poll_live_state(self):
        return {"changed": False} if self.demo_enabled else self._real.poll_live_state()

    def get_sync_update(self, since: int = 0):
        if not self.demo_enabled:
            return self._real.get_sync_update(since=since)
        chg = since < self._ui_rev
        return {"changed": chg, "uiRevision": self._ui_rev, "state": self._build_state() if chg else None}

    def get_preset_names(self, refresh: bool = False, start=None, count=None):
        return {"names": self._names, "total": 256} if self.demo_enabled else self._real.get_preset_names(refresh=refresh, start=start, count=count)

    def read_library_range(self, start: int = 0, count: int = 32):
        if not self.demo_enabled:
            return self._real.read_library_range(start, count)
        return [{"slot": i, "position": slot_label(i), "name": self._names[str(i)]} for i in range(max(0, start), min(256, start + count))]

    def select_preset(self, slot: int, fast: bool = False):
        if not self.demo_enabled:
            return self._real.select_preset(slot, fast=fast)
        s = max(0, min(255, int(slot)))
        self._slot = s
        if s in self._presets:
            self._doc = PresetDocument(self._presets[s].to_bytes())
        else:
            self._doc = PresetDocument.create_blank(self._real.catalog, self._names[str(s)], s)
        return self._bump()

    def save_preset(self, slot: int, name: str):
        if not self.demo_enabled:
            return self._real.save_preset(slot, name)
        s = max(0, min(255, int(slot)))
        nm = str(name or self._doc.name).strip()[:16]
        self._doc.patch_general_local(name=nm)
        self._presets[s] = PresetDocument(self._doc.to_bytes())
        self._names[str(s)] = nm
        return self._bump()

    def _demo_get_slot_doc(self, slot: int) -> PresetDocument:
        if slot in self._presets:
            return PresetDocument(self._presets[slot].to_bytes())
        return PresetDocument.create_blank(self._real.catalog, self._names.get(str(slot), f"Preset {slot_label(slot)}"), slot)

    def organize_presets(self, action: str, from_slot: int, to_slot: int, include_scenes: bool = True):
        if not self.demo_enabled:
            return self._real.organize_presets(action, from_slot, to_slot, include_scenes=include_scenes)
        act = (action or "swap").strip().lower()
        src, dst = int(from_slot), int(to_slot)
        if not (0 <= src <= 255 and 0 <= dst <= 255) or src == dst:
            raise ValueError("Slots origen/destino inválidos.")
        if act == "swap":
            plan = [(dst, src), (src, dst)]
            read_slots = [src, dst]
        elif act == "copy":
            plan = [(dst, src)]
            read_slots = [src, dst]
        elif act == "move":
            if abs(dst - src) > 32:
                raise ValueError("Para mover desplazando más de 32 presets usá 'Intercambiar'.")
            if src < dst:
                read_slots = list(range(src, dst + 1))
                plan = [(s, s + 1) for s in range(src, dst)] + [(dst, src)]
            else:
                read_slots = list(range(dst, src + 1))
                plan = [(dst, src)] + [(s, s - 1) for s in range(dst + 1, src + 1)]
        else:
            raise ValueError("Acción inválida.")
        snap = {s: (self._demo_get_slot_doc(s), self._names.get(str(s), f"Preset {slot_label(s)}")) for s in read_slots}
        self._last_demo_undo = {
            "kind": "slots",
            "label": f"preset {act} {slot_label(src)}→{slot_label(dst)}",
            "selectSlot": src,
            "snap": {s: (PresetDocument(d.to_bytes()), nm) for s, (d, nm) in snap.items()},
        }
        affected = []
        for d, s in plan:
            affected.append(d)
            doc_copy = PresetDocument(snap[s][0].to_bytes())
            self._presets[d] = doc_copy
            self._names[str(d)] = snap[s][1]
        self._slot = dst
        self._doc = PresetDocument(self._presets[dst].to_bytes())
        return {
            "ok": True,
            "action": act,
            "fromSlot": src,
            "toSlot": dst,
            "fromLabel": slot_label(src),
            "toLabel": slot_label(dst),
            "movedCount": len(plan),
            "affectedSlots": affected,
            "scenesMoved": 0,
            "canUndo": True,
            "backupDir": "",
            "names": dict(self._names),
            "state": self._bump(),
        }

    def organize_banks(self, action: str, from_bank: int, to_bank: int, include_scenes: bool = True):
        if not self.demo_enabled:
            return self._real.organize_banks(action, from_bank, to_bank, include_scenes=include_scenes)
        act = (action or "swap").strip().lower()
        fb, tb = int(from_bank), int(to_bank)
        if not (1 <= fb <= 64 and 1 <= tb <= 64) or fb == tb:
            raise ValueError("Bancos origen/destino inválidos (1..64).")
        def bslots(b: int) -> list[int]:
            base = (b - 1) * 4
            return [base, base + 1, base + 2, base + 3]
        if act == "swap":
            banks_r = [fb, tb]
            bplan = [(tb, fb), (fb, tb)]
        elif act == "copy":
            banks_r = [fb, tb]
            bplan = [(tb, fb)]
        elif act == "move":
            if abs(tb - fb) > 8:
                raise ValueError("Para mover desplazando más de 8 bancos usá 'Intercambiar bancos'.")
            if fb < tb:
                banks_r = list(range(fb, tb + 1))
                bplan = [(b, b + 1) for b in range(fb, tb)] + [(tb, fb)]
            else:
                banks_r = list(range(tb, fb + 1))
                bplan = [(tb, fb)] + [(b, b - 1) for b in range(tb + 1, fb + 1)]
        else:
            raise ValueError("Acción inválida.")
        snap = {}
        for b in banks_r:
            for s in bslots(b):
                snap[s] = (self._demo_get_slot_doc(s), self._names.get(str(s), f"Preset {slot_label(s)}"))
        self._last_demo_undo = {
            "kind": "slots",
            "label": f"banco {act} {fb:02d}→{tb:02d}",
            "selectSlot": (fb - 1) * 4,
            "snap": {s: (PresetDocument(d.to_bytes()), nm) for s, (d, nm) in snap.items()},
        }
        moved = 0
        affected = []
        for db, sb in bplan:
            for ds, ss in zip(bslots(db), bslots(sb)):
                self._presets[ds] = PresetDocument(snap[ss][0].to_bytes())
                self._names[str(ds)] = snap[ss][1]
                affected.append(ds)
                moved += 1
        self._slot = (tb - 1) * 4
        self._doc = PresetDocument(self._presets[self._slot].to_bytes())
        return {
            "ok": True,
            "action": act,
            "fromBank": fb,
            "toBank": tb,
            "movedCount": moved,
            "affectedSlots": affected,
            "scenesMoved": 0,
            "canUndo": True,
            "backupDir": "",
            "names": dict(self._names),
            "state": self._bump(),
        }

    def organize_scenes(self, action: str, from_scene: int, to_scene: int, slot: int | None = None):
        if not self.demo_enabled:
            return self._real.organize_scenes(action, from_scene, to_scene, slot=slot)
        act = (action or "swap").strip().lower()
        fs, ts = int(from_scene), int(to_scene)
        if not (0 <= fs <= 3 and 0 <= ts <= 3) or fs == ts:
            raise ValueError("Escenas origen/destino inválidas (A..D).")
        saved = list(self._saved_scenes)
        self._last_demo_undo = {
            "kind": "scenes",
            "label": f"escenas {'ABCD'[fs]}→{'ABCD'[ts]}",
            "saved": list(saved),
            "active": self._active_scene,
            "mode": self._scene_mode,
        }
        if act == "swap":
            saved[fs], saved[ts] = saved[ts], saved[fs]
        elif act == "copy":
            saved[ts] = saved[fs]
        elif act == "move":
            p = saved.pop(fs)
            saved.insert(ts, p)
        self._saved_scenes = saved
        self._scene_mode = True
        return {
            "ok": True,
            "kind": "scenes",
            "engine": "demo",
            "action": act,
            "slot": self._slot,
            "fromScene": fs,
            "toScene": ts,
            "fromLetter": "ABCD"[fs],
            "toLetter": "ABCD"[ts],
            "canUndo": True,
            "state": self._bump(),
        }

    def undo_last_organize(self):
        if not self.demo_enabled:
            return self._real.undo_last_organize()
        u = getattr(self, "_last_demo_undo", None)
        if not u:
            raise RuntimeError("No hay ningún movimiento reciente para deshacer.")
        if u["kind"] == "slots":
            affected = []
            for s, (doc, nm) in u["snap"].items():
                self._presets[int(s)] = PresetDocument(doc.to_bytes())
                self._names[str(s)] = nm
                affected.append(int(s))
            self._slot = int(u["selectSlot"])
            self._doc = PresetDocument(self._presets[self._slot].to_bytes())
            self._last_demo_undo = None
            return {
                "ok": True,
                "undone": u["label"],
                "restoredCount": len(affected),
                "affectedSlots": affected,
                "canUndo": False,
                "names": dict(self._names),
                "state": self._bump(),
            }
        self._saved_scenes = list(u["saved"])
        self._active_scene = u["active"]
        self._scene_mode = bool(u.get("mode", True))
        self._last_demo_undo = None
        return {"ok": True, "undone": u["label"], "canUndo": False, "state": self._bump()}

    def set_general(self, name=None, volume=None, tempo=None):
        if not self.demo_enabled:
            return self._real.set_general(name=name, volume=volume, tempo=tempo)
        self._doc.patch_general_local(
            name=name if name is not None else None,
            volume=int(volume) if volume is not None else None,
            tempo=int(tempo) if tempo is not None else None,
        )
        return self._bump()

    def set_bypass(self, module: int, enabled: bool):
        if not self.demo_enabled:
            return self._real.set_bypass(module, enabled)
        self._doc.patch_bypass_local(int(module), bool(enabled))
        return self._bump()

    def set_param(self, module: int, slot: int, value: float):
        if not self.demo_enabled:
            return self._real.set_param(module, slot, value)
        self._doc.patch_param_local(int(module), int(slot), float(value))
        return self._bump()

    def set_algorithm(self, module: int, family: int, ordinal: int, native_code=None):
        if not self.demo_enabled:
            return self._real.set_algorithm(module, family, ordinal, native_code=native_code)
        cat = self._real.catalog
        m, f = int(module), int(family)
        o = cat.resolve_ordinal(f, int(ordinal), native_code)
        code = cat.wire_code(m, f, o)
        alg = cat.find_algorithm(m, code)
        self._doc.patch_algorithm_local(m, code, alg.get("parameters", []) if alg else [])
        return self._bump()

    def apply_block_snapshot(self, module: int, family: int, ordinal: int, enabled: bool, parameters: list):
        if not self.demo_enabled:
            return self._real.apply_block_snapshot(module, family, ordinal, enabled, parameters)
        self.set_algorithm(module, family, ordinal)
        self._doc.patch_bypass_local(int(module), bool(enabled))
        for i, val in enumerate(parameters[:15]):
            self._doc.patch_param_local(int(module), i, float(val))
        return self._bump()

    def set_chain_order(self, order: list[int]):
        if not self.demo_enabled:
            return self._real.set_chain_order(order)
        self._doc.patch_chain_local([int(x) for x in order])
        return self._bump()

    def set_dual_chain(self, enabled: bool, start: int, split: int, end: int, blend: float, align: int, inverted: bool):
        if not self.demo_enabled:
            return self._real.set_dual_chain(enabled, start, split, end, blend, align, inverted)
        self._dual.update({
            "enabled": bool(enabled), "start": int(start), "split": int(split),
            "end": int(end), "blend": float(blend), "align": int(align), "inverted": bool(inverted),
        })
        return self._bump()

    def set_dual_chain_move(self, order: list[int], start: int, split: int, end: int, blend: float, align: int, inverted: bool):
        if not self.demo_enabled:
            return self._real.set_dual_chain_move(order, start, split, end, blend, align, inverted)
        self._doc.patch_chain_local([int(x) for x in order])
        self._dual.update({
            "enabled": True, "start": int(start), "split": int(split),
            "end": int(end), "blend": float(blend), "align": int(align), "inverted": bool(inverted),
        })
        return self._bump()

    def set_branch_pan(self, branch: int, value: int):
        if not self.demo_enabled:
            return self._real.set_branch_pan(branch, value)
        self._dual["panA" if int(branch) == 0 else "panB"] = int(value)
        return self._bump()

    def set_chain_fx_loop(self, mode: str, send_group: int = 2, send_rank: int = 0, return_group: int = 2, return_rank: int = 0):
        if not self.demo_enabled:
            return self._real.set_chain_fx_loop(mode, send_group, send_rank, return_group, return_rank)
        self._dual["chainFx"] = {
            "enabled": str(mode).lower() != "off",
            "mode": str(mode).lower(),
            "sendGroup": int(send_group),
            "sendRank": int(send_rank),
            "returnGroup": int(return_group),
            "returnRank": int(return_rank),
            "word": 0,
        }
        return self._bump()

    def set_preset_ctrl(self, slot: int, mask: int):
        if not self.demo_enabled:
            return self._real.set_preset_ctrl(slot, mask)
        self._doc.patch_ctrl_local(int(slot), int(mask))
        return self._bump()

    def set_preset_expression(self, slot: int, module: int, parameter: int, min_val=None, max_val=None):
        if not self.demo_enabled:
            return self._real.set_preset_expression(slot, module, parameter, min_val=min_val, max_val=max_val)
        self._doc.patch_expression_local(int(slot), int(module), int(parameter), min_val=min_val, max_val=max_val)
        return self._bump()

    def set_preset_quick(self, slot: int, module: int, parameter: int):
        if not self.demo_enabled:
            return self._real.set_preset_quick(slot, module, parameter)
        self._doc.patch_quick_local(int(slot), int(module), int(parameter))
        return self._bump()

    def set_preset_patch_options(self, pan=None, send_level=None, return_level=None, loop_mode=None):
        if not self.demo_enabled:
            return self._real.set_preset_patch_options(pan=pan, send_level=send_level, return_level=return_level, loop_mode=loop_mode)
        self._doc.patch_options_local(pan=pan, send_level=send_level, return_level=return_level, loop_mode=loop_mode)
        return self._bump()

    def send_midi_cc_batch(self, messages: list[dict], channel=None):
        if not self.demo_enabled:
            return self._real.send_midi_cc_batch(messages, channel)
        return {"ok": True, "sent": len(messages or [])}

    def reset_footswitch_template(self, template: int):
        if not self.demo_enabled:
            return self._real.reset_footswitch_template(template)
        return copy.deepcopy(self._settings)

    def get_scene_footswitches(self):
        if not self.demo_enabled:
            return self._real.get_scene_footswitches()
        return {"supported": True, "slots": list(self._settings.get("sceneFootswitches", [0] * 16))}

    def set_scene_footswitch(self, slot: int, action: int):
        if not self.demo_enabled:
            return self._real.set_scene_footswitch(slot, action)
        slots = list(self._settings.get("sceneFootswitches", [0] * 16))
        if 0 <= int(slot) < len(slots):
            slots[int(slot)] = int(action)
        self._settings["sceneFootswitches"] = slots
        return {"supported": True, "slots": slots}

    def get_lsn1_scene_names(self, slot=None):
        if not self.demo_enabled:
            return self._real.get_lsn1_scene_names(slot=slot)
        return {"supported": False, "slot": None, "names": [None] * 8}

    def set_lsn1_scene_name(self, scene: int, name: str, slot=None):
        if not self.demo_enabled:
            return self._real.set_lsn1_scene_name(scene=scene, name=name, slot=slot)
        raise RuntimeError("No disponible en Modo Demo.")

    def get_fxlab_status(self, refresh: bool = False):
        if not self.demo_enabled:
            return self._real.get_fxlab_status(refresh=refresh)
        return {"supported": False, "ready": False, "installed": [], "targets": []}

    def inspect_fxlab_package(self, raw: bytes):
        if not self.demo_enabled:
            return self._real.inspect_fxlab_package(raw)
        from . import fxlab as fxlab_mod
        return {"ok": True, "package": fxlab_mod.inspect_fxlab_package(raw), "compatibleTargets": [], "fxlab": {"supported": False}}

    def install_fxlab_package(self, raw: bytes, target_key: int):
        if not self.demo_enabled:
            return self._real.install_fxlab_package(raw, target_key)
        raise RuntimeError("FX Lab no está disponible en Modo Demo.")

    def scene_action(self, action: str, scene=None, name=None, ctrl=None, fast: bool = False):
        if not self.demo_enabled:
            return self._real.scene_action(action, scene, name=name, ctrl=ctrl, fast=fast)
        if action == "on":
            self._scene_mode = True
            if self._active_scene is None:
                self._active_scene = "BASE"
        elif action == "off":
            self._scene_mode = False
            self._active_scene = "BASE"
        elif action == "base":
            self._scene_mode = True
            self._active_scene = "BASE"
        elif action == "recall" and scene is not None:
            idx = int(scene) % 4
            self._scene_mode = True
            self._active_scene = idx
            # Subtle realistic demo scene switching (changes DST/MOD/DLY/RVB per scene A-D)
            scene_fx = {
                0: {2: False, 7: False, 8: False, 9: True},   # A: Rhythm Clean
                1: {2: True,  7: False, 8: True,  9: True},   # B: Crunch
                2: {2: True,  7: True,  8: True,  9: True},   # C: Lead Solo
                3: {2: False, 7: True,  8: True,  9: True},   # D: Ambient
            }.get(idx, {})
            for m, en in scene_fx.items():
                self._doc.patch_bypass_local(m, en)
        elif action == "capture" and scene is not None:
            self._saved_scenes[int(scene) % 4] = True
        return self._bump()

    def get_settings(self):
        return copy.deepcopy(self._settings) if self.demo_enabled else self._real.get_settings()

    def set_global_setting(self, selector: int, value: int):
        if not self.demo_enabled:
            return self._real.set_global_setting(selector, value)
        sel, val = int(selector), int(value)
        self._settings["globalsMap"][sel] = val
        for g in self._settings["globals"]:
            if g["selector"] == sel:
                g["value"] = val
        return copy.deepcopy(self._settings)

    def set_auto_cab_match(self, enabled: bool):
        return self.set_global_setting(36, 1 if enabled else 0) if self.demo_enabled else self._real.set_auto_cab_match(enabled)

    def set_eq_batch(self, items: list[tuple[int, float]], fast: bool = False):
        if not self.demo_enabled:
            return self._real.set_eq_batch(items, fast=fast)
        for sel, val in items:
            s, v = int(sel), float(val)
            self._settings["eqMap"][s] = v
            for e in self._settings["eq"]:
                if e["selector"] == s:
                    e["value"] = v
        return {"ok": True} if fast else copy.deepcopy(self._settings)

    def reset_eq_flat(self):
        if not self.demo_enabled:
            return self._real.reset_eq_flat()
        for sel, _nm, _mn, _mx, dv, _u in gset.EQ_DEFS:
            if sel == 30:
                continue
            self._settings["eqMap"][sel] = dv
            for e in self._settings["eq"]:
                if e["selector"] == sel:
                    e["value"] = dv
        return copy.deepcopy(self._settings)

    def set_footswitch_mode(self, mode: int):
        if not self.demo_enabled:
            return self._real.set_footswitch_mode(mode)
        self._settings["activeFootswitchMode"] = int(mode)
        return copy.deepcopy(self._settings)

    def set_global_footswitch(self, template: int, slot: int, action: int):
        if not self.demo_enabled:
            return self._real.set_global_footswitch(template, slot, action)
        self._settings["footswitchTemplates"][int(template)][int(slot)] = int(action)
        return copy.deepcopy(self._settings)

    def set_drum(self, pattern=None, volume=None, tempo=None, playing=None):
        if not self.demo_enabled:
            return self._real.set_drum(pattern=pattern, volume=volume, tempo=tempo, playing=playing)
        if pattern is not None:
            self._settings["drum"]["pattern"] = int(pattern)
        if volume is not None:
            self._settings["drum"]["volume"] = int(volume)
        if tempo is not None:
            self._settings["drum"]["tempo"] = int(tempo)
        if playing is not None:
            self._settings["drum"]["playing"] = bool(playing)
        return copy.deepcopy(self._settings)

    def drum_live_read(self):
        return copy.deepcopy(self._drum_live) if self.demo_enabled else self._real.drum_live_read()

    def drum_live_write(self, slot: int, revision: int, pattern: dict):
        if not self.demo_enabled:
            return self._real.drum_live_write(slot, revision, pattern)
        self._drum_live["pattern"] = pattern
        self._drum_live["revision"] += 1
        return copy.deepcopy(self._drum_live)

    def drum_bank_save_slot(self, slot: int, pattern: dict):
        if not self.demo_enabled:
            return self._real.drum_bank_save_slot(slot, pattern)
        self._drum_live["pattern"] = pattern
        self._drum_live["revision"] += 1
        return {"ok": True, "changed": True, "slot": int(slot), "revision": self._drum_live["revision"]}

    def send_midi_cc(self, cc: int, value: int, channel=None):
        return {"ok": True, "cc": int(cc), "value": int(value)} if self.demo_enabled else self._real.send_midi_cc(cc, value, channel)

    def list_nam_slots(self):
        if not self.demo_enabled:
            return self._real.list_nam_slots()
        return [
            {"index": i, "slotLabel": f"NAM {i + 1:02d}", "name": DEMO_NAMS.get(i, ""), "used": i in DEMO_NAMS, "canLoad": True}
            for i in range(32)
        ]

    def upload_nam(self, slot: int, name: str, raw: bytes) -> dict:
        if not self.demo_enabled:
            return self._real.upload_nam(slot, name, raw)
        idx = int(slot)
        if not (0 <= idx < 32):
            raise ValueError("Slot NAM fuera de rango (0..31).")
        self._real.catalog.parse_nam_a2_lite(raw)
        clean = (name or f"NAM {idx + 1:02d}").strip()[:16] or f"NAM {idx + 1:02d}"
        DEMO_NAMS[idx] = clean
        return {"ok": True, "slot": idx, "name": clean, "demo": True}

    def rename_nam_slot(self, slot: int, name: str) -> dict:
        if not self.demo_enabled:
            return self._real.rename_nam_slot(slot, name)
        idx = int(slot)
        if not (0 <= idx < 32):
            raise ValueError("Slot NAM fuera de rango (0..31).")
        clean = (name or f"NAM {idx + 1:02d}").strip()[:16] or f"NAM {idx + 1:02d}"
        DEMO_NAMS[idx] = clean
        return {"ok": True, "slot": idx, "name": clean, "demo": True}

    def list_user_irs(self):
        if not self.demo_enabled:
            return self._real.list_user_irs()
        return {
            "slots": [
                {"slot": i, "label": f"IR {i + 1:02d}", "name": DEMO_IRS.get(i, "User IR"), "used": i in DEMO_IRS, "state": 0 if i in DEMO_IRS else 1}
                for i in range(20)
            ]
        }

    def export_active_prst(self):
        if not self.demo_enabled:
            return self._real.export_active_prst()
        return f"{self._doc.name.replace(' ', '_')}.prst", self._doc.to_bytes()

    def get_bank_levels(self, bank: int | None = None) -> dict:
        if not self.demo_enabled:
            return self._real.get_bank_levels(bank)
        cur = int(self._slot)
        b = (cur // 4) if bank is None else max(0, min(63, int(bank)))
        base = b * 4
        slots = []
        for k in range(4):
            s = base + k
            d = self._doc if s == cur else self._presets.get(s)
            vol = int(d.volume) if d is not None else 50
            nm = d.name if d is not None else self._names.get(str(s), f"Preset {s + 1:03d}")
            slots.append({
                "slot": s,
                "letter": "ABCD"[k],
                "position": slot_label(s),
                "name": nm,
                "volume": vol,
                "active": s == cur,
            })
        return {"bank": b, "bankLabel": f"BANCO {b + 1:02d}", "activeSlot": cur, "slots": slots}

    def set_bank_level(self, slot: int, volume: int, save: bool = False) -> dict:
        if not self.demo_enabled:
            return self._real.set_bank_level(slot, volume, save=save)
        s = max(0, min(255, int(slot)))
        vol = max(0, min(100, int(volume)))
        if s == int(self._slot):
            self._doc.patch_general_local(volume=vol)
            if save:
                self._presets[s] = PresetDocument(self._doc.to_bytes())
            return {"ok": True, "slot": s, "volume": vol, "saved": bool(save), "state": self.get_full_state()}
        d = self._presets.get(s)
        if d is not None:
            d.patch_general_local(volume=vol)
        return {"ok": True, "slot": s, "volume": vol, "saved": True}

    def export_preset_pack(self) -> tuple[str, bytes]:
        if not self.demo_enabled:
            return self._real.export_preset_pack()
        import io
        import zipfile

        prst_name, prst_bytes = self.export_active_prst()
        base = prst_name[:-5] if prst_name.lower().endswith(".prst") else prst_name
        manifest = {"format": "live-studio-pack-v1", "presetFile": prst_name, "sceneFile": None, "hasScenes": False}
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            zf.writestr("manifest.json", json.dumps(manifest, indent=2))
            zf.writestr(prst_name, prst_bytes)
        return f"{base}.gp200pack.zip", buf.getvalue()

    def upload_user_ir(self, slot: int, name: str, wav_bytes: bytes) -> dict:
        if not self.demo_enabled:
            return self._real.upload_user_ir(slot, name, wav_bytes)
        idx = max(0, min(19, int(slot)))
        clean = (name or f"IR {idx + 1:02d}").strip()[:16] or f"IR {idx + 1:02d}"
        DEMO_IRS[idx] = clean
        return {"ok": True, "confirmed": True, "slot": idx, "name": clean, "irs": self.list_user_irs()["slots"], "demo": True}

    def rename_user_ir(self, slot: int, name: str) -> dict:
        if not self.demo_enabled:
            return self._real.rename_user_ir(slot, name)
        idx = max(0, min(19, int(slot)))
        clean = (name or f"IR {idx + 1:02d}").strip()[:16] or f"IR {idx + 1:02d}"
        DEMO_IRS[idx] = clean
        return {"ok": True, "slot": idx, "name": clean, "irs": self.list_user_irs()["slots"], "demo": True}

    def clear_user_ir(self, slot: int) -> dict:
        if not self.demo_enabled:
            return self._real.clear_user_ir(slot)
        idx = max(0, min(19, int(slot)))
        DEMO_IRS.pop(idx, None)
        return {"ok": True, "slot": idx, "irs": self.list_user_irs()["slots"], "demo": True}

    def list_snaptones(self) -> dict:
        if not self.demo_enabled:
            return self._real.list_snaptones()
        st = getattr(self, "_demo_snaptones", None)
        if st is None:
            st = {0: "Deluxe 65 ST", 1: "JCM800 Crunch", 5: "Klon Gold ST"}
            self._demo_snaptones = st
        return {
            "slots": [
                {
                    "slot": i,
                    "block": "AMP" if i < 5 else "DST",
                    "label": f"{'AMP' if i < 5 else 'DST'} SnapTone {(i % 5) + 1}",
                    "name": st.get(i, ""),
                    "used": i in st and bool(st[i]),
                    "state": 0 if (i in st and st[i]) else 1,
                }
                for i in range(10)
            ]
        }

    def upload_snaptone(self, slot: int, name: str, blob: bytes) -> dict:
        if not self.demo_enabled:
            return self._real.upload_snaptone(slot, name, blob)
        s = max(0, min(9, int(slot)))
        self.list_snaptones()
        self._demo_snaptones[s] = str(name or f"SnapTone_{s + 1}").strip()[:15]
        return {"ok": True, "confirmed": True, "slot": s, "name": self._demo_snaptones[s], "slots": self.list_snaptones()["slots"]}

    def rename_snaptone(self, slot: int, name: str) -> dict:
        if not self.demo_enabled:
            return self._real.rename_snaptone(slot, name)
        s = max(0, min(9, int(slot)))
        self.list_snaptones()
        self._demo_snaptones[s] = str(name or f"SnapTone_{s + 1}").strip()[:15]
        return {"ok": True, "slot": s, "name": self._demo_snaptones[s], "slots": self.list_snaptones()["slots"]}

    def export_share_bundle(
        self,
        kind: str,
        slots: list[int] | None = None,
        banks: list[int] | None = None,
        include_scenes: bool = True,
    ) -> tuple[str, str, bytes, int]:
        if not self.demo_enabled:
            return self._real.export_share_bundle(kind, slots=slots, banks=banks, include_scenes=include_scenes)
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
        if not target_slots:
            target_slots = [int(self._slot)]

        def _safe_fn(nm: str, fallback: str = "Preset") -> str:
            return "".join(c if c.isalnum() or c in "_-" else "_" for c in (nm or fallback)).strip("_") or fallback

        if k in ("nam", "nams"):
            nam_slots = [s for s in target_slots if 0 <= s < 32 and s in DEMO_NAMS]
            if not nam_slots:
                raise ValueError("Seleccioná al menos un slot NAM ocupado.")
            if len(nam_slots) == 1:
                s = nam_slots[0]
                return f"NAM{s+1:02d}_{_safe_fn(DEMO_NAMS[s], 'NAM')}.bin", "application/octet-stream", b"NAM1" + bytes(60), 1
            buf = io.BytesIO()
            with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
                for s in nam_slots:
                    zf.writestr(f"NAM{s+1:02d}_{_safe_fn(DEMO_NAMS[s], 'NAM')}.bin", b"NAM1" + bytes(60))
            return f"GP200_NAM_{len(nam_slots)}_Capturas.zip", "application/zip", buf.getvalue(), len(nam_slots)

        if k in ("scene", "scenes"):
            if len(target_slots) == 1:
                s = target_slots[0]
                d = self._doc if s == int(self._slot) else self._presets.get(s, self._doc)
                obj = {"format": "gp200-mx42-scene-v1", "presetName": d.name, "slot": s, "demo": True}
                return f"{slot_label(s)}_{_safe_fn(d.name)}.gpscene", "application/json", json.dumps(obj, indent=2).encode("utf-8"), 1
            buf = io.BytesIO()
            with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
                for s in target_slots:
                    d = self._doc if s == int(self._slot) else self._presets.get(s, self._doc)
                    obj = {"format": "gp200-mx42-scene-v1", "presetName": d.name, "slot": s, "demo": True}
                    zf.writestr(f"{slot_label(s)}_{_safe_fn(d.name)}.gpscene", json.dumps(obj, indent=2).encode("utf-8"))
            return f"GP200_Escenas_{len(target_slots)}.zip", "application/zip", buf.getvalue(), len(target_slots)

        if len(target_slots) == 1 and not include_scenes:
            s = target_slots[0]
            d = self._doc if s == int(self._slot) else self._presets.get(s, self._doc)
            return f"{slot_label(s)}_{_safe_fn(d.name)}.prst", "application/octet-stream", d.to_bytes(), 1

        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            for s in target_slots:
                d = self._doc if s == int(self._slot) else self._presets.get(s, self._doc)
                pos = slot_label(s)
                safe = _safe_fn(d.name)
                zf.writestr(f"{pos}_{safe}.prst", d.to_bytes())
                if include_scenes:
                    zf.writestr(f"{pos}_{safe}.gpscene", json.dumps({"format": "gp200-mx42-scene-v1", "presetName": d.name, "slot": s, "demo": True}).encode("utf-8"))
        zip_name = f"GP200_Banco_{int(banks[0])+1:02d}.zip" if (banks and len(banks) == 1 and not slots) else f"GP200_{len(target_slots)}_Presets.zip"
        return zip_name, "application/zip", buf.getvalue(), len(target_slots)

    def export_scene_bundle(self) -> tuple[str, bytes]:
        if not self.demo_enabled:
            return self._real.export_scene_bundle()
        safe = "".join(c if c.isalnum() or c in "_-" else "_" for c in (self._doc.name or "Preset")).strip("_") or "Preset"
        obj = {"format": "gp200-mx42-scene-v1", "presetName": self._doc.name, "slot": int(self._slot), "demo": True}
        return f"{slot_label(int(self._slot))}_{safe}.gpscene", json.dumps(obj, indent=2).encode("utf-8")

    def import_scene_bundle(self, raw: bytes) -> dict:
        if not self.demo_enabled:
            return self._real.import_scene_bundle(raw)
        return {"ok": True, "demo": True, "state": self._build_state()}

    def backup_all_nams(self) -> dict:
        if not self.demo_enabled:
            return self._real.backup_all_nams()
        return {"ok": True, "demo": True, "count": len(DEMO_NAMS), "filename": "GP200_NAM_Demo_Backup.zip"}

    def export_nam_slot(self, slot: int) -> tuple[str, bytes]:
        if not self.demo_enabled:
            return self._real.export_nam_slot(slot)
        idx = int(slot)
        nm = DEMO_NAMS.get(idx, f"NAM_{idx + 1:02d}")
        safe = "".join(c if c.isalnum() or c in "_-" else "_" for c in nm).strip("_") or f"NAM_{idx + 1:02d}"
        return f"NAM{idx + 1:02d}_{safe}.bin", b"NAM1" + bytes(60)

    def get_vault_status(self) -> dict:
        if not self.demo_enabled:
            return self._real.get_vault_status()
        presets_list = [
            {"slot": s, "position": slot_label(s), "name": self._names.get(str(s), f"Preset {s+1:03d}"), "hasScene": s < 4}
            for s in range(16)
        ]
        nams_list = [{"slot": s, "name": nm} for s, nm in sorted(DEMO_NAMS.items())]
        return {
            "ok": True,
            "syncedAt": "demo",
            "presetCount": len(presets_list),
            "scenesCount": 4,
            "namCount": len(nams_list),
            "namLibCount": 0,
            "snaptoneCount": 3,
            "irCount": len(DEMO_IRS),
            "presets": presets_list,
            "nams": nams_list,
            "names": dict(self._names),
        }

    def sync_vault_from_device(self, start: int = 0, count: int = 256, include_scenes: bool = True, include_nams: bool = True) -> dict:
        if not self.demo_enabled:
            return self._real.sync_vault_from_device(start=start, count=count, include_scenes=include_scenes, include_nams=include_nams)
        return self.get_vault_status()

    def open_vault_preset_offline(self, slot: int) -> dict:
        if not self.demo_enabled:
            return self._real.open_vault_preset_offline(slot)
        return self.select_preset(slot)

    def clear_snaptone(self, slot: int) -> dict:
        if not self.demo_enabled:
            return self._real.clear_snaptone(slot)
        s = max(0, min(9, int(slot)))
        self.list_snaptones()
        self._demo_snaptones.pop(s, None)
        return {"ok": True, "slot": s, "slots": self.list_snaptones()["slots"]}

    def get_backup_restore_status(self) -> dict:
        if not self.demo_enabled:
            return self._real.get_backup_restore_status()
        return dict(getattr(self, "_demo_restore_state", {
            "running": False, "done": False, "cancelled": False, "error": None,
            "backupId": "", "current": 0, "total": 0, "pct": 0, "currentLabel": "",
            "scenesRestored": 0, "errors": 0, "restoreScenes": True,
        }))

    def cancel_backup_restore(self) -> dict:
        if not self.demo_enabled:
            return self._real.cancel_backup_restore()
        st = self.get_backup_restore_status()
        st.update({"running": False, "cancelled": True})
        self._demo_restore_state = st
        return dict(st)

    def start_backup_restore_all(self, backup_id: str, restore_scenes: bool = True, bank_only: int | None = None) -> dict:
        if not self.demo_enabled:
            return self._real.start_backup_restore_all(backup_id, restore_scenes=restore_scenes, bank_only=bank_only)
        import zipfile
        kind, src_path = self._real._resolve_backup_source(backup_id)
        listed = self._real.list_backup_presets(backup_id)
        entries = list(listed.get("presets") or [])
        if bank_only is not None:
            b = int(bank_only)
            lo, hi = (b - 1) * 4, (b - 1) * 4 + 3
            entries = [e for e in entries if lo <= int(e.get("slot", -1)) <= hi]
        if not entries:
            raise ValueError("El backup seleccionado no contiene presets para restaurar.")
        zf_obj = zipfile.ZipFile(src_path, "r") if kind != "dir" else None
        scenes_restored = 0
        try:
            zf_names = {}
            if zf_obj is not None:
                for n in zf_obj.namelist():
                    zf_names[n] = n
                    zf_names.setdefault(os.path.basename(n), n)
            for idx_i, e in enumerate(entries):
                slot = max(0, min(255, int(e.get("slot", idx_i))))
                pf = str(e.get("prstFile") or "")
                if kind == "dir":
                    raw = open(os.path.join(src_path, os.path.basename(pf)), "rb").read()
                else:
                    member = zf_names.get(pf) or zf_names.get(os.path.basename(pf))
                    raw = zf_obj.read(member)
                doc = PresetDocument(raw)
                self._presets[slot] = doc
                self._names[str(slot)] = doc.name
                if slot == int(self._slot):
                    self._doc = PresetDocument(raw)
                if restore_scenes and e.get("hasScenes"):
                    scenes_restored += 1
        finally:
            if zf_obj is not None:
                zf_obj.close()
        total = len(entries)
        self._demo_restore_state = {
            "running": False,
            "done": True,
            "cancelled": False,
            "error": None,
            "backupId": os.path.basename(src_path),
            "current": total,
            "total": total,
            "pct": 100,
            "currentLabel": f"✓ Restaurados {total}/{total} presets" + (f" ({scenes_restored} con Escenas)" if scenes_restored else ""),
            "scenesRestored": scenes_restored,
            "errors": 0,
            "restoreScenes": bool(restore_scenes),
        }
        return dict(self._demo_restore_state)

    def sync_vault_from_device(self, *args, **kwargs) -> dict:
        if self.demo_enabled:
            raise RuntimeError("Desactivá el Modo Demostración antes de leer o respaldar una GP-200 real.")
        return self._real.sync_vault_from_device(*args, **kwargs)

    def vault_snapshot_globals(self, *args, **kwargs) -> dict:
        if self.demo_enabled:
            raise RuntimeError("Desactivá el Modo Demostración antes de guardar ajustes globales reales.")
        return self._real.vault_snapshot_globals(*args, **kwargs)

    def start_rig_restore(self, *args, **kwargs) -> dict:
        if self.demo_enabled:
            raise RuntimeError("Desactivá el Modo Demostración y conectá tu GP-200 real para restaurar un respaldo.")
        return self._real.start_rig_restore(*args, **kwargs)
