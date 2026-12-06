"""
Studio v6.5 Ultra — Cinema PBR + 2.5D Toon Hybrid Engine for Blender 5.3 (RTX 3050)
Permanent Upgrade combining:
  1. EEVEE Raytracing (GI + Real Reflections + Volumetric Fog + Motion Blur) + AgX High Contrast
  2. Cycles OptiX GPU + OpenImageDenoise mode for poster-grade 9:16 Thumbnails & hero Macros
  3. Procedural 4-Map PBR Material Suite:
       - `make_raindrop_glass`: wet rain-streaked glass with Voronoi droplets & neon refraction
       - `make_wet_asphalt`: puddle-reflective dark road with multi-scale bump & clearcoat
       - `make_brushed_metal`: anisotropic-feel brushed steel/aluminum for handrails, doors, panels
       - `make_stitched_leather`: ribbed/worn leather seats with micro-grain normal & sheen
       - `make_pbr_ultra`: general high-detail PBR with procedural roughness + micro-bump + bevel edge feel
  4. Crisp 2.5D Inverted-Hull Toon Outline helper (`add_toon_outline`) for Midnight Hoodie Kid
  5. Real Camera Depth-of-Field (`setup_camera_dof`) & Blender 5.3-safe Compositor (`setup_ultra_compositor`)
"""

from __future__ import annotations

import bpy
from mathutils import Vector


def setup_ultra_render(
    scene: bpy.types.Scene,
    mode: str = "eevee",
    frames: int = 1,
    fps: int = 30,
    samples: int = 32,
    exposure: float = 0.25,
    motion_blur: bool = True,
):
    """Configure Blender 5.3 for Studio v6.5 Ultra 9:16 vertical cinema rendering."""
    scene.render.resolution_x = 1080
    scene.render.resolution_y = 1920
    scene.render.resolution_percentage = 100
    scene.render.fps = fps
    scene.frame_start = 1
    scene.frame_end = max(1, frames)

    if mode == "cycles_optix":
        scene.render.engine = "CYCLES"
        scene.cycles.samples = max(32, samples)
        scene.cycles.use_denoising = True
        try:
            scene.cycles.denoiser = "OPENIMAGEDENOISE"
        except Exception:
            pass
        # Enable RTX 3050 GPU (CUDA first for broad driver compatibility, then OPTIX)
        try:
            prefs = bpy.context.preferences.addons["cycles"].preferences
            for backend in ("CUDA", "OPTIX"):
                try:
                    prefs.compute_device_type = backend
                    prefs.get_devices()
                    gpus = [d for d in prefs.devices if d.type == backend]
                    if gpus:
                        for d in prefs.devices:
                            d.use = d.type == backend
                        scene.cycles.device = "GPU"
                        print(f"[Studio v6.5 Ultra] Cycles GPU enabled ({backend}: {gpus[0].name})")
                        break
                except Exception:
                    continue
        except Exception as exc:
            print(f"[Studio v6.5 Ultra] Cycles GPU fallback to CPU: {exc}")
    else:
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
            ee.volumetric_samples = 64
        if hasattr(ee, "use_volumetric_shadows"):
            ee.use_volumetric_shadows = True

    scene.render.use_motion_blur = motion_blur
    if motion_blur:
        scene.render.motion_blur_shutter = 0.35

    try:
        scene.view_settings.view_transform = "AgX"
        scene.view_settings.look = "AgX - High Contrast"
    except Exception:
        try:
            scene.view_settings.look = "AgX - Medium High Contrast"
        except Exception:
            pass
    scene.view_settings.exposure = exposure


def setup_ultra_world(
    scene: bpy.types.Scene,
    bg_color: tuple[float, float, float, float] = (0.015, 0.028, 0.055, 1.0),
    bg_strength: float = 0.85,
    fog_density: float = 0.022,
    fog_color: tuple[float, float, float, float] = (0.06, 0.11, 0.18, 1.0),
    fog_anisotropy: float = 0.55,
):
    """Create a rich dark-cinema world with optional volumetric atmosphere for light shafts."""
    world = bpy.data.worlds.new("StudioV65_World")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Color"].default_value = bg_color
    bg.inputs["Strength"].default_value = bg_strength
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    if fog_density > 0.0:
        vol = nt.nodes.new("ShaderNodeVolumeScatter")
        vol.inputs["Color"].default_value = fog_color
        vol.inputs["Density"].default_value = fog_density
        vol.inputs["Anisotropy"].default_value = fog_anisotropy
        nt.links.new(vol.outputs["Volume"], out.inputs["Volume"])
    return world


def setup_ultra_compositor(scene: bpy.types.Scene, glare_threshold: float = 1.05, dispersion: float = 0.0):
    """Blender 5.3-safe Compositor with Fog Glow bloom + optional chromatic dispersion."""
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
            glare.size = 7
        if hasattr(glare, "mix"):
            glare.mix = 0.0

        comp = nodes.new("CompositorNodeComposite")
        links.new(rl.outputs["Image"], glare.inputs["Image"])
        if dispersion > 0.0:
            lens = nodes.new("CompositorNodeLensdist")
            lens.use_fit = True
            lens.inputs["Dispersion"].default_value = dispersion
            links.new(glare.outputs["Image"], lens.inputs["Image"])
            links.new(lens.outputs["Image"], comp.inputs["Image"])
        else:
            links.new(glare.outputs["Image"], comp.inputs["Image"])
    except Exception as exc:
        print(f"[Studio v6.5 Ultra] Compositor skipped: {exc}")


# ---------------------------------------------------------------------------
# Procedural 4-Map Cinema PBR Material Suite
# ---------------------------------------------------------------------------
def make_brushed_metal(
    name: str,
    color: tuple[float, float, float, float] = (0.58, 0.62, 0.68, 1.0),
    roughness: float = 0.24,
    metallic: float = 0.92,
) -> bpy.types.Material:
    mat = bpy.data.materials.get(name)
    if mat:
        return mat
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = color
    bsdf.inputs["Metallic"].default_value = metallic

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.0, 28.0, 1.0)
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 16.0
    noise.inputs["Detail"].default_value = 8.0
    noise.inputs["Roughness"].default_value = 0.7

    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = max(0.06, roughness - 0.1)
    mr.inputs["To Max"].default_value = min(0.7, roughness + 0.16)

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.08
    bump.inputs["Distance"].default_value = 0.005

    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_stitched_leather(
    name: str,
    color: tuple[float, float, float, float] = (0.42, 0.04, 0.06, 1.0),
    roughness: float = 0.38,
) -> bpy.types.Material:
    mat = bpy.data.materials.get(name)
    if mat:
        return mat
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = color
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.25
        bsdf.inputs["Coat Roughness"].default_value = 0.22

    tc = nt.nodes.new("ShaderNodeTexCoord")
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 65.0
    vor.feature = "F1"

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 8.0
    noise.inputs["Detail"].default_value = 6.0

    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = max(0.15, roughness - 0.14)
    mr.inputs["To Max"].default_value = min(0.75, roughness + 0.18)

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.22
    bump.inputs["Distance"].default_value = 0.008

    nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])
    nt.links.new(vor.outputs["Distance"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_wet_asphalt(
    name: str = "UltraWetAsphalt",
    color: tuple[float, float, float, float] = (0.04, 0.048, 0.065, 1.0),
) -> bpy.types.Material:
    mat = bpy.data.materials.get(name)
    if mat:
        return mat
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = color
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.75
        bsdf.inputs["Coat Roughness"].default_value = 0.06

    tc = nt.nodes.new("ShaderNodeTexCoord")
    # Puddle mask (low-frequency noise -> glossy puddles vs rougher wet floor)
    puddle = nt.nodes.new("ShaderNodeTexNoise")
    puddle.inputs["Scale"].default_value = 1.6
    puddle.inputs["Detail"].default_value = 5.0
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = 0.35
    mr.inputs["From Max"].default_value = 0.65
    mr.inputs["To Min"].default_value = 0.04
    mr.inputs["To Max"].default_value = 0.42

    # Fine grit bump
    grit = nt.nodes.new("ShaderNodeTexNoise")
    grit.inputs["Scale"].default_value = 48.0
    grit.inputs["Detail"].default_value = 8.0
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.14
    bump.inputs["Distance"].default_value = 0.01

    nt.links.new(tc.outputs["Object"], puddle.inputs["Vector"])
    nt.links.new(tc.outputs["Object"], grit.inputs["Vector"])
    nt.links.new(puddle.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])
    nt.links.new(grit.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_raindrop_glass(name: str = "UltraRainGlass") -> bpy.types.Material:
    """Wet glass with Voronoi raindrops & subtle streak bump for realistic neon refraction."""
    mat = bpy.data.materials.get(name)
    if mat:
        return mat
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.78, 0.88, 0.98, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.08
    bsdf.inputs["IOR"].default_value = 1.48
    if "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = 0.88
    bsdf.inputs["Alpha"].default_value = 0.32
    if hasattr(mat, "blend_method"):
        mat.blend_method = "BLEND"

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.8, 1.0, 0.65)
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 26.0
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = 0.0
    mr.inputs["From Max"].default_value = 0.24
    mr.inputs["To Min"].default_value = 1.0
    mr.inputs["To Max"].default_value = 0.0
    mr.clamp = True

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.45
    bump.inputs["Distance"].default_value = 0.02

    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], vor.inputs["Vector"])
    nt.links.new(vor.outputs["Distance"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_mirror_mat(name: str = "UltraMirror") -> bpy.types.Material:
    mat = bpy.data.materials.get(name)
    if mat:
        return mat
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.94, 0.96, 0.99, 1.0)
    bsdf.inputs["Metallic"].default_value = 1.0
    bsdf.inputs["Roughness"].default_value = 0.02
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def add_toon_outline(
    obj: bpy.types.Object,
    thickness: float = 0.012,
    color: tuple[float, float, float, float] = (0.03, 0.02, 0.04, 1.0),
):
    """Apply a crisp 2.5D Inverted-Hull Solidify ink outline to any mesh object."""
    if obj.type != "MESH":
        return
    ink_name = "UltraToonInk"
    ink_mat = bpy.data.materials.get(ink_name)
    if ink_mat is None:
        ink_mat = bpy.data.materials.new(ink_name)
        ink_mat.use_nodes = True
        nt = ink_mat.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        em = nt.nodes.new("ShaderNodeEmission")
        em.inputs["Color"].default_value = color
        em.inputs["Strength"].default_value = 0.15
        nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
        ink_mat.use_backface_culling = True

    if ink_mat.name not in [m.name for m in obj.data.materials if m]:
        obj.data.materials.append(ink_mat)
    mat_idx = len(obj.data.materials) - 1

    mod = obj.modifiers.new("ToonOutline", "SOLIDIFY")
    mod.thickness = thickness
    mod.offset = 1.0
    mod.use_flip_normals = True
    mod.material_offset = mat_idx


def setup_camera_dof(cam_obj: bpy.types.Object, target_pos: tuple[float, float, float], fstop: float = 2.4):
    """Point camera at target and enable smooth cinematic Depth of Field."""
    cam_pos = Vector(cam_obj.location)
    tgt = Vector(target_pos)
    direction = tgt - cam_pos
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    cam_obj.data.dof.use_dof = True
    cam_obj.data.dof.focus_distance = direction.length
    cam_obj.data.dof.aperture_fstop = fstop


def animate_cam_dynamic(
    cam_obj: bpy.types.Object,
    f_start: int,
    f_end: int,
    pos0: tuple[float, float, float],
    pos1: tuple[float, float, float],
    look0: tuple[float, float, float],
    look1: tuple[float, float, float],
    lens0: float = 28.0,
    lens1: float | None = None,
    roll_deg: float = 0.0,
    orbit_arc: float = 0.0,
    handheld: float = 0.015,
    shake_at: int | None = None,
    shake_amp: float = 0.06,
    fstop: float = 2.4,
):
    """
    Studio v6.6 Dynamic Cinema Camera:
      - Sweeping curved motion (`orbit_arc` lateral arc so camera never moves in a stiff straight line)
      - Optional Dolly-Zoom (`lens0 -> lens1`) and dramatic Dutch Roll (`roll_deg`)
      - Continuous subtle `handheld` organic drift so NO shot ever feels static or frozen
      - Optional 8-frame impact `shake_at` for slams, scares, and twist stings
    """
    import math
    from mathutils import Quaternion

    cam_obj.rotation_mode = "QUATERNION"
    cam_obj.data.dof.use_dof = True
    cam_obj.data.dof.aperture_fstop = fstop
    l1 = lens1 if lens1 is not None else lens0
    p0, p1 = Vector(pos0), Vector(pos1)
    k0, k1 = Vector(look0), Vector(look1)
    step = 2 if (f_end - f_start) <= 90 else 3
    prev_quat = None

    for fr in range(f_start, f_end + 1, step):
        u = (fr - f_start) / max(1, f_end - f_start)
        # Smootherstep curve for fluid acceleration & landing
        s = u * u * u * (u * (u * 6 - 15) + 10)
        p = p0.lerp(p1, s)
        lk = k0.lerp(k1, s)

        # Curved lateral orbit arc
        if orbit_arc != 0.0:
            arc = math.sin(u * math.pi) * orbit_arc
            p.x += arc

        # Organic handheld micro-drift
        if handheld > 0.0:
            p.x += math.sin(fr * 0.13) * handheld
            p.z += math.cos(fr * 0.17) * handheld * 0.75

        # Optional 8-frame impact shake
        roll_extra = 0.0
        if shake_at is not None and 0 <= (fr - shake_at) < 8:
            d = fr - shake_at
            decay = 1.0 - d / 8.0
            sign = -1.0 if d % 2 else 1.0
            p.x += sign * shake_amp * decay
            p.z += sign * shake_amp * 0.65 * decay
            roll_extra = sign * 3.5 * decay

        cam_obj.location = p
        direction = lk - p
        quat = direction.to_track_quat("-Z", "Y")
        # Apply true local camera-axis Dutch roll via quaternion (zero ±180 Euler flip!)
        roll_rad = math.radians(roll_deg * s + roll_extra)
        if abs(roll_rad) > 1e-5:
            quat = quat @ Quaternion((0.0, 0.0, 1.0), roll_rad)
        if prev_quat is not None and quat.dot(prev_quat) < 0.0:
            quat = -quat
        prev_quat = quat.copy()

        cam_obj.rotation_quaternion = quat
        cam_obj.data.lens = lens0 + (l1 - lens0) * s
        cam_obj.data.dof.focus_distance = max(0.25, direction.length)

        cam_obj.keyframe_insert("location", frame=fr)
        cam_obj.keyframe_insert("rotation_quaternion", frame=fr)
        cam_obj.data.keyframe_insert("lens", frame=fr)
        cam_obj.data.dof.keyframe_insert("focus_distance", frame=fr)


def import_polyhaven_model(
    model_id: str,
    location: tuple[float, float, float] = (0.0, 0.0, 0.0),
    target_height: float | None = None,
    rotation_z: float = 0.0,
) -> bpy.types.Object | None:
    """One-line importer for our local photoreal CC0 Poly Haven `.gltf` models with auto-grounding & scaling."""
    from pathlib import Path

    mdir = Path(r"d:\YTB_SHORT\assets\blender\library\polyhaven\models") / model_id
    gltfs = sorted(mdir.glob("*.gltf")) + sorted(mdir.glob("*.glb"))
    if not gltfs:
        print(f"[Studio v6.5 Ultra] Model not found locally: {model_id}")
        return None

    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(gltfs[0]))
    imported = [o for o in bpy.data.objects if o not in before]
    if not imported:
        return None

    parent = bpy.data.objects.new(f"PH_{model_id}", None)
    bpy.context.collection.objects.link(parent)
    for o in imported:
        if o.parent is None:
            o.parent = parent

    bpy.context.view_layer.update()
    meshes = [o for o in imported if o.type == "MESH"]
    if meshes:
        zs = [v.z for m in meshes for v in (m.matrix_world @ Vector(c) for c in m.bound_box)]
        min_z, max_z = min(zs), max(zs)
        h = max(1e-4, max_z - min_z)
        s = (target_height / h) if target_height else 1.0
        parent.scale = (s, s, s)
        parent.rotation_euler.z = rotation_z
        parent.location = (location[0], location[1], location[2] - min_z * s)
    else:
        parent.location = location
        parent.rotation_euler.z = rotation_z
    return parent


def import_asset(
    keyword: str,
    location: tuple[float, float, float] = (0.0, 0.0, 0.0),
    target_height: float | None = None,
    rotation_z: float = 0.0,
) -> bpy.types.Object | None:
    """Universal 1-line importer searching `ASSET_CATALOG.json` (522 Poly Haven PBR models first, then Kenney GLB kits, then legacy packs)."""
    import json
    from pathlib import Path

    cat_path = Path(r"d:\YTB_SHORT\assets\blender\library\ASSET_CATALOG.json")
    if not cat_path.exists():
        return import_polyhaven_model(keyword, location, target_height, rotation_z)

    cat = json.loads(cat_path.read_text(encoding="utf-8"))
    kw = keyword.lower()

    # 1. Exact, substring, or tag match in ALL 522 photoreal Poly Haven PBR models
    ph_block = cat.get("polyhaven", {})
    ph_models = ph_block.get("models", ph_block) if isinstance(ph_block, dict) else {}
    for mid, meta in ph_models.items():
        hay = mid.lower()
        if isinstance(meta, dict):
            hay += " " + meta.get("name", "").lower() + " " + " ".join(meta.get("tags", [])).lower()
        if kw == mid.lower() or kw in hay:
            return import_polyhaven_model(mid, location, target_height, rotation_z)

    # 2. Match in Kenney modular GLB kits (great for background city/nature/roads/trains)
    glb_matches = []
    for kit, items in cat.get("kenney_glb", {}).items():
        for item in items:
            if kw in item["name"].lower() or kw in kit.lower():
                glb_matches.append(item)
    if glb_matches:
        glb_matches.sort(key=lambda m: len(m["name"]))
        fpath = glb_matches[0]["path"]
        ext = ".glb"
        match_name = glb_matches[0]["name"]
    else:
        # 3. Legacy Kenney / Quaternius fallback
        matches = [m for m in cat.get("kenney_quaternius", []) if kw in m["name"].lower() or kw in m["path"].lower()]
        if not matches:
            print(f"[Studio v7.0] No asset found matching '{keyword}'")
            return None
        matches.sort(key=lambda m: (0 if Path(m["path"]).suffix.lower() in (".glb", ".gltf") else 1 if Path(m["path"]).suffix.lower() == ".fbx" else 2, len(m["name"])))
        fpath = matches[0]["path"]
        ext = Path(fpath).suffix.lower()
        match_name = matches[0]["name"]

    before = set(bpy.data.objects)
    if ext in (".glb", ".gltf"):
        bpy.ops.import_scene.gltf(filepath=fpath)
    elif ext == ".fbx":
        bpy.ops.import_scene.fbx(filepath=fpath)
    elif ext == ".obj":
        bpy.ops.wm.obj_import(filepath=fpath)
    imported = [o for o in bpy.data.objects if o not in before]
    if not imported:
        return None

    parent = bpy.data.objects.new(f"Asset_{match_name}", None)
    bpy.context.collection.objects.link(parent)
    for o in imported:
        if o.parent is None:
            o.parent = parent

    bpy.context.view_layer.update()
    meshes = [o for o in imported if o.type == "MESH"]
    if meshes:
        zs = [v.z for m in meshes for v in (m.matrix_world @ Vector(c) for c in m.bound_box)]
        min_z, max_z = min(zs), max(zs)
        h = max(1e-4, max_z - min_z)
        s = (target_height / h) if target_height else 1.0
        parent.scale = (s, s, s)
        parent.rotation_euler.z = rotation_z
        parent.location = (location[0], location[1], location[2] - min_z * s)
    else:
        parent.location = location
        parent.rotation_euler.z = rotation_z
    return parent


# ---------------------------------------------------------------------------
# Studio v7.0 — @RicksClips3000 World-Alive Engine Upgrades
#   1. setup_hdri_sky(): Real 2K Poly Haven CC0 HDRI skies + volumetric sunbeam atmosphere
#   2. load_pbr_texture(): Real 4-Map Poly Haven PBR materials (Box UV mapping + tint support)
#   3. add_sunbeam_window(): Dramatic volumetric god-ray Spot/Sun shafts through windows
# ---------------------------------------------------------------------------
def setup_hdri_sky(
    scene: bpy.types.Scene,
    hdri_keyword: str = "partly_cloudy",
    strength: float = 1.15,
    rotation_z_deg: float = 0.0,
    fog_density: float = 0.008,
    fog_color: tuple[float, float, float, float] = (0.72, 0.82, 0.96, 1.0),
    fog_anisotropy: float = 0.62,
):
    """Load a real 2K Poly Haven CC0 HDRI sky from our local Mega-Library with optional volumetric haze."""
    import math
    from pathlib import Path

    hdri_dir = Path(r"d:\YTB_SHORT\assets\blender\library\polyhaven\hdri")
    files = sorted(hdri_dir.glob("*.hdr")) + sorted(hdri_dir.glob("*.exr"))
    kw = hdri_keyword.lower()
    chosen = None
    for f in files:
        if kw in f.stem.lower():
            chosen = f
            break
    if chosen is None and files:
        chosen = files[0]
    if chosen is None:
        return setup_ultra_world(scene, fog_density=fog_density, fog_color=fog_color)

    world = bpy.data.worlds.new(f"StudioV7_HDRI_{chosen.stem}")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = strength

    env = nt.nodes.new("ShaderNodeTexEnvironment")
    env.image = bpy.data.images.load(str(chosen), check_existing=True)

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Rotation"].default_value = (0.0, 0.0, math.radians(rotation_z_deg))

    nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], env.inputs["Vector"])
    nt.links.new(env.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    if fog_density > 0.0:
        vol = nt.nodes.new("ShaderNodeVolumeScatter")
        vol.inputs["Color"].default_value = fog_color
        vol.inputs["Density"].default_value = fog_density
        vol.inputs["Anisotropy"].default_value = fog_anisotropy
        nt.links.new(vol.outputs["Volume"], out.inputs["Volume"])
    print(f"[Studio v7.0] HDRI Sky loaded: {chosen.name} (strength={strength}, fog={fog_density})")
    return world


def load_pbr_texture(
    name: str,
    tex_keyword: str,
    uv_scale: float = 2.0,
    tint: tuple[float, float, float, float] | None = None,
    tint_factor: float = 0.55,
    roughness_mult: float = 1.0,
    normal_strength: float = 0.65,
) -> bpy.types.Material:
    """
    One-line 4-Map Poly Haven CC0 PBR material loader (Diffuse + Rough + Normal_GL) with
    automatic Object/Box projection (zero UV stretching on walls/floors/cliffs!) + optional color tint.
    """
    import json
    from pathlib import Path

    existing = bpy.data.materials.get(name)
    if existing:
        return existing

    tex_root = Path(r"d:\YTB_SHORT\assets\blender\library\polyhaven\textures")
    kw = tex_keyword.lower()
    chosen_dir = None
    if (tex_root / tex_keyword / "manifest.json").exists():
        chosen_dir = tex_root / tex_keyword
    else:
        for d in sorted(tex_root.iterdir()):
            if d.is_dir() and (d / "manifest.json").exists() and kw in d.name.lower():
                chosen_dir = d
                break

    if chosen_dir is None:
        print(f"[Studio v7.0] PBR texture not found for '{tex_keyword}', using fallback.")
        return make_pbr_ultra(name, color=tint or (0.5, 0.5, 0.5, 1.0))

    maps = json.loads((chosen_dir / "manifest.json").read_text(encoding="utf-8"))
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (uv_scale, uv_scale, uv_scale)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])

    def _add_img(path_str: str, non_color: bool = False):
        node = nt.nodes.new("ShaderNodeTexImage")
        img = bpy.data.images.load(path_str, check_existing=True)
        if non_color:
            try:
                img.colorspace_settings.name = "Non-Color"
            except Exception:
                pass
        node.image = img
        node.projection = "BOX"
        node.projection_blend = 0.25
        nt.links.new(mp.outputs["Vector"], node.inputs["Vector"])
        return node

    if "Diffuse" in maps and Path(maps["Diffuse"]).exists():
        diff = _add_img(maps["Diffuse"], non_color=False)
        if tint is not None:
            mix = nt.nodes.new("ShaderNodeMix")
            mix.data_type = "RGBA"
            mix.blend_type = "MULTIPLY"
            mix.inputs["Factor"].default_value = tint_factor
            mix.inputs[7].default_value = tint
            nt.links.new(diff.outputs["Color"], mix.inputs[6])
            nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
        else:
            nt.links.new(diff.outputs["Color"], bsdf.inputs["Base Color"])

    if "Rough" in maps and Path(maps["Rough"]).exists():
        rg = _add_img(maps["Rough"], non_color=True)
        if abs(roughness_mult - 1.0) > 1e-3:
            m = nt.nodes.new("ShaderNodeMath")
            m.operation = "MULTIPLY"
            m.use_clamp = True
            m.inputs[1].default_value = roughness_mult
            nt.links.new(rg.outputs["Color"], m.inputs[0])
            nt.links.new(m.outputs["Value"], bsdf.inputs["Roughness"])
        else:
            nt.links.new(rg.outputs["Color"], bsdf.inputs["Roughness"])

    if "nor_gl" in maps and Path(maps["nor_gl"]).exists():
        nimg = _add_img(maps["nor_gl"], non_color=True)
        nmap = nt.nodes.new("ShaderNodeNormalMap")
        nmap.inputs["Strength"].default_value = normal_strength
        nt.links.new(nimg.outputs["Color"], nmap.inputs["Color"])
        nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])

    return mat


def add_sunbeam_window(
    name: str,
    location: tuple[float, float, float],
    target: tuple[float, float, float],
    color: tuple[float, float, float] = (1.0, 0.94, 0.80),
    energy: float = 1600.0,
    spot_deg: float = 42.0,
    blend: float = 0.35,
    radius: float = 0.08,
) -> bpy.types.Object:
    """Create a dramatic @RicksClips3000 volumetric sunbeam/god-ray Spot light casting sharp window-bar shadows."""
    import math

    ldata = bpy.data.lights.new(name=name, type="SPOT")
    ldata.color = color
    ldata.energy = energy
    ldata.spot_size = math.radians(spot_deg)
    ldata.spot_blend = blend
    ldata.shadow_soft_size = radius
    lobj = bpy.data.objects.new(name, ldata)
    bpy.context.collection.objects.link(lobj)
    lobj.location = location
    direction = Vector(target) - Vector(location)
    lobj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    return lobj
