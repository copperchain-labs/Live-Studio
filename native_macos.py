#!/usr/bin/env python3
"""macOS native launcher for Live Studio (local server + native WKWebView app window)."""
from __future__ import annotations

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


def _launch_ui(wait_for_close: bool) -> None:
    # 1. Preferred: native macOS WKWebView via pywebview (true standalone .app window)
    if wait_for_close:
        try:
            import webview

            webview.create_window(
                "Live Studio — Valeton GP-200",
                URL,
                width=1400,
                height=880,
                min_size=(1024, 680),
                background_color="#0b0e14",
                text_select=False,
            )
            webview.start(debug=False)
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


def main():
    log_path = _setup_windowed_stdio()

    # If Live Studio server is already running, just open a window pointing to it
    if _wait_health(0.45):
        _launch_ui(wait_for_close=False)
        return

    root = _resource_root()
    os.chdir(root)
    if root not in sys.path:
        sys.path.insert(0, root)

    server_err: list[str] = []

    def _run_server():
        try:
            import app as gp_app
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
