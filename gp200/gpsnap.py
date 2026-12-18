"""GP-Snap (Groove Gurus) USB-MIDI 0x200C service client & GSP1 firmware patcher.

Protocol & patch format based on the GPL-3.0 open-source GrooveGurus/gp-snap
specification. Zero firmware images are redistributed: GSP1 patches are fetched
from GrooveGurus/gp-snap and applied locally onto the user's unmodified
Valeton GP-200 V1.8.2 firmware with double SHA-256 verification.
"""
from __future__ import annotations

import hashlib
import json
import os
import struct
import time
import urllib.request

from .netsec import safe_urlopen
import zlib

from .protocol import encode_frames

SERVICE_TYPE = 0x200C
SERVICE_MAGIC = 0x4747  # "GG"
SERVICE_VERSION = 1
SERVICE_HEADER = 12
RECORD_CHUNK = 1020

OP_HELLO = 0x00
OP_SCENE_LIST = 0x10
OP_SCENE_READ = 0x11
OP_SCENE_WRITE = 0x12
OP_SCENE_DELETE = 0x13
OP_SETTINGS_READ = 0x20
OP_SETTINGS_WRITE = 0x21
OP_GUESTS = 0x30
OP_NOTIFY = 0x40

FEATURE_BITS = {
    "HELLO": 1 << 0,
    "SCENES_READ": 1 << 1,
    "SCENES_WRITE": 1 << 2,
    "SETTINGS_READ": 1 << 3,
    "GUESTS": 1 << 4,
    "NOTIFY": 1 << 5,
    "SETTINGS_WRITE": 1 << 6,
}

# GP-Snap MIDI CC map (official GrooveGurus/gp-snap docs)
CC_SCENE_A = 80
CC_SCENE_B = 81
CC_SCENE_C = 82
CC_SCENE_D = 83
CC_SCENE_MODE = 84
CC_DELETE_A = 87
CC_CTRL_1 = 69

GPSNAP_RAW_BASE = "https://raw.githubusercontent.com/GrooveGurus/gp-snap/main"
GPSNAP_VERSIONS_URL = f"{GPSNAP_RAW_BASE}/versions.json"
UA = "Live-Studio/2.0.0 (GPL-3.0)"

SCENE_MAGIC = b"GPSC"
SCENE_RECORD_MAX = 0x54C
SCENE_COUNT = 4
SCENE_NAME_LEN = 16
RESERVE_BLOCKS = {0, 3, 5}
F_MASK, F_VOLUME, F_BPM, F_RESERVE, F_PRE2, F_CTRL = 1, 2, 4, 8, 16, 64
P2_EXISTS, P2_ENABLED = 1, 2
TAP_TEMPO_MODES = ("preset", "global", "disabled")

_seq_counter = 1
_catalog_cache: tuple[float, dict | None] = (0.0, None)


def _next_seq() -> int:
    global _seq_counter
    _seq_counter = (_seq_counter + 1) & 0xFFFF
    if _seq_counter == 0:
        _seq_counter = 1
    return _seq_counter


def _ascii(raw: bytes) -> str:
    z = raw.find(0)
    if z >= 0:
        raw = raw[:z]
    return raw.decode("ascii", errors="replace").strip()


def _crc32(data: bytes) -> int:
    return zlib.crc32(data) & 0xFFFFFFFF


# ==================== 0x200C TLV SERVICE CLIENT ====================

def _mod_request(midi, op: int, arg: int = 0, payload: bytes = b"", timeout: float = 0.8) -> tuple[int, int, bytes]:
    """Send a single 0x200C GrooveGurus mod service query and return (status, arg, payload)."""
    seq = _next_seq()
    hdr = struct.pack("<HBBHHI", SERVICE_MAGIC, SERVICE_VERSION, op, seq, 0, arg & 0xFFFFFFFF)
    body = hdr + payload
    frames = encode_frames(0x11, [(SERVICE_TYPE, body)])

    def match(recs):
        for rtype, rdata in recs:
            if rtype == SERVICE_TYPE and len(rdata) >= SERVICE_HEADER:
                magic, _ver, rop, rseq, _st, _rarg = struct.unpack_from("<HBBHHI", rdata, 0)
                if magic == SERVICE_MAGIC and rop == op and rseq == seq:
                    return True
        return False

    recs = midi.exchange_frames(frames, match_fn=match, timeout=timeout)
    for rtype, rdata in recs:
        if rtype == SERVICE_TYPE and len(rdata) >= SERVICE_HEADER:
            magic, _ver, rop, rseq, st, rarg = struct.unpack_from("<HBBHHI", rdata, 0)
            if magic == SERVICE_MAGIC and rop == op and rseq == seq:
                return st, rarg, rdata[SERVICE_HEADER:]
    raise TimeoutError("GP-Snap no respondió al servicio 0x200C.")


def probe_hello(midi, timeout: float = 0.38) -> dict | None:
    """Safely probe for GP-Snap (Groove Gurus). Returns HELLO dict or None on Stock/other firmwares."""
    try:
        st, _, p = _mod_request(midi, OP_HELLO, timeout=timeout)
        if st != 0 or len(p) < 28:
            return None
        features = struct.unpack_from("<I", p, 16)[0]
        return {
            "name": _ascii(p[0:8]) or "GP-Snap",
            "letter": chr(p[8]) if 32 <= p[8] < 127 else "",
            "version": f"{p[9]}.{p[10]}.{p[11]}",
            "firmwareTag": _ascii(p[12:16]),
            "features": features,
            "has": {k: bool(features & bit) for k, bit in FEATURE_BITS.items()},
            "scenes": {"used": p[20], "free": p[21], "total": p[22]},
            "maxRecord": struct.unpack_from("<H", p, 24)[0],
            "maxFormat": struct.unpack_from("<H", p, 26)[0],
        }
    except Exception:
        return None


def read_settings(midi) -> dict | None:
    """Read GP-Snap GPAJ settings record (tapTempo: preset | global | disabled)."""
    try:
        st, _, p = _mod_request(midi, OP_SETTINGS_READ, timeout=0.6)
        if st != 0 or len(p) < 24:
            return None
        size = struct.unpack_from("<H", p, 0)[0]
        raw = p[4 : 4 + size]
        if len(raw) < 20 or raw[:4] != b"GPAJ":
            return None
        if _crc32(raw[16:20]) != struct.unpack_from("<I", raw, 12)[0]:
            return None
        tap_idx = raw[16]
        return {"tapTempo": TAP_TEMPO_MODES[tap_idx] if tap_idx < len(TAP_TEMPO_MODES) else "preset"}
    except Exception:
        return None


def write_settings(midi, tap_tempo: str) -> dict:
    if tap_tempo not in TAP_TEMPO_MODES:
        raise ValueError(f"tapTempo inválido: {tap_tempo}")
    tap_idx = TAP_TEMPO_MODES.index(tap_tempo)
    body = bytes([tap_idx, 0, 0, 0])
    rec = b"GPAJ" + struct.pack("<HHHI", 1, 0, 4, _crc32(body)) + body
    payload = struct.pack("<HH", len(rec), 0) + rec
    st, _, _ = _mod_request(midi, OP_SETTINGS_WRITE, arg=0, payload=payload, timeout=1.0)
    if st != 0:
        raise IOError(f"GP-Snap rechazó escribir ajustes (status={st}).")
    return {"tapTempo": tap_tempo}


GUEST_DEST_BLOCKS = (0, 2, 6, 7, 8, 9)  # PRE, DST, EQ, MOD, DLY, RVB


def decode_notify(rdata: bytes) -> dict | None:
    """Decode an unsolicited 0x200C OP_NOTIFY (0x40) record from a GP-Snap pedal."""
    if len(rdata) < SERVICE_HEADER + 8:
        return None
    magic, _ver, op, _seq, _st, _arg = struct.unpack_from("<HBBHHI", rdata, 0)
    if magic != SERVICE_MAGIC or op != OP_NOTIFY:
        return None
    p = rdata[SERVICE_HEADER:]
    events, sc_mode, act_sc, saved_mask = p[0], p[1], p[2], p[3]
    slot, owner = struct.unpack_from("<HH", p, 4)
    return {
        "events": events,
        "sceneMode": sc_mode == 1,
        "activeScene": None if act_sc == 0xFF else int(act_sc),
        "savedScenes": saved_mask,
        "slot": slot,
        "owner": owner,
    }


def read_all_guests_by_block(midi) -> dict[int, list[dict]]:
    """Query OP_GUESTS for all 6 guest-capable destination blocks (PRE, DST, EQ, MOD, DLY, RVB)."""
    by_blk: dict[int, list[dict]] = {}
    for blk in GUEST_DEST_BLOCKS:
        by_blk[blk] = read_guests(midi, block=blk)
    return by_blk


def read_guests(midi, block: int = 0) -> list[dict]:
    try:
        st, _, p = _mod_request(midi, OP_GUESTS, arg=int(block), timeout=0.6)
        if st != 0 or len(p) < 4:
            return []
        count = p[0]
        out = []
        for i in range(count):
            off = 4 + 8 * i
            if off + 8 > len(p):
                break
            fxid, from_blk, from_pos, slice_kb = struct.unpack_from("<IBBH", p, off)
            out.append({"fxid": fxid, "fromBlock": from_blk, "fromPos": from_pos, "sliceKb": slice_kb})
        return out
    except Exception:
        return []


def read_scene_list(midi) -> dict:
    """Query OP_SCENE_LIST (0x10): returns {free, total, records: [{owner, slot, index, format, scenes, size}]}."""
    st, _, p = _mod_request(midi, OP_SCENE_LIST, timeout=0.8)
    if st != 0 or len(p) < 4:
        return {"free": 0, "total": 42, "records": []}
    n, free_cnt, total_cnt = p[0], p[1], p[2]
    recs = []
    for i in range(n):
        off = 4 + 12 * i
        if off + 12 > len(p):
            break
        owner, slot, idx, fmt, sc_mask, sz = struct.unpack_from("<HHBBBH", p, off)
        recs.append({
            "owner": owner,
            "slot": None if slot == 0xFFFF else slot,
            "index": idx,
            "format": fmt,
            "scenesMask": sc_mask,
            "size": sz,
        })
    return {"free": free_cnt, "total": total_cnt, "records": recs}


def read_scene_record_raw(midi, slot_index: int) -> tuple[int, bytes | None]:
    """Read raw GPSC scene record bytes for preset slot 0..255. Returns (owner_id, raw_bytes_or_None)."""
    slot = int(slot_index) & 0xFF
    out = bytearray()
    total = None
    owner_ref = slot + 2
    offset = 0
    while True:
        st, _, p = _mod_request(midi, OP_SCENE_READ, arg=(slot & 0xFFFF) | ((offset & 0xFFFF) << 16), timeout=0.8)
        if st != 0 or len(p) < 4:
            return owner_ref, None
        size, ref = struct.unpack_from("<HH", p, 0)
        if ref >= 2:
            owner_ref = ref
        chunk = p[4:]
        if size == 0:
            return owner_ref, None
        if total is None:
            total = size
        out.extend(chunk)
        offset = len(out)
        if offset >= total or not chunk:
            break
    return owner_ref, bytes(out[:total])


def write_scene_record_raw(midi, slot_index: int, raw: bytes) -> None:
    slot = int(slot_index) & 0xFF
    total = len(raw)
    if total > SCENE_RECORD_MAX:
        raise ValueError(f"Registro GPSC excede {SCENE_RECORD_MAX} bytes.")
    for attempt in range(5):
        busy = False
        for off in range(0, total, RECORD_CHUNK):
            chunk = raw[off : off + RECORD_CHUNK]
            payload = struct.pack("<HH", total, 0) + chunk
            st, _, _ = _mod_request(midi, OP_SCENE_WRITE, arg=(slot & 0xFFFF) | ((off & 0xFFFF) << 16), payload=payload, timeout=1.5)
            if st == 3:  # BUSY: pedal settling/reloading scenes -> retry
                busy = True
                time.sleep(0.22)
                break
            if st != 0:
                raise IOError(f"GP-Snap rechazó guardar escena (status={st}).")
        if not busy:
            return
    raise IOError("GP-Snap estuvo ocupado (BUSY) al intentar guardar la escena. Reintentá en un segundo.")


def delete_scene_record(midi, slot_index: int) -> None:
    slot = int(slot_index) & 0xFF
    st, _, _ = _mod_request(midi, OP_SCENE_DELETE, arg=slot, timeout=1.0)
    if st != 0:
        raise IOError(f"GP-Snap rechazó borrar escenas (status={st}).")


def decode_scene_record(data: bytes) -> dict:
    """Decode GPSC format 1..4 scene record into Python dict."""
    if len(data) < 16 or data[:4] != SCENE_MAGIC:
        raise ValueError("No es un registro GPSC válido.")
    fmt, owner, size, present = struct.unpack_from("<HHHB", data, 4)
    crc = struct.unpack_from("<I", data, 12)[0]
    body = data[16 : 16 + size]
    if len(body) != size or _crc32(body) != crc:
        raise ValueError("Checksum GPSC inválido.")
    o = 0
    rec = {"format": fmt, "owner": owner, "scenes": [None, None, None, None], "pre2": None}
    reserves: dict[int, int] = {}
    if fmt >= 3:
        p2f = body[o]
        o += 1
        if p2f & P2_EXISTS:
            fxid = struct.unpack_from("<I", body, o)[0]
            o += 4
            params = list(struct.unpack_from("<15I", body, o))
            o += 60
            rec["pre2"] = {"fxid": fxid, "enabled": bool(p2f & P2_ENABLED), "params": params}
    if fmt >= 2:
        nres = body[o]
        o += 1
        for _ in range(nres):
            blk = body[o]
            fxid = struct.unpack_from("<I", body, o + 1)[0]
            o += 5
            reserves[blk] = fxid
    for k in range(SCENE_COUNT):
        if not ((present >> k) & 1):
            continue
        name = _ascii(body[o : o + SCENE_NAME_LEN]) or f"CENA {'ABCD'[k]}"
        o += SCENE_NAME_LEN
        flags, nparams = body[o], body[o + 1]
        o += 2
        sc = {"name": name, "mask": None, "volume": None, "bpm": None, "params": [], "reserve": {}, "pre2": None, "ctrl": None}
        if flags & F_MASK:
            sc["mask"] = struct.unpack_from("<H", body, o)[0]
            o += 2
        if flags & F_VOLUME:
            sc["volume"] = struct.unpack_from("<H", body, o)[0]
            o += 2
        if flags & F_BPM:
            sc["bpm"] = struct.unpack_from("<H", body, o)[0]
            o += 2
        for _ in range(nparams):
            blk, sl, bits = struct.unpack_from("<BBI", body, o)
            o += 6
            sc["params"].append({"block": blk, "slot": sl, "bits": bits})
        if flags & F_RESERVE:
            rmask = struct.unpack_from("<H", body, o)[0]
            o += 2
            for b in range(11):
                if (rmask >> b) & 1:
                    rparams = list(struct.unpack_from("<15I", body, o))
                    o += 60
                    sc["reserve"][b] = {"fxid": reserves[b], "params": rparams}
        if flags & F_PRE2:
            sc["pre2"] = body[o] == 1
            o += 1
        if flags & F_CTRL:
            sc["ctrl"] = list(struct.unpack_from("<4H", body, o))
            o += 8
        rec["scenes"][k] = sc
    return rec


def encode_scene_record(owner: int, scenes: list[dict | None], pre2: dict | None = None) -> bytes:
    """Encode Python scene dict into byte-exact GPSC format 1..4."""
    reserves: dict[int, int] = {}
    for s in scenes:
        if not s:
            continue
        for b, r in (s.get("reserve") or {}).items():
            reserves[int(b)] = int(r["fxid"])
    has_ctrl = any(s and s.get("ctrl") is not None for s in scenes[:SCENE_COUNT])
    has_p2 = bool(pre2) or any(s and s.get("pre2") is not None for s in scenes[:SCENE_COUNT])
    v3 = has_p2 or has_ctrl
    rblocks = sorted(reserves.keys())
    body = bytearray()
    if v3:
        if not pre2:
            body.append(0)
        else:
            body.append(P2_EXISTS | (P2_ENABLED if pre2.get("enabled") else 0))
            body.extend(struct.pack("<I15I", int(pre2["fxid"]), *[int(x) for x in pre2["params"]]))
    if rblocks or v3:
        body.append(len(rblocks))
        for b in rblocks:
            body.append(b)
            body.extend(struct.pack("<I", reserves[b]))
    present = 0
    for k in range(SCENE_COUNT):
        s = scenes[k] if k < len(scenes) else None
        if not s:
            continue
        params = sorted(s.get("params") or [], key=lambda x: (x["block"], x["slot"]))
        rb = sorted(int(b) for b in (s.get("reserve") or {}).keys())
        empty = (
            s.get("mask") is None
            and s.get("volume") is None
            and s.get("bpm") is None
            and not params
            and not rb
            and s.get("pre2") is None
            and s.get("ctrl") is None
        )
        if empty:
            continue
        nm = (s.get("name") or f"CENA {'ABCD'[k]}").encode("ascii", errors="replace")[:SCENE_NAME_LEN]
        body.extend(nm + b"\x00" * (SCENE_NAME_LEN - len(nm)))
        flags = (
            (F_MASK if s.get("mask") is not None else 0)
            | (F_VOLUME if s.get("volume") is not None else 0)
            | (F_BPM if s.get("bpm") is not None else 0)
            | (F_RESERVE if rb else 0)
            | (F_PRE2 if s.get("pre2") is not None else 0)
            | (F_CTRL if s.get("ctrl") is not None else 0)
        )
        body.append(flags)
        body.append(len(params))
        if flags & F_MASK:
            body.extend(struct.pack("<H", int(s["mask"]) & 0x7FF))
        if flags & F_VOLUME:
            body.extend(struct.pack("<H", int(s["volume"])))
        if flags & F_BPM:
            body.extend(struct.pack("<H", int(s["bpm"])))
        for p in params:
            body.extend(struct.pack("<BBI", int(p["block"]), int(p["slot"]), int(p["bits"]) & 0xFFFFFFFF))
        if flags & F_RESERVE:
            rmask = sum(1 << b for b in rb)
            body.extend(struct.pack("<H", rmask))
            for b in rb:
                r = s["reserve"].get(b) or s["reserve"].get(str(b))
                body.extend(struct.pack("<15I", *[int(x) for x in r["params"]]))
        if flags & F_PRE2:
            body.append(1 if s["pre2"] else 0)
        if flags & F_CTRL:
            body.extend(struct.pack("<4H", *[int(x) & 0x7FF for x in s["ctrl"]]))
        present |= 1 << k
    fmt = 4 if has_ctrl else (3 if v3 else (2 if rblocks else 1))
    bbytes = bytes(body)
    hdr = SCENE_MAGIC + struct.pack("<HHHBB", fmt, owner, len(bbytes), present, 0) + struct.pack("<I", _crc32(bbytes))
    return hdr + bbytes


# ==================== GSP1 OFFICIAL PATCHER (GrooveGurus/gp-snap) ====================

def fetch_gpsnap_catalog(force: bool = False) -> dict | None:
    """Fetch latest GP-Snap release metadata from GrooveGurus/gp-snap/versions.json."""
    global _catalog_cache
    now = time.monotonic()
    if not force and _catalog_cache[1] is not None and (now - _catalog_cache[0]) < 600:
        return _catalog_cache[1]
    try:
        req = urllib.request.Request(GPSNAP_VERSIONS_URL, headers={"User-Agent": UA})
        data = json.loads(safe_urlopen(req, timeout=8, max_bytes=512 * 1024, require_https=True).decode("utf-8", errors="replace"))
        versions = [v for v in (data.get("versions") or []) if not v.get("prerelease")]
        latest = versions[0] if versions else (data.get("versions") or [None])[0]
        if not latest:
            return None
        res = {
            "version": latest.get("version", "1.0.0"),
            "about": latest.get("about", "GP-Snap V1.8.2"),
            "date": latest.get("date", ""),
            "patchPath": latest.get("patch", ""),
            "patchUrl": f"{GPSNAP_RAW_BASE}/{latest.get('patch', '')}",
            "patchSha256": latest.get("patch_sha256", ""),
            "originalSha256": latest.get("original_sha256") or (data.get("original") or {}).get("sha256", ""),
            "packageSha256": latest.get("package_sha256", ""),
            "title": (latest.get("title") or {}).get("en", "GP-Snap (Groove Gurus)"),
        }
        _catalog_cache = (now, res)
        return res
    except Exception:
        return _catalog_cache[1]


def apply_gsp1_patch(official: bytes, patch: bytes) -> tuple[bytes, dict]:
    """Apply a GSP1 zlib binary patch to official Valeton V1.8.2 firmware with double SHA-256 check."""
    body = zlib.decompress(patch)
    if body[:4] != b"GSP1":
        raise ValueError("El archivo descargado no es un parche GSP1 válido.")
    (hdr_len,) = struct.unpack_from("<I", body, 4)
    header = json.loads(body[8 : 8 + hdr_len].decode("utf-8"))
    if header.get("format") != 1:
        raise ValueError(f"Formato de parche GSP1 no soportado ({header.get('format')}).")
    exp_orig = (header.get("original") or {}).get("sha256", "").lower()
    if exp_orig and hashlib.sha256(official).hexdigest().lower() != exp_orig:
        raise ValueError(
            "El firmware oficial base no coincide con el SHA-256 de Valeton V1.8.2 requerido por GP-Snap."
        )
    out = bytearray()
    i = 8 + hdr_len
    n = len(body)
    while i < n:
        op = body[i]
        if op == 0:  # COPY
            _, offset, size = struct.unpack_from("<BII", body, i)
            out += official[offset : offset + size]
            i += 9
        elif op == 1:  # DATA
            _, size = struct.unpack_from("<BI", body, i)
            out += body[i + 5 : i + 5 + size]
            i += 5 + size
        else:
            raise ValueError("Parche GSP1 corrupto.")
    exp_pkg = (header.get("package") or {}).get("sha256", "").lower()
    actual_pkg = hashlib.sha256(out).hexdigest().lower()
    if exp_pkg and actual_pkg != exp_pkg:
        raise ValueError("La verificación SHA-256 de la imagen GP-Snap generada falló; se abortó por seguridad.")
    return bytes(out), header


def build_latest_gpsnap_bin(progress_cb=None) -> tuple[bytes, str, dict]:
    """Fetch Valeton Stock V1.8.2 + GrooveGurus GP-Snap .patch, verify double SHA-256, save and return .bin."""
    from . import firmware as fw_mod

    if progress_cb:
        progress_cb("Consultando última versión oficial de GP-Snap (Groove Gurus)...")
    cat = fetch_gpsnap_catalog(force=True)
    if not cat or not cat.get("patchUrl"):
        raise RuntimeError("No se pudo obtener el catálogo de GrooveGurus/gp-snap desde GitHub.")

    os.makedirs(fw_mod.MOD_DIR, exist_ok=True)
    fname = f"gp-snap-{cat['version']}-V182.bin"
    out_path = os.path.join(fw_mod.MOD_DIR, fname)
    # Reuse already-built local GP-Snap image if SHA-256 matches official release
    exp_pkg = (cat.get("packageSha256") or "").lower()
    if exp_pkg and os.path.isfile(out_path):
        with open(out_path, "rb") as f:
            cached_raw = f.read()
        if hashlib.sha256(cached_raw).hexdigest().lower() == exp_pkg:
            if progress_cb:
                progress_cb(f"Imagen local verificada {fname} (SHA-256 coincide con release oficial).")
            return cached_raw, fname, {"about": cat.get("about", fname), "cached": True}

    if progress_cb:
        progress_cb("Obteniendo firmware Stock Valeton V1.8.2 base (sin modificar)...")
    stock_raw, _, _ = fw_mod.fetch_latest_stock_bin(progress_cb=progress_cb)

    if progress_cb:
        progress_cb(f"Descargando parche oficial GP-Snap v{cat['version']}...")
    req = urllib.request.Request(cat["patchUrl"], headers={"User-Agent": UA})
    patch_raw = safe_urlopen(req, timeout=25, max_bytes=8 * 1024 * 1024, require_https=True)
    if cat.get("patchSha256") and hashlib.sha256(patch_raw).hexdigest().lower() != cat["patchSha256"].lower():
        raise ValueError("El archivo .patch de GP-Snap no coincide con el SHA-256 oficial.")

    if progress_cb:
        progress_cb("Aplicando parche GSP1 y verificando SHA-256 bit a bit...")
    out_raw, header = apply_gsp1_patch(stock_raw, patch_raw)

    os.makedirs(fw_mod.MOD_DIR, exist_ok=True)
    fname = f"gp-snap-{cat['version']}-V182.bin"
    out_path = os.path.join(fw_mod.MOD_DIR, fname)
    with open(out_path, "wb") as f:
        f.write(out_raw)
    return out_raw, fname, header
