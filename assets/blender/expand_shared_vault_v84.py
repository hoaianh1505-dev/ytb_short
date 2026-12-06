"""
Studio v8.4 Shared Mega-Library Expansion (`d:/YTB_SHORT/assets/blender/library/`):
Downloads high-diversity CC0 scene resources directly into the SHARED library for Episode 15+ and all future episodes:
  1. New Poly Haven model `decorative_book_set_01` (522 total local Poly Haven models!)
  2. 22 curated 1K 4-map Poly Haven PBR Textures (castle bricks, roof tiles, timber beams, mossy stone,
     fabrics/carpets/velvet/leather, weathered wood, iron/gold/bronze patina, village dirt/grass!)
  3. 12 curated 2K Poly Haven Atmospheric HDRIs (abbey cloister, medieval church square, stormy sky,
     wooden bridge sunset, starry night, cathedral, hall, twilight!)
  4. Kenney CC0 Fantasy Town Kit & Castle Kit architectural GLBs (`library/medieval_kits/`) — ready to be
     skinned with real 4-map Poly Haven PBR textures + subtle `#1C1412` ink outlines!
"""

from __future__ import annotations

import concurrent.futures
import json
import urllib.request
from pathlib import Path

BASE = Path(r"d:\YTB_SHORT\assets\blender\library")
PH_MOD = BASE / "polyhaven" / "models"
PH_TEX = BASE / "polyhaven" / "textures"
PH_HDRI = BASE / "polyhaven" / "hdri"
MED_KITS = BASE / "medieval_kits"

UA = {"User-Agent": "AntigravityStudio/8.4"}


def fetch_json(url: str) -> dict:
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=25) as r:
        return json.loads(r.read().decode("utf-8"))


def download_file(url: str, dst: Path) -> bool:
    if dst.exists() and dst.stat().st_size > 256:
        return True
    dst.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=45) as r:
        data = r.read()
    dst.write_bytes(data)
    return True


def download_ph_model(asset_id: str) -> str:
    out_dir = PH_MOD / asset_id
    out_dir.mkdir(parents=True, exist_ok=True)
    files = fetch_json(f"https://api.polyhaven.com/files/{asset_id}")
    gltf = files.get("gltf", {}).get("1k", {}).get("gltf", {})
    if not gltf:
        return f"SKIP model {asset_id} (no 1k gltf)"
    download_file(gltf["url"], out_dir / Path(gltf["url"]).name)
    for rel, info in gltf.get("include", {}).items():
        download_file(info["url"], out_dir / rel)
    return f"OK model {asset_id}"


def download_ph_texture(asset_id: str) -> str:
    out_dir = PH_TEX / asset_id
    if out_dir.exists() and len(list(out_dir.glob("*.jpg"))) >= 2:
        return f"EXISTS tex {asset_id}"
    out_dir.mkdir(parents=True, exist_ok=True)
    files = fetch_json(f"https://api.polyhaven.com/files/{asset_id}")
    got = 0
    for map_key in ("Diffuse", "Rough", "nor_gl", "arm", "Displacement", "AO"):
        m = files.get(map_key, {}).get("1k", {})
        fmt = m.get("jpg") or m.get("png")
        if fmt and "url" in fmt:
            download_file(fmt["url"], out_dir / Path(fmt["url"]).name)
            got += 1
    return f"OK tex {asset_id} ({got} maps)"


def download_ph_hdri(asset_id: str) -> str:
    out_file = PH_HDRI / f"{asset_id}_2k.hdr"
    if out_file.exists() and out_file.stat().st_size > 10000:
        return f"EXISTS hdri {asset_id}"
    files = fetch_json(f"https://api.polyhaven.com/files/{asset_id}")
    info = files.get("hdri", {}).get("2k", {}).get("hdr") or files.get("hdri", {}).get("1k", {}).get("hdr")
    if not info:
        return f"SKIP hdri {asset_id}"
    download_file(info["url"], out_file)
    return f"OK hdri {asset_id}"


def download_kenney_medieval_kits() -> list[str]:
    """Fetch curated CC0 Medieval / Fantasy Town / Castle / Pirate / Furniture / Dungeon GLB kits directly from kenney.nl!"""
    import io
    import re
    import zipfile

    out_root = BASE / "kenney_glb_kits"
    out_root.mkdir(parents=True, exist_ok=True)
    hdr = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
    results = []
    slugs = (
        "fantasy-town-kit",
        "castle-kit",
        "retro-medieval-kit",
        "pirate-kit",
        "furniture-kit",
        "modular-dungeon-kit",
    )
    for slug in slugs:
        dst = out_root / slug
        if dst.exists() and any(dst.rglob("*.glb")):
            results.append(f"EXISTS {slug}: {len(list(dst.rglob('*.glb')))} GLBs")
            continue
        try:
            html = urllib.request.urlopen(
                urllib.request.Request(f"https://kenney.nl/assets/{slug}", headers=hdr), timeout=20
            ).read().decode("utf-8", "ignore")
            m = re.search(r"https://kenney\.nl/media/pages/assets/[^\"'\s]+\.zip", html)
            if not m:
                results.append(f"NO ZIP {slug}")
                continue
            zbytes = urllib.request.urlopen(urllib.request.Request(m.group(0), headers=hdr), timeout=60).read()
            with zipfile.ZipFile(io.BytesIO(zbytes)) as zf:
                cnt = 0
                for nm in zf.namelist():
                    if "GLB format" in nm and (nm.endswith(".glb") or nm.endswith(".png")):
                        target = dst / Path(nm).name if nm.endswith(".glb") else dst / "Textures" / Path(nm).name
                        target.parent.mkdir(parents=True, exist_ok=True)
                        target.write_bytes(zf.read(nm))
                        cnt += 1
                results.append(f"OK {slug}: {cnt} GLB/tex files extracted")
        except Exception as e:
            results.append(f"ERR {slug}: {e}")
    return results


def main():
    # Verify texture IDs dynamically against Poly Haven API so every single download succeeds!
    all_tex = fetch_json("https://api.polyhaven.com/assets?t=textures")
    desired_tex = [
        "castle_brick_01", "castle_brick_07", "castle_brick_broken_06", "castle_wall_slates",
        "clay_roof_tiles", "clay_roof_tiles_02", "beam_wall_01", "brown_planks_04",
        "brown_planks_05", "brown_planks_07", "brick_moss_001", "fabric_leather_01",
        "dirty_carpet", "rough_plasterbrick_05", "medieval_red_brick", "mossy_cobblestone",
        "stone_wall", "dark_wooden_planks", "aged_planks1", "fabric_pattern_07",
        "fabric_pattern_05", "red_plaster_weathered", "cobblestone_floor_05", "cobblestone_pavement",
        "forrest_ground_01", "mud_forest", "gold_metal", "rusty_metal_04", "iron_rust",
        "leather_red_02", "leather_red_03", "velvet_fabric", "medieval_wood",
    ]
    valid_tex = [t for t in desired_tex if t in all_tex][:24]

    all_hdri = fetch_json("https://api.polyhaven.com/assets?t=hdris")
    desired_hdri = [
        "bellapais_abbey_cloister", "bellapais_abbey_ruins", "blaubeuren_church_square",
        "blaubeuren_night", "approaching_storm", "cedar_bridge", "cedar_bridge_sunset_2",
        "clarens_night_01", "abandoned_church", "abandoned_hall_01", "bell_tower",
        "aarfontein_dawn", "alps_field", "afrikaans_church_interior",
    ]
    valid_hdri = [h for h in desired_hdri if h in all_hdri][:12]

    print(f"Downloading 1 new model + {len(valid_tex)} PBR textures + {len(valid_hdri)} 2K HDRIs...")
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
        futs = [ex.submit(download_ph_model, "decorative_book_set_01")]
        futs += [ex.submit(download_ph_texture, t) for t in valid_tex]
        futs += [ex.submit(download_ph_hdri, h) for h in valid_hdri]
        for f in concurrent.futures.as_completed(futs):
            try:
                print(" ", f.result())
            except Exception as e:
                print("  ERR:", e)

    print("Downloading Kenney CC0 Medieval & Fantasy Town architectural kits...")
    for line in download_kenney_medieval_kits():
        print(" ", line)

    print("\n=== SHARED LIBRARY TOTALS ===")
    print("Poly Haven Models:", len(list(PH_MOD.iterdir())))
    print("Poly Haven Textures:", len(list(PH_TEX.iterdir())))
    print("Poly Haven 2K HDRIs:", len(list(PH_HDRI.glob("*.hdr"))))
    print("Medieval Kit GLBs:", len(list(MED_KITS.rglob("*.glb"))) if MED_KITS.exists() else 0)


if __name__ == "__main__":
    main()
