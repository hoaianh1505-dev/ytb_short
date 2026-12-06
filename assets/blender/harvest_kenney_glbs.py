"""
Kenney.nl CC0 3D Modular GLB Kit Harvester (Live Zip URL Resolver)
Downloads & unzips GLB kits for background cityscapes, nature, roads, trains, roller coasters, food & props,
then updates d:\\YTB_SHORT\\assets\\blender\\library\\ASSET_CATALOG.json.
"""

from __future__ import annotations

import json
import re
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(r"d:\YTB_SHORT\assets\blender\library")
OUT = ROOT / "kenney_glb_kits"
OUT.mkdir(parents=True, exist_ok=True)
HDR = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}

SLUGS = [
    "nature-kit",
    "city-kit-roads",
    "city-kit-suburban",
    "city-kit-industrial",
    "train-kit",
    "food-kit",
    "graveyard-kit",
    "retro-urban-kit",
    "coaster-kit",
    "mini-market",
    "survival-kit",
    "building-kit",
    "fantasy-town-kit",
    "castle-kit",
    "pirate-kit",
    "furniture-kit",
    "modular-dungeon-kit",
    "retro-medieval-kit",
]


def main():
    for slug in SLUGS:
        kdir = OUT / f"kenney_{slug}"
        if kdir.exists() and any(kdir.rglob("*.glb")):
            print(f"  [KENNEY] Cached: {slug} ({len(list(kdir.rglob('*.glb')))} GLBs)")
            continue
        try:
            page_url = f"https://kenney.nl/assets/{slug}"
            html = urllib.request.urlopen(urllib.request.Request(page_url, headers=HDR), timeout=15).read().decode("utf-8", "ignore")
            pat = r'https://[^"\'<>\s]+\.zip'
            m = re.search(pat, html)
            if not m:
                print(f"  [KENNEY] No zip link found for {slug}")
                continue
            zurl = m.group(0)
            zpath = OUT / f"{slug}.zip"
            data = urllib.request.urlopen(urllib.request.Request(zurl, headers=HDR), timeout=60).read()
            zpath.write_bytes(data)
            kdir.mkdir(parents=True, exist_ok=True)
            with zipfile.ZipFile(zpath, "r") as zf:
                for mem in zf.namelist():
                    ml = mem.lower()
                    if ml.endswith((".glb", ".png", ".jpg")) and ("glb" in ml or "textures" in ml):
                        zf.extract(mem, kdir)
            zpath.unlink(missing_ok=True)
            cnt = len(list(kdir.rglob("*.glb")))
            print(f"  [KENNEY] OK: {slug} -> {cnt} GLB meshes")
        except Exception as exc:
            print(f"  [KENNEY] Skip {slug}: {exc}")

    # Update master ASSET_CATALOG.json
    cat_p = ROOT / "ASSET_CATALOG.json"
    cat = json.loads(cat_p.read_text(encoding="utf-8"))
    kglbs: dict[str, list[dict]] = {}
    for p in sorted(OUT.rglob("*.glb")):
        kit = p.relative_to(OUT).parts[0]
        kglbs.setdefault(kit, []).append({"name": p.stem, "path": str(p)})
    cat["kenney_glb"] = kglbs
    cat["stats"]["kenney_glb_kits"] = len(kglbs)
    cat["stats"]["kenney_glb_meshes"] = sum(len(v) for v in kglbs.values())
    cat_p.write_text(json.dumps(cat, indent=2), encoding="utf-8")
    print("\n=== UPDATED MASTER ASSET_CATALOG.json STATS ===")
    print(json.dumps(cat["stats"], indent=2))


if __name__ == "__main__":
    main()
