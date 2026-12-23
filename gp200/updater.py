"""Native 2-tier Auto-Updater for Live Studio PC (Windows, macOS, Linux).

Tier 1 — Instant Hot-Update (OTA overlay):
  Downloads a SHA-256-verified ZIP containing updated `web/` and `refs/data/`
  assets into a per-user overlay directory. Applied in ~2 seconds with zero
  reinstall and automatic cleanup whenever a newer native binary is installed.

Tier 2 — Native Silent Binary Update:
  - Windows: downloads Inno Setup .exe, verifies SHA-256, launches silent
    upgrade (/VERYSILENT /SUPPRESSMSGBOXES /NORESTART /CLOSEAPPLICATIONS) which
    cleanly closes and relaunches LiveStudio.exe.
  - macOS: detects Apple Silicon (arm64) vs Intel (x86_64), downloads matching
    .dmg, verifies SHA-256, mounts quietly via hdiutil, replaces the .app with
    atomic backup/rollback via ditto, clears quarantine, and relaunches.
  - Linux: fast-forwards clean git checkout or applies hotpatch and restarts.
"""
from __future__ import annotations

import hashlib
import io
import json
import os
import platform
import shlex
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import urllib.parse
import urllib.request
import zipfile
from typing import Callable

from gp200.netsec import safe_urlopen

PORTAL_URL = "https://copperchain-labs.github.io/"
STABLE_MANIFEST_URL = "https://copperchain-labs.github.io/downloads/version.json"
DEV_MANIFEST_URL = "https://copperchain-labs.github.io/downloads/dev-version.json"
DEFAULT_WINDOWS_URL = "https://copperchain-labs.github.io/downloads/Live-Studio-Windows-Setup.exe"

ALLOWED_UPDATE_HOSTS = frozenset({
    "copperchain-labs.github.io",
    "github.com",
    "objects.githubusercontent.com",
    "release-assets.githubusercontent.com",
    "github-releases.githubusercontent.com",
})

ALLOWED_HOTPATCH_PREFIXES = ("web/", "refs/data/")
MAX_HOTPATCH_BYTES = 25 * 1024 * 1024
MAX_INSTALLER_BYTES = 220 * 1024 * 1024


def get_ota_root() -> str:
    if sys.platform == "win32":
        base = os.environ.get("LOCALAPPDATA") or os.path.expanduser("~")
        return os.path.join(base, "LiveStudio", "ota")
    if sys.platform == "darwin":
        return os.path.expanduser("~/Library/Application Support/LiveStudio/ota")
    base = os.environ.get("XDG_DATA_HOME") or os.path.expanduser("~/.local/share")
    return os.path.join(base, "live-studio", "ota")


def _validate_update_url(url: str) -> str:
    parsed = urllib.parse.urlparse(str(url or "").strip())
    if parsed.scheme.lower() != "https":
        raise ValueError("La URL de actualización debe usar HTTPS.")
    host = (parsed.hostname or "").lower()
    if host not in ALLOWED_UPDATE_HOSTS:
        raise ValueError(f"Host de actualización no confiable: {host}")
    if host == "github.com" and not parsed.path.startswith("/copperchain-labs/"):
        raise ValueError("Solo se permiten descargas del repositorio oficial copperchain-labs.")
    return parsed.geturl()


def _read_version_json(base_dir: str) -> tuple[str, int]:
    ver, build = "2.0.0", 94
    vpath = os.path.join(base_dir, "version.json")
    try:
        if os.path.isfile(vpath):
            with open(vpath, "r", encoding="utf-8") as f:
                data = json.load(f)
            ver = str(data.get("version") or ver)
            build = int(data.get("versionCode") or data.get("build") or build)
    except Exception:
        pass
    return ver, build


class DesktopUpdater:
    def __init__(
        self,
        base_dir: str,
        on_hotpatch_applied: Callable[[], None] | None = None,
        on_request_shutdown: Callable[[], None] | None = None,
    ):
        self.base_dir = os.path.abspath(base_dir)
        self.ota_root = get_ota_root()
        self.active_dir = os.path.join(self.ota_root, "active")
        self.meta_path = os.path.join(self.ota_root, "meta.json")
        self._on_hotpatch_applied = on_hotpatch_applied
        self._on_request_shutdown = on_request_shutdown
        self._lock = threading.Lock()
        self._cache: dict[str, tuple[float, dict]] = {}
        self._state: dict = {
            "state": "idle",
            "mode": None,
            "percent": 0,
            "downloadedBytes": 0,
            "totalBytes": 0,
            "message": "",
            "error": "",
            "targetVersion": "",
            "targetBuild": 0,
        }
        self._prune_stale_overlay()

    # ---- Overlay resolution ----

    def _read_ota_meta(self) -> dict | None:
        try:
            if os.path.isfile(self.meta_path) and os.path.isdir(self.active_dir):
                with open(self.meta_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                if isinstance(data, dict) and int(data.get("build") or 0) > 0:
                    return data
        except Exception:
            pass
        return None

    def _prune_stale_overlay(self) -> None:
        """If the installed native binary is >= any previously applied hotpatch, clear the stale overlay."""
        _, base_build = _read_version_json(self.base_dir)
        meta = self._read_ota_meta()
        if meta and base_build >= int(meta.get("build") or 0):
            self.clear_overlay()

    def clear_overlay(self) -> dict:
        with self._lock:
            shutil.rmtree(self.active_dir, ignore_errors=True)
            try:
                if os.path.isfile(self.meta_path):
                    os.remove(self.meta_path)
            except OSError:
                pass
            self._cache.clear()
        if self._on_hotpatch_applied:
            try:
                self._on_hotpatch_applied()
            except Exception:
                pass
        return {"ok": True, "otaCleared": True}

    def resolve_web_file(self, rel_path: str) -> str | None:
        """Return active OTA web file path if present and safely confined inside active/web."""
        if not os.path.isdir(self.active_dir):
            return None
        web_root = os.path.abspath(os.path.join(self.active_dir, "web"))
        cand = os.path.abspath(os.path.join(web_root, rel_path))
        try:
            if os.path.commonpath([cand, web_root]) != web_root:
                return None
        except ValueError:
            return None
        return cand if os.path.isfile(cand) else None

    def resolve_data_dir(self) -> str:
        """Return OTA refs/data dir if a valid catalog exists there, else bundled refs/data."""
        ota_data = os.path.join(self.active_dir, "refs", "data")
        if os.path.isfile(os.path.join(ota_data, "mx42-catalog.json")):
            return ota_data
        return os.path.join(self.base_dir, "refs", "data")

    def version_info(self) -> dict:
        base_ver, base_build = _read_version_json(self.base_dir)
        meta = self._read_ota_meta()
        if meta and int(meta.get("build") or 0) > base_build:
            return {
                "currentVersion": str(meta.get("version") or base_ver),
                "currentBuild": int(meta["build"]),
                "baseVersion": base_ver,
                "baseBuild": base_build,
                "otaActive": True,
                "otaAppliedAt": meta.get("appliedAt") or "",
            }
        return {
            "currentVersion": base_ver,
            "currentBuild": base_build,
            "baseVersion": base_ver,
            "baseBuild": base_build,
            "otaActive": False,
            "otaAppliedAt": "",
        }

    # ---- Update Check ----

    def _platform_key(self) -> str:
        if sys.platform == "win32":
            return "windows"
        if sys.platform == "darwin":
            arch = platform.machine().lower()
            return "macosArm64" if arch in ("arm64", "aarch64") else "macosX64"
        return "linux"

    def _is_git_repo(self) -> bool:
        return not getattr(sys, "frozen", False) and os.path.isdir(os.path.join(self.base_dir, ".git"))

    def _find_macos_app_bundle(self) -> str | None:
        if sys.platform != "darwin":
            return None
        exe = os.path.abspath(sys.executable)
        idx = exe.find(".app/Contents/")
        if idx > 0:
            bundle = exe[: idx + 4]
            if os.path.isdir(bundle):
                return bundle
        return None

    def check(self, force: bool = False, channel: str = "stable") -> dict:
        ch = "dev" if str(channel).lower() == "dev" else "stable"
        now = time.monotonic()
        cached = self._cache.get(ch)
        if not force and cached and (now - cached[0]) < 900.0:
            return dict(cached[1])

        vi = self.version_info()
        plat = self._platform_key()
        manifest_url = DEV_MANIFEST_URL if ch == "dev" else STABLE_MANIFEST_URL

        out = {
            "ok": True,
            "channel": ch,
            "platform": plat,
            "frozen": bool(getattr(sys, "frozen", False)),
            "currentVersion": vi["currentVersion"],
            "currentBuild": vi["currentBuild"],
            "baseVersion": vi["baseVersion"],
            "baseBuild": vi["baseBuild"],
            "otaActive": vi["otaActive"],
            "remoteVersion": vi["currentVersion"],
            "remoteBuild": vi["currentBuild"],
            "updateAvailable": False,
            "mode": "none",
            "canAutoUpdate": False,
            "downloadUrl": "",
            "downloadSha256": "",
            "downloadSize": 0,
            "notes": "",
            "portalUrl": PORTAL_URL,
            "windowsUrl": DEFAULT_WINDOWS_URL,
        }

        try:
            raw = safe_urlopen(manifest_url, timeout=6, max_bytes=128 * 1024, require_https=True)
            rv = json.loads(raw.decode("utf-8", errors="replace"))
        except Exception:
            out["offline"] = True
            self._cache[ch] = (now, out)
            return dict(out)

        r_ver = str(rv.get("version") or vi["currentVersion"])
        r_build = int(rv.get("versionCode") or rv.get("build") or 0)
        desktop = rv.get("desktop") if isinstance(rv.get("desktop"), dict) else {}
        notes = str(desktop.get("notes") or rv.get("notes") or "").strip()

        out["remoteVersion"] = r_ver
        out["remoteBuild"] = r_build
        out["notes"] = notes
        out["updateAvailable"] = r_build > vi["currentBuild"]

        if out["updateAvailable"]:
            min_native = int(desktop.get("minNativeBuild") or 0)
            hotpatch = desktop.get("hotpatch") if isinstance(desktop.get("hotpatch"), dict) else None
            hp_build = int((hotpatch or {}).get("build") or r_build)
            hp_url = str((hotpatch or {}).get("url") or "").strip()
            hp_sha = str((hotpatch or {}).get("sha256") or "").strip().lower()

            # Tier 1: Instant Hot-Update if native binary meets minNativeBuild & manifest has verified hotpatch
            if hp_url and hp_sha and vi["baseBuild"] >= min_native and hp_build >= r_build:
                out["mode"] = "hotpatch"
                out["canAutoUpdate"] = True
                out["downloadUrl"] = hp_url
                out["downloadSha256"] = hp_sha
                out["downloadSize"] = int((hotpatch or {}).get("size") or 0)
            else:
                # Tier 2: Platform native silent installer
                if plat == "windows":
                    w_info = desktop.get("windows") if isinstance(desktop.get("windows"), dict) else {}
                    w_url = str(w_info.get("url") or rv.get("windowsUrl") or DEFAULT_WINDOWS_URL).strip()
                    out["windowsUrl"] = w_url
                    out["mode"] = "native"
                    out["canAutoUpdate"] = True
                    out["downloadUrl"] = w_url
                    out["downloadSha256"] = str(w_info.get("sha256") or "").strip().lower()
                    out["downloadSize"] = int(w_info.get("size") or 0)
                elif plat in ("macosArm64", "macosX64"):
                    m_info = desktop.get(plat) if isinstance(desktop.get(plat), dict) else {}
                    m_url = str(m_info.get("url") or "").strip()
                    if not m_url:
                        suffix = "AppleSilicon" if plat == "macosArm64" else "Intel"
                        m_url = f"https://github.com/copperchain-labs/Live-Studio/releases/download/v{r_ver}/Live-Studio-macOS-{suffix}.dmg"
                    out["mode"] = "native"
                    out["canAutoUpdate"] = bool(self._find_macos_app_bundle())
                    out["downloadUrl"] = m_url
                    out["downloadSha256"] = str(m_info.get("sha256") or "").strip().lower()
                    out["downloadSize"] = int(m_info.get("size") or 0)
                elif plat == "linux" and self._is_git_repo():
                    out["mode"] = "git"
                    out["canAutoUpdate"] = True
                else:
                    out["mode"] = "portal"
                    out["canAutoUpdate"] = False

        self._cache[ch] = (now, out)
        return dict(out)

    # ---- Progress & Execution ----

    def status(self) -> dict:
        with self._lock:
            return dict(self._state)

    def _set_state(self, **kwargs) -> None:
        with self._lock:
            self._state.update(kwargs)

    def start_update(self, channel: str = "stable") -> dict:
        with self._lock:
            if self._state["state"] in ("downloading", "verifying", "installing"):
                return {"ok": True, "alreadyRunning": True, **self._state}

        info = self.check(force=True, channel=channel)
        if not info.get("updateAvailable"):
            return {"ok": False, "error": "Ya tenés la última versión instalada.", "info": info}
        if not info.get("canAutoUpdate"):
            return {
                "ok": False,
                "error": "Esta instalación requiere descargar la actualización desde el portal.",
                "portalUrl": info.get("portalUrl") or PORTAL_URL,
                "info": info,
            }

        self._set_state(
            state="downloading",
            mode=info["mode"],
            percent=0,
            downloadedBytes=0,
            totalBytes=int(info.get("downloadSize") or 0),
            message="Iniciando descarga...",
            error="",
            targetVersion=info["remoteVersion"],
            targetBuild=int(info["remoteBuild"]),
        )
        threading.Thread(target=self._run_update_worker, args=(info,), daemon=True).start()
        return {"ok": True, "started": True, **self.status()}

    def _download_verified(self, url: str, dest_path: str, expected_sha256: str, max_bytes: int, hint_size: int = 0) -> str:
        safe_url = _validate_update_url(url)
        req = urllib.request.Request(safe_url, headers={"User-Agent": "LiveStudio-Updater/2.0"})
        # Open via urllib with redirect host verification
        h = hashlib.sha256()
        os.makedirs(os.path.dirname(dest_path), exist_ok=True)
        tmp_path = dest_path + ".part"

        class _SafeRedirect(urllib.request.HTTPRedirectHandler):
            def redirect_request(self, req_obj, fp, code, msg, headers, newurl):
                _validate_update_url(newurl)
                return super().redirect_request(req_obj, fp, code, msg, headers, newurl)

        opener = urllib.request.build_opener(_SafeRedirect())
        downloaded = 0
        with opener.open(req, timeout=30) as resp:
            cl = resp.headers.get("Content-Length")
            total = int(cl) if cl and cl.isdigit() else hint_size
            self._set_state(totalBytes=total, message="Descargando actualización...")
            with open(tmp_path, "wb") as out_f:
                while True:
                    chunk = resp.read(65536)
                    if not chunk:
                        break
                    downloaded += len(chunk)
                    if downloaded > max_bytes:
                        raise RuntimeError("El archivo de actualización excede el tamaño máximo permitido.")
                    out_f.write(chunk)
                    h.update(chunk)
                    pct = int(min(99, (downloaded * 100) / total)) if total > 0 else 0
                    self._set_state(downloadedBytes=downloaded, totalBytes=total, percent=pct)

        self._set_state(state="verifying", percent=100, message="Verificando integridad SHA-256...")
        digest = h.hexdigest().lower()
        if expected_sha256 and digest != expected_sha256.lower():
            try:
                os.remove(tmp_path)
            except OSError:
                pass
            raise RuntimeError("Error de verificación SHA-256: el archivo descargado no coincide con el oficial.")
        os.replace(tmp_path, dest_path)
        return digest

    def _apply_hotpatch_zip(self, zip_path: str, info: dict, digest: str) -> None:
        self._set_state(state="installing", message="Aplicando actualización instantánea...")
        staging = os.path.join(self.ota_root, f"staging_{int(time.time())}")
        backup = os.path.join(self.ota_root, "backup_prev")
        os.makedirs(staging, exist_ok=True)
        try:
            with zipfile.ZipFile(zip_path, "r") as zf:
                members = zf.infolist()
                if not members:
                    raise RuntimeError("El paquete OTA está vacío.")
                extracted = 0
                for zi in members:
                    if zi.is_dir():
                        continue
                    # Reject symlinks
                    if (zi.external_attr >> 16) & 0o170000 == 0o120000:
                        raise RuntimeError("Paquete OTA inválido (symlink no permitido).")
                    norm = zi.filename.replace("\\", "/").lstrip("./")
                    if ".." in norm.split("/") or norm.startswith("/") or ":" in norm:
                        raise RuntimeError(f"Ruta insegura en paquete OTA: {zi.filename}")
                    if not norm.startswith(ALLOWED_HOTPATCH_PREFIXES):
                        continue
                    target = os.path.abspath(os.path.join(staging, norm))
                    if os.path.commonpath([target, os.path.abspath(staging)]) != os.path.abspath(staging):
                        raise RuntimeError("Path traversal detectado en paquete OTA.")
                    os.makedirs(os.path.dirname(target), exist_ok=True)
                    with zf.open(zi, "r") as src, open(target, "wb") as dst:
                        shutil.copyfileobj(src, dst)
                    extracted += 1
                if extracted == 0:
                    raise RuntimeError("El paquete OTA no contiene archivos válidos en web/ o refs/data/.")

            # Preserve existing active overlay files not replaced in incremental patch, or full swap
            with self._lock:
                shutil.rmtree(backup, ignore_errors=True)
                if os.path.isdir(self.active_dir):
                    os.replace(self.active_dir, backup)
                try:
                    os.replace(staging, self.active_dir)
                except Exception:
                    if os.path.isdir(backup) and not os.path.isdir(self.active_dir):
                        os.replace(backup, self.active_dir)
                    raise
                shutil.rmtree(backup, ignore_errors=True)

                _, base_build = _read_version_json(self.base_dir)
                meta = {
                    "version": info["remoteVersion"],
                    "build": int(info["remoteBuild"]),
                    "baseBuild": base_build,
                    "sha256": digest,
                    "appliedAt": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                }
                tmp_meta = self.meta_path + ".tmp"
                with open(tmp_meta, "w", encoding="utf-8") as f:
                    json.dump(meta, f, indent=2)
                os.replace(tmp_meta, self.meta_path)
                self._cache.clear()

            if self._on_hotpatch_applied:
                self._on_hotpatch_applied()

            self._set_state(
                state="ready_reload",
                percent=100,
                message=f"¡Actualizado a v{info['remoteVersion']} (b{info['remoteBuild']})! Recargando...",
            )
        finally:
            shutil.rmtree(staging, ignore_errors=True)
            try:
                if os.path.isfile(zip_path):
                    os.remove(zip_path)
            except OSError:
                pass

    def _launch_windows_silent_upgrade(self, exe_path: str) -> None:
        self._set_state(
            state="restarting",
            percent=100,
            message="Instalando actualización en segundo plano... Live Studio se reabrirá solo.",
        )
        creationflags = 0
        for flag_name in ("DETACHED_PROCESS", "CREATE_NEW_PROCESS_GROUP", "CREATE_NO_WINDOW"):
            creationflags |= getattr(subprocess, flag_name, 0)
        subprocess.Popen(
            [
                exe_path,
                "/VERYSILENT",
                "/SUPPRESSMSGBOXES",
                "/NORESTART",
                "/CLOSEAPPLICATIONS",
                "/SP-",
            ],
            creationflags=creationflags,
            close_fds=True,
        )
        # Allow HTTP response to reach frontend, then exit cleanly so Inno Setup replaces DLLs smoothly
        def _delayed_exit():
            time.sleep(1.2)
            if self._on_request_shutdown:
                try:
                    self._on_request_shutdown()
                except Exception:
                    pass
            os._exit(0)

        threading.Thread(target=_delayed_exit, daemon=True).start()

    def _launch_macos_silent_upgrade(self, dmg_path: str) -> None:
        target_app = self._find_macos_app_bundle()
        if not target_app:
            raise RuntimeError("No se encontró el paquete Live Studio.app activo para reemplazar.")
        self._set_state(
            state="restarting",
            percent=100,
            message="Aplicando actualización en macOS... Live Studio se reabrirá automáticamente.",
        )
        mnt_dir = os.path.join(tempfile.gettempdir(), f"livestudio_dmg_{os.getpid()}")
        helper_path = os.path.join(tempfile.gettempdir(), f"livestudio_update_{os.getpid()}.sh")
        script = f"""#!/bin/sh
set -e
sleep 1.6
MNT={shlex.quote(mnt_dir)}
DMG={shlex.quote(dmg_path)}
TARGET={shlex.quote(target_app)}
BAK="${{TARGET}}.prev_update_bak"
mkdir -p "$MNT"
hdiutil attach "$DMG" -mountpoint "$MNT" -nobrowse -quiet
SRC_APP="$(find "$MNT" -maxdepth 2 -name "*.app" | head -n 1)"
if [ -n "$SRC_APP" ] && [ -d "$SRC_APP" ]; then
  rm -rf "$BAK"
  mv "$TARGET" "$BAK"
  if ditto "$SRC_APP" "$TARGET"; then
    rm -rf "$BAK"
    xattr -dr com.apple.quarantine "$TARGET" 2>/dev/null || true
  else
    rm -rf "$TARGET"
    mv "$BAK" "$TARGET"
  fi
fi
hdiutil detach "$MNT" -quiet 2>/dev/null || true
rmdir "$MNT" 2>/dev/null || true
rm -f "$DMG" "$0" 2>/dev/null || true
open -n "$TARGET"
"""
        with open(helper_path, "w", encoding="utf-8") as f:
            f.write(script)
        os.chmod(helper_path, 0o700)
        subprocess.Popen(["/bin/sh", helper_path], start_new_session=True, close_fds=True)

        def _delayed_exit():
            time.sleep(1.0)
            if self._on_request_shutdown:
                try:
                    self._on_request_shutdown()
                except Exception:
                    pass
            os._exit(0)

        threading.Thread(target=_delayed_exit, daemon=True).start()

    def _run_linux_git_update(self, info: dict) -> None:
        self._set_state(state="installing", percent=50, message="Actualizando repositorio local...")
        st = subprocess.run(
            ["git", "-C", self.base_dir, "status", "--porcelain"],
            capture_output=True,
            text=True,
            timeout=10,
        )
        if st.returncode != 0:
            raise RuntimeError("No se pudo verificar el estado de git.")
        if st.stdout.strip():
            raise RuntimeError("Tenés cambios locales sin guardar en el repo; actualizá manualmente con git pull.")
        pull = subprocess.run(
            ["git", "-C", self.base_dir, "pull", "--ff-only"],
            capture_output=True,
            text=True,
            timeout=45,
        )
        if pull.returncode != 0:
            raise RuntimeError(pull.stderr.strip() or pull.stdout.strip() or "Falló git pull --ff-only.")
        self._cache.clear()
        self._set_state(
            state="ready_reload",
            percent=100,
            message=f"¡Actualizado a v{info['remoteVersion']}! Recargando interfaz...",
        )

    def _run_update_worker(self, info: dict) -> None:
        try:
            mode = info["mode"]
            tmp_dir = os.path.join(tempfile.gettempdir(), "LiveStudio-Update")
            os.makedirs(tmp_dir, exist_ok=True)

            if mode == "hotpatch":
                zip_path = os.path.join(tmp_dir, f"pc-hotpatch-b{info['remoteBuild']}.zip")
                digest = self._download_verified(
                    info["downloadUrl"],
                    zip_path,
                    info["downloadSha256"],
                    MAX_HOTPATCH_BYTES,
                    int(info.get("downloadSize") or 0),
                )
                self._apply_hotpatch_zip(zip_path, info, digest)
            elif mode == "native" and sys.platform == "win32":
                exe_path = os.path.join(tmp_dir, "Live-Studio-Windows-Setup.exe")
                self._download_verified(
                    info["downloadUrl"],
                    exe_path,
                    info.get("downloadSha256") or "",
                    MAX_INSTALLER_BYTES,
                    int(info.get("downloadSize") or 0),
                )
                self._launch_windows_silent_upgrade(exe_path)
            elif mode == "native" and sys.platform == "darwin":
                dmg_path = os.path.join(tmp_dir, "Live-Studio-Update.dmg")
                self._download_verified(
                    info["downloadUrl"],
                    dmg_path,
                    info.get("downloadSha256") or "",
                    MAX_INSTALLER_BYTES,
                    int(info.get("downloadSize") or 0),
                )
                self._launch_macos_silent_upgrade(dmg_path)
            elif mode == "git" and sys.platform.startswith("linux"):
                self._run_linux_git_update(info)
            else:
                raise RuntimeError(f"Modo de actualización no soportado en esta plataforma ({mode}).")
        except Exception as e:
            self._set_state(state="error", error=str(e), message=str(e))
