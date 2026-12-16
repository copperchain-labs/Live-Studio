"""Unified Online Preset Cloud meta-search & 1-click .prst/.zip importer.
Aggregates GuitarPatches.com (230+ GP-200 patches), MythicFX.co.uk (27 artist/amp GP-200 packs with studio banners),
and CopperChain Cloud (copperchain-labs.github.io/presets/index.json), plus direct URL import.
"""
from __future__ import annotations

import concurrent.futures
import html
import io
import json
import re
import time
import urllib.parse
import urllib.request
import zipfile

from .netsec import safe_urlopen, validate_public_http_url

UA = "Mozilla/5.0 (X11; Linux x86_64) Live-Studio/1.9.0"
GP_BASE = "https://guitarpatches.com"
MYTHIC_URL = "https://www.mythicfx.co.uk/mfx-patches"
COPPERCHAIN_CLOUD_INDEX = "https://copperchain-labs.github.io/presets/index.json"
LIVESTAGE_CLOUD_INDEX = COPPERCHAIN_CLOUD_INDEX

_CACHE: dict[tuple, tuple[float, dict]] = {}
CACHE_TTL = 300.0


def _http_fetch(url: str, data: bytes | None = None, timeout: int = 16, max_bytes: int = 8 * 1024 * 1024) -> bytes:
    headers = {"User-Agent": UA}
    if data is not None:
        headers["Content-Type"] = "application/x-www-form-urlencoded"
    req = urllib.request.Request(url, data=data, headers=headers)
    return safe_urlopen(req, timeout=timeout, max_bytes=max_bytes)


def _parse_guitarpatches_html(page_html: str, page: int = 1) -> dict:
    presets = []
    card_re = re.compile(r"ID=(\d+)['\"][^>]*>([\s\S]*?)</div>\s*</div>", re.I)
    for m in card_re.finditer(page_html):
        pid = m.group(1)
        block = m.group(2)
        t_m = re.search(r"<h1[^>]*>([\s\S]*?)</h1>", block, re.I)
        a_m = re.search(r"<h2[^>]*>([\s\S]*?)</h2>", block, re.I)
        d_m = re.search(r"<p[^>]*>(\d{4}-\d{2}-\d{2})</p>", block, re.I)
        r_m = re.search(r"Rating:\s*(\d)", block, re.I)
        name = html.unescape(re.sub(r"<[^>]+>", "", t_m.group(1))).strip() if t_m else f"Patch #{pid}"
        artist = html.unescape(re.sub(r"<[^>]+>", "", a_m.group(1))).strip() if a_m else ""
        has_sample = "Sound sample" in block
        desc = (
            f"Patch comunitario estilo {artist} para Valeton GP-200."
            + (" Incluye demo de audio en la web." if has_sample else "")
            if artist and artist.lower() != "desconocido"
            else "Patch comunitario creado por usuarios para Valeton GP-200."
        )
        presets.append(
            {
                "id": f"gp-{pid}",
                "name": name,
                "artist": artist or "Comunidad GP-200",
                "date": d_m.group(1) if d_m else "",
                "rating": int(r_m.group(1)) if r_m else 0,
                "source": "guitarpatches",
                "sourceLabel": "GuitarPatches",
                "image": "",
                "description": desc,
                "pageUrl": f"{GP_BASE}/patches.php?mode=show&unit=GP200&ID={pid}",
                "downloadUrl": f"{GP_BASE}/download.php?unit=GP200&mode=download&ID={pid}",
            }
        )
    seen = set()
    uniq = []
    for p in presets:
        if p["id"] not in seen:
            seen.add(p["id"])
            uniq.append(p)
    page_nums = [int(n) for n in re.findall(r"page=(\d+)", page_html)]
    total_pages = max(page_nums) if page_nums else max(1, page)
    return {"presets": uniq, "page": page, "totalPages": total_pages, "source": "guitarpatches"}


def _fetch_guitarpatches(page: int = 1, query: str = "", sort: str = "date") -> dict:
    if query:
        body = urllib.parse.urlencode({"sstring": query}).encode("utf-8")
        raw = _http_fetch(f"{GP_BASE}/search.php?unit=GP200", data=body)
        res = _parse_guitarpatches_html(raw.decode("utf-8", errors="replace"), page=1)
        res["totalPages"] = 1
        return res
    url = f"{GP_BASE}/patches.php?unit=GP200&sort={sort}&page={page}"
    raw = _http_fetch(url)
    return _parse_guitarpatches_html(raw.decode("utf-8", errors="replace"), page=page)


def _fetch_mythicfx(query: str = "") -> dict:
    cache_key = ("mythicfx_raw_v2",)
    now = time.monotonic()
    hit = _CACHE.get(cache_key)
    if hit and (now - hit[0]) < CACHE_TTL * 2:
        items = hit[1]["presets"]
    else:
        raw = _http_fetch(MYTHIC_URL, timeout=16).decode("utf-8", errors="replace")
        dl_re = re.compile(
            r'href="(https://www\.mythicfx\.co\.uk/_downloads/[A-Za-z0-9]+)"[^>]*class="[^"]*jw-download-content__image[^"]*"[\s\S]*?<h4[^>]*class="jw-download-content__title"[^>]*>([\s\S]*?)</h4>([\s\S]{0,400})',
            re.I,
        )
        matches = list(dl_re.finditer(raw))
        # MythicFX places rows of 1..4 images directly above rows of 1..4 download buttons.
        groups: list[list[re.Match]] = []
        for m in matches:
            if groups and (m.start() - groups[-1][-1].end()) < 3000:
                groups[-1].append(m)
            else:
                groups.append([m])

        items = []
        seen_urls = set()
        prev_end = 0
        for g in groups:
            seg = raw[prev_end : g[0].start()]
            prev_end = g[-1].end()
            # Collect unique base image URLs in document order, collapsing -standard/-high variants
            seen_img_keys: list[str] = []
            img_by_key: dict[str, str] = {}
            for u in re.findall(r"https://primary\.jwwb\.nl/public/[^\s\"',?]+", seg, re.I):
                key = re.sub(r"-(?:high|standard)(\.[a-z0-9]+)$", r"\1", u, flags=re.I)
                if key not in img_by_key:
                    seen_img_keys.append(key)
                    img_by_key[key] = u
                elif "-high." in u.lower():
                    img_by_key[key] = u
            k = len(g)
            chosen_keys = seen_img_keys[-k:] if len(seen_img_keys) >= k else seen_img_keys

            paras = re.findall(r"<p[^>]*>([\s\S]*?)</p>", seg[-3200:], re.I)
            group_desc = ""
            for ptxt in reversed(paras):
                clean_p = html.unescape(re.sub(r"<[^>]+>", " ", ptxt))
                clean_p = re.sub(r"\s+", " ", clean_p).strip()
                if len(clean_p) >= 28 and "cookie" not in clean_p.lower():
                    group_desc = clean_p[:200]
                    break

            for idx, m in enumerate(g):
                dl_url = m.group(1)
                if dl_url in seen_urls:
                    continue
                seen_urls.add(dl_url)
                base_img = img_by_key[chosen_keys[idx]] if idx < len(chosen_keys) else ""
                img_url = f"{base_img}?enable-io=true&width=480" if base_img else ""
                title = html.unescape(re.sub(r"<[^>]+>", "", m.group(2))).strip()
                clean_title = re.sub(r"\s*Zip$", "", title, flags=re.I).strip()
                cnt_m = re.search(r"(\d+)\s+downloads", m.group(3), re.I)
                dls = f"{cnt_m.group(1)} descargas" if cnt_m else "Pack GP-200"
                desc = (
                    group_desc
                    if k == 1 and group_desc
                    else f"Pack de estudio MythicFX inspirado en {clean_title} para Valeton GP-200."
                )
                items.append(
                    {
                        "id": f"mfx-{dl_url.rsplit('/', 1)[-1][:10]}",
                        "name": clean_title,
                        "artist": f"MythicFX · {dls}",
                        "date": "2026",
                        "rating": 5,
                        "source": "mythicfx",
                        "sourceLabel": "MythicFX",
                        "image": img_url,
                        "description": desc,
                        "pageUrl": MYTHIC_URL,
                        "downloadUrl": dl_url,
                    }
                )
        _CACHE[cache_key] = (now, {"presets": items})
    if query:
        ql = query.lower()
        items = [
            x for x in items
            if ql in x["name"].lower() or ql in x["artist"].lower() or ql in x.get("description", "").lower()
        ]
    return {"presets": items, "page": 1, "totalPages": 1, "source": "mythicfx"}


def _fetch_livestage(query: str = "") -> dict:
    try:
        raw = _http_fetch(LIVESTAGE_CLOUD_INDEX, timeout=8)
        data = json.loads(raw.decode("utf-8", errors="replace"))
        items = data.get("presets", data if isinstance(data, list) else [])
        out = []
        for i, x in enumerate(items):
            item = {
                "id": f"ls-{x.get('id', i)}",
                "name": str(x.get("name") or f"Preset {i + 1}"),
                "artist": str(x.get("artist") or x.get("author") or "Live Studio"),
                "date": str(x.get("date") or ""),
                "rating": int(x.get("rating") or 5),
                "source": "livestage",
                "sourceLabel": "Live Studio",
                "image": str(x.get("image") or ""),
                "description": str(x.get("description") or "Preset oficial de Live Studio para Valeton GP-200."),
                "pageUrl": str(x.get("pageUrl") or "https://copperchain-labs.github.io/"),
                "downloadUrl": str(x.get("downloadUrl") or x.get("url") or ""),
            }
            if item["downloadUrl"]:
                out.append(item)
        if query:
            ql = query.lower()
            out = [x for x in out if ql in x["name"].lower() or ql in x["artist"].lower()]
        return {"presets": out, "page": 1, "totalPages": 1, "source": "livestage"}
    except Exception:
        return {"presets": [], "page": 1, "totalPages": 1, "source": "livestage"}


def list_cloud_presets(source: str = "all", page: int = 1, query: str = "", sort: str = "date") -> dict:
    src = (source or "all").strip().lower()
    page = max(1, int(page or 1))
    q = (query or "").strip()
    sort = sort if sort in ("date", "rating", "name", "artist") else "date"

    cache_key = ("v2", src, page, q.lower(), sort)
    now = time.monotonic()
    hit = _CACHE.get(cache_key)
    if hit and (now - hit[0]) < CACHE_TTL:
        return hit[1]

    if src == "guitarpatches":
        res = _fetch_guitarpatches(page=page, query=q, sort=sort)
    elif src == "mythicfx":
        res = _fetch_mythicfx(query=q)
    elif src in ("livestage", "copperchain"):
        res = _fetch_livestage(query=q)
    else:
        gp_items: list[dict] = []
        mfx_items: list[dict] = []
        ls_items: list[dict] = []
        total_pages = 1
        with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
            f_gp = pool.submit(_fetch_guitarpatches, page, q, sort)
            f_mfx = pool.submit(_fetch_mythicfx, q)
            f_ls = pool.submit(_fetch_livestage, q)
            try:
                ls_items = f_ls.result(timeout=8).get("presets", [])
            except Exception:
                pass
            try:
                r_gp = f_gp.result(timeout=16)
                gp_items = r_gp.get("presets", [])
                total_pages = max(total_pages, int(r_gp.get("totalPages", 1)))
            except Exception:
                pass
            try:
                if q or page == 1:
                    mfx_items = f_mfx.result(timeout=16).get("presets", [])
            except Exception:
                pass

        # Interleave visual bannered MythicFX packs with GuitarPatches so Explore looks rich right away
        combined = list(ls_items)
        if sort == "date" and mfx_items and gp_items:
            i = j = 0
            while i < len(mfx_items) or j < len(gp_items):
                if i < len(mfx_items):
                    combined.append(mfx_items[i])
                    i += 1
                if j < len(gp_items):
                    combined.append(gp_items[j])
                    j += 1
        else:
            combined.extend(mfx_items)
            combined.extend(gp_items)
            if sort == "name":
                combined.sort(key=lambda x: x.get("name", "").lower())
            elif sort == "artist":
                combined.sort(key=lambda x: x.get("artist", "").lower())
            elif sort == "rating":
                combined.sort(key=lambda x: (-int(x.get("rating") or 0), not bool(x.get("image")), x.get("name", "").lower()))

        res = {"presets": combined, "page": page, "totalPages": total_pages, "source": "all"}

    _CACHE[cache_key] = (now, res)
    return res


def download_preset_bytes(url: str, suggested_name: str = "cloud_preset.prst") -> tuple[str, bytes]:
    u = validate_public_http_url(url)
    raw = _http_fetch(u, timeout=25, max_bytes=8 * 1024 * 1024)
    if len(raw) < 256 or len(raw) > 8 * 1024 * 1024:
        raise ValueError("Archivo descargado fuera de tamaño válido.")

    if raw[:2] == b"PK":
        with zipfile.ZipFile(io.BytesIO(raw)) as zf:
            prsts = [n for n in zf.namelist() if n.lower().endswith(".prst") and not n.startswith("__MACOSX")]
            if not prsts:
                raise ValueError("El archivo ZIP no contiene ningún preset .prst de GP-200.")
            zi = zf.getinfo(prsts[0])
            if zi.file_size > 256 * 1024:
                raise ValueError("Archivo .prst dentro del ZIP excede el tamaño válido.")
            raw_inner = prsts[0].replace("\\", "/").rsplit("/", 1)[-1]
            fname = re.sub(r"[^A-Za-z0-9._ -]", "_", raw_inner).strip(". ") or "cloud_preset.prst"
            if not fname.lower().endswith(".prst"):
                fname += ".prst"
            raw = zf.read(prsts[0])
            return fname, raw

    if b"TSRP" not in raw[:32]:
        raise ValueError("El archivo descargado no parece un preset .prst válido de Valeton GP-200.")

    clean = re.sub(r"[^A-Za-z0-9._ -]", "_", (suggested_name or "cloud_preset")).strip() or "cloud_preset"
    if not clean.lower().endswith(".prst"):
        clean += ".prst"
    return clean, raw
