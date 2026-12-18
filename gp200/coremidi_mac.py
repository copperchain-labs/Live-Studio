"""Native macOS CoreMIDI + CoreFoundation backend for Valeton GP-200 (Apple Silicon & Intel).

Zero external Python packages or drivers required: uses Apple's built-in
CoreMIDI.framework & CoreFoundation.framework directly via ctypes, with
proper arm64 4-byte MIDIPacket alignment and safe async MIDISendSysex handling.
"""
from __future__ import annotations

import ctypes
import platform
import queue
import re
import subprocess
import sys
import threading
import time

IS_MACOS = sys.platform == "darwin"
IS_ARM64 = platform.machine().lower() in ("arm64", "aarch64")

VALETON_VID_DEC = 0x84EF  # 34031
PID_NORMAL_DEC = 0x002A   # 42
PID_BOOT_DEC = 0x002B     # 43

_CF_STR_UTF8 = 0x08000100

_MIDI_READ_PROC = ctypes.CFUNCTYPE(None, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p)
_MIDI_NOTIFY_PROC = ctypes.CFUNCTYPE(None, ctypes.c_void_p, ctypes.c_void_p)
_MIDI_COMPLETION_PROC = ctypes.CFUNCTYPE(None, ctypes.c_void_p)


class MIDISysexSendRequest(ctypes.Structure):
    """Matches Apple <CoreMIDI/MIDIServices.h> MIDISysexSendRequest on 64-bit macOS (40 bytes)."""

    _fields_ = [
        ("destination", ctypes.c_uint32),
        ("data", ctypes.c_void_p),
        ("bytesToSend", ctypes.c_uint32),
        ("complete", ctypes.c_ubyte),
        ("reserved", ctypes.c_ubyte * 3),
        ("completionProc", ctypes.c_void_p),
        ("completionRefCon", ctypes.c_void_p),
    ]


_LIBS: tuple[ctypes.CDLL, ctypes.CDLL] | None = None
_LIBS_LOCK = threading.Lock()


def _load_frameworks() -> tuple[ctypes.CDLL, ctypes.CDLL]:
    global _LIBS
    if _LIBS is not None:
        return _LIBS
    with _LIBS_LOCK:
        if _LIBS is not None:
            return _LIBS
        if not IS_MACOS:
            raise RuntimeError("CoreMIDI solo está disponible en macOS.")
        cf = ctypes.CDLL("/System/Library/Frameworks/CoreFoundation.framework/CoreFoundation")
        cm = ctypes.CDLL("/System/Library/Frameworks/CoreMIDI.framework/CoreMIDI")

        # CoreFoundation signatures
        cf.CFStringCreateWithCString.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_uint32]
        cf.CFStringCreateWithCString.restype = ctypes.c_void_p
        cf.CFStringGetCString.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_long, ctypes.c_uint32]
        cf.CFStringGetCString.restype = ctypes.c_bool
        cf.CFRelease.argtypes = [ctypes.c_void_p]
        cf.CFRelease.restype = None

        # CoreMIDI signatures
        cm.MIDIClientCreate.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p, ctypes.POINTER(ctypes.c_uint32)]
        cm.MIDIClientCreate.restype = ctypes.c_int32
        cm.MIDIClientDispose.argtypes = [ctypes.c_uint32]
        cm.MIDIClientDispose.restype = ctypes.c_int32

        cm.MIDIInputPortCreate.argtypes = [
            ctypes.c_uint32,
            ctypes.c_void_p,
            ctypes.c_void_p,
            ctypes.c_void_p,
            ctypes.POINTER(ctypes.c_uint32),
        ]
        cm.MIDIInputPortCreate.restype = ctypes.c_int32
        cm.MIDIOutputPortCreate.argtypes = [ctypes.c_uint32, ctypes.c_void_p, ctypes.POINTER(ctypes.c_uint32)]
        cm.MIDIOutputPortCreate.restype = ctypes.c_int32
        cm.MIDIPortDispose.argtypes = [ctypes.c_uint32]
        cm.MIDIPortDispose.restype = ctypes.c_int32

        cm.MIDIPortConnectSource.argtypes = [ctypes.c_uint32, ctypes.c_uint32, ctypes.c_void_p]
        cm.MIDIPortConnectSource.restype = ctypes.c_int32
        cm.MIDIPortDisconnectSource.argtypes = [ctypes.c_uint32, ctypes.c_uint32]
        cm.MIDIPortDisconnectSource.restype = ctypes.c_int32

        cm.MIDIGetNumberOfSources.argtypes = []
        cm.MIDIGetNumberOfSources.restype = ctypes.c_long
        cm.MIDIGetSource.argtypes = [ctypes.c_long]
        cm.MIDIGetSource.restype = ctypes.c_uint32

        cm.MIDIGetNumberOfDestinations.argtypes = []
        cm.MIDIGetNumberOfDestinations.restype = ctypes.c_long
        cm.MIDIGetDestination.argtypes = [ctypes.c_long]
        cm.MIDIGetDestination.restype = ctypes.c_uint32

        cm.MIDIObjectGetStringProperty.argtypes = [ctypes.c_uint32, ctypes.c_void_p, ctypes.POINTER(ctypes.c_void_p)]
        cm.MIDIObjectGetStringProperty.restype = ctypes.c_int32
        cm.MIDIObjectGetIntegerProperty.argtypes = [ctypes.c_uint32, ctypes.c_void_p, ctypes.POINTER(ctypes.c_int32)]
        cm.MIDIObjectGetIntegerProperty.restype = ctypes.c_int32

        cm.MIDISendSysex.argtypes = [ctypes.POINTER(MIDISysexSendRequest)]
        cm.MIDISendSysex.restype = ctypes.c_int32

        cm.MIDIPacketListInit.argtypes = [ctypes.c_void_p]
        cm.MIDIPacketListInit.restype = ctypes.c_void_p
        cm.MIDIPacketListAdd.argtypes = [
            ctypes.c_void_p,
            ctypes.c_size_t,
            ctypes.c_void_p,
            ctypes.c_uint64,
            ctypes.c_size_t,
            ctypes.c_void_p,
        ]
        cm.MIDIPacketListAdd.restype = ctypes.c_void_p
        cm.MIDISend.argtypes = [ctypes.c_uint32, ctypes.c_uint32, ctypes.c_void_p]
        cm.MIDISend.restype = ctypes.c_int32

        _LIBS = (cf, cm)
        return _LIBS


def _cfstr(cf: ctypes.CDLL, text: str) -> ctypes.c_void_p:
    return cf.CFStringCreateWithCString(None, text.encode("utf-8"), _CF_STR_UTF8)


def _get_str_prop(cf: ctypes.CDLL, cm: ctypes.CDLL, obj: int, prop_symbol: str) -> str:
    try:
        key_ref = ctypes.c_void_p.in_dll(cm, prop_symbol)
    except Exception:
        return ""
    out_cf = ctypes.c_void_p()
    rc = cm.MIDIObjectGetStringProperty(ctypes.c_uint32(obj), key_ref, ctypes.byref(out_cf))
    if rc != 0 or not out_cf.value:
        return ""
    try:
        buf = ctypes.create_string_buffer(512)
        if cf.CFStringGetCString(out_cf, buf, 512, _CF_STR_UTF8):
            return buf.value.decode("utf-8", errors="replace").strip()
        return ""
    finally:
        cf.CFRelease(out_cf)


def _endpoint_info(cf: ctypes.CDLL, cm: ctypes.CDLL, ep: int) -> dict:
    disp = _get_str_prop(cf, cm, ep, "kMIDIPropertyDisplayName")
    name = _get_str_prop(cf, cm, ep, "kMIDIPropertyName")
    model = _get_str_prop(cf, cm, ep, "kMIDIPropertyModel")
    mfg = _get_str_prop(cf, cm, ep, "kMIDIPropertyManufacturer")
    label = disp or name or model or f"CoreMIDI-{ep}"
    joined = " ".join(x for x in (disp, name, model, mfg) if x)
    return {
        "ref": int(ep),
        "label": label,
        "name": name,
        "model": model,
        "manufacturer": mfg,
        "joined": joined,
    }


def list_coremidi_ports() -> tuple[list[dict], list[dict]]:
    cf, cm = _load_frameworks()
    sources = []
    n_src = int(cm.MIDIGetNumberOfSources())
    for i in range(n_src):
        ep = int(cm.MIDIGetSource(i))
        if ep:
            info = _endpoint_info(cf, cm, ep)
            info["index"] = i
            sources.append(info)
    dests = []
    n_dst = int(cm.MIDIGetNumberOfDestinations())
    for i in range(n_dst):
        ep = int(cm.MIDIGetDestination(i))
        if ep:
            info = _endpoint_info(cf, cm, ep)
            info["index"] = i
            dests.append(info)
    return sources, dests


def probe_usb_ioreg() -> dict:
    """Query macOS IORegistry for Valeton GP-200 VID (0x84EF) Normal (0x002A) or Bootloader (0x002B)."""
    out = {"normal": False, "bootloader": False, "productName": ""}
    if not IS_MACOS:
        return out
    try:
        res = subprocess.run(
            ["ioreg", "-p", "IOUSB", "-l", "-w", "0"],
            capture_output=True,
            text=True,
            timeout=2.0,
            check=False,
        )
        txt = res.stdout or ""
    except Exception:
        return out

    # Split per USB device block at "+-o "
    for blk in txt.split("+-o "):
        mv = re.search(r'"idVendor"\s*=\s*(\d+)', blk)
        mp = re.search(r'"idProduct"\s*=\s*(\d+)', blk)
        if not mv or not mp:
            continue
        vid = int(mv.group(1))
        pid = int(mp.group(1))
        if vid != VALETON_VID_DEC:
            continue
        mn = re.search(r'"USB Product Name"\s*=\s*"([^"]+)"', blk)
        pname = mn.group(1).strip() if mn else "Valeton GP-200"
        if pid == PID_BOOT_DEC:
            out["bootloader"] = True
            out["productName"] = pname
        elif pid == PID_NORMAL_DEC:
            out["normal"] = True
            if not out["productName"]:
                out["productName"] = pname
    return out


def _is_boot_label(joined: str) -> bool:
    u = joined.upper()
    return ("UPDATE" in u or "BOOT" in u or "DFU" in u or "002B" in u) and (
        "GP-200" in u or "GP200" in u or "VALETON" in u or "HOTONE" in u
    )


def _is_gp200_label(joined: str) -> bool:
    u = joined.upper()
    return "GP-200" in u or "GP200" in u or "VALETON" in u


def find_gp200_ports(want_bootloader: bool = False) -> tuple[int, int, str]:
    """Locate CoreMIDI source & destination endpoint refs for Valeton GP-200.

    Returns (src_ref, dst_ref, label). Raises FileNotFoundError if absent.
    """
    sources, dests = list_coremidi_ports()
    usb = probe_usb_ioreg()

    def _pick(ports: list[dict], boot_only: bool) -> dict | None:
        for p in ports:
            j = p["joined"]
            if boot_only:
                if _is_boot_label(j):
                    return p
            else:
                if _is_gp200_label(j) and not _is_boot_label(j):
                    return p
        # Fallback when ioreg confirms Valeton bootloader is attached under a generic GP-200/Valeton name
        if boot_only and usb["bootloader"] and not usb["normal"]:
            for p in ports:
                if _is_gp200_label(p["joined"]):
                    return p
        return None

    if want_bootloader:
        src = _pick(sources, True)
        dst = _pick(dests, True)
        if not src or not dst:
            raise FileNotFoundError("No se encontró el puerto CoreMIDI de la GP-200 en Modo Update (84EF:002B).")
        return src["ref"], dst["ref"], f"CoreMIDI:{src['label']}"

    src = _pick(sources, False)
    dst = _pick(dests, False)
    if src and dst:
        return src["ref"], dst["ref"], f"CoreMIDI:{src['label']}"

    if usb["bootloader"] or _pick(sources, True) or _pick(dests, True):
        raise FileNotFoundError(
            "La GP-200 está conectada en Modo Update / Bootloader (84EF:002B), no en Modo Normal. "
            "Usá la pestaña Firmware para flashear o reiniciá la pedalera normalmente."
        )
    seen_s = [p["label"] for p in sources[:4]]
    seen_d = [p["label"] for p in dests[:4]]
    hint = f" (CoreMIDI IN={seen_s} OUT={seen_d})" if (seen_s or seen_d) else ""
    raise FileNotFoundError(f"No se detectó la Valeton GP-200 por USB-MIDI en macOS (CoreMIDI).{hint}")


def detect_usb_mode_macos() -> dict:
    """Detect GP-200 Normal (84EF:002A) or Bootloader (84EF:002B) mode on macOS."""
    usb = probe_usb_ioreg()
    sources, dests = list_coremidi_ports()

    def _match(ports: list[dict], boot: bool) -> dict | None:
        for p in ports:
            if boot and _is_boot_label(p["joined"]):
                return p
            if not boot and _is_gp200_label(p["joined"]) and not _is_boot_label(p["joined"]):
                return p
        if boot and usb["bootloader"] and not usb["normal"]:
            for p in ports:
                if _is_gp200_label(p["joined"]):
                    return p
        return None

    in_boot = _match(sources, True)
    out_boot = _match(dests, True)
    if usb["bootloader"] or (in_boot is not None or out_boot is not None):
        ready = (in_boot is not None) and (out_boot is not None)
        label = (in_boot or out_boot or {}).get("label") or usb["productName"] or "Valeton GP-200 Update"
        mpath = f"coremidi:boot:{in_boot['ref']}:{out_boot['ref']}:{label}" if ready else None
        return {
            "platformSupported": True,
            "mode": "bootloader",
            "bootloaderReady": ready,
            "normalReady": False,
            "midiPath": mpath,
            "vidPid": "84ef:002b",
            "productName": label,
            "message": (
                f"GP-200 detectada en MODO UPDATE (84ef:002b) vía CoreMIDI ({label})."
                if ready
                else "GP-200 en modo Update (84ef:002b), esperando puerto CoreMIDI en macOS..."
            ),
        }

    in_norm = _match(sources, False)
    out_norm = _match(dests, False)
    if (in_norm is not None and out_norm is not None) or usb["normal"]:
        ready = (in_norm is not None) and (out_norm is not None)
        label = (in_norm or out_norm or {}).get("label") or usb["productName"] or "Valeton GP-200"
        mpath = f"coremidi:norm:{in_norm['ref']}:{out_norm['ref']}:{label}" if ready else None
        return {
            "platformSupported": True,
            "mode": "normal",
            "bootloaderReady": False,
            "normalReady": ready,
            "midiPath": mpath,
            "vidPid": "84ef:002a",
            "productName": label,
            "message": (
                f"GP-200 detectada en modo Normal (84ef:002a) vía CoreMIDI ({label}). "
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
        "message": "No se detecta ninguna Valeton GP-200 por USB en macOS.",
    }


def _extract_packet_list_bytes(pktlist_ptr: int) -> bytes:
    """Walk a CoreMIDI MIDIPacketList safely on both arm64 (4-byte aligned) and x86_64 (packed)."""
    if not pktlist_ptr:
        return b""
    num_packets = ctypes.c_uint32.from_address(pktlist_ptr).value
    if num_packets == 0 or num_packets > 4096:
        return b""
    out = bytearray()
    addr = pktlist_ptr + 4  # offsetof(MIDIPacketList, packet) == 4 on both arm64 and x86_64
    for _ in range(num_packets):
        length = ctypes.c_uint16.from_address(addr + 8).value
        if length > 0 and length <= 65535:
            out.extend(ctypes.string_at(addr + 10, length))
        next_addr = addr + 10 + length
        if IS_ARM64:
            next_addr = (next_addr + 3) & ~3
        addr = next_addr
    return bytes(out)


class CoreMidiBackend:
    """macOS CoreMIDI full-duplex SysEx + CC transport (mirrors _WinMmMidiBackend API)."""

    def __init__(self, want_bootloader: bool = False, explicit_refs: tuple[int, int, str] | None = None):
        self.cf, self.cm = _load_frameworks()
        self._want_bootloader = want_bootloader
        self._explicit_refs = explicit_refs
        self.client = ctypes.c_uint32(0)
        self.in_port = ctypes.c_uint32(0)
        self.out_port = ctypes.c_uint32(0)
        self.src_ref = ctypes.c_uint32(0)
        self.dst_ref = ctypes.c_uint32(0)
        self.rx_queue: queue.Queue[bytes] = queue.Queue()
        self._closed = False
        self._tx_lock = threading.Lock()
        self._read_cb = _MIDI_READ_PROC(self._on_midi_read)
        self._notify_cb = _MIDI_NOTIFY_PROC(self._on_midi_notify)
        self._sysex_done = threading.Event()
        self._sysex_cb = _MIDI_COMPLETION_PROC(self._on_sysex_complete)
        # Keep active request + buffer strongly referenced while CoreMIDI transmits
        self._inflight_req: MIDISysexSendRequest | None = None
        self._inflight_buf = None

    def _on_midi_notify(self, _msg_ptr, _refcon):
        pass

    def _on_midi_read(self, pktlist_ptr, _read_refcon, _src_refcon):
        if self._closed:
            return
        try:
            raw = _extract_packet_list_bytes(pktlist_ptr)
            if raw:
                self.rx_queue.put_nowait(raw)
        except Exception:
            pass

    def _on_sysex_complete(self, _req_ptr):
        self._sysex_done.set()

    def open(self) -> str:
        self.close()
        self._closed = False
        if self._explicit_refs is not None:
            src_i, dst_i, label = self._explicit_refs
        else:
            src_i, dst_i, label = find_gp200_ports(want_bootloader=self._want_bootloader)

        cname = _cfstr(self.cf, "LiveStudioCoreMIDI")
        pname_in = _cfstr(self.cf, "LiveStudioIn")
        pname_out = _cfstr(self.cf, "LiveStudioOut")
        try:
            rc = self.cm.MIDIClientCreate(
                cname,
                ctypes.cast(self._notify_cb, ctypes.c_void_p),
                None,
                ctypes.byref(self.client),
            )
            if rc != 0:
                raise IOError(f"CoreMIDI MIDIClientCreate falló (OSStatus={rc})")

            rc = self.cm.MIDIInputPortCreate(
                self.client,
                pname_in,
                ctypes.cast(self._read_cb, ctypes.c_void_p),
                None,
                ctypes.byref(self.in_port),
            )
            if rc != 0:
                self.close()
                raise IOError(f"CoreMIDI MIDIInputPortCreate falló (OSStatus={rc})")

            rc = self.cm.MIDIOutputPortCreate(self.client, pname_out, ctypes.byref(self.out_port))
            if rc != 0:
                self.close()
                raise IOError(f"CoreMIDI MIDIOutputPortCreate falló (OSStatus={rc})")

            self.src_ref = ctypes.c_uint32(src_i)
            self.dst_ref = ctypes.c_uint32(dst_i)
            rc = self.cm.MIDIPortConnectSource(self.in_port, self.src_ref, None)
            if rc != 0:
                self.close()
                raise IOError(f"CoreMIDI MIDIPortConnectSource falló (OSStatus={rc})")
            return label
        finally:
            for cfobj in (cname, pname_in, pname_out):
                if cfobj:
                    self.cf.CFRelease(cfobj)

    def drain(self):
        while True:
            try:
                self.rx_queue.get_nowait()
            except queue.Empty:
                break

    def write(self, data: bytes, timeout: float = 2.5):
        if self._closed or not self.dst_ref.value:
            raise IOError("Puerto CoreMIDI cerrado")
        if not data:
            return
        with self._tx_lock:
            # For non-SysEx short messages (<= 3 bytes), send immediately via MIDISend
            if len(data) <= 3 and data[0] != 0xF0:
                self._send_packet_list(data)
                return
            buf = ctypes.create_string_buffer(data, len(data))
            req = MIDISysexSendRequest()
            req.destination = self.dst_ref.value
            req.data = ctypes.addressof(buf)
            req.bytesToSend = len(data)
            req.complete = 0
            req.completionProc = ctypes.cast(self._sysex_cb, ctypes.c_void_p).value
            req.completionRefCon = None
            self._sysex_done.clear()
            self._inflight_buf = buf
            self._inflight_req = req
            rc = self.cm.MIDISendSysex(ctypes.byref(req))
            if rc != 0:
                self._inflight_req = None
                self._inflight_buf = None
                raise IOError(f"CoreMIDI MIDISendSysex falló (OSStatus={rc})")
            ok = self._sysex_done.wait(timeout=max(0.25, timeout))
            if not ok and req.complete == 0:
                # Signal CoreMIDI to abort pending transfer cleanly before releasing buffer
                req.complete = 1
                time.sleep(0.02)
                self._inflight_req = None
                self._inflight_buf = None
                raise TimeoutError("CoreMIDI MIDISendSysex expiró esperando confirmación de envío.")
            self._inflight_req = None
            self._inflight_buf = None

    def _send_packet_list(self, data: bytes):
        buf_size = max(128, len(data) + 64)
        pkt_list = (ctypes.c_ubyte * buf_size)()
        cur = self.cm.MIDIPacketListInit(ctypes.byref(pkt_list))
        raw = ctypes.create_string_buffer(data, len(data))
        cur = self.cm.MIDIPacketListAdd(
            ctypes.byref(pkt_list),
            buf_size,
            cur,
            0,
            len(data),
            ctypes.byref(raw),
        )
        if not cur:
            raise IOError("CoreMIDI MIDIPacketListAdd falló")
        rc = self.cm.MIDISend(self.out_port, self.dst_ref, ctypes.byref(pkt_list))
        if rc != 0:
            raise IOError(f"CoreMIDI MIDISend falló (OSStatus={rc})")

    def write_short(self, status: int, data1: int, data2: int):
        if self._closed or not self.out_port.value or not self.dst_ref.value:
            raise IOError("Puerto CoreMIDI cerrado")
        with self._tx_lock:
            self._send_packet_list(bytes([status & 0xFF, data1 & 0x7F, data2 & 0x7F]))

    def read(self, timeout: float = 0.1) -> bytes:
        try:
            if timeout <= 0:
                return self.rx_queue.get_nowait()
            return self.rx_queue.get(timeout=timeout)
        except queue.Empty:
            return b""

    def close(self):
        self._closed = True
        if self.in_port.value and self.src_ref.value:
            try:
                self.cm.MIDIPortDisconnectSource(self.in_port, self.src_ref)
            except Exception:
                pass
        if self.in_port.value:
            try:
                self.cm.MIDIPortDispose(self.in_port)
            except Exception:
                pass
            self.in_port = ctypes.c_uint32(0)
        if self.out_port.value:
            try:
                self.cm.MIDIPortDispose(self.out_port)
            except Exception:
                pass
            self.out_port = ctypes.c_uint32(0)
        if self.client.value:
            try:
                self.cm.MIDIClientDispose(self.client)
            except Exception:
                pass
            self.client = ctypes.c_uint32(0)
        self.src_ref = ctypes.c_uint32(0)
        self.dst_ref = ctypes.c_uint32(0)
