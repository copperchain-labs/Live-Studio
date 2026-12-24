#!/usr/bin/env python3
"""Windows native launcher for Live Studio (local server + native Edge WebView2 window + System Tray)."""
import ctypes
import json
import os
import shutil
import subprocess
import sys
import threading
import time
import traceback
import urllib.request
import webbrowser

PORT = int(os.environ.get("GP200_PORT", "18420"))
URL = f"http://127.0.0.1:{PORT}/"

# Win32 DWM attributes for sleek Windows 10/11 native titlebar styling
_DWMWA_USE_IMMERSIVE_DARK_MODE_BEFORE_20H1 = 19
_DWMWA_USE_IMMERSIVE_DARK_MODE = 20
_DWMWA_WINDOW_CORNER_PREFERENCE = 33
_DWMWA_BORDER_COLOR = 34
_DWMWA_CAPTION_COLOR = 35
_DWMWA_TEXT_COLOR = 36
_DWMWCP_ROUND = 2

_CURRENT_WINDOW_STYLE = {"dark": True, "bg": "#0b0e14", "text": "#eef2ff", "accent": "#c2410c"}
_STYLE_LOCK = threading.Lock()
_WIN_STATE_LOCK = threading.Lock()
_WIN_STATE: dict | None = None
_WIN_STATE_TIMER: threading.Timer | None = None
_SW_RESTORE = 9
_SW_MAXIMIZE = 3
_SWP_NOSIZE = 0x0001
_SWP_NOMOVE = 0x0002
_SWP_NOZORDER = 0x0004
_SWP_FRAMECHANGED = 0x0020


def _hex_to_colorref(hex_color: str, fallback: int = 0x00140E0B) -> int:
    s = str(hex_color or "").strip().lstrip("#")
    if len(s) == 3:
        s = "".join(c * 2 for c in s)
    if len(s) != 6:
        return fallback
    try:
        r = int(s[0:2], 16)
        g = int(s[2:4], 16)
        b = int(s[4:6], 16)
        return (b << 16) | (g << 8) | r
    except ValueError:
        return fallback


def _get_win32_apis():
    """Return (user32, dwmapi, shell32) with explicit Win64 pointer-safe argtypes/restype."""
    from ctypes import wintypes

    user32 = ctypes.WinDLL("user32")
    user32.IsWindowVisible.argtypes = [wintypes.HWND]
    user32.IsWindowVisible.restype = wintypes.BOOL
    user32.GetWindowTextLengthW.argtypes = [wintypes.HWND]
    user32.GetWindowTextLengthW.restype = ctypes.c_int
    user32.GetWindowTextW.argtypes = [wintypes.HWND, ctypes.c_wchar_p, ctypes.c_int]
    user32.GetWindowTextW.restype = ctypes.c_int
    user32.GetClassNameW.argtypes = [wintypes.HWND, ctypes.c_wchar_p, ctypes.c_int]
    user32.GetClassNameW.restype = ctypes.c_int
    user32.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]
    user32.GetWindowThreadProcessId.restype = wintypes.DWORD
    user32.EnumWindows.argtypes = [ctypes.c_void_p, ctypes.c_ssize_t]
    user32.EnumWindows.restype = wintypes.BOOL
    user32.ShowWindow.argtypes = [wintypes.HWND, ctypes.c_int]
    user32.ShowWindow.restype = wintypes.BOOL
    user32.IsZoomed.argtypes = [wintypes.HWND]
    user32.IsZoomed.restype = wintypes.BOOL
    user32.SetWindowPos.argtypes = [
        wintypes.HWND, wintypes.HWND,
        ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int,
        wintypes.UINT,
    ]
    user32.SetWindowPos.restype = wintypes.BOOL
    user32.SetForegroundWindow.argtypes = [wintypes.HWND]
    user32.SetForegroundWindow.restype = wintypes.BOOL
    user32.MessageBoxW.argtypes = [wintypes.HWND, ctypes.c_wchar_p, ctypes.c_wchar_p, wintypes.UINT]
    user32.MessageBoxW.restype = ctypes.c_int

    dwmapi = ctypes.WinDLL("dwmapi")
    dwmapi.DwmSetWindowAttribute.argtypes = [wintypes.HWND, wintypes.DWORD, ctypes.c_void_p, wintypes.DWORD]
    dwmapi.DwmSetWindowAttribute.restype = ctypes.c_long

    shell32 = ctypes.WinDLL("shell32")
    shell32.SetCurrentProcessExplicitAppUserModelID.argtypes = [ctypes.c_wchar_p]
    shell32.SetCurrentProcessExplicitAppUserModelID.restype = ctypes.c_long
    return user32, dwmapi, shell32


def _set_app_user_model_id() -> None:
    if os.name != "nt":
        return
    try:
        _, _, shell32 = _get_win32_apis()
        shell32.SetCurrentProcessExplicitAppUserModelID("CopperChain.LiveStudio")
    except Exception:
        pass


def _find_live_studio_hwnds() -> list[int]:
    if os.name != "nt":
        return []
    hwnds: list[int] = []
    try:
        from ctypes import wintypes

        user32, _, _ = _get_win32_apis()
        my_pid = os.getpid()
        WNDENUMPROC = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, ctypes.c_ssize_t)

        def _cb(hwnd, _lparam):
            if not hwnd or not user32.IsWindowVisible(hwnd):
                return True
            length = user32.GetWindowTextLengthW(hwnd)
            if length <= 0:
                return True
            buf = ctypes.create_unicode_buffer(length + 1)
            user32.GetWindowTextW(hwnd, buf, length + 1)
            title = buf.value
            if "Live Studio" in title:
                pid = wintypes.DWORD(0)
                user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
                if pid.value == my_pid:
                    hwnds.append(int(hwnd))
                    return True
                cls_buf = ctypes.create_unicode_buffer(128)
                user32.GetClassNameW(hwnd, cls_buf, 128)
                cls = cls_buf.value
                if (
                    cls.startswith("Chrome_WidgetWin")
                    or cls.startswith("WindowsForms10")
                    or "Edge" in cls
                    or "WebView" in cls
                    or cls == ""
                ):
                    hwnds.append(int(hwnd))
            return True

        cb_ref = WNDENUMPROC(_cb)
        user32.EnumWindows(cb_ref, 0)
    except Exception:
        pass
    return hwnds


def _apply_dwm_style_to_hwnd(hwnd: int, style: dict) -> bool:
    if os.name != "nt" or not hwnd:
        return False
    try:
        _, dwmapi, _ = _get_win32_apis()
        dark_val = ctypes.c_int(1 if style.get("dark", True) else 0)
        hr = dwmapi.DwmSetWindowAttribute(
            hwnd,
            _DWMWA_USE_IMMERSIVE_DARK_MODE,
            ctypes.byref(dark_val),
            ctypes.sizeof(dark_val),
        )
        if hr != 0:
            dwmapi.DwmSetWindowAttribute(
                hwnd,
                _DWMWA_USE_IMMERSIVE_DARK_MODE_BEFORE_20H1,
                ctypes.byref(dark_val),
                ctypes.sizeof(dark_val),
            )

        # Windows 11 22000+ custom caption, text, subtle hairline border & native rounded corners
        is_dark = bool(style.get("dark", True))
        caption_cr = ctypes.c_uint(_hex_to_colorref(style.get("bg", "#0b0e14"), 0x00140E0B))
        text_cr = ctypes.c_uint(_hex_to_colorref(style.get("text", "#eef2ff"), 0x00FFF2EE))
        border_hex = "#272d3a" if is_dark else "#cbd5e1"
        border_cr = ctypes.c_uint(_hex_to_colorref(border_hex, 0x003A2D27))
        corner = ctypes.c_int(_DWMWCP_ROUND)

        for attr, val in (
            (_DWMWA_CAPTION_COLOR, caption_cr),
            (_DWMWA_TEXT_COLOR, text_cr),
            (_DWMWA_BORDER_COLOR, border_cr),
            (_DWMWA_WINDOW_CORNER_PREFERENCE, corner),
        ):
            try:
                dwmapi.DwmSetWindowAttribute(
                    hwnd,
                    attr,
                    ctypes.byref(val),
                    ctypes.sizeof(val),
                )
            except Exception:
                pass
        try:
            user32, _, _ = _get_win32_apis()
            user32.SetWindowPos(
                hwnd, 0, 0, 0, 0, 0,
                _SWP_NOMOVE | _SWP_NOSIZE | _SWP_NOZORDER | _SWP_FRAMECHANGED,
            )
        except Exception:
            pass
        return True
    except Exception:
        return False


def _focus_existing_live_studio() -> bool:
    if os.name != "nt":
        return False
    hwnds = _find_live_studio_hwnds()
    if not hwnds:
        return False
    try:
        user32, _, _ = _get_win32_apis()
        user32.ShowWindow(hwnds[0], _SW_RESTORE)
        user32.SetForegroundWindow(hwnds[0])
        return True
    except Exception:
        return False


def _apply_dwm_style_all(style: dict | None = None) -> int:
    if style is not None and style.get("bg"):
        try:
            _update_window_state({"bg": style["bg"]}, immediate=False)
        except Exception:
            pass
    if os.name != "nt":
        return 0
    with _STYLE_LOCK:
        if style is not None:
            _CURRENT_WINDOW_STYLE.update(style)
        snap = dict(_CURRENT_WINDOW_STYLE)
    hwnds = _find_live_studio_hwnds()
    applied = 0
    for h in hwnds:
        if _apply_dwm_style_to_hwnd(h, snap):
            applied += 1
    return applied


def _start_titlebar_watcher(duration: float = 14.0) -> None:
    if os.name != "nt":
        return

    def _watch():
        deadline = time.monotonic() + duration
        styled_once = False
        while time.monotonic() < deadline:
            count = _apply_dwm_style_all()
            if count > 0:
                if not styled_once:
                    styled_once = True
                    time.sleep(0.45)
                    _apply_dwm_style_all()
                    return
            time.sleep(0.22)

    threading.Thread(target=_watch, daemon=True).start()


def _app_data_dir() -> str:
    base = os.environ.get("LOCALAPPDATA") or os.path.expanduser("~")
    path = os.path.join(base, "LiveStudio")
    os.makedirs(path, exist_ok=True)
    return path


def _window_state_path() -> str:
    return os.path.join(_app_data_dir(), "window_state.json")


def _load_window_state() -> dict:
    global _WIN_STATE
    with _WIN_STATE_LOCK:
        if _WIN_STATE is not None:
            return dict(_WIN_STATE)
        loaded: dict = {}
        try:
            p = _window_state_path()
            if os.path.isfile(p):
                with open(p, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    if isinstance(data, dict):
                        loaded = data
        except Exception:
            pass
        _WIN_STATE = loaded
        return dict(_WIN_STATE)


def _save_window_state(data: dict) -> None:
    try:
        p = _window_state_path()
        tmp = f"{p}.{os.getpid()}.{threading.get_ident()}.tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
        try:
            from gp200.paths import atomic_replace
            atomic_replace(tmp, p)
        except Exception:
            os.replace(tmp, p)
    except Exception:
        pass


def _update_window_state(patch: dict, immediate: bool = False) -> dict:
    global _WIN_STATE, _WIN_STATE_TIMER
    with _WIN_STATE_LOCK:
        if _WIN_STATE is None:
            _WIN_STATE = {}
            try:
                p = _window_state_path()
                if os.path.isfile(p):
                    with open(p, "r", encoding="utf-8") as f:
                        d = json.load(f)
                        if isinstance(d, dict):
                            _WIN_STATE = d
            except Exception:
                pass
        changed = any(_WIN_STATE.get(k) != v for k, v in patch.items())
        if changed:
            _WIN_STATE.update(patch)
        snap = dict(_WIN_STATE)
        if immediate:
            if _WIN_STATE_TIMER is not None:
                _WIN_STATE_TIMER.cancel()
                _WIN_STATE_TIMER = None
        elif changed:
            if _WIN_STATE_TIMER is not None:
                _WIN_STATE_TIMER.cancel()
            _WIN_STATE_TIMER = threading.Timer(0.4, _flush_window_state)
            _WIN_STATE_TIMER.daemon = True
            _WIN_STATE_TIMER.start()
    if immediate:
        _save_window_state(snap)
    return snap


def _flush_window_state() -> None:
    global _WIN_STATE_TIMER
    with _WIN_STATE_LOCK:
        _WIN_STATE_TIMER = None
        snap = dict(_WIN_STATE) if _WIN_STATE is not None else None
    if snap is not None:
        _save_window_state(snap)


def _setup_windowed_stdio() -> str:
    log_path = os.path.join(_app_data_dir(), "livestudio.log")
    if sys.stdout is None or sys.stderr is None:
        try:
            f = open(log_path, "a", encoding="utf-8", buffering=1)
            if sys.stdout is None:
                sys.stdout = f
            if sys.stderr is None:
                sys.stderr = f
        except Exception:
            devnull = open(os.devnull, "w", encoding="utf-8")
            if sys.stdout is None:
                sys.stdout = devnull
            if sys.stderr is None:
                sys.stderr = devnull
    return log_path


def _msgbox(title: str, text: str, flags: int = 0x10):
    try:
        user32, _, _ = _get_win32_apis()
        user32.MessageBoxW(None, str(text), str(title), flags)
    except Exception:
        pass


def _resource_root() -> str:
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return sys._MEIPASS
    return os.path.dirname(os.path.abspath(__file__))


def _local_opener():
    # Bypass Windows system proxy (VPN/IE/WinINET) for 127.0.0.1 health checks!
    return urllib.request.build_opener(urllib.request.ProxyHandler({}))


def _wait_health(timeout: float = 10.0) -> bool:
    opener = _local_opener()
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        try:
            with opener.open(f"http://127.0.0.1:{PORT}/api/health", timeout=0.8) as r:
                if r.status == 200:
                    return True
        except Exception:
            time.sleep(0.18)
    return False


def _has_webview2_runtime() -> bool:
    """Verify Microsoft Edge WebView2 Runtime >= 110 is installed (Registry version AND msedgewebview2.exe on disk)."""
    if os.name != "nt":
        return False
    has_reg = False
    found_ver = ""
    try:
        import winreg

        guid = "{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}"
        checks = [
            (winreg.HKEY_LOCAL_MACHINE, rf"SOFTWARE\WOW6432Node\Microsoft\EdgeUpdate\Clients\{guid}"),
            (winreg.HKEY_LOCAL_MACHINE, rf"SOFTWARE\Microsoft\EdgeUpdate\Clients\{guid}"),
            (winreg.HKEY_CURRENT_USER, rf"Software\Microsoft\EdgeUpdate\Clients\{guid}"),
        ]
        for hive, subkey in checks:
            try:
                with winreg.OpenKey(hive, subkey) as k:
                    pv, _ = winreg.QueryValueEx(k, "pv")
                    pv_str = str(pv or "").strip()
                    if pv_str and pv_str != "0.0.0.0":
                        found_ver = pv_str
                        try:
                            major = int(pv_str.split(".", 1)[0])
                        except ValueError:
                            major = 0
                        # pywebview 6.2+ requires ICoreWebView2Environment10 (WebView2 >= 102.0.1245); require >= 110
                        if major >= 110:
                            has_reg = True
                            break
            except OSError:
                continue
    except Exception:
        pass
    # Require actual msedgewebview2.exe binary on disk (stripped Windows ISOs like Tiny11
    # can leave stale EdgeUpdate registry keys after deleting EdgeWebView binaries)
    has_bin = False
    for base in (
        os.environ.get("ProgramFiles(x86)", ""),
        os.environ.get("ProgramFiles", ""),
        os.environ.get("LOCALAPPDATA", ""),
    ):
        if not base:
            continue
        cand_dir = os.path.join(base, "Microsoft", "EdgeWebView", "Application")
        if os.path.isdir(cand_dir):
            try:
                for entry in os.listdir(cand_dir):
                    if os.path.isfile(os.path.join(cand_dir, entry, "msedgewebview2.exe")):
                        has_bin = True
                        break
            except OSError:
                pass
        if has_bin:
            break
    if not (has_reg and has_bin):
        sys.stderr.write(
            f"[Live Studio Windows] WebView2 check: registry_ok={has_reg} (ver={found_ver or 'none'}), binary={has_bin}\n"
        )
    return has_reg and has_bin


def _is_software_display_adapter() -> bool:
    """Detect Microsoft Basic Display / VM software GPUs where Chromium/WebView2 GPU compositing renders black."""
    if os.name != "nt":
        return False
    try:
        import winreg

        base_key = r"SYSTEM\CurrentControlSet\Control\Class\{4d36e968-e325-11ce-bfc1-08002be10318}"
        sw_markers = ("microsoft basic", "qemu", "bochs", "red hat", "qxl", "vmware", "virtualbox", "virtio")
        hw_found = False
        sw_found = False
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, base_key) as root:
            for i in range(16):
                try:
                    sub = winreg.EnumKey(root, i)
                except OSError:
                    break
                if not sub.isdigit():
                    continue
                try:
                    with winreg.OpenKey(root, sub) as dev:
                        desc, _ = winreg.QueryValueEx(dev, "DriverDesc")
                        low = str(desc or "").lower()
                        if any(m in low for m in sw_markers):
                            sw_found = True
                        elif low:
                            hw_found = True
                except OSError:
                    continue
        return sw_found and not hw_found
    except Exception:
        return False


def _find_chromium_app_browser() -> str | None:
    local = os.environ.get("LOCALAPPDATA", "")
    candidates = [
        shutil.which("msedge"),
        shutil.which("chrome"),
        shutil.which("brave"),
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        os.path.join(local, r"Google\Chrome\Application\chrome.exe") if local else None,
        r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe",
        r"C:\Program Files (x86)\BraveSoftware\Brave-Browser\Application\brave.exe",
        os.path.join(local, r"BraveSoftware\Brave-Browser\Application\brave.exe") if local else None,
        os.path.join(local, r"Vivaldi\Application\vivaldi.exe") if local else None,
    ]
    for path in candidates:
        if path and os.path.exists(path):
            return path
    return None


def _wait_while_ui_windows_open(proc, started_at: float) -> None:
    """Wait until the launched browser exits AND any handed-off Live Studio window is closed."""
    try:
        proc.wait()
    except KeyboardInterrupt:
        return
    elapsed = time.monotonic() - started_at
    if elapsed < 5.0:
        appear_deadline = time.monotonic() + 10.0
        while time.monotonic() < appear_deadline:
            if _find_live_studio_hwnds():
                break
            time.sleep(0.25)
    try:
        while _find_live_studio_hwnds():
            time.sleep(0.8)
    except KeyboardInterrupt:
        pass


def _start_windows_tray(win_ref, state_dict: dict, quit_flag: dict):
    """Start optional native Windows System Tray icon (pystray + Pillow)."""
    try:
        import pystray
        from PIL import Image, ImageDraw
    except Exception:
        return None

    img = None
    ico_candidates = [
        os.path.join(_resource_root(), "installers", "live_studio.ico"),
        os.path.join(os.path.dirname(os.path.abspath(__file__)), "installers", "live_studio.ico"),
    ]
    for p in ico_candidates:
        if os.path.isfile(p):
            try:
                img = Image.open(p)
                break
            except Exception:
                pass
    if img is None:
        img = Image.new("RGBA", (64, 64), (11, 14, 20, 255))
        draw = ImageDraw.Draw(img)
        draw.rounded_rectangle((6, 6, 58, 58), radius=14, fill=(194, 65, 12, 255))
        draw.ellipse((20, 20, 44, 44), fill=(242, 242, 242, 255))

    visible_state = {"shown": True}

    def _toggle_win(_icon=None, _item=None):
        try:
            if visible_state["shown"]:
                win_ref.hide()
                visible_state["shown"] = False
            else:
                win_ref.show()
                visible_state["shown"] = True
                _apply_dwm_style_all()
        except Exception:
            pass

    def _toggle_min_tray(_icon=None, _item=None):
        new_val = not bool(_load_window_state().get("minimize_to_tray", False))
        state_dict["minimize_to_tray"] = new_val
        _update_window_state({"minimize_to_tray": new_val}, immediate=True)

    def _quit_app(icon=None, _item=None):
        quit_flag["force"] = True
        try:
            if icon:
                icon.stop()
        except Exception:
            pass
        try:
            win_ref.destroy()
        except Exception:
            pass

    menu = pystray.Menu(
        pystray.MenuItem("Mostrar / Ocultar Live Studio", _toggle_win, default=True),
        pystray.MenuItem(
            "Minimizar a bandeja al cerrar (Puente Wi-Fi)",
            _toggle_min_tray,
            checked=lambda _item: bool(state_dict.get("minimize_to_tray", False)),
        ),
        pystray.Menu.SEPARATOR,
        pystray.MenuItem("Salir de Live Studio", _quit_app),
    )

    tray = pystray.Icon("LiveStudio", img, "Live Studio", menu)
    threading.Thread(target=tray.run, daemon=True).start()
    return tray, visible_state


def _launch_native_webview2(wait_for_close: bool) -> bool:
    """Launch true standalone Windows app window via Edge WebView2 (pywebview)."""
    if not wait_for_close:
        return False
    if os.name == "nt" and not _has_webview2_runtime():
        sys.stderr.write("[Live Studio Windows] WebView2 Runtime not installed; falling back to Chromium app mode.\n")
        return False
    try:
        import webview
    except Exception:
        return False

    if _is_software_display_adapter():
        cur_args = os.environ.get("WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS", "").strip()
        if "--disable-gpu" not in cur_args:
            os.environ["WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS"] = (
                cur_args + " --disable-gpu --disable-gpu-compositing"
            ).strip()
            sys.stderr.write("[Live Studio Windows] Software display adapter detected -> WebView2 --disable-gpu enabled.\n")

    win_state = _load_window_state()
    w = max(1024, min(3840, int(win_state.get("width") or 1400)))
    h = max(680, min(2160, int(win_state.get("height") or 860)))
    x = win_state.get("x")
    y = win_state.get("y")
    if not isinstance(x, int) or not (-200 <= x <= 3200):
        x = None
    if not isinstance(y, int) or not (-50 <= y <= 1800):
        y = None

    quit_flag = {"force": False}
    load_state = {"loaded": False, "timed_out": False, "init_failed": False}
    tray_bundle = {"tray": None, "visible": None}
    win_holder = {"win": None}

    # Route pywebview logs into livestudio.log and fail fast if CoreWebView2 raises InitializationException
    import logging

    class _Wv2DiagHandler(logging.Handler):
        def emit(self, record):
            try:
                msg = self.format(record)
                sys.stderr.write(f"[pywebview] {msg}\n")
                sys.stderr.flush()
                if "WebView2 initialization failed" in msg and not load_state["loaded"] and not quit_flag["force"]:
                    load_state["init_failed"] = True
                    load_state["timed_out"] = True
                    quit_flag["force"] = True
                    w_obj = win_holder.get("win")
                    if w_obj is not None:
                        threading.Timer(0.15, lambda: w_obj.destroy()).start()
            except Exception:
                pass

    wv_logger = logging.getLogger("pywebview")
    wv_logger.setLevel(logging.INFO)
    wv_diag_handler = _Wv2DiagHandler()
    wv_logger.addHandler(wv_diag_handler)

    class _WinControlsApi:
        def minimize(self):
            w_obj = win_holder.get("win")
            if w_obj is not None:
                try:
                    w_obj.minimize()
                except Exception:
                    pass
            return True

        def toggle_maximize(self):
            w_obj = win_holder.get("win")
            if os.name == "nt":
                hwnds = _find_live_studio_hwnds()
                if hwnds:
                    try:
                        user32, _, _ = _get_win32_apis()
                        zoomed = bool(user32.IsZoomed(hwnds[0]))
                        user32.ShowWindow(hwnds[0], _SW_RESTORE if zoomed else _SW_MAXIMIZE)
                        return not zoomed
                    except Exception:
                        pass
            if w_obj is not None:
                try:
                    w_obj.toggle_fullscreen()
                except Exception:
                    pass
            return False

        def is_maximized(self):
            if os.name == "nt":
                hwnds = _find_live_studio_hwnds()
                if hwnds:
                    try:
                        user32, _, _ = _get_win32_apis()
                        return bool(user32.IsZoomed(hwnds[0]))
                    except Exception:
                        pass
            return False

        def close(self):
            w_obj = win_holder.get("win")
            if w_obj is not None:
                try:
                    if not quit_flag["force"] and win_state.get("minimize_to_tray") and tray_bundle["tray"] is not None:
                        w_obj.hide()
                        if tray_bundle["visible"] is not None:
                            tray_bundle["visible"]["shown"] = False
                        return True
                    w_obj.destroy()
                except Exception:
                    pass
            return True

    win = webview.create_window(
        "Live Studio",
        URL,
        js_api=_WinControlsApi(),
        width=w,
        height=h,
        x=x,
        y=y,
        min_size=(1024, 680),
        resizable=True,
        frameless=True,
        easy_drag=False,
        background_color=str(win_state.get("bg") or "#0b0e14"),
        text_select=False,
    )
    win_holder["win"] = win

    def _capture_geometry(immediate: bool = False):
        try:
            patch = {}
            if win.width and win.width >= 900:
                patch["width"] = int(win.width)
            if win.height and win.height >= 600:
                patch["height"] = int(win.height)
            if isinstance(win.x, int) and -200 <= win.x <= 3200:
                patch["x"] = int(win.x)
            if isinstance(win.y, int) and -50 <= win.y <= 1800:
                patch["y"] = int(win.y)
            if patch:
                win_state.update(patch)
                _update_window_state(patch, immediate=immediate)
        except Exception:
            pass

    def _on_loaded():
        load_state["loaded"] = True
        has_tray = tray_bundle["tray"] is not None
        try:
            win.evaluate_js(
                f"window.__LIVE_STUDIO_NATIVE__ = {{ platform: 'windows', shell: 'webview2', frameless: true, tray: {'true' if has_tray else 'false'} }};"
                "document.body && document.body.classList.add('native-desktop', 'native-frameless');"
                "window.initNativeWindowControls && window.initNativeWindowControls();"
            )
        except Exception:
            pass
        _apply_dwm_style_all()

    def _watchdog():
        deadline = time.monotonic() + 20.0
        while time.monotonic() < deadline:
            if load_state["loaded"] or quit_flag["force"] or load_state["init_failed"]:
                return
            time.sleep(0.35)
        if not load_state["loaded"] and not quit_flag["force"]:
            load_state["timed_out"] = True
            quit_flag["force"] = True
            sys.stderr.write("[Live Studio Windows] WebView2 failed to load within 20s; switching to browser fallback.\n")
            try:
                win.destroy()
            except Exception:
                pass

    def _on_closing():
        _capture_geometry(immediate=True)
        if not quit_flag["force"] and win_state.get("minimize_to_tray") and tray_bundle["tray"] is not None:
            try:
                win.hide()
                if tray_bundle["visible"] is not None:
                    tray_bundle["visible"]["shown"] = False
                return False
            except Exception:
                pass
        return True

    def _force_shutdown():
        quit_flag["force"] = True
        _flush_window_state()
        if tray_bundle["tray"] is not None:
            try:
                tray_bundle["tray"].stop()
            except Exception:
                pass
        try:
            win.destroy()
        except Exception:
            pass

    try:
        import app as gp_app
        if hasattr(gp_app, "register_shutdown_callback"):
            gp_app.register_shutdown_callback(_force_shutdown)
    except Exception:
        pass

    win.events.loaded += _on_loaded
    win.events.resized += lambda *_: _capture_geometry(immediate=False)
    win.events.moved += lambda *_: _capture_geometry(immediate=False)
    win.events.closing += _on_closing

    res = _start_windows_tray(win, win_state, quit_flag)
    if res:
        tray_bundle["tray"], tray_bundle["visible"] = res

    _start_titlebar_watcher(16.0)
    threading.Thread(target=_watchdog, daemon=True).start()
    storage_dir = os.path.join(_app_data_dir(), "WebView2")
    os.makedirs(storage_dir, exist_ok=True)
    try:
        webview.start(
            gui="edgechromium",
            debug=os.environ.get("GP200_DEVTOOLS") == "1",
            private_mode=False,
            storage_path=storage_dir,
        )
    except Exception as e:
        sys.stderr.write(f"[Live Studio Windows] WebView2 fallback: {e}\n")
        return False
    finally:
        try:
            wv_logger.removeHandler(wv_diag_handler)
        except Exception:
            pass
        if tray_bundle["tray"] is not None:
            try:
                tray_bundle["tray"].stop()
            except Exception:
                pass
    return not load_state["timed_out"]


def _launch_ui(wait_for_close: bool) -> None:
    # 1. Preferred: Native Windows Edge WebView2 standalone app (zero Chrome/Edge window)
    if _launch_native_webview2(wait_for_close):
        return

    # 2. Fallback: Chromium/Edge/Brave app mode if WebView2 runtime is missing or failed to load
    browser = _find_chromium_app_browser()
    if browser:
        profile_dir = os.path.join(_app_data_dir(), "WebProfile")
        os.makedirs(profile_dir, exist_ok=True)
        started_at = time.monotonic()
        cmd = [
            browser,
            f"--app={URL}",
            f"--user-data-dir={profile_dir}",
            "--window-size=1360,860",
            "--no-first-run",
            "--no-default-browser-check",
            "--proxy-bypass-list=127.0.0.1;localhost",
            "--disable-features=msEdgeStartupBoost",
        ]
        if _is_software_display_adapter():
            cmd.append("--disable-gpu")
        proc = subprocess.Popen(cmd)
        _start_titlebar_watcher(16.0)
        if wait_for_close:
            _wait_while_ui_windows_open(proc, started_at)
    else:
        webbrowser.open(URL)
        if wait_for_close:
            try:
                while True:
                    time.sleep(1.0)
            except KeyboardInterrupt:
                pass


def _run_self_test() -> int:
    """Headless Windows CI self-test: verifies frozen bundle, WebView2, WinMM 64-bit ABI, HTTP server & MIME types."""
    root = _resource_root()
    os.chdir(root)
    if root not in sys.path:
        sys.path.insert(0, root)

    os.environ["GP200_PORT"] = "18499"
    os.environ["GP200_HOST"] = "127.0.0.1"
    import app as gp_app
    from gp200 import flasher as fw_flasher, protocol as gp_proto, remote as gp_remote, paths as gp_paths

    # 1. Verify WinMM 64-bit MIDIHDR ABI (112 bytes on x64, 64 on x86) + native GUI modules
    if os.name == "nt":
        be = gp_proto._WinMmMidiBackend()
        sz = ctypes.sizeof(be.MIDIHDR)
        expected = 112 if ctypes.sizeof(ctypes.c_void_p) == 8 else 64
        assert sz == expected, f"MIDIHDR sizeof mismatch: got {sz}, expected {expected}"
        usb = fw_flasher.detect_usb_mode()
        assert usb.get("platformSupported") is True, usb
        # Verify pywebview + Edge WebView2 backend are bundled cleanly
        for mod_name in ("webview", "webview.platforms.edgechromium"):
            __import__(mod_name)
        print("[self-test] pywebview + Edge WebView2 modules imported OK")

    # 2. Verify paths & remote discovery (zero Linux subprocess errors)
    assert gp_paths.GP200_ROOT, "GP200_ROOT empty"
    rm = gp_remote.RemoteManager(port=18499)
    rst = rm.status()
    assert rst.get("platform") == ("windows" if os.name == "nt" else rst.get("platform")), rst
    assert isinstance(rst.get("interfaces"), list), rst

    # 3. Verify HTTP server startup, healthcheck, static JS/CSS/SVG MIME types (immune to broken Windows Registry!)
    srv = gp_app.QuietThreadingHTTPServer(("127.0.0.1", 18499), gp_app.Handler)
    th = threading.Thread(target=srv.serve_forever, daemon=True)
    th.start()
    try:
        opener = _local_opener()
        with opener.open("http://127.0.0.1:18499/api/health", timeout=3.0) as r:
            assert r.status == 200
            body = json.loads(r.read().decode("utf-8"))
            assert body.get("ok") is True
        for asset, expect_ct in (
            ("/", "text/html"),
            ("/app.js", "application/javascript"),
            ("/studio-pro.js", "application/javascript"),
            ("/styles.css", "text/css"),
            ("/icon.svg", "image/svg+xml"),
            ("/manifest.json", "application/json"),
            ("/manifest.webmanifest", "application/manifest+json"),
        ):
            with opener.open(f"http://127.0.0.1:18499{asset}", timeout=3.0) as r:
                assert r.status == 200, f"{asset} returned {r.status}"
                ct = (r.headers.get("Content-Type") or "").lower()
                assert expect_ct in ct, f"{asset} bad Content-Type: {ct!r} (expected {expect_ct})"
        with opener.open("http://127.0.0.1:18499/api/catalog", timeout=3.0) as r:
            assert r.status == 200
    finally:
        srv.shutdown()
        srv.server_close()

    print("Live Studio Windows --self-test PASSED!")
    return 0


def main():
    if "--self-test" in sys.argv:
        log_path = _setup_windowed_stdio()
        try:
            rc = _run_self_test()
            sys.exit(rc)
        except Exception:
            traceback.print_exc()
            try:
                sys.stderr.flush()
            except Exception:
                pass
            sys.exit(1)

    _set_app_user_model_id()
    log_path = _setup_windowed_stdio()

    # If Live Studio is already running, focus its existing window instead of spawning a duplicate tray/WebView2
    if _wait_health(0.45):
        if _focus_existing_live_studio():
            return
        _launch_ui(wait_for_close=True)
        return

    root = _resource_root()
    os.chdir(root)
    if root not in sys.path:
        sys.path.insert(0, root)

    server_err: list[str] = []

    def _run_server():
        try:
            import app as gp_app
            if hasattr(gp_app, "register_window_style_callback"):
                gp_app.register_window_style_callback(_apply_dwm_style_all)
            gp_app.main()
        except Exception:
            err = traceback.format_exc()
            server_err.append(err)
            try:
                sys.stderr.write(err + "\n")
                sys.stderr.flush()
            except Exception:
                pass

    t = threading.Thread(target=_run_server, daemon=True)
    t.start()

    if not _wait_health(15.0):
        detail = server_err[0].strip().splitlines()[-1] if server_err else f"No respondió http://127.0.0.1:{PORT}/api/health"
        _msgbox(
            "Live Studio - Error de inicio",
            f"No se pudo iniciar el servidor local de Live Studio.\n\nDetalle: {detail}\n\nLog: {log_path}",
        )
        sys.exit(1)

    _launch_ui(wait_for_close=True)


if __name__ == "__main__":
    main()
