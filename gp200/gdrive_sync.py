"""Google Drive Personal Sync for Live Studio GP-200 (OAuth 2.0 PKCE + Drive v3 REST, stdlib only).

Stores the user's unified Rig Vault (`live-studio-rig-v1` ZIP: presets, scenes, 32 NAMs,
20 User IRs, 10 SnapTones, Global settings/EQ/Footswitches) privately inside their own
Google Drive folder (`Live Studio GP-200`) using the non-sensitive `drive.file` scope.
"""
from __future__ import annotations

import base64
import datetime
import hashlib
import json
import os
import platform
import secrets
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

from .paths import VAULT_DIR, atomic_replace

# Optional built-in OAuth 2.0 Desktop Client ID (overrideable via env or UI config).
# Once configured in Google Cloud Console, end users get 1-click Google sign-in with zero setup.
DEFAULT_GDRIVE_CLIENT_ID = os.environ.get("GP200_GDRIVE_CLIENT_ID", "").strip()
DEFAULT_GDRIVE_CLIENT_SECRET = os.environ.get("GP200_GDRIVE_CLIENT_SECRET", "").strip()

GOOGLE_AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth"
GOOGLE_TOKEN_URL = "https://oauth2.googleapis.com/token"
GOOGLE_REVOKE_URL = "https://oauth2.googleapis.com/revoke"
GOOGLE_USERINFO_URL = "https://www.googleapis.com/oauth2/v2/userinfo"
DRIVE_FILES_URL = "https://www.googleapis.com/drive/v3/files"
DRIVE_UPLOAD_URL = "https://www.googleapis.com/upload/drive/v3/files"

SCOPES = "https://www.googleapis.com/auth/drive.file openid email profile"
FOLDER_NAME = "Live Studio GP-200"
RIG_FILENAME = "LiveStudio_GP200_Rig_Vault.zip"
META_FILENAME = "LiveStudio_GP200_Meta.json"


def _b64url(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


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


class GoogleDriveSync:
    """Thread-safe Google Drive Personal Rig Vault sync manager."""

    def __init__(self, port: int = 18420):
        self.port = int(port)
        self._lock = threading.Lock()
        self._pending_state: str | None = None
        self._pending_verifier: str | None = None
        self._pending_redirect: str | None = None
        self._pending_at: float = 0.0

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

    def _client_creds(self, data: dict | None = None) -> tuple[str, str]:
        d = data if data is not None else self._load()
        cid = str(d.get("clientId") or DEFAULT_GDRIVE_CLIENT_ID).strip()
        csec = str(d.get("clientSecret") or DEFAULT_GDRIVE_CLIENT_SECRET).strip()
        return cid, csec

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

    def status(self) -> dict:
        d = self._load()
        cid, _ = self._client_creds(d)
        tok = d.get("token") or {}
        connected = bool(tok.get("refresh_token") or (tok.get("access_token") and float(tok.get("expires_at", 0)) > time.time()))
        user = d.get("user") or {}
        return {
            "ok": True,
            "configured": True,
            "hasCustomClient": bool(cid),
            "usingDefaultClient": not bool(cid),
            "clientIdHint": (cid[:14] + "…" + cid[-12:]) if len(cid) > 30 else cid,
            "redirectUri": self.redirect_uri(),
            "connected": connected,
            "email": user.get("email") or "",
            "name": user.get("name") or "",
            "picture": user.get("picture") or "",
            "lastPushAt": d.get("lastPushAt"),
            "lastPullAt": d.get("lastPullAt"),
            "remote": d.get("remoteCache"),
        }

    def start_auth(self, port: int | None = None) -> dict:
        with self._lock:
            d = self._load()
            cid, _ = self._client_creds(d)
            if not cid:
                raise ValueError(
                    "Falta configurar el Google OAuth Client ID. Abrí Ajustes de Drive y pegá tu Client ID de Google Cloud Console."
                )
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
            raise RuntimeError("No estás conectado a Google Drive. Conectá tu cuenta primero.")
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

    def _find_file_in_folder(self, token: str, folder_id: str, name: str) -> dict | None:
        q = f"'{folder_id}' in parents and name='{name}' and trashed=false"
        url = f"{DRIVE_FILES_URL}?{urllib.parse.urlencode({'q': q, 'fields': 'files(id,name,size,modifiedTime)', 'spaces': 'drive'})}"
        _, res, _ = _http_json(url, headers={"Authorization": f"Bearer {token}"})
        files = res.get("files") or []
        return files[0] if files else None

    def _upload_resumable(self, token: str, folder_id: str, name: str, mime: str, data: bytes, existing_id: str | None = None) -> dict:
        if existing_id:
            init_url = f"{DRIVE_UPLOAD_URL}/{urllib.parse.quote(existing_id)}?uploadType=resumable&fields=id,name,size,modifiedTime"
            method = "PATCH"
            meta = {"name": name}
        else:
            init_url = f"{DRIVE_UPLOAD_URL}?uploadType=resumable&fields=id,name,size,modifiedTime"
            method = "POST"
            meta = {"name": name, "parents": [folder_id]}
        _, _, hdrs = _http_json(
            init_url,
            method=method,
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
        _, uploaded, _ = _http_json(
            upload_uri,
            method="PUT",
            headers={
                "Content-Type": mime,
                "Content-Length": str(len(data)),
            },
            body=data,
            timeout=180.0,
        )
        return uploaded if isinstance(uploaded, dict) else {}

    def refresh_remote(self) -> dict:
        token = self._valid_access_token()
        folder_id = self._ensure_folder(token)
        rig_file = self._find_file_in_folder(token, folder_id, RIG_FILENAME)
        meta_file = self._find_file_in_folder(token, folder_id, META_FILENAME)
        meta_obj = None
        if meta_file and meta_file.get("id"):
            try:
                dl_url = f"{DRIVE_FILES_URL}/{urllib.parse.quote(meta_file['id'])}?alt=media"
                _, parsed, _ = _http_json(dl_url, headers={"Authorization": f"Bearer {token}"}, timeout=15.0)
                if isinstance(parsed, dict):
                    meta_obj = parsed
            except Exception:
                meta_obj = None
        remote = {
            "exists": bool(rig_file),
            "fileId": rig_file.get("id") if rig_file else None,
            "name": rig_file.get("name") if rig_file else RIG_FILENAME,
            "size": int(rig_file.get("size", 0)) if rig_file else 0,
            "modifiedTime": rig_file.get("modifiedTime") if rig_file else None,
            "meta": meta_obj,
        }
        with self._lock:
            d = self._load()
            d["remoteCache"] = remote
            self._save(d)
        return {"ok": True, "remote": remote, "status": self.status()}

    def push_rig(self, device: Any) -> dict:
        token = self._valid_access_token()
        folder_id = self._ensure_folder(token)
        _, zip_bytes = device.export_rig_vault_zip()
        vs = device.get_vault_status()
        existing = self._find_file_in_folder(token, folder_id, RIG_FILENAME)
        uploaded = self._upload_resumable(
            token,
            folder_id,
            RIG_FILENAME,
            "application/zip",
            zip_bytes,
            existing_id=existing.get("id") if existing else None,
        )
        meta_payload = {
            "format": "live-studio-rig-v1",
            "updatedAt": datetime.datetime.now(datetime.timezone.utc).isoformat(),
            "sourceDevice": f"{platform.system()} ({platform.node() or 'PC'})",
            "size": len(zip_bytes),
            "counts": {
                "presets": vs.get("presetCount", 0),
                "scenes": vs.get("scenesCount", 0),
                "nams": vs.get("namCount", 0),
                "irSlots": vs.get("irSlotCount", 0),
                "snaptoneSlots": vs.get("snaptoneSlotCount", 0),
                "globals": bool(vs.get("hasGlobals")),
            },
        }
        existing_meta = self._find_file_in_folder(token, folder_id, META_FILENAME)
        self._upload_resumable(
            token,
            folder_id,
            META_FILENAME,
            "application/json",
            json.dumps(meta_payload, indent=2, ensure_ascii=False).encode("utf-8"),
            existing_id=existing_meta.get("id") if existing_meta else None,
        )
        now_iso = meta_payload["updatedAt"]
        with self._lock:
            d = self._load()
            d["lastPushAt"] = now_iso
            d["remoteCache"] = {
                "exists": True,
                "fileId": uploaded.get("id"),
                "name": RIG_FILENAME,
                "size": len(zip_bytes),
                "modifiedTime": uploaded.get("modifiedTime") or now_iso,
                "meta": meta_payload,
            }
            self._save(d)
        return {"ok": True, "size": len(zip_bytes), "counts": meta_payload["counts"], "status": self.status()}

    def pull_rig(self, device: Any) -> dict:
        token = self._valid_access_token()
        folder_id = self._ensure_folder(token)
        rig_file = self._find_file_in_folder(token, folder_id, RIG_FILENAME)
        if not rig_file or not rig_file.get("id"):
            raise FileNotFoundError("No hay ningún Rig guardado todavía en tu Google Drive (carpeta 'Live Studio GP-200').")
        dl_url = f"{DRIVE_FILES_URL}/{urllib.parse.quote(rig_file['id'])}?alt=media"
        req = urllib.request.Request(dl_url, headers={"Authorization": f"Bearer {token}"})
        with urllib.request.urlopen(req, timeout=180.0) as resp:
            raw_zip = resp.read()
        imp = device.import_rig_vault_zip(raw_zip)
        now_iso = datetime.datetime.now(datetime.timezone.utc).isoformat()
        with self._lock:
            d = self._load()
            d["lastPullAt"] = now_iso
            self._save(d)
        return {
            "ok": True,
            "size": len(raw_zip),
            "imported": imp.get("imported") or {},
            "vault": imp.get("vault"),
            "status": self.status(),
        }

    def disconnect(self) -> dict:
        with self._lock:
            d = self._load()
            tok = d.get("token") or {}
            rev = tok.get("refresh_token") or tok.get("access_token") or ""
            d.pop("token", None)
            d.pop("user", None)
            d.pop("remoteCache", None)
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
