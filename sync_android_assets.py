#!/usr/bin/env python3
"""Sync unified mobile UI + full GP-200 effect catalog into android-app/app/src/main/assets/www/."""
import json
import os
import re
import shutil

from gp200.catalog import Mx42Catalog

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
WEB_DIR = os.path.join(BASE_DIR, "web")
DATA_DIR = os.path.join(BASE_DIR, "refs", "data")
ASSETS_WWW = os.path.join(BASE_DIR, "android-app", "app", "src", "main", "assets", "www")

UI_HASH_FILES = ("mobile.html", "pedal-art.js", "gear-info.js", "i18n.js", "nam-converter.js", "songbook.js", "cloud-sync.js", "icon.svg")


def main():
    os.makedirs(ASSETS_WWW, exist_ok=True)
    # 1. Copy mobile.html with relative paths & stripped ?v=... query params for file:///android_asset/www/
    with open(os.path.join(WEB_DIR, "mobile.html"), "r", encoding="utf-8") as f:
        html = f.read()
    html = html.replace('src="/icon.svg"', 'src="icon.svg"').replace('href="/icon.svg"', 'href="icon.svg"')
    html = re.sub(r'src="/?(pedal-art|gear-info|i18n|nam-converter|songbook|cloud-sync)\.js(?:\?[^"]*)?"', r'src="\1.js"', html)
    with open(os.path.join(ASSETS_WWW, "mobile.html"), "w", encoding="utf-8") as f:
        f.write(html)

    # 2. Copy icon.svg, pedal-art.js, gear-info.js, i18n.js and optional assets if present
    for rel_f in ("icon.svg", "pedal-art.js", "gear-info.js", "i18n.js", "nam-converter.js", "songbook.js", "cloud-sync.js", "worship-pack.json"):
        src_p = os.path.join(WEB_DIR, rel_f)
        if os.path.isfile(src_p):
            shutil.copyfile(src_p, os.path.join(ASSETS_WWW, rel_f))

    # 3. Export complete GP-200 catalog + exact UI hash matching app.py /api/mobile/version & build_android_apk.sh
    import hashlib
    ui_h = hashlib.sha256()
    for rel_f in UI_HASH_FILES:
        fp = os.path.join(WEB_DIR, rel_f)
        if os.path.isfile(fp):
            with open(fp, "rb") as f:
                ui_h.update(f.read())
    bundled_hash = ui_h.hexdigest()[:12]

    cat = Mx42Catalog(DATA_DIR)
    cat_json = json.dumps(cat.export_families_summary(), ensure_ascii=False)
    gpf_path = os.path.join(DATA_DIR, "gpforge-catalog.json")
    gpf_json = "null"
    if os.path.isfile(gpf_path):
        with open(gpf_path, "r", encoding="utf-8") as gf:
            gpf_json = json.dumps(json.load(gf), ensure_ascii=False)
    with open(os.path.join(ASSETS_WWW, "catalog.js"), "w", encoding="utf-8") as f:
        f.write(f'window.__BUNDLED_UI_HASH__ = "{bundled_hash}";\n')
        f.write(f"window.__EMBEDDED_CATALOG__ = {cat_json};\n")
        f.write(f"window.__GPFORGE_OVERLAY__ = {gpf_json};\n")

    print(f"Android assets synced -> {ASSETS_WWW} (uiHash={bundled_hash}, catalog.js={len(cat_json)}B, gpforge={len(gpf_json)}B)")


if __name__ == "__main__":
    main()
