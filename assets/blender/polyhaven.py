"""
Poly Haven CC0 Asset Fetcher & Blender HDRI/PBR Loader.
Automatically downloads & caches free CC0 HDRIs and PBR textures from https://api.polyhaven.com
with graceful procedural fallback if offline.
"""

from __future__ import annotations

import json
import urllib.request
from pathlib import Path
import bpy

CACHE_DIR = Path(r"d:\YTB_SHORT\assets\blender\cache")
HDRI_DIR = CACHE_DIR / "hdri"
HDRI_DIR.mkdir(parents=True, exist_ok=True)

HEADERS = {"User-Agent": "YTBShortBlenderPipeline/1.0 (local-creator)"}


def download_polyhaven_hdri(asset_id: str, res: str = "1k") -> Path | None:
    """Download and cache a CC0 HDRI (.hdr) from Poly Haven API."""
    out_path = HDRI_DIR / f"{asset_id}_{res}.hdr"
    if out_path.exists() and out_path.stat().st_size > 10_000:
        return out_path
    try:
        req = urllib.request.Request(f"https://api.polyhaven.com/files/{asset_id}", headers=HEADERS)
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        url = data["hdri"][res]["hdr"]["url"]
        dl_req = urllib.request.Request(url, headers=HEADERS)
        with urllib.request.urlopen(dl_req, timeout=30) as resp:
            out_path.write_bytes(resp.read())
        return out_path
    except Exception as exc:
        print(f"[PolyHaven] Fallback (could not fetch HDRI '{asset_id}'): {exc}")
        return None


def apply_hdri_world(
    scene: bpy.types.Scene,
    asset_id: str,
    strength: float = 0.85,
    rotation_z_deg: float = 0.0,
    fallback_color: tuple[float, float, float, float] = (0.06, 0.11, 0.18, 1.0),
) -> None:
    """Apply a real Poly Haven HDRI to the scene World with safe fallback."""
    world = bpy.data.worlds.new(f"World_{asset_id}")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = strength
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    hdr_path = download_polyhaven_hdri(asset_id, res="1k")
    if hdr_path and hdr_path.exists():
        tex_coord = nt.nodes.new("ShaderNodeTexCoord")
        mapping = nt.nodes.new("ShaderNodeMapping")
        mapping.inputs["Rotation"].default_value = (0.0, 0.0, rotation_z_deg * 3.14159265 / 180.0)
        env_tex = nt.nodes.new("ShaderNodeTexEnvironment")
        env_tex.image = bpy.data.images.load(str(hdr_path), check_existing=True)
        nt.links.new(tex_coord.outputs["Generated"], mapping.inputs["Vector"])
        nt.links.new(mapping.outputs["Vector"], env_tex.inputs["Vector"])
        nt.links.new(env_tex.outputs["Color"], bg.inputs["Color"])
    else:
        bg.inputs["Color"].default_value = fallback_color
