"""Native Linux ALSA rawmidi firmware updater for the Valeton GP-200.

Implements the sequential USB-MIDI SysEx bootloader protocol (F0 7E 48 ... F7)
against the GP-200 recovery bootloader (USB VID:PID 84EF:002B) directly via
Linux ALSA rawmidi (/dev/snd/midiC*D*) without Wine or ALSA Sequencer
fragmentation.

Safety guarantees:
- Strictly validates FRMW container magic, exact GP-200 product field (rejects
  GP-200LT / GP-200JR / foreign files), additive payload checksum, and 4
  non-overlapping sections.
- Supports both Valeton stock FRMW images (e.g. V1.8.2) and Goaltoday custom
  FRMW images (e.g. Custom 0.8) because both share the identical FRMW header
  checksum and 4-section layout.
- Read-only bootloader probe (F0 7E 48 01 F7) verifies connectivity and
  negotiated chunk size before any flash write is ever offered.
- Waits for explicit 0x7F ACK on every block and halts immediately on NAK
  (0x7E), global error (F0 7E 48 06 F7), or timeout (no blind retries).
- The GP-200 recovery bootloader resides below 0x20000 and cannot be overwritten
  by this protocol; holding the two upper-middle footswitches + PARA knob at
  power-on always re-enters 84EF:002B update mode.
"""

from __future__ import annotations

import collections
import datetime
import errno
import glob
import hashlib
import math
import os
import queue
import select
import struct
import sys
import threading
import time
from dataclasses import dataclass

VALETON_VID = "84ef"
PID_NORMAL = "002a"
PID_BOOTLOADER = "002b"

PREFIX = b"\xf0\x7e\x48"
PKT_IDENTITY_QUERY = b"\xf0\x7e\x48\x01\xf7"
PKT_ACK = b"\xf0\x7e\x48\x03\x7f\xf7"
PKT_SECTION_TERMINATOR = b"\xf0\x7e\x48\x05\x7b\xf7"
PKT_GLOBAL_ERROR = b"\xf0\x7e\x48\x06\xf7"
PKT_TERMINAL_QUERY = b"\xf0\x7e\x48\x07\xf7"
PKT_FINISH_REBOOT = b"\xf0\x7e\x48\x09\xf7"

# Official Valeton Normal-mode (84EF:002A) -> Bootloader (84EF:002B) entry frames
PKT_ENTER_BOOT_1 = bytes([
    0xF0, 0x21, 0x25, 0x7E, 0x47, 0x50, 0x2D, 0x32,
    0x12, 0x04, 0x00, 0x00, 0x00, 0x00, 0x00, 0x02,
    0x00, 0x00, 0x00, 0x00, 0x00, 0xF7,
])
PKT_ENTER_BOOT_2 = bytes([
    0xF0, 0x21, 0x25, 0x7E, 0x47, 0x50, 0x2D, 0x32,
    0x12, 0x12, 0x00, 0x20, 0x00, 0xF7,
])

# Native wire transfer order: (selector_byte, raw_FRMW_table_slot, label)
WIRE_SECTIONS = (
    (0x00, 0, "Sección 1/4 · Aplicación principal (0x00)"),
    (0x01, 2, "Sección 2/4 · Recursos / UI (0x01)"),
    (0x02, 3, "Sección 3/4 · Datos auxiliares (0x02)"),
    (0x10, 1, "Sección 4/4 · Banco DSP / Assets (0x10)"),
)

ANNOUNCEMENT_GAP_SEC = 0.035  # >= 30ms required after 0x0B announcement
ACTION_TIMEOUT_SEC = 10.0
MAX_FRMW_BYTES = 64 * 1024 * 1024
STOCK_182_SHA256 = "c368618773097b07c556c951eb10792f9d57be929323366648eb6e083d0d23af"
from .paths import FLASH_LOGS_DIR


# ---------------------------------------------------------------------------
# FRMW binary container validator & packet encoders
# ---------------------------------------------------------------------------

def _u16le(buf: bytes, off: int) -> int:
    return struct.unpack_from("<H", buf, off)[0]


def _u32le(buf: bytes, off: int) -> int:
    return struct.unpack_from("<I", buf, off)[0]


# Precomputed 256-entry LUTs for C-speed nibble encoding & safe-frame checks
_NIBBLE_PAIRS: tuple[bytes, ...] = tuple(bytes((b >> 4, b & 0x0F)) for b in range(256))
_HIGH_BIT_BYTES: bytes = bytes(range(0x80, 0x100))


def _encode_nibbles(data: bytes) -> bytes:
    return b"".join(map(_NIBBLE_PAIRS.__getitem__, data))


def _decode_nibbles(nibbles: bytes) -> bytes:
    if len(nibbles) % 2 != 0:
        raise ValueError("Cantidad impar de nibbles en respuesta del bootloader.")
    out = bytearray(len(nibbles) // 2)
    for i in range(0, len(nibbles), 2):
        hi, lo = nibbles[i], nibbles[i + 1]
        if hi > 15 or lo > 15:
            raise ValueError("Nibble fuera de rango (0..15) en respuesta del bootloader.")
        out[i // 2] = (hi << 4) | lo
    return bytes(out)


def build_section_request(selector: int) -> bytes:
    if selector not in (0x00, 0x01, 0x02, 0x10):
        raise ValueError(f"Selector de sección inválido: 0x{selector:02X}")
    return bytes([0xF0, 0x7E, 0x48, 0x7F, selector, 0xF7])


def build_descriptor(section_bytes: int, block_count: int) -> bytes:
    body = struct.pack(">II", section_bytes & 0xFFFFFFFF, block_count & 0xFFFFFFFF)
    return b"\xf0\x7e\x48\x02" + _encode_nibbles(body) + b"\xf7"


def build_block_packet(cursor: int, chunk_bytes: int, data: bytes) -> bytes:
    if not (1 <= chunk_bytes <= 255):
        raise ValueError(f"Tamaño de chunk inválido: {chunk_bytes}")
    dlen = len(data)
    if not (1 <= dlen <= chunk_bytes):
        raise ValueError(f"Bloque fuera de rango: {dlen} bytes (chunk={chunk_bytes})")
    padded = data if dlen == chunk_bytes else (data + (b"\xff" * (chunk_bytes - dlen)))
    nibbles = b"".join(map(_NIBBLE_PAIRS.__getitem__, padded))
    cksum = sum(nibbles) & 0xFF
    return b"".join((
        b"\xf0\x7e\x48\x04",
        bytes((cursor & 0x7F,)),
        nibbles,
        bytes((cksum >> 4, cksum & 0x0F, 0xF7)),
    ))


def is_safe_frame(raw: bytes) -> bool:
    if raw is PKT_ACK or raw == PKT_ACK:
        return True
    return (
        5 <= len(raw) <= 4096
        and raw[:3] == PREFIX
        and raw[-1] == 0xF7
        and all(b <= 0x7F for b in raw[1:-1])
    )


def decode_bootloader_identity(raw: bytes) -> dict:
    if len(raw) != 39 or raw[:4] != b"\xf0\x7e\x48\x01" or raw[38] != 0xF7:
        raise ValueError(f"Respuesta de identidad inválida ({len(raw)}B): {raw[:16].hex()}")
    if any(b > 0x7F for b in raw[1:38]):
        raise ValueError("Respuesta de identidad con byte > 0x7F.")
    hi, lo = raw[36], raw[37]
    if hi > 15 or lo > 15:
        raise ValueError(f"Nibbles de chunk inválidos: {hi}, {lo}")
    chunk_bytes = (hi << 4) | lo
    if not (1 <= chunk_bytes <= 255):
        raise ValueError(f"Chunk negociado inválido: {chunk_bytes}")
    product_raw = raw[4:20]
    version_raw = raw[20:36]
    return {
        "productRaw": product_raw,
        "product": product_raw.split(b"\x00", 1)[0].decode("ascii", errors="replace").strip(),
        "version": version_raw.split(b"\x00", 1)[0].decode("ascii", errors="replace").strip(),
        "chunkBytes": chunk_bytes,
        "rawHex": raw.hex(),
    }


@dataclass(frozen=True)
class FrmwSection:
    slot: int
    relative_offset: int
    file_offset: int
    length: int
    sha256: str


@dataclass(frozen=True)
class FrmwImage:
    raw: bytes
    filename: str
    model: str
    product_raw: bytes
    version_tag: str
    version_pretty: str
    announcement: bytes
    sha256: str
    additive_checksum: int
    is_stock_182: bool
    is_mod: bool
    detected_label: str
    sections: tuple[FrmwSection, FrmwSection, FrmwSection, FrmwSection]

    def summary(self, chunk_bytes: int = 180) -> dict:
        total_blocks = sum(math.ceil(s.length / chunk_bytes) for s in self.sections)
        return {
            "valid": True,
            "filename": self.filename,
            "model": self.model,
            "bytes": len(self.raw),
            "sha256": self.sha256,
            "versionTag": self.version_tag,
            "versionPretty": self.version_pretty,
            "announcementHex": self.announcement.hex(),
            "checksumByte": f"0x{self.additive_checksum:02X}",
            "isStock182": self.is_stock_182,
            "isMod": self.is_mod,
            "detectedLabel": self.detected_label,
            "estimatedBlocks": total_blocks,
            "sections": [
                {
                    "slot": s.slot,
                    "fileOffset": s.file_offset,
                    "length": s.length,
                    "blocksAt180": math.ceil(s.length / chunk_bytes),
                    "sha256": s.sha256[:16],
                }
                for s in self.sections
            ],
        }


def inspect_frmw_image(raw: bytes, filename: str = "firmware.bin") -> FrmwImage:
    if len(raw) < 92 or len(raw) > MAX_FRMW_BYTES:
        raise ValueError("Tamaño de archivo de firmware fuera de rango (debe ser un .bin FRMW completo).")
    if raw[:4] != b"FRMW":
        raise ValueError("El archivo no tiene cabecera FRMW de Valeton GP-200.")
    payload_bytes = _u32le(raw, 4)
    if payload_bytes != len(raw) - 48:
        raise ValueError(
            f"Longitud declarada en FRMW ({payload_bytes}B) no coincide con el tamaño real ({len(raw) - 48}B)."
        )
    product_raw = raw[16:32]
    if product_raw == b"GP-200".ljust(16, b"\x00"):
        model = "GP-200"
    elif product_raw == b"GP-200LT".ljust(16, b"\x00"):
        raise ValueError("Esta imagen es para GP-200LT; este actualizador solo admite GP-200 estándar por seguridad.")
    elif product_raw == b"GP-200JR".ljust(16, b"\x00"):
        raise ValueError("Esta imagen es para GP-200JR; este actualizador solo admite GP-200 estándar por seguridad.")
    else:
        found = product_raw.split(b"\x00", 1)[0].decode("ascii", errors="replace")
        raise ValueError(f"Producto FRMW no reconocido o incompatible: '{found}'.")

    calc_cksum = sum(raw[48:]) & 0xFF
    stored_cksum = _u16le(raw, 14) & 0xFF
    if calc_cksum != stored_cksum:
        raise ValueError(
            f"Checksum aditivo FRMW inválido (calculado 0x{calc_cksum:02X} != cabecera 0x{stored_cksum:02X}). "
            "El archivo .bin podría estar corrupto."
        )

    sections: list[FrmwSection] = []
    for idx in range(4):
        rel_off = _u32le(raw, 48 + idx * 8)
        length = _u32le(raw, 52 + idx * 8)
        file_off = 48 + rel_off
        end = file_off + length
        if rel_off < 32 or length == 0 or end > len(raw):
            raise ValueError(f"Sección FRMW #{idx} inválida o fuera de límites (off={file_off}, len={length}).")
        for other in sections:
            if file_off < other.file_offset + other.length and other.file_offset < end:
                raise ValueError(f"Sección FRMW #{idx} se solapa con sección #{other.slot}.")
        sec_sha = hashlib.sha256(raw[file_off:end]).hexdigest()
        sections.append(FrmwSection(idx, rel_off, file_off, length, sec_sha))

    vtag = raw[88:92]
    if vtag[0:1] not in (b"V", b"v", b"B", b"b") or not all(48 <= b <= 57 for b in vtag[1:4]):
        raise ValueError(f"Tag de versión FRMW no reconocido en offset 88: {vtag!r}")
    family_byte = ord("B") if vtag[0] == ord("B") else ord("V")
    d0, d1, d2 = vtag[1], vtag[2], vtag[3]
    announcement = bytes([0xF0, 0x7E, 0x48, 0x0B, 0x01, family_byte, d0, d1, d2, 0xF7])
    version_tag = vtag.decode("ascii")
    version_pretty = f"V{chr(d0)}.{chr(d1)}.{chr(d2)}"

    digest = hashlib.sha256(raw).hexdigest()
    is_stock_182 = digest == STOCK_182_SHA256
    has_goaltoday_sig = any(sig in raw for sig in (b"MXE1", b"NAM1", b"A2L1", b"MX42"))
    has_gpforge_sig = has_goaltoday_sig and any(sig in raw for sig in (b"GPF1", b"GP-PETRUCCI", b"GP GOJIRA", b"EQ - FORTIN", b"DG B7K"))
    has_gpsnap_sig = (b"GP-Snap" in raw) or (b"GPAJ" in raw and b"GG" in raw)
    has_tnt_sig = any(sig in raw for sig in (b"Carry-over", b"gp200-patcher"))
    has_mod_sig = has_goaltoday_sig or has_gpsnap_sig or has_tnt_sig
    if is_stock_182:
        label = "Valeton GP-200 Stock oficial V1.8.2 (SHA-256 verificado)"
    elif has_gpforge_sig:
        label = f"GP Forge Custom Mod (base {version_pretty} · MX42 + 93 efectos GPF1)"
    elif has_goaltoday_sig:
        label = f"Goaltoday Custom Firmware Mod (base {version_pretty} · MXE1/NAM detectado)"
    elif has_gpsnap_sig:
        label = f"GP-Snap · Groove Gurus Mod (base {version_pretty} · Escenas/CTRL detectado)"
    elif has_tnt_sig:
        label = f"GP-200 Community Mod · tntexplosivesltd (base {version_pretty})"
    elif version_pretty == "V1.8.2":
        label = f"Mod ligero GP-200 (base {version_pretty} · tntexplosivesltd / dkzT / custom)"
    else:
        label = f"Imagen FRMW GP-200 ({version_pretty})"

    return FrmwImage(
        raw=raw,
        filename=os.path.basename(filename),
        model=model,
        product_raw=product_raw,
        version_tag=version_tag,
        version_pretty=version_pretty,
        announcement=announcement,
        sha256=digest,
        additive_checksum=calc_cksum,
        is_stock_182=is_stock_182,
        is_mod=has_mod_sig,
        detected_label=label,
        sections=(sections[0], sections[1], sections[2], sections[3]),
    )


# ---------------------------------------------------------------------------
# Linux USB / ALSA rawmidi bootloader discovery
# ---------------------------------------------------------------------------

def _read_sysfs_text(path: str) -> str:
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            return f.read().strip()
    except OSError:
        return ""


def _find_usb_vid_pid_for_sound_card(card_dir: str) -> tuple[str, str, str]:
    """Walk parent sysfs dirs of /sys/class/sound/cardN/device to read USB idVendor/idProduct."""
    cur = os.path.realpath(os.path.join(card_dir, "device"))
    for _ in range(8):
        vid = _read_sysfs_text(os.path.join(cur, "idVendor")).lower()
        pid = _read_sysfs_text(os.path.join(cur, "idProduct")).lower()
        if vid and pid:
            prod = _read_sysfs_text(os.path.join(cur, "product"))
            return vid, pid, prod
        parent = os.path.dirname(cur)
        if parent == cur:
            break
        cur = parent
    return "", "", ""


def _winmm_query_dev_interface(winmm, is_input: bool, dev_idx: int) -> str:
    """Query Windows USB device interface path (contains vid_84ef&pid_002a / pid_002b)."""
    import ctypes
    from ctypes import wintypes

    DRV_QUERYDEVICEINTERFACE = 0x0801
    DRV_QUERYDEVICEINTERFACESIZE = 0x0802
    fn = winmm.midiInMessage if is_input else winmm.midiOutMessage
    try:
        fn.argtypes = [ctypes.c_void_p, wintypes.UINT, ctypes.c_void_p, ctypes.c_size_t]
        fn.restype = wintypes.UINT
        size = wintypes.DWORD(0)
        rc = fn(ctypes.c_void_p(dev_idx), DRV_QUERYDEVICEINTERFACESIZE, ctypes.byref(size), 0)
        if rc != 0 or size.value < 4 or size.value > 4096:
            return ""
        buf = ctypes.create_unicode_buffer(size.value // 2 + 2)
        rc2 = fn(ctypes.c_void_p(dev_idx), DRV_QUERYDEVICEINTERFACE, ctypes.byref(buf), size.value)
        if rc2 != 0:
            return ""
        return (buf.value or "").lower()
    except Exception:
        return ""


def _detect_usb_mode_windows() -> dict:
    """Detect GP-200 Normal (84EF:002A) or Bootloader (84EF:002B) via WinMM + USB interface path."""
    import ctypes
    from ctypes import wintypes

    winmm = ctypes.WinDLL("winmm")
    winmm.midiInGetNumDevs.argtypes = []
    winmm.midiInGetNumDevs.restype = wintypes.UINT
    winmm.midiOutGetNumDevs.argtypes = []
    winmm.midiOutGetNumDevs.restype = wintypes.UINT
    winmm.midiInGetDevCapsW.argtypes = [ctypes.c_size_t, ctypes.c_void_p, wintypes.UINT]
    winmm.midiInGetDevCapsW.restype = wintypes.UINT
    winmm.midiOutGetDevCapsW.argtypes = [ctypes.c_size_t, ctypes.c_void_p, wintypes.UINT]
    winmm.midiOutGetDevCapsW.restype = wintypes.UINT

    class MIDIINCAPSW(ctypes.Structure):
        _pack_ = 1
        _fields_ = [
            ("wMid", wintypes.WORD),
            ("wPid", wintypes.WORD),
            ("vDriverVersion", wintypes.UINT),
            ("szPname", wintypes.WCHAR * 32),
            ("dwSupport", wintypes.DWORD),
        ]

    class MIDIOUTCAPSW(ctypes.Structure):
        _pack_ = 1
        _fields_ = [
            ("wMid", wintypes.WORD),
            ("wPid", wintypes.WORD),
            ("vDriverVersion", wintypes.UINT),
            ("szPname", wintypes.WCHAR * 32),
            ("wTechnology", wintypes.WORD),
            ("wVoices", wintypes.WORD),
            ("wNotes", wintypes.WORD),
            ("wChannelMask", wintypes.WORD),
            ("dwSupport", wintypes.DWORD),
        ]

    def classify(name: str, iface: str) -> str | None:
        if f"vid_{VALETON_VID}&pid_{PID_BOOTLOADER}" in iface:
            return "bootloader"
        if f"vid_{VALETON_VID}&pid_{PID_NORMAL}" in iface:
            return "normal"
        u = (name or "").upper()
        if "GP200" in u or "GP-200" in u or "VALETON" in u:
            if any(k in u for k in ("UPDATE", "BOOT", "DFU", "LOADER")):
                return "bootloader"
            return "normal"
        return None

    in_boot, in_norm = None, None
    for i in range(winmm.midiInGetNumDevs()):
        caps = MIDIINCAPSW()
        if winmm.midiInGetDevCapsW(i, ctypes.byref(caps), ctypes.sizeof(caps)) == 0:
            iface = _winmm_query_dev_interface(winmm, True, i)
            kind = classify(caps.szPname, iface)
            if kind == "bootloader" and in_boot is None:
                in_boot = (i, caps.szPname)
            elif kind == "normal" and in_norm is None:
                in_norm = (i, caps.szPname)

    out_boot, out_norm = None, None
    for i in range(winmm.midiOutGetNumDevs()):
        caps = MIDIOUTCAPSW()
        if winmm.midiOutGetDevCapsW(i, ctypes.byref(caps), ctypes.sizeof(caps)) == 0:
            iface = _winmm_query_dev_interface(winmm, False, i)
            kind = classify(caps.szPname, iface)
            if kind == "bootloader" and out_boot is None:
                out_boot = (i, caps.szPname)
            elif kind == "normal" and out_norm is None:
                out_norm = (i, caps.szPname)

    if in_boot is not None or out_boot is not None:
        ready = in_boot is not None and out_boot is not None
        label = (in_boot or out_boot)[1] or "Valeton GP-200 Update"
        mpath = f"winmm:{in_boot[0]}:{out_boot[0]}:{label}" if ready else None
        return {
            "platformSupported": True,
            "mode": "bootloader",
            "bootloaderReady": ready,
            "normalReady": False,
            "midiPath": mpath,
            "vidPid": f"{VALETON_VID}:{PID_BOOTLOADER}",
            "productName": label,
            "message": (
                f"GP-200 detectada en MODO UPDATE ({VALETON_VID}:{PID_BOOTLOADER}) en WinMM ({label})."
                if ready
                else f"GP-200 en modo Update ({VALETON_VID}:{PID_BOOTLOADER}), esperando puerto MIDI Windows..."
            ),
        }

    if in_norm is not None and out_norm is not None:
        label = in_norm[1] or "Valeton GP-200"
        mpath = f"winmm:{in_norm[0]}:{out_norm[0]}:{label}"
        return {
            "platformSupported": True,
            "mode": "normal",
            "bootloaderReady": False,
            "normalReady": True,
            "midiPath": mpath,
            "vidPid": f"{VALETON_VID}:{PID_NORMAL}",
            "productName": label,
            "message": (
                f"GP-200 detectada en modo Normal ({VALETON_VID}:{PID_NORMAL}) vía WinMM. "
                "Al tocar Actualizar, Live Studio intentará pasarla automáticamente a Modo Update."
            ),
        }

    return {
        "platformSupported": True,
        "mode": "disconnected",
        "bootloaderReady": False,
        "normalReady": False,
        "midiPath": None,
        "vidPid": None,
        "productName": None,
        "message": "No se detecta ninguna Valeton GP-200 por USB en Windows.",
    }


def detect_usb_mode() -> dict:
    """Detect whether a Valeton GP-200 is attached in Normal (84EF:002A) or Bootloader (84EF:002B) mode."""
    if sys.platform == "win32":
        return _detect_usb_mode_windows()
    if sys.platform == "darwin":
        from .coremidi_mac import detect_usb_mode_macos
        return detect_usb_mode_macos()
    if not sys.platform.startswith("linux"):
        return {
            "platformSupported": False,
            "mode": "unsupported_os",
            "bootloaderReady": False,
            "normalReady": False,
            "midiPath": None,
            "vidPid": None,
            "productName": None,
            "message": "El actualizador nativo está disponible en Linux, Windows y macOS.",
        }

    found_boot = None
    found_normal = None
    for card_dir in sorted(glob.glob("/sys/class/sound/card*")):
        base = os.path.basename(card_dir)
        if not base.startswith("card") or not base[4:].isdigit():
            continue
        card_num = int(base[4:])
        vid, pid, prod = _find_usb_vid_pid_for_sound_card(card_dir)
        if vid != VALETON_VID:
            continue
        midi_candidates = sorted(glob.glob(f"/dev/snd/midiC{card_num}D*"))
        midi_path = midi_candidates[0] if midi_candidates else None
        entry = {
            "card": card_num,
            "midiPath": midi_path,
            "vidPid": f"{vid}:{pid}",
            "productName": prod or _read_sysfs_text(os.path.join(card_dir, "id")) or "Valeton GP-200",
        }
        if pid == PID_BOOTLOADER:
            found_boot = entry
        elif pid == PID_NORMAL:
            found_normal = entry

    if found_boot:
        return {
            "platformSupported": True,
            "mode": "bootloader",
            "bootloaderReady": bool(found_boot["midiPath"]),
            "normalReady": False,
            "midiPath": found_boot["midiPath"],
            "vidPid": found_boot["vidPid"],
            "productName": found_boot["productName"],
            "message": (
                f"GP-200 detectada en MODO UPDATE ({found_boot['vidPid']}) en {found_boot['midiPath']}."
                if found_boot["midiPath"]
                else f"GP-200 en modo Update ({found_boot['vidPid']}), esperando nodo /dev/snd/midi..."
            ),
        }
    if found_normal:
        return {
            "platformSupported": True,
            "mode": "normal",
            "bootloaderReady": False,
            "normalReady": True,
            "midiPath": found_normal["midiPath"],
            "vidPid": found_normal["vidPid"],
            "productName": found_normal["productName"],
            "message": (
                f"GP-200 detectada en modo Normal ({found_normal['vidPid']}). "
                "Para actualizar firmware, apagalá y volvela a encender manteniendo los 2 footswitches centrales superiores + la perilla PARA."
            ),
        }
    return {
        "platformSupported": True,
        "mode": "disconnected",
        "bootloaderReady": False,
        "normalReady": False,
        "midiPath": None,
        "vidPid": None,
        "productName": None,
        "message": "No se detecta ninguna Valeton GP-200 por USB.",
    }


# ---------------------------------------------------------------------------
# RawMIDI SysEx I/O (Linux /dev/snd/midiC*D*)
# ---------------------------------------------------------------------------

class BootloaderIo:
    """Abstract interface shared by real ALSA rawmidi I/O and the test simulator."""

    def open(self):
        raise NotImplementedError

    def close(self):
        raise NotImplementedError

    def drain_input(self):
        raise NotImplementedError

    def write_frame(self, frame: bytes, timeout: float = ACTION_TIMEOUT_SEC):
        raise NotImplementedError

    def read_frame(self, timeout: float = ACTION_TIMEOUT_SEC) -> bytes | None:
        raise NotImplementedError


class RawMidiBootloaderIo(BootloaderIo):
    """Direct Linux ALSA rawmidi (/dev/snd/midiC*D*) SysEx frame transport (low-latency poll + ACK fast-path)."""

    def __init__(self, dev_path: str):
        self.dev_path = dev_path
        self.fd: int | None = None
        self._rx_buf = bytearray()
        self._rx_frames: collections.deque[bytes] = collections.deque()
        self._in_sysex = False
        self._r_poll = None
        self._w_poll = None

    def open(self):
        if self.fd is not None:
            return
        self.fd = os.open(self.dev_path, os.O_RDWR | os.O_NONBLOCK)
        self._rx_buf.clear()
        self._rx_frames.clear()
        self._in_sysex = False
        if hasattr(select, "poll"):
            self._r_poll = select.poll()
            self._r_poll.register(self.fd, select.POLLIN)
            self._w_poll = select.poll()
            self._w_poll.register(self.fd, select.POLLOUT)
        self.drain_input()

    def close(self):
        if self.fd is not None:
            try:
                os.close(self.fd)
            except OSError:
                pass
            self.fd = None
        self._r_poll = None
        self._w_poll = None
        self._rx_buf.clear()
        self._rx_frames.clear()
        self._in_sysex = False

    def drain_input(self):
        if self.fd is None:
            return
        while True:
            if self._r_poll is not None:
                if not self._r_poll.poll(10):
                    break
            else:
                r, _, _ = select.select([self.fd], [], [], 0.01)
                if not r:
                    break
            try:
                chunk = os.read(self.fd, 4096)
                if not chunk:
                    break
            except BlockingIOError:
                break
            except OSError:
                break
        self._rx_buf.clear()
        self._rx_frames.clear()
        self._in_sysex = False

    def write_frame(self, frame: bytes, timeout: float = ACTION_TIMEOUT_SEC):
        fd = self.fd
        if fd is None:
            raise IOError("Puerto rawmidi cerrado.")
        flen = len(frame)
        # Fast-path: single direct non-blocking write (avoids select/poll syscall on 99.9% of blocks)
        try:
            n = os.write(fd, frame)
            if n == flen:
                return
            if n <= 0:
                raise IOError("os.write devolvió 0 bytes en rawmidi.")
            sent = n
        except BlockingIOError:
            sent = 0
        except OSError as e:
            if e.errno in (errno.EAGAIN, errno.EINTR):
                sent = 0
            else:
                raise IOError(f"Error escribiendo en {self.dev_path}: {e}") from e

        deadline = time.monotonic() + timeout
        view = memoryview(frame)
        wpoll = self._w_poll
        while sent < flen:
            rem = deadline - time.monotonic()
            if rem <= 0:
                raise TimeoutError(f"Timeout escribiendo SysEx ({sent}/{flen}B enviados).")
            if wpoll is not None:
                if not wpoll.poll(int(min(0.25, rem) * 1000) or 1):
                    continue
            else:
                _, w, _ = select.select([], [fd], [], min(0.25, rem))
                if not w:
                    continue
            try:
                n = os.write(fd, view[sent:])
                if n <= 0:
                    raise IOError("os.write devolvió 0 bytes en rawmidi.")
                sent += n
            except BlockingIOError:
                continue
            except OSError as e:
                if e.errno in (errno.EAGAIN, errno.EINTR):
                    continue
                raise IOError(f"Error escribiendo en {self.dev_path}: {e}") from e

    def read_frame(self, timeout: float = ACTION_TIMEOUT_SEC) -> bytes | None:
        if self._rx_frames:
            return self._rx_frames.popleft()
        fd = self.fd
        if fd is None:
            raise IOError("Puerto rawmidi cerrado.")
        deadline = time.monotonic() + timeout
        rpoll = self._r_poll
        while True:
            rem = deadline - time.monotonic()
            if rem <= 0:
                return None
            if rpoll is not None:
                if not rpoll.poll(max(1, int(min(0.05, rem) * 1000))):
                    continue
            else:
                r, _, _ = select.select([fd], [], [], min(0.05, rem))
                if not r:
                    continue
            try:
                chunk = os.read(fd, 4096)
            except BlockingIOError:
                continue
            except OSError as e:
                if e.errno in (errno.EAGAIN, errno.EINTR):
                    continue
                raise IOError(f"Error leyendo de {self.dev_path}: {e}") from e
            if not chunk:
                continue
            # Ultra-fast path: single complete ACK frame arrived (99.9% of block writes)
            if not self._in_sysex and chunk == PKT_ACK:
                return PKT_ACK
            # General C-accelerated SysEx slicer (preserves ALL frames if multiple arrive in one read)
            pos = 0
            clen = len(chunk)
            while pos < clen:
                if not self._in_sysex:
                    s = chunk.find(0xF0, pos)
                    if s < 0:
                        break
                    e = chunk.find(0xF7, s + 1)
                    if e >= 0:
                        # Check for nested 0xF0 before 0xF7
                        nxt = chunk.find(0xF0, s + 1, e)
                        while nxt >= 0:
                            s = nxt
                            nxt = chunk.find(0xF0, s + 1, e)
                        frame = chunk[s : e + 1]
                        if len(frame) > 4096:
                            raise IOError("Frame SysEx del bootloader excedió 4096 bytes.")
                        self._rx_frames.append(frame)
                        pos = e + 1
                    else:
                        nxt = chunk.rfind(0xF0, s)
                        self._rx_buf = bytearray(chunk[nxt:])
                        self._in_sysex = True
                        if len(self._rx_buf) > 4096:
                            self._in_sysex = False
                            self._rx_buf.clear()
                            raise IOError("Frame SysEx del bootloader excedió 4096 bytes.")
                        break
                else:
                    e = chunk.find(0xF7, pos)
                    s_restart = chunk.find(0xF0, pos, e if e >= 0 else clen)
                    if s_restart >= 0:
                        self._rx_buf.clear()
                        self._in_sysex = False
                        pos = s_restart
                        continue
                    if e >= 0:
                        self._rx_buf.extend(chunk[pos : e + 1])
                        self._in_sysex = False
                        if len(self._rx_buf) > 4096:
                            self._rx_buf.clear()
                            raise IOError("Frame SysEx del bootloader excedió 4096 bytes.")
                        self._rx_frames.append(bytes(self._rx_buf))
                        self._rx_buf.clear()
                        pos = e + 1
                    else:
                        self._rx_buf.extend(chunk[pos:])
                        if len(self._rx_buf) > 4096:
                            self._in_sysex = False
                            self._rx_buf.clear()
                            raise IOError("Frame SysEx del bootloader excedió 4096 bytes.")
                        break
            if self._rx_frames:
                return self._rx_frames.popleft()


class WinMmBootloaderIo(BootloaderIo):
    """Zero-dependency Windows WinMM SysEx frame transport (MOM_DONE callback + prepared MIDIHDR cache + 1ms timer)."""

    def __init__(self, dev_path: str):
        parts = dev_path.split(":", 3)
        if len(parts) < 3 or parts[0] != "winmm":
            raise ValueError(f"Ruta WinMM inválida: {dev_path}")
        self.dev_path = dev_path
        self.in_idx = int(parts[1])
        self.out_idx = int(parts[2])
        self.label = parts[3] if len(parts) > 3 else "GP-200"
        self.h_in = None
        self.h_out = None
        self._closed = True
        self._disconnected = False
        self._rx_chunks: queue.Queue[bytes | None] = queue.Queue()
        self._rx_frames: collections.deque[bytes] = collections.deque()
        self._requeue_q: queue.Queue[int | None] = queue.Queue()
        self._requeue_thread: threading.Thread | None = None
        self._rx_buf = bytearray()
        self._in_sysex = False
        self._in_bufs = []
        self._in_hdrs = []
        self._out_cache: dict[int, tuple] = {}
        self._tx_done = threading.Event()
        self._timer_boosted = False
        self._cb_ref = None
        self._out_cb_ref = None
        self._ctypes = None
        self._winmm = None
        self._MIDIHDR = None

    def open(self):
        if not self._closed:
            return
        import ctypes
        from ctypes import wintypes
        from .protocol import _winmm_err_desc

        self._ctypes = ctypes
        # Dedicated WinDLL instance prevents global argtypes collisions with protocol.py!
        self._winmm = ctypes.WinDLL("winmm")
        self.h_in = ctypes.c_void_p()
        self.h_out = ctypes.c_void_p()

        class MIDIHDR(ctypes.Structure):
            _pack_ = 1  # Windows SDK mmsystem.h uses pshpack1.h (112 bytes on Win64, 64 on Win32)

        MIDIHDR._fields_ = [
            ("lpData", ctypes.c_void_p),  # MUST be c_void_p: c_char_p truncates SysEx at first 0x00 byte!
            ("dwBufferLength", wintypes.DWORD),
            ("dwBytesRecorded", wintypes.DWORD),
            ("dwUser", ctypes.c_size_t),
            ("dwFlags", wintypes.DWORD),
            ("lpNext", ctypes.POINTER(MIDIHDR)),
            ("reserved", ctypes.c_size_t),
            ("dwOffset", wintypes.DWORD),
            ("dwReserved", ctypes.c_size_t * 8),
        ]
        self._MIDIHDR = MIDIHDR
        CALLBACK_TYPE = ctypes.WINFUNCTYPE(
            None, ctypes.c_void_p, wintypes.UINT, ctypes.c_size_t, ctypes.c_size_t, ctypes.c_size_t
        )
        self._cb_ref = CALLBACK_TYPE(self._on_midi_in)
        self._out_cb_ref = CALLBACK_TYPE(self._on_midi_out)

        # Explicit Win64 pointer-safe ctypes signatures (prevents 64-bit HMIDIIN/LPMIDIHDR truncation!)
        w = self._winmm
        w.midiInOpen.argtypes = [ctypes.POINTER(ctypes.c_void_p), wintypes.UINT, ctypes.c_void_p, ctypes.c_size_t, wintypes.DWORD]
        w.midiInOpen.restype = wintypes.UINT
        w.midiOutOpen.argtypes = [ctypes.POINTER(ctypes.c_void_p), wintypes.UINT, ctypes.c_void_p, ctypes.c_size_t, wintypes.DWORD]
        w.midiOutOpen.restype = wintypes.UINT
        w.midiInPrepareHeader.argtypes = [ctypes.c_void_p, ctypes.c_void_p, wintypes.UINT]
        w.midiInPrepareHeader.restype = wintypes.UINT
        w.midiInAddBuffer.argtypes = [ctypes.c_void_p, ctypes.c_void_p, wintypes.UINT]
        w.midiInAddBuffer.restype = wintypes.UINT
        w.midiInUnprepareHeader.argtypes = [ctypes.c_void_p, ctypes.c_void_p, wintypes.UINT]
        w.midiInUnprepareHeader.restype = wintypes.UINT
        w.midiInStart.argtypes = [ctypes.c_void_p]
        w.midiInStop.argtypes = [ctypes.c_void_p]
        w.midiInReset.argtypes = [ctypes.c_void_p]
        w.midiInClose.argtypes = [ctypes.c_void_p]
        w.midiOutPrepareHeader.argtypes = [ctypes.c_void_p, ctypes.c_void_p, wintypes.UINT]
        w.midiOutPrepareHeader.restype = wintypes.UINT
        w.midiOutLongMsg.argtypes = [ctypes.c_void_p, ctypes.c_void_p, wintypes.UINT]
        w.midiOutLongMsg.restype = wintypes.UINT
        w.midiOutUnprepareHeader.argtypes = [ctypes.c_void_p, ctypes.c_void_p, wintypes.UINT]
        w.midiOutUnprepareHeader.restype = wintypes.UINT
        w.midiOutReset.argtypes = [ctypes.c_void_p]
        w.midiOutClose.argtypes = [ctypes.c_void_p]
        self._closed = False
        self._disconnected = False
        self._rx_buf.clear()
        self._rx_frames.clear()
        self._in_sysex = False
        self._out_cache.clear()
        self._tx_done.clear()

        try:
            w.timeBeginPeriod.argtypes = [wintypes.UINT]
            w.timeEndPeriod.argtypes = [wintypes.UINT]
            if w.timeBeginPeriod(1) == 0:
                self._timer_boosted = True
        except Exception:
            self._timer_boosted = False

        CALLBACK_FUNCTION = 0x00030000
        rc_in = self._winmm.midiInOpen(ctypes.byref(self.h_in), self.in_idx, self._cb_ref, 0, CALLBACK_FUNCTION)
        if rc_in != 0:
            self._closed = True
            self._end_timer_boost()
            raise IOError(f"WinMM midiInOpen falló en {self.label} ({_winmm_err_desc(rc_in)})")
        rc_out = self._winmm.midiOutOpen(ctypes.byref(self.h_out), self.out_idx, self._out_cb_ref, 0, CALLBACK_FUNCTION)
        if rc_out != 0:
            self._winmm.midiInClose(self.h_in)
            self.h_in = ctypes.c_void_p()
            self._closed = True
            self._end_timer_boost()
            raise IOError(f"WinMM midiOutOpen falló en {self.label} ({_winmm_err_desc(rc_out)})")

        for _ in range(16):
            buf = ctypes.create_string_buffer(4096)
            hdr = MIDIHDR()
            hdr.lpData = ctypes.addressof(buf)
            hdr.dwBufferLength = 4096
            rc_p = self._winmm.midiInPrepareHeader(self.h_in, ctypes.byref(hdr), ctypes.sizeof(hdr))
            if rc_p != 0:
                self.close()
                raise IOError(f"WinMM midiInPrepareHeader falló en {self.label} ({_winmm_err_desc(rc_p)})")
            rc_a = self._winmm.midiInAddBuffer(self.h_in, ctypes.byref(hdr), ctypes.sizeof(hdr))
            if rc_a != 0:
                self.close()
                raise IOError(f"WinMM midiInAddBuffer falló en {self.label} ({_winmm_err_desc(rc_a)})")
            self._in_bufs.append(buf)
            self._in_hdrs.append(hdr)
        self._requeue_thread = threading.Thread(target=self._requeue_loop, name="winmm-boot-requeue", daemon=True)
        self._requeue_thread.start()
        self._winmm.midiInStart(self.h_in)
        self.drain_input()

    def _end_timer_boost(self):
        if self._timer_boosted and self._winmm is not None:
            try:
                self._winmm.timeEndPeriod(1)
            except Exception:
                pass
            self._timer_boosted = False

    def _on_midi_out(self, hmidi, wmsg, dwinst, dwparam1, dwparam2):
        # MOM_DONE = 0x3C9 — instant wakeup instead of 1..15.6ms sleep polling!
        if wmsg == 0x3C9:
            self._tx_done.set()
        elif wmsg == 0x3C8:  # MOM_CLOSE
            self._disconnected = True
            self._tx_done.set()

    def _requeue_loop(self):
        while not self._closed and not self._disconnected:
            try:
                ptr = self._requeue_q.get(timeout=0.1)
            except queue.Empty:
                continue
            if ptr is None or self._closed or self._disconnected or not self.h_in or not self.h_in.value or self._winmm is None:
                break
            try:
                hdr = self._ctypes.cast(ptr, self._ctypes.POINTER(self._MIDIHDR)).contents
                hdr.dwBytesRecorded = 0
                rc = self._winmm.midiInAddBuffer(self.h_in, ptr, self._ctypes.sizeof(self._MIDIHDR))
                if rc not in (0, 64):
                    self._disconnected = True
                    self._rx_chunks.put(None)
                    break
            except Exception:
                pass

    def _on_midi_in(self, hmidi, wmsg, dwinst, dwparam1, dwparam2):
        # MIM_CLOSE = 0x3C2 — USB disconnect
        if wmsg == 0x3C2:
            if not self._closed:
                self._disconnected = True
                self._rx_chunks.put(None)
            return
        # MIM_LONGDATA = 0x3C4 — lock-free queue push only (ZERO lock contention with close()/midiInReset!)
        if self._closed or wmsg != 0x3C4 or not dwparam1:
            return
        try:
            hdr = self._ctypes.cast(dwparam1, self._ctypes.POINTER(self._MIDIHDR)).contents
            n = int(hdr.dwBytesRecorded)
            if n > 0 and hdr.lpData:
                raw = self._ctypes.string_at(hdr.lpData, n)
                self._rx_chunks.put(raw)
            if not self._closed and not self._disconnected:
                self._requeue_q.put(int(dwparam1))
        except Exception:
            pass

    def close(self):
        self._closed = True
        self._tx_done.set()
        try:
            self._rx_chunks.put(None)
        except Exception:
            pass
        try:
            self._requeue_q.put(None)
        except Exception:
            pass
        if self._requeue_thread is not None and self._requeue_thread.is_alive():
            self._requeue_thread.join(timeout=0.35)
        self._requeue_thread = None
        if self._winmm is not None:
            if self.h_in and self.h_in.value:
                try:
                    self._winmm.midiInStop(self.h_in)
                    self._winmm.midiInReset(self.h_in)
                    for hdr in self._in_hdrs:
                        self._winmm.midiInUnprepareHeader(self.h_in, self._ctypes.byref(hdr), self._ctypes.sizeof(hdr))
                    self._winmm.midiInClose(self.h_in)
                except Exception:
                    pass
                self.h_in = None
            if self.h_out and self.h_out.value:
                try:
                    self._winmm.midiOutReset(self.h_out)
                    for _buf, hdr in self._out_cache.values():
                        try:
                            self._winmm.midiOutUnprepareHeader(self.h_out, self._ctypes.byref(hdr), self._ctypes.sizeof(hdr))
                        except Exception:
                            pass
                    self._winmm.midiOutClose(self.h_out)
                except Exception:
                    pass
                self.h_out = None
        self._end_timer_boost()
        self._out_cache.clear()
        self._in_hdrs.clear()
        self._in_bufs.clear()
        self._rx_buf.clear()
        self._rx_frames.clear()
        self._in_sysex = False

    def drain_input(self):
        while True:
            try:
                self._rx_chunks.get_nowait()
            except queue.Empty:
                break
        self._rx_frames.clear()
        self._rx_buf.clear()
        self._in_sysex = False

    def write_frame(self, frame: bytes, timeout: float = ACTION_TIMEOUT_SEC):
        from .protocol import _winmm_err_desc

        if self._closed or self._disconnected or not self.h_out or not self.h_out.value:
            raise IOError("Puerto MIDI Windows cerrado o desconectado.")
        flen = len(frame)
        cached = self._out_cache.get(flen)
        if cached is None:
            buf = self._ctypes.create_string_buffer(flen)
            hdr = self._MIDIHDR()
            hdr.lpData = self._ctypes.addressof(buf)
            hdr.dwBufferLength = flen
            rc_prep = self._winmm.midiOutPrepareHeader(self.h_out, self._ctypes.byref(hdr), self._ctypes.sizeof(hdr))
            if rc_prep != 0:
                raise IOError(f"WinMM midiOutPrepareHeader falló ({_winmm_err_desc(rc_prep)})")
            cached = (buf, hdr)
            self._out_cache[flen] = cached
        buf, hdr = cached
        self._ctypes.memmove(buf, frame, flen)
        self._tx_done.clear()
        rc = self._winmm.midiOutLongMsg(self.h_out, self._ctypes.byref(hdr), self._ctypes.sizeof(hdr))
        if rc != 0:
            raise IOError(f"WinMM midiOutLongMsg falló ({_winmm_err_desc(rc)})")
        if not self._tx_done.wait(timeout=max(0.5, timeout)) and (hdr.dwFlags & 0x01) == 0:
            try:
                self._winmm.midiOutReset(self.h_out)
                time.sleep(0.02)
            except Exception:
                pass
            raise TimeoutError("WinMM midiOutLongMsg expiró esperando MOM_DONE/MHDR_DONE.")

    def read_frame(self, timeout: float = ACTION_TIMEOUT_SEC) -> bytes | None:
        if self._rx_frames:
            return self._rx_frames.popleft()
        if self._closed or self._disconnected:
            raise IOError("Puerto MIDI Windows cerrado o desconectado.")
        deadline = time.monotonic() + max(0.05, timeout)
        while True:
            rem = deadline - time.monotonic()
            if rem <= 0:
                return None
            try:
                raw = self._rx_chunks.get(timeout=min(rem, 0.1))
            except queue.Empty:
                if self._disconnected:
                    raise IOError("Se desconectó el puerto MIDI Windows durante la operación.")
                continue
            if raw is None:
                if self._disconnected:
                    raise IOError("Se desconectó el puerto MIDI Windows durante la operación.")
                return None
            if not self._in_sysex and raw == PKT_ACK:
                return PKT_ACK
            for b in raw:
                if b == 0xF0:
                    self._rx_buf = bytearray([0xF0])
                    self._in_sysex = True
                elif self._in_sysex:
                    self._rx_buf.append(b)
                    if b == 0xF7:
                        self._in_sysex = False
                        self._rx_frames.append(bytes(self._rx_buf))
                        self._rx_buf.clear()
                    elif len(self._rx_buf) > 4096:
                        self._in_sysex = False
                        self._rx_buf.clear()
            if self._rx_frames:
                return self._rx_frames.popleft()


class CoreMidiBootloaderIo(BootloaderIo):
    """Native macOS CoreMIDI SysEx I/O for GP-200 Bootloader flashing."""

    def __init__(self, midi_path: str):
        self.midi_path = str(midi_path or "")
        self._be = None
        self._rx_buf = bytearray()
        self._rx_frames = collections.deque()
        self._in_sysex = False

    def open(self):
        from .coremidi_mac import CoreMidiBackend

        explicit = None
        want_boot = True
        if self.midi_path.startswith("coremidi:"):
            parts = self.midi_path.split(":", 4)
            if len(parts) >= 4:
                want_boot = (parts[1] == "boot")
                try:
                    src_ref = int(parts[2])
                    dst_ref = int(parts[3])
                    lbl = parts[4] if len(parts) > 4 else "GP-200"
                    explicit = (src_ref, dst_ref, lbl)
                except ValueError:
                    explicit = None
        self._be = CoreMidiBackend(want_bootloader=want_boot, explicit_refs=explicit)
        self._be.open()
        self._rx_buf.clear()
        self._rx_frames.clear()
        self._in_sysex = False

    def close(self):
        if self._be is not None:
            try:
                self._be.close()
            except Exception:
                pass
            self._be = None

    def drain_input(self):
        if self._be is not None:
            self._be.drain()
        self._rx_buf.clear()
        self._rx_frames.clear()
        self._in_sysex = False

    def write_frame(self, frame: bytes, timeout: float = ACTION_TIMEOUT_SEC):
        if self._be is None:
            raise IOError("Puerto CoreMIDI cerrado.")
        self._be.write(frame, timeout=max(1.0, timeout))

    def read_frame(self, timeout: float = ACTION_TIMEOUT_SEC) -> bytes | None:
        if self._be is None:
            raise IOError("Puerto CoreMIDI cerrado.")
        if self._rx_frames:
            return self._rx_frames.popleft()
        deadline = time.monotonic() + max(0.05, timeout)
        while time.monotonic() < deadline:
            rem = max(0.01, deadline - time.monotonic())
            chunk = self._be.read(min(rem, 0.08))
            if not chunk:
                continue
            for b in chunk:
                if b >= 0xF8:
                    continue
                if b == 0xF0:
                    self._in_sysex = True
                    self._rx_buf = bytearray([0xF0])
                elif self._in_sysex:
                    self._rx_buf.append(b)
                    if b == 0xF7:
                        self._in_sysex = False
                        self._rx_frames.append(bytes(self._rx_buf))
                        self._rx_buf.clear()
                    elif b >= 0x80:
                        self._in_sysex = False
                        self._rx_buf.clear()
            if self._rx_frames:
                return self._rx_frames.popleft()
        return None


def create_bootloader_io(midi_path: str) -> BootloaderIo:
    """Create platform-native SysEx bootloader I/O (Windows WinMM, macOS CoreMIDI, or Linux ALSA rawmidi)."""
    if sys.platform == "win32" or str(midi_path or "").startswith("winmm:"):
        return WinMmBootloaderIo(midi_path)
    if sys.platform == "darwin" or str(midi_path or "").startswith("coremidi:"):
        return CoreMidiBootloaderIo(midi_path)
    return RawMidiBootloaderIo(midi_path)


# ---------------------------------------------------------------------------
# Built-in Bootloader Simulator (for offline end-to-end verification tests)
# ---------------------------------------------------------------------------

class SimulatedBootloaderIo(BootloaderIo):
    """Exact in-memory GP-200 bootloader simulator for offline verification."""

    def __init__(
        self,
        chunk_bytes: int = 180,
        product: bytes = b"GP-200",
        version: bytes = b"BOOT_SIM_1.0",
        fail_at_block: int | None = None,
    ):
        self.chunk_bytes = chunk_bytes
        self.product = product.ljust(16, b"\x00")[:16]
        self.version = version.ljust(16, b"\x00")[:16]
        self.fail_at_block = fail_at_block
        self.queue: list[bytes] = []
        self.current_selector: int | None = None
        self.expected_len: int = 0
        self.expected_blocks: int = 0
        self.cursor: int = 0
        self.total_blocks_rx: int = 0
        self.received_sections: dict[int, bytearray] = {}
        self.finished_reboot: bool = False

    def open(self):
        self.queue.clear()

    def close(self):
        pass

    def drain_input(self):
        self.queue.clear()

    def write_frame(self, frame: bytes, timeout: float = ACTION_TIMEOUT_SEC):
        if not is_safe_frame(frame):
            self.queue.append(PKT_GLOBAL_ERROR)
            return
        cmd = frame[3]
        if cmd == 0x01 and frame == PKT_IDENTITY_QUERY:
            reply = (
                b"\xf0\x7e\x48\x01"
                + self.product
                + self.version
                + bytes([self.chunk_bytes >> 4, self.chunk_bytes & 0x0F, 0xF7])
            )
            self.queue.append(reply)
        elif cmd == 0x0B:
            # Announcement: silent (no reply)
            pass
        elif cmd == 0x7F and len(frame) == 6:
            self.current_selector = frame[4]
            self.received_sections[self.current_selector] = bytearray()
            self.cursor = 0
            self.queue.append(b"\xf0\x7e\x48\x03\x7f\xf7")
        elif cmd == 0x02 and len(frame) == 21:
            body = _decode_nibbles(frame[4:20])
            self.expected_len, self.expected_blocks = struct.unpack(">II", body)
            self.cursor = 0
            self.queue.append(b"\xf0\x7e\x48\x03\x7f\xf7")
        elif cmd == 0x04:
            expected_len = self.chunk_bytes * 2 + 8
            if len(frame) != expected_len or frame[4] != (self.cursor % 128):
                self.queue.append(b"\xf0\x7e\x48\x03\x7e\xf7")
                return
            nibbles = frame[5 : 5 + self.chunk_bytes * 2]
            ck_hi, ck_lo = frame[5 + self.chunk_bytes * 2], frame[6 + self.chunk_bytes * 2]
            if (sum(nibbles) & 0xFF) != ((ck_hi << 4) | ck_lo):
                self.queue.append(b"\xf0\x7e\x48\x03\x7e\xf7")
                return
            if self.fail_at_block is not None and self.total_blocks_rx == self.fail_at_block:
                self.queue.append(b"\xf0\x7e\x48\x03\x7e\xf7")
                return
            raw_chunk = _decode_nibbles(nibbles)
            sec_buf = self.received_sections[self.current_selector]
            remaining = self.expected_len - len(sec_buf)
            sec_buf.extend(raw_chunk[: min(len(raw_chunk), max(0, remaining))])
            self.cursor += 1
            self.total_blocks_rx += 1
            self.queue.append(b"\xf0\x7e\x48\x03\x7f\xf7")
        elif cmd == 0x05 and frame == PKT_SECTION_TERMINATOR:
            if self.cursor != self.expected_blocks:
                self.queue.append(b"\xf0\x7e\x48\x03\x7e\xf7")
            else:
                self.queue.append(b"\xf0\x7e\x48\x03\x7f\xf7")
        elif cmd == 0x07 and frame == PKT_TERMINAL_QUERY:
            # Emulate optional 0x03 progress packet followed by 0x07 ready packet
            self.queue.append(b"\xf0\x7e\x48\x03\x00\x01\xf7")
            self.queue.append(b"\xf0\x7e\x48\x07\x00\x00\xf7")
        elif cmd == 0x09 and frame == PKT_FINISH_REBOOT:
            self.finished_reboot = True
        else:
            self.queue.append(PKT_GLOBAL_ERROR)

    def read_frame(self, timeout: float = ACTION_TIMEOUT_SEC) -> bytes | None:
        if self.queue:
            return self.queue.pop(0)
        return None


# ---------------------------------------------------------------------------
# High-level Firmware Flasher Manager (thread-safe, status-polled by UI)
# ---------------------------------------------------------------------------

class NativeFirmwareFlasher:
    """Manages read-only bootloader probing and sequential Linux firmware flashing."""

    def __init__(self, device_controller=None):
        self.device = device_controller
        self._lock = threading.Lock()
        self._cancel_event = threading.Event()
        self._thread: threading.Thread | None = None
        self.active: bool = False
        self.state: dict = self._idle_state()

    @staticmethod
    def _idle_state() -> dict:
        return {
            "running": False,
            "phase": "idle",
            "message": "Listo. Poné tu GP-200 en Modo Update (2 footswitches centrales superiores + PARA al encender).",
            "filename": None,
            "imageSha256": None,
            "sectionIndex": 0,
            "sectionLabel": "",
            "blocksSent": 0,
            "totalBlocks": 0,
            "percent": 0.0,
            "blocksPerSec": 0.0,
            "etaSec": None,
            "chunkBytes": None,
            "bootloaderProduct": None,
            "bootloaderVersion": None,
            "error": None,
            "completed": False,
            "reconnectedNormal": False,
            "logFile": None,
            "startedAt": None,
            "finishedAt": None,
        }

    def get_status(self) -> dict:
        usb = detect_usb_mode()
        with self._lock:
            snap = dict(self.state)
        snap["usb"] = usb
        return snap

    def _update(self, **kwargs):
        with self._lock:
            self.state.update(kwargs)

    def _pause_editor_midi(self):
        if self.device is None:
            return
        try:
            with self.device.midi.lock:
                self.device.midi.close()
                self.device.connected = False
        except Exception:
            pass

    def probe_bootloader(self) -> dict:
        """Read-only bootloader identity check (F0 7E 48 01 F7). Writes ZERO bytes to flash."""
        with self._lock:
            if self.active:
                raise RuntimeError("Hay una actualización de firmware en curso.")
        usb = detect_usb_mode()
        if not usb["platformSupported"]:
            raise RuntimeError(usb["message"])
        if not usb["bootloaderReady"] or not usb["midiPath"]:
            raise RuntimeError(
                "No se detectó la GP-200 en Modo Update (84EF:002B). "
                "Apagá la pedalera, mantené los 2 footswitches centrales superiores + la perilla PARA y encendela."
            )
        self._pause_editor_midi()
        io = create_bootloader_io(usb["midiPath"])
        try:
            io.open()
            io.write_frame(PKT_IDENTITY_QUERY, timeout=5.0)
            reply = io.read_frame(timeout=5.0)
            if reply is None:
                raise TimeoutError("El bootloader no respondió a la consulta de identidad (0x01).")
            if reply == PKT_GLOBAL_ERROR:
                raise IOError("El bootloader devolvió error global (F0 7E 48 06 F7).")
            ident = decode_bootloader_identity(reply)
            self._update(
                bootloaderProduct=ident["product"],
                bootloaderVersion=ident["version"],
                chunkBytes=ident["chunkBytes"],
            )
            return {
                "ok": True,
                "usb": usb,
                "identity": {
                    "product": ident["product"],
                    "version": ident["version"],
                    "chunkBytes": ident["chunkBytes"],
                    "rawHex": ident["rawHex"],
                },
            }
        finally:
            io.close()

    def cancel(self) -> dict:
        self._cancel_event.set()
        return self.get_status()

    def start_flash(self, raw_bytes: bytes, filename: str) -> dict:
        """Validate FRMW .bin and launch 1-click flash thread (auto-enters Update Mode if in Normal Mode)."""
        image = inspect_frmw_image(raw_bytes, filename)
        usb = detect_usb_mode()
        if not usb["platformSupported"]:
            raise RuntimeError(usb["message"])
        if not usb["bootloaderReady"] and not usb["normalReady"]:
            raise RuntimeError(
                "No se detectó ninguna Valeton GP-200 por USB. Conectala (en Modo Normal o Modo Update) e intentá de nuevo."
            )
        with self._lock:
            if self.active:
                raise RuntimeError("Ya hay un flasheo en progreso.")
            self.active = True
            self._cancel_event.clear()
            self.state = self._idle_state()
            self.state.update(
                {
                    "running": True,
                    "phase": "preflight",
                    "message": f"Preparando actualización: {image.filename}...",
                    "filename": image.filename,
                    "imageSha256": image.sha256,
                    "startedAt": datetime.datetime.now().isoformat(timespec="seconds"),
                }
            )

        self._pause_editor_midi()
        self._thread = threading.Thread(
            target=self._run_auto_flash_thread,
            args=(image, usb),
            name="gp200-native-flasher",
            daemon=True,
        )
        self._thread.start()
        return self.get_status()

    def start_auto_update(self, target: str = "mod", preserve_nams: bool = True) -> dict:
        """1-click auto-update: Goaltoday Mod, GP-Snap (Groove Gurus), GP Forge (local verified .bin), or Stock (Valeton)."""
        target = (target or "mod").strip().lower()
        if target not in ("mod", "gpsnap", "gpforge", "stock"):
            raise ValueError("Destino inválido: elegí 'mod', 'gpsnap', 'gpforge' o 'stock'.")
        usb = detect_usb_mode()
        if not usb["platformSupported"]:
            raise RuntimeError(usb["message"])
        if not usb["bootloaderReady"] and not usb["normalReady"]:
            raise RuntimeError(
                "No se detectó ninguna Valeton GP-200 por USB. Conectala (en Modo Normal o Modo Update) e intentá de nuevo."
            )
        with self._lock:
            if self.active:
                raise RuntimeError("Ya hay una actualización en progreso.")
            self.active = True
            self._cancel_event.clear()
            self.state = self._idle_state()
            self.state.update(
                {
                    "running": True,
                    "phase": "downloading",
                    "message": (
                        "Buscando última versión del Mod Goaltoday..."
                        if target == "mod"
                        else "Descargando GP-Snap (Groove Gurus) + Valeton Stock V1.8.2..."
                        if target == "gpsnap"
                        else "Verificando imagen local GP Forge (FRMW + SHA-256)..."
                        if target == "gpforge"
                        else "Buscando última versión Stock oficial en valeton.net..."
                    ),
                    "startedAt": datetime.datetime.now().isoformat(timespec="seconds"),
                }
            )

        self._thread = threading.Thread(
            target=self._run_fetch_and_flash_thread,
            args=(target, bool(preserve_nams)),
            name="gp200-auto-updater",
            daemon=True,
        )
        self._thread.start()
        return self.get_status()

    def _run_fetch_and_flash_thread(self, target: str, preserve_nams: bool):
        from . import firmware as fw_mod

        def on_msg(msg: str):
            if self._cancel_event.is_set():
                raise RuntimeError("Actualización cancelada por el usuario.")
            self._update(phase="downloading", message=msg)

        try:
            preserved_count = 0
            if target == "mod":
                # If GP-200 is in Normal Mode and preserve_nams is requested, ensure device is connected before reading NAMs
                if preserve_nams and self.device is not None and not self.device.connected:
                    usb_now = detect_usb_mode()
                    if usb_now.get("normalReady"):
                        try:
                            on_msg("Conectando a la GP-200 para leer tus NAMs actuales...")
                            self.device.connect()
                        except Exception:
                            pass
                raw, fname, _, preserved_count = fw_mod.fetch_latest_mod_bin(
                    device=self.device,
                    preserve_nams=preserve_nams,
                    progress_cb=on_msg,
                )
            elif target == "gpsnap":
                from . import gpsnap as gpsnap_mod

                raw, fname, _ = gpsnap_mod.build_latest_gpsnap_bin(progress_cb=on_msg)
            elif target == "gpforge":
                local_gpf = fw_mod.find_local_gpforge_bin()
                if not local_gpf or not os.path.isfile(local_gpf["path"]):
                    raise RuntimeError(
                        "No se encontró un archivo GP200_GPForge.bin local. Descargalo desde el Discord oficial de GP Forge y cargalo en esta tarjeta."
                    )
                on_msg(f"Cargando imagen local verificada {local_gpf['name']}...")
                with open(local_gpf["path"], "rb") as gf:
                    raw = gf.read()
                fname = local_gpf["name"]
            else:
                raw, fname, _ = fw_mod.fetch_latest_stock_bin(progress_cb=on_msg)

            if self._cancel_event.is_set():
                raise RuntimeError("Actualización cancelada antes de escribir en la GP-200.")

            image = inspect_frmw_image(raw, fname)
            self._update(
                filename=image.filename,
                imageSha256=image.sha256,
                message=(
                    f"Imagen lista: {image.filename}"
                    + (f" ({preserved_count} NAMs conservados)" if preserved_count > 0 else "")
                    + ". Iniciando transferencia..."
                ),
            )
            self._pause_editor_midi()
            usb = detect_usb_mode()
            self._run_auto_flash_thread(image, usb)
        except Exception as e:
            with self._lock:
                self.state.update(
                    {
                        "running": False,
                        "phase": "error",
                        "completed": False,
                        "error": str(e),
                        "finishedAt": datetime.datetime.now().isoformat(timespec="seconds"),
                        "message": str(e),
                    }
                )
                self.active = False

    def _trigger_bootloader_entry(self, normal_midi_path: str):
        """Send official Valeton Normal->Update entry frames on 84EF:002A."""
        io = create_bootloader_io(normal_midi_path)
        try:
            io.open()
            io.write_frame(PKT_ENTER_BOOT_1, timeout=3.0)
            time.sleep(0.08)
            io.write_frame(PKT_ENTER_BOOT_2, timeout=3.0)
            time.sleep(0.12)
        finally:
            io.close()

    def _wait_for_bootloader_usb(self, auto_timeout: float = 12.0, manual_timeout: float = 90.0) -> str:
        """Wait for 84EF:002B to enumerate; if auto-entry didn't trigger, guide user seamlessly and auto-continue."""
        t0 = time.monotonic()
        while time.monotonic() - t0 < auto_timeout:
            if self._cancel_event.is_set():
                raise RuntimeError("Actualización cancelada antes de entrar al Modo Update.")
            u = detect_usb_mode()
            if u["bootloaderReady"] and u["midiPath"]:
                time.sleep(0.25)  # Let USB-MIDI endpoint settle cleanly after enumeration
                return u["midiPath"]
            time.sleep(0.12)

        # Fallback: wait smoothly for manual combo without losing the session
        self._update(
            phase="waiting_bootloader",
            message=(
                "La pedalera no pasó sola a Modo Update. Desenchufá los 9V, mantené los 2 footswitches "
                "centrales superiores + la perilla PARA y volvé a enchufarla (continuará automáticamente)..."
            ),
        )
        t1 = time.monotonic()
        while time.monotonic() - t1 < manual_timeout:
            if self._cancel_event.is_set():
                raise RuntimeError("Actualización cancelada mientras esperaba el Modo Update.")
            u = detect_usb_mode()
            if u["bootloaderReady"] and u["midiPath"]:
                time.sleep(0.45)
                return u["midiPath"]
            time.sleep(0.3)
        raise TimeoutError(
            "No se detectó la GP-200 en Modo Update (84EF:002B) a tiempo. Intentá de nuevo."
        )

    def _run_auto_flash_thread(self, image: FrmwImage, initial_usb: dict):
        try:
            boot_midi_path = initial_usb.get("midiPath") if initial_usb.get("bootloaderReady") else None
            if not boot_midi_path:
                normal_path = initial_usb.get("midiPath")
                if normal_path:
                    self._update(
                        phase="entering_bootloader",
                        message="Enviando señal para reiniciar la GP-200 en Modo Update automáticamente...",
                    )
                    for attempt in range(2):
                        try:
                            self._trigger_bootloader_entry(normal_path)
                        except Exception:
                            pass
                        t_chk = time.monotonic()
                        switched = False
                        while time.monotonic() - t_chk < 3.0:
                            u_chk = detect_usb_mode()
                            if u_chk.get("bootloaderReady") or not u_chk.get("normalReady"):
                                switched = True
                                break
                            time.sleep(0.15)
                        if switched:
                            break
                        u_now = detect_usb_mode()
                        normal_path = u_now.get("midiPath") or normal_path
                boot_midi_path = self._wait_for_bootloader_usb()
            io = create_bootloader_io(boot_midi_path)
            self.execute_flash_sync(image, io, wait_for_usb_return=True)
        except Exception as e:
            with self._lock:
                if self.state.get("phase") != "error":
                    self.state.update(
                        {
                            "running": False,
                            "phase": "error",
                            "completed": False,
                            "error": str(e),
                            "finishedAt": datetime.datetime.now().isoformat(timespec="seconds"),
                            "message": str(e),
                        }
                    )
        finally:
            with self._lock:
                self.active = False

    def execute_flash_sync(
        self,
        image: FrmwImage,
        io: BootloaderIo,
        wait_for_usb_return: bool = False,
        announcement_gap_sec: float = ANNOUNCEMENT_GAP_SEC,
    ) -> dict:
        """Core sequential state machine (used by live thread AND offline simulator tests)."""
        os.makedirs(FLASH_LOGS_DIR, exist_ok=True)
        ts = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
        log_path = os.path.join(FLASH_LOGS_DIR, f"flash_{ts}_{image.version_tag}.log")
        log_lines: list[str] = []

        def log(msg: str):
            line = f"[{datetime.datetime.now().strftime('%H:%M:%S.%f')[:-3]}] {msg}"
            log_lines.append(line)

        def flush_log():
            try:
                with open(log_path, "w", encoding="utf-8") as f:
                    f.write("\n".join(log_lines) + "\n")
            except OSError:
                pass

        def check_cancel():
            if self._cancel_event.is_set():
                raise RuntimeError(
                    "Flasheo cancelado por el usuario. No se envió comando de reinicio (0x09). "
                    "Reiniciá la GP-200 en Modo Update (2 footswitches centrales superiores + PARA) para reintentar."
                )

        def expect_reply(phase_desc: str, timeout: float = ACTION_TIMEOUT_SEC) -> bytes:
            reply = io.read_frame(timeout=timeout)
            if reply is None:
                raise TimeoutError(f"Timeout esperando respuesta en {phase_desc} ({timeout:.0f}s).")
            if not is_safe_frame(reply):
                raise IOError(f"Frame SysEx malformado en {phase_desc}: {reply[:24].hex()}")
            if reply == PKT_GLOBAL_ERROR:
                raise IOError(f"La GP-200 devolvió error global (F0 7E 48 06 F7) en {phase_desc}.")
            return reply

        self._update(logFile=log_path)
        log(f"Start flash: file={image.filename} sha256={image.sha256} model={image.model} tag={image.version_tag}")
        io.open()
        try:
            # Phase 0: Bootloader Identity
            self._update(phase="identity", message="Consultando identidad del bootloader (0x01)...")
            io.write_frame(PKT_IDENTITY_QUERY)
            ident_raw = expect_reply("Identidad (0x01)")
            ident = decode_bootloader_identity(ident_raw)
            if ident["productRaw"] != image.product_raw:
                raise ValueError(
                    f"Modelo incompatible: bootloader='{ident['product']}', archivo='{image.model}'."
                )
            chunk = ident["chunkBytes"]
            section_counts = [
                math.ceil(image.sections[slot].length / chunk) for _, slot, _ in WIRE_SECTIONS
            ]
            total_blocks = sum(section_counts)
            log(
                f"Bootloader identity OK: product={ident['product']} version={ident['version']} "
                f"chunk={chunk} total_blocks={total_blocks}"
            )
            self._update(
                bootloaderProduct=ident["product"],
                bootloaderVersion=ident["version"],
                chunkBytes=chunk,
                totalBlocks=total_blocks,
                blocksSent=0,
                percent=0.0,
            )

            # Phases 1..4: Transfer all 4 FRMW sections in exact native wire order
            sent_blocks = 0
            t_start = time.monotonic()
            for sec_idx, (selector, raw_slot, sec_label) in enumerate(WIRE_SECTIONS):
                check_cancel()
                sec = image.sections[raw_slot]
                sec_data = image.raw[sec.file_offset : sec.file_offset + sec.length]
                block_count = section_counts[sec_idx]
                log(
                    f"Section {sec_idx + 1}/4: selector=0x{selector:02X} slot={raw_slot} "
                    f"len={sec.length} blocks={block_count}"
                )
                self._update(
                    phase="section_setup",
                    sectionIndex=sec_idx + 1,
                    sectionLabel=sec_label,
                    message=f"Preparando {sec_label} ({block_count} bloques)...",
                )

                # Step A: Announcement (0x0B) + silent gap (>= 30ms)
                io.write_frame(image.announcement)
                if announcement_gap_sec > 0:
                    unsolicited = io.read_frame(timeout=announcement_gap_sec)
                    if unsolicited is not None:
                        raise IOError(
                            f"Tráfico inesperado tras anuncio 0x0B en sección {sec_idx + 1}: {unsolicited.hex()}"
                        )

                # Step B: Section Request (0x7F <selector>)
                io.write_frame(build_section_request(selector))
                req_reply = expect_reply(f"SectionRequest 0x{selector:02X}")
                if len(req_reply) < 6 or req_reply[4] == 0x7E:
                    raise IOError(
                        f"Sección {sec_idx + 1} (0x{selector:02X}) rechazada por el bootloader: {req_reply.hex()}"
                    )

                # Step C: Descriptor (0x02 + BE u32 len + BE u32 block_count)
                io.write_frame(build_descriptor(sec.length, block_count))
                desc_reply = expect_reply(f"Descriptor sección {sec_idx + 1}")
                if len(desc_reply) < 6 or desc_reply[4] != 0x7F:
                    status_b = desc_reply[4] if len(desc_reply) >= 5 else -1
                    raise IOError(
                        f"Descriptor rechazado en sección {sec_idx + 1} (status=0x{status_b:02X}, esperado 0x7F)."
                    )

                # Step D: Data blocks (0x04) — ACK verified on EVERY SINGLE BLOCK
                # 1-block lookahead CPU pipelining: builds packet (cursor+1) WHILE USB/GP-200
                # is transferring & acknowledging block (cursor), so write(cursor+1) fires immediately!
                self._update(phase="flashing", message=f"Escribiendo {sec_label}...")
                pkt = build_block_packet(0, chunk, sec_data[0:chunk]) if block_count > 0 else b""
                for cursor in range(block_count):
                    if (cursor & 63) == 0:
                        check_cancel()
                    io.write_frame(pkt)
                    next_cursor = cursor + 1
                    if next_cursor < block_count:
                        next_off = next_cursor * chunk
                        next_pkt = build_block_packet(next_cursor, chunk, sec_data[next_off : next_off + chunk])
                    else:
                        next_pkt = b""
                    blk_reply = expect_reply(f"Bloque {cursor + 1}/{block_count} (sección {sec_idx + 1})")
                    if blk_reply is not PKT_ACK and (len(blk_reply) < 6 or blk_reply[4] != 0x7F):
                        status_b = blk_reply[4] if len(blk_reply) >= 5 else -1
                        raise IOError(
                            f"Bloque {cursor + 1}/{block_count} de sección {sec_idx + 1} rechazado "
                            f"(status=0x{status_b:02X}, esperado ACK 0x7F). Transferencia detenida."
                        )
                    pkt = next_pkt
                    sent_blocks += 1
                    if sent_blocks == total_blocks or (sent_blocks & 63) == 0:
                        elapsed = max(0.001, time.monotonic() - t_start)
                        rate = sent_blocks / elapsed
                        eta = int((total_blocks - sent_blocks) / rate) if rate > 0 else None
                        pct = round((sent_blocks * 100.0) / total_blocks, 1)
                        self._update(
                            blocksSent=sent_blocks,
                            percent=pct,
                            blocksPerSec=round(rate, 1),
                            etaSec=eta,
                            message=f"{sec_label} · bloque {sent_blocks:,}/{total_blocks:,} ({pct}%)",
                        )

                # Step E: Section Terminator (0x05 7B)
                io.write_frame(PKT_SECTION_TERMINATOR)
                term_reply = expect_reply(f"Terminador sección {sec_idx + 1} (0x05 7B)")
                if len(term_reply) < 6 or term_reply[4] != 0x7F:
                    raise IOError(
                        f"Terminador rechazado en sección {sec_idx + 1}: {term_reply.hex()}"
                    )
                log(f"Section {sec_idx + 1}/4 complete ({block_count} blocks ACK'd).")

            # Phase 5: Terminal Query (0x07) — wait for opcode 0x07 response
            self._update(
                phase="finalizing",
                blocksSent=sent_blocks,
                percent=100.0,
                etaSec=0,
                message="Consultando estado final del bootloader (0x07)...",
            )
            io.write_frame(PKT_TERMINAL_QUERY)
            deadline = time.monotonic() + ACTION_TIMEOUT_SEC
            got_terminal_07 = False
            while time.monotonic() < deadline:
                rem = max(0.05, deadline - time.monotonic())
                frame = expect_reply("Consulta final (0x07)", timeout=rem)
                opcode = frame[3]
                if opcode not in (0x03, 0x07):
                    raise IOError(f"Respuesta inesperada tras 0x07: {frame.hex()}")
                _decode_nibbles(frame[4:-1])  # verify valid even nibbles
                if opcode == 0x07:
                    got_terminal_07 = True
                    log(f"Terminal query 0x07 accepted: {frame.hex()}")
                    break
                log(f"Terminal status 0x03 observed: {frame.hex()}")
            if not got_terminal_07:
                raise TimeoutError("No llegó confirmación 0x07 del bootloader tras finalizar las 4 secciones.")

            # Phase 6: Finish & Reboot (0x09) — sent ONCE
            self._update(
                phase="rebooting",
                message="Enviando orden de reinicio a la GP-200 (0x09)...",
            )
            io.write_frame(PKT_FINISH_REBOOT)
            log("Finish & Reboot (0x09) sent.")
            io.close()

            reconnected = False
            if wait_for_usb_return:
                self._update(
                    phase="waiting_reboot",
                    message="¡Escritura completada (100%)! Esperando que la GP-200 reinicie en Modo Normal...",
                )
                wait_deadline = time.monotonic() + 25.0
                while time.monotonic() < wait_deadline:
                    u = detect_usb_mode()
                    if u["normalReady"]:
                        reconnected = True
                        break
                    time.sleep(0.25)

            finished_at = datetime.datetime.now().isoformat(timespec="seconds")
            final_msg = (
                "¡Actualización completada! La GP-200 ya reinició en Modo Normal (84EF:002A). Tocá «Reconectar» en el editor."
                if reconnected
                else "¡Actualización enviada al 100%! Si la GP-200 no reinició sola en unos segundos, apagala y prendela normalmente."
            )
            log(f"SUCCESS: sent_blocks={sent_blocks} reconnected_normal={reconnected}")
            flush_log()
            self._update(
                running=False,
                phase="done",
                completed=True,
                reconnectedNormal=reconnected,
                error=None,
                finishedAt=finished_at,
                message=final_msg,
            )
            return self.get_status()
        except Exception as e:
            log(f"ERROR: {e}")
            flush_log()
            self._update(
                running=False,
                phase="error",
                completed=False,
                error=str(e),
                finishedAt=datetime.datetime.now().isoformat(timespec="seconds"),
                message=f"Error durante la actualización: {e}",
            )
            raise
        finally:
            try:
                io.close()
            except Exception:
                pass

    def _run_flash_thread(self, image: FrmwImage, io: BootloaderIo, wait_for_usb_return: bool):
        try:
            self.execute_flash_sync(image, io, wait_for_usb_return=wait_for_usb_return)
        except Exception:
            pass
        finally:
            with self._lock:
                self.active = False
