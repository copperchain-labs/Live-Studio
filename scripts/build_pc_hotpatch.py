#!/usr/bin/env python3
"""Build a verified PC Hot-Update ZIP (web/ + refs/data/) for instant 1-click Live Studio updates.

Uses `git ls-files` when inside a repository so locally-excluded or untracked files
are never bundled into public OTA hotpatches.

Usage:
  python3 scripts/build_pc_hotpatch.py [--out /path/to/pc-hotpatch.zip]
"""
import argparse
import hashlib
import json
import os
import subprocess
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXCLUDE_NAMES = frozenset({".DS_Store", "Thumbs.db"})


def _collect_files() -> list[str]:
    try:
        out = subprocess.check_output(
            ["git", "-C", ROOT, "ls-files", "web", "refs/data"],
            text=True,
            stderr=subprocess.DEVNULL,
        )
        rels = [line.strip() for line in out.splitlines() if line.strip()]
        if rels:
            return sorted(r for r in rels if os.path.isfile(os.path.join(ROOT, r)))
    except Exception:
        pass
    rels: list[str] = []
    for rel_root in ("web", os.path.join("refs", "data")):
        abs_root = os.path.join(ROOT, rel_root)
        if not os.path.isdir(abs_root):
            continue
        for dirpath, _dirnames, filenames in os.walk(abs_root):
            filenames.sort()
            for fname in filenames:
                if fname in EXCLUDE_NAMES or fname.endswith((".pyc", ".tmp", ".bak")):
                    continue
                full = os.path.join(dirpath, fname)
                rels.append(os.path.relpath(full, ROOT).replace(os.sep, "/"))
    return sorted(rels)


def build_hotpatch(out_path: str) -> dict:
    with open(os.path.join(ROOT, "version.json"), "r", encoding="utf-8") as f:
        v = json.load(f)
    ver = str(v.get("version") or "2.0.0")
    build = int(v.get("versionCode") or 0)

    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    rels = _collect_files()
    with zipfile.ZipFile(out_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for arc in rels:
            zf.write(os.path.join(ROOT, arc), arc)

    with open(out_path, "rb") as f:
        raw = f.read()
    sha = hashlib.sha256(raw).hexdigest()
    return {
        "version": ver,
        "build": build,
        "url": "https://copperchain-labs.github.io/downloads/pc-hotpatch.zip",
        "sha256": sha,
        "size": len(raw),
        "files": len(rels),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(ROOT, "dist", "pc-hotpatch.zip"))
    args = ap.parse_args()
    meta = build_hotpatch(args.out)
    print(f"Built {args.out} ({meta['files']} files, {meta['size'] / 1024:.1f} KB)")
    print(json.dumps(meta, indent=2))


if __name__ == "__main__":
    main()
