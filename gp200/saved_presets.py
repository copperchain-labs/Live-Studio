"""Unified Saved Presets library (Offline + Cloud + GP-200), smart param-hash sync detection & official-style Tags."""
from __future__ import annotations

import datetime
import hashlib
import json
import os
import re
import threading

from .paths import (
    CLOUD_PRESETS_DIR,
    OFFLINE_PRESETS_DIR,
    SAVED_PRESETS_DIR,
    VAULT_DIR,
    atomic_replace,
)
from .preset import PresetDocument

_LOCK = threading.RLock()
_INDEX_FILE = os.path.join(SAVED_PRESETS_DIR, "saved-index.json")

DEFAULT_TAGS = [
    "Clean",
    "Crunch",
    "Overdrive",
    "Distortion",
    "High Gain",
    "Lead",
    "Metal",
    "Rock",
    "Blues",
    "Funk",
    "Jazz",
    "Acoustic",
    "Ambient",
    "Worship",
    "Bass",
    "FX",
    "Favorito",
]

_FAM_NAMES = {
    0: "PRE", 1: "WAH", 2: "DST", 3: "AMP", 4: "NR", 5: "CAB",
    6: "EQ", 7: "MOD", 8: "DLY", 9: "RVB", 10: "VOL", 11: "NAM",
}


def slot_pos(slot: int) -> str:
    s = max(0, min(255, int(slot)))
    return f"{(s // 4) + 1:02d}-{'ABCD'[s % 4]}"


def sanitize_filename(name: str, fallback: str = "Preset") -> str:
    base = os.path.basename((name or "").strip())
    if base.lower().endswith(".prst"):
        base = base[:-5]
    safe = "".join(c if c.isalnum() or c in "._- " else "_" for c in base).strip(" ._")
    if not safe:
        safe = fallback
    return f"{safe[:80]}.prst"


def compute_prst_param_hash(raw_bytes: bytes) -> str:
    """Deterministic SHA-256 hash of canonical sound parameters (ignoring slot number & timestamps)."""
    doc = PresetDocument(raw_bytes)
    chain = list(doc.chain_order()) if hasattr(doc, "chain_order") else list(range(11))
    effects_sig = []
    for m in range(11):
        ef = doc.get_effect(m)
        params = [round(float(x), 3) for x in (ef.get("params") or [])]
        effects_sig.append({
            "m": m,
            "code": int(ef.get("code", 0)),
            "on": bool(ef.get("enabled", False)),
            "p": params,
        })
    canonical = {
        "name": str(doc.name or "").strip(),
        "vol": int(getattr(doc, "volume", 50)),
        "tempo": int(getattr(doc, "tempo", 120)),
        "chain": [int(x) for x in chain],
        "fx": effects_sig,
    }
    blob = json.dumps(canonical, separators=(",", ":"), sort_keys=True).encode("utf-8")
    return hashlib.sha256(blob).hexdigest()[:20]


def _extract_summary(raw_bytes: bytes, catalog=None) -> dict:
    doc = PresetDocument(raw_bytes)
    active_fams = []
    amp_name = ""
    for m in range(11):
        ef = doc.get_effect(m)
        if not ef.get("enabled"):
            continue
        code = int(ef.get("code", 0))
        fam = (code >> 24) & 0xFF
        if catalog is not None:
            try:
                info = catalog.describe_code(code)
                fn = info.get("familyName") or _FAM_NAMES.get(m, "")
                if fn and fn not in active_fams:
                    active_fams.append(fn)
                if m == 3 and not amp_name:
                    amp_name = info.get("name") or ""
                elif (code & 0xFFFF0000) == 0xEA0B0000 and not amp_name:
                    amp_name = info.get("name") or f"NAM {(code & 0xFF) + 1:02d}"
            except Exception:
                fn = _FAM_NAMES.get(m, "")
                if fn and fn not in active_fams:
                    active_fams.append(fn)
        else:
            fn = _FAM_NAMES.get(m, "")
            if fn and fn not in active_fams:
                active_fams.append(fn)
    return {
        "name": str(doc.name or "Preset").strip() or "Preset",
        "volume": int(getattr(doc, "volume", 50)),
        "tempo": int(getattr(doc, "tempo", 120)),
        "amp": amp_name,
        "activeFamilies": active_fams[:8],
        "paramHash": compute_prst_param_hash(raw_bytes),
    }


def _load_index() -> dict:
    os.makedirs(SAVED_PRESETS_DIR, exist_ok=True)
    if os.path.isfile(_INDEX_FILE):
        try:
            with open(_INDEX_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, dict):
                data.setdefault("files", {})
                data.setdefault("slotTags", {})
                data.setdefault("slotHashes", {})
                data.setdefault("customTags", [])
                return data
        except Exception:
            pass
    return {"migrated": False, "files": {}, "slotTags": {}, "slotHashes": {}, "customTags": []}


def _save_index(idx: dict) -> None:
    os.makedirs(SAVED_PRESETS_DIR, exist_ok=True)
    tmp = _INDEX_FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(idx, f, ensure_ascii=False, indent=2)
    atomic_replace(tmp, _INDEX_FILE)


def ensure_migrated() -> None:
    """Non-destructively copy any legacy offline/cloud/vault .prst files into unified SAVED_PRESETS_DIR."""
    with _LOCK:
        os.makedirs(SAVED_PRESETS_DIR, exist_ok=True)
        idx = _load_index()
        changed = False
        files_map = idx["files"]

        def _ingest(src_path: str, target_name: str, origin: str, extra: dict | None = None):
            nonlocal changed
            dst = os.path.join(SAVED_PRESETS_DIR, target_name)
            if os.path.isfile(dst) and target_name in files_map:
                return
            try:
                with open(src_path, "rb") as rf:
                    raw = rf.read()
                p_hash = compute_prst_param_hash(raw)
                if not os.path.isfile(dst):
                    with open(dst, "wb") as wf:
                        wf.write(raw)
                rec = files_map.get(target_name) or {}
                rec.setdefault("origin", origin)
                rec["paramHash"] = p_hash
                rec.setdefault("tags", [])
                rec.setdefault("updatedAt", datetime.datetime.now().isoformat(timespec="seconds"))
                if extra:
                    for k, v in extra.items():
                        if v is not None and k not in rec:
                            rec[k] = v
                files_map[target_name] = rec
                changed = True
            except Exception:
                pass

        # 1. Offline presets
        if os.path.isdir(OFFLINE_PRESETS_DIR):
            for fn in sorted(os.listdir(OFFLINE_PRESETS_DIR)):
                if fn.lower().endswith(".prst"):
                    _ingest(os.path.join(OFFLINE_PRESETS_DIR, fn), fn, "offline")

        # 2. Cloud downloads
        if os.path.isdir(CLOUD_PRESETS_DIR):
            for fn in sorted(os.listdir(CLOUD_PRESETS_DIR)):
                if not fn.lower().endswith(".prst"):
                    continue
                meta_extra = {}
                sc_path = os.path.join(CLOUD_PRESETS_DIR, fn + ".meta.json")
                if os.path.isfile(sc_path):
                    try:
                        with open(sc_path, "r", encoding="utf-8") as mf:
                            sm = json.load(mf)
                        meta_extra["artist"] = sm.get("artist") or ""
                        meta_extra["sourceLabel"] = sm.get("sourceLabel") or sm.get("source") or "Nube"
                        meta_extra["title"] = sm.get("title") or ""
                    except Exception:
                        pass
                target = fn if fn not in files_map else f"cloud_{fn}"
                _ingest(os.path.join(CLOUD_PRESETS_DIR, fn), target, "cloud", meta_extra)

        # 3. Vault GP-200 synced presets
        vault_pdir = os.path.join(VAULT_DIR, "presets")
        vault_meta_file = os.path.join(VAULT_DIR, "vault-meta.json")
        v_names = {}
        if os.path.isfile(vault_meta_file):
            try:
                with open(vault_meta_file, "r", encoding="utf-8") as vf:
                    v_names = (json.load(vf).get("names") or {})
            except Exception:
                pass
        if os.path.isdir(vault_pdir):
            for fn in sorted(os.listdir(vault_pdir)):
                m = re.match(r"^(\d{3})\.prst$", fn)
                if not m:
                    continue
                slot = int(m.group(1))
                pos = slot_pos(slot)
                nm = str(v_names.get(str(slot)) or "").strip()
                safe_nm = "".join(c if c.isalnum() or c in " _-" else "_" for c in nm).strip() or f"Slot_{slot+1:03d}"
                target = f"GP200_{pos}_{safe_nm[:28]}.prst"
                # Avoid re-importing if a gp200 record for this sourceSlot already exists
                if any(r.get("origin") == "gp200" and r.get("sourceSlot") == slot for r in files_map.values()):
                    continue
                src_p = os.path.join(vault_pdir, fn)
                try:
                    with open(src_p, "rb") as rf:
                        raw = rf.read()
                    h = compute_prst_param_hash(raw)
                    _ingest(src_p, target, "gp200", {"sourceSlot": slot, "syncedParamHash": h})
                    idx["slotHashes"][str(slot)] = h
                except Exception:
                    pass

        if not idx.get("migrated"):
            idx["migrated"] = True
            changed = True
        if changed:
            _save_index(idx)


def record_saved_preset(
    filename: str,
    raw_bytes: bytes,
    origin: str = "offline",
    source_slot: int | None = None,
    synced_to_device: bool = False,
    meta: dict | None = None,
) -> dict:
    """Save/update a .prst in the unified SAVED_PRESETS_DIR and update its index metadata."""
    with _LOCK:
        ensure_migrated()
        os.makedirs(SAVED_PRESETS_DIR, exist_ok=True)
        clean = sanitize_filename(filename)
        dst = os.path.join(SAVED_PRESETS_DIR, clean)
        with open(dst, "wb") as f:
            f.write(raw_bytes)
        p_hash = compute_prst_param_hash(raw_bytes)
        idx = _load_index()
        rec = idx["files"].get(clean) or {}
        # Preserve original origin unless explicitly upgrading
        if not rec.get("origin") or origin in ("cloud", "gp200"):
            rec["origin"] = origin
        rec["paramHash"] = p_hash
        rec["updatedAt"] = datetime.datetime.now().isoformat(timespec="seconds")
        rec.setdefault("tags", [])
        if source_slot is not None:
            rec["sourceSlot"] = int(source_slot)
            # Inherit any slot tags
            stags = idx["slotTags"].get(str(int(source_slot))) or []
            if stags and not rec["tags"]:
                rec["tags"] = list(stags)
        if synced_to_device:
            rec["syncedParamHash"] = p_hash
            if source_slot is not None:
                idx["slotHashes"][str(int(source_slot))] = p_hash
        if isinstance(meta, dict):
            for k in ("artist", "sourceLabel", "title", "source", "description", "pageUrl"):
                if meta.get(k):
                    rec[k] = str(meta[k])
        idx["files"][clean] = rec
        _save_index(idx)
        return {"filename": clean, "path": dst, "paramHash": p_hash, "meta": rec}


def record_gp200_slot_hash(slot: int, raw_bytes: bytes, sync_into_saved: bool = False, name: str = "") -> str:
    """Record live GP-200 slot parameter hash so sync status stays 100% accurate."""
    with _LOCK:
        h = compute_prst_param_hash(raw_bytes)
        idx = _load_index()
        idx["slotHashes"][str(int(slot))] = h
        if sync_into_saved:
            # Update existing gp200 file for this slot or create one
            existing = next(
                (fn for fn, r in idx["files"].items() if r.get("origin") == "gp200" and r.get("sourceSlot") == int(slot)),
                None,
            )
            if existing:
                dst = os.path.join(SAVED_PRESETS_DIR, existing)
                with open(dst, "wb") as f:
                    f.write(raw_bytes)
                idx["files"][existing]["paramHash"] = h
                idx["files"][existing]["syncedParamHash"] = h
                idx["files"][existing]["updatedAt"] = datetime.datetime.now().isoformat(timespec="seconds")
            else:
                pos = slot_pos(slot)
                nm = name.strip() if name else PresetDocument(raw_bytes).name
                safe_nm = "".join(c if c.isalnum() or c in " _-" else "_" for c in nm).strip() or f"Slot_{slot+1:03d}"
                fn = sanitize_filename(f"GP200_{pos}_{safe_nm[:28]}")
                with open(os.path.join(SAVED_PRESETS_DIR, fn), "wb") as f:
                    f.write(raw_bytes)
                idx["files"][fn] = {
                    "origin": "gp200",
                    "sourceSlot": int(slot),
                    "paramHash": h,
                    "syncedParamHash": h,
                    "tags": list(idx["slotTags"].get(str(int(slot))) or []),
                    "updatedAt": datetime.datetime.now().isoformat(timespec="seconds"),
                }
        _save_index(idx)
        return h


def mark_uploaded_to_slot(filename: str, slot: int, raw_bytes: bytes | None = None) -> dict:
    with _LOCK:
        ensure_migrated()
        clean = os.path.basename(filename)
        idx = _load_index()
        rec = idx["files"].get(clean) or {"origin": "offline", "tags": []}
        if raw_bytes is not None:
            p_hash = compute_prst_param_hash(raw_bytes)
        else:
            fp = os.path.join(SAVED_PRESETS_DIR, clean)
            with open(fp, "rb") as f:
                p_hash = compute_prst_param_hash(f.read())
        rec["paramHash"] = p_hash
        rec["sourceSlot"] = int(slot)
        rec["syncedParamHash"] = p_hash
        rec["updatedAt"] = datetime.datetime.now().isoformat(timespec="seconds")
        idx["files"][clean] = rec
        idx["slotHashes"][str(int(slot))] = p_hash
        # Mirror preset tags onto slot tags
        if rec.get("tags"):
            idx["slotTags"][str(int(slot))] = list(rec["tags"])
        _save_index(idx)
        return rec


def delete_saved_preset(filename: str) -> bool:
    with _LOCK:
        ensure_migrated()
        clean = os.path.basename((filename or "").strip())
        if not clean:
            return False
        fp = os.path.join(SAVED_PRESETS_DIR, clean)
        removed = False
        if os.path.isfile(fp):
            os.remove(fp)
            removed = True
        # Also remove legacy offline/cloud copy if exact filename matches so it doesn't resurrect on next list
        for legacy_dir in (OFFLINE_PRESETS_DIR, CLOUD_PRESETS_DIR):
            lp = os.path.join(legacy_dir, clean)
            if os.path.isfile(lp):
                try:
                    os.remove(lp)
                except Exception:
                    pass
        idx = _load_index()
        if clean in idx["files"]:
            del idx["files"][clean]
            _save_index(idx)
            removed = True
        return removed


def set_tags(tags: list[str], filename: str | None = None, slot: int | None = None) -> dict:
    with _LOCK:
        ensure_migrated()
        clean_tags: list[str] = []
        seen = set()
        for t in (tags or []):
            s = re.sub(r"\s+", " ", str(t or "").strip())[:24]
            if not s or s.lower() in seen:
                continue
            seen.add(s.lower())
            clean_tags.append(s)
        idx = _load_index()
        default_low = {x.lower() for x in DEFAULT_TAGS}
        custom = list(idx.get("customTags") or [])
        custom_low = {x.lower() for x in custom}
        for t in clean_tags:
            if t.lower() not in default_low and t.lower() not in custom_low:
                custom.append(t)
                custom_low.add(t.lower())
        idx["customTags"] = custom[:60]

        if filename:
            fn = os.path.basename(filename)
            rec = idx["files"].setdefault(fn, {"origin": "offline", "tags": []})
            rec["tags"] = clean_tags
            if rec.get("sourceSlot") is not None:
                idx["slotTags"][str(int(rec["sourceSlot"]))] = clean_tags
        if slot is not None:
            s_key = str(max(0, min(255, int(slot))))
            idx["slotTags"][s_key] = clean_tags
            # Also sync tags to any GP-200 saved file bound to this slot
            for fn, rec in idx["files"].items():
                if rec.get("sourceSlot") == int(slot):
                    rec["tags"] = clean_tags
        _save_index(idx)
        return {
            "ok": True,
            "tags": clean_tags,
            "customTags": idx["customTags"],
            "slotTags": idx["slotTags"],
        }


def read_saved_prst_bytes(filename: str) -> tuple[str, bytes]:
    ensure_migrated()
    clean = os.path.basename((filename or "").strip())
    fp = os.path.join(SAVED_PRESETS_DIR, clean)
    if not os.path.isfile(fp):
        raise FileNotFoundError(f"Preset guardado no encontrado: {clean}")
    with open(fp, "rb") as f:
        return clean, f.read()


def list_saved_presets(device=None) -> dict:
    """Return unified saved presets list with live GP-200 sync detection and tags."""
    with _LOCK:
        ensure_migrated()
        idx = _load_index()
        files_map = idx["files"]
        slot_hashes = dict(idx.get("slotHashes") or {})
        slot_tags = dict(idx.get("slotTags") or {})

        connected = bool(device and getattr(device, "connected", False))
        catalog = getattr(device, "catalog", None) if device else None
        live_names: dict[int, str] = {}
        if connected and device is not None:
            # Record current active preset hash automatically!
            try:
                cur_doc = getattr(device, "last_preset", None)
                if cur_doc is not None and not getattr(device, "offline_mode", False):
                    c_slot = int(getattr(cur_doc, "index", 0))
                    c_hash = compute_prst_param_hash(cur_doc.to_bytes())
                    if slot_hashes.get(str(c_slot)) != c_hash:
                        slot_hashes[str(c_slot)] = c_hash
                        idx["slotHashes"][str(c_slot)] = c_hash
                        _save_index(idx)
            except Exception:
                pass
            try:
                raw_names = getattr(device, "preset_names_cache", None) or {}
                for k, v in raw_names.items():
                    live_names[int(k)] = str(v or "").strip()
            except Exception:
                pass

        # Reverse lookup hash -> slot for exact parameter match on pedal
        hash_to_slot: dict[str, int] = {}
        for sk, sh in slot_hashes.items():
            if sh and sh not in hash_to_slot:
                try:
                    hash_to_slot[sh] = int(sk)
                except Exception:
                    pass

        presets = []
        counts = {"all": 0, "offline": 0, "cloud": 0, "gp200": 0, "pending": 0}
        index_dirty = False

        for fn in sorted(os.listdir(SAVED_PRESETS_DIR)):
            if not fn.lower().endswith(".prst"):
                continue
            fp = os.path.join(SAVED_PRESETS_DIR, fn)
            if not os.path.isfile(fp):
                continue
            try:
                with open(fp, "rb") as f:
                    raw = f.read()
                st = os.stat(fp)
                summary = _extract_summary(raw, catalog=catalog)
            except Exception:
                continue

            rec = files_map.get(fn)
            if not rec:
                rec = {
                    "origin": "offline",
                    "paramHash": summary["paramHash"],
                    "tags": [],
                    "updatedAt": datetime.datetime.fromtimestamp(st.st_mtime).isoformat(timespec="seconds"),
                }
                files_map[fn] = rec
                index_dirty = True
            elif rec.get("paramHash") != summary["paramHash"]:
                rec["paramHash"] = summary["paramHash"]
                index_dirty = True

            origin = rec.get("origin") or "offline"
            if origin not in ("offline", "cloud", "gp200"):
                origin = "offline"
            src_slot = rec.get("sourceSlot")
            p_hash = summary["paramHash"]
            synced_hash = rec.get("syncedParamHash")
            tags = list(rec.get("tags") or [])
            if src_slot is not None and not tags and slot_tags.get(str(src_slot)):
                tags = list(slot_tags[str(src_slot)])

            # Compute exact GP-200 sync state!
            sync_state = "disconnected"
            sync_slot = src_slot
            if connected:
                if src_slot is not None:
                    live_h = slot_hashes.get(str(src_slot))
                    live_nm = live_names.get(int(src_slot))
                    expected_ref_hash = live_h or synced_hash
                    name_matches = (not live_nm) or (live_nm.strip().lower() == summary["name"].strip().lower())
                    if expected_ref_hash and p_hash == expected_ref_hash and name_matches:
                        sync_state = "loaded"
                    else:
                        sync_state = "modified"
                elif p_hash in hash_to_slot:
                    sync_state = "loaded"
                    sync_slot = hash_to_slot[p_hash]
                else:
                    sync_state = "new"

            needs_upload = connected and sync_state in ("new", "modified")
            counts["all"] += 1
            counts[origin] += 1
            if needs_upload:
                counts["pending"] += 1

            presets.append({
                "filename": fn,
                "name": summary["name"],
                "title": rec.get("title") or summary["name"],
                "artist": rec.get("artist") or "",
                "sourceLabel": rec.get("sourceLabel") or ("GP-200" if origin == "gp200" else ("Nube" if origin == "cloud" else "Offline")),
                "origin": origin,
                "sourceSlot": src_slot,
                "sourcePosition": slot_pos(src_slot) if src_slot is not None else "",
                "syncState": sync_state,
                "syncSlot": sync_slot,
                "syncPosition": slot_pos(sync_slot) if sync_slot is not None else "",
                "needsUpload": needs_upload,
                "tags": tags,
                "volume": summary["volume"],
                "tempo": summary["tempo"],
                "amp": summary["amp"],
                "activeFamilies": summary["activeFamilies"],
                "size": st.st_size,
                "mtime": int(st.st_mtime),
                "updatedAt": rec.get("updatedAt") or "",
            })

        if index_dirty:
            _save_index(idx)

        # Sort: offline/cloud modified/recent first, gp200 ordered by slot if filtered or mtime
        presets.sort(key=lambda x: (
            0 if x["origin"] != "gp200" else 1,
            x["sourceSlot"] if (x["origin"] == "gp200" and x["sourceSlot"] is not None) else 999,
            -x["mtime"],
        ))
        return {
            "presets": presets,
            "dir": SAVED_PRESETS_DIR,
            "connected": connected,
            "counts": counts,
            "defaultTags": DEFAULT_TAGS,
            "customTags": idx.get("customTags") or [],
            "slotTags": slot_tags,
        }
