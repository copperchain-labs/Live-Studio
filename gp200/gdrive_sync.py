"""Google Drive Personal Sync for Live Studio GP-200 (OAuth 2.0 PKCE / Firebase Auth + Drive v3 REST, stdlib only).

Stores timestamped Rig Vault backups (`live-studio-rig-v1` ZIP: presets, scenes, 32 NAMs,
20 User IRs, 10 SnapTones, Global settings/EQ/Footswitches) privately inside the user's
Google Drive folder (`Live Studio GP-200`) using the non-sensitive `drive.file` scope,
with automatic 5-snapshot rotation, live Drive storage quota reporting, and real progress tracking.
"""
from __future__ import annotations

import base64
import datetime
import hashlib
import json
import os
import platform
import re
import secrets
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from typing import Any, Callable

from .paths import VAULT_DIR, atomic_replace

DEFAULT_GDRIVE_CLIENT_ID = os.environ.get("GP200_GDRIVE_CLIENT_ID", "").strip()
DEFAULT_GDRIVE_CLIENT_SECRET = os.environ.get("GP200_GDRIVE_CLIENT_SECRET", "").strip()


def _load_bundled_desktop_creds() -> tuple[str, str]:
    """Load build-time / local gitignored Desktop OAuth credentials (gp200/_oauth_desktop.json)."""
    cand = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_oauth_desktop.json")
    try:
        if os.path.isfile(cand):
            with open(cand, "r", encoding="utf-8") as f:
                obj = json.load(f)
            if isinstance(obj, dict):
                return (
                    str(obj.get("clientId") or "").strip(),
                    str(obj.get("clientSecret") or "").strip(),
                )
    except Exception:
        pass
    return "", ""

GOOGLE_AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth"
GOOGLE_TOKEN_URL = "https://oauth2.googleapis.com/token"
GOOGLE_REVOKE_URL = "https://oauth2.googleapis.com/revoke"
GOOGLE_USERINFO_URL = "https://www.googleapis.com/oauth2/v2/userinfo"
DRIVE_ABOUT_URL = "https://www.googleapis.com/drive/v3/about"
DRIVE_FILES_URL = "https://www.googleapis.com/drive/v3/files"
DRIVE_UPLOAD_URL = "https://www.googleapis.com/upload/drive/v3/files"

SCOPES = "https://www.googleapis.com/auth/drive.file openid email profile"
FOLDER_NAME = "Live Studio GP-200"
RIG_PREFIX = "LiveStudio_Rig_"
LEGACY_RIG_FILENAME = "LiveStudio_GP200_Rig_Vault.zip"
MAX_CLOUD_BACKUPS = 5


def _b64url(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def _extract_fw_tag_from_name(name: str) -> str:
    m = re.search(r"(?:^|[_\-.])(GPF|GPS|GT|STK|MOD)(?:[_\-.]|$)", str(name or "").upper())
    return m.group(1) if m else ""


def _http_json(
    url: str,
    method: str = "GET",
    headers: dict[str, str] | None = None,
    body: bytes | None = None,
    timeout: float = 25.0,
) -> tuple[int, Any, dict[str, str]]:
    req = urllib.request.Request(url, data=body, method=method)
    for k, v in (headers or {}).items():
        req.add_header(k, v)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read()
            hdrs = {k.lower(): v for k, v in resp.headers.items()}
            if not raw:
                return resp.status, {}, hdrs
            try:
                return resp.status, json.loads(raw.decode("utf-8")), hdrs
            except Exception:
                return resp.status, raw, hdrs
    except urllib.error.HTTPError as e:
        raw = e.read()
        msg = raw.decode("utf-8", errors="replace")
        try:
            j = json.loads(msg)
            err = j.get("error_description") or (j.get("error") if isinstance(j.get("error"), str) else (j.get("error") or {}).get("message")) or msg
        except Exception:
            err = msg or str(e)
        raise RuntimeError(f"Google Drive HTTP {e.code}: {err}") from None


class _ProgressReader:
    """File-like byte stream wrapper that reports upload progress as urllib reads chunks."""

    def __init__(self, data: bytes, on_progress: Callable[[int, int], None] | None = None):
        self._data = data
        self._pos = 0
        self._total = len(data)
        self._cb = on_progress

    def __len__(self) -> int:
        return self._total

    def read(self, size: int = -1) -> bytes:
        if self._pos >= self._total:
            return b""
        n = 65536 if (size is None or size < 0) else min(size, 65536)
        chunk = self._data[self._pos : self._pos + n]
        self._pos += len(chunk)
        if self._cb:
            try:
                self._cb(self._pos, self._total)
            except Exception:
                pass
        return chunk


class GoogleDriveSync:
    """Thread-safe Google Drive Personal Rig Vault sync manager with history & quota."""

    def __init__(self, port: int = 18420):
        self.port = int(port)
        self._lock = threading.Lock()
        self._pending_state: str | None = None
        self._pending_verifier: str | None = None
        self._pending_redirect: str | None = None
        self._pending_at: float = 0.0
        self._op_lock = threading.Lock()
        self._op_state: dict[str, Any] = {
            "running": False,
            "done": False,
            "kind": "",
            "pct": 0,
            "stage": "",
            "error": None,
            "result": None,
        }

    @staticmethod
    def _state_path() -> str:
        os.makedirs(VAULT_DIR, exist_ok=True)
        return os.path.join(VAULT_DIR, "gdrive-sync.json")

    def _load(self) -> dict:
        fp = self._state_path()
        try:
            if os.path.isfile(fp):
                with open(fp, "r", encoding="utf-8") as f:
                    d = json.load(f)
                if isinstance(d, dict):
                    return d
        except Exception:
            pass
        return {}

    def _save(self, data: dict) -> None:
        fp = self._state_path()
        tmp = f"{fp}.{os.getpid()}.{threading.get_ident()}.tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        try:
            os.chmod(tmp, 0o600)
        except Exception:
            pass
        atomic_replace(tmp, fp)

    def _set_op(self, **kwargs: Any) -> None:
        with self._op_lock:
            self._op_state.update(kwargs)

    def get_op_status(self) -> dict:
        with self._op_lock:
            return dict(self._op_state)

    def _client_creds(self, data: dict | None = None) -> tuple[str, str]:
        d = data if data is not None else self._load()
        b_cid, b_csec = _load_bundled_desktop_creds()
        cid = str(d.get("clientId") or DEFAULT_GDRIVE_CLIENT_ID or b_cid).strip()
        csec = str(d.get("clientSecret") or DEFAULT_GDRIVE_CLIENT_SECRET or b_csec).strip()
        return cid, csec

    def has_desktop_oauth(self) -> bool:
        cid, _ = self._client_creds()
        return bool(cid)

    def redirect_uri(self, port: int | None = None) -> str:
        p = int(port or self.port or 18420)
        return f"http://127.0.0.1:{p}/api/gdrive/callback"

    def save_config(self, client_id: str, client_secret: str = "") -> dict:
        with self._lock:
            d = self._load()
            d["clientId"] = str(client_id or "").strip()
            if client_secret is not None:
                d["clientSecret"] = str(client_secret or "").strip()
            self._save(d)
        return self.status()

    def set_session_token(
        self,
        access_token: str,
        email: str = "",
        name: str = "",
        picture: str = "",
        expires_in: int = 3500,
    ) -> dict:
        tok_str = str(access_token or "").strip()
        if not tok_str:
            raise ValueError("Falta access_token de Google Drive.")
        with self._lock:
            d = self._load()
            prev_refresh = (d.get("token") or {}).get("refresh_token") or ""
            d["token"] = {
                "access_token": tok_str,
                "refresh_token": prev_refresh,
                "expires_at": time.time() + max(120, int(expires_in or 3500) - 60),
                "source": "firebase",
            }
            if email or name or picture:
                d["user"] = {
                    "email": str(email or "").strip(),
                    "name": str(name or "").strip(),
                    "picture": str(picture or "").strip(),
                }
            self._save(d)
        return self.status()

    @staticmethod
    def _local_backup_path() -> str:
        os.makedirs(VAULT_DIR, exist_ok=True)
        return os.path.join(VAULT_DIR, "local_rig_backup.zip")

    def _save_local_backup_snapshot(
        self,
        zip_bytes: bytes,
        fw_tag: str,
        fw_mode: str,
        counts: dict,
        pending_cloud: bool,
        read_from_hw: bool = False,
    ) -> dict:
        fp = self._local_backup_path()
        tmp = f"{fp}.{os.getpid()}.{threading.get_ident()}.tmp"
        with open(tmp, "wb") as f:
            f.write(zip_bytes)
        atomic_replace(tmp, fp)
        now_iso = datetime.datetime.now(datetime.timezone.utc).isoformat()
        info = {
            "exists": True,
            "savedAt": now_iso,
            "size": len(zip_bytes),
            "firmwareTag": str(fw_tag or "STK").strip().upper(),
            "firmwareMode": str(fw_mode or "").strip(),
            "counts": counts,
            "pendingCloudSync": bool(pending_cloud),
            "readFromHardware": bool(read_from_hw),
        }
        with self._lock:
            d = self._load()
            d["localBackup"] = info
            self._save(d)
        return info

    def status(self) -> dict:
        d = self._load()
        cid, _ = self._client_creds(d)
        custom_cid = str(d.get("clientId") or "").strip()
        tok = d.get("token") or {}
        connected = bool(tok.get("refresh_token") or (tok.get("access_token") and float(tok.get("expires_at", 0)) > time.time()))
        user = d.get("user") or {}
        lb = dict(d.get("localBackup") or {})
        lb_path = self._local_backup_path()
        if os.path.isfile(lb_path):
            lb["exists"] = True
            lb.setdefault("size", os.path.getsize(lb_path))
        else:
            lb["exists"] = False
        return {
            "ok": True,
            "configured": True,
            "hasDesktopOAuth": bool(cid),
            "persistentSession": bool(tok.get("refresh_token")),
            "hasCustomClient": bool(custom_cid),
            "usingDefaultClient": not bool(custom_cid),
            "clientIdHint": (cid[:14] + "…" + cid[-12:]) if len(cid) > 30 else cid,
            "redirectUri": self.redirect_uri(),
            "connected": connected,
            "email": user.get("email") or "",
            "name": user.get("name") or "",
            "picture": user.get("picture") or "",
            "lastPushAt": d.get("lastPushAt"),
            "lastPullAt": d.get("lastPullAt"),
            "maxBackups": MAX_CLOUD_BACKUPS,
            "remote": d.get("remoteCache"),
            "backups": d.get("backupsCache") or [],
            "quota": d.get("quotaCache"),
            "localBackup": lb,
        }

    def start_auth(self, port: int | None = None) -> dict:
        with self._lock:
            d = self._load()
            cid, _ = self._client_creds(d)
            if not cid:
                raise ValueError("Falta configurar el Google OAuth Client ID.")
            verifier = _b64url(secrets.token_bytes(32))
            challenge = _b64url(hashlib.sha256(verifier.encode("ascii")).digest())
            state = _b64url(secrets.token_bytes(16))
            redir = self.redirect_uri(port)
            self._pending_state = state
            self._pending_verifier = verifier
            self._pending_redirect = redir
            self._pending_at = time.time()

        params = urllib.parse.urlencode({
            "client_id": cid,
            "redirect_uri": redir,
            "response_type": "code",
            "scope": SCOPES,
            "access_type": "offline",
            "prompt": "consent",
            "code_challenge": challenge,
            "code_challenge_method": "S256",
            "state": state,
        })
        return {"ok": True, "authUrl": f"{GOOGLE_AUTH_URL}?{params}", "redirectUri": redir}

    def handle_callback(self, qs: dict[str, list[str]]) -> tuple[bool, str]:
        err = (qs.get("error") or [""])[0]
        if err:
            return False, f"Autorización cancelada ({err})."
        code = (qs.get("code") or [""])[0].strip()
        state = (qs.get("state") or [""])[0].strip()
        with self._lock:
            if not code or not state or state != self._pending_state or (time.time() - self._pending_at) > 600:
                return False, "Sesión OAuth vencida o inválida. Volvé a pulsar Conectar Google Drive."
            verifier = self._pending_verifier or ""
            redir = self._pending_redirect or self.redirect_uri()
            self._pending_state = None
            self._pending_verifier = None
            d = self._load()
            cid, csec = self._client_creds(d)

        form = {
            "client_id": cid,
            "code": code,
            "code_verifier": verifier,
            "grant_type": "authorization_code",
            "redirect_uri": redir,
        }
        if csec:
            form["client_secret"] = csec
        try:
            _, tok, _ = _http_json(
                GOOGLE_TOKEN_URL,
                method="POST",
                headers={"Content-Type": "application/x-www-form-urlencoded"},
                body=urllib.parse.urlencode(form).encode("utf-8"),
            )
            access_token = tok.get("access_token")
            if not access_token:
                return False, "Google no devolvió access_token."
            expires_at = time.time() + max(60, int(tok.get("expires_in", 3600)) - 60)
            user_info = {}
            try:
                _, ui, _ = _http_json(
                    GOOGLE_USERINFO_URL,
                    headers={"Authorization": f"Bearer {access_token}"},
                    timeout=12.0,
                )
                if isinstance(ui, dict):
                    user_info = {
                        "email": ui.get("email") or "",
                        "name": ui.get("name") or "",
                        "picture": ui.get("picture") or "",
                    }
            except Exception:
                pass
            with self._lock:
                d = self._load()
                prev_refresh = (d.get("token") or {}).get("refresh_token")
                d["token"] = {
                    "access_token": access_token,
                    "refresh_token": tok.get("refresh_token") or prev_refresh or "",
                    "expires_at": expires_at,
                }
                if user_info:
                    d["user"] = user_info
                self._save(d)
            who = user_info.get("email") or user_info.get("name") or "Google Drive"
            return True, f"Conectado a Google Drive como {who}."
        except Exception as e:
            return False, str(e)

    def _valid_access_token(self) -> str:
        with self._lock:
            d = self._load()
            tok = d.get("token") or {}
            access = tok.get("access_token") or ""
            exp = float(tok.get("expires_at", 0))
            if access and exp > time.time() + 30:
                return access
            refresh = tok.get("refresh_token") or ""
            cid, csec = self._client_creds(d)
        if not refresh or not cid:
            raise RuntimeError("Tu sesión de Google Drive expiró. Tocá «Conectar Google Drive» para renovarla.")
        form = {
            "client_id": cid,
            "refresh_token": refresh,
            "grant_type": "refresh_token",
        }
        if csec:
            form["client_secret"] = csec
        _, new_tok, _ = _http_json(
            GOOGLE_TOKEN_URL,
            method="POST",
            headers={"Content-Type": "application/x-www-form-urlencoded"},
            body=urllib.parse.urlencode(form).encode("utf-8"),
        )
        access = new_tok.get("access_token") or ""
        if not access:
            raise RuntimeError("No se pudo renovar el token de Google Drive. Volvé a conectar tu cuenta.")
        with self._lock:
            d = self._load()
            t = d.get("token") or {}
            t["access_token"] = access
            if new_tok.get("refresh_token"):
                t["refresh_token"] = new_tok["refresh_token"]
            t["expires_at"] = time.time() + max(60, int(new_tok.get("expires_in", 3600)) - 60)
            d["token"] = t
            self._save(d)
        return access

    def _ensure_folder(self, token: str) -> str:
        q = f"mimeType='application/vnd.google-apps.folder' and name='{FOLDER_NAME}' and trashed=false"
        url = f"{DRIVE_FILES_URL}?{urllib.parse.urlencode({'q': q, 'fields': 'files(id,name)', 'spaces': 'drive'})}"
        _, res, _ = _http_json(url, headers={"Authorization": f"Bearer {token}"})
        files = res.get("files") or []
        if files:
            return files[0]["id"]
        meta = json.dumps({"name": FOLDER_NAME, "mimeType": "application/vnd.google-apps.folder"}).encode("utf-8")
        _, created, _ = _http_json(
            f"{DRIVE_FILES_URL}?fields=id",
            method="POST",
            headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json; charset=UTF-8"},
            body=meta,
        )
        return created["id"]

    def _list_folder_backups(self, token: str, folder_id: str) -> list[dict]:
        q = f"'{folder_id}' in parents and trashed=false and mimeType!='application/vnd.google-apps.folder'"
        params = urllib.parse.urlencode({
            "q": q,
            "orderBy": "modifiedTime desc",
            "pageSize": "50",
            "fields": "files(id,name,size,modifiedTime,description)",
            "spaces": "drive",
        })
        _, res, _ = _http_json(f"{DRIVE_FILES_URL}?{params}", headers={"Authorization": f"Bearer {token}"})
        out = []
        for f in res.get("files") or []:
            nm = str(f.get("name") or "")
            if not nm.lower().endswith(".zip"):
                continue
            meta = {}
            desc = str(f.get("description") or "").strip()
            if desc.startswith("{"):
                try:
                    meta = json.loads(desc)
                except Exception:
                    meta = {}
            counts_obj = meta.get("counts") or {}
            fw_tag = str(meta.get("firmwareTag") or "").strip().upper() or _extract_fw_tag_from_name(nm)
            fw_mode = str(meta.get("firmwareMode") or "").strip()
            if not fw_tag and (counts_obj.get("scenes") or counts_obj.get("nams")):
                fw_tag = "GT"
            out.append({
                "id": f.get("id"),
                "name": nm,
                "size": int(f.get("size") or 0),
                "modifiedTime": f.get("modifiedTime"),
                "sourceDevice": meta.get("sourceDevice") or "",
                "firmwareTag": fw_tag,
                "firmwareMode": fw_mode,
                "counts": counts_obj,
            })
        return out

    def _fetch_storage_quota(self, token: str, live_studio_bytes: int) -> dict:
        try:
            _, res, _ = _http_json(
                f"{DRIVE_ABOUT_URL}?fields=storageQuota",
                headers={"Authorization": f"Bearer {token}"},
                timeout=12.0,
            )
            sq = res.get("storageQuota") or {}
            limit_b = int(sq.get("limit") or 0)
            usage_b = int(sq.get("usage") or 0)
            free_b = max(0, limit_b - usage_b) if limit_b > 0 else 0
            return {
                "limit": limit_b,
                "usage": usage_b,
                "free": free_b,
                "liveStudioBytes": int(live_studio_bytes),
            }
        except Exception:
            return {
                "limit": 0,
                "usage": 0,
                "free": 0,
                "liveStudioBytes": int(live_studio_bytes),
            }

    def _upload_resumable(
        self,
        token: str,
        folder_id: str,
        name: str,
        mime: str,
        data: bytes,
        description: str = "",
        on_progress: Callable[[int, int], None] | None = None,
    ) -> dict:
        init_url = f"{DRIVE_UPLOAD_URL}?uploadType=resumable&fields=id,name,size,modifiedTime"
        meta: dict[str, Any] = {"name": name, "parents": [folder_id]}
        if description:
            meta["description"] = description
        _, _, hdrs = _http_json(
            init_url,
            method="POST",
            headers={
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json; charset=UTF-8",
                "X-Upload-Content-Type": mime,
                "X-Upload-Content-Length": str(len(data)),
            },
            body=json.dumps(meta).encode("utf-8"),
            timeout=20.0,
        )
        upload_uri = hdrs.get("location")
        if not upload_uri:
            raise RuntimeError("Google Drive no devolvió URL de subida resumible.")
        reader = _ProgressReader(data, on_progress=on_progress)
        req = urllib.request.Request(
            upload_uri,
            data=reader,
            method="PUT",
            headers={
                "Content-Type": mime,
                "Content-Length": str(len(data)),
            },
        )
        with urllib.request.urlopen(req, timeout=180.0) as resp:
            raw = resp.read()
            try:
                return json.loads(raw.decode("utf-8")) if raw else {}
            except Exception:
                return {}

    def _delete_file_id(self, token: str, file_id: str) -> None:
        try:
            _http_json(
                f"{DRIVE_FILES_URL}/{urllib.parse.quote(file_id)}",
                method="DELETE",
                headers={"Authorization": f"Bearer {token}"},
                timeout=15.0,
            )
        except Exception:
            pass

    def refresh_remote(self) -> dict:
        token = self._valid_access_token()
        folder_id = self._ensure_folder(token)
        backups = self._list_folder_backups(token, folder_id)
        ls_bytes = sum(int(b.get("size") or 0) for b in backups)
        quota = self._fetch_storage_quota(token, ls_bytes)
        latest = backups[0] if backups else None
        remote = {
            "exists": bool(latest),
            "fileId": latest["id"] if latest else None,
            "name": latest["name"] if latest else "",
            "size": latest["size"] if latest else 0,
            "modifiedTime": latest["modifiedTime"] if latest else None,
            "meta": {"counts": latest.get("counts") or {}, "sourceDevice": latest.get("sourceDevice") or ""} if latest else None,
        }
        with self._lock:
            d = self._load()
            d["remoteCache"] = remote
            d["backupsCache"] = backups
            d["quotaCache"] = quota
            self._save(d)
        return {"ok": True, "remote": remote, "backups": backups, "quota": quota, "status": self.status()}

    def _upload_rig_bytes(
        self,
        device: Any,
        zip_bytes: bytes,
        progress_cb: Callable[[int, str], None] | None = None,
        pct_start: int = 25,
        pct_end: int = 90,
        read_from_hw: bool = False,
    ) -> dict:
        def report(pct: int, stage: str) -> None:
            if progress_cb:
                progress_cb(pct, stage)

        token = self._valid_access_token()
        folder_id = self._ensure_folder(token)
        vs = device.get_vault_status()
        fw_tag, fw_mode = device.current_firmware_tag() if hasattr(device, "current_firmware_tag") else ("STK", "")
        fw_tag = str(fw_tag or "STK").strip().upper()
        now_utc = datetime.datetime.now(datetime.timezone.utc)
        ts = now_utc.strftime("%Y%m%d_%H%M%S")
        snap_name = f"{RIG_PREFIX}{fw_tag}_{ts}.zip"
        counts = {
            "presets": vs.get("presetCount", 0),
            "scenes": vs.get("scenesCount", 0),
            "nams": vs.get("namCount", 0),
            "irSlots": vs.get("irSlotCount", 0),
            "snaptoneSlots": vs.get("snaptoneSlotCount", 0),
            "namLib": vs.get("namLibCount", 0),
            "irLib": vs.get("irCount", 0),
            "snaptoneLib": vs.get("snaptoneCount", 0),
            "globals": bool(vs.get("hasGlobals")),
        }
        meta_desc = json.dumps({
            "format": "live-studio-rig-v1",
            "updatedAt": now_utc.isoformat(),
            "sourceDevice": f"{platform.system()} ({platform.node() or 'PC'})",
            "firmwareTag": fw_tag,
            "firmwareMode": fw_mode,
            "counts": counts,
        }, ensure_ascii=False)

        self._save_local_backup_snapshot(zip_bytes, fw_tag, fw_mode, counts, pending_cloud=False, read_from_hw=read_from_hw)

        span = max(1, pct_end - pct_start)
        def on_up(sent: int, total: int) -> None:
            frac = sent / max(1, total)
            pct = pct_start + int(round(frac * span))
            kb_s = sent // 1024
            kb_t = max(1, total // 1024)
            report(min(pct_end, pct), f"Subiendo a Google Drive... {kb_s}/{kb_t} KB")

        report(pct_start, "Subiendo backup a Google Drive...")
        uploaded = self._upload_resumable(
            token,
            folder_id,
            snap_name,
            "application/zip",
            zip_bytes,
            description=meta_desc,
            on_progress=on_up,
        )

        # Auto-rotate: keep latest MAX_CLOUD_BACKUPS (5) snapshots
        report(min(96, pct_end + 3), "Actualizando historial y cuota de Google Drive...")
        backups = self._list_folder_backups(token, folder_id)
        if len(backups) > MAX_CLOUD_BACKUPS:
            for stale in backups[MAX_CLOUD_BACKUPS:]:
                if stale.get("id") and stale["id"] != uploaded.get("id"):
                    self._delete_file_id(token, stale["id"])
            backups = backups[:MAX_CLOUD_BACKUPS]

        ls_bytes = sum(int(b.get("size") or 0) for b in backups)
        quota = self._fetch_storage_quota(token, ls_bytes)
        now_iso = now_utc.isoformat()
        latest = backups[0] if backups else {
            "id": uploaded.get("id"),
            "name": snap_name,
            "size": len(zip_bytes),
            "modifiedTime": uploaded.get("modifiedTime") or now_iso,
            "firmwareTag": fw_tag,
            "firmwareMode": fw_mode,
            "counts": counts,
            "sourceDevice": f"{platform.system()} ({platform.node() or 'PC'})",
        }
        with self._lock:
            d = self._load()
            d["lastPushAt"] = now_iso
            d["backupsCache"] = backups
            d["quotaCache"] = quota
            d["remoteCache"] = {
                "exists": True,
                "fileId": latest.get("id"),
                "name": latest.get("name"),
                "size": latest.get("size"),
                "modifiedTime": latest.get("modifiedTime"),
                "meta": {"counts": latest.get("counts") or counts, "sourceDevice": latest.get("sourceDevice") or ""},
            }
            self._save(d)
        report(100, "✓ Backup guardado en Google Drive")
        return {
            "ok": True,
            "uploadedToCloud": True,
            "savedLocally": True,
            "readFromHardware": read_from_hw,
            "size": len(zip_bytes),
            "counts": counts,
            "backups": backups,
            "quota": quota,
            "status": self.status(),
        }

    def push_rig(self, device: Any, progress_cb: Callable[[int, str], None] | None = None) -> dict:
        def report(pct: int, stage: str) -> None:
            if progress_cb:
                progress_cb(pct, stage)

        report(8, "Autenticando con Google Drive...")
        report(18, "Empaquetando Rig Completo (presets, escenas, NAMs, IRs, bibliotecas y Globales)...")
        _, zip_bytes = device.export_rig_vault_zip()
        return self._upload_rig_bytes(device, zip_bytes, progress_cb=progress_cb, pct_start=25, pct_end=90)

    def backup_all(self, device: Any, progress_cb: Callable[[int, str], None] | None = None) -> dict:
        """Unified backup: reads live GP-200 if connected + packages all local libraries/presets + saves locally + uploads to Drive if signed in."""
        def report(pct: int, stage: str) -> None:
            if progress_cb:
                progress_cb(pct, stage)

        read_from_hw = False
        is_demo = bool(getattr(device, "demo_enabled", False))
        is_hw_live = bool(getattr(device, "connected", False)) and not bool(getattr(device, "offline_mode", False)) and not is_demo
        if is_hw_live:
            chunk = 32
            total_slots = 256
            for start in range(0, total_slots, chunk):
                cnt = min(chunk, total_slots - start)
                is_last = (start + cnt) >= total_slots
                pct = 4 + int(round((start / total_slots) * 56))
                if is_last:
                    report(pct, f"Leyendo GP-200: presets {start + 1}–{start + cnt}/256 + escenas, NAMs, IRs y Globales...")
                else:
                    report(pct, f"Leyendo GP-200: presets {start + 1}–{start + cnt} de 256 (con escenas)...")
                device.sync_vault_from_device(start=start, count=cnt, include_scenes=True, include_nams=is_last)
            read_from_hw = True
        else:
            report(15, "GP-200 no conectada · recopilando presets, capturas e IRs guardados localmente...")

        report(66, "Empaquetando presets, escenas, capturas NAM, IRs, SnapTones y ajustes...")
        _, zip_bytes = device.export_rig_vault_zip()
        vs = device.get_vault_status()
        fw_tag, fw_mode = device.current_firmware_tag() if hasattr(device, "current_firmware_tag") else ("STK", "")
        fw_tag = str(fw_tag or "STK").strip().upper()
        counts = {
            "presets": vs.get("presetCount", 0),
            "scenes": vs.get("scenesCount", 0),
            "nams": vs.get("namCount", 0),
            "irSlots": vs.get("irSlotCount", 0),
            "snaptoneSlots": vs.get("snaptoneSlotCount", 0),
            "namLib": vs.get("namLibCount", 0),
            "irLib": vs.get("irCount", 0),
            "snaptoneLib": vs.get("snaptoneCount", 0),
            "globals": bool(vs.get("hasGlobals")),
        }

        st_now = self.status()
        if st_now.get("connected"):
            return self._upload_rig_bytes(
                device,
                zip_bytes,
                progress_cb=progress_cb,
                pct_start=72,
                pct_end=95,
                read_from_hw=read_from_hw,
            )

        report(86, "Guardando copia de seguridad local...")
        self._save_local_backup_snapshot(zip_bytes, fw_tag, fw_mode, counts, pending_cloud=True, read_from_hw=read_from_hw)
        report(100, "✓ Respaldo guardado localmente (conectá Google Drive para subirlo a la nube)")
        return {
            "ok": True,
            "uploadedToCloud": False,
            "savedLocally": True,
            "readFromHardware": read_from_hw,
            "size": len(zip_bytes),
            "counts": counts,
            "status": self.status(),
        }

    def start_backup_all(self, device: Any) -> dict:
        with self._op_lock:
            if self._op_state.get("running"):
                return dict(self._op_state)
            self._op_state = {"running": True, "done": False, "kind": "backup_all", "pct": 3, "stage": "Iniciando respaldo completo...", "error": None, "result": None}

        def _worker():
            try:
                res = self.backup_all(device, progress_cb=lambda p, s: self._set_op(pct=p, stage=s))
                final_msg = "✓ Respaldo guardado en Google Drive" if res.get("uploadedToCloud") else "✓ Respaldo guardado localmente"
                self._set_op(running=False, done=True, pct=100, stage=final_msg, result=res)
            except Exception as e:
                self._set_op(running=False, done=True, error=str(e), stage=f"Error: {e}")

        threading.Thread(target=_worker, daemon=True, name="gp200-backup-all").start()
        return self.get_op_status()

    def smart_sync_on_connect(self, device: Any, progress_cb: Callable[[int, str], None] | None = None) -> dict:
        """Smart Cloud-priority sync & SHA-256 deduplication executed when linking a Google account.

        - Case A (Cloud empty, Local has data): uploads local rig + libraries to Google Drive.
        - Case B (Cloud has backup, Local empty): downloads & restores Cloud backup locally.
        - Case C (Both Cloud & Local have data): downloads Cloud, removes local duplicates matching Cloud SHA-256,
          keeps Cloud authoritative, preserves genuinely new local items, and re-uploads merged backup if any new items existed.
        """
        def report(pct: int, stage: str) -> None:
            if progress_cb:
                progress_cb(pct, stage)

        report(8, "Verificando respaldos en tu Google Drive...")
        token = self._valid_access_token()
        folder_id = self._ensure_folder(token)
        backups = self._list_folder_backups(token, folder_id)
        ls_bytes = sum(int(b.get("size") or 0) for b in backups)
        quota = self._fetch_storage_quota(token, ls_bytes)
        has_cloud = bool(backups)
        has_local = bool(device.has_local_rig_data())

        # Case A: Cloud empty + Local has data -> upload local backup to Drive
        if not has_cloud and has_local:
            report(20, "Subiendo tu respaldo local a Google Drive...")
            res = self.push_rig(device, progress_cb=progress_cb)
            res["mode"] = "uploaded_local"
            res["deduped"] = 0
            res["added"] = 1
            return res

        # Case D: Both empty
        if not has_cloud and not has_local:
            with self._lock:
                d = self._load()
                d["backupsCache"] = []
                d["quotaCache"] = quota
                d["remoteCache"] = {"exists": False, "fileId": None, "name": "", "size": 0, "modifiedTime": None, "meta": None}
                self._save(d)
            report(100, "✓ Cuenta vinculada · lista para tu primer respaldo")
            return {"ok": True, "mode": "empty", "deduped": 0, "added": 0, "status": self.status()}

        # Download latest Cloud backup (Cases B and C)
        latest = backups[0]
        target_id = str(latest["id"])
        expected_size = int(latest.get("size") or 0)
        report(20, "Descargando tu respaldo de Google Drive...")
        dl_url = f"{DRIVE_FILES_URL}/{urllib.parse.quote(target_id)}?alt=media"
        req = urllib.request.Request(dl_url, headers={"Authorization": f"Bearer {token}"})
        chunks = []
        downloaded = 0
        with urllib.request.urlopen(req, timeout=180.0) as resp:
            hdr_len = int(resp.headers.get("Content-Length") or expected_size or 0)
            while True:
                buf = resp.read(65536)
                if not buf:
                    break
                chunks.append(buf)
                downloaded += len(buf)
                if hdr_len > 0:
                    pct = 20 + int(round((downloaded / hdr_len) * 35))
                    report(min(55, pct), f"Descargando respaldo en la nube... {downloaded // 1024}/{max(1, hdr_len // 1024)} KB")
        raw_cloud_zip = b"".join(chunks)

        # Case B: Cloud has backup + Local empty -> restore directly
        if not has_local:
            report(68, "Restaurando tu respaldo de Google Drive en este equipo...")
            imp = device.import_rig_vault_zip(raw_cloud_zip)
            fw_tag = str(latest.get("firmwareTag") or "STK")
            fw_mode = str(latest.get("firmwareMode") or "")
            self._save_local_backup_snapshot(raw_cloud_zip, fw_tag, fw_mode, latest.get("counts") or {}, pending_cloud=False)
            with self._lock:
                d = self._load()
                d["lastPullAt"] = datetime.datetime.now(datetime.timezone.utc).isoformat()
                d["backupsCache"] = backups
                d["quotaCache"] = quota
                d["remoteCache"] = {
                    "exists": True, "fileId": target_id, "name": latest.get("name"),
                    "size": latest.get("size"), "modifiedTime": latest.get("modifiedTime"),
                    "meta": {"counts": latest.get("counts") or {}, "sourceDevice": latest.get("sourceDevice") or ""},
                }
                self._save(d)
            report(100, "✓ Respaldo restaurado desde Google Drive")
            return {
                "ok": True,
                "mode": "restored_cloud",
                "deduped": 0,
                "added": 0,
                "imported": imp.get("imported") or {},
                "status": self.status(),
            }

        # Case C: BOTH Cloud and Local have data -> SHA-256 deduplicate & Cloud-priority merge
        report(62, "Analizando archivos locales y eliminando duplicados (prioridad Nube)...")
        merged = device.smart_merge_cloud_rig_zip(raw_cloud_zip)
        deduped = int(merged.get("deduped") or 0)
        added = int(merged.get("added") or 0)

        if added > 0:
            report(74, f"Subiendo {added} archivo(s) nuevo(s) al respaldo en la nube...")
            _, merged_zip = device.export_rig_vault_zip()
            up_res = self._upload_rig_bytes(device, merged_zip, progress_cb=progress_cb, pct_start=76, pct_end=96)
            up_res["mode"] = "merged_uploaded"
            up_res["deduped"] = deduped
            up_res["added"] = added
            up_res["imported"] = merged.get("imported") or {}
            return up_res

        # No new local-only files -> keep Cloud copy as canonical
        fw_tag = str(latest.get("firmwareTag") or "STK")
        fw_mode = str(latest.get("firmwareMode") or "")
        self._save_local_backup_snapshot(raw_cloud_zip, fw_tag, fw_mode, latest.get("counts") or {}, pending_cloud=False)
        with self._lock:
            d = self._load()
            d["lastPullAt"] = datetime.datetime.now(datetime.timezone.utc).isoformat()
            d["backupsCache"] = backups
            d["quotaCache"] = quota
            d["remoteCache"] = {
                "exists": True, "fileId": target_id, "name": latest.get("name"),
                "size": latest.get("size"), "modifiedTime": latest.get("modifiedTime"),
                "meta": {"counts": latest.get("counts") or {}, "sourceDevice": latest.get("sourceDevice") or ""},
            }
            self._save(d)
        report(100, "✓ Sincronizado con tu respaldo en Google Drive")
        return {
            "ok": True,
            "mode": "merged_clean",
            "deduped": deduped,
            "added": 0,
            "imported": merged.get("imported") or {},
            "status": self.status(),
        }

    def start_smart_sync(self, device: Any) -> dict:
        with self._op_lock:
            if self._op_state.get("running"):
                return dict(self._op_state)
            self._op_state = {"running": True, "done": False, "kind": "smart_sync", "pct": 4, "stage": "Analizando respaldo local y en la nube...", "error": None, "result": None}

        def _worker():
            try:
                res = self.smart_sync_on_connect(device, progress_cb=lambda p, s: self._set_op(pct=p, stage=s))
                self._set_op(running=False, done=True, pct=100, stage="✓ Sincronización completada", result=res)
            except Exception as e:
                self._set_op(running=False, done=True, error=str(e), stage=f"Error: {e}")

        threading.Thread(target=_worker, daemon=True, name="gp200-gdrive-smart-sync").start()
        return self.get_op_status()

    def start_push_rig(self, device: Any) -> dict:
        with self._op_lock:
            if self._op_state.get("running"):
                return dict(self._op_state)
            self._op_state = {"running": True, "done": False, "kind": "push", "pct": 4, "stage": "Iniciando backup en la nube...", "error": None, "result": None}

        def _worker():
            try:
                res = self.push_rig(device, progress_cb=lambda p, s: self._set_op(pct=p, stage=s))
                self._set_op(running=False, done=True, pct=100, stage="✓ Backup guardado en Google Drive", result=res)
            except Exception as e:
                self._set_op(running=False, done=True, error=str(e), stage=f"Error: {e}")

        threading.Thread(target=_worker, daemon=True, name="gp200-gdrive-push").start()
        return self.get_op_status()

    def pull_rig(self, device: Any, file_id: str | None = None, progress_cb: Callable[[int, str], None] | None = None) -> dict:
        def report(pct: int, stage: str) -> None:
            if progress_cb:
                progress_cb(pct, stage)

        report(8, "Consultando backup en Google Drive...")
        token = self._valid_access_token()
        target_id = str(file_id or "").strip()
        expected_size = 0
        if not target_id:
            folder_id = self._ensure_folder(token)
            backups = self._list_folder_backups(token, folder_id)
            if not backups:
                raise FileNotFoundError("No hay ningún backup guardado todavía en tu Google Drive.")
            target_id = str(backups[0]["id"])
            expected_size = int(backups[0].get("size") or 0)

        report(18, "Descargando backup desde Google Drive...")
        dl_url = f"{DRIVE_FILES_URL}/{urllib.parse.quote(target_id)}?alt=media"
        req = urllib.request.Request(dl_url, headers={"Authorization": f"Bearer {token}"})
        chunks = []
        downloaded = 0
        with urllib.request.urlopen(req, timeout=180.0) as resp:
            hdr_len = int(resp.headers.get("Content-Length") or expected_size or 0)
            while True:
                buf = resp.read(65536)
                if not buf:
                    break
                chunks.append(buf)
                downloaded += len(buf)
                if hdr_len > 0:
                    pct = 18 + int(round((downloaded / hdr_len) * 65))
                    report(min(83, pct), f"Descargando... {downloaded // 1024}/{max(1, hdr_len // 1024)} KB")
        raw_zip = b"".join(chunks)
        report(88, "Importando Rig a la Bóveda local...")
        imp = device.import_rig_vault_zip(raw_zip)
        now_iso = datetime.datetime.now(datetime.timezone.utc).isoformat()
        with self._lock:
            d = self._load()
            d["lastPullAt"] = now_iso
            self._save(d)
        report(100, "✓ Backup descargado y listo para restaurar")
        return {
            "ok": True,
            "size": len(raw_zip),
            "imported": imp.get("imported") or {},
            "vault": imp.get("vault"),
            "status": self.status(),
        }

    def start_pull_rig(self, device: Any, file_id: str | None = None) -> dict:
        with self._op_lock:
            if self._op_state.get("running"):
                return dict(self._op_state)
            self._op_state = {"running": True, "done": False, "kind": "pull", "pct": 4, "stage": "Conectando con Google Drive...", "error": None, "result": None}

        def _worker():
            try:
                res = self.pull_rig(device, file_id=file_id, progress_cb=lambda p, s: self._set_op(pct=p, stage=s))
                self._set_op(running=False, done=True, pct=100, stage="✓ Backup descargado", result=res)
            except Exception as e:
                self._set_op(running=False, done=True, error=str(e), stage=f"Error: {e}")

        threading.Thread(target=_worker, daemon=True, name="gp200-gdrive-pull").start()
        return self.get_op_status()

    def delete_backup(self, file_id: str) -> dict:
        fid = str(file_id or "").strip()
        if not fid:
            raise ValueError("Falta fileId para eliminar el backup.")
        token = self._valid_access_token()
        self._delete_file_id(token, fid)
        return self.refresh_remote()

    def disconnect(self) -> dict:
        with self._lock:
            d = self._load()
            tok = d.get("token") or {}
            rev = tok.get("refresh_token") or tok.get("access_token") or ""
            d.pop("token", None)
            d.pop("user", None)
            d.pop("remoteCache", None)
            d.pop("backupsCache", None)
            d.pop("quotaCache", None)
            self._save(d)
        if rev:
            try:
                _http_json(
                    f"{GOOGLE_REVOKE_URL}?{urllib.parse.urlencode({'token': rev})}",
                    method="POST",
                    headers={"Content-Type": "application/x-www-form-urlencoded"},
                    timeout=8.0,
                )
            except Exception:
                pass
        return self.status()
