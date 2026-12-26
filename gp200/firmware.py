"""Firmware manager for Goaltoday Custom Firmware <-> Stock Valeton GP-200."""
import base64
import hashlib
import io
import json
import os
import re
import subprocess
import sys
import urllib.parse
import urllib.request
import zipfile

from .paths import FW_ROOT
STOCK_DIR = os.path.join(FW_ROOT, "stock")
MOD_DIR = os.path.join(FW_ROOT, "mod")
PATCHER_DIR = os.path.join(FW_ROOT, "patchers")

KNOWN_HASHES = {
    "c368618773097b07c556c951eb10792f9d57be929323366648eb6e083d0d23af": {
        "kind": "stock",
        "label": "Valeton GP-200 Stock oficial V1.8.2 (base compatible con Goaltoday 0.8/0.8.1, GP-Snap, tntexplosivesltd y dkzT)",
    },
    "533e11db06afd16950a57df710e85537626551fca84040c7db09d3c58e8514e8": {
        "kind": "stock",
        "label": "Valeton GP-200 Stock V1.8.2 (base alternativa)",
    },
}

GOALTODAY_API = "https://api.github.com/repos/Goaltoday/GP-200-FIRMWARE-MODS/contents"
GOALTODAY_RAW = "https://raw.githubusercontent.com/Goaltoday/GP-200-FIRMWARE-MODS/main"
GOALTODAY_WEB = "https://github.com/Goaltoday/GP-200-FIRMWARE-MODS"
_GOALTODAY_CACHE: tuple[float, dict] | None = None
VALETON_WPFD_GP200 = (
    "https://www.valeton.net/wp-admin/admin-ajax.php"
    "?juwpfisadmin=false&action=wpfd&task=files.display&view=files&id=131"
)


def ensure_dirs():
    for d in (STOCK_DIR, MOD_DIR, PATCHER_DIR):
        os.makedirs(d, exist_ok=True)


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def inspect_bin(path: str) -> dict:
    digest = sha256_file(path)
    size = os.path.getsize(path)
    known = KNOWN_HASHES.get(digest)
    # Heuristic detection for Goaltoday MX42/MX43 or GP-Snap (Groove Gurus) strings in .bin
    detected_mod = False
    mod_label = ""
    if not known and size < 32 * 1024 * 1024:
        with open(path, "rb") as f:
            blob = f.read()
        if b"MXE1" in blob or b"NAM1" in blob or b"A2L1" in blob or b"MX42" in blob:
            detected_mod = True
            if any(sig in blob for sig in (b"GPF1", b"GP-PETRUCCI", b"GP GOJIRA", b"EQ - FORTIN", b"DG B7K")):
                mod_label = "GP Forge Custom Mod v38 (MX42 + 96 efectos GPF1)" if b"GP CORY CLEAN" in blob else "GP Forge Custom Mod (MX42 + efectos GPF1)"
            elif b"JSS 0.8.4" in blob or (b"Drop Tune" in blob and b"Scene H" in blob):
                mod_label = "Firmware Mod Goaltoday v0.8.4 (FX Lab + 8 Escenas A-H + Drop Tune)"
            else:
                mod_label = "Firmware Mod Goaltoday (MX42/NAM detectado)"
        elif b"GP-Snap" in blob or b"GPAJ" in blob:
            detected_mod = True
            mod_label = "GP-Snap · Groove Gurus Mod (Escenas/CTRL detectado)"
        elif blob.startswith(b"FRMW") and (b"Carry-over" in blob or b"Strobe" in blob or b"gp200-patcher" in blob):
            detected_mod = True
            mod_label = "GP-200 Community Mod (tntexplosivesltd Patcher detectado)"
        elif blob.startswith(b"FRMW") and len(blob) > 1024 * 1024:
            mod_label = "Imagen FRMW GP-200 (Stock otra versión o mod ligero: tntexplosivesltd / dkzT / custom)"
    return {
        "name": os.path.basename(path),
        "path": path,
        "size": size,
        "sha256": digest,
        "detected": known["label"] if known else (mod_label if detected_mod else "Imagen .bin (revisar origen/SHA-256)"),
        "isVerifiedStock": bool(known and known["kind"] == "stock"),
        "isDetectedMod": detected_mod,
    }


def list_local_firmware() -> dict:
    ensure_dirs()
    stock = []
    mod = []
    patchers = []
    for fname in sorted(os.listdir(STOCK_DIR)):
        p = os.path.join(STOCK_DIR, fname)
        if os.path.isfile(p) and fname.lower().endswith(".bin"):
            stock.append(inspect_bin(p))
    for fname in sorted(os.listdir(MOD_DIR)):
        p = os.path.join(MOD_DIR, fname)
        if os.path.isfile(p) and fname.lower().endswith((".bin", ".zip")):
            if fname.lower().endswith(".bin"):
                mod.append(inspect_bin(p))
            else:
                mod.append({"name": fname, "path": p, "size": os.path.getsize(p), "sha256": sha256_file(p), "detected": "Paquete ZIP de firmware mod"})
    for fname in sorted(os.listdir(PATCHER_DIR)):
        p = os.path.join(PATCHER_DIR, fname)
        if os.path.isfile(p) and fname.lower().endswith(".html"):
            patchers.append({"name": fname, "path": p, "size": os.path.getsize(p)})
    return {
        "rootDir": FW_ROOT,
        "stock": stock,
        "mod": mod,
        "patchers": patchers,
    }


def save_uploaded_bin(category: str, filename: str, content: bytes) -> dict:
    ensure_dirs()
    if category not in ("stock", "mod"):
        raise ValueError("Categoría inválida (usa 'stock' o 'mod').")
    clean = re.sub(r"[^A-Za-z0-9._-]", "_", os.path.basename(filename))
    if not clean.lower().endswith((".bin", ".zip")):
        raise ValueError("Solo se aceptan archivos .bin o .zip.")
    if len(content) < 1024 or len(content) > 32 * 1024 * 1024:
        raise ValueError("Tamaño de archivo de firmware fuera de rango.")
    dest_dir = STOCK_DIR if category == "stock" else MOD_DIR
    dest = os.path.join(dest_dir, clean)
    with open(dest, "wb") as f:
        f.write(content)
    return inspect_bin(dest) if clean.lower().endswith(".bin") else {"name": clean, "path": dest, "size": len(content), "sha256": sha256_file(dest)}


def _http_get_bytes(url: str, timeout: int = 20) -> bytes:
    from .netsec import _default_ssl_context

    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Live-Studio/2.0"})
        with urllib.request.urlopen(req, timeout=timeout, context=_default_ssl_context()) as resp:
            return resp.read()
    except Exception:
        cflags = getattr(subprocess, "CREATE_NO_WINDOW", 0) if sys.platform == "win32" else 0
        cmd = ["curl", "-4", "-fsSL", "--max-time", str(timeout), "-A", "Live-Studio/2.0"]
        if sys.platform == "win32":
            cmd.append("--ssl-no-revoke")
        cmd.append(url)
        out = subprocess.check_output(cmd, stderr=subprocess.PIPE, creationflags=cflags)
        return out


def check_goaltoday_updates(force: bool = False) -> dict:
    global _GOALTODAY_CACHE
    import time

    ensure_dirs()
    now = time.monotonic()
    if not force and _GOALTODAY_CACHE and (now - _GOALTODAY_CACHE[0]) < 900:
        cached = json.loads(json.dumps(_GOALTODAY_CACHE[1]))
        local_names = set(os.listdir(PATCHER_DIR))
        for p in cached.get("allHtmlTools") or []:
            p["downloaded"] = p["name"] in local_names
        if cached.get("latestPatcher"):
            cached["latestPatcher"]["downloaded"] = cached["latestPatcher"]["name"] in local_names
        return cached

    changelog = ""
    readme_txt = ""
    try:
        readme_txt = _http_get_bytes(f"{GOALTODAY_RAW}/README.md", timeout=15).decode("utf-8", errors="replace")
        m = re.search(r"## 1\. What's New.*?(?=## 2\.)", readme_txt, re.S)
        if not m:  # README nuevo (0.8+): bloque <details> "What's New"
            m = re.search(r"<summary>\s*<strong>What's New</strong>\s*</summary>(.*?)</details>", readme_txt, re.S | re.I)
        changelog = m.group(1 if m.re.groups else 0).strip() if m else readme_txt[:2500]
    except Exception:
        pass

    html_files = []
    try:
        items = json.loads(_http_get_bytes(GOALTODAY_API, timeout=15).decode("utf-8"))
        if isinstance(items, list):
            html_files = [
                {"name": it["name"], "size": it["size"], "downloadUrl": it["download_url"]}
                for it in items
                if it.get("type") == "file" and it["name"].lower().endswith(".html")
            ]
        # If Goaltoday temporarily removes the root Custom_*.html while rotating a release, fall back to _OLD/
        if not any(f["name"].lower().startswith("custom") for f in html_files):
            try:
                old_items = json.loads(_http_get_bytes(f"{GOALTODAY_API}/_OLD", timeout=15).decode("utf-8"))
                if isinstance(old_items, list):
                    for it in old_items:
                        if it.get("type") == "file" and it["name"].lower().endswith(".html"):
                            html_files.append(
                                {"name": it["name"], "size": it["size"], "downloadUrl": it["download_url"]}
                            )
            except Exception:
                pass
    except Exception:
        # Fallback 1 (no GitHub API rate limit): parse real root file list from github.com repo page
        try:
            page_html = _http_get_bytes(GOALTODAY_WEB, timeout=15).decode("utf-8", errors="replace")
            web_names = sorted(set(re.findall(r"/Goaltoday/GP-200-FIRMWARE-MODS/blob/main/(Custom_?[0-9.]+\.html|GP200_Load_NAM_[A-Z]+\.html)", page_html)))
            for name in web_names:
                html_files.append({"name": name, "size": 0, "downloadUrl": f"{GOALTODAY_RAW}/{name}"})
        except Exception:
            pass

        # Fallback 2: probe highest Custom0.x.y.html versions mentioned in README.md directly on raw.githubusercontent.com (root + _OLD/)
        if not html_files and readme_txt:
            vers = sorted(set(re.findall(r"\b(0\.\d+(?:\.\d+)?)\b", readme_txt)), key=_version_tuple, reverse=True)
            for v in vers[:5]:
                for prefix in ("", "_OLD/"):
                    for cand in (f"Custom_{v}.html", f"Custom{v}.html"):
                        try:
                            from .netsec import _default_ssl_context

                            req = urllib.request.Request(f"{GOALTODAY_RAW}/{prefix}{cand}", method="HEAD", headers={"User-Agent": "Live-Studio/2.1"})
                            with urllib.request.urlopen(req, timeout=8, context=_default_ssl_context()) as r:
                                if r.status == 200:
                                    cl = int(r.headers.get("Content-Length") or 0)
                                    html_files.append({"name": cand, "size": cl, "downloadUrl": f"{GOALTODAY_RAW}/{prefix}{cand}"})
                                    break
                        except Exception:
                            continue
                    if html_files:
                        break
                if html_files:
                    break
        if not html_files and readme_txt:
            found = sorted(set(re.findall(r"\b(?:Custom_?[0-9.]+\.html|GP200_Load_NAM_[A-Z]+\.html)\b", readme_txt)), reverse=True)
            for name in found:
                html_files.append({"name": name, "size": 0, "downloadUrl": f"{GOALTODAY_RAW}/{name}"})

    # Never downgrade below a newer Custom*.html already cached locally!
    local_names = set(os.listdir(PATCHER_DIR))
    seen_names = {f["name"] for f in html_files}
    for lname in local_names:
        if lname.lower().startswith("custom") and lname.lower().endswith(".html") and lname not in seen_names:
            lp = os.path.join(PATCHER_DIR, lname)
            html_files.append({"name": lname, "size": os.path.getsize(lp) if os.path.isfile(lp) else 0, "downloadUrl": f"{GOALTODAY_RAW}/{lname}"})

    custom_patchers = [f for f in html_files if f["name"].lower().startswith("custom")]
    custom_patchers.sort(
        key=lambda x: tuple(int(n) for n in re.findall(r"\d+", x["name"])) or (0,),
        reverse=True,
    )
    for p in html_files:
        p["downloaded"] = p["name"] in local_names
    res = {
        "latestPatcher": custom_patchers[0] if custom_patchers else None,
        "allHtmlTools": html_files,
        "changelog": changelog,
    }
    if custom_patchers:
        _GOALTODAY_CACHE = (now, json.loads(json.dumps(res)))
    return res


def download_patcher(filename: str) -> dict:
    ensure_dirs()
    clean = os.path.basename(filename)
    if not re.match(r"^[A-Za-z0-9._-]+\.html$", clean):
        raise ValueError("Nombre de patcher inválido.")
    dest = os.path.join(PATCHER_DIR, clean)
    try:
        data = _http_get_bytes(f"{GOALTODAY_RAW}/{clean}", timeout=60)
    except Exception:
        data = _http_get_bytes(f"{GOALTODAY_RAW}/_OLD/{clean}", timeout=60)
    with open(dest, "wb") as f:
        f.write(data)
    return {"ok": True, "name": clean, "path": dest, "size": len(data)}


def _version_tuple(text: str) -> tuple[int, ...]:
    nums = re.findall(r"\d+", text or "")
    return tuple(int(n) for n in nums) if nums else (0,)


def _download_url_follow_redirects(url: str, timeout: int = 90) -> bytes:
    """Download URL safely even when CDN redirect headers contain unencoded spaces."""
    from .netsec import _default_ssl_context

    try:
        cflags = getattr(subprocess, "CREATE_NO_WINDOW", 0) if sys.platform == "win32" else 0
        cmd = ["curl", "-4", "-fsSL", "--max-time", str(timeout), "-A", "Mozilla/5.0"]
        if sys.platform == "win32":
            cmd.append("--ssl-no-revoke")
        cmd.append(url)
        return subprocess.check_output(cmd, stderr=subprocess.PIPE, creationflags=cflags)
    except Exception:
        # Fallback to urllib with manual Location space-encoding
        cur = url
        ssl_ctx = _default_ssl_context()
        for _ in range(5):
            req = urllib.request.Request(cur, headers={"User-Agent": "Mozilla/5.0"})
            class _NoRedir(urllib.request.HTTPRedirectHandler):
                def redirect_request(self, req, fp, code, msg, headers, newurl):
                    return None
            opener = urllib.request.build_opener(_NoRedir, urllib.request.HTTPSHandler(context=ssl_ctx))
            try:
                with opener.open(req, timeout=timeout) as resp:
                    return resp.read()
            except urllib.error.HTTPError as e:
                loc = e.headers.get("Location")
                if e.code in (301, 302, 303, 307, 308) and loc:
                    parts = urllib.parse.urlsplit(urllib.parse.urljoin(cur, loc))
                    cur = urllib.parse.urlunsplit(
                        (parts.scheme, parts.netloc, urllib.parse.quote(urllib.parse.unquote(parts.path)), parts.query, parts.fragment)
                    )
                    continue
                raise
        raise IOError("Demasiadas redirecciones descargando firmware.")


def check_valeton_stock_updates() -> dict:
    """Query official valeton.net GP-200 firmware list (category 131)."""
    ensure_dirs()
    releases = []
    try:
        raw = _http_get_bytes(VALETON_WPFD_GP200, timeout=15).decode("utf-8", errors="replace")
        data = json.loads(raw)
        for f in data.get("files", []):
            title = str(f.get("post_title") or f.get("title") or "").strip()
            link = str(f.get("linkdownload") or "").strip()
            ext = str(f.get("ext") or "").lower()
            if not link or ext not in ("zip", "bin"):
                continue
            if "gp-200" not in title.lower():
                continue
            vm = re.search(r"V(\d+\.\d+\.\d+)", title, re.I)
            ver = f"V{vm.group(1)}" if vm else title
            releases.append({
                "id": f.get("ID"),
                "title": title,
                "version": ver,
                "downloadUrl": link,
                "sortKey": _version_tuple(ver),
            })
        releases.sort(key=lambda r: r["sortKey"], reverse=True)
    except Exception:
        pass
    latest = None
    if releases:
        top = dict(releases[0])
        top.pop("sortKey", None)
        latest = top
    return {
        "latestStock": latest,
        "releases": [{k: v for k, v in r.items() if k != "sortKey"} for r in releases[:6]],
    }


GPFORGE_DISCORD_URL = "https://discord.gg/7J4j6fFyd"
GPFORGE_SITE_URL = "https://fabulous-custard-156fb3.netlify.app"
HOSTED_FW_CATALOG_URL = "https://copperchain-labs.github.io/downloads/firmware/catalog.json"

_HOSTED_FW_FALLBACK = {
    "gpforge": {
        "version": "v38",
        "label": "GP Forge Custom Mod v38 (8 Escenas · 2° Efecto · Split C/D · NAM 3-Band EQ · 96 efectos)",
        "filename": "GP200_GPForge_v38.bin",
        "url": "https://copperchain-labs.github.io/downloads/firmware/GP200_GPForge_v38.bin",
        "size": 6519240,
        "sha256": "37c5e3e4be9066e6ef86c791bff696906243d696020ef10d882f539e29ca8b52",
        "baseVersion": "V1.8.2",
    },
    "gpsnap": {
        "version": "1.0.0",
        "label": "GP-Snap v1.0.0 (Groove Gurus · Escenas A-D + 4 CTRLs)",
        "filename": "gp-snap-1.0.0-V182.bin",
        "url": "https://copperchain-labs.github.io/downloads/firmware/gp-snap-1.0.0-V182.bin",
        "size": 6610560,
        "sha256": "22e874d4c90a6bc4824dfbc21dcbedd69f9e1f40fd6e710b437b2ae8c118a35d",
        "baseVersion": "V1.8.2",
    },
}


def get_hosted_firmware_catalog() -> dict:
    """Fetch hosted firmware catalog.json from CopperChain CDN with exact SHA-256 fallback."""
    out = {k: dict(v) for k, v in _HOSTED_FW_FALLBACK.items()}
    try:
        req = urllib.request.Request(
            HOSTED_FW_CATALOG_URL,
            headers={"User-Agent": "LiveStudio-GP200/2.0", "Accept": "application/json"},
        )
        with urllib.request.urlopen(req, timeout=8) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        if isinstance(data, dict):
            for key in ("gpforge", "gpsnap"):
                if isinstance(data.get(key), dict) and data[key].get("url") and data[key].get("sha256"):
                    out[key].update(data[key])
    except Exception:
        pass
    return out


def fetch_hosted_firmware_bin(key: str, progress_cb=None) -> tuple[bytes, str, dict]:
    """Download (or reuse SHA-256 verified cached) hosted GP Forge / GP-Snap .bin directly."""
    from .flasher import inspect_frmw_image

    ensure_dirs()
    cat = get_hosted_firmware_catalog()
    entry = cat.get(key)
    if not entry or not entry.get("url"):
        raise RuntimeError(f"Firmware '{key}' no encontrado en el catálogo online.")

    fname = os.path.basename(str(entry.get("filename") or f"{key}.bin"))
    expected_sha = str(entry.get("sha256") or "").strip().lower()
    cached_path = os.path.join(MOD_DIR, fname)

    if os.path.isfile(cached_path):
        try:
            with open(cached_path, "rb") as f:
                cached = f.read()
            if not expected_sha or hashlib.sha256(cached).hexdigest().lower() == expected_sha:
                if progress_cb:
                    progress_cb(f"Usando {fname} verificado en caché local...")
                inspect_frmw_image(cached, fname)
                return cached, fname, entry
        except Exception:
            pass

    if progress_cb:
        progress_cb(f"Descargando {fname} ({entry.get('version', '')}) desde CopperChain CDN...")
    req = urllib.request.Request(entry["url"], headers={"User-Agent": "LiveStudio-GP200/2.0"})
    with urllib.request.urlopen(req, timeout=90) as resp:
        raw = resp.read()

    actual_sha = hashlib.sha256(raw).hexdigest().lower()
    if expected_sha and actual_sha != expected_sha:
        raise ValueError(
            f"SHA-256 de {fname} no coincide (esperado {expected_sha[:12]}…, recibido {actual_sha[:12]}…)."
        )
    inspect_frmw_image(raw, fname)
    with open(cached_path, "wb") as f:
        f.write(raw)
    if progress_cb:
        progress_cb(f"✓ {fname} descargado y verificado por SHA-256.")
    return raw, fname, entry


def find_local_gpforge_bin() -> dict | None:
    """Return metadata for the newest verified local GP Forge .bin in MOD_DIR, if present."""
    from .flasher import inspect_frmw_image

    ensure_dirs()
    candidates = []
    for name in sorted(os.listdir(MOD_DIR)):
        if not name.lower().endswith(".bin"):
            continue
        p = os.path.join(MOD_DIR, name)
        if not os.path.isfile(p):
            continue
        try:
            st = os.stat(p)
            if st.st_size < 1024 * 1024 or st.st_size > 32 * 1024 * 1024:
                continue
            with open(p, "rb") as f:
                blob = f.read()
            if not blob.startswith(b"FRMW"):
                continue
            has_mxe = any(sig in blob for sig in (b"MXE1", b"NAM1", b"MX42"))
            has_gpf = any(sig in blob for sig in (b"GPF1", b"GP-PETRUCCI", b"GP GOJIRA", b"EQ - FORTIN", b"DG B7K"))
            if has_mxe and has_gpf:
                inspect_frmw_image(blob)
                candidates.append({
                    "name": name,
                    "path": p,
                    "size": st.st_size,
                    "mtime": st.st_mtime,
                    "sha256": hashlib.sha256(blob).hexdigest(),
                })
        except Exception:
            continue
    if not candidates:
        return None
    candidates.sort(key=lambda x: x["mtime"], reverse=True)
    return candidates[0]


def get_online_catalog() -> dict:
    """Combined latest Mod (Goaltoday GitHub) + latest Stock (valeton.net) + local cache fallback."""
    ensure_dirs()
    mod_info = check_goaltoday_updates()
    stock_info = check_valeton_stock_updates()
    local = list_local_firmware()

    latest_mod = mod_info.get("latestPatcher")
    if not latest_mod and local.get("patchers"):
        ps = sorted(
            [p for p in local["patchers"] if p["name"].lower().startswith("custom")],
            key=lambda x: _version_tuple(x["name"]),
            reverse=True,
        )
        if ps:
            latest_mod = {"name": ps[0]["name"], "size": ps[0]["size"], "downloaded": True, "offlineOnly": True}

    latest_stock = stock_info.get("latestStock")
    cached_stock = [s for s in local.get("stock", []) if s.get("isVerifiedStock") or s["name"].lower().endswith(".bin")]
    hosted = get_hosted_firmware_catalog()
    h_gpsnap = hosted.get("gpsnap") or {}
    h_gpforge = hosted.get("gpforge") or {}

    try:
        from . import gpsnap as gpsnap_mod

        latest_gpsnap = gpsnap_mod.fetch_gpsnap_catalog()
    except Exception:
        latest_gpsnap = None
    if not isinstance(latest_gpsnap, dict):
        latest_gpsnap = {}
    latest_gpsnap.setdefault("version", h_gpsnap.get("version") or "1.0.0")
    latest_gpsnap["onlineReady"] = True
    latest_gpsnap["hostedUrl"] = h_gpsnap.get("url")
    latest_gpsnap["filename"] = h_gpsnap.get("filename") or "gp-snap-1.0.0-V182.bin"
    latest_gpsnap["sha256"] = h_gpsnap.get("sha256")

    local_gpforge = find_local_gpforge_bin()
    latest_gpforge = {
        "onlineReady": True,
        "localReady": bool(local_gpforge),
        "version": h_gpforge.get("version") or "v38",
        "filename": (local_gpforge["name"] if local_gpforge else h_gpforge.get("filename")),
        "url": h_gpforge.get("url"),
        "size": (local_gpforge["size"] if local_gpforge else h_gpforge.get("size", 0)),
        "sha256": (local_gpforge["sha256"] if local_gpforge else h_gpforge.get("sha256")),
        "discordUrl": GPFORGE_DISCORD_URL,
        "siteUrl": GPFORGE_SITE_URL,
    }

    return {
        "latestMod": latest_mod,
        "latestGpSnap": latest_gpsnap,
        "latestGpForge": latest_gpforge,
        "latestStock": latest_stock,
        "cachedStock": cached_stock[0] if cached_stock else None,
        "modChangelog": mod_info.get("changelog") or "",
    }


def extract_mod_bin_from_html(
    html_path: str,
    nam_records: list[tuple[int, str, bytes]] | None = None,
) -> tuple[bytes, str, dict, int]:
    """Extract embedded FRMW .bin from Goaltoday Custom0.x.html, optionally injecting preserved NAM slots."""
    from .flasher import inspect_frmw_image

    with open(html_path, "r", encoding="utf-8", errors="replace") as f:
        txt = f.read()
    m_fw = re.search(r'<script[^>]*id=["\']firmware-data["\'][^>]*>([\s\S]*?)</script>', txt, re.I)
    if not m_fw:
        raise ValueError(f"{os.path.basename(html_path)} no contiene una imagen embebida 'firmware-data'.")
    raw = bytearray(base64.b64decode(m_fw.group(1).strip()))

    preserved = 0
    if nam_records:
        c_idx = txt.find("const C={")
        if c_idx != -1:
            try:
                cfg, _ = json.JSONDecoder().raw_decode(txt, c_idx + len("const C="))
                bank_off = int(cfg.get("bank", 0))
                rec_bytes = int(cfg.get("recordBytes", 7552))
                max_slots = int(cfg.get("slots", 32))
                if bank_off > 48 and rec_bytes >= 7548 and bank_off + max_slots * rec_bytes <= len(raw):
                    for slot, _, rec_raw in nam_records:
                        if 0 <= slot < max_slots and len(rec_raw) in (7548, rec_bytes):
                            dst = bank_off + slot * rec_bytes
                            raw[dst : dst + rec_bytes] = b"\x00" * rec_bytes
                            raw[dst : dst + len(rec_raw)] = rec_raw
                            preserved += 1
                    # Recompute Valeton 8-bit additive FRMW checksum at offset 14
                    raw[14] = sum(raw[48:]) & 0xFF
            except Exception:
                preserved = 0

    final_bytes = bytes(raw)
    base_name = re.sub(r"\.html$", "", os.path.basename(html_path), flags=re.I)
    bin_name = f"{base_name}_with_NAMs.bin" if preserved > 0 else f"{base_name}.bin"
    img = inspect_frmw_image(final_bytes, bin_name)
    out_path = os.path.join(MOD_DIR, bin_name)
    with open(out_path, "wb") as out_f:
        out_f.write(final_bytes)
    return final_bytes, bin_name, img.summary(), preserved


def fetch_latest_mod_bin(
    device=None,
    preserve_nams: bool = True,
    progress_cb=None,
) -> tuple[bytes, str, dict, int]:
    """Download latest Goaltoday Custom0.x.html (or use cache), preserve NAMs if connected, return verified .bin."""
    ensure_dirs()
    if progress_cb:
        progress_cb("Buscando última versión del Mod Goaltoday en GitHub...")
    cat = get_online_catalog()
    latest = cat.get("latestMod")
    if not latest:
        raise RuntimeError("No se encontró ninguna versión de Goaltoday Mod online ni descargada localmente.")
    html_name = latest["name"]
    html_path = os.path.join(PATCHER_DIR, html_name)
    if not os.path.isfile(html_path):
        if progress_cb:
            progress_cb(f"Descargando {html_name} desde Goaltoday GitHub...")
        download_patcher(html_name)

    nam_records: list[tuple[int, str, bytes]] = []
    if preserve_nams and device is not None and getattr(device, "connected", False) and not getattr(device, "offline_mode", False):
        if device.supports(512):
            if progress_cb:
                progress_cb("Leyendo tus NAMs instalados en la GP-200 para conservarlos...")
            try:
                nam_records = device.read_all_nam_records()
            except Exception:
                nam_records = []

    if progress_cb:
        progress_cb(
            f"Extrayendo y verificando {html_name}"
            + (f" (+ {len(nam_records)} NAMs conservados)..." if nam_records else "...")
        )
    return extract_mod_bin_from_html(html_path, nam_records=nam_records if nam_records else None)


def fetch_latest_stock_bin(progress_cb=None) -> tuple[bytes, str, dict]:
    """Download latest official Valeton GP-200 Stock firmware ZIP from valeton.net and extract verified .bin."""
    from .flasher import inspect_frmw_image

    ensure_dirs()
    if progress_cb:
        progress_cb("Consultando última versión Stock oficial en valeton.net...")
    info = check_valeton_stock_updates()
    latest = info.get("latestStock")
    if not latest:
        # Fallback to local cached verified stock .bin
        local = list_local_firmware()
        for s in local.get("stock", []):
            if s["name"].lower().endswith(".bin") and os.path.isfile(s["path"]):
                with open(s["path"], "rb") as f:
                    raw = f.read()
                img = inspect_frmw_image(raw, s["name"])
                return raw, s["name"], img.summary()
        raise RuntimeError("No se pudo conectar a valeton.net y no hay ningún .bin Stock guardado localmente.")

    ver_clean = re.sub(r"[^A-Za-z0-9._-]", "_", latest["version"])
    cached_name = f"GP-200_Stock_{ver_clean}.bin"
    cached_path = os.path.join(STOCK_DIR, cached_name)
    if os.path.isfile(cached_path):
        with open(cached_path, "rb") as f:
            raw = f.read()
        img = inspect_frmw_image(raw, cached_name)
        return raw, cached_name, img.summary()

    if progress_cb:
        progress_cb(f"Descargando Stock oficial {latest['version']} desde valeton.net...")
    blob = _download_url_follow_redirects(latest["downloadUrl"], timeout=90)
    bin_bytes = None
    if blob[:4] == b"FRMW":
        bin_bytes = blob
    else:
        with zipfile.ZipFile(io.BytesIO(blob)) as zf:
            bin_members = [n for n in zf.namelist() if n.lower().endswith(".bin") and not os.path.basename(n).startswith(".")]
            if not bin_members:
                raise ValueError("El archivo .zip oficial de Valeton no contiene ningún archivo .bin.")
            bin_bytes = zf.read(bin_members[0])

    if progress_cb:
        progress_cb(f"Verificando integridad FRMW de {cached_name}...")
    img = inspect_frmw_image(bin_bytes, cached_name)
    with open(cached_path, "wb") as f:
        f.write(bin_bytes)
    return bin_bytes, cached_name, img.summary()
