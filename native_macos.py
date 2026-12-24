#!/usr/bin/env python3
"""macOS native launcher for Live Studio (local server + native WKWebView app window)."""
from __future__ import annotations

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


def _configure_ssl_certs() -> str | None:
    """Ensure Python/urllib finds valid root CAs inside frozen PyInstaller .app on macOS."""
    try:
        import certifi
        ca = certifi.where()
        if ca and os.path.isfile(ca):
            os.environ.setdefault("SSL_CERT_FILE", ca)
            os.environ.setdefault("REQUESTS_CA_BUNDLE", ca)
            return ca
    except Exception:
        pass
    return None


def _log_dir() -> str:
    base = os.path.expanduser("~/Library/Logs/LiveStudio")
    os.makedirs(base, exist_ok=True)
    return base


def _setup_windowed_stdio() -> str:
    log_path = os.path.join(_log_dir(), "livestudio.log")
    if sys.stdout is None or sys.stderr is None or not getattr(sys.stdout, "isatty", lambda: False)():
        try:
            f = open(log_path, "a", encoding="utf-8", buffering=1)
            if sys.stdout is None or getattr(sys, "frozen", False):
                sys.stdout = f
            if sys.stderr is None or getattr(sys, "frozen", False):
                sys.stderr = f
        except Exception:
            pass
    return log_path


def _alert(title: str, message: str) -> None:
    try:
        t = str(title).replace('"', "'")
        m = str(message).replace('"', "'")
        subprocess.run(
            ["osascript", "-e", f'display alert "{t}" message "{m}" as critical'],
            check=False,
            timeout=10,
        )
    except Exception:
        pass


def _resource_root() -> str:
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return sys._MEIPASS
    return os.path.dirname(os.path.abspath(__file__))


def _wait_health(timeout: float = 12.0) -> bool:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{PORT}/api/health", timeout=0.8) as r:
                if r.status == 200:
                    return True
        except Exception:
            time.sleep(0.18)
    return False


def _find_chromium_macos() -> str | None:
    candidates = [
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser",
        "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
        "/Applications/Chromium.app/Contents/MacOS/Chromium",
        shutil.which("google-chrome"),
        shutil.which("chromium"),
    ]
    for path in candidates:
        if path and os.path.exists(path):
            return path
    return None


def _support_dir() -> str:
    base = os.path.expanduser("~/Library/Application Support/LiveStudio")
    os.makedirs(base, exist_ok=True)
    return base


_WIN_STATE_LOCK = threading.Lock()
_WIN_STATE: dict | None = None


def _load_window_state() -> dict:
    global _WIN_STATE
    with _WIN_STATE_LOCK:
        if _WIN_STATE is not None:
            return dict(_WIN_STATE)
        loaded: dict = {}
        p = os.path.join(_support_dir(), "window_state.json")
        try:
            if os.path.isfile(p):
                with open(p, "r", encoding="utf-8") as f:
                    d = json.load(f)
                    if isinstance(d, dict):
                        loaded = d
        except Exception:
            pass
        _WIN_STATE = loaded
        return dict(_WIN_STATE)


def _save_window_state(data: dict) -> None:
    p = os.path.join(_support_dir(), "window_state.json")
    try:
        tmp = f"{p}.{os.getpid()}.{threading.get_ident()}.tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
        os.replace(tmp, p)
    except Exception:
        pass


def _update_window_state(patch: dict) -> None:
    global _WIN_STATE
    with _WIN_STATE_LOCK:
        if _WIN_STATE is None:
            _WIN_STATE = {}
        if not any(_WIN_STATE.get(k) != v for k, v in patch.items()):
            return
        _WIN_STATE.update(patch)
        snap = dict(_WIN_STATE)
    _save_window_state(snap)


def _on_window_style_changed(style: dict | None = None) -> None:
    if isinstance(style, dict) and style.get("bg"):
        _update_window_state({"bg": str(style["bg"])})


def _launch_ui(wait_for_close: bool) -> None:
    # 1. Preferred: native macOS WKWebView via pywebview (true standalone .app window)
    if wait_for_close:
        try:
            import webview

            win_state = _load_window_state()
            w = max(1024, min(3840, int(win_state.get("width") or 1400)))
            h = max(680, min(2160, int(win_state.get("height") or 880)))
            x = win_state.get("x")
            y = win_state.get("y")
            if not isinstance(x, int) or not (-200 <= x <= 3200):
                x = None
            if not isinstance(y, int) or not (-50 <= y <= 1800):
                y = None

            win = webview.create_window(
                "Live Studio — Valeton GP-200",
                URL,
                width=w,
                height=h,
                x=x,
                y=y,
                min_size=(1024, 680),
                background_color=str(win_state.get("bg") or "#0b0e14"),
                text_select=False,
            )

            def _capture_geometry():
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
                        _update_window_state(patch)
                except Exception:
                    pass

            def _on_loaded():
                try:
                    win.evaluate_js(
                        "window.__LIVE_STUDIO_NATIVE__ = { platform: 'macos', shell: 'wkwebview', tray: false };"
                        "document.body && document.body.classList.add('native-desktop');"
                    )
                except Exception:
                    pass

            win.events.loaded += _on_loaded
            win.events.resized += lambda *_: _capture_geometry()
            win.events.moved += lambda *_: _capture_geometry()
            win.events.closing += lambda *_: (_capture_geometry(), True)[1]

            storage_dir = os.path.join(_support_dir(), "WebKit")
            os.makedirs(storage_dir, exist_ok=True)
            webview.start(
                debug=os.environ.get("GP200_DEVTOOLS") == "1",
                private_mode=False,
                storage_path=storage_dir,
            )
            return
        except Exception as e:
            sys.stderr.write(f"[Live Studio macOS] pywebview fallback: {e}\n")

    # 2. Fallback: Chromium app window
    browser = _find_chromium_macos()
    if browser:
        profile_dir = os.path.expanduser("~/Library/Application Support/LiveStudio/WebProfile")
        os.makedirs(profile_dir, exist_ok=True)
        proc = subprocess.Popen([
            browser,
            f"--app={URL}",
            f"--user-data-dir={profile_dir}",
            "--window-size=1400,880",
            "--no-first-run",
            "--no-default-browser-check",
        ])
        if wait_for_close:
            try:
                proc.wait()
            except KeyboardInterrupt:
                pass
        return

    # 3. Last-resort fallback: default macOS browser (Safari)
    webbrowser.open(URL)
    if wait_for_close:
        try:
            while True:
                time.sleep(1.0)
        except KeyboardInterrupt:
            pass


def _run_self_test() -> int:
    """Headless end-to-end verification meant to run from inside the built macOS .app bundle."""
    ca = _configure_ssl_certs()
    root = _resource_root()
    os.chdir(root)
    if root not in sys.path:
        sys.path.insert(0, root)

    print(f"[self-test] frozen={getattr(sys, 'frozen', False)} root={root} ca={ca}")
    assert ca and os.path.isfile(ca), f"certifi CA bundle missing: {ca}"

    # 1. Verify native macOS GUI + CoreMIDI + app modules import cleanly inside the frozen bundle
    for mod_name in (
        "webview",
        "webview.platforms.cocoa",
        "objc",
        "Cocoa",
        "WebKit",
        "Foundation",
        "AppKit",
        "certifi",
        "gp200.coremidi_mac",
        "gp200.flasher",
        "gp200.protocol",
        "gp200.netsec",
        "app",
    ):
        __import__(mod_name)
    print("[self-test] All macOS native modules (pywebview/Cocoa/WebKit/CoreMIDI/certifi) imported OK")

    from gp200 import coremidi_mac, flasher
    srcs, dsts = coremidi_mac.list_coremidi_ports()
    um = flasher.detect_usb_mode()
    assert um.get("platformSupported") is True, f"Expected platformSupported=True, got {um}"
    print(f"[self-test] CoreMIDI ports: in={len(srcs)} out={len(dsts)}, usb_mode={um.get('mode')}")

    # 2. Boot the real HTTP server inside this frozen binary
    server_err: list[str] = []

    def _run_server():
        try:
            import app as gp_app
            gp_app.main()
        except Exception:
            server_err.append(traceback.format_exc())

    t = threading.Thread(target=_run_server, daemon=True)
    t.start()
    t0 = time.monotonic()
    if not _wait_health(10.0):
        raise RuntimeError(f"Server failed health check: {server_err or 'timeout'}")
    print(f"[self-test] Local HTTP server healthy in {(time.monotonic() - t0):.2f}s on port {PORT}")

    def _get(path: str, timeout: float = 15.0) -> bytes:
        with urllib.request.urlopen(f"http://127.0.0.1:{PORT}{path}", timeout=timeout) as r:
            assert r.status == 200, f"GET {path} -> HTTP {r.status}"
            return r.read()

    def _get_json(path: str, timeout: float = 20.0):
        return json.loads(_get(path, timeout=timeout).decode("utf-8"))

    # 3. Static web assets
    idx = _get("/").decode("utf-8", errors="replace")
    assert "Live Studio" in idx, "index.html missing Live Studio title"
    for asset in ("/app.js", "/studio-pro.js", "/nam-converter.js", "/pedal-art.js"):
        raw = _get(asset)
        assert len(raw) > 512, f"Asset {asset} unexpectedly small ({len(raw)} bytes)"
    print("[self-test] Static web assets verified OK")

    # 4. Demo Mode & local API endpoints
    req = urllib.request.Request(
        f"http://127.0.0.1:{PORT}/api/demo/toggle",
        data=b'{"enabled":true}',
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=8.0) as r:
        assert r.status == 200
    st = _get_json("/api/state")
    assert st.get("connected") and (st.get("preset") or {}).get("name"), f"Bad state: {st}"
    cat = _get_json("/api/catalog")
    assert len(cat.get("families") or []) == 12, f"Expected 12 families, got {len(cat.get('families') or [])}"
    for ep in (
        "/api/settings",
        "/api/drum/live",
        "/api/nam/slots",
        "/api/ir/slots",
        "/api/snaptone/slots",
        "/api/vault/status",
        "/api/remote/status",
        "/api/firmware/local",
    ):
        _get_json(ep)
    fl_st = _get_json("/api/firmware/flasher/status")
    assert (fl_st.get("usb") or {}).get("platformSupported") is True, f"Bad flasher status: {fl_st}"
    print("[self-test] Demo Mode + all local API endpoints verified OK")

    # 5. Real HTTPS calls from inside the frozen .app (proves certifi / TLS works on macOS)
    fw_upd = _get_json("/api/firmware/updates", timeout=25.0)
    assert fw_upd.get("latestPatcher") or fw_upd.get("allHtmlTools"), f"Firmware updates HTTPS failed: {fw_upd}"
    fw_cat = _get_json("/api/firmware/online-catalog", timeout=25.0)
    assert fw_cat.get("latestMod") or fw_cat.get("latestStock"), f"Online firmware catalog HTTPS failed: {fw_cat}"
    app_upd = _get_json("/api/app/update-check", timeout=20.0)
    assert app_upd.get("currentVersion") and not app_upd.get("offline"), f"App update-check HTTPS failed: {app_upd}"
    print(
        f"[self-test] Real HTTPS checks PASSED: latestPatcher={(fw_upd.get('latestPatcher') or {}).get('name')}, "
        f"appCurrent={app_upd.get('currentVersion')}, remote={app_upd.get('remoteVersion')}"
    )
    if server_err:
        raise RuntimeError(f"Server background error: {server_err[0]}")
    print("[self-test] ALL FROZEN MACOS APP CHECKS PASSED!")
    return 0


def main():
    if "--self-test" in sys.argv or os.environ.get("GP200_MACOS_SELFTEST") == "1":
        sys.exit(_run_self_test())

    _configure_ssl_certs()
    log_path = _setup_windowed_stdio()

    # If Live Studio server is already running, focus existing window or open native WKWebView
    if _wait_health(0.45):
        try:
            r = subprocess.run(
                ["osascript", "-e", 'tell application "Live Studio" to activate'],
                capture_output=True,
                timeout=3,
            )
            if r.returncode == 0:
                return
        except Exception:
            pass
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
                gp_app.register_window_style_callback(_on_window_style_changed)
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
        _alert(
            "Live Studio — Error de inicio",
            f"No se pudo iniciar el servidor local de Live Studio.\n\nDetalle: {detail}\n\nLog: {log_path}",
        )
        sys.exit(1)

    _launch_ui(wait_for_close=True)


if __name__ == "__main__":
    main()
