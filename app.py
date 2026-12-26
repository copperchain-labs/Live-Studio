#!/usr/bin/env python3
"""Local HTTP API + static server for GP-200 Linux Mod Studio (stdlib only)."""
import base64
import gzip
import html as html_mod
import json
import mimetypes
import os
import re
import socket
import sys
import threading
import time
import traceback
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, unquote, urlparse

from gp200.bt_bridge import BtDiscoveryBridge
from gp200.demo import DemoDeviceProxy
from gp200.device import Gp200Device
from gp200 import firmware as fw
from gp200 import flasher as fw_flasher
from gp200 import fw_customizer as fw_custom
from gp200.netsec import safe_urlopen, validate_public_http_url
from gp200.paths import BACKUP_ROOT, GP200_ROOT, IR_LIB_DIR, NAM_LIB_DIR, OFFLINE_PRESETS_DIR, SCENES_DIR, SNAPTONE_LIB_DIR, atomic_replace
from gp200.remote import RemoteManager, is_local_client
from gp200.gdrive_sync import GoogleDriveSync
from gp200.tone3000 import Tone3000Manager
from gp200.updater import DesktopUpdater
from gp200 import saved_presets as SAVED_PRESETS
if os.environ.get("GP200_ENABLE_AI_TONE", "").strip().lower() in ("1", "true", "yes"):
    try:
        from gp200 import ai_tone as AI_TONE  # local-only optional module (hidden by default)
    except Exception:
        AI_TONE = None
else:
    AI_TONE = None

BASE_DIR = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
WEB_DIR = os.path.join(BASE_DIR, "web")
ARTWORK_DIR = os.path.join(WEB_DIR, "assets", "Editor", "Data", "OfficialImages")
PORT = int(os.environ.get("GP200_PORT", "18420"))
HOST = os.environ.get("GP200_HOST", "0.0.0.0")

UPDATER = DesktopUpdater(BASE_DIR)
DATA_DIR = UPDATER.resolve_data_dir()

_REAL_DEVICE = Gp200Device(DATA_DIR, artwork_root=ARTWORK_DIR)
DEVICE = DemoDeviceProxy(_REAL_DEVICE)
FLASHER = fw_flasher.NativeFirmwareFlasher(_REAL_DEVICE)
T3K = Tone3000Manager(DEVICE.catalog)
GDRIVE = GoogleDriveSync(port=PORT)
REMOTE = RemoteManager(port=PORT)
BT_BRIDGE = BtDiscoveryBridge(PORT, REMOTE)
_SHUTDOWN_LOCK = threading.Lock()
_SHUTDOWN_CALLBACKS = []


def register_shutdown_callback(cb):
    with _SHUTDOWN_LOCK:
        if cb not in _SHUTDOWN_CALLBACKS:
            _SHUTDOWN_CALLBACKS.append(cb)


def _request_clean_shutdown() -> None:
    try:
        DEVICE.midi.close()
    except Exception:
        pass
    with _SHUTDOWN_LOCK:
        cbs = list(_SHUTDOWN_CALLBACKS)
    for cb in cbs:
        try:
            cb()
        except Exception:
            pass


def _reload_hotpatch_catalog() -> None:
    try:
        from gp200.catalog import Mx42Catalog
        old_cat = _REAL_DEVICE.catalog
        new_cat = Mx42Catalog(UPDATER.resolve_data_dir())
        # Preserve live runtime state (NAM names, user IR names, CAB map & active mod overlay)
        new_cat.nam_labels = list(old_cat.nam_labels)
        new_cat.nam_names_raw = list(old_cat.nam_names_raw)
        if old_cat.has_device_cab_map and old_cat.cab_baseline:
            new_cat.cab_baseline = list(old_cat.cab_baseline)
            new_cat.has_device_cab_map = True
        for (fam, ord_idx), alg in old_cat.algorithms.items():
            if fam == 5 and ord_idx >= 70 and (fam, ord_idx) in new_cat.algorithms:
                new_cat.algorithms[(fam, ord_idx)]["name"] = alg.get("name", new_cat.algorithms[(fam, ord_idx)]["name"])
        if old_cat.active_mod_profile:
            new_cat.active_mod_profile = old_cat.active_mod_profile
            new_cat.mod_overrides = dict(old_cat.mod_overrides)
            new_cat.mod_extra_by_fam_ord = dict(old_cat.mod_extra_by_fam_ord)
        _REAL_DEVICE.catalog = new_cat
        T3K.catalog = new_cat
    except Exception:
        pass


UPDATER._on_hotpatch_applied = _reload_hotpatch_catalog
UPDATER._on_request_shutdown = _request_clean_shutdown
_SONGBOOK_LOCK = threading.Lock()
_RIFFS_LOCK = threading.Lock()
_WINDOW_STYLE_LOCK = threading.Lock()
_WINDOW_STYLE = {"dark": True, "bg": "#0b0e14", "text": "#eef2ff", "accent": "#c2410c"}
_WINDOW_STYLE_CALLBACKS = []
_COMPRESSIBLE_TYPES = ("application/json", "application/javascript", "text/", "image/svg+xml")
_PC_UPDATE_CACHE: dict = {"ts": 0.0, "data": None}
# Authoritative static MIME table: NEVER rely on Windows Registry HKCR\.js (often returns text/plain,
# which causes Edge/Chrome to block ALL scripts & styles when X-Content-Type-Options: nosniff is sent!).
_STATIC_MIME_MAP = {
    ".html": "text/html; charset=utf-8",
    ".htm": "text/html; charset=utf-8",
    ".js": "application/javascript; charset=utf-8",
    ".mjs": "application/javascript; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".svg": "image/svg+xml",
    ".json": "application/json; charset=utf-8",
    ".webmanifest": "application/manifest+json; charset=utf-8",
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".webp": "image/webp",
    ".gif": "image/gif",
    ".ico": "image/x-icon",
    ".wasm": "application/wasm",
    ".woff": "font/woff",
    ".woff2": "font/woff2",
    ".ttf": "font/ttf",
    ".wav": "audio/wav",
    ".webm": "audio/webm",
    ".ogg": "audio/ogg",
    ".mp4": "audio/mp4",
    ".m4a": "audio/mp4",
    ".mp3": "audio/mpeg",
}


def _guess_static_mime(filepath: str, default: str = "application/octet-stream") -> str:
    ext = os.path.splitext(filepath)[1].lower()
    if ext in _STATIC_MIME_MAP:
        return _STATIC_MIME_MAP[ext]
    ctype, _ = mimetypes.guess_type(filepath)
    return ctype or default


def _is_within_dir(full_path: str, base_dir: str) -> bool:
    try:
        a = os.path.normcase(os.path.abspath(full_path))
        b = os.path.normcase(os.path.abspath(base_dir))
        return os.path.commonpath([a, b]) == b
    except ValueError:
        return False


def _check_pc_app_update(force: bool = False, channel: str = "stable") -> dict:
    """Non-blocking cached check delegating to gp200.updater.DesktopUpdater."""
    return UPDATER.check(force=force, channel=channel)


def register_window_style_callback(cb):
    with _WINDOW_STYLE_LOCK:
        if cb not in _WINDOW_STYLE_CALLBACKS:
            _WINDOW_STYLE_CALLBACKS.append(cb)
        snap = dict(_WINDOW_STYLE)
    try:
        cb(snap)
    except Exception:
        pass


def get_window_style():
    with _WINDOW_STYLE_LOCK:
        return dict(_WINDOW_STYLE)


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    disable_nagle_algorithm = True

    def log_message(self, fmt, *args):
        # Keep stdout clean; print only errors
        if args and str(args[1]).startswith(("4", "5")):
            super().log_message(fmt, *args)

    @staticmethod
    def _is_allowed_origin(origin: str) -> bool:
        o = (origin or "").strip()
        # Reject "null" origin (sandboxed external iframes) while keeping local WebView file:// & LAN/localhost
        if o.startswith("file://"):
            return True
        if not o or o == "null":
            return False
        try:
            p = urlparse(o)
            if p.scheme not in ("http", "https"):
                return False
            h = (p.hostname or "").lower()
            if h in ("127.0.0.1", "localhost", "::1"):
                return True
            return bool(re.match(r"^(10\.|192\.168\.|172\.(?:1[6-9]|2\d|3[01])\.)", h))
        except Exception:
            return False

    def _send_cors_headers(self):
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        origin = self.headers.get("Origin")
        if origin:
            if self._is_allowed_origin(origin):
                self.send_header("Access-Control-Allow-Origin", origin)
                self.send_header("Vary", "Origin")
                self.send_header("Access-Control-Allow-Credentials", "true")
                self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
                self.send_header("Access-Control-Allow-Headers", "Content-Type, X-GP200-Pin")
                self.send_header("Access-Control-Allow-Private-Network", "true")
        else:
            self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
            self.send_header("Access-Control-Allow-Headers", "Content-Type, X-GP200-Pin")

    def do_OPTIONS(self):
        self.send_response(204)
        self._send_cors_headers()
        self.send_header("Content-Length", "0")
        self.end_headers()

    def _maybe_gzip(self, data: bytes, ctype: str) -> tuple[bytes, bool]:
        if len(data) < 1024:
            return data, False
        if not any(ctype.startswith(p) for p in _COMPRESSIBLE_TYPES):
            return data, False
        ae = (self.headers.get("Accept-Encoding") or "").lower()
        if "gzip" not in ae:
            return data, False
        return gzip.compress(data, compresslevel=5), True

    def _send_json(self, obj, code=200):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        ctype = "application/json; charset=utf-8"
        body, is_gz = self._maybe_gzip(body, ctype)
        try:
            self.send_response(code)
            self._send_cors_headers()
            self.send_header("Content-Type", ctype)
            if is_gz:
                self.send_header("Content-Encoding", "gzip")
                self.send_header("Vary", "Accept-Encoding")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
            pass

    def _send_bytes(self, data: bytes, ctype: str, filename: str | None = None, cache: bool = False):
        data, is_gz = self._maybe_gzip(data, ctype)
        try:
            self.send_response(200)
            self._send_cors_headers()
            self.send_header("Content-Type", ctype)
            if is_gz:
                self.send_header("Content-Encoding", "gzip")
                self.send_header("Vary", "Accept-Encoding")
            self.send_header("Content-Length", str(len(data)))
            if filename:
                safe_fn = re.sub(r'["\\\r\n]', "_", filename)
                self.send_header("Content-Disposition", f'attachment; filename="{safe_fn}"')
            self.send_header("Cache-Control", "public, max-age=86400" if cache else "no-store")
            self.end_headers()
            self.wfile.write(data)
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
            pass

    MAX_BODY_BYTES = 48 * 1024 * 1024

    def _read_json(self) -> dict:
        raw_len = (self.headers.get("Content-Length") or "0").strip()
        try:
            length = int(raw_len)
        except ValueError:
            raise ValueError("Cabecera Content-Length inválida.")
        if length < 0:
            raise ValueError("Cabecera Content-Length inválida.")
        if length > self.MAX_BODY_BYTES:
            raise OverflowError("El cuerpo de la solicitud supera el límite permitido (48 MB).")
        if length == 0:
            return {}
        raw = self.rfile.read(length)
        return json.loads(raw.decode("utf-8"))

    @staticmethod
    def _safe_join(base_dir: str, filename: str) -> str:
        clean = os.path.basename((filename or "").replace("\\", "/").strip())
        if not clean or clean in (".", "..") or clean.startswith("."):
            return ""
        base_real = os.path.realpath(base_dir)
        cand = os.path.realpath(os.path.join(base_real, clean))
        try:
            if os.path.commonpath([cand, base_real]) != base_real:
                return ""
        except ValueError:
            return ""
        return cand

    def _client_ip(self) -> str:
        return self.client_address[0] if self.client_address else ""

    def _is_local(self) -> bool:
        return is_local_client(self._client_ip())

    def _check_remote_access(self, path: str, qs: dict) -> bool:
        """Localhost has full access; LAN/Hotspot clients are blocked from admin endpoints and optionally PIN-checked."""
        if self._is_local():
            return True
        if not REMOTE.enabled:
            self._send_json({"error": "Control Móvil Wi-Fi desactivado en el editor de PC."}, 403)
            return False
        if path.startswith("/api/firmware/flasher") or path.startswith("/api/remote/hotspot") or path in ("/api/remote/toggle", "/api/remote/config"):
            self._send_json({"error": "Esta acción solo está permitida desde la PC local."}, 403)
            return False
        if REMOTE.require_pin and path.startswith("/api/") and path not in ("/api/health", "/api/remote/auth", "/api/mobile/version"):
            cand = (self.headers.get("X-GP200-Pin") or (qs.get("pin", [""])[0] if qs else "")).strip()
            if not REMOTE.verify_pin(cand):
                self._send_json({"error": "PIN Wi-Fi requerido o incorrecto.", "pinRequired": True}, 401)
                return False
        return True

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path
        qs = parse_qs(parsed.query)

        try:
            if not self._check_remote_access(path, qs):
                return
            if path == "/api/health":
                return self._send_json({"ok": True, "connected": DEVICE.connected, "demoMode": DEVICE.demo_enabled})
            if path == "/api/app/update-check":
                ch = qs.get("channel", ["stable"])[0]
                return self._send_json(_check_pc_app_update(force=qs.get("force", ["0"])[0] == "1", channel=ch))
            if path == "/api/app/update-status":
                if not self._is_local():
                    return self._send_json({"error": "Solo disponible desde el equipo local."}, 403)
                return self._send_json(UPDATER.status())
            if path == "/api/demo/status":
                return self._send_json({"enabled": DEVICE.demo_enabled})
            if path == "/manifest.webmanifest":
                st = get_window_style()
                bg = st.get("bg") or "#0b0e14"
                manifest = {
                    "name": "Live Studio",
                    "short_name": "Live Studio",
                    "start_url": "/",
                    "display": "standalone",
                    "background_color": bg,
                    "theme_color": bg,
                    "icons": [
                        {"src": "/icon.svg", "sizes": "any", "type": "image/svg+xml"}
                    ],
                }
                return self._send_bytes(
                    json.dumps(manifest).encode("utf-8"),
                    "application/manifest+json; charset=utf-8",
                )
            if path == "/api/remote/status":
                if not self._is_local():
                    return self._send_json({"enabled": REMOTE.enabled, "localIp": REMOTE.status()["localIp"]})
                st = REMOTE.status()
                st["btBridge"] = BT_BRIDGE.info()
                return self._send_json(st)
            if path == "/api/sync/version":
                since = int(qs.get("since", ["0"])[0])
                return self._send_json(DEVICE.get_sync_update(since=since))
            if path == "/api/catalog":
                return self._send_json(DEVICE.catalog.export_families_summary())
            if path == "/api/ai/config" and AI_TONE is not None and self._is_local():
                return self._send_json(AI_TONE.public_ai_config())
            if path == "/api/state":
                if FLASHER.active:
                    return self._send_json({"error": "Actualización de firmware en curso.", "flashing": True}, 503)
                if DEVICE.is_backup_running():
                    return self._send_json({"error": "Respaldo de presets y escenas en curso.", "backingUp": True}, 503)
                return self._send_json(DEVICE.get_full_state())
            if path == "/api/poll":
                if FLASHER.active:
                    return self._send_json({"changed": False, "flashing": True})
                if DEVICE.is_backup_running():
                    return self._send_json({"changed": False, "backingUp": True})
                return self._send_json(DEVICE.poll_live_state())
            if path == "/api/nam/slots":
                return self._send_json({"slots": DEVICE.list_nam_slots()})
            if path == "/api/nam/export-slot":
                slot = int(qs.get("slot", ["0"])[0])
                fname, data = DEVICE.export_nam_slot(slot)
                return self._send_bytes(data, "application/octet-stream", filename=fname)
            if path == "/api/nam/backup-zip":
                nam_root = os.path.join(BACKUP_ROOT, "NAM")
                fp = self._safe_join(nam_root, qs.get("name", [""])[0])
                fn = os.path.basename(fp) if fp else ""
                if not fn.lower().endswith(".zip") or not os.path.isfile(fp):
                    return self._send_json({"error": "Archivo ZIP de respaldo NAM no encontrado."}, 404)
                with open(fp, "rb") as zf:
                    return self._send_bytes(zf.read(), "application/zip", filename=fn)
            if path == "/api/ir/slots":
                return self._send_json(DEVICE.list_user_irs())
            if path == "/api/snaptone/slots":
                return self._send_json(DEVICE.list_snaptones())
            if path == "/api/scenes/export":
                fname, data = DEVICE.export_scene_bundle()
                return self._send_bytes(data, "application/json; charset=utf-8", filename=fname)
            if path == "/api/scenes/footswitches":
                return self._send_json(DEVICE.get_scene_footswitches())
            if path == "/api/scenes/names":
                slot_q = qs.get("slot", [None])[0]
                return self._send_json(DEVICE.get_lsn1_scene_names(None if slot_q is None else int(slot_q)))
            if path == "/api/fxlab/status":
                refresh_q = qs.get("refresh", ["0"])[0] in ("1", "true")
                return self._send_json(DEVICE.get_fxlab_status(refresh=refresh_q))
            if path == "/api/settings":
                return self._send_json(DEVICE.get_settings())
            if path == "/api/drum/live":
                return self._send_json(DEVICE.drum_live_read())
            if path == "/api/library":
                start = int(qs.get("start", ["0"])[0])
                count = int(qs.get("count", ["32"])[0])
                return self._send_json({"presets": DEVICE.read_library_range(start, count)})
            if path == "/api/backup/presets-scenes/status":
                return self._send_json(DEVICE.get_presets_scenes_backup_status())
            if path == "/api/backup/presets-scenes/download":
                fn = qs.get("name", [None])[0]
                fname, data = DEVICE.get_presets_scenes_backup_zip(fn)
                return self._send_bytes(data, "application/zip", filename=fname)
            if path == "/api/backups/list":
                return self._send_json(DEVICE.list_backups())
            if path == "/api/backups/presets":
                bid = qs.get("id", [""])[0]
                return self._send_json(DEVICE.list_backup_presets(bid))
            if path == "/api/backups/restore/status":
                return self._send_json(DEVICE.get_backup_restore_status())
            if path == "/api/backups/download":
                bid = qs.get("id", qs.get("name", [""]))[0]
                fname, data = DEVICE.get_backup_zip(bid)
                return self._send_bytes(data, "application/zip", filename=fname)
            if path == "/api/cloud/downloads":
                return self._send_json(DEVICE.list_cloud_downloads())
            if path == "/api/saved-presets":
                return self._send_json(SAVED_PRESETS.list_saved_presets(DEVICE))
            if path == "/api/presets/download-file":
                col = qs.get("collection", ["offline"])[0]
                fn = qs.get("filename", [""])[0]
                fname, data = DEVICE.read_collection_prst_bytes(col, fn)
                return self._send_bytes(data, "application/octet-stream", filename=fname)
            if path == "/api/presets/names":
                refresh = qs.get("refresh", ["0"])[0] in ("1", "true")
                start = int(qs["start"][0]) if "start" in qs else None
                count = int(qs["count"][0]) if "count" in qs else None
                return self._send_json(DEVICE.get_preset_names(refresh=refresh, start=start, count=count))
            if path == "/api/offline/list":
                return self._send_json(DEVICE.list_offline_presets())
            if path == "/api/offline/read":
                fn = qs.get("filename", [""])[0]
                return self._send_json(DEVICE.read_offline_preset_dict(fn))
            if path == "/api/cloud/presets":
                from gp200 import preset_cloud

                src = qs.get("source", ["all"])[0]
                pg = int(qs.get("page", ["1"])[0])
                q = qs.get("q", [""])[0]
                srt = qs.get("sort", ["date"])[0]
                return self._send_json(preset_cloud.list_cloud_presets(source=src, page=pg, query=q, sort=srt))
            if path == "/api/gpsnap/scenes":
                return self._send_json(DEVICE.get_gpsnap_scenes())
            if path == "/api/songbook":
                sb_file = os.path.join(GP200_ROOT, "songbook.json")
                if not os.path.isfile(sb_file):
                    return self._send_json({"songs": [], "setlists": [], "path": sb_file})
                with _SONGBOOK_LOCK:
                    with open(sb_file, "r", encoding="utf-8") as f:
                        data = json.load(f)
                songs = data.get("songs", []) if isinstance(data, dict) else (data if isinstance(data, list) else [])
                setlists = data.get("setlists", []) if isinstance(data, dict) else []
                return self._send_json({"songs": songs, "setlists": setlists, "path": sb_file})
            if path == "/api/riffs":
                riffs_dir = os.path.join(GP200_ROOT, "riffs")
                idx_file = os.path.join(riffs_dir, "riffs.json")
                if not os.path.isfile(idx_file):
                    return self._send_json({"riffs": [], "dir": riffs_dir})
                with _RIFFS_LOCK:
                    with open(idx_file, "r", encoding="utf-8") as f:
                        items = json.load(f)
                if not isinstance(items, list):
                    items = []
                items = [it for it in items if os.path.isfile(os.path.join(riffs_dir, os.path.basename(str(it.get("filename", "")))))]
                return self._send_json({"riffs": items, "dir": riffs_dir})
            if path == "/api/riffs/file":
                riffs_dir = os.path.join(GP200_ROOT, "riffs")
                fp = self._safe_join(riffs_dir, qs.get("name", [""])[0])
                fn = os.path.basename(fp) if fp else ""
                if not fn:
                    return self._send_json({"error": "Archivo inválido"}, 400)
                if not os.path.isfile(fp):
                    return self._send_json({"error": "Riff no encontrado"}, 404)
                ctype = _guess_static_mime(fp, "audio/webm")
                with open(fp, "rb") as f:
                    raw = f.read()
                return self._send_bytes(raw, ctype, cache=True)
            if path == "/api/mobile/version":
                import hashlib

                def _file_sha(p: str) -> str:
                    if not os.path.isfile(p):
                        return ""
                    h = hashlib.sha256()
                    with open(p, "rb") as f:
                        for chunk in iter(lambda: f.read(65536), b""):
                            h.update(chunk)
                    return h.hexdigest()[:12]

                ui_h = hashlib.sha256()
                for rel_f in ("mobile.html", "pedal-art.js", "gear-info.js", "i18n.js", "nam-converter.js", "songbook.js", "cloud-sync.js", "icon.svg"):
                    fp = UPDATER.resolve_web_file(rel_f) or os.path.join(WEB_DIR, rel_f)
                    if os.path.isfile(fp):
                        with open(fp, "rb") as f:
                            ui_h.update(f.read())
                apk_path = os.path.join(BASE_DIR, "GP200-Mod-Studio.apk")
                if not os.path.isfile(apk_path):
                    apk_path = os.path.join(BASE_DIR, "android-app", "app", "build", "outputs", "apk", "debug", "app-debug.apk")
                apk_exists = os.path.isfile(apk_path)
                apk_vc = 0
                apk_vn = ""
                gradle_path = os.path.join(BASE_DIR, "android-app", "app", "build.gradle.kts")
                if os.path.isfile(gradle_path):
                    try:
                        with open(gradle_path, "r", encoding="utf-8") as gf:
                            gtxt = gf.read()
                        m_vc = re.search(r"versionCode\s*=\s*(\d+)", gtxt)
                        m_vn = re.search(r'versionName\s*=\s*"([^"]+)"', gtxt)
                        if m_vc:
                            apk_vc = int(m_vc.group(1))
                        if m_vn:
                            apk_vn = m_vn.group(1)
                    except Exception:
                        pass
                return self._send_json(
                    {
                        "uiHash": ui_h.hexdigest()[:12],
                        "apkReady": apk_exists,
                        "apkHash": _file_sha(apk_path) if apk_exists else "",
                        "apkSize": os.path.getsize(apk_path) if apk_exists else 0,
                        "apkMtime": int(os.path.getmtime(apk_path)) if apk_exists else 0,
                        "apkVersionCode": apk_vc,
                        "apkVersionName": apk_vn,
                    }
                )
            if path in ("/api/mobile/catalog.js", "/catalog.js"):
                cat_json = json.dumps(DEVICE.catalog.export_families_summary(), ensure_ascii=False)
                gpf_path = os.path.join(UPDATER.resolve_data_dir(), "gpforge-catalog.json")
                if not os.path.isfile(gpf_path):
                    gpf_path = os.path.join(BASE_DIR, "refs", "data", "gpforge-catalog.json")
                gpf_json = "null"
                if os.path.isfile(gpf_path):
                    try:
                        with open(gpf_path, "r", encoding="utf-8") as gf:
                            gpf_json = json.dumps(json.load(gf), ensure_ascii=False)
                    except Exception:
                        gpf_json = "null"
                js = f"window.__EMBEDDED_CATALOG__ = {cat_json};\nwindow.__GPFORGE_OVERLAY__ = {gpf_json};\n"
                return self._send_bytes(js.encode("utf-8"), "application/javascript; charset=utf-8")
            if path == "/api/mobile/apk":
                apk_path = os.path.join(BASE_DIR, "GP200-Mod-Studio.apk")
                if not os.path.isfile(apk_path):
                    apk_path = os.path.join(BASE_DIR, "android-app", "app", "build", "outputs", "apk", "debug", "app-debug.apk")
                if not os.path.isfile(apk_path):
                    return self._send_json({"error": "APK aún no compilado."}, 404)
                with open(apk_path, "rb") as f:
                    return self._send_bytes(
                        f.read(),
                        "application/vnd.android.package-archive",
                        filename="GP200-Mod-Studio.apk",
                    )
            if path == "/api/mobile/offline-app":
                def _web_p(rel_name: str) -> str:
                    return UPDATER.resolve_web_file(rel_name) or os.path.join(WEB_DIR, rel_name)

                with open(_web_p("mobile.html"), "r", encoding="utf-8") as f:
                    html = f.read()
                icon_b64 = ""
                icon_path = _web_p("icon.svg")
                if os.path.isfile(icon_path):
                    with open(icon_path, "rb") as f:
                        icon_b64 = "data:image/svg+xml;base64," + base64.b64encode(f.read()).decode("ascii")
                cat_json = json.dumps(DEVICE.catalog.export_families_summary(), ensure_ascii=False).replace("</", "<\\/")
                host_hdr = (self.headers.get("Host") or "").strip()
                if not host_hdr or host_hdr.startswith(("127.", "localhost")) or not re.match(r"^[A-Za-z0-9.\-:\[\]]+$", host_hdr):
                    host_hdr = f"{REMOTE.status()['localIp']}:{PORT}"
                pc_info = json.dumps(
                    {
                        "baseUrl": f"http://{host_hdr}",
                        "pin": REMOTE.pin if self._is_local() else "",
                        "standalone": True,
                        "iconDataUrl": icon_b64,
                    },
                    ensure_ascii=False,
                ).replace("</", "<\\/")
                pedal_art_js = ""
                pa_path = _web_p("pedal-art.js")
                if os.path.isfile(pa_path):
                    with open(pa_path, "r", encoding="utf-8") as f:
                        pedal_art_js = f.read().replace("</", "<\\/")
                gear_info_js = ""
                gi_path = _web_p("gear-info.js")
                if os.path.isfile(gi_path):
                    with open(gi_path, "r", encoding="utf-8") as f:
                        gear_info_js = f.read().replace("</", "<\\/")
                songbook_js = ""
                sb_path = _web_p("songbook.js")
                if os.path.isfile(sb_path):
                    with open(sb_path, "r", encoding="utf-8") as f:
                        songbook_js = f.read().replace("</", "<\\/")
                inject = (
                    f"<script>window.__EMBEDDED_CATALOG__={cat_json};"
                    f"window.__PC_SERVER__={pc_info};</script>\n"
                    f"<script>{pedal_art_js}</script>\n"
                    f"<script>{gear_info_js}</script>\n"
                    f"<script>{songbook_js}</script>\n</head>"
                )
                bundled = html.replace("</head>", inject, 1)
                bundled = re.sub(r'<script\s+src="/?(?:pedal-art|gear-info|songbook)\.js(?:\?[^"]*)?"[^>]*></script>', "", bundled)
                if icon_b64:
                    bundled = bundled.replace('src="/icon.svg"', f'src="{icon_b64}"').replace('href="/icon.svg"', f'href="{icon_b64}"')
                return self._send_bytes(
                    bundled.encode("utf-8"),
                    "text/html; charset=utf-8",
                    filename="GP200-Studio-Offline.html",
                )
            if path == "/api/preset/export":
                fname, data = DEVICE.export_active_prst()
                return self._send_bytes(data, "application/octet-stream", filename=fname)
            if path == "/api/preset/export-pack":
                fname, data = DEVICE.export_preset_pack()
                return self._send_bytes(data, "application/zip", filename=fname)
            if path == "/api/bank/levels":
                b_raw = qs.get("bank", [None])[0]
                bank_idx = int(b_raw) if (b_raw is not None and str(b_raw).strip() != "") else None
                return self._send_json(DEVICE.get_bank_levels(bank_idx))
            if path == "/api/firmware/local":
                return self._send_json(fw.list_local_firmware())
            if path == "/api/firmware/flasher/status":
                return self._send_json(FLASHER.get_status())
            if path == "/api/firmware/online-catalog":
                return self._send_json(fw.get_online_catalog())
            if path == "/api/firmware/updates":
                return self._send_json(fw.check_goaltoday_updates())
            if path == "/api/firmware/custom/status":
                return self._send_json(fw_custom.get_status())
            if path == "/api/firmware/custom/preview":
                theme = qs.get("theme", ["glyph"])[0]
                tint = qs.get("tint", ["#d71921"])[0]
                sc = int(qs.get("saveColor", ["2"])[0])
                bstyle = qs.get("blockStyle", ["stock"])[0]
                screen = qs.get("screen", ["play"])[0]
                fs_raw = qs.get("fsColors", [""])[0]
                fs_list = [x.strip() for x in fs_raw.split(",")] if fs_raw else None
                png = fw_custom.render_preview_png(theme=theme, tint_hex=tint, save_color=sc, block_style=bstyle, screen=screen, fs_colors=fs_list)
                return self._send_bytes(png, "image/png", cache=False)
            if path == "/api/firmware/custom/download":
                fp = self._safe_join(fw.MOD_DIR, qs.get("name", [""])[0])
                fn = os.path.basename(fp) if fp else ""
                if not fn.lower().endswith(".bin") or not os.path.isfile(fp):
                    return self._send_json({"error": "Archivo .bin no encontrado"}, 404)
                with open(fp, "rb") as bf:
                    return self._send_bytes(bf.read(), "application/octet-stream", filename=fn)
            if path == "/api/nam/library":
                only_compat = qs.get("compatible", ["0"])[0] in ("1", "true")
                return self._send_json({"files": T3K.list_local_library(only_compatible=only_compat), "dir": T3K.status()["libraryDir"]})
            if path == "/api/ir/library":
                ir_dir = T3K.status().get("irLibraryDir") or os.path.join(os.path.dirname(T3K.status()["libraryDir"]), "ir-library")
                os.makedirs(ir_dir, exist_ok=True)
                ir_files = []
                for fn in sorted(os.listdir(ir_dir)):
                    if not fn.lower().endswith((".wav", ".ir")):
                        continue
                    fp = os.path.join(ir_dir, fn)
                    if os.path.isfile(fp):
                        ir_files.append({
                            "filename": fn,
                            "size": os.path.getsize(fp),
                            "suggestedName": os.path.splitext(fn)[0][:16],
                        })
                return self._send_json({"files": ir_files, "dir": ir_dir})
            if path == "/api/snaptone/library":
                os.makedirs(SNAPTONE_LIB_DIR, exist_ok=True)
                st_files = []
                for fn in sorted(os.listdir(SNAPTONE_LIB_DIR)):
                    if not fn.lower().endswith((".clo", ".snt", ".snaptone")):
                        continue
                    fp = os.path.join(SNAPTONE_LIB_DIR, fn)
                    if os.path.isfile(fp):
                        st_files.append({
                            "filename": fn,
                            "size": os.path.getsize(fp),
                            "suggestedName": os.path.splitext(fn)[0][:15],
                        })
                return self._send_json({"files": st_files, "dir": SNAPTONE_LIB_DIR})
            if path == "/api/vault/status":
                return self._send_json(DEVICE.get_vault_status())
            if path == "/api/vault/rig-export":
                fname, data = DEVICE.export_rig_vault_zip()
                return self._send_bytes(data, "application/zip", filename=fname)
            if path == "/api/vault/rig-restore/status":
                return self._send_json(DEVICE.get_rig_restore_status())
            if path == "/api/gdrive/status":
                return self._send_json(GDRIVE.status())
            if path == "/api/gdrive/op-status":
                return self._send_json(GDRIVE.get_op_status())
            if path == "/api/gdrive/refresh":
                return self._send_json(GDRIVE.refresh_remote())
            if path == "/api/gdrive/login":
                login_html = f"""<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Google Drive · Live Studio GP-200</title>
<style>
  body{{background:#0a0b0e;color:#f3f4f6;font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;display:flex;align-items:center;justify-content:center;min-height:100vh;margin:0;padding:18px;box-sizing:border-box;}}
  .card{{background:#14161c;border:1px solid #2b2f3a;border-radius:20px;padding:28px 26px;max-width:440px;width:100%;text-align:center;box-shadow:0 20px 50px rgba(0,0,0,.55);}}
  h2{{margin:0 0 8px;font-size:20px;}}
  p{{color:#a1a7b5;font-size:14px;line-height:1.5;margin:0 0 18px;}}
  button{{background:#d99044;color:#0b0c10;border:none;border-radius:12px;padding:12px 22px;font-size:14px;font-weight:800;cursor:pointer;width:100%;}}
  button:disabled{{opacity:.55;cursor:wait;}}
  .ok{{color:#34d399;font-weight:700;}}
  .err{{color:#f87171;font-size:13px;margin-top:12px;word-break:break-word;}}
</style>
<script src="https://www.gstatic.com/firebasejs/10.12.5/firebase-app-compat.js"></script>
<script src="https://www.gstatic.com/firebasejs/10.12.5/firebase-auth-compat.js"></script>
</head><body><div class="card">
  <h2>Conectar Google Drive</h2>
  <p id="msg">Iniciá sesión con tu cuenta de Google para sincronizar tu Rig Completo de GP-200 en tu carpeta privada <strong>Live Studio GP-200</strong>.</p>
  <button id="btnGo" type="button">Continuar con Google</button>
  <div id="err" class="err"></div>
</div>
<script>
if (location.hostname === "127.0.0.1") {{
  location.replace("http://localhost:" + (location.port || "{PORT}") + "/api/gdrive/login");
}}
const cfg = {{
  apiKey: "AIzaSyClxUvVyktkhBuCeDxZ2fWxZW80Yv9jSZ8",
  authDomain: "live-stage-e29de.firebaseapp.com",
  projectId: "live-stage-e29de",
  storageBucket: "live-stage-e29de.firebasestorage.app",
  messagingSenderId: "715680114318",
  appId: "1:715680114318:web:99ea9e943a7322f2c34bdf"
}};
firebase.initializeApp(cfg);
const auth = firebase.auth();
const msgEl = document.getElementById("msg");
const errEl = document.getElementById("err");
const btn = document.getElementById("btnGo");

async function finishSession(res) {{
  const token = res && res.credential && res.credential.accessToken;
  if (!token) throw new Error("Google no devolvió permiso de Google Drive (drive.file).");
  const u = res.user || {{}};
  const r = await fetch("/api/gdrive/session", {{
    method: "POST",
    headers: {{ "Content-Type": "application/json" }},
    body: JSON.stringify({{ accessToken: token, email: u.email || "", name: u.displayName || "", picture: u.photoURL || "", expiresIn: 3500 }})
  }});
  const j = await r.json();
  if (!r.ok || j.error) throw new Error(j.error || "Error guardando sesión local.");
  msgEl.innerHTML = '<span class="ok">✓ Conectado como ' + (u.email || "Google Drive") + '</span><br>Ya podés cerrar esta pestaña y volver a Live Studio.';
  btn.style.display = "none";
  try {{ if (window.opener) window.opener.postMessage({{ type: "gdrive-callback", ok: true, msg: "✓ Conectado a Google Drive (" + (u.email || "") + ")" }}, "*"); }} catch(_) {{}}
  setTimeout(() => {{ try {{ window.close(); }} catch(_) {{}} }}, 1400);
}}

auth.getRedirectResult().then((res) => {{
  if (res && res.credential && res.credential.accessToken) {{
    btn.disabled = true;
    msgEl.textContent = "Guardando conexión con Live Studio...";
    return finishSession(res);
  }}
}}).catch((e) => {{ errEl.textContent = e.message || String(e); }});

btn.addEventListener("click", async () => {{
  errEl.textContent = "";
  btn.disabled = true;
  const provider = new firebase.auth.GoogleAuthProvider();
  provider.addScope("https://www.googleapis.com/auth/drive.file");
  provider.setCustomParameters({{ prompt: "select_account" }});
  try {{
    const res = await auth.signInWithPopup(provider);
    await finishSession(res);
  }} catch (e) {{
    const code = String(e && e.code || "");
    if (code.includes("popup")) {{
      msgEl.textContent = "Redirigiendo a Google...";
      auth.signInWithRedirect(provider);
      return;
    }}
    errEl.textContent = e.message || String(e);
    btn.disabled = false;
  }}
}});
</script></body></html>"""
                return self._send_bytes(login_html.encode("utf-8"), "text/html; charset=utf-8")
            if path == "/api/gdrive/callback":
                ok, msg = GDRIVE.handle_callback(qs)
                safe_msg = html_mod.escape(str(msg))
                html = f"""<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><title>Google Drive · Live Studio</title>
                <style>body{{background:#000;color:#f2f2f2;font-family:Space Grotesk,sans-serif;display:flex;align-items:center;justify-content:center;height:100vh;margin:0;}}
                .box{{background:#0e0e0e;border:1px solid #2a2a2a;border-radius:24px;padding:28px 32px;max-width:460px;text-align:center;}}
                h2{{margin:0 0 10px;}}p{{color:#8c8c8c;line-height:1.5;}}a{{display:inline-block;margin-top:16px;padding:10px 20px;border-radius:999px;background:#f2f2f2;color:#000;text-decoration:none;font-weight:700;}}</style></head>
                <body><div class="box"><h2>{'✓ Listo' if ok else 'Error Google Drive'}</h2><p>{safe_msg}</p><a href="http://127.0.0.1:{PORT}/">Volver a Live Studio</a></div>
                <script>try{{if(window.opener){{window.opener.postMessage({{type:'gdrive-callback',ok:{'true' if ok else 'false'},msg:{json.dumps(str(msg))}}},'*');setTimeout(()=>window.close(),1200);}}}}catch(e){{}}</script></body></html>"""
                return self._send_bytes(html.encode("utf-8"), "text/html; charset=utf-8")
            if path == "/api/vault/item":
                from gp200.paths import VAULT_DIR
                cat = qs.get("cat", [""])[0].strip().lower()
                key = qs.get("key", [""])[0].strip()
                if cat == "presets":
                    fp = self._safe_join(os.path.join(VAULT_DIR, "presets"), f"{int(key):03d}.prst")
                elif cat == "scenes":
                    fp = self._safe_join(os.path.join(VAULT_DIR, "scenes"), f"{int(key):03d}.gpscene")
                elif cat == "nams":
                    fp = self._safe_join(os.path.join(VAULT_DIR, "nams"), f"{int(key):02d}.bin")
                elif cat == "ir-slots":
                    fp = self._safe_join(os.path.join(VAULT_DIR, "ir-slots"), f"{int(key):02d}.wav")
                elif cat == "snaptone-slots":
                    fp = self._safe_join(os.path.join(VAULT_DIR, "snaptone-slots"), f"{int(key):02d}.clo")
                elif cat == "globals":
                    fp = os.path.join(VAULT_DIR, "globals.json")
                elif cat == "irs":
                    ir_dir = T3K.status().get("irLibraryDir") or os.path.join(os.path.dirname(T3K.status()["libraryDir"]), "ir-library")
                    fp = self._safe_join(ir_dir, key)
                elif cat == "namlib":
                    fp = self._safe_join(T3K.status()["libraryDir"], key)
                else:
                    return self._send_json({"error": "Categoría inválida"}, 400)
                if not fp or not os.path.isfile(fp):
                    return self._send_json({"error": "Elemento no encontrado en la Bóveda"}, 404)
                with open(fp, "rb") as vf:
                    raw = vf.read()
                return self._send_json({"ok": True, "filename": os.path.basename(fp), "size": len(raw), "base64": base64.b64encode(raw).decode("ascii")})
            if path == "/api/tone3000/status":
                return self._send_json(T3K.status())
            if path == "/api/tone3000/callback":
                ok, msg = T3K.handle_callback(qs)
                safe_msg = html_mod.escape(str(msg))
                html = f"""<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><title>TONE3000 · Live Studio</title>
                <style>body{{background:#000;color:#f2f2f2;font-family:Space Grotesk,sans-serif;display:flex;align-items:center;justify-content:center;height:100vh;margin:0;}}
                .box{{background:#0e0e0e;border:1px solid #2a2a2a;border-radius:24px;padding:28px 32px;max-width:460px;text-align:center;}}
                h2{{margin:0 0 10px;}}p{{color:#8c8c8c;line-height:1.5;}}a{{display:inline-block;margin-top:16px;padding:10px 20px;border-radius:999px;background:#f2f2f2;color:#000;text-decoration:none;font-weight:700;}}</style></head>
                <body><div class="box"><h2>{'✓ Listo' if ok else 'Error TONE3000'}</h2><p>{safe_msg}</p><a href="http://127.0.0.1:{PORT}/">Volver a Live Studio</a></div>
                <script>try{{if(window.opener){{window.opener.postMessage({{type:'t3k-callback',ok:{'true' if ok else 'false'}}},'*');setTimeout(()=>window.close(),1200);}}}}catch(e){{}}</script></body></html>"""
                return self._send_bytes(html.encode("utf-8"), "text/html; charset=utf-8")
            if path == "/api/tone3000/browse":
                mode = qs.get("mode", ["trending"])[0]
                query = qs.get("query", [""])[0]
                gear = qs.get("gear", ["all"])[0]
                page = int(qs.get("page", ["1"])[0])
                only_lite = qs.get("only_lite", ["1"])[0] in ("1", "true")
                return self._send_json(T3K.browse_tones(mode=mode, query=query, gear=gear, page=page, only_lite=only_lite))
            if path == "/api/tone3000/models":
                tone_id = qs.get("tone_id", [""])[0]
                only_lite = qs.get("only_lite", ["1"])[0] in ("1", "true")
                return self._send_json(T3K.get_tone_models(tone_id, only_a2_lite=only_lite))
            if path.startswith("/firmware/patcher/"):
                full = self._safe_join(fw.PATCHER_DIR, unquote(path[len("/firmware/patcher/") :]))
                if not full or not os.path.isfile(full):
                    return self._send_json({"error": "Patcher no encontrado."}, 404)
                with open(full, "rb") as f:
                    return self._send_bytes(f.read(), "text/html; charset=utf-8")
            if path.startswith("/artwork/"):
                rel_art = unquote(path[len("/artwork/") :]).lstrip("/")
                full = os.path.normpath(os.path.join(ARTWORK_DIR, rel_art))
                if not _is_within_dir(full, ARTWORK_DIR) or not os.path.isfile(full):
                    return self._send_json({"error": "Artwork not found"}, 404)
                ctype = _guess_static_mime(full, "image/png")
                with open(full, "rb") as f:
                    return self._send_bytes(f.read(), ctype, cache=True)

            # Static files from web/
            if path in ("/mobile", "/mobile/"):
                rel = "mobile.html"
            elif path == "/favicon.ico":
                rel = "icon.svg"
            elif path in ("/", ""):
                rel = "index.html" if self._is_local() else "mobile.html"
            else:
                rel = path.lstrip("/")
            ota_full = UPDATER.resolve_web_file(rel)
            if ota_full:
                full = ota_full
            else:
                full = os.path.normpath(os.path.join(WEB_DIR, rel))
                if not _is_within_dir(full, WEB_DIR) or not os.path.isfile(full):
                    return self._send_json({"error": "Not found"}, 404)
            ctype = _guess_static_mime(full)
            with open(full, "rb") as f:
                raw_bytes = f.read()
            if rel == "index.html" and AI_TONE is not None and self._is_local() and os.path.isfile(os.path.join(WEB_DIR, "ai-tone.js")):
                raw_bytes = raw_bytes.replace(b"</body>", b'  <script src="/ai-tone.js" defer></script>\n</body>', 1)
            return self._send_bytes(raw_bytes, ctype)
        except FileNotFoundError as e:
            msg = str(e)
            is_usb = (
                ("GP-200" in msg and any(k in msg for k in ("USB", "WinMM", "CoreMIDI", "Bootloader", "Update")))
                or "/dev/snd/midi" in msg
            )
            return self._send_json({"error": msg, "disconnected": is_usb}, 503 if is_usb else 404)
        except OverflowError as e:
            return self._send_json({"error": str(e)}, 413)
        except (KeyError, TypeError, ValueError, RuntimeError, json.JSONDecodeError) as e:
            return self._send_json({"error": str(e)}, 400)
        except Exception as e:
            traceback.print_exc()
            return self._send_json({"error": str(e)}, 500)

    def do_POST(self):
        parsed = urlparse(self.path)
        path = parsed.path
        qs = parse_qs(parsed.query)
        try:
            if not self._check_remote_access(path, qs):
                return
            body = self._read_json()
            if path == "/api/remote/config":
                if not self._is_local():
                    return self._send_json({"error": "Solo modificable desde la PC local."}, 403)
                return self._send_json(
                    REMOTE.set_config(
                        enabled=body.get("enabled"),
                        regenerate_pin=bool(body.get("regeneratePin", False)),
                        require_pin=body.get("requirePin"),
                    )
                )
            if path == "/api/remote/hotspot/start":
                if not self._is_local():
                    return self._send_json({"error": "Solo modificable desde la PC local."}, 403)
                return self._send_json(
                    REMOTE.start_hotspot(ssid=body.get("ssid"), password=body.get("password"))
                )
            if path == "/api/remote/hotspot/stop":
                if not self._is_local():
                    return self._send_json({"error": "Solo modificable desde la PC local."}, 403)
                return self._send_json(REMOTE.stop_hotspot())
            if path == "/api/remote/auth":
                pin = str(body.get("pin", "")).strip()
                if not REMOTE.verify_pin(pin):
                    return self._send_json({"error": "PIN incorrecto."}, 401)
                data = json.dumps({"ok": True}).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Set-Cookie", f"gp200_pin={pin}; Path=/; SameSite=Lax; Max-Age=2592000")
                self.send_header("Content-Length", str(len(data)))
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                self.wfile.write(data)
                return
            if path == "/api/demo/toggle":
                want = bool(body.get("enabled", not DEVICE.demo_enabled))
                return self._send_json(DEVICE.set_demo_enabled(want))
            if path == "/api/connect":
                if FLASHER.active:
                    return self._send_json({"error": "Actualización de firmware en curso; esperá a que termine."}, 409)
                return self._send_json(DEVICE.connect())
            if path == "/api/window/style":
                if not self._is_local():
                    return self._send_json({"ok": False}, 403)
                dark = bool(body.get("dark", True))
                bg = str(body.get("bg", "#0b0e14")).strip()[:16] or "#0b0e14"
                text = str(body.get("text", "#eef2ff")).strip()[:16] or "#eef2ff"
                accent = str(body.get("accent", "#e11d48")).strip()[:16] or "#e11d48"
                with _WINDOW_STYLE_LOCK:
                    _WINDOW_STYLE.update({"dark": dark, "bg": bg, "text": text, "accent": accent})
                    snap = dict(_WINDOW_STYLE)
                    cbs = list(_WINDOW_STYLE_CALLBACKS)
                for cb in cbs:
                    try:
                        cb(snap)
                    except Exception:
                        pass
                return self._send_json({"ok": True, "style": snap})
            if path == "/api/app/update-install":
                if not self._is_local():
                    return self._send_json({"error": "Solo disponible desde el equipo local."}, 403)
                ch = str(body.get("channel") or "stable")
                return self._send_json(UPDATER.start_update(channel=ch))
            if path == "/api/app/update-rollback":
                if not self._is_local():
                    return self._send_json({"error": "Solo disponible desde el equipo local."}, 403)
                return self._send_json(UPDATER.clear_overlay())
            if path == "/api/preset/select":
                return self._send_json(DEVICE.select_preset(int(body["slot"]), fast=bool(body.get("fast", False))))
            if path == "/api/preset/save":
                return self._send_json(DEVICE.save_preset(int(body["slot"]), str(body["name"])))
            if path == "/api/presets/organize":
                return self._send_json(
                    DEVICE.organize_presets(
                        action=str(body.get("action") or "swap"),
                        from_slot=int(body["fromSlot"]),
                        to_slot=int(body["toSlot"]),
                        include_scenes=bool(body.get("includeScenes", True)),
                    )
                )
            if path == "/api/banks/organize":
                return self._send_json(
                    DEVICE.organize_banks(
                        action=str(body.get("action") or "swap"),
                        from_bank=int(body["fromBank"]),
                        to_bank=int(body["toBank"]),
                        include_scenes=bool(body.get("includeScenes", True)),
                    )
                )
            if path == "/api/scenes/organize":
                return self._send_json(
                    DEVICE.organize_scenes(
                        action=str(body.get("action") or "swap"),
                        from_scene=int(body["fromScene"]),
                        to_scene=int(body["toScene"]),
                        slot=int(body["slot"]) if body.get("slot") is not None else None,
                    )
                )
            if path == "/api/organizer/undo":
                return self._send_json(DEVICE.undo_last_organize())
            if path == "/api/ai/config" and AI_TONE is not None and self._is_local():
                return self._send_json(AI_TONE.save_ai_config(body))
            if path == "/api/ai/tone" and AI_TONE is not None and self._is_local():
                return self._send_json(
                    AI_TONE.generate_and_apply_tone(
                        DEVICE,
                        prompt=str(body.get("prompt") or ""),
                        guitar=str(body.get("guitar") or "humbucker"),
                        mode=str(body.get("mode") or "create"),
                        generate_scenes=bool(body.get("generateScenes", False)),
                        include_cloud=bool(body.get("includeCloud", True)),
                        lang=str(body.get("lang") or "es"),
                    )
                )
            if path == "/api/ai/recommend" and AI_TONE is not None and self._is_local():
                return self._send_json(
                    AI_TONE.recommend_cloud_presets(
                        prompt=str(body.get("prompt") or ""),
                        guitar=str(body.get("guitar") or "humbucker"),
                        limit=int(body.get("limit") or 6),
                    )
                )
            if path == "/api/ai/undo" and AI_TONE is not None and self._is_local():
                return self._send_json(AI_TONE.undo_last_ai_tone(DEVICE))
            if path == "/api/preset/general":
                return self._send_json(
                    DEVICE.set_general(
                        name=body.get("name"),
                        volume=body.get("volume"),
                        tempo=body.get("tempo"),
                    )
                )
            if path == "/api/effect/bypass":
                return self._send_json(DEVICE.set_bypass(int(body["module"]), bool(body["enabled"])))
            if path == "/api/effect/param":
                return self._send_json(
                    DEVICE.set_param(int(body["module"]), int(body["slot"]), float(body["value"]))
                )
            if path == "/api/effect/algorithm":
                nc_raw = body.get("nativeCode")
                nc_val = int(nc_raw) if nc_raw not in (None, "", 0, "0") else None
                return self._send_json(
                    DEVICE.set_algorithm(int(body["module"]), int(body["family"]), int(body["ordinal"]), native_code=nc_val)
                )
            if path == "/api/effect/paste":
                return self._send_json(
                    DEVICE.apply_block_snapshot(
                        int(body["module"]),
                        int(body["family"]),
                        int(body["ordinal"]),
                        bool(body["enabled"]),
                        list(body.get("parameters") or []),
                    )
                )
            if path == "/api/chain/order":
                return self._send_json(DEVICE.set_chain_order([int(x) for x in body["order"]]))
            if path == "/api/chain/dual":
                return self._send_json(
                    DEVICE.set_dual_chain(
                        enabled=bool(body["enabled"]),
                        start=int(body["start"]),
                        split=int(body["split"]),
                        end=int(body["end"]),
                        blend=float(body["blend"]),
                        align=int(body["align"]),
                        inverted=bool(body["inverted"]),
                    )
                )
            if path == "/api/chain/dual-move":
                return self._send_json(
                    DEVICE.set_dual_chain_move(
                        order=[int(x) for x in body["order"]],
                        start=int(body["start"]),
                        split=int(body["split"]),
                        end=int(body["end"]),
                        blend=float(body["blend"]),
                        align=int(body["align"]),
                        inverted=bool(body["inverted"]),
                    )
                )
            if path == "/api/chain/pan":
                return self._send_json(
                    DEVICE.set_branch_pan(
                        branch=int(body["branch"]),
                        value=int(body["value"]),
                    )
                )
            if path == "/api/chain/fx-loop":
                return self._send_json(
                    DEVICE.set_chain_fx_loop(
                        mode=str(body.get("mode", "off")),
                        send_group=int(body.get("sendGroup", 2)),
                        send_rank=int(body.get("sendRank", 0)),
                        ret_group=int(body.get("returnGroup", 2)),
                        ret_rank=int(body.get("returnRank", 0)),
                    )
                )
            if path == "/api/scenes/action":
                sc_idx = body.get("scene")
                if sc_idx is None:
                    sc_idx = body.get("sceneIndex")
                return self._send_json(
                    DEVICE.scene_action(
                        str(body["action"]),
                        None if sc_idx is None else int(sc_idx),
                        name=body.get("name"),
                        ctrl=body.get("ctrl"),
                        fast=bool(body.get("fast", False)),
                    )
                )
            if path == "/api/scenes/footswitch":
                return self._send_json(
                    DEVICE.set_scene_footswitch(int(body["slot"]), int(body["action"]))
                )
            if path == "/api/scenes/name":
                slot_v = body.get("slot")
                return self._send_json(
                    DEVICE.set_lsn1_scene_name(
                        scene=int(body["scene"]),
                        name=str(body.get("name") or ""),
                        slot=None if slot_v is None else int(slot_v),
                    )
                )
            if path == "/api/fxlab/inspect":
                raw = base64.b64decode(str(body.get("contentBase64") or ""))
                return self._send_json(DEVICE.inspect_fxlab_package(raw))
            if path == "/api/fxlab/install":
                if not self._is_local():
                    return self._send_json({"error": "FX Lab solo se puede instalar desde la PC local."}, 403)
                raw = base64.b64decode(str(body.get("contentBase64") or ""))
                return self._send_json(DEVICE.install_fxlab_package(raw, int(body["targetKey"])))
            if path == "/api/gpforge/dual-effect":
                return self._send_json(
                    DEVICE.set_gpforge_dual_effect(
                        module=int(body["module"]),
                        action=str(body.get("action") or "set"),
                        family=None if body.get("family") is None else int(body["family"]),
                        ordinal=None if body.get("ordinal") is None else int(body["ordinal"]),
                        enabled=None if body.get("enabled") is None else bool(body["enabled"]),
                        linked=None if body.get("linked") is None else bool(body["linked"]),
                        alternating=None if body.get("alternating") is None else bool(body["alternating"]),
                        param_slot=None if body.get("paramSlot") is None else int(body["paramSlot"]),
                        value=None if body.get("value") is None else float(body["value"]),
                    )
                )
            if path == "/api/gpforge/split-cd":
                return self._send_json(
                    DEVICE.set_gpforge_split_cd(
                        enabled=bool(body.get("enabled", False)),
                        start=None if body.get("start") is None else int(body["start"]),
                        split=None if body.get("split") is None else int(body["split"]),
                        end=None if body.get("end") is None else int(body["end"]),
                        blend=float(body.get("blend", 50.0)),
                        pan_c=int(body.get("panC", 0)),
                        pan_d=int(body.get("panD", 0)),
                        delay_ms=float(body.get("delayMs", 0.0)),
                        inverted=bool(body.get("inverted", False)),
                    )
                )
            if path == "/api/scenes/import":
                raw = base64.b64decode(body["contentBase64"])
                return self._send_json(DEVICE.import_scene_bundle(raw))
            if path == "/api/settings/auto-cab":
                return self._send_json(DEVICE.set_auto_cab_match(bool(body["enabled"])))
            if path == "/api/settings/global":
                return self._send_json(DEVICE.set_global_setting(int(body["selector"]), int(body["value"])))
            if path == "/api/settings/eq":
                fast = bool(body.get("fast", False))
                if isinstance(body.get("items"), list):
                    pairs = [(int(x["selector"]), float(x["value"])) for x in body["items"]]
                    return self._send_json(DEVICE.set_eq_batch(pairs, fast=fast))
                return self._send_json(
                    DEVICE.set_eq_batch([(int(body["selector"]), float(body["value"]))], fast=fast)
                )
            if path == "/api/settings/eq-reset":
                return self._send_json(DEVICE.reset_eq_flat())
            if path == "/api/midi/cc":
                if isinstance(body.get("messages"), list):
                    return self._send_json(DEVICE.send_midi_cc_batch(body["messages"], body.get("channel")))
                return self._send_json(
                    DEVICE.send_midi_cc(int(body["cc"]), int(body["value"]), body.get("channel"))
                )
            if path == "/api/settings/footswitch-mode":
                return self._send_json(DEVICE.set_footswitch_mode(int(body["mode"])))
            if path == "/api/settings/footswitch":
                return self._send_json(
                    DEVICE.set_global_footswitch(int(body["template"]), int(body["slot"]), int(body["action"]))
                )
            if path == "/api/settings/footswitch-reset":
                return self._send_json(DEVICE.reset_footswitch_template(int(body["template"])))
            if path == "/api/settings/drum":
                return self._send_json(
                    DEVICE.set_drum(
                        pattern=body.get("pattern"),
                        volume=body.get("volume"),
                        tempo=body.get("tempo"),
                        playing=body.get("playing"),
                    )
                )
            if path == "/api/drum/live/write":
                return self._send_json(
                    DEVICE.drum_live_write(int(body["slot"]), int(body["revision"]), body["pattern"])
                )
            if path == "/api/drum/bank/save":
                return self._send_json(
                    DEVICE.drum_bank_save_slot(int(body["slot"]), body["pattern"])
                )
            if path == "/api/preset/ctrl":
                return self._send_json(DEVICE.set_preset_ctrl(int(body["slot"]), int(body["mask"])))
            if path == "/api/preset/expression":
                return self._send_json(
                    DEVICE.set_preset_expression(
                        slot=int(body["slot"]),
                        module=int(body["module"]),
                        parameter=int(body["parameter"]),
                        min_val=body.get("min"),
                        max_val=body.get("max"),
                    )
                )
            if path == "/api/preset/quick":
                return self._send_json(
                    DEVICE.set_preset_quick(
                        slot=int(body["slot"]),
                        module=int(body["module"]),
                        parameter=int(body["parameter"]),
                    )
                )
            if path == "/api/ir/preview":
                raw = base64.b64decode(body["contentBase64"])
                return self._send_json(DEVICE.preview_user_ir(raw, str(body.get("name", "User_IR"))))
            if path == "/api/ir/upload":
                raw = base64.b64decode(body["contentBase64"])
                return self._send_json(
                    DEVICE.upload_user_ir(
                        int(body["slot"]),
                        str(body["name"]),
                        raw,
                        str(body.get("filename", "ir.wav")),
                    )
                )
            if path == "/api/ir/rename":
                return self._send_json(DEVICE.rename_user_ir(int(body["slot"]), str(body["name"])))
            if path == "/api/ir/clear":
                return self._send_json(DEVICE.clear_user_ir(int(body["slot"])))
            if path == "/api/preset/options":
                return self._send_json(
                    DEVICE.set_preset_patch_options(
                        pan=body.get("pan"),
                        send_level=body.get("sendLevel"),
                        return_level=body.get("returnLevel"),
                        loop_mode=body.get("loopMode"),
                    )
                )
            if path == "/api/nam/upload":
                raw = base64.b64decode(body["contentBase64"]) if body.get("contentBase64") else str(body.get("namText", "")).encode("utf-8")
                res = DEVICE.upload_nam(int(body["slot"]), str(body["name"]), raw)
                return self._send_json(res)
            if path == "/api/nam/rename":
                res = DEVICE.rename_nam_slot(int(body["slot"]), str(body["name"]))
                return self._send_json(res)
            if path == "/api/nam/backup-all":
                return self._send_json(DEVICE.backup_all_nams())
            if path == "/api/nam/library/save":
                raw = base64.b64decode(body["contentBase64"])
                return self._send_json(T3K.save_local_nam(str(body["filename"]), raw))
            if path == "/api/ir/library/save":
                raw = base64.b64decode(body["contentBase64"])
                safe_ir = os.path.basename(str(body.get("filename") or "import_ir.wav")).strip()
                if not safe_ir.lower().endswith((".wav", ".ir")):
                    safe_ir += ".wav"
                os.makedirs(IR_LIB_DIR, exist_ok=True)
                dest = self._safe_join(IR_LIB_DIR, safe_ir)
                if not dest:
                    raise ValueError("Nombre de archivo IR inválido.")
                with open(dest, "wb") as f:
                    f.write(raw)
                return self._send_json({"ok": True, "filename": safe_ir, "dir": IR_LIB_DIR, "size": len(raw)})
            if path == "/api/snaptone/library/save":
                raw = base64.b64decode(body["contentBase64"])
                safe_st = os.path.basename(str(body.get("filename") or "capture.clo")).strip()
                if not safe_st.lower().endswith((".clo", ".snt", ".snaptone")):
                    safe_st += ".clo"
                os.makedirs(SNAPTONE_LIB_DIR, exist_ok=True)
                dest = self._safe_join(SNAPTONE_LIB_DIR, safe_st)
                if not dest:
                    raise ValueError("Nombre de archivo Snaptone inválido.")
                with open(dest, "wb") as f:
                    f.write(raw)
                return self._send_json({"ok": True, "filename": safe_st, "dir": SNAPTONE_LIB_DIR, "size": len(raw)})
            if path == "/api/snaptone/upload":
                blob = base64.b64decode(body["blobBase64"])
                slot = int(body["slot"])
                name = str(body.get("name") or f"SnapTone_{slot + 1}")
                # Save a local backup .clo copy in snaptone-library too
                try:
                    os.makedirs(SNAPTONE_LIB_DIR, exist_ok=True)
                    safe_fn = re.sub(r"[^A-Za-z0-9._-]+", "_", name).strip("_") or f"snaptone_{slot + 1}"
                    with open(os.path.join(SNAPTONE_LIB_DIR, f"{safe_fn}.clo"), "wb") as sf:
                        sf.write(blob)
                except Exception:
                    pass
                return self._send_json(DEVICE.upload_snaptone(slot, name, blob))
            if path == "/api/snaptone/rename":
                return self._send_json(DEVICE.rename_snaptone(int(body["slot"]), str(body.get("name") or "")))
            if path == "/api/snaptone/clear":
                return self._send_json(DEVICE.clear_snaptone(int(body["slot"])))
            if path == "/api/vault/sync":
                start = int(body.get("start", 0))
                count = int(body.get("count", 256))
                inc_sc = bool(body.get("includeScenes", True))
                inc_nam = bool(body.get("includeNams", True))
                return self._send_json(DEVICE.sync_vault_from_device(start=start, count=count, include_scenes=inc_sc, include_nams=inc_nam))
            if path == "/api/vault/open-preset":
                return self._send_json(DEVICE.open_vault_preset_offline(int(body["slot"])))
            if path == "/api/vault/link-ir":
                raw = base64.b64decode(body["contentBase64"])
                return self._send_json(DEVICE.vault_link_ir_slot(int(body["slot"]), str(body.get("name") or ""), raw, str(body.get("filename") or "User_IR.wav")))
            if path == "/api/vault/unlink-ir":
                return self._send_json(DEVICE.vault_unlink_ir_slot(int(body["slot"])))
            if path == "/api/vault/restore-ir":
                return self._send_json(DEVICE.vault_restore_ir_slot(int(body["slot"])))
            if path == "/api/vault/link-snaptone":
                raw = base64.b64decode(body["contentBase64"])
                return self._send_json(DEVICE.vault_link_snaptone_slot(int(body["slot"]), str(body.get("name") or ""), raw, str(body.get("filename") or "SnapTone.clo")))
            if path == "/api/vault/unlink-snaptone":
                return self._send_json(DEVICE.vault_unlink_snaptone_slot(int(body["slot"])))
            if path == "/api/vault/restore-snaptone":
                return self._send_json(DEVICE.vault_restore_snaptone_slot(int(body["slot"])))
            if path == "/api/vault/link-nam":
                raw = base64.b64decode(body["contentBase64"])
                return self._send_json(DEVICE.vault_link_nam_slot(int(body["slot"]), str(body.get("name") or ""), raw, str(body.get("filename") or "Capture.nam")))
            if path == "/api/vault/unlink-nam":
                return self._send_json(DEVICE.vault_unlink_nam_slot(int(body["slot"])))
            if path == "/api/vault/restore-nam":
                return self._send_json(DEVICE.vault_restore_nam_slot(int(body["slot"])))
            if path == "/api/vault/snapshot-globals":
                return self._send_json(DEVICE.vault_snapshot_globals())
            if path == "/api/vault/rig-import":
                raw = base64.b64decode(body["contentBase64"])
                return self._send_json(DEVICE.import_rig_vault_zip(raw))
            if path == "/api/vault/rig-restore/start":
                return self._send_json(DEVICE.start_rig_restore(
                    restore_globals=bool(body.get("globals", True)),
                    restore_irs=bool(body.get("irs", True)),
                    restore_snaptones=bool(body.get("snaptones", True)),
                    restore_nams=bool(body.get("nams", True)),
                    restore_presets=bool(body.get("presets", True)),
                    restore_scenes=bool(body.get("scenes", True)),
                ))
            if path == "/api/vault/rig-restore/cancel":
                return self._send_json(DEVICE.cancel_rig_restore())
            if path == "/api/gdrive/config":
                return self._send_json(GDRIVE.save_config(str(body.get("clientId") or ""), str(body.get("clientSecret") or "")))
            if path == "/api/gdrive/auth":
                return self._send_json(GDRIVE.start_auth(port=PORT))
            if path == "/api/gdrive/open-login":
                import webbrowser
                if GDRIVE.has_desktop_oauth():
                    auth_info = GDRIVE.start_auth(port=PORT)
                    url = auth_info["authUrl"]
                    mode = "desktop_oauth"
                else:
                    url = f"http://localhost:{PORT}/api/gdrive/login"
                    mode = "firebase"
                try:
                    webbrowser.open(url, new=2)
                except Exception:
                    pass
                return self._send_json({"ok": True, "loginUrl": url, "mode": mode})
            if path == "/api/gdrive/session":
                return self._send_json(GDRIVE.set_session_token(
                    access_token=str(body.get("accessToken") or ""),
                    email=str(body.get("email") or ""),
                    name=str(body.get("name") or ""),
                    picture=str(body.get("picture") or ""),
                    expires_in=int(body.get("expiresIn") or 3500),
                ))
            if path == "/api/gdrive/push":
                return self._send_json(GDRIVE.push_rig(DEVICE))
            if path == "/api/gdrive/push-start":
                return self._send_json(GDRIVE.start_push_rig(DEVICE))
            if path == "/api/gdrive/backup-all":
                return self._send_json(GDRIVE.start_backup_all(DEVICE))
            if path == "/api/gdrive/smart-sync":
                return self._send_json(GDRIVE.start_smart_sync(DEVICE))
            if path == "/api/gdrive/pull":
                return self._send_json(GDRIVE.pull_rig(DEVICE, file_id=body.get("fileId")))
            if path == "/api/gdrive/pull-start":
                return self._send_json(GDRIVE.start_pull_rig(DEVICE, file_id=body.get("fileId")))
            if path == "/api/gdrive/delete":
                return self._send_json(GDRIVE.delete_backup(str(body.get("fileId") or "")))
            if path == "/api/gdrive/disconnect":
                return self._send_json(GDRIVE.disconnect())
            if path == "/api/share/bundle":
                import io
                import zipfile

                kind = str(body.get("kind") or "presets").strip().lower()
                if kind == "irs":
                    ir_dir = T3K.status().get("irLibraryDir") or os.path.join(os.path.dirname(T3K.status()["libraryDir"]), "ir-library")
                    files = [str(f) for f in (body.get("files") or []) if f]
                    if not files:
                        raise ValueError("Seleccioná al menos un archivo IR (.wav) para compartir.")
                    picked = []
                    for fn in files:
                        fp = self._safe_join(ir_dir, fn)
                        if fp and os.path.isfile(fp) and fn.lower().endswith((".wav", ".ir")):
                            with open(fp, "rb") as f:
                                picked.append((os.path.basename(fp), f.read()))
                    if not picked:
                        raise FileNotFoundError("No se encontraron los archivos IR seleccionados.")
                    if len(picked) == 1:
                        fname, raw = picked[0]
                        mime = "audio/wav" if fname.lower().endswith(".wav") else "application/octet-stream"
                    else:
                        buf = io.BytesIO()
                        with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
                            for fn, raw in picked:
                                zf.writestr(fn, raw)
                        fname, mime, raw = f"GP200_IRs_{len(picked)}.zip", "application/zip", buf.getvalue()
                    return self._send_json({"ok": True, "filename": fname, "mime": mime, "count": len(picked), "base64": base64.b64encode(raw).decode("ascii")})

                if kind == "offline_presets":
                    from gp200.paths import OFFLINE_PRESETS_DIR, SAVED_PRESETS_DIR

                    files = [str(f) for f in (body.get("files") or []) if f]
                    if not files:
                        raise ValueError("Seleccioná al menos un preset guardado para compartir.")
                    picked = []
                    for fn in files:
                        fp = self._safe_join(SAVED_PRESETS_DIR, fn)
                        if not (fp and os.path.isfile(fp)):
                            fp = self._safe_join(OFFLINE_PRESETS_DIR, fn)
                        if fp and os.path.isfile(fp) and fn.lower().endswith((".prst", ".json")):
                            with open(fp, "rb") as f:
                                picked.append((os.path.basename(fp), f.read()))
                    if not picked:
                        raise FileNotFoundError("No se encontraron los presets offline seleccionados.")
                    if len(picked) == 1:
                        fname, raw = picked[0]
                        mime = "application/octet-stream" if fname.lower().endswith(".prst") else "application/json"
                    else:
                        buf = io.BytesIO()
                        with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
                            for fn, raw in picked:
                                zf.writestr(fn, raw)
                        fname, mime, raw = f"GP200_Offline_{len(picked)}_Presets.zip", "application/zip", buf.getvalue()
                    return self._send_json({"ok": True, "filename": fname, "mime": mime, "count": len(picked), "base64": base64.b64encode(raw).decode("ascii")})

                if kind in ("nam", "nams", "captures"):
                    nam_dir = T3K.status()["libraryDir"]
                    req_slots = [int(s) for s in (body.get("slots") or [])]
                    nam_files = [str(f) for f in (body.get("files") or []) if f]
                    st_files = [str(f) for f in (body.get("snaptoneFiles") or []) if f]
                    picked: list[tuple[str, bytes]] = []
                    if req_slots:
                        fn_dev, mime_dev, raw_dev, cnt_dev = DEVICE.export_share_bundle("nams", slots=req_slots)
                        if not nam_files and not st_files:
                            return self._send_json({"ok": True, "filename": fn_dev, "mime": mime_dev, "count": cnt_dev, "base64": base64.b64encode(raw_dev).decode("ascii")})
                        if cnt_dev == 1:
                            picked.append((fn_dev, raw_dev))
                        else:
                            with zipfile.ZipFile(io.BytesIO(raw_dev), "r") as zprev:
                                for zn in zprev.namelist():
                                    picked.append((zn, zprev.read(zn)))
                    for fn in nam_files:
                        fp = self._safe_join(nam_dir, fn)
                        if fp and os.path.isfile(fp) and fn.lower().endswith((".nam", ".json", ".bin")):
                            with open(fp, "rb") as f:
                                picked.append((os.path.basename(fp), f.read()))
                    for fn in st_files:
                        fp = self._safe_join(SNAPTONE_LIB_DIR, fn)
                        if fp and os.path.isfile(fp) and fn.lower().endswith((".clo", ".snt", ".snaptone")):
                            with open(fp, "rb") as f:
                                picked.append((os.path.basename(fp), f.read()))
                    if not picked:
                        raise ValueError("Seleccioná al menos una captura (NAM o SnapTone) para compartir.")
                    if len(picked) == 1:
                        fname, raw = picked[0]
                        mime = "application/json" if fname.lower().endswith((".nam", ".json")) else "application/octet-stream"
                    else:
                        buf = io.BytesIO()
                        with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
                            for fn, raw in picked:
                                zf.writestr(fn, raw)
                        fname, mime, raw = f"GP200_Capturas_{len(picked)}.zip", "application/zip", buf.getvalue()
                    return self._send_json({"ok": True, "filename": fname, "mime": mime, "count": len(picked), "base64": base64.b64encode(raw).decode("ascii")})

                req_slots = [int(s) for s in (body.get("slots") or [])]
                req_banks = [int(b) for b in (body.get("banks") or [])]
                inc_sc = bool(body.get("includeScenes", True))
                fname, mime, raw, cnt = DEVICE.export_share_bundle(kind, slots=req_slots, banks=req_banks, include_scenes=inc_sc)
                return self._send_json({"ok": True, "filename": fname, "mime": mime, "count": cnt, "base64": base64.b64encode(raw).decode("ascii")})
            if path == "/api/bank/level":
                return self._send_json(
                    DEVICE.set_bank_level(
                        int(body["slot"]),
                        int(body["volume"]),
                        save=bool(body.get("save", False)),
                    )
                )
            if path == "/api/preset/import-pack":
                import io
                import zipfile

                raw_zip = base64.b64decode(body["contentBase64"])
                if len(raw_zip) > 12 * 1024 * 1024:
                    raise ValueError("Pack demasiado grande (máx 12 MB).")
                prst_saved = None
                scene_saved = None
                prst_bytes = None
                scene_bytes = None
                with zipfile.ZipFile(io.BytesIO(raw_zip), "r") as zf:
                    for info in zf.infolist():
                        if info.is_dir() or info.file_size > 6 * 1024 * 1024:
                            continue
                        base_n = os.path.basename(info.filename.replace("\\", "/")).strip()
                        if not base_n or base_n.startswith("."):
                            continue
                        low = base_n.lower()
                        if low.endswith(".prst") and prst_bytes is None:
                            prst_bytes = zf.read(info.filename)
                            rec = SAVED_PRESETS.record_saved_preset(base_n, prst_bytes, origin="offline")
                            prst_saved = rec["filename"]
                        elif low.endswith(".gpscene") and scene_bytes is None:
                            scene_bytes = zf.read(info.filename)
                            os.makedirs(SCENES_DIR, exist_ok=True)
                            dest_s = self._safe_join(SCENES_DIR, base_n)
                            if dest_s:
                                with open(dest_s, "wb") as sf:
                                    sf.write(scene_bytes)
                                scene_saved = base_n
                if not prst_saved and not scene_saved:
                    raise ValueError("El archivo ZIP no contiene ningún .prst ni .gpscene válido.")
                out_res = {"ok": True, "presetFile": prst_saved, "sceneFile": scene_saved}
                if prst_saved and bool(body.get("openNow", False)):
                    try:
                        out_res["state"] = DEVICE.open_saved_preset(prst_saved)
                    except Exception:
                        pass
                return self._send_json(out_res)
            if path == "/api/scenes/library/save":
                raw = base64.b64decode(body["contentBase64"])
                safe_sc = os.path.basename(str(body.get("filename") or "scenes.gpscene")).strip()
                if not safe_sc.lower().endswith(".gpscene"):
                    safe_sc += ".gpscene"
                os.makedirs(SCENES_DIR, exist_ok=True)
                dest = self._safe_join(SCENES_DIR, safe_sc)
                if not dest:
                    raise ValueError("Nombre de archivo .gpscene inválido.")
                with open(dest, "wb") as f:
                    f.write(raw)
                return self._send_json({"ok": True, "filename": safe_sc, "dir": SCENES_DIR, "size": len(raw)})
            if path == "/api/nam/library/upload-to-device":
                raw = T3K.read_local_nam_bytes(str(body["filename"]))
                res = DEVICE.upload_nam(int(body["slot"]), str(body["name"]), raw)
                return self._send_json(res)
            if path == "/api/ir/library/upload-to-device":
                fname = str(body["filename"])
                fp_ir = self._safe_join(IR_LIB_DIR, fname)
                if fp_ir and os.path.isfile(fp_ir):
                    with open(fp_ir, "rb") as f:
                        raw = f.read()
                else:
                    fp_nam = self._safe_join(NAM_LIB_DIR, fname)
                    if fp_nam and os.path.isfile(fp_nam):
                        with open(fp_nam, "rb") as f:
                            raw = f.read()
                    else:
                        raise FileNotFoundError(f"Archivo IR no encontrado: {os.path.basename(fname)}")
                res = DEVICE.upload_user_ir(int(body["slot"]), str(body["name"]), raw, os.path.basename(fname))
                return self._send_json(res)
            if path == "/api/tone3000/key":
                return self._send_json(T3K.set_publishable_key(str(body.get("key", ""))))
            if path == "/api/tone3000/disconnect":
                return self._send_json(T3K.disconnect())
            if path == "/api/tone3000/oauth-start":
                return self._send_json(T3K.start_oauth(prompt=body.get("prompt"), gear=body.get("gear")))
            if path == "/api/tone3000/download":
                return self._send_json(
                    T3K.download_model_to_library(
                        str(body["modelUrl"]),
                        str(body.get("filename", "model.nam")),
                        str(body.get("toneTitle", "")),
                    )
                )
            if path == "/api/backup/presets":
                start = int(body.get("start", 0))
                count = int(body.get("count", 256))
                return self._send_json(DEVICE.backup_presets(start, count))
            if path == "/api/backup/presets-scenes/start":
                start = int(body.get("start", 0))
                count = int(body.get("count", 256))
                include_scenes = bool(body.get("includeScenes", True))
                return self._send_json(DEVICE.start_presets_scenes_backup(start, count, include_scenes))
            if path == "/api/backup/presets-scenes/cancel":
                return self._send_json(DEVICE.cancel_presets_scenes_backup())
            if path == "/api/offline/enter":
                return self._send_json(
                    DEVICE.enter_offline(
                        mode=str(body.get("mode", "new")),
                        filename=body.get("filename"),
                        name=body.get("name"),
                    )
                )
            if path == "/api/offline/exit":
                return self._send_json(DEVICE.exit_offline())
            if path == "/api/offline/save":
                return self._send_json(
                    DEVICE.save_offline(filename=body.get("filename"), name=body.get("name"))
                )
            if path == "/api/offline/delete":
                return self._send_json(DEVICE.delete_offline_preset(str(body.get("filename") or "")))
            if path == "/api/offline/import":
                raw = base64.b64decode(body["contentBase64"])
                fname = str(body.get("filename", "import.prst"))
                if fname.lower().endswith(".json") or raw.lstrip().startswith((b"{", b"[")):
                    parsed_obj = json.loads(raw.decode("utf-8"))
                    if isinstance(parsed_obj, list):
                        presets_list = parsed_obj
                    elif isinstance(parsed_obj, dict) and isinstance(parsed_obj.get("presets"), list):
                        presets_list = parsed_obj["presets"]
                    elif isinstance(parsed_obj, dict):
                        presets_list = [parsed_obj]
                    else:
                        raise ValueError("Archivo JSON de presets inválido.")
                    res = DEVICE.save_mobile_offline_presets(presets_list)
                    first_fn = res["saved"][0]["filename"] if res["saved"] else None
                    st_payload = DEVICE.enter_offline(mode="open", filename=first_fn) if (first_fn and bool(body.get("openNow", True))) else None
                    return self._send_json({
                        "ok": True,
                        "filename": first_fn or fname,
                        "name": f"{res['count']} preset(s) importado(s)" if res["count"] != 1 else res["saved"][0]["name"],
                        "count": res["count"],
                        "state": st_payload,
                        "list": res["list"],
                    })
                return self._send_json(
                    DEVICE.import_offline_prst(
                        filename=fname,
                        raw_bytes=raw,
                        open_now=bool(body.get("openNow", True)),
                    )
                )
            if path == "/api/cloud/import":
                from gp200 import preset_cloud

                url = str(body.get("url") or "").strip()
                name = str(body.get("name") or "cloud_preset.prst").strip()
                fname, raw = preset_cloud.download_preset_bytes(url, suggested_name=name)
                meta = {
                    "source": body.get("source") or "",
                    "sourceLabel": body.get("sourceLabel") or "",
                    "artist": body.get("artist") or "",
                    "title": body.get("title") or name,
                    "description": body.get("description") or "",
                    "pageUrl": body.get("pageUrl") or "",
                    "downloadUrl": url,
                }
                return self._send_json(
                    DEVICE.import_cloud_prst(
                        filename=fname,
                        raw_bytes=raw,
                        meta=meta,
                        open_now=bool(body.get("openNow", True)),
                    )
                )
            if path == "/api/cloud/downloads/open":
                return self._send_json(DEVICE.open_cloud_preset(str(body.get("filename") or "")))
            if path == "/api/cloud/downloads/push":
                slot = body.get("saveSlot")
                return self._send_json(
                    DEVICE.push_cloud_to_device(
                        filename=str(body.get("filename") or ""),
                        save_slot=int(slot) if slot is not None and slot != "" else None,
                    )
                )
            if path == "/api/cloud/downloads/delete":
                return self._send_json(DEVICE.delete_cloud_preset(str(body.get("filename") or "")))
            if path == "/api/saved-presets/open":
                return self._send_json(DEVICE.open_saved_preset(str(body.get("filename") or "")))
            if path == "/api/saved-presets/push":
                slot = body.get("saveSlot")
                st = DEVICE.push_saved_preset(
                    filename=str(body.get("filename") or ""),
                    save_slot=int(slot) if slot is not None and str(slot).strip() != "" else None,
                )
                return self._send_json({"ok": True, "state": st, "saved": SAVED_PRESETS.list_saved_presets(DEVICE)})
            if path == "/api/saved-presets/delete":
                fn = str(body.get("filename") or "")
                ok = SAVED_PRESETS.delete_saved_preset(fn)
                return self._send_json({"ok": ok, "deleted": fn, "saved": SAVED_PRESETS.list_saved_presets(DEVICE)})
            if path == "/api/saved-presets/tags":
                tags = body.get("tags") if isinstance(body.get("tags"), list) else []
                fn = body.get("filename")
                slot = body.get("slot")
                res = SAVED_PRESETS.set_tags(
                    tags=tags,
                    filename=str(fn) if fn else None,
                    slot=int(slot) if slot is not None and str(slot).strip() != "" else None,
                )
                return self._send_json(res)
            if path == "/api/backups/import-preset":
                slot = body.get("saveSlot")
                return self._send_json(
                    DEVICE.import_backup_preset(
                        backup_id=str(body.get("backupId") or ""),
                        prst_file=str(body.get("prstFile") or ""),
                        mode=str(body.get("mode") or "push"),
                        save_slot=int(slot) if slot is not None and slot != "" else None,
                        restore_scenes=bool(body.get("restoreScenes", True)),
                    )
                )
            if path == "/api/backups/upload-zip":
                raw = base64.b64decode(body["contentBase64"])
                fname = str(body.get("filename") or "backup.zip")
                return self._send_json(DEVICE.save_uploaded_backup_zip(fname, raw))
            if path == "/api/backups/restore/start":
                bank_raw = body.get("bank")
                return self._send_json(
                    DEVICE.start_backup_restore_all(
                        backup_id=str(body.get("backupId") or ""),
                        restore_scenes=bool(body.get("restoreScenes", True)),
                        bank_only=int(bank_raw) if bank_raw is not None and str(bank_raw).strip() != "" else None,
                    )
                )
            if path == "/api/backups/restore/cancel":
                return self._send_json(DEVICE.cancel_backup_restore())
            if path == "/api/offline/sync-mobile":
                presets_list = body.get("presets")
                if not isinstance(presets_list, list):
                    single = body.get("preset")
                    presets_list = [single] if isinstance(single, dict) else []
                res = DEVICE.save_mobile_offline_presets(presets_list)
                if body.get("pushFirst") and res["saved"] and DEVICE.connected:
                    DEVICE.push_offline_to_device(filename=res["saved"][0]["filename"])
                    res["pushed"] = True
                return self._send_json(res)
            if path == "/api/offline/push":
                slot = body.get("saveSlot")
                return self._send_json(
                    DEVICE.push_offline_to_device(
                        filename=body.get("filename"),
                        save_slot=int(slot) if slot is not None and slot != "" else None,
                    )
                )
            if path == "/api/songbook":
                sb_dir = GP200_ROOT
                os.makedirs(sb_dir, exist_ok=True)
                sb_file = os.path.join(sb_dir, "songbook.json")
                songs = body.get("songs")
                setlists = body.get("setlists", [])
                if not isinstance(songs, list):
                    raise ValueError("Formato inválido: se esperaba una lista 'songs'.")
                if not isinstance(setlists, list):
                    setlists = []
                with _SONGBOOK_LOCK:
                    tmp = sb_file + ".tmp"
                    with open(tmp, "w", encoding="utf-8") as f:
                        json.dump({"app": "gp200-mod-studio", "songs": songs, "setlists": setlists}, f, ensure_ascii=False, indent=2)
                    atomic_replace(tmp, sb_file)
                return self._send_json({"ok": True, "count": len(songs), "setlists": len(setlists), "path": sb_file})
            if path == "/api/riffs/save":
                import time as _time
                riffs_dir = os.path.join(GP200_ROOT, "riffs")
                os.makedirs(riffs_dir, exist_ok=True)
                idx_file = os.path.join(riffs_dir, "riffs.json")
                b64 = str(body.get("contentBase64", "")).strip()
                if not b64:
                    raise ValueError("Audio vacío.")
                if "," in b64 and b64.startswith("data:"):
                    b64 = b64.split(",", 1)[1]
                raw = base64.b64decode(b64)
                if len(raw) > 25 * 1024 * 1024:
                    raise ValueError("El riff excede el límite de 25 MB.")
                mime = str(body.get("mime", "audio/webm")).split(";")[0].strip().lower()
                ext = "ogg" if "ogg" in mime else ("wav" if "wav" in mime else ("mp4" if "mp4" in mime or "m4a" in mime else "webm"))
                rid = f"riff_{int(_time.time() * 1000)}"
                fn = f"{rid}.{ext}"
                fp = os.path.join(riffs_dir, fn)
                item = {
                    "id": rid,
                    "title": str(body.get("title") or "Riff sin título")[:80],
                    "songId": str(body.get("songId") or ""),
                    "songTitle": str(body.get("songTitle") or "")[:80],
                    "presetSlot": body.get("presetSlot", None),
                    "presetName": str(body.get("presetName") or "")[:60],
                    "durationSec": float(body.get("durationSec") or 0),
                    "mime": mime,
                    "filename": fn,
                    "sizeBytes": len(raw),
                    "createdAt": int(_time.time() * 1000),
                }
                with _RIFFS_LOCK:
                    with open(fp, "wb") as af:
                        af.write(raw)
                    items = []
                    if os.path.isfile(idx_file):
                        try:
                            with open(idx_file, "r", encoding="utf-8") as rf:
                                items = json.load(rf)
                            if not isinstance(items, list):
                                items = []
                        except Exception:
                            items = []
                    items.insert(0, item)
                    tmp = idx_file + ".tmp"
                    with open(tmp, "w", encoding="utf-8") as wf:
                        json.dump(items, wf, ensure_ascii=False, indent=2)
                    atomic_replace(tmp, idx_file)
                return self._send_json({"ok": True, "riff": item})
            if path == "/api/riffs/delete":
                riffs_dir = os.path.join(GP200_ROOT, "riffs")
                idx_file = os.path.join(riffs_dir, "riffs.json")
                rid = str(body.get("id", "")).strip()
                if not rid:
                    raise ValueError("Falta id del riff.")
                with _RIFFS_LOCK:
                    items = []
                    if os.path.isfile(idx_file):
                        with open(idx_file, "r", encoding="utf-8") as rf:
                            items = json.load(rf)
                    kept = []
                    for it in items:
                        if it.get("id") == rid:
                            fn = os.path.basename(str(it.get("filename", "")))
                            if fn:
                                fp = os.path.join(riffs_dir, fn)
                                if os.path.isfile(fp):
                                    os.remove(fp)
                        else:
                            kept.append(it)
                    tmp = idx_file + ".tmp"
                    with open(tmp, "w", encoding="utf-8") as wf:
                        json.dump(kept, wf, ensure_ascii=False, indent=2)
                    atomic_replace(tmp, idx_file)
                return self._send_json({"ok": True, "count": len(kept)})
            if path == "/api/songbook/import-url":
                import html as html_mod
                import re as re_mod
                import urllib.request

                url = validate_public_http_url(str(body.get("url", "")))
                CERTIFIED_DOMAINS = (
                    "cifraclub.com", "cifraclub.com.br", "lacuerda.net", "acordes.lacuerda.net",
                    "tabs.ultimate-guitar.com", "ultimate-guitar.com", "worshiptogether.com",
                    "praisecharts.com", "multitracks.com", "e-chords.com", "acordesweb.com", "cifras.com.br",
                )
                host_dom = (urlparse(url).hostname or "").lower().removeprefix("www.")
                certified = any(host_dom == d or host_dom.endswith("." + d) for d in CERTIFIED_DOMAINS)
                only_certified = bool(body.get("onlyCertified", False))
                if only_certified and not certified:
                    raise ValueError(f"Fuente no certificada ({host_dom}). Usá CifraClub, LaCuerda, Ultimate Guitar o WorshipTogether.")
                req = urllib.request.Request(
                    url,
                    headers={
                        "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36",
                        "Accept-Language": "es-AR,es;q=0.9,pt;q=0.8,en;q=0.7",
                    },
                )
                try:
                    raw_html = safe_urlopen(req, timeout=12, max_bytes=2_500_000).decode("utf-8", errors="replace")
                except Exception as exc:
                    raise ValueError(f"No se pudo leer esa página directamente ({exc}). Copiá la letra/acordes y pegala abajo.")
                if re_mod.search(r"cf-turnstile|g-recaptcha|captcha|Just a moment", raw_html, re_mod.I):
                    raise ValueError("Ese sitio pide verificación humana en el navegador. Abrilo en tu navegador, copiá la cifra y pegala acá.")
                # Extract optional star rating from JSON-LD / meta
                rating = None
                rat_m = re_mod.search(r'"ratingValue"\s*:\s*"?([0-9]+(?:\.[0-9]+)?)"?', raw_html)
                if rat_m:
                    try:
                        rating = float(rat_m.group(1))
                    except ValueError:
                        rating = None
                # Extract title & artist
                title_m = re_mod.search(r"<h1[^>]*>(.*?)</h1>", raw_html, re_mod.S | re_mod.I)
                artist_m = re_mod.search(r"<h2[^>]*class=[\"'][^\"']*t3[^\"']*[\"'][^>]*>(.*?)</h2>", raw_html, re_mod.S | re_mod.I)
                if not artist_m:
                    artist_m = re_mod.search(r"<h2[^>]*>(.*?)</h2>", raw_html, re_mod.S | re_mod.I)
                def _clean_tag(s: str) -> str:
                    return html_mod.unescape(re_mod.sub(r"<[^>]+>", "", s or "")).strip()
                title = _clean_tag(title_m.group(1)) if title_m else ""
                artist = _clean_tag(artist_m.group(1)) if artist_m else ""
                if not title:
                    t_m = re_mod.search(r"<title[^>]*>(.*?)</title>", raw_html, re_mod.S | re_mod.I)
                    if t_m:
                        title = _clean_tag(t_m.group(1)).split(" - ")[0].strip()
                # Extract largest <pre> block (CifraClub / LaCuerda / tab sites)
                pres = re_mod.findall(r"<pre[^>]*>(.*?)</pre>", raw_html, re_mod.S | re_mod.I)
                if not pres:
                    raise ValueError("No se encontró un bloque de acordes legible en esa URL. Copiá el texto de la página y pegalo directo.")
                best_pre = max(pres, key=len)
                best_pre = re_mod.sub(r"<br\s*/?>", "\n", best_pre, flags=re_mod.I)
                best_pre = re_mod.sub(r"<[^>]+>", "", best_pre)
                raw_body = html_mod.unescape(best_pre).replace("\r\n", "\n").replace("\r", "\n")
                # Clean tabs & ad/footer junk while preserving exact column alignment
                junk_re = re_mod.compile(r"^(?:descargar|imprimir|compartir|cifra club|la cuerda|enviad[oa] por|transcripci[oó]n|www\.|https?://)", re_mod.I)
                cleaned_lines = [ln.replace("\t", "    ").rstrip() for ln in raw_body.split("\n") if not junk_re.match(ln.strip())]
                body_txt = re_mod.sub(r"\n{3,}", "\n\n", "\n".join(cleaned_lines)).strip("\n")
                chord_hits = len(re_mod.findall(r"(?:^|[\s|(\[])([A-G][#b]?(?:m|maj|min|dim|aug|sus|add)?[0-9]?(?:/[A-G][#b]?)?)(?=$|[\s|)\]])", body_txt))
                has_sec = bool(re_mod.search(r"^\[[^\]]+\]", body_txt, re_mod.M))
                quality_score = min(100, (35 if certified else 15) + (35 if chord_hits >= 4 else 15) + (15 if has_sec else 5) + (15 if (rating is None or rating >= 4.0) else 0))
                key_m = re_mod.search(r"cifra_tom[^>]*>.*?<a[^>]*>([^<]+)</a>", raw_html, re_mod.S | re_mod.I)
                key_txt = _clean_tag(key_m.group(1)) if key_m else ""
                return self._send_json({
                    "ok": True, "title": title, "artist": artist, "key": key_txt, "body": body_txt,
                    "certified": certified, "domain": host_dom, "rating": rating, "qualityScore": quality_score,
                })
            if path == "/api/firmware/download-patcher":
                return self._send_json(fw.download_patcher(str(body["filename"])))
            if path == "/api/firmware/upload-bin":
                raw = base64.b64decode(body["contentBase64"])
                res = fw.save_uploaded_bin(str(body["category"]), str(body["filename"]), raw)
                return self._send_json(res)
            if path == "/api/firmware/flasher/probe":
                if not self._is_local():
                    return self._send_json({"error": "El actualizador de firmware solo se puede usar desde la PC local."}, 403)
                return self._send_json(FLASHER.probe_bootloader())
            if path == "/api/firmware/flasher/inspect":
                if not self._is_local():
                    return self._send_json({"error": "El actualizador de firmware solo se puede usar desde la PC local."}, 403)
                if body.get("contentBase64"):
                    raw = base64.b64decode(body["contentBase64"])
                    fname = str(body.get("filename") or "firmware.bin")
                else:
                    cat = str(body.get("category") or "mod")
                    fname = os.path.basename(str(body.get("filename") or ""))
                    base_d = fw.STOCK_DIR if cat == "stock" else fw.MOD_DIR
                    fp = os.path.join(base_d, fname)
                    if not fname or not os.path.isfile(fp):
                        return self._send_json({"error": "Archivo .bin no encontrado en la biblioteca local."}, 404)
                    with open(fp, "rb") as f:
                        raw = f.read()
                img = fw_flasher.inspect_frmw_image(raw, fname)
                return self._send_json(img.summary())
            if path == "/api/firmware/flasher/start":
                if not self._is_local():
                    return self._send_json({"error": "El actualizador de firmware solo se puede usar desde la PC local."}, 403)
                if body.get("contentBase64"):
                    raw = base64.b64decode(body["contentBase64"])
                    fname = str(body.get("filename") or "firmware.bin")
                else:
                    cat = str(body.get("category") or "mod")
                    fname = os.path.basename(str(body.get("filename") or ""))
                    base_d = fw.STOCK_DIR if cat == "stock" else fw.MOD_DIR
                    fp = os.path.join(base_d, fname)
                    if not fname or not os.path.isfile(fp):
                        return self._send_json({"error": "Archivo .bin no encontrado en la biblioteca local."}, 404)
                    with open(fp, "rb") as f:
                        raw = f.read()
                return self._send_json(FLASHER.start_flash(raw, fname))
            if path == "/api/firmware/flasher/cancel":
                if not self._is_local():
                    return self._send_json({"error": "Solo desde la PC local."}, 403)
                return self._send_json(FLASHER.cancel())
            if path == "/api/firmware/flasher/auto-update":
                if not self._is_local():
                    return self._send_json({"error": "El actualizador de firmware solo se puede usar desde la PC local."}, 403)
                return self._send_json(
                    FLASHER.start_auto_update(
                        target=str(body.get("target") or "mod"),
                        preserve_nams=bool(body.get("preserveNams", True)),
                    )
                )
            if path == "/api/firmware/gpforge/import":
                if not self._is_local():
                    return self._send_json({"error": "Solo desde la PC local."}, 403)
                raw_b64 = body.get("contentBase64")
                if not raw_b64:
                    return self._send_json({"error": "Falta el contenido del archivo .bin."}, 400)
                raw = base64.b64decode(raw_b64)
                fname = os.path.basename(str(body.get("filename") or "GP200_GPForge.bin"))
                if not fname.lower().endswith(".bin"):
                    fname += ".bin"
                img = fw_flasher.inspect_frmw_image(raw, fname)
                if "GP Forge" not in img.detected_label:
                    return self._send_json(
                        {"error": f"El archivo «{fname}» es un FRMW válido ({img.detected_label}), pero no parece ser una imagen de GP Forge. Usá la tarjeta «Imagen .bin Personalizada» para otros firmwares."},
                        400,
                    )
                saved = fw.save_uploaded_bin("mod", fname, raw)
                return self._send_json({
                    "ok": True,
                    "saved": saved,
                    "summary": img.summary(),
                    "catalog": fw.get_online_catalog(),
                })
            if path == "/api/gpsnap/settings":
                from gp200 import gpsnap as gpsnap_mod

                tap = str(body.get("tapTempo") or "preset").strip().lower()
                with DEVICE.midi.lock:
                    res = gpsnap_mod.write_settings(DEVICE.midi, tap)
                    DEVICE.gpsnap_settings = res
                return self._send_json({"ok": True, "gpsnapSettings": res})
            if path == "/api/gpsnap/scene":
                return self._send_json(
                    DEVICE.update_gpsnap_scene(
                        scene_index=int(body.get("sceneIndex", 0)),
                        name=body.get("name"),
                        ctrl=body.get("ctrl"),
                        delete=bool(body.get("delete", False)),
                    )
                )
            if path == "/api/mod-profiles/apply":
                name = str(body.get("name") or "").strip()
                prof = body.get("profile")
                DEVICE.catalog.apply_mod_profile(name, prof if isinstance(prof, dict) else None)
                return self._send_json({"ok": True, "activeProfile": DEVICE.catalog.active_mod_profile, "overrides": len(DEVICE.catalog.mod_overrides)})
            if path == "/api/firmware/custom/build":
                res = fw_custom.build_custom_firmware(
                    name=str(body.get("name") or "GP200_Custom"),
                    theme=str(body.get("theme") or "glyph"),
                    tint_hex=str(body.get("tint") or "#d71921"),
                    save_color=int(body.get("saveColor") or 2),
                    tnt_mods=list(body.get("tntMods") or []),
                    block_style=str(body.get("blockStyle") or "stock"),
                )
                return self._send_json(res)
            return self._send_json({"error": f"Ruta desconocida: {path}"}, 404)
        except FileNotFoundError as e:
            msg = str(e)
            is_usb = ("GP-200" in msg and "USB" in msg) or "/dev/snd/midi" in msg
            return self._send_json({"error": msg, "disconnected": is_usb}, 503 if is_usb else 404)
        except OverflowError as e:
            return self._send_json({"error": str(e)}, 413)
        except (KeyError, TypeError, ValueError, RuntimeError, json.JSONDecodeError) as e:
            return self._send_json({"error": str(e)}, 400)
        except Exception as e:
            traceback.print_exc()
            return self._send_json({"error": str(e)}, 500)


class QuietThreadingHTTPServer(ThreadingHTTPServer):
    def server_bind(self):
        # Skip socket.getfqdn() reverse-DNS lookup in HTTPServer.server_bind() which hangs 30-60s on macOS!
        if os.name == "nt":
            # On Windows, SO_REUSEADDR allows dual-binding the same port; SO_EXCLUSIVEADDRUSE prevents hijacking.
            if hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
                self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        else:
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.socket.bind(self.server_address)
        self.server_address = self.socket.getsockname()
        self.server_name = str(self.server_address[0] or "127.0.0.1")
        self.server_port = int(self.server_address[1])

    def handle_error(self, request, client_address):
        import sys
        exc = sys.exc_info()[1]
        if isinstance(exc, (BrokenPipeError, ConnectionResetError, ConnectionAbortedError)):
            return
        super().handle_error(request, client_address)


def main():
    if sys.platform == "win32":
        for _s in (sys.stdout, sys.stderr):
            try:
                if _s is not None and hasattr(_s, "reconfigure"):
                    _s.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass
    fw.ensure_dirs()
    BT_BRIDGE.start()
    server = QuietThreadingHTTPServer((HOST, PORT), Handler)
    print(f"Live Studio corriendo en http://{HOST}:{PORT} (local: http://127.0.0.1:{PORT})")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        DEVICE.midi.close()
        server.server_close()


if __name__ == "__main__":
    main()
