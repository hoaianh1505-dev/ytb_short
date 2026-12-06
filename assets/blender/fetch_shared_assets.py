"""
Shared Mega-Library Asset Fetcher (`d:\YTB_SHORT\assets\blender\library\`).
Downloads & extracts CC0 sculpted 3D vehicles (Kenney Car Kit + Khronos photoreal GLBs)
and high-detail props into our shared vault so ALL future episodes reuse them automatically!
"""

from __future__ import annotations

import io
import re
import urllib.request
import zipfile
from pathlib import Path

LIB_ROOT = Path(r"d:\YTB_SHORT\assets\blender\library")
VEH_DIR = LIB_ROOT / "vehicles"
KENNEY_CARS = VEH_DIR / "kenney_cars"
PHOTOREAL_VEH = VEH_DIR / "photoreal_glb"
KENNEY_CARS.mkdir(parents=True, exist_ok=True)
PHOTOREAL_VEH.mkdir(parents=True, exist_ok=True)

HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}


def fetch_kenney_car_kit():
    out_root = LIB_ROOT / "kenney_glb_kits"
    total = 0
    for slug in ("car-kit", "furniture-kit", "city-kit-commercial", "mini-market"):
        target = KENNEY_CARS if slug == "car-kit" else (out_root / f"kenney_{slug}")
        target.mkdir(parents=True, exist_ok=True)
        if any(target.rglob("*.glb")):
            c = len(list(target.rglob("*.glb")))
            print(f"[CACHED] {slug}: {c} GLBs")
            total += c
            continue
        try:
            html = urllib.request.urlopen(
                urllib.request.Request(f"https://kenney.nl/assets/{slug}", headers=HEADERS), timeout=20
            ).read().decode("utf-8", "ignore")
            urls = re.findall(r'(?:https://[^"\'<>\s]+|/[^"\'<>\s]+)\.zip', html)
            if not urls:
                print(f"[WARN] No zip link found for {slug}")
                continue
            zurl = urls[0] if urls[0].startswith("http") else f"https://kenney.nl{urls[0]}"
            raw = urllib.request.urlopen(urllib.request.Request(zurl, headers=HEADERS), timeout=45).read()
            cnt = 0
            with zipfile.ZipFile(io.BytesIO(raw)) as zf:
                for info in zf.infolist():
                    if info.filename.lower().endswith(".glb"):
                        (target / Path(info.filename).name).write_bytes(zf.read(info.filename))
                        cnt += 1
            print(f"[OK] Downloaded {slug}: {cnt} real CC0 GLBs -> {target}")
            total += cnt
        except Exception as exc:
            print(f"[WARN] {slug}: {exc}")
    return total


def fetch_photoreal_glbs():
    """Download high-detail CC0/open photoreal vehicle & hero GLBs from Khronos glTF-Sample-Assets."""
    items = {
        "toy_car_photoreal.glb": "https://raw.githubusercontent.com/KhronosGroup/glTF-Sample-Assets/main/Models/ToyCar/glTF-Binary/ToyCar.glb",
        "cesium_milk_truck.glb": "https://raw.githubusercontent.com/KhronosGroup/glTF-Sample-Assets/main/Models/CesiumMilkTruck/glTF-Binary/CesiumMilkTruck.glb",
        "antique_camera.glb": "https://raw.githubusercontent.com/KhronosGroup/glTF-Sample-Assets/main/Models/AntiqueCamera/glTF-Binary/AntiqueCamera.glb",
        "damaged_helmet.glb": "https://raw.githubusercontent.com/KhronosGroup/glTF-Sample-Assets/main/Models/DamagedHelmet/glTF-Binary/DamagedHelmet.glb",
        "boom_box_photoreal.glb": "https://raw.githubusercontent.com/KhronosGroup/glTF-Sample-Assets/main/Models/BoomBox/glTF-Binary/BoomBox.glb",
    }
    ok = 0
    for fname, url in items.items():
        dest = PHOTOREAL_VEH / fname
        if dest.exists() and dest.stat().st_size > 10_000:
            ok += 1
            continue
        try:
            raw = urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS), timeout=40).read()
            dest.write_bytes(raw)
            print(f"[OK] Downloaded {fname} ({len(raw) / 1024:.0f} KB)")
            ok += 1
        except Exception as exc:
            print(f"[WARN] Skip {fname}: {exc}")
    return ok


if __name__ == "__main__":
    c1 = fetch_kenney_car_kit()
    c2 = fetch_photoreal_glbs()
    print(f"\n[SHARED VAULT READY] kenney_cars={c1} GLBs, photoreal_glb={c2} GLBs")
    print("Vehicles available:", sorted(p.name for p in KENNEY_CARS.glob("*.glb"))[:20])
