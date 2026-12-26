"""Low-level GP-200 SysEx framing, TLV codec, MXE1/SFU1 and ALSA/WinMM raw MIDI transport."""
import glob
import os
import queue
import secrets
import select
import struct
import sys
import threading
import time
import zlib

IS_WINDOWS = sys.platform == "win32"
IS_MACOS = sys.platform == "darwin"
USE_MIDI_BACKEND = IS_WINDOWS or IS_MACOS

MAGIC = bytes([0x21, 0x25, 0x7E, 0x47, 0x50, 0x2D, 0x32])
MXE_RECORD_TYPE = 0x1009
MXE_MARKER = 0x584D
MXE_MAGIC = 0x3145584D
MXE_VERSION = 1

SFU_MARKER = 0x5346
SFU_MAGIC = 0x31554653
SFU2_MAGIC = 0x32554653
MBS2_MAGIC = 0x3253424D

CAP_FLAGS = {
    1: "CoherentActive",
    2: "UniversalSlotSix",
    4: "SlotElevenParameter12",
    8: "Chain",
    16: "SceneSnapshot",
    32: "SceneRestore",
    64: "SceneBase",
    128: "NamNames",
    256: "PresetAdmission",
    512: "NamUpload",
    1024: "NamRecovery",
    2048: "CabMap",
    4096: "BranchPan",
    8192: "DrumLive",
    16384: "DrumBank",
    32768: "DrumLength",
    131072: "AutoCabMatch",
}

# Servicios MXE1 del Mod Goaltoday (0.8.1+ / 0.8.4+)
MXE_SVC_FXLAB = 6
MXE_SVC_SCENES_V2 = 7
MXE_SVC_DRUM = 0x44


def crc32_bytes(data: bytes) -> int:
    return zlib.crc32(data) & 0xFFFFFFFF


def _winmm_err_desc(code: int) -> str:
    """Human-readable Spanish explanation for common Windows WinMM MMRESULT error codes."""
    table = {
        1: "error general de WinMM",
        2: "ID de puerto MIDI inválido o pedalera desconectada",
        4: "puerto MIDI ocupado por otro programa (cerrá Valeton GP-200 Editor, DAWs o pestañas web MIDI)",
        7: "sin memoria disponible en el driver MIDI",
        11: "parámetro o cabecera MIDIHDR inválida",
        64: "el driver MIDI todavía está procesando buffers",
        65: "cabecera MIDI no preparada",
    }
    msg = table.get(int(code))
    return f"código {code}: {msg}" if msg else f"código {code}"


def _winmm_find_ports() -> tuple[int, int, str]:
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
    winmm.midiInMessage.argtypes = [ctypes.c_void_p, wintypes.UINT, ctypes.c_void_p, ctypes.c_size_t]
    winmm.midiInMessage.restype = wintypes.UINT
    winmm.midiOutMessage.argtypes = [ctypes.c_void_p, wintypes.UINT, ctypes.c_void_p, ctypes.c_size_t]
    winmm.midiOutMessage.restype = wintypes.UINT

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

    def _query_iface(is_in: bool, idx: int) -> str:
        fn = winmm.midiInMessage if is_in else winmm.midiOutMessage
        try:
            sz = wintypes.DWORD(0)
            if fn(ctypes.c_void_p(idx), 0x0802, ctypes.byref(sz), 0) != 0 or sz.value < 4 or sz.value > 4096:
                return ""
            buf = ctypes.create_unicode_buffer(sz.value // 2 + 2)
            if fn(ctypes.c_void_p(idx), 0x0801, ctypes.byref(buf), sz.value) != 0:
                return ""
            return (buf.value or "").lower()
        except Exception:
            return ""

    def is_boot(name: str, iface: str) -> bool:
        if "vid_84ef&pid_002b" in iface:
            return True
        u = (name or "").upper()
        return ("GP200" in u or "GP-200" in u or "VALETON" in u) and any(k in u for k in ("UPDATE", "BOOT", "DFU"))

    def is_gp(name: str, iface: str) -> bool:
        if "vid_84ef&pid_002a" in iface:
            return True
        u = (name or "").upper()
        return ("GP200" in u or "GP-200" in u or "VALETON" in u) and not is_boot(name, iface)

    in_idx, out_idx, dev_name = -1, -1, ""
    saw_boot = False
    seen_in: list[str] = []
    seen_out: list[str] = []
    for i in range(winmm.midiInGetNumDevs()):
        caps = MIDIINCAPSW()
        if winmm.midiInGetDevCapsW(i, ctypes.byref(caps), ctypes.sizeof(caps)) == 0:
            if caps.szPname:
                seen_in.append(caps.szPname)
            iface = _query_iface(True, i)
            if is_boot(caps.szPname, iface):
                saw_boot = True
                continue
            if is_gp(caps.szPname, iface) and in_idx < 0:
                in_idx = i
                dev_name = caps.szPname
    for i in range(winmm.midiOutGetNumDevs()):
        caps = MIDIOUTCAPSW()
        if winmm.midiOutGetDevCapsW(i, ctypes.byref(caps), ctypes.sizeof(caps)) == 0:
            if caps.szPname:
                seen_out.append(caps.szPname)
            iface = _query_iface(False, i)
            if is_boot(caps.szPname, iface):
                saw_boot = True
                continue
            if is_gp(caps.szPname, iface) and out_idx < 0:
                out_idx = i
                if not dev_name:
                    dev_name = caps.szPname
    if in_idx < 0 or out_idx < 0:
        if saw_boot:
            raise FileNotFoundError(
                "La GP-200 está conectada en Modo Update / Bootloader (84EF:002B), no en Modo Normal. "
                "Usá la pestaña Firmware para flashear o reiniciá la pedalera normalmente."
            )
        ports_hint = ""
        if seen_in or seen_out:
            ports_hint = f" (Puertos WinMM IN={seen_in[:4]} OUT={seen_out[:4]})"
        raise FileNotFoundError(f"No se detectó la Valeton GP-200 por USB-MIDI en Windows (WinMM).{ports_hint}")
    return in_idx, out_idx, f"WinMM:{dev_name}"


def _card_usb_pid(card_path: str) -> tuple[str, str]:
    cur = os.path.realpath(os.path.join(card_path, "device"))
    for _ in range(8):
        vid_p = os.path.join(cur, "idVendor")
        pid_p = os.path.join(cur, "idProduct")
        if os.path.isfile(vid_p) and os.path.isfile(pid_p):
            try:
                with open(vid_p, "r", encoding="utf-8", errors="ignore") as f:
                    vid = f.read().strip().lower()
                with open(pid_p, "r", encoding="utf-8", errors="ignore") as f:
                    pid = f.read().strip().lower()
                return vid, pid
            except OSError:
                return "", ""
        parent = os.path.dirname(cur)
        if parent == cur:
            break
        cur = parent
    return "", ""


def find_gp200_midi() -> str:
    if IS_WINDOWS:
        _, _, label = _winmm_find_ports()
        return label
    if IS_MACOS:
        from . import coremidi_mac
        _, _, label = coremidi_mac.find_gp200_ports(want_bootloader=False)
        return label
    saw_bootloader = False
    for card_path in sorted(glob.glob("/sys/class/sound/card*")):
        vid, pid = _card_usb_pid(card_path)
        if vid == "84ef" and pid == "002b":
            saw_bootloader = True
            continue
        id_file = os.path.join(card_path, "id")
        if os.path.exists(id_file):
            with open(id_file, "r", encoding="utf-8", errors="ignore") as f:
                cid = f.read().strip()
            if (vid == "84ef" and pid == "002a") or "GP200" in cid.upper() or "GP-200" in cid.upper():
                num = os.path.basename(card_path).replace("card", "")
                dev = f"/dev/snd/midiC{num}D0"
                if os.path.exists(dev):
                    return dev
    if saw_bootloader:
        raise FileNotFoundError(
            "La GP-200 está conectada en Modo Update / Bootloader (84EF:002B), no en Modo Normal. "
            "Usá la pestaña Firmware para flashear o reiniciá la pedalera normalmente."
        )
    raise FileNotFoundError("No se detectó la Valeton GP-200 por USB-MIDI (/dev/snd/midiC*D0).")


def encode_frames(cmd: int, records: list[tuple[int, bytes]]) -> list[bytes]:
    payload = bytearray()
    for rtype, val in records:
        if len(val) > 0xFFFF:
            raise ValueError(f"Registro TLV 0x{rtype:04X} demasiado largo ({len(val)}B)")
        payload += struct.pack("<HH", rtype, len(val))
        payload += val
    total = len(payload)
    if total < 1 or total > 16383:
        raise ValueError(f"Longitud de payload SysEx inválida: {total}")
    frames = []
    for offset in range(0, total, 183):
        chunk = payload[offset : offset + 183]
        f = bytearray([0xF0])
        f += MAGIC
        f += bytes([cmd, total & 0x7F, total >> 7, offset & 0x7F, offset >> 7])
        for b in chunk:
            f.append(b >> 4)
            f.append(b & 0x0F)
        f.append(0xF7)
        frames.append(bytes(f))
    return frames


def build_read_request(kind: str, slot: int = 0) -> list[bytes]:
    if not (0 <= slot <= 255):
        raise ValueError("Slot fuera de rango (0..255)")
    if kind == "identity":
        payload = struct.pack("<HH", 0x2001, 0)
    elif kind == "state":
        payload = struct.pack("<HH", 0x1006, 0)
    elif kind == "active_preset":
        payload = struct.pack("<HHHHHHHH", 0, 4, 0, slot, 1, 4, 0xFFFF, slot)
    elif kind == "saved_preset":
        payload = struct.pack("<HHHHHHHH", 0, 4, 1, slot, 1, 4, slot, slot)
    else:
        raise ValueError(f"Tipo de consulta desconocido: {kind}")
    f = bytearray([0xF0]) + MAGIC + bytes([0x11, len(payload), 0, 0, 0])
    for b in payload:
        f.append(b >> 4)
        f.append(b & 0x0F)
    f.append(0xF7)
    return [bytes(f)]


def decode_frame(frame: bytes):
    if len(frame) < 14 or frame[0] != 0xF0 or frame[-1] != 0xF7 or frame[1:8] != MAGIC:
        return None
    if any(b >= 128 for b in frame[8:13]):
        return None
    nibble_len = len(frame) - 14
    if nibble_len % 2 != 0:
        return None
    payload = bytearray(nibble_len // 2)
    for i in range(len(payload)):
        hi = frame[13 + 2 * i]
        lo = frame[14 + 2 * i]
        if hi > 15 or lo > 15:
            return None
        payload[i] = (hi << 4) | lo
    cmd = frame[8]
    total = frame[9] + 128 * frame[10]
    offset = frame[11] + 128 * frame[12]
    if offset + len(payload) > total:
        return None
    return cmd, total, offset, bytes(payload)


def parse_records(payload: bytes) -> list[tuple[int, bytes]]:
    recs = []
    at = 0
    while at < len(payload):
        if len(payload) - at < 4:
            raise ValueError("Cabecera TLV truncada")
        rtype, size = struct.unpack_from("<HH", payload, at)
        at += 4
        if at + size > len(payload):
            raise ValueError("Registro TLV truncado")
        recs.append((rtype, payload[at : at + size]))
        at += size
    return recs


def validate_write_record(rtype: int, val: bytes):
    """Safety guard matching Goaltoday's DeviceMidi.ValidateWrite: blocks dangerous/system writes."""
    allowed_lens = {
        0: (4,),
        1: (4,),
        2: (88,),
        5: (12,),
        6: (4,),
        7: (20,),
        8: (16,),
        9: (20,),
        10: (20,),
        11: (44,),
        12: (12,),
        13: (4,),
        14: (8,),
        15: (8,),
        16: (4,),
        19: (4,),
        20: (68,),
        21: (4,),
        22: (8,),
        0x1001: (4,),
        0x1005: (8,),
        0x1008: (4,),
        0x100A: (4120,),
        0x100C: (20,),
        0x100F: (4,),
        0x1011: (4,),
        0x1013: (0x2018,),
        0x1015: (20,),
        0x2003: (20,),
        0x2009: (4,),
    }
    if rtype not in allowed_lens or len(val) not in allowed_lens[rtype]:
        raise ValueError(f"Escritura TLV bloqueada por seguridad: 0x{rtype:04X} ({len(val)}B)")
    if rtype == 0x1008:
        sel = struct.unpack_from("<H", val, 0)[0]
        if sel in (37, 38):
            raise ValueError("Operación de sistema / factory reset bloqueada por seguridad.")


class _WinMmMidiBackend:
    """Zero-dependency Windows WinMM SysEx transport using ctypes (MOM_DONE callback + Win64-safe ABI)."""

    def __init__(self):
        import ctypes
        from ctypes import wintypes

        self.ctypes = ctypes
        # Use a dedicated WinDLL instance so argtypes NEVER collide with flasher.py or other modules!
        self.winmm = ctypes.WinDLL("winmm")
        self.h_in = ctypes.c_void_p()
        self.h_out = ctypes.c_void_p()
        self.rx_queue: queue.Queue[bytes] = queue.Queue()
        self._requeue_q: queue.Queue[int | None] = queue.Queue()
        self._requeue_thread: threading.Thread | None = None
        self._tx_done = threading.Event()
        self._closed = False
        self._disconnected = False
        self._in_hdrs = []
        self._in_bufs = []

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
        self.MIDIHDR = MIDIHDR
        self.CALLBACK_TYPE = ctypes.WINFUNCTYPE(
            None, ctypes.c_void_p, wintypes.UINT, ctypes.c_size_t, ctypes.c_size_t, ctypes.c_size_t
        )
        self._cb_ref = self.CALLBACK_TYPE(self._on_midi_in)
        self._out_cb_ref = self.CALLBACK_TYPE(self._on_midi_out)

        # Explicit Win64 pointer-safe ctypes signatures (prevents 64-bit HMIDIIN/LPMIDIHDR truncation!)
        w = self.winmm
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
        w.midiOutShortMsg.argtypes = [ctypes.c_void_p, wintypes.DWORD]
        w.midiOutShortMsg.restype = wintypes.UINT
        w.midiOutReset.argtypes = [ctypes.c_void_p]
        w.midiOutClose.argtypes = [ctypes.c_void_p]

    def _on_midi_out(self, hmidi, wmsg, dwinst, dwparam1, dwparam2):
        # MOM_DONE = 0x3C9 — instant wakeup instead of 15.6ms Windows sleep timer polling!
        if wmsg == 0x3C9:
            self._tx_done.set()
        elif wmsg == 0x3C8:  # MOM_CLOSE
            self._disconnected = True
            self._tx_done.set()

    def _on_midi_in(self, hmidi, wmsg, dwinst, dwparam1, dwparam2):
        # MIM_CLOSE = 0x3C2 — USB device unplugged or closed
        if wmsg == 0x3C2:
            if not self._closed:
                self._disconnected = True
            return
        # MIM_LONGDATA = 0x3C4 — NEVER call midiInAddBuffer or acquire blocking locks inside midiInProc!
        if self._closed or wmsg != 0x3C4 or not dwparam1:
            return
        try:
            hdr = self.ctypes.cast(dwparam1, self.ctypes.POINTER(self.MIDIHDR)).contents
            n = int(hdr.dwBytesRecorded)
            if n > 0 and hdr.lpData:
                raw = self.ctypes.string_at(hdr.lpData, n)
                self.rx_queue.put(raw)
            if not self._closed and not self._disconnected:
                self._requeue_q.put(int(dwparam1))
        except Exception:
            pass

    def _requeue_loop(self):
        while not self._closed and not self._disconnected:
            try:
                ptr = self._requeue_q.get(timeout=0.1)
            except queue.Empty:
                continue
            if ptr is None or self._closed or self._disconnected or not self.h_in.value:
                break
            try:
                hdr = self.ctypes.cast(ptr, self.ctypes.POINTER(self.MIDIHDR)).contents
                hdr.dwBytesRecorded = 0
                rc = self.winmm.midiInAddBuffer(self.h_in, ptr, self.ctypes.sizeof(self.MIDIHDR))
                if rc not in (0, 64):  # 64 = still playing / closing
                    self._disconnected = True
                    break
            except Exception:
                pass

    def open(self) -> str:
        in_idx, out_idx, label = _winmm_find_ports()
        self._closed = False
        self._disconnected = False
        self._tx_done.clear()
        CALLBACK_FUNCTION = 0x00030000
        rc_in = self.winmm.midiInOpen(
            self.ctypes.byref(self.h_in), in_idx, self._cb_ref, 0, CALLBACK_FUNCTION
        )
        if rc_in != 0:
            raise IOError(f"WinMM midiInOpen falló ({_winmm_err_desc(rc_in)})")
        rc_out = self.winmm.midiOutOpen(
            self.ctypes.byref(self.h_out), out_idx, self._out_cb_ref, 0, CALLBACK_FUNCTION
        )
        if rc_out != 0:
            self.winmm.midiInClose(self.h_in)
            self.h_in = self.ctypes.c_void_p()
            raise IOError(f"WinMM midiOutOpen falló ({_winmm_err_desc(rc_out)})")

        # Queue 16 x 4KB SysEx receive buffers to handle full-bank/MXE1 bursts smoothly
        for _ in range(16):
            buf = self.ctypes.create_string_buffer(4096)
            hdr = self.MIDIHDR()
            hdr.lpData = self.ctypes.addressof(buf)
            hdr.dwBufferLength = 4096
            rc_p = self.winmm.midiInPrepareHeader(self.h_in, self.ctypes.byref(hdr), self.ctypes.sizeof(hdr))
            if rc_p != 0:
                self.close()
                raise IOError(f"WinMM midiInPrepareHeader falló ({_winmm_err_desc(rc_p)})")
            rc_a = self.winmm.midiInAddBuffer(self.h_in, self.ctypes.byref(hdr), self.ctypes.sizeof(hdr))
            if rc_a != 0:
                self.close()
                raise IOError(f"WinMM midiInAddBuffer falló ({_winmm_err_desc(rc_a)})")
            self._in_bufs.append(buf)
            self._in_hdrs.append(hdr)
        self._requeue_thread = threading.Thread(target=self._requeue_loop, name="winmm-requeue", daemon=True)
        self._requeue_thread.start()
        self.winmm.midiInStart(self.h_in)
        return label

    def drain(self):
        while True:
            try:
                self.rx_queue.get_nowait()
            except queue.Empty:
                break

    def write(self, data: bytes):
        if self._closed or self._disconnected or not self.h_out.value:
            raise IOError("Puerto MIDI Windows desconectado o cerrado")
        buf = self.ctypes.create_string_buffer(data, len(data))
        hdr = self.MIDIHDR()
        hdr.lpData = self.ctypes.addressof(buf)
        hdr.dwBufferLength = len(data)
        rc_p = self.winmm.midiOutPrepareHeader(self.h_out, self.ctypes.byref(hdr), self.ctypes.sizeof(hdr))
        if rc_p != 0:
            raise IOError(f"WinMM midiOutPrepareHeader falló ({_winmm_err_desc(rc_p)})")
        self._tx_done.clear()
        rc = self.winmm.midiOutLongMsg(self.h_out, self.ctypes.byref(hdr), self.ctypes.sizeof(hdr))
        if rc != 0:
            self.winmm.midiOutUnprepareHeader(self.h_out, self.ctypes.byref(hdr), self.ctypes.sizeof(hdr))
            raise IOError(f"WinMM midiOutLongMsg falló ({_winmm_err_desc(rc)})")

        # Event-driven MOM_DONE wait (<0.1ms latency instead of 15.6ms Windows sleep timer)
        if not self._tx_done.wait(timeout=0.8) and (hdr.dwFlags & 0x01) == 0:
            self.winmm.midiOutReset(self.h_out)
            self._tx_done.wait(timeout=0.1)

        self.winmm.midiOutUnprepareHeader(self.h_out, self.ctypes.byref(hdr), self.ctypes.sizeof(hdr))
        if self._disconnected:
            raise IOError("Se desconectó el puerto MIDI Windows (WinMM)")

    def write_short(self, status: int, data1: int, data2: int):
        if self._closed or self._disconnected or not self.h_out.value:
            raise IOError("Puerto MIDI Windows desconectado o cerrado")
        msg = (status & 0xFF) | ((data1 & 0x7F) << 8) | ((data2 & 0x7F) << 16)
        rc = self.winmm.midiOutShortMsg(self.h_out, msg)
        if rc != 0:
            raise IOError(f"WinMM midiOutShortMsg falló ({_winmm_err_desc(rc)})")

    def read(self, timeout: float = 0.1) -> bytes:
        if self._disconnected:
            raise IOError("Se desconectó el puerto MIDI Windows (WinMM)")
        try:
            return self.rx_queue.get(timeout=timeout)
        except queue.Empty:
            if self._disconnected:
                raise IOError("Se desconectó el puerto MIDI Windows (WinMM)")
            return b""

    def close(self):
        self._closed = True
        self._tx_done.set()
        try:
            self._requeue_q.put(None)
        except Exception:
            pass
        if self._requeue_thread is not None and self._requeue_thread.is_alive():
            self._requeue_thread.join(timeout=0.35)
        self._requeue_thread = None
        if self.h_in.value:
            try:
                self.winmm.midiInStop(self.h_in)
                self.winmm.midiInReset(self.h_in)
                for hdr in self._in_hdrs:
                    self.winmm.midiInUnprepareHeader(self.h_in, self.ctypes.byref(hdr), self.ctypes.sizeof(hdr))
                self.winmm.midiInClose(self.h_in)
            except Exception:
                pass
            self.h_in = self.ctypes.c_void_p()
        if self.h_out.value:
            try:
                self.winmm.midiOutReset(self.h_out)
                self.winmm.midiOutClose(self.h_out)
            except Exception:
                pass
            self.h_out = self.ctypes.c_void_p()
        self._in_hdrs.clear()
        self._in_bufs.clear()


class RawMidiTransport:
    def __init__(self):
        self.lock = threading.RLock()
        self.fd: int | None = None
        self.winmm: _WinMmMidiBackend | None = None
        self.dev_path: str | None = None
        self.on_unsolicited = None

    @property
    def is_open(self) -> bool:
        return (self.winmm is not None) if USE_MIDI_BACKEND else (self.fd is not None)

    def open(self, force: bool = False) -> str:
        with self.lock:
            if USE_MIDI_BACKEND:
                if not force and self.winmm is not None and self.dev_path:
                    return self.dev_path
                self.close()
                if IS_WINDOWS:
                    be = _WinMmMidiBackend()
                else:
                    from .coremidi_mac import CoreMidiBackend
                    be = CoreMidiBackend(want_bootloader=False)
                dev = be.open()
                self.winmm = be
                self.dev_path = dev
                be.drain()
                return dev
            dev = find_gp200_midi()
            if not force and self.fd is not None and self.dev_path == dev:
                return dev
            self.close()
            self.fd = os.open(dev, os.O_RDWR | os.O_NONBLOCK)
            self.dev_path = dev
            self._drain()
            return dev

    def close(self):
        with self.lock:
            if self.winmm is not None:
                try:
                    self.winmm.close()
                except Exception:
                    pass
                self.winmm = None
            if self.fd is not None:
                try:
                    os.close(self.fd)
                except OSError:
                    pass
            self.fd = None
            self.dev_path = None

    def _dispatch_unsolicited_bytes(self, raw: bytes):
        if not raw or self.on_unsolicited is None:
            return
        in_sx = False
        buf = bytearray()
        asm_cmd = None
        asm_total = 0
        asm_buf = bytearray()
        for b in raw:
            if b >= 0xF8:
                continue
            if b == 0xF0:
                in_sx = True
                buf = bytearray([0xF0])
            elif in_sx:
                buf.append(b)
                if b == 0xF7:
                    in_sx = False
                    dec = decode_frame(bytes(buf))
                    if dec is None:
                        continue
                    cmd, total, offset, payload = dec
                    if offset == 0:
                        asm_cmd, asm_total, asm_buf = cmd, total, bytearray(payload)
                    elif asm_cmd == cmd and asm_total == total and offset == len(asm_buf):
                        asm_buf += payload
                    else:
                        asm_buf, asm_total = bytearray(), 0
                        continue
                    if len(asm_buf) == asm_total and asm_total > 0:
                        try:
                            recs = parse_records(bytes(asm_buf))
                            self.on_unsolicited(recs)
                        except Exception:
                            pass
                        asm_buf, asm_total = bytearray(), 0
                elif b >= 0x80:
                    in_sx = False

    def _drain(self):
        if USE_MIDI_BACKEND:
            if self.winmm is not None:
                if self.on_unsolicited is not None:
                    drained = bytearray()
                    while True:
                        c = self.winmm.read(0.0)
                        if not c:
                            break
                        drained.extend(c)
                    if drained:
                        self._dispatch_unsolicited_bytes(bytes(drained))
                else:
                    self.winmm.drain()
            return
        if self.fd is None:
            return
        drained = bytearray()
        while True:
            try:
                chunk = os.read(self.fd, 8192)
                if not chunk:
                    break
                if self.on_unsolicited is not None:
                    drained.extend(chunk)
            except (BlockingIOError, OSError):
                break
        if drained and self.on_unsolicited is not None:
            self._dispatch_unsolicited_bytes(bytes(drained))

    def _write_all(self, data: bytes):
        if USE_MIDI_BACKEND:
            if self.winmm is None:
                raise IOError("Puerto MIDI cerrado")
            try:
                self.winmm.write(data)
            except OSError:
                self.close()
                raise
            return
        if self.fd is None:
            raise IOError("Puerto MIDI cerrado")
        view = memoryview(data)
        sent = 0
        while sent < len(data):
            _, w, _ = select.select([], [self.fd], [], 1.0)
            if not w:
                self.close()
                raise TimeoutError("Timeout escribiendo en puerto MIDI")
            try:
                n = os.write(self.fd, view[sent:])
            except OSError as e:
                self.close()
                raise IOError(f"Se desconectó el puerto MIDI: {e}") from e
            sent += n

    def send_cc(self, cc: int, value: int, channel: int = 0):
        with self.lock:
            if (USE_MIDI_BACKEND and self.winmm is None) or (not USE_MIDI_BACKEND and self.fd is None):
                self.open()
            status = 0xB0 | (int(channel) & 0x0F)
            d1 = int(cc) & 0x7F
            d2 = int(value) & 0x7F
            if USE_MIDI_BACKEND:
                if self.winmm is None:
                    raise IOError("Puerto MIDI cerrado")
                try:
                    self.winmm.write_short(status, d1, d2)
                except OSError:
                    self.close()
                    raise
            else:
                self._write_all(bytes([status, d1, d2]))

    def exchange_frames(
        self,
        frames: list[bytes],
        match_fn=None,
        timeout: float = 3.0,
        frame_delay: float = 0.004,
    ) -> list[tuple[int, bytes]]:
        with self.lock:
            if (USE_MIDI_BACKEND and self.winmm is None) or (not USE_MIDI_BACKEND and self.fd is None):
                self.open()
            self._drain()
            for idx, f in enumerate(frames):
                self._write_all(f)
                if frame_delay > 0 and (idx + 1 < len(frames) or match_fn is None):
                    time.sleep(frame_delay)
            if match_fn is None:
                return []

            in_sysex = False
            cur_frame = bytearray()
            asm_cmd = None
            asm_total = 0
            asm_buf = bytearray()
            deadline = time.monotonic() + timeout
            while time.monotonic() < deadline:
                rem = max(0.01, deadline - time.monotonic())
                if USE_MIDI_BACKEND:
                    try:
                        data = self.winmm.read(min(rem, 0.1)) if self.winmm else b""
                    except OSError:
                        self.close()
                        raise
                    if not data:
                        continue
                else:
                    r, _, _ = select.select([self.fd], [], [], min(rem, 0.1))
                    if not r:
                        continue
                    try:
                        data = os.read(self.fd, 8192)
                    except BlockingIOError:
                        continue
                    except OSError as e:
                        self.close()
                        raise IOError(f"Se desconectó el puerto MIDI: {e}") from e

                for b in data:
                    if b >= 0xF8:
                        continue
                    if b == 0xF0:
                        in_sysex = True
                        cur_frame = bytearray([0xF0])
                    elif in_sysex:
                        cur_frame.append(b)
                        if b == 0xF7:
                            in_sysex = False
                            dec = decode_frame(bytes(cur_frame))
                            if dec is not None:
                                cmd, total, offset, payload = dec
                                if offset == 0:
                                    asm_cmd = cmd
                                    asm_total = total
                                    asm_buf = bytearray(payload)
                                elif asm_cmd == cmd and asm_total == total and offset == len(asm_buf):
                                    asm_buf += payload
                                else:
                                    asm_buf = bytearray()
                                    asm_total = 0
                                    continue
                                if len(asm_buf) == asm_total and asm_total > 0:
                                    try:
                                        recs = parse_records(bytes(asm_buf))
                                    except ValueError:
                                        asm_buf = bytearray()
                                        asm_total = 0
                                        continue
                                    asm_buf = bytearray()
                                    asm_total = 0
                                    if self.on_unsolicited is not None:
                                        try:
                                            self.on_unsolicited(recs)
                                        except Exception:
                                            pass
                                    if match_fn(recs):
                                        return recs
                        elif b >= 0x80:
                            in_sysex = False
            raise TimeoutError("Timeout esperando respuesta SysEx de la GP-200.")

    def write_records(self, records: list[tuple[int, bytes]], match_fn=None, timeout: float = 3.0):
        for rtype, val in records:
            validate_write_record(rtype, val)
        frames = encode_frames(0x12, records)
        delay = 0.002 if len(frames) > 1 else 0.0
        return self.exchange_frames(frames, match_fn=match_fn, timeout=timeout, frame_delay=delay)

    def mxe_request(
        self,
        service: int,
        op: int,
        revision: int = 0,
        arg0: int = 0,
        arg1: int = 0,
        payload: bytes = b"",
        timeout: float | None = None,
    ) -> tuple[int, int, int, int, bytes]:
        if timeout is None:
            # NAM commit, FX Lab persistent save (0.8.4) y commit del banco de batería (0.8.1) borran/escriben sectores Flash
            slow_commit = (
                (service == 5 and op == 3)
                or (service == MXE_SVC_FXLAB and op == 6)
                or (service == MXE_SVC_DRUM and op == 6)
            )
            timeout = 15.0 if slow_commit else (0.8 if service == 0 else 3.0)
        nonce = 0
        while nonce == 0:
            nonce = secrets.randbits(32)
        hdr = struct.pack(
            "<HBBIIHHIIII",
            MXE_MARKER,
            service,
            op,
            MXE_MAGIC,
            nonce,
            MXE_VERSION,
            0,
            revision & 0xFFFFFFFF,
            arg0 & 0xFFFFFFFF,
            arg1 & 0xFFFFFFFF,
            len(payload),
        )
        frames = encode_frames(0x11, [(MXE_RECORD_TYPE, hdr + payload)])

        def matches(recs):
            for rtype, rv in recs:
                if rtype == MXE_RECORD_TYPE and len(rv) >= 32:
                    mk, sv, op2, mg, nc = struct.unpack_from("<HBBII", rv, 0)
                    if mk == MXE_MARKER and sv == service and op2 == op and mg == MXE_MAGIC and nc == nonce:
                        return True
            return False

        recs = self.exchange_frames(frames, match_fn=matches, timeout=timeout, frame_delay=0.005)
        for rtype, rv in recs:
            if rtype == MXE_RECORD_TYPE and len(rv) >= 32:
                mk, sv, op2, mg, nc, ver, status, rev, a0, a1, plen = struct.unpack_from("<HBBIIHHIIII", rv, 0)
                if mk == MXE_MARKER and sv == service and op2 == op and mg == MXE_MAGIC and nc == nonce:
                    if ver != MXE_VERSION or len(rv) != 32 + plen:
                        raise ValueError("Respuesta MXE1 con versión o longitud inválida.")
                    return status, rev, a0, a1, rv[32 : 32 + plen]
        raise IOError("Respuesta MXE1 no encontrada.")

    def sfu_exchange(self, op: int = 0, slot: int = 0, action: int = 0, revision: int = 0) -> dict:
        nonce = secrets.randbelow(0x7FFFFFFE) + 1
        req = bytearray(32)
        struct.pack_into("<HHII", req, 0, SFU_MARKER, op, SFU_MAGIC, nonce)
        req[12] = 1
        req[13] = slot
        req[14] = action
        struct.pack_into("<I", req, 16, revision & 0xFFFFFFFF)
        frames = encode_frames(0x11, [(MXE_RECORD_TYPE, bytes(req))])

        def decode_sfu(rtype, b):
            if rtype != MXE_RECORD_TYPE or len(b) != 40:
                return None
            mk, rop, mg, rnc = struct.unpack_from("<HHII", b, 0)
            if mk != SFU_MARKER or mg != SFU_MAGIC or rnc != nonce or rop != op:
                return None
            if b[12] != 1 or b[13] > 3 or b[14] != 16 or b[15] not in (31, 35):
                raise ValueError("Cabecera SFU1 inválida.")
            if any(b[36:39]):
                raise ValueError("Bytes reservados SFU1 distintos de cero.")
            if ((0x09 + 0x10 + 40 + sum(b)) & 0xFF) != 0:
                raise ValueError("Checksum SFU1 inválido.")
            actions = list(b[20:36])
            rev = struct.unpack_from("<I", b, 16)[0]
            if b[13] != 1 and crc32_bytes(bytes(actions)) != rev:
                raise ValueError("CRC de tabla SFU1 no coincide.")
            return {"actions": actions, "revision": rev, "status": b[13], "backend": "sfu1"}

        def matches(recs):
            return any(decode_sfu(t, v) is not None for t, v in recs)

        recs = self.exchange_frames(frames, match_fn=matches, timeout=2.0)
        for t, v in recs:
            res = decode_sfu(t, v)
            if res is not None:
                return res
        raise IOError("No se recibió respuesta SFU1.")

    def sfu2_exchange(self, op: int = 0, slot: int = 0, action: int = 0, revision: int = 0) -> dict:
        """Goaltoday Custom 0.8.4 SFU2 Scene footswitch table (22 positions: FS1..8 TAP/HOLD + 4 combos + EXT1/EXT2)."""
        nonce = secrets.randbelow(0x7FFFFFFE) + 1
        req = bytearray(32)
        struct.pack_into("<HHII", req, 0, SFU_MARKER, op, SFU2_MAGIC, nonce)
        req[12] = 2
        req[13] = int(slot) & 0xFF
        req[14] = int(action) & 0xFF
        struct.pack_into("<I", req, 16, revision & 0xFFFFFFFF)
        frames = encode_frames(0x11, [(MXE_RECORD_TYPE, bytes(req))])

        def decode_sfu2(rtype, b):
            if rtype != MXE_RECORD_TYPE or len(b) != 48:
                return None
            mk, rop, mg, rnc = struct.unpack_from("<HHII", b, 0)
            if mk != SFU_MARKER or mg != SFU2_MAGIC or rnc != nonce or rop != op:
                return None
            if b[12] != 2 or b[13] > 3 or b[14] != 22 or b[15] != 63:
                raise ValueError("Cabecera SFU2 inválida.")
            if any(b[42:47]):
                raise ValueError("Bytes reservados SFU2 distintos de cero.")
            if ((0x09 + 0x10 + 48 + sum(b)) & 0xFF) != 0:
                raise ValueError("Checksum SFU2 inválido.")
            actions = list(b[20:42])
            rev = struct.unpack_from("<I", b, 16)[0]
            if b[13] != 1 and crc32_bytes(bytes(actions)) != rev:
                raise ValueError("CRC de tabla SFU2 no coincide.")
            return {"actions": actions, "revision": rev, "status": b[13], "backend": "sfu2"}

        def matches(recs):
            return any(decode_sfu2(t, v) is not None for t, v in recs)

        recs = self.exchange_frames(frames, match_fn=matches, timeout=2.0)
        for t, v in recs:
            res = decode_sfu2(t, v)
            if res is not None:
                return res
        raise IOError("No se recibió respuesta SFU2.")
