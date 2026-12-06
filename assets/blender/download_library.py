"""
Bulk CC0 Asset Downloader from Poly Haven API (https://api.polyhaven.com).
Downloads & caches:
  - 2K HDRIs (golden hour, overcast dramatic, daylight, studio)
  - 2K PBR Textures (wood planks, forged/rusted metal, rock, mud, cobblestone, brick, asphalt)
  - 3D Models (glTF/GLB props: barrels, rocks, lanterns, crates)
Saved to: d:\\YTB_SHORT\\assets\\blender\\library\\polyhaven\\
"""

from __future__ import annotations

import json
import urllib.request
from pathlib import Path

LIB_DIR = Path(r"d:\YTB_SHORT\assets\blender\library\polyhaven")
HDRI_DIR = LIB_DIR / "hdri"
TEX_DIR = LIB_DIR / "textures"
MODEL_DIR = LIB_DIR / "models"
for d in (HDRI_DIR, TEX_DIR, MODEL_DIR):
    d.mkdir(parents=True, exist_ok=True)

HEADERS = {"User-Agent": "YTBShortBlenderPipeline/2.0 (local-creator)"}


def fetch_json(url: str) -> dict:
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def download_file(url: str, dest: Path) -> bool:
    if dest.exists() and dest.stat().st_size > 2048:
        return True
    dest.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=45) as resp:
        dest.write_bytes(resp.read())
    return True


def pick_assets_by_keywords(catalog: dict, keyword_groups: list[list[str]], limit_per_group: int = 1) -> list[str]:
    picked: list[str] = []
    for kws in keyword_groups:
        count = 0
        for aid, meta in catalog.items():
            if aid in picked:
                continue
            hay = (aid + " " + meta.get("name", "") + " " + " ".join(meta.get("tags", [])) + " " + " ".join(meta.get("categories", []))).lower()
            if all(k in hay for k in kws):
                picked.append(aid)
                count += 1
                if count >= limit_per_group:
                    break
    return picked


def download_hdri(asset_id: str, res: str = "2k"):
    try:
        data = fetch_json(f"https://api.polyhaven.com/files/{asset_id}")
        url = data["hdri"][res]["hdr"]["url"]
        out = HDRI_DIR / f"{asset_id}_{res}.hdr"
        download_file(url, out)
        print(f"  [HDRI] OK: {out.name}")
    except Exception as exc:
        print(f"  [HDRI] Skip {asset_id}: {exc}")


def download_texture(asset_id: str, res: str = "1k"):
    try:
        data = fetch_json(f"https://api.polyhaven.com/files/{asset_id}")
        tdir = TEX_DIR / asset_id
        tdir.mkdir(parents=True, exist_ok=True)
        maps = {}
        for channel in ("Diffuse", "Rough", "nor_gl", "arm"):
            if channel in data and res in data[channel]:
                fmt = "jpg" if "jpg" in data[channel][res] else next(iter(data[channel][res].keys()))
                url = data[channel][res][fmt]["url"]
                out = tdir / f"{channel}.{fmt}"
                download_file(url, out)
                maps[channel] = str(out)
        if maps:
            (tdir / "manifest.json").write_text(json.dumps(maps, indent=2), encoding="utf-8")
            print(f"  [TEX]  OK: {asset_id} ({', '.join(maps.keys())})")
    except Exception as exc:
        print(f"  [TEX]  Skip {asset_id}: {exc}")


def download_model(asset_id: str, res: str = "1k"):
    try:
        data = fetch_json(f"https://api.polyhaven.com/files/{asset_id}")
        if "gltf" not in data or res not in data["gltf"]:
            return
        gltf_info = data["gltf"][res]["gltf"]
        mdir = MODEL_DIR / asset_id
        mdir.mkdir(parents=True, exist_ok=True)
        main_url = gltf_info["url"]
        main_out = mdir / Path(main_url).name
        download_file(main_url, main_out)
        for rel_path, inc in gltf_info.get("include", {}).items():
            download_file(inc["url"], mdir / rel_path)
        print(f"  [3D]   OK: {asset_id} -> {main_out.name}")
    except Exception as exc:
        print(f"  [3D]   Skip {asset_id}: {exc}")


def main():
    print("1/3 Downloading Poly Haven CC0 HDRIs (2K)...")
    for hid in ("kiara_1_dawn", "kloofendal_48d_partly_cloudy_puresky", "venice_sunset", "rogland_clear_night", "studio_small_09"):
        download_hdri(hid, res="2k")

    print("2/3 Querying & downloading Poly Haven CC0 PBR Textures (Diffuse + Rough + Normal)...")
    tex_cat = fetch_json("https://api.polyhaven.com/assets?t=textures")
    tex_ids = pick_assets_by_keywords(
        tex_cat,
        [
            ["wood", "plank"],
            ["wood", "bark"],
            ["rust", "metal"],
            ["rock", "moss"],
            ["mud"],
            ["cobblestone"],
            ["brick", "wall"],
            ["asphalt"],
            ["concrete"],
            ["grass"],
        ],
        limit_per_group=1,
    )
    for tid in tex_ids:
        download_texture(tid, res="1k")

    print("3/3 Querying & downloading Poly Haven CC0 3D Models (.gltf)...")
    mod_cat = fetch_json("https://api.polyhaven.com/assets?t=models")
    mod_ids = pick_assets_by_keywords(
        mod_cat,
        [
            ["barrel"],
            ["rock"],
            ["lantern"],
            ["crate"],
            ["boulder"],
            ["cannon"],
            ["chest"],
            ["wooden", "table"],
        ],
        limit_per_group=1,
    )
    for mid in mod_ids:
        download_model(mid, res="1k")

    # Save index manifest for easy Blender lookup
    index = {
        "hdri": [p.name for p in sorted(HDRI_DIR.glob("*.hdr"))],
        "textures": [p.name for p in sorted(TEX_DIR.iterdir()) if p.is_dir()],
        "models": [p.name for p in sorted(MODEL_DIR.iterdir()) if p.is_dir()],
    }
    (LIB_DIR / "index.json").write_text(json.dumps(index, indent=2), encoding="utf-8")
    print("DONE! Poly Haven CC0 library saved to:", LIB_DIR)
    print(json.dumps(index, indent=2))


if __name__ == "__main__":
    main()
