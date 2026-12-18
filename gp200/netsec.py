"""Network URL safety helpers (anti-SSRF & bounded HTTP reads)."""
from __future__ import annotations

import ipaddress
import socket
import ssl
import urllib.parse
import urllib.request


def _default_ssl_context() -> ssl.SSLContext:
    """Return an SSLContext backed by certifi when bundled (critical for frozen macOS .app)."""
    try:
        import certifi
        ca = certifi.where()
        if ca:
            return ssl.create_default_context(cafile=ca)
    except Exception:
        pass
    return ssl.create_default_context()


class _SafeRedirectHandler(urllib.request.HTTPRedirectHandler):
    """Re-validate every HTTP redirect target against SSRF before following it."""

    def __init__(self, *, require_https: bool = False):
        super().__init__()
        self._require_https = require_https

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        abs_url = urllib.parse.urljoin(req.full_url, newurl)
        validate_public_http_url(abs_url, require_https=self._require_https)
        return super().redirect_request(req, fp, code, msg, headers, abs_url)


def safe_urlopen(
    req_or_url: str | urllib.request.Request,
    *,
    timeout: float = 15,
    max_bytes: int | None = None,
    require_https: bool = False,
) -> bytes:
    """Fetch a public HTTP(S) URL validating both the initial URL and all redirect hops."""
    url = req_or_url.full_url if isinstance(req_or_url, urllib.request.Request) else str(req_or_url)
    validate_public_http_url(url, require_https=require_https)
    opener = urllib.request.build_opener(
        _SafeRedirectHandler(require_https=require_https),
        urllib.request.HTTPSHandler(context=_default_ssl_context()),
    )
    with opener.open(req_or_url, timeout=timeout) as resp:
        if max_bytes is not None:
            chunk = resp.read(max_bytes + 1)
            if len(chunk) > max_bytes:
                raise ValueError("El archivo remoto supera el límite de tamaño permitido.")
            return chunk
        return resp.read()


def validate_public_http_url(url: str, *, require_https: bool = False) -> str:
    """Validate that a user/external URL is a safe public HTTP(S) destination (no loopback/LAN/link-local SSRF)."""
    u = (url or "").strip()
    parsed = urllib.parse.urlparse(u)
    allowed_schemes = ("https",) if require_https else ("http", "https")
    if parsed.scheme.lower() not in allowed_schemes:
        raise ValueError(f"URL inválida: solo se permite {'https://' if require_https else 'http:// o https://'}.")
    if parsed.username or parsed.password:
        raise ValueError("URL inválida: no se permiten credenciales embebidas.")
    host = (parsed.hostname or "").strip().lower()
    if not host or host in ("localhost", "localhost.localdomain") or host.endswith(".local"):
        raise ValueError("URL bloqueada por seguridad (host local no permitido).")

    # Fast check if host is already an IP literal
    try:
        ip = ipaddress.ip_address(host)
        if not ip.is_global:
            raise ValueError("URL bloqueada por seguridad (IP privada o reservada).")
        return u
    except ValueError as exc:
        if "bloqueada" in str(exc):
            raise

    # Resolve DNS and verify every returned IP is globally routable
    try:
        infos = socket.getaddrinfo(host, parsed.port or (443 if parsed.scheme.lower() == "https" else 80), type=socket.SOCK_STREAM)
    except OSError as exc:
        raise ValueError(f"No se pudo resolver el dominio '{host}': {exc}") from exc
    if not infos:
        raise ValueError(f"Dominio sin direcciones IP válidas: '{host}'.")
    for _fam, _type, _proto, _canon, sockaddr in infos:
        ip = ipaddress.ip_address(sockaddr[0])
        if not ip.is_global:
            raise ValueError("URL bloqueada por seguridad (el dominio apunta a una red privada/local).")
    return u
