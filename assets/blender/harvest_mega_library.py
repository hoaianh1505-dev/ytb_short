"""
Studio v7.0 CC0 3D Mega-Library Harvester (Multi-Threaded)
Collects & organizes 100% FREE CC0 photoreal 3D resources into d:\YTB_SHORT\assets\blender\library\:
  1. ALL 522/522 Poly Haven CC0 3D Photoreal Models (1k glTF + textures)
  2. 50 curated Poly Haven CC0 2K HDRIs (skies, sunsets, city nights, indoors, overcast, studios)
  3. 120 curated Poly Haven CC0 4-Map PBR Textures (concrete, brick, wood, metal, asphalt, gravel, cliff, tiles, fabric, etc.)
  4. Top Kenney.nl CC0 Modular 3D GLB Kits (Nature, City Roads, Suburban, Industrial, Train, Food, Survival)
  5. Rebuilds master searchable ASSET_CATALOG.json with categories, tags & paths!
"""

from __future__ import annotations

import concurrent.futures
import json
import time
import urllib.request
import zipfile
from pathlib import Path

LIB_ROOT = Path(r"d:\YTB_SHORT\assets\blender\library")
PH_ROOT = LIB_ROOT / "polyhaven"
HDRI_DIR = PH_ROOT / "hdri"
TEX_DIR = PH_ROOT / "textures"
MODEL_DIR = PH_ROOT / "models"
KENNEY_GLB_DIR = LIB_ROOT / "kenney_glb_kits"

for d in (HDRI_DIR, TEX_DIR, MODEL_DIR, KENNEY_GLB_DIR):
    d.mkdir(parents=True, exist_ok=True)

HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) YTBShortMegaLib/7.0"}


def fetch_json(url: str, retries: int = 3) -> dict:
    last_err = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=25) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except Exception as exc:
            last_err = exc
            time.sleep(0.8 * (attempt + 1))
    raise RuntimeError(f"Failed JSON {url}: {last_err}")


def download_file(url: str, dest: Path, retries: int = 3) -> bool:
    if dest.exists() and dest.stat().st_size > 512:
        return True
    dest.parent.mkdir(parents=True, exist_ok=True)
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=60) as resp:
                data = resp.read()
            tmp = dest.with_suffix(dest.suffix + ".tmp")
            tmp.write_bytes(data)
            tmp.replace(dest)
            return True
        except Exception:
            time.sleep(0.8 * (attempt + 1))
    return False


def download_model(asset_id: str, res: str = "1k") -> tuple[str, str]:
    mdir = MODEL_DIR / asset_id
    existing = list(mdir.glob("*.gltf")) if mdir.exists() else []
    if existing and existing[0].stat().st_size > 512:
        return (asset_id, "cached")
    try:
        data = fetch_json(f"https://api.polyhaven.com/files/{asset_id}")
        gltf_root = data.get("gltf", {})
        chosen_res = res if res in gltf_root else (next(iter(gltf_root.keys())) if gltf_root else None)
        if not chosen_res:
            return (asset_id, "no_gltf")
        gltf_info = gltf_root[chosen_res].get("gltf")
        if not gltf_info:
            return (asset_id, "no_gltf")
        mdir.mkdir(parents=True, exist_ok=True)
        main_url = gltf_info["url"]
        main_out = mdir / Path(main_url).name
        if not download_file(main_url, main_out):
            return (asset_id, "fail_main")
        for rel_path, inc in gltf_info.get("include", {}).items():
            download_file(inc["url"], mdir / rel_path)
        return (asset_id, "ok")
    except Exception as exc:
        return (asset_id, f"err:{exc}")


def download_hdri(asset_id: str, res: str = "2k") -> tuple[str, str]:
    out = HDRI_DIR / f"{asset_id}_{res}.hdr"
    if out.exists() and out.stat().st_size > 10000:
        return (asset_id, "cached")
    try:
        data = fetch_json(f"https://api.polyhaven.com/files/{asset_id}")
        hroot = data.get("hdri", {})
        chosen_res = res if res in hroot else ("1k" if "1k" in hroot else next(iter(hroot.keys()), None))
        if not chosen_res:
            return (asset_id, "no_hdri")
        fmt = "hdr" if "hdr" in hroot[chosen_res] else next(iter(hroot[chosen_res].keys()))
        url = hroot[chosen_res][fmt]["url"]
        out = HDRI_DIR / f"{asset_id}_{chosen_res}.{fmt}"
        ok = download_file(url, out)
        return (asset_id, "ok" if ok else "fail")
    except Exception as exc:
        return (asset_id, f"err:{exc}")


def download_texture(asset_id: str, res: str = "1k") -> tuple[str, str]:
    tdir = TEX_DIR / asset_id
    manifest = tdir / "manifest.json"
    if manifest.exists() and manifest.stat().st_size > 30:
        return (asset_id, "cached")
    try:
        data = fetch_json(f"https://api.polyhaven.com/files/{asset_id}")
        tdir.mkdir(parents=True, exist_ok=True)
        maps = {}
        for channel in ("Diffuse", "Rough", "nor_gl", "arm", "Displacement"):
            if channel in data and res in data[channel]:
                fmt = "jpg" if "jpg" in data[channel][res] else ("png" if "png" in data[channel][res] else next(iter(data[channel][res].keys())))
                url = data[channel][res][fmt]["url"]
                out = tdir / f"{channel}.{fmt}"
                if download_file(url, out):
                    maps[channel] = str(out)
        if maps:
            manifest.write_text(json.dumps(maps, indent=2), encoding="utf-8")
            return (asset_id, "ok")
        return (asset_id, "empty")
    except Exception as exc:
        return (asset_id, f"err:{exc}")


def pick_diverse(catalog: dict, groups: list[tuple[list[str], int]]) -> list[str]:
    """Pick top downloaded assets matching each keyword group."""
    ranked = sorted(catalog.items(), key=lambda kv: kv[1].get("download_count", 0), reverse=True)
    picked: list[str] = []
    seen: set[str] = set()
    for kws, limit in groups:
        cnt = 0
        for aid, meta in ranked:
            if aid in seen:
                continue
            hay = (aid + " " + meta.get("name", "") + " " + " ".join(meta.get("tags", [])) + " " + " ".join(meta.get("categories", []))).lower()
            if all(k in hay for k in kws):
                picked.append(aid)
                seen.add(aid)
                cnt += 1
                if cnt >= limit:
                    break
    return picked


def harvest_kenney_kits():
    """Download curated Kenney CC0 3D modular kits (GLB models inside zip)."""
    kits = [
        ("kenney_nature-kit", "https://kenney.nl/media/pages/assets/nature-kit/1627423886-1677698941/kenney_nature-kit.zip"),
        ("kenney_city-kit-roads", "https://kenney.nl/media/pages/assets/city-kit-roads/2023730689-1677698899/kenney_city-kit-roads.zip"),
        ("kenney_city-kit-suburban", "https://kenney.nl/media/pages/assets/city-kit-suburban/337574383-1677698902/kenney_city-kit-suburban.zip"),
        ("kenney_city-kit-industrial", "https://kenney.nl/media/pages/assets/city-kit-industrial/2322584781-1725365803/kenney_city-kit-industrial.zip"),
        ("kenney_train-kit", "https://kenney.nl/media/pages/assets/train-kit/2026606024-1677698996/kenney_train-kit.zip"),
        ("kenney_food-kit", "https://kenney.nl/media/pages/assets/food-kit/4162541008-1677698916/kenney_food-kit.zip"),
        ("kenney_graveyard-kit", "https://kenney.nl/media/pages/assets/graveyard-kit/1797240140-1677698924/kenney_graveyard-kit.zip"),
    ]
    print(f"\n[4/5] Harvesting {len(kits)} Kenney CC0 3D Modular GLB Kits...")
    for name, url in kits:
        out_dir = KENNEY_GLB_DIR / name
        if out_dir.exists() and any(out_dir.rglob("*.glb")):
            print(f"  [KENNEY] Cached: {name}")
            continue
        zpath = KENNEY_GLB_DIR / f"{name}.zip"
        if download_file(url, zpath):
            try:
                out_dir.mkdir(parents=True, exist_ok=True)
                with zipfile.ZipFile(zpath, "r") as zf:
                    for member in zf.namelist():
                        ml = member.lower()
                        if ml.endswith((".glb", ".png", ".jpg")) and "glb" in ml:
                            zf.extract(member, out_dir)
                zpath.unlink(missing_ok=True)
                cnt = len(list(out_dir.rglob("*.glb")))
                print(f"  [KENNEY] OK: {name} ({cnt} GLB meshes)")
            except Exception as exc:
                print(f"  [KENNEY] Unzip skip {name}: {exc}")
                zpath.unlink(missing_ok=True)
        else:
            print(f"  [KENNEY] URL outdated/skip: {name}")


def rebuild_master_catalog(mod_cat: dict, tex_cat: dict, hdri_cat: dict):
    print("\n[5/5] Rebuilding master searchable ASSET_CATALOG.json...")
    ph_models = {}
    for d in sorted(MODEL_DIR.iterdir()):
        if not d.is_dir():
            continue
        gltfs = list(d.glob("*.gltf"))
        if not gltfs:
            continue
        meta = mod_cat.get(d.name, {})
        ph_models[d.name] = {
            "path": str(gltfs[0]),
            "name": meta.get("name", d.name),
            "categories": meta.get("categories", []),
            "tags": meta.get("tags", []),
        }

    ph_textures = {}
    for d in sorted(TEX_DIR.iterdir()):
        if not d.is_dir():
            continue
        mf = d / "manifest.json"
        if not mf.exists():
            continue
        meta = tex_cat.get(d.name, {})
        ph_textures[d.name] = {
            "dir": str(d),
            "maps": json.loads(mf.read_text(encoding="utf-8")),
            "name": meta.get("name", d.name),
            "categories": meta.get("categories", []),
            "tags": meta.get("tags", []),
        }

    ph_hdris = {}
    for f in sorted(HDRI_DIR.glob("*.hdr")) + sorted(HDRI_DIR.glob("*.exr")):
        base_id = f.stem.rsplit("_", 1)[0]
        meta = hdri_cat.get(base_id, {})
        ph_hdris[base_id] = {
            "path": str(f),
            "name": meta.get("name", base_id),
            "categories": meta.get("categories", []),
            "tags": meta.get("tags", []),
        }

    kenney_glbs = {}
    for p in sorted(KENNEY_GLB_DIR.rglob("*.glb")):
        kit = p.relative_to(KENNEY_GLB_DIR).parts[0]
        kenney_glbs.setdefault(kit, []).append({"name": p.stem, "path": str(p)})

    kq_dir = LIB_ROOT / "kenney_quaternius"
    kq_items = []
    if kq_dir.exists():
        for ext in ("*.fbx", "*.obj", "*.glb"):
            for p in kq_dir.rglob(ext):
                kq_items.append({"name": p.stem, "pack": p.relative_to(kq_dir).parts[0], "path": str(p)})

    catalog = {
        "stats": {
            "polyhaven_models": len(ph_models),
            "polyhaven_textures": len(ph_textures),
            "polyhaven_hdris": len(ph_hdris),
            "kenney_glb_kits": len(kenney_glbs),
            "kenney_glb_meshes": sum(len(v) for v in kenney_glbs.values()),
            "kenney_quaternius_legacy": len(kq_items),
        },
        "polyhaven": {
            "models": ph_models,
            "textures": ph_textures,
            "hdris": ph_hdris,
        },
        "kenney_glb": kenney_glbs,
        "kenney_quaternius": kq_items,
    }
    out_path = LIB_ROOT / "ASSET_CATALOG.json"
    out_path.write_text(json.dumps(catalog, indent=2), encoding="utf-8")
    (PH_ROOT / "index.json").write_text(
        json.dumps(
            {
                "hdri": sorted(ph_hdris.keys()),
                "textures": sorted(ph_textures.keys()),
                "models": sorted(ph_models.keys()),
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    print("[CATALOG SAVED]", out_path)
    print(json.dumps(catalog["stats"], indent=2))


def main():
    t0 = time.time()
    print("=== Studio v7.0 CC0 Mega-Library Harvester ===")
    mod_cat = fetch_json("https://api.polyhaven.com/assets?t=models")
    tex_cat = fetch_json("https://api.polyhaven.com/assets?t=textures")
    hdri_cat = fetch_json("https://api.polyhaven.com/assets?t=hdris")

    # 1. ALL 522 Poly Haven Models (12 parallel workers!)
    all_models = sorted(mod_cat.keys(), key=lambda k: mod_cat[k].get("download_count", 0), reverse=True)
    print(f"\n[1/5] Downloading ALL {len(all_models)} Poly Haven CC0 3D Models (skipping cached)...")
    ok = cached = fail = 0
    with concurrent.futures.ThreadPoolExecutor(max_workers=12) as ex:
        for i, (aid, status) in enumerate(ex.map(download_model, all_models), 1):
            if status == "ok":
                ok += 1
            elif status == "cached":
                cached += 1
            else:
                fail += 1
            if i % 50 == 0 or i == len(all_models):
                print(f"  Models progress: {i}/{len(all_models)} (new={ok}, cached={cached}, skip={fail})")

    # 2. 50 Curated 2K Poly Haven HDRIs covering EVERY RicksClips lighting mood!
    hdri_picks = pick_diverse(
        hdri_cat,
        [
            (["clear", "sky"], 8),
            (["partly", "cloudy"], 8),
            (["sunset"], 6),
            (["sunrise"], 4),
            (["night"], 8),
            (["urban", "night"], 4),
            (["overcast"], 5),
            (["indoor"], 6),
            (["studio"], 4),
            (["industrial"], 4),
            (["nature"], 4),
        ],
    )[:55]
    print(f"\n[2/5] Downloading {len(hdri_picks)} Poly Haven CC0 2K HDRIs...")
    h_ok = h_cached = 0
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
        for aid, status in ex.map(download_hdri, hdri_picks):
            if status == "ok":
                h_ok += 1
            elif status == "cached":
                h_cached += 1
    print(f"  HDRIs done: new={h_ok}, cached={h_cached}")

    # 3. 120 Curated Poly Haven 4-Map PBR Architectural & World Textures!
    tex_picks = pick_diverse(
        tex_cat,
        [
            (["concrete"], 10),
            (["brick"], 10),
            (["plaster"], 8),
            (["wood", "plank"], 10),
            (["wood", "floor"], 6),
            (["tile"], 10),
            (["asphalt"], 8),
            (["cobblestone"], 6),
            (["gravel"], 6),
            (["rock"], 8),
            (["cliff"], 4),
            (["dirt"], 6),
            (["sand"], 4),
            (["grass"], 6),
            (["metal"], 8),
            (["rust"], 6),
            (["roof"], 6),
            (["fabric"], 6),
            (["leather"], 4),
            (["marble"], 4),
            (["bark"], 4),
            (["snow"], 3),
        ],
    )[:125]
    print(f"\n[3/5] Downloading {len(tex_picks)} Poly Haven CC0 4-Map PBR Textures...")
    t_ok = t_cached = 0
    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as ex:
        for i, (aid, status) in enumerate(ex.map(download_texture, tex_picks), 1):
            if status == "ok":
                t_ok += 1
            elif status == "cached":
                t_cached += 1
            if i % 25 == 0 or i == len(tex_picks):
                print(f"  Textures progress: {i}/{len(tex_picks)} (new={t_ok}, cached={t_cached})")

    # 4. Kenney CC0 3D Modular GLB Kits
    harvest_kenney_kits()

    # 5. Rebuild master catalog
    rebuild_master_catalog(mod_cat, tex_cat, hdri_cat)
    print(f"\n=== MEGA-LIBRARY COMPLETE in {time.time() - t0:.1f}s ===")


if __name__ == "__main__":
    main()
