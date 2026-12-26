"""MX42/MX43 Catalog & NAM A2 Lite codec matching Goaltoday's GP200_Custom_Editor."""
import hashlib
import json
import math
import os
import re
import struct

from .protocol import crc32_bytes

MODULES = ["PRE", "WAH", "DST", "AMP", "NR", "CAB", "EQ", "MOD", "DLY", "RVB", "VOL"]
FAMILIES = MODULES + ["NAM"]

# Authentic Valeton GP-200 hardware V1.8.2/MX42 CAB ordinal order (confirmed via MXE1 cab_map 3/1).
# Baking this as default ensures Offline Mode, Android catalog.js, and USB-OTG match real hardware 1:1.
DEFAULT_GP200_CAB_ORDER = [
    0x0A000000, 0x0A000001, 0x0A000002, 0x0A000014, 0x0A00000B, 0x0A000003, 0x0A000004, 0x0A000012,
    0x0A00001B, 0x0A000016, 0x0A00001E, 0x0A000011, 0x0A00000E, 0x0A000013, 0x0A00001F, 0x0A000020,
    0x0A000021, 0x0A000022, 0x0A000030, 0x0A00002B, 0x0A000008, 0x0A00000F, 0x0A000005, 0x0A000006,
    0x0A000007, 0x0A000010, 0x0A00000A, 0x0A00000D, 0x0A000024, 0x0A000009, 0x0A000019, 0x0A00000C,
    0x0A000015, 0x0A000017, 0x0A000018, 0x0A00001A, 0x0A00001C, 0x0A00001D, 0x0A000023, 0x0A000025,
    0x0A000026, 0x0A000027, 0x0A000028, 0x0A000029, 0x0A00002A, 0x0A00002C, 0x0A00002D, 0x0A00002E,
    0x0A00002F, 0x0A000031, 0x0A000032, 0x0A000037, 0x0A000033, 0x0A000039, 0x0A000035, 0x0A000036,
    0x0A000034, 0x0A000038, 0x0A00003B, 0x0A00003A, 0x0A00003C, 0x0A00003D, 0x0A00003E, 0x0A00003F,
    0x0A000040, 0x0A000041, 0x0A000042, 0x0A000043, 0x0A000044, 0x0A000045,
    0x0A100000, 0x0A100001, 0x0A100002, 0x0A100003, 0x0A100004, 0x0A100005, 0x0A100006, 0x0A100007,
    0x0A100008, 0x0A100009, 0x0A10000A, 0x0A10000B, 0x0A10000C, 0x0A10000D, 0x0A10000E, 0x0A10000F,
    0x0A100010, 0x0A100011, 0x0A100012, 0x0A100013,
]

NAM_MAGIC = 0x314D414E  # "NAM1"
NAM_ARCH = 0x41324C31   # "A2L1"
NAM_RECORD_SIZE = 7552
NAM_HEADER_SIZE = 64
NAM_WEIGHT_COUNT = 1871
NAM_WEIGHT_BYTES = 7484
NAM_NAME_RE = re.compile(r"^[A-Za-z0-9 _-]{1,16}$")


class Mx42Catalog:
    def __init__(self, data_dir: str):
        self.data_dir = data_dir
        cat_path = os.path.join(data_dir, "mx42-catalog.json")
        nam_cfg_path = os.path.join(data_dir, "nam-a2-lite-config.json")
        with open(cat_path, "r", encoding="utf-8") as f:
            raw = json.load(f)
        with open(nam_cfg_path, "r", encoding="utf-8") as f:
            self.nam_canonical = json.load(f)

        self.counts: list[int] = list(raw["counts"])
        self.algorithms: dict[tuple[int, int], dict] = {}
        self.cab_templates: dict[int, dict] = {}
        self.cab_baseline: list[int] = []
        self.has_device_cab_map = False
        self.active_mod_profile: str = ""
        self.mod_overrides: dict[int, dict] = {}
        self.mod_extra_by_fam_ord: dict[tuple[int, int], tuple[int, dict]] = {}
        self.pre_32_mode: bool = False
        self.fxlab_generation: int = 0
        self.fxlab_by_id: dict[int, dict] = {}
        self.fxlab_by_slot: dict[tuple[int, int], dict | None] = {}
        self.nam_labels: list[str] = [f"NAM {i+1:02d} · vacío" for i in range(32)]
        self.nam_names_raw: list[str] = ["" for _ in range(32)]

        for a in raw["algorithms"]:
            fam = int(a["family"])
            ord_idx = int(a["ordinal"])
            entry = {
                "family": fam,
                "familyName": FAMILIES[fam],
                "ordinal": ord_idx,
                "nativeCode": int(a["nativeCode"]),
                "name": a["name"],
                "resourceName": a.get("resourceName", ""),
                "parameters": [
                    {
                        "slot": int(p["index"]),
                        "name": p["name"],
                        "min": float(p["min"]),
                        "max": float(p["max"]),
                        "step": float(p.get("step", 1.0) or 1.0),
                        "default": float(p["default"]),
                        "kind": p.get("kind", "Knob"),
                        "unit": p.get("unit", ""),
                        **(
                            {"syncSlot": int(p["attributes"]["bind"])}
                            if isinstance(p.get("attributes"), dict)
                            and p["attributes"].get("bind") not in (None, "")
                            and p["attributes"].get("SubType") != "Power"
                            and p.get("kind") != "Switch"
                            else {}
                        ),
                        "menus": [
                            {"name": m["Name"], "value": float(m["Value"])}
                            for m in p.get("menus", [])
                        ],
                    }
                    for p in a.get("parameters", [])
                ],
            }
            self.algorithms[(fam, ord_idx)] = entry

        self.cab_baseline = [self.algorithms[(5, i)]["nativeCode"] for i in range(self.counts[5])]
        for idx, cid in enumerate(self.cab_baseline):
            self.cab_templates[cid] = self.algorithms[(5, idx)]
        # Label User IR defaults clearly ("IR 01 · vacío" .. "IR 20 · vacío") before device connects
        for idx in range(20):
            cid = 0x0A100000 + idx
            if cid in self.cab_templates:
                self.cab_templates[cid]["name"] = f"IR {idx+1:02d} · vacío"
        # Apply authentic Valeton GP-200 hardware CAB order immediately as baseline
        self.apply_cab_map(DEFAULT_GP200_CAB_ORDER)
        self.has_device_cab_map = False

    def catalog_revision(self) -> str:
        """Short stable hash of dynamic catalog state (mod profile + PRE32 + FX Lab + CAB order/User IR + NAM)."""
        h = hashlib.sha1()
        h.update(self.active_mod_profile.encode("utf-8"))
        h.update(b"|1|" if self.has_device_cab_map else b"|0|")
        h.update(b"|P32|" if self.pre_32_mode else b"|P31|")
        h.update(f"|FXL{self.fxlab_generation}:{len(self.fxlab_by_id)}|".encode("utf-8"))
        for i in range(self.counts[5]):
            a = self.algorithms.get((5, i))
            if a:
                h.update(f"{a['nativeCode']}:{a['name']}|".encode("utf-8", errors="ignore"))
        for nm in self.nam_labels:
            h.update(f"{nm}|".encode("utf-8", errors="ignore"))
        return h.hexdigest()[:12]

    @staticmethod
    def _drop_tune_entry() -> dict:
        """Goaltoday Custom 0.8.4 native Drop Tune (PRE ordinal 31, nativeCode 0x0400F084, universal 0xE9000020)."""
        return {
            "family": 0,
            "familyName": "PRE",
            "ordinal": 31,
            "nativeCode": 0x0400F084,
            "name": "Drop Tune",
            "resourceName": "drop_tune",
            "parameters": [
                {"slot": 0, "name": "Drop", "min": 0.0, "max": 12.0, "step": 1.0, "default": 2.0, "kind": "Knob", "unit": "st", "menus": []},
                {"slot": 1, "name": "Tracking", "min": 0.0, "max": 100.0, "step": 1.0, "default": 75.0, "kind": "Knob", "unit": "", "menus": []},
                {"slot": 2, "name": "Tone", "min": 0.0, "max": 100.0, "step": 1.0, "default": 100.0, "kind": "Knob", "unit": "", "menus": []},
                {"slot": 3, "name": "Mix", "min": 0.0, "max": 100.0, "step": 1.0, "default": 100.0, "kind": "Knob", "unit": "", "menus": []},
            ],
        }

    def set_pre_32_mode(self, enabled: bool) -> None:
        """Enable or disable Goaltoday 0.8.4 32-model PRE profile (Drop Tune at ord 31, PRE NONE at ord 32)."""
        want = bool(enabled)
        self.pre_32_mode = want
        if want:
            self.algorithms[(0, 31)] = self._drop_tune_entry()
            self.counts[0] = 32
        else:
            self.algorithms.pop((0, 31), None)
            self.counts[0] = 31

    def set_fxlab_catalog(self, fxlab_data: dict | None) -> None:
        """Apply Goaltoday 0.8.4 FX Lab installed effects & disabled destinations to catalog."""
        if not isinstance(fxlab_data, dict) or not fxlab_data.get("supported"):
            self.fxlab_generation = 0
            self.fxlab_by_id = {}
            self.fxlab_by_slot = {}
            return
        self.fxlab_generation = int(fxlab_data.get("generation") or 0)
        self.fxlab_by_id = dict(fxlab_data.get("byId") or {})
        self.fxlab_by_slot = dict(fxlab_data.get("bySlot") or {})

    def resolve_ordinal(self, family: int, ordinal: int, native_code: int | None = None) -> int:
        """Prefer exact nativeCode match when provided so stale client caches can never pick the wrong CAB/FX."""
        if native_code is not None and int(native_code) > 0 and family != 11:
            nc = int(native_code)
            for i in range(self.counts[family]):
                a = self.algorithms.get((family, i))
                if a and int(a["nativeCode"]) == nc:
                    return i
        return int(ordinal)

    def apply_cab_map(self, ids: list[int]):
        if not ids or len(ids) > 256 or len(set(ids)) != len(ids):
            return
        if any(cid not in self.cab_templates for cid in ids):
            return
        for k in [k for k in self.algorithms if k[0] == 5]:
            del self.algorithms[k]
        for i, cid in enumerate(ids):
            entry = dict(self.cab_templates[cid])
            entry["ordinal"] = i
            self.algorithms[(5, i)] = entry
        self.counts[5] = len(ids)
        self.has_device_cab_map = True

    def set_nam_names(self, raw_names: list[str]):
        if len(raw_names) != 32:
            return
        self.nam_names_raw = list(raw_names)
        self.nam_labels = [
            f"NAM {i+1:02d} · {nm}" if nm else f"NAM {i+1:02d} · vacío"
            for i, nm in enumerate(raw_names)
        ]

    def set_user_ir_names(self, ir_slots: list[dict]):
        """Apply real User IR names read from GP-200 (0x1009) to CAB codes 0x0A100000..0x0A100013."""
        by_code = {}
        for info in ir_slots:
            idx = int(info["index"])
            if 0 <= idx < 20:
                code = 0x0A100000 + idx
                nm = (info.get("name") or "").strip()
                loaded = info.get("state", 1) == 0 and bool(nm)
                label = f"IR {idx+1:02d} · {nm}" if loaded else f"IR {idx+1:02d} · vacío"
                by_code[code] = label
        if not by_code:
            return
        for code, label in by_code.items():
            if code in self.cab_templates:
                self.cab_templates[code]["name"] = label
        for (fam, ord_idx), alg in self.algorithms.items():
            if fam == 5 and alg["nativeCode"] in by_code:
                alg["name"] = by_code[alg["nativeCode"]]

    def identity(self, physical_slot: int, code: int) -> dict:
        prefix = (code >> 24) & 0xFF
        # Goaltoday 0.8.4 FX Lab installed wire ID (0xEBxxxxxx)
        if prefix == 0xEB:
            fx = self.fxlab_by_id.get(code)
            if fx is not None:
                fam = int(fx["family"])
                return {
                    "slot": physical_slot,
                    "family": fam,
                    "familyName": FAMILIES[fam] if 0 <= fam < len(FAMILIES) else "FX",
                    "ordinal": int(fx["ordinal"]),
                    "code": code,
                    "isNone": False,
                    "known": True,
                    "fxLab": True,
                }
            return {
                "slot": physical_slot,
                "family": physical_slot,
                "familyName": FAMILIES[physical_slot],
                "ordinal": -1,
                "code": code,
                "isNone": False,
                "known": False,
                "fxLabMissing": True,
            }
        if prefix == 0xEA:
            ordinal = code & 0xFFFF
            ok = (code & 0xFFFF0000) == 0xEA0B0000 and ordinal <= 32
            return {
                "slot": physical_slot,
                "family": 11,
                "familyName": "NAM",
                "ordinal": ordinal,
                "code": code,
                "isNone": ok and ordinal == 32,
                "known": ok,
            }
        if 0xE5 <= prefix <= 0xE9:
            fam = (code >> 16) & 0x0F
            ordinal = code & 0xFFFF
            # Goaltoday 0.8.2 EQ universal swap: 0xE9060006 stays EQ NONE (ord 7), 0xE9060007 is Parametric EQ (ord 6)
            if fam == 6 and self.counts[6] == 7:
                if ordinal == 6:
                    ordinal = 7
                elif ordinal == 7:
                    ordinal = 6
            # Goaltoday 0.8.4 PRE 32-model universal swap: 0xE900001F stays PRE NONE (ord 32), 0xE9000020 is Drop Tune (ord 31)
            if fam == 0:
                if self.counts[0] == 32:
                    if ordinal == 31:
                        ordinal = 32
                    elif ordinal == 32:
                        ordinal = 31
                elif ordinal == 32:
                    # Offline/legacy file containing 0.8.4 universal Drop Tune (0xE9000020)
                    return {
                        "slot": physical_slot,
                        "family": 0,
                        "familyName": "PRE",
                        "ordinal": 31,
                        "code": code,
                        "isNone": False,
                        "known": True,
                    }
            has_ext = (fam, ordinal) in self.mod_extra_by_fam_ord
            ok = (code & 0x00F00000) == 0 and fam < 12 and (ordinal <= self.counts[fam] or has_ext)
            return {
                "slot": physical_slot,
                "family": fam,
                "familyName": FAMILIES[fam] if fam < 12 else "UNKNOWN",
                "ordinal": ordinal,
                "code": code,
                "isNone": ok and ordinal == self.counts[fam] and not has_ext,
                "known": ok,
            }
        # Goaltoday 0.8.4 native Drop Tune (0x0400F084) even when viewing offline .prst
        if code == 0x0400F084:
            return {
                "slot": physical_slot,
                "family": 0,
                "familyName": "PRE",
                "ordinal": 31,
                "code": code,
                "isNone": False,
                "known": True,
            }
        # Direct match against mod_overrides extended ordinals (e.g. GP Forge v12 GP MORELLO)
        ov_direct = self.mod_overrides.get(code)
        if ov_direct and isinstance(ov_direct.get("family"), int) and isinstance(ov_direct.get("ordinal"), int):
            ofam = int(ov_direct["family"])
            oord = int(ov_direct["ordinal"])
            if 0 <= ofam < len(FAMILIES) and (ofam, oord) not in self.algorithms:
                return {
                    "slot": physical_slot,
                    "family": ofam,
                    "familyName": FAMILIES[ofam],
                    "ordinal": oord,
                    "code": code,
                    "isNone": False,
                    "known": True,
                }
        for (fam, ord_idx), alg in self.algorithms.items():
            if fam == physical_slot and alg["nativeCode"] == code:
                return {
                    "slot": physical_slot,
                    "family": fam,
                    "familyName": FAMILIES[fam],
                    "ordinal": ord_idx,
                    "code": code,
                    "isNone": False,
                    "known": True,
                }
        # Cross-slot nativeCode match (supports GP-Snap Guests: Delays/Reverbs placed in any block)
        for (fam, ord_idx), alg in self.algorithms.items():
            if alg["nativeCode"] == code:
                return {
                    "slot": physical_slot,
                    "family": fam,
                    "familyName": FAMILIES[fam],
                    "ordinal": ord_idx,
                    "code": code,
                    "isNone": False,
                    "known": True,
                }
        return {
            "slot": physical_slot,
            "family": physical_slot,
            "familyName": FAMILIES[physical_slot],
            "ordinal": -1,
            "code": code,
            "isNone": False,
            "known": False,
        }

    def wire_code(self, physical_slot: int, family: int, ordinal: int) -> int:
        if not (0 <= physical_slot <= 10 and 0 <= family <= 11):
            raise ValueError("Slot o familia fuera de rango")
        # Goaltoday 0.8.4 FX Lab replacement overrides built-in wire ID on EVERY physical owner 0..10
        if (family, ordinal) in self.fxlab_by_slot:
            fx = self.fxlab_by_slot[(family, ordinal)]
            if fx is None:
                raise ValueError("Este efecto está deshabilitado por FX Lab en la GP-200.")
            return int(fx["id"])
        ext_entry = self.mod_extra_by_fam_ord.get((family, ordinal))
        if ext_entry is not None:
            if family == physical_slot:
                return int(ext_entry[0])
            return 0xE9000000 | (family << 16) | ordinal
        if not (0 <= ordinal <= self.counts[family]):
            raise ValueError("Ordinal fuera de rango")
        if family == 11:
            return 0xEA0B0000 | ordinal
        if family == physical_slot and ordinal < self.counts[family]:
            return self.algorithms[(family, ordinal)]["nativeCode"]
        # Goaltoday 0.8.2 EQ universal swap (6 <-> 7) & 0.8.4 PRE 32-model universal swap (31 <-> 32)
        ext_ord = ordinal
        if family == 6 and self.counts[6] == 7:
            if ordinal == 6:
                ext_ord = 7
            elif ordinal == 7:
                ext_ord = 6
        elif family == 0 and self.counts[0] == 32:
            if ordinal == 31:
                ext_ord = 32
            elif ordinal == 32:
                ext_ord = 31
        return 0xE9000000 | (family << 16) | ext_ord

    def load_gpforge_overlay(self, enabled: bool, gpf_ver: int = 0):
        """Enable or disable the GP Forge catalog overlay (refs/data/gpforge-catalog.json, up to v38 / 96 models + dup table)."""
        if not enabled:
            self.nam_3band_eq = False
            self.gpforge_dup = {}
            self.gpforge_ext = {}
            if self.active_mod_profile == "gpforge":
                self.apply_mod_profile("", None)
            return
        self.nam_3band_eq = bool(gpf_ver == 0 or gpf_ver >= 2022)
        fp = os.path.join(self.data_dir, "gpforge-catalog.json")
        if os.path.isfile(fp):
            with open(fp, "r", encoding="utf-8") as f:
                data = json.load(f)
            self.gpforge_dup = data.get("dup") or {}
            self.gpforge_ext = data.get("ext") or {}
            self.apply_mod_profile("gpforge", data)

    def _nam_params_for_active_fw(self, base_params: list[dict]) -> list[dict]:
        if not getattr(self, "nam_3band_eq", False):
            return base_params
        out = [dict(p) for p in base_params[:2]]
        if len(out) < 2:
            out = [
                {"slot": 0, "name": "Input", "min": 0.0, "max": 100.0, "step": 1.0, "default": 50.0, "kind": "Knob", "unit": "", "menus": []},
                {"slot": 1, "name": "Output", "min": 0.0, "max": 100.0, "step": 1.0, "default": 50.0, "kind": "Knob", "unit": "", "menus": []},
            ]
        for k, nm in enumerate(("Bass", "Middle", "Treble")):
            out.append({
                "slot": 2 + k,
                "name": nm,
                "min": -12.0,
                "max": 12.0,
                "step": 1.0,
                "default": 0.0,
                "kind": "Knob",
                "unit": "dB",
                "menus": [],
            })
        return out

    def apply_mod_profile(self, name: str, profile: dict | None):
        """Apply an optional third-party mod JSON effect/parameter overlay (e.g. GP Forge v12 / custom mods)."""
        self.active_mod_profile = str(name or "").strip() if profile else ""
        self.mod_overrides = {}
        self.mod_extra_by_fam_ord = {}
        if not isinstance(profile, dict):
            return
        for raw_code, spec in (profile.get("effects") or {}).items():
            try:
                cid = int(str(raw_code), 0)
            except Exception:
                continue
            if isinstance(spec, dict):
                self.mod_overrides[cid] = spec
                fam = spec.get("family")
                ord_i = spec.get("ordinal")
                if isinstance(fam, int) and isinstance(ord_i, int) and (fam, ord_i) not in self.algorithms:
                    self.mod_extra_by_fam_ord[(fam, ord_i)] = (cid, spec)

    def find_algorithm(self, physical_slot: int, code: int) -> dict | None:
        ident = self.identity(physical_slot, code)
        # Goaltoday 0.8.4 FX Lab installed effect (0xEBxxxxxx)
        if ident.get("fxLab"):
            fx = self.fxlab_by_id.get(code)
            if fx is not None:
                params = list(fx.get("parameters") or [])
                if physical_slot == 10:
                    params = [p for p in params if int(p.get("slot", 0)) < 13]
                return {
                    "family": int(fx["family"]),
                    "familyName": FAMILIES[int(fx["family"])],
                    "ordinal": int(fx["ordinal"]),
                    "nativeCode": code,
                    "code": code,
                    "name": str(fx["name"]),
                    "isNone": False,
                    "fxLab": True,
                    "fxLabKey": int(fx["targetKey"]),
                    "customModFx": True,
                    "parameters": params,
                }
        override = self.mod_overrides.get(code)
        if not ident["known"]:
            # Safe fallback for unknown effectCodes from third-party/future custom firmware mods
            fam = physical_slot if 0 <= physical_slot < len(FAMILIES) else 0
            params = (
                override.get("parameters")
                if override and isinstance(override.get("parameters"), list)
                else [
                    {"slot": i, "name": f"Param {i + 1}", "min": 0.0, "max": 100.0, "step": 1.0, "default": 50.0, "kind": "Knob", "unit": "", "menus": []}
                    for i in range(15)
                ]
            )
            return {
                "family": fam,
                "familyName": (override.get("familyName") if override else None) or FAMILIES[fam],
                "ordinal": -1,
                "code": code,
                "name": (
                    f"FX Lab faltante (0x{code:08X})"
                    if ident.get("fxLabMissing")
                    else ((override.get("name") if override else None) or f"Mod FX 0x{code:08X}")
                ),
                "isNone": False,
                "fxLabMissing": bool(ident.get("fxLabMissing")),
                "customModFx": True,
                "parameters": params,
            }
        fam = ident["family"]
        ord_idx = ident["ordinal"]
        if ident["isNone"]:
            return {
                "family": fam,
                "familyName": FAMILIES[fam],
                "ordinal": ord_idx,
                "code": code,
                "name": "NONE",
                "isNone": True,
                "parameters": [],
            }
        if fam == 0 and ord_idx == 31 and (0, 31) not in self.algorithms:
            base = self._drop_tune_entry()
            base["code"] = code
            base["isNone"] = False
            return base
        ext_entry = self.mod_extra_by_fam_ord.get((fam, ord_idx))
        if ext_entry is not None and (fam, ord_idx) not in self.algorithms:
            ext_cid, ext_spec = ext_entry
            return {
                "family": fam,
                "familyName": FAMILIES[fam],
                "ordinal": ord_idx,
                "nativeCode": ext_cid,
                "code": code,
                "name": str(ext_spec.get("name") or f"Mod FX 0x{ext_cid:08X}"),
                "isNone": False,
                "customModFx": True,
                "replaces": str(ext_spec.get("replaces") or ""),
                "parameters": ext_spec.get("parameters") or [],
            }
        base = dict(self.algorithms[(fam, ord_idx)])
        base["code"] = code
        base["isNone"] = False
        if fam == 11:
            base["name"] = self.nam_labels[ord_idx]
            base["parameters"] = self._nam_params_for_active_fw(base["parameters"])
        effective_override = override or self.mod_overrides.get(base["nativeCode"])
        if effective_override:
            if effective_override.get("name"):
                base["name"] = str(effective_override["name"])
            if isinstance(effective_override.get("parameters"), list) and effective_override["parameters"]:
                base["parameters"] = effective_override["parameters"]
            if effective_override.get("replaces"):
                base["replaces"] = str(effective_override["replaces"])
            base["customModFx"] = True
        return base

    def family_algorithms(self, physical_slot: int, family: int) -> list[dict]:
        out = []
        for i in range(self.counts[family] + 1):
            wc = self.wire_code(physical_slot, family, i)
            alg = self.find_algorithm(physical_slot, wc)
            if alg:
                out.append(alg)
        return out

    def export_families_summary(self) -> dict:
        """Compact catalog for frontend: families -> list of algorithms (name, ordinal, parameters)."""
        fams = []
        for f_idx, f_name in enumerate(FAMILIES):
            items = []
            for i in range(self.counts[f_idx]):
                if (f_idx, i) in self.fxlab_by_slot:
                    fx = self.fxlab_by_slot[(f_idx, i)]
                    if fx is None:
                        continue  # Hidden disabled FX Lab destination
                    items.append(
                        {
                            "ordinal": i,
                            "name": str(fx["name"]),
                            "nativeCode": int(fx["id"]),
                            "parameters": list(fx.get("parameters") or []),
                            "customModFx": True,
                            "fxLab": True,
                            "fxLabKey": int(fx["targetKey"]),
                            "replaces": str(self.algorithms[(f_idx, i)]["name"]),
                        }
                    )
                    continue
                a = self.algorithms[(f_idx, i)]
                ov = self.mod_overrides.get(a["nativeCode"])
                nm = self.nam_labels[i] if f_idx == 11 else (str(ov["name"]) if (ov and ov.get("name")) else a["name"])
                params = ov["parameters"] if (ov and isinstance(ov.get("parameters"), list) and ov["parameters"]) else a["parameters"]
                if f_idx == 11:
                    params = self._nam_params_for_active_fw(params)
                items.append(
                    {
                        "ordinal": i,
                        "name": nm,
                        "nativeCode": a["nativeCode"],
                        "parameters": params,
                        "customModFx": bool(ov),
                        "replaces": str(ov.get("replaces") or "") if ov else "",
                    }
                )
            # Append any mod-added extended ordinals beyond Stock counts (e.g. GP Forge v12 GP MORELLO)
            ext_items = sorted(
                [(oord, cid, spec) for (efam, oord), (cid, spec) in self.mod_extra_by_fam_ord.items() if efam == f_idx],
                key=lambda x: x[0],
            )
            for oord, cid, spec in ext_items:
                items.append(
                    {
                        "ordinal": oord,
                        "name": str(spec.get("name") or f"Mod FX 0x{cid:08X}"),
                        "nativeCode": cid,
                        "parameters": spec.get("parameters") or [],
                        "customModFx": True,
                        "replaces": str(spec.get("replaces") or ""),
                    }
                )
            items.append(
                {
                    "ordinal": self.counts[f_idx],
                    "name": "NONE",
                    "nativeCode": 0,
                    "isNone": True,
                    "parameters": [],
                }
            )
            fams.append({"id": f_idx, "name": f_name, "algorithms": items})
        return {
            "families": fams,
            "modules": MODULES,
            "activeModProfile": self.active_mod_profile,
            "catalogRevision": self.catalog_revision(),
            "nam3BandEq": bool(getattr(self, "nam_3band_eq", False)),
            "gpforgeDup": getattr(self, "gpforge_dup", None) or {},
            "gpforgeExt": getattr(self, "gpforge_ext", None) or {},
        }

    # --- NAM A2 Lite validation & binary encoding (exact port of A2LiteModel.cs + Mx42NamCodec.cs) ---
    def parse_nam_a2_lite(self, raw_json: bytes | str) -> bytes:
        if isinstance(raw_json, bytes):
            if not (1 <= len(raw_json) <= 8 * 1024 * 1024):
                raise ValueError("El archivo .nam debe pesar entre 1 byte y 8 MiB.")
            doc = json.loads(raw_json.decode("utf-8"))
        else:
            doc = json.loads(raw_json)

        def try_model(model: dict):
            if not isinstance(model, dict):
                return None
            if model.get("architecture") != "WaveNet":
                return None
            sr = model.get("sample_rate")
            if not isinstance(sr, (int, float)) or float(sr) != 48000.0:
                return None
            cfg = model.get("config")
            if not isinstance(cfg, dict) or "head_scale" not in cfg:
                return None
            if len(cfg) != len(self.nam_canonical) + 1:
                return None
            for k, expected_v in self.nam_canonical.items():
                if k not in cfg or cfg[k] != expected_v:
                    return None
            hs = cfg["head_scale"]
            if not isinstance(hs, (int, float)) or not math.isfinite(hs) or hs <= 0:
                return None
            weights = model.get("weights")
            if not isinstance(weights, list) or len(weights) != NAM_WEIGHT_COUNT:
                return None
            arr = []
            for w in weights:
                if not isinstance(w, (int, float)) or not math.isfinite(w):
                    return None
                arr.append(float(w))
            if arr[-1] <= 0 or abs(float(hs) - arr[-1]) > 1e-6 * max(abs(float(hs)), abs(arr[-1])):
                return None
            return arr

        candidates = []
        if doc.get("architecture") == "SlimmableContainer":
            subs = doc.get("config", {}).get("submodels", [])
            if isinstance(subs, list):
                for child in subs:
                    if isinstance(child, dict) and "model" in child:
                        cand = try_model(child["model"])
                        if cand is not None:
                            candidates.append(cand)
        else:
            cand = try_model(doc)
            if cand is not None:
                candidates.append(cand)

        if len(candidates) != 1:
            raise ValueError(
                "El archivo .nam debe ser un modelo WaveNet A2 Lite a 48 kHz (1871 pesos). "
                "Los modelos Standard/Feather/Nano grandes no entran nativamente en el bloque NAM A2 Lite."
            )

        w = candidates[0]
        ordered: list[float] = list(w[:3])
        at = 3
        for layer in range(23):
            k = 15 if layer in (14, 15) else 6
            for t in range(k):
                for i in range(3):
                    for o in range(3):
                        ordered.append(w[at + (o * 3 + i) * k + t])
            at += 9 * k
            ordered.extend(w[at : at + 6])
            for i in range(3):
                for o in range(3):
                    ordered.append(w[at + 6 + o * 3 + i])
            ordered.extend(w[at + 15 : at + 18])
            at += 18
        for t in range(16):
            for i in range(3):
                ordered.append(w[at + i * 16 + t])
        ordered.extend(w[at + 48 :])
        if len(ordered) != NAM_WEIGHT_COUNT:
            raise ValueError("Error interno de layout de pesos NAM.")
        return struct.pack(f"<{NAM_WEIGHT_COUNT}f", *ordered)

    @staticmethod
    def build_nam_record(slot: int, name: str, weights_bytes: bytes) -> bytes:
        if not (0 <= slot <= 31):
            raise ValueError("Slot NAM fuera de rango (0..31).")
        clean_name = name.strip()
        if not NAM_NAME_RE.match(clean_name):
            raise ValueError("El nombre NAM debe tener 1–16 caracteres ASCII (letras, números, espacios, _ o -).")
        if len(weights_bytes) != NAM_WEIGHT_BYTES:
            raise ValueError("Longitud de pesos NAM inválida.")
        rec = bytearray(NAM_RECORD_SIZE)
        struct.pack_into("<IIII", rec, 0, NAM_MAGIC, slot, crc32_bytes(weights_bytes), NAM_ARCH)
        name_b = clean_name.encode("ascii")
        rec[16 : 16 + len(name_b)] = name_b
        rec[NAM_HEADER_SIZE : NAM_HEADER_SIZE + NAM_WEIGHT_BYTES] = weights_bytes
        return bytes(rec)

    @staticmethod
    def rename_nam_record(original_record: bytes, slot: int, new_name: str) -> bytes:
        if not (0 <= slot <= 31):
            raise ValueError("Slot NAM fuera de rango (0..31).")
        clean_name = new_name.strip()
        if not NAM_NAME_RE.match(clean_name):
            raise ValueError("El nombre NAM debe tener 1–16 caracteres ASCII (letras, números, espacios, _ o -).")
        if len(original_record) != NAM_RECORD_SIZE:
            raise ValueError("Registro NAM de tamaño inválido.")
        magic, sl, w_crc, arch = struct.unpack_from("<IIII", original_record, 0)
        if magic != NAM_MAGIC or sl != slot or arch != NAM_ARCH:
            raise ValueError("El registro NAM en la GP-200 está vacío o no coincide con el slot.")
        weights = original_record[NAM_HEADER_SIZE : NAM_HEADER_SIZE + NAM_WEIGHT_BYTES]
        if crc32_bytes(weights) != w_crc:
            raise ValueError("El CRC de los pesos del NAM original no coincide; no se renombró por seguridad.")
        renamed = bytearray(original_record)
        renamed[16:48] = b"\x00" * 32
        name_b = clean_name.encode("ascii")
        renamed[16 : 16 + len(name_b)] = name_b
        return bytes(renamed)

    @staticmethod
    def parse_nam_header(header: bytes, slot: int) -> str:
        if len(header) != NAM_HEADER_SIZE:
            raise ValueError("Cabecera NAM de longitud inválida.")
        if all(b == 0 for b in header):
            return ""
        magic, sl, _, arch = struct.unpack_from("<IIII", header, 0)
        if magic != NAM_MAGIC or sl != slot or arch != NAM_ARCH:
            raise ValueError("Cabecera NAM incompatible.")
        raw = header[16:48]
        end = raw.find(0)
        if end < 1 or end > 16:
            return raw.split(b"\x00")[0].decode("ascii", errors="replace")
        return raw[:end].decode("ascii", errors="replace")
