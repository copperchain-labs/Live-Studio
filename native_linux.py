#!/usr/bin/env python3
"""Native Linux Desktop Window for Live Studio (GTK3 + WebKit2GTK 4.1, Wayland/X11 ready)."""
import json
import os
import signal
import subprocess
import sys
import time
import urllib.request

import gi

gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
try:
    gi.require_version("WebKit2", "4.1")
except ValueError:
    gi.require_version("WebKit2", "4.0")
from gi.repository import Gdk, Gio, GLib, Gtk, WebKit2  # noqa: E402

# Optional native System Tray (Waybar / Hyprland / GNOME / KDE via StatusNotifierItem)
_APP_INDICATOR = None
for _ind_mod in ("AyatanaAppIndicator3", "AppIndicator3"):
    try:
        gi.require_version(_ind_mod, "0.1")
        _APP_INDICATOR = getattr(__import__(f"gi.repository.{_ind_mod}", fromlist=[_ind_mod]), _ind_mod, None)
        if _APP_INDICATOR is None:
            import importlib
            _APP_INDICATOR = importlib.import_module(f"gi.repository.{_ind_mod}")
        break
    except Exception:
        _APP_INDICATOR = None

APP_ID = "com.copperchain.LiveStudio"
APP_TITLE = "Live Studio"
PORT = int(os.environ.get("GP200_PORT", "18420"))
BASE_URL = f"http://127.0.0.1:{PORT}/"
DATA_DIR = os.path.expanduser("~/.local/share/live-studio/webkit")
STATE_DIR = os.path.expanduser(os.environ.get("XDG_STATE_HOME", "~/.local/state"))
WINDOW_STATE_PATH = os.path.join(STATE_DIR, "live-studio", "window_state.json")
PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
try:
    if PROJECT_DIR not in sys.path:
        sys.path.insert(0, PROJECT_DIR)
    from gp200.paths import GP200_ROOT as USER_DATA_DIR
except Exception:
    USER_DATA_DIR = os.path.expanduser("~/Documentos/GP200")
ICON_CANDIDATES = [
    os.path.expanduser("~/.local/share/icons/hicolor/scalable/apps/live-studio.svg"),
    os.path.join(PROJECT_DIR, "web", "icon.svg"),
    os.path.expanduser("~/.local/share/icons/hicolor/scalable/apps/gp200-mod-studio.svg"),
]
ICON_PATH = next((p for p in ICON_CANDIDATES if os.path.isfile(p)), "")
DEVTOOLS_ENABLED = os.environ.get("GP200_DEVTOOLS") == "1"


def _load_window_state() -> dict:
    try:
        if os.path.isfile(WINDOW_STATE_PATH):
            with open(WINDOW_STATE_PATH, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, dict):
                    return data
    except Exception:
        pass
    return {}


def _save_window_state(data: dict) -> None:
    try:
        os.makedirs(os.path.dirname(WINDOW_STATE_PATH), exist_ok=True)
        tmp = WINDOW_STATE_PATH + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
        os.replace(tmp, WINDOW_STATE_PATH)
    except Exception:
        pass


def ensure_backend_running():
    def healthy() -> bool:
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{PORT}/api/health", timeout=1.0) as r:
                return r.status == 200
        except Exception:
            return False

    if healthy():
        return

    try:
        rc = subprocess.run(
            ["systemctl", "--user", "start", "gp200-mod-studio.service"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=3,
        ).returncode
    except Exception:
        rc = 1

    if rc != 0:
        subprocess.Popen(
            [sys.executable, os.path.join(PROJECT_DIR, "app.py")],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            start_new_session=True,
        )

    for _ in range(40):
        if healthy():
            return
        time.sleep(0.12)


class Gp200Window(Gtk.ApplicationWindow):
    def __init__(self, app: Gtk.Application):
        super().__init__(application=app, title=APP_TITLE)
        self._app = app
        self._win_state = _load_window_state()
        w = int(self._win_state.get("width") or 1440)
        h = int(self._win_state.get("height") or 860)
        w = max(1024, min(3840, w))
        h = max(680, min(2160, h))
        self.set_default_size(w, h)
        self.set_size_request(980, 640)
        self._last_size = (w, h)
        self._is_maximized = bool(self._win_state.get("maximized", False))
        self._is_fullscreen = False
        self._minimize_to_tray = bool(self._win_state.get("minimize_to_tray", False))
        self._force_quit = False
        self._save_timer_id = 0
        self._indicator = None
        self._tray_menu = None

        Gtk.Window.set_default_icon_name("live-studio")
        self.set_icon_name("live-studio")
        if os.path.isfile(ICON_PATH):
            try:
                self.set_icon_from_file(ICON_PATH)
            except Exception:
                pass

        # Instant dark surface & matching GTK window theme before first paint (zero white flash)
        bg_hex = str(self._win_state.get("bg") or "#0b0e14")
        try:
            gset = Gtk.Settings.get_default()
            if gset is not None:
                is_light_bg = bg_hex.lower() in ("#f4f5f7", "#ffffff", "#f1eadc", "#eef1f6", "#f8fafc")
                gset.set_property("gtk-application-prefer-dark-theme", not is_light_bg)
        except Exception:
            pass
        css = Gtk.CssProvider()
        css.load_from_data(f"window {{ background-color: {bg_hex}; }}".encode("utf-8"))
        Gtk.StyleContext.add_provider_for_screen(
            Gdk.Screen.get_default(), css, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )
        rgba = Gdk.RGBA()
        if not rgba.parse(bg_hex):
            rgba.parse("#0b0e14")

        os.makedirs(DATA_DIR, exist_ok=True)
        data_mgr = WebKit2.WebsiteDataManager(
            base_data_directory=os.path.join(DATA_DIR, "data"),
            base_cache_directory=os.path.join(DATA_DIR, "cache"),
        )
        ctx = WebKit2.WebContext.new_with_website_data_manager(data_mgr)
        ctx.set_cache_model(WebKit2.CacheModel.WEB_BROWSER)
        ctx.connect("download-started", self._on_download_started)

        settings = WebKit2.Settings()
        settings.set_enable_javascript(True)
        settings.set_enable_webgl(True)
        settings.set_enable_smooth_scrolling(True)
        settings.set_javascript_can_open_windows_automatically(True)
        settings.set_enable_developer_extras(DEVTOOLS_ENABLED)

        ucm = WebKit2.UserContentManager()
        ucm.register_script_message_handler("setZoom")
        ucm.connect("script-message-received::setZoom", self._on_js_set_zoom)
        ucm.register_script_message_handler("setThemeBg")
        ucm.connect("script-message-received::setThemeBg", self._on_js_set_theme_bg)

        # Inject native desktop marker before page scripts run
        has_tray = _APP_INDICATOR is not None
        native_js = (
            f"window.__LIVE_STUDIO_NATIVE__ = {{ platform: 'linux', shell: 'webkit2gtk', tray: {'true' if has_tray else 'false'} }};"
            "document.addEventListener('DOMContentLoaded', function(){ document.body && document.body.classList.add('native-desktop'); });"
        )
        ucm.add_script(
            WebKit2.UserScript(
                native_js,
                WebKit2.UserContentInjectedFrames.TOP_FRAME,
                WebKit2.UserScriptInjectionTime.START,
                None,
                None,
            )
        )

        self.webview = WebKit2.WebView(web_context=ctx, user_content_manager=ucm)
        self.webview.set_settings(settings)
        self.webview.set_background_color(rgba)
        self.webview.connect("decide-policy", self._on_decide_policy)
        self.webview.connect("create", self._on_create_popup)
        self.webview.connect("context-menu", self._on_context_menu)

        self.add(self.webview)
        self.connect("key-press-event", self._on_key_press)
        self.connect("configure-event", self._on_configure)
        self.connect("window-state-event", self._on_window_state)
        self.connect("delete-event", self._on_delete_event)

        self._setup_tray()
        self.webview.load_uri(f"{BASE_URL}?v={int(time.time())}")
        self.show_all()
        if self._is_maximized:
            self.maximize()

    def _setup_tray(self):
        if _APP_INDICATOR is None:
            return
        try:
            icon_name = ICON_PATH if os.path.isfile(ICON_PATH) else "audio-card"
            ind = _APP_INDICATOR.Indicator.new(
                "live-studio-tray",
                icon_name,
                _APP_INDICATOR.IndicatorCategory.APPLICATION_STATUS,
            )
            ind.set_status(_APP_INDICATOR.IndicatorStatus.ACTIVE)
            ind.set_title(APP_TITLE)

            menu = Gtk.Menu()

            item_toggle = Gtk.MenuItem(label="Mostrar / Ocultar Live Studio")
            item_toggle.connect("activate", lambda *_: self._toggle_visibility())
            menu.append(item_toggle)

            item_tray_close = Gtk.CheckMenuItem(label="Minimizar a bandeja al cerrar (Puente Wi-Fi)")
            item_tray_close.set_active(self._minimize_to_tray)
            item_tray_close.connect("toggled", self._on_toggle_min_tray)
            menu.append(item_tray_close)

            item_data = Gtk.MenuItem(label="Abrir carpeta de presets y backups")
            item_data.connect("activate", lambda *_: self._open_data_dir())
            menu.append(item_data)

            menu.append(Gtk.SeparatorMenuItem())

            item_quit = Gtk.MenuItem(label="Salir de Live Studio")
            item_quit.connect("activate", lambda *_: self.quit_app())
            menu.append(item_quit)

            menu.show_all()
            ind.set_menu(menu)
            self._indicator = ind
            self._tray_menu = menu
        except Exception:
            self._indicator = None

    def _toggle_visibility(self):
        if self.is_visible():
            self.hide()
        else:
            self.show_all()
            self.present()

    def _on_toggle_min_tray(self, item):
        self._minimize_to_tray = bool(item.get_active())
        self._persist_state_now()

    def _open_data_dir(self):
        os.makedirs(USER_DATA_DIR, exist_ok=True)
        subprocess.Popen(["xdg-open", USER_DATA_DIR], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    def quit_app(self):
        self._force_quit = True
        self._persist_state_now()
        self.destroy()
        self._app.quit()

    def _schedule_save_state(self):
        if self._save_timer_id:
            GLib.source_remove(self._save_timer_id)
        self._save_timer_id = GLib.timeout_add(500, self._flush_save_state)

    def _flush_save_state(self):
        self._save_timer_id = 0
        self._persist_state_now()
        return False

    def _persist_state_now(self):
        self._win_state.update({
            "width": int(self._last_size[0]),
            "height": int(self._last_size[1]),
            "maximized": bool(self._is_maximized),
            "minimize_to_tray": bool(self._minimize_to_tray),
        })
        _save_window_state(self._win_state)

    def _on_configure(self, _win, event):
        if not self._is_maximized and not self._is_fullscreen:
            if event.width >= 900 and event.height >= 600:
                self._last_size = (event.width, event.height)
                self._schedule_save_state()
        return False

    def _on_window_state(self, _win, event):
        self._is_maximized = bool(event.new_window_state & Gdk.WindowState.MAXIMIZED)
        self._is_fullscreen = bool(event.new_window_state & Gdk.WindowState.FULLSCREEN)
        self._schedule_save_state()
        return False

    def _on_delete_event(self, _win, _event):
        self._persist_state_now()
        if not self._force_quit and self._minimize_to_tray and self._indicator is not None:
            self.hide()
            return True
        return False

    def _on_context_menu(self, _webview, _context_menu, _event, hit_test_result):
        if DEVTOOLS_ENABLED:
            return False
        # Allow standard Copy/Cut/Paste only inside editable inputs/textareas
        if hit_test_result and hit_test_result.context_is_editable():
            return False
        # Suppress browser context menu (Reload / Inspect / View Source) everywhere else
        return True

    def _on_js_set_zoom(self, _ucm, js_result):
        try:
            val = js_result.get_js_value().to_double()
            if 0.65 <= val <= 1.5:
                self.webview.set_zoom_level(val)
        except Exception:
            pass

    def _on_js_set_theme_bg(self, _ucm, js_result):
        try:
            bg = str(js_result.get_js_value().to_string() or "").strip()
            if bg.startswith("#") and len(bg) in (4, 7):
                rgba = Gdk.RGBA()
                if rgba.parse(bg):
                    self.webview.set_background_color(rgba)
                    self._win_state["bg"] = bg
                    try:
                        gset = Gtk.Settings.get_default()
                        if gset is not None:
                            luma = 0.299 * rgba.red + 0.587 * rgba.green + 0.114 * rgba.blue
                            gset.set_property("gtk-application-prefer-dark-theme", luma < 0.55)
                    except Exception:
                        pass
                    self._schedule_save_state()
        except Exception:
            pass

    def _step_zoom(self, delta_pct: int | None):
        if delta_pct is None:
            next_pct = 100
        else:
            cur_pct = round(self.webview.get_zoom_level() * 100 / 5) * 5
            next_pct = max(75, min(130, cur_pct + delta_pct))
        self.webview.set_zoom_level(next_pct / 100.0)
        try:
            self.webview.run_javascript(f"window.setPcUiScale && window.setPcUiScale({next_pct}, true);", None, None, None)
        except Exception:
            pass

    def _on_key_press(self, _win, event):
        keyval = event.keyval
        ctrl = bool(event.state & Gdk.ModifierType.CONTROL_MASK)
        shift = bool(event.state & Gdk.ModifierType.SHIFT_MASK)
        if keyval == Gdk.KEY_F11:
            if self._is_fullscreen:
                self.unfullscreen()
            else:
                self.fullscreen()
            self._is_fullscreen = not self._is_fullscreen
            return True
        # Require Ctrl+Shift+R for hard reload so accidental F5/Ctrl+R never drops live editing
        if ctrl and shift and keyval in (Gdk.KEY_r, Gdk.KEY_R):
            self.webview.reload_bypass_cache()
            return True
        # Block browser print / view-source shortcuts
        if ctrl and keyval in (Gdk.KEY_p, Gdk.KEY_P, Gdk.KEY_u, Gdk.KEY_U):
            return True
        if ctrl and keyval in (Gdk.KEY_plus, Gdk.KEY_equal, Gdk.KEY_KP_Add):
            self._step_zoom(5)
            return True
        if ctrl and keyval in (Gdk.KEY_minus, Gdk.KEY_underscore, Gdk.KEY_KP_Subtract):
            self._step_zoom(-5)
            return True
        if ctrl and keyval in (Gdk.KEY_0, Gdk.KEY_KP_0):
            self._step_zoom(None)
            return True
        if ctrl and keyval in (Gdk.KEY_q, Gdk.KEY_Q):
            self.quit_app()
            return True
        return False

    def _on_decide_policy(self, _webview, decision, decision_type):
        if decision_type in (
            WebKit2.PolicyDecisionType.NAVIGATION_ACTION,
            WebKit2.PolicyDecisionType.NEW_WINDOW_ACTION,
        ):
            nav = decision.get_navigation_action()
            uri = nav.get_request().get_uri() if nav else ""
            if uri and not uri.startswith((f"http://127.0.0.1:{PORT}", f"http://localhost:{PORT}", "about:", "blob:", "data:")):
                if decision_type == WebKit2.PolicyDecisionType.NEW_WINDOW_ACTION:
                    subprocess.Popen(["xdg-open", uri], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                    decision.ignore()
                    return True
        return False

    def _on_create_popup(self, _webview, navigation_action):
        uri = navigation_action.get_request().get_uri()
        if uri:
            subprocess.Popen(["xdg-open", uri], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return None

    def _on_download_started(self, _ctx, download):
        download.connect("decide-destination", self._on_decide_destination)
        download.connect("finished", self._on_download_finished)

    def _on_decide_destination(self, download, suggested_filename):
        downloads_dir = os.path.expanduser("~/Descargas")
        if not os.path.isdir(downloads_dir):
            downloads_dir = os.path.expanduser("~/Downloads")
        if not os.path.isdir(downloads_dir):
            downloads_dir = os.path.expanduser("~")
        raw_name = str(suggested_filename or "").replace("\\", "/")
        fname = os.path.basename(raw_name).strip().lstrip(".") or "gp200-export.bin"
        dest = os.path.abspath(os.path.join(downloads_dir, fname))
        base, ext = os.path.splitext(dest)
        n = 1
        while os.path.exists(dest):
            dest = f"{base}_{n}{ext}"
            n += 1
        download.set_destination(GLib.filename_to_uri(dest, None))
        download._dest_name = os.path.basename(dest)
        return True

    def _on_download_finished(self, download):
        try:
            fname = getattr(download, "_dest_name", None) or "archivo"
            notif = Gio.Notification.new("Live Studio")
            notif.set_body(f"Archivo guardado en Descargas: {fname}")
            self._app.send_notification("download-complete", notif)
        except Exception:
            pass


class Gp200App(Gtk.Application):
    def __init__(self):
        super().__init__(application_id=APP_ID, flags=Gio.ApplicationFlags.FLAGS_NONE)
        self.win = None

    def do_activate(self):
        if self.win is None:
            ensure_backend_running()
            self.win = Gp200Window(self)
        self.win.show_all()
        self.win.present()


def main():
    signal.signal(signal.SIGINT, signal.SIG_DFL)
    GLib.set_prgname(APP_ID)
    GLib.set_application_name(APP_TITLE)
    app = Gp200App()
    sys.exit(app.run(sys.argv))


if __name__ == "__main__":
    main()
