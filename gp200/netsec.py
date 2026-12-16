"""Network URL safety helpers (anti-SSRF & bounded HTTP reads)."""
from __future__ import annotations

import ipaddress
import socket
import urllib.parse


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
