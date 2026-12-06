"""
Cinema Graphics Engine for Blender 5.3 (EEVEE on RTX 3050)
Inspired by @segmentzero & @RicksClips3000 visual craft:
  - Real 2K Poly Haven CC0 HDRI lighting + Volumetric distance mist
  - Real Poly Haven CC0 PBR image textures (Diffuse + Roughness + Normal) with seamless BOX projection
  - EEVEE Ray Tracing (real reflections & GI) + 24 samples + AgX Medium High Contrast
  - Compositor Highlight Bloom (FOG_GLOW) for cinematic metallic & glowing highlights
  - One-line 3D asset importer for our local 8,120+ CC0 Kenney / Quaternius / Poly Haven library
  - Dynamic VFX helpers (glowing impact sparks, water splash droplets)
"""

from __future__ import annotations

import json
import math
import random
from pathlib import Path
import bpy

LIB_DIR = Path(r"d:\YTB_SHORT\assets\blender\library")
PH_DIR = LIB_DIR / "polyhaven"
PH_HDRI = PH_DIR / "hdri"
PH_TEX = PH_DIR / "textures"
PH_MODELS = PH_DIR / "models"
KQ_DIR = LIB_DIR / "kenney_quaternius"


def setup_cinema_render(scene: bpy.types.Scene, frames: int, fps: int = 30, samples: int = 24, exposure: float = 0.15):
    """Configure Blender 5.3 EEVEE for sharp, cinematic 9:16 rendering on RTX 3050."""
    scene.render.engine = "BLENDER_EEVEE"
    ee = scene.eevee
    if hasattr(ee, "taa_render_samples"):
        ee.taa_render_samples = samples
    if hasattr(ee, "use_shadows"):
        ee.use_shadows = True
    if hasattr(ee, "use_raytracing"):
        ee.use_raytracing = True
    elif hasattr(ee, "use_ray_tracing"):
        ee.use_ray_tracing = True
    if hasattr(ee, "volumetric_samples"):
        ee.volumetric_samples = 48

    scene.render.resolution_x = 1080
    scene.render.resolution_y = 1920
    scene.render.resolution_percentage = 100
    scene.render.fps = fps
    scene.frame_start = 1
    scene.frame_end = frames

    try:
        scene.view_settings.view_transform = "AgX"
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass
    scene.view_settings.exposure = exposure


def setup_cinema_compositor(scene: bpy.types.Scene, glare_threshold: float = 1.15, glare_size: int = 7):
    """Add subtle cinematic highlight bloom (FOG_GLOW) safely across Blender 5.x compositor API."""
    try:
        scene.use_nodes = True
        nt = getattr(scene, "node_tree", None) or getattr(scene, "compositing_node_group", None)
        if nt is None:
            return
        nodes = nt.nodes
        links = nt.links
        nodes.clear()

        rl = nodes.new("CompositorNodeRLayers")
        glare = nodes.new("CompositorNodeGlare")
        glare.glare_type = "FOG_GLOW"
        glare.quality = "HIGH"
        if hasattr(glare, "threshold"):
            glare.threshold = glare_threshold
        if hasattr(glare, "size"):
            glare.size = glare_size
        if hasattr(glare, "mix"):
            glare.mix = 0.0

        comp = nodes.new("CompositorNodeComposite")
        links.new(rl.outputs["Image"], glare.inputs["Image"])
        links.new(glare.outputs["Image"], comp.inputs["Image"])
    except Exception as exc:
        print(f"[CinemaEngine] Compositor bloom skipped: {exc}")


def setup_cinema_world(
    scene: bpy.types.Scene,
    hdri_keyword: str = "partly_cloudy",
    strength: float = 0.95,
    rotation_z_deg: float = 0.0,
    fog_density: float = 0.0,
    fog_color: tuple[float, float, float, float] = (0.68, 0.78, 0.90, 1.0),
):
    """Load a local 2K Poly Haven HDRI + optional subtle volumetric distance mist."""
    world = bpy.data.worlds.new(f"CinemaWorld_{hdri_keyword}")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = strength
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    # Find matching local HDRI in library/polyhaven/hdri or assets/blender/cache/hdri
    hdr_path = None
    for search_dir in (PH_HDRI, Path(r"d:\YTB_SHORT\assets\blender\cache\hdri")):
        if search_dir.exists():
            for p in sorted(search_dir.glob("*.hdr")):
                if hdri_keyword.lower() in p.name.lower():
                    hdr_path = p
                    break
        if hdr_path:
            break

    if hdr_path is not None:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Rotation"].default_value = (0.0, 0.0, math.radians(rotation_z_deg))
        env = nt.nodes.new("ShaderNodeTexEnvironment")
        env.image = bpy.data.images.load(str(hdr_path), check_existing=True)
        nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
        nt.links.new(mp.outputs["Vector"], env.inputs["Vector"])
        nt.links.new(env.outputs["Color"], bg.inputs["Color"])
    else:
        bg.inputs["Color"].default_value = (0.08, 0.14, 0.24, 1.0)

    if fog_density > 0.0:
        vol = nt.nodes.new("ShaderNodeVolumeScatter")
        vol.inputs["Color"].default_value = fog_color
        vol.inputs["Density"].default_value = fog_density
        vol.inputs["Anisotropy"].default_value = 0.45
        nt.links.new(vol.outputs["Volume"], out.inputs["Volume"])


def load_pbr_material(
    name: str,
    tex_keyword: str,
    scale: float = 1.5,
    tint: tuple[float, float, float, float] | None = None,
    metallic: float = 0.0,
    roughness_mult: float = 1.0,
    normal_strength: float = 1.2,
    fallback_color: tuple[float, float, float, float] = (0.35, 0.22, 0.12, 1.0),
) -> bpy.types.Material:
    """Create a rich PBR material from our local Poly Haven texture library using seamless BOX projection."""
    existing = bpy.data.materials.get(name)
    if existing is not None:
        return existing

    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Metallic"].default_value = metallic

    # Locate texture folder matching keyword
    tdir = None
    if PH_TEX.exists():
        for d in sorted(PH_TEX.iterdir()):
            if d.is_dir() and tex_keyword.lower() in d.name.lower():
                tdir = d
                break

    manifest = {}
    if tdir and (tdir / "manifest.json").exists():
        manifest = json.loads((tdir / "manifest.json").read_text(encoding="utf-8"))

    if not manifest:
        # Procedural fallback with rich multi-scale bump
        bsdf.inputs["Base Color"].default_value = tint or fallback_color
        bsdf.inputs["Roughness"].default_value = min(1.0, 0.45 * roughness_mult)
        tc = nt.nodes.new("ShaderNodeTexCoord")
        ns = nt.nodes.new("ShaderNodeTexNoise")
        ns.inputs["Scale"].default_value = 12.0 * scale
        ns.inputs["Detail"].default_value = 8.0
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = 0.18
        nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
        nt.links.new(ns.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
        return mat

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale, scale, scale)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])

    def _add_img(path_str: str, non_color: bool = False):
        img_node = nt.nodes.new("ShaderNodeTexImage")
        img = bpy.data.images.load(path_str, check_existing=True)
        if non_color:
            img.colorspace_settings.name = "Non-Color"
        img_node.image = img
        img_node.projection = "BOX"
        img_node.projection_blend = 0.25
        nt.links.new(mp.outputs["Vector"], img_node.inputs["Vector"])
        return img_node

    if "Diffuse" in manifest:
        diff = _add_img(manifest["Diffuse"], non_color=False)
        if tint is not None:
            mix = nt.nodes.new("ShaderNodeMix")
            mix.data_type = "RGBA"
            mix.blend_type = "MULTIPLY"
            mix.inputs["Factor"].default_value = 0.45
            mix.inputs[7].default_value = tint
            nt.links.new(diff.outputs["Color"], mix.inputs[6])
            nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
        else:
            nt.links.new(diff.outputs["Color"], bsdf.inputs["Base Color"])

    if "Rough" in manifest:
        rgh = _add_img(manifest["Rough"], non_color=True)
        if abs(roughness_mult - 1.0) > 0.05:
            mnode = nt.nodes.new("ShaderNodeMath")
            mnode.operation = "MULTIPLY"
            mnode.use_clamp = True
            mnode.inputs[1].default_value = roughness_mult
            nt.links.new(rgh.outputs["Color"], mnode.inputs[0])
            nt.links.new(mnode.outputs["Value"], bsdf.inputs["Roughness"])
        else:
            nt.links.new(rgh.outputs["Color"], bsdf.inputs["Roughness"])

    if "nor_gl" in manifest:
        nor = _add_img(manifest["nor_gl"], non_color=True)
        nmap = nt.nodes.new("ShaderNodeNormalMap")
        nmap.inputs["Strength"].default_value = normal_strength
        nt.links.new(nor.outputs["Color"], nmap.inputs["Color"])
        nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])

    return mat


def find_library_model(keyword: str) -> Path | None:
    """Search our local CC0 3D model library (Poly Haven + Kenney + Quaternius) for a .glb/.gltf/.obj/.fbx file."""
    for base in (PH_MODELS, KQ_DIR):
        if not base.exists():
            continue
        for ext in ("*.glb", "*.gltf", "*.fbx", "*.obj"):
            for p in base.rglob(ext):
                if keyword.lower() in p.name.lower() or keyword.lower() in p.parent.name.lower():
                    return p
    return None


def import_3d_asset(filepath: Path, name: str, location=(0, 0, 0), rot_deg=(0, 0, 0), scale: float = 1.0) -> bpy.types.Object | None:
    """Import a .glb/.gltf/.fbx/.obj asset wrapped under a clean parent Empty."""
    if filepath is None or not filepath.exists():
        return None
    before = set(bpy.data.objects)
    ext = filepath.suffix.lower()
    if ext in (".glb", ".gltf"):
        bpy.ops.import_scene.gltf(filepath=str(filepath))
    elif ext == ".fbx":
        bpy.ops.import_scene.fbx(filepath=str(filepath))
    elif ext == ".obj":
        bpy.ops.wm.obj_import(filepath=str(filepath))
    else:
        return None

    new_objs = [o for o in bpy.data.objects if o not in before]
    root = bpy.data.objects.new(name, None)
    root.location = location
    root.rotation_euler = tuple(math.radians(a) for a in rot_deg)
    root.scale = (scale, scale, scale)
    bpy.context.collection.objects.link(root)

    for o in new_objs:
        if o.parent is None:
            o.parent = root
    return root


def add_glowing_sparks(
    origin: tuple[float, float, float],
    start_frame: int,
    end_frame: int,
    count: int = 24,
    spread: float = 2.4,
    color=(1.0, 0.72, 0.18, 1.0),
    seed: int = 42,
):
    """Add @segmentzero-style glowing golden impact sparks streaking through 3D space!"""
    mat = bpy.data.materials.get("VFX_Spark_Gold")
    if mat is None:
        mat = bpy.data.materials.new("VFX_Spark_Gold")
        mat.use_nodes = True
        nt = mat.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        emit = nt.nodes.new("ShaderNodeEmission")
        emit.inputs["Color"].default_value = color
        emit.inputs["Strength"].default_value = 18.0
        nt.links.new(emit.outputs["Emission"], out.inputs["Surface"])

    rng = random.Random(seed)
    ox, oy, oz = origin
    for i in range(count):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=origin)
        sp = bpy.context.active_object
        sp.name = f"Spark_{seed}_{i}"
        sp.scale = (rng.uniform(0.18, 0.45), 0.018, 0.018)
        sp.data.materials.append(mat)

        dx = rng.uniform(-spread, spread)
        dy = rng.uniform(-spread * 0.5, spread * 0.5)
        dz = rng.uniform(0.2, spread * 0.95)
        pitch = math.atan2(dz, max(0.1, abs(dx)))
        yaw = math.atan2(dy, dx)
        sp.rotation_euler = (0.0, -pitch, yaw)

        f0 = start_frame + rng.randint(0, max(1, (end_frame - start_frame) // 4))
        f1 = min(end_frame, f0 + rng.randint(8, 22))

        sp.hide_render = True
        sp.keyframe_insert(data_path="hide_render", frame=max(1, f0 - 1))
        sp.hide_render = False
        sp.keyframe_insert(data_path="hide_render", frame=f0)
        sp.location = origin
        sp.keyframe_insert(data_path="location", frame=f0)

        sp.location = (ox + dx, oy + dy, oz + dz)
        sp.keyframe_insert(data_path="location", frame=f1)
        sp.hide_render = True
        sp.keyframe_insert(data_path="hide_render", frame=f1 + 1)
