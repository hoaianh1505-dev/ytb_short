"""
Studio v8.4 Character Roster & Zero-Stutter Bezier Rig Engine
100% Top-10 Popular `@RicksClips3000` Verified Silhouette & Expression Standard!

Upgraded directly from live visual audit of all 10 top-performing @RicksClips3000 Shorts (36M -> 12M views):
  1. ICONIC `@RicksClips3000` SILHOUETTE ("đầu tròn lớn + thân viên nang gọn + tay chân que cong mảnh"):
       - Large plump spherical head (`rx=0.312, ry=0.275, rz=0.292`) resting directly (ZERO neck!) on a
         **SLIM straight-sided Rounded Capsule/Pill Torso** (`head_width ~= 1.78x torso_width`).
       - Bold crisp warm-charcoal ink outline (`#1C1412`) ONLY on primary silhouettes (Head, Capsule Torso,
         Hair/Hat) -> ZERO stray internal black rings!
       - Soft 3D warm-white face shading (`#FFFDF9`, `emit=0.52`, `rough=0.88`, `spec=0.08`) so faces stay
         luminous and clean while catching delicate 3D crescent shadows & colored torch/lantern/moonlight!
  2. ULTRA-SLIM FLEXIBLE STICK LIMBS + COMPACT DARK HAND NUBS + MINIMAL STICK FEET:
       - Continuous 3-point Quadratic-Bezier arms (`r=0.0155`) ending in compact dark rounded hand nubs
         (`r=0.023`) and agile long stick legs (`r=0.0165`, pelvis `z=0.50`) ending in sleek minimal dark
         stick-feet — ZERO chunky sneakers or bulky white ball-gloves!
  3. FULL TOP-10 `@RicksClips3000` EXPRESSION SUITE (12 Expressions!):
       - `smug_half` (iconic half-lidded flat-top eyes + raised brow + smirk)
       - `clenched_grin` (iconic rounded white teeth-grid smile!)
       - `wink_smug` (`>` wink + clenched teeth grid)
       - `wide_grin` / `grin` / `happy` (`^ ^` eyes + open D-grin + teeth + tongue)
       - `shock` (white circle eyes + pin-dot pupils + sweat drop)
       - `shout` (V-brows + wide open yelling mouth)
       - `peaceful`, `nervous`, `suspicious`, `angry`, `laugh`, `neutral`, `glowing_eyes`
  4. ZERO-STUTTER 1-FRAME (`step=1`) BAKED MOTION + ANTI-MOONWALK AUTO-FACING:
       - `walk_to()` auto-locks exact forward yaw `atan2(dx, -dy)` and animates Bezier strides every frame.
       - `perform()` smoothly blends poses (`hang`, `hip`, `talk_open`, `point`, `wave`, `panic`, `chin_think`,
         `grab_neck`, `hold_prop`, `cheer`) with organic weight-shift and mouth flap.
  5. 12 READY-TO-SPAWN ARCHETYPES (Modern + Medieval Time-Travel Cast!):
       - Modern: `midnight_kid`, `night_manager`, `security_officer`, `creepy_stranger`,
         `shadow_entity`, `rich_tycoon`, `mad_doctor`, `hoodie_girl`
       - Medieval: `medieval_king`, `medieval_knight`, `medieval_merchant`, `medieval_peasant`
"""

from __future__ import annotations

import math
import bpy
import bmesh
from mathutils import Vector


# ---------------------------------------------------------------------------
# Universal Studio v8.4 Toon & Ink Shaders (100% EEVEE + Cycles Compatible)
# ---------------------------------------------------------------------------
def srgb_to_lin(hex_str: str, alpha: float = 1.0) -> tuple[float, float, float, float]:
    h = hex_str.lstrip("#")
    rgb = [int(h[i : i + 2], 16) / 255.0 for i in (0, 2, 4)]
    lin = [((c + 0.055) / 1.055) ** 2.4 if c > 0.04045 else c / 12.92 for c in rgb]
    return (lin[0], lin[1], lin[2], alpha)


def get_ink_hull_mat(name: str = "V84_InkHull", hex_col: str = "#1C1412") -> bpy.types.Material:
    mat = bpy.data.materials.get(name)
    if mat:
        return mat
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    # MUST be False when using Geometry.Backfacing -> MixShader so EEVEE renders the flipped outer hull!
    mat.use_backface_culling = False
    try:
        mat.surface_render_method = "DITHERED"
    except Exception:
        pass
    try:
        mat.use_backface_culling_shadow = True
    except Exception:
        pass
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = srgb_to_lin(hex_col)
    em.inputs["Strength"].default_value = 1.0
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(geo.outputs["Backfacing"], mix.inputs[0])
    nt.links.new(em.outputs["Emission"], mix.inputs[1])
    nt.links.new(tr.outputs["BSDF"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return mat


def get_solid_ink_mat(name: str = "V84_SolidInk", hex_col: str = "#1C1412") -> bpy.types.Material:
    mat = bpy.data.materials.get(name)
    if mat:
        return mat
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = srgb_to_lin(hex_col)
    em.inputs["Strength"].default_value = 1.0
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return mat


def get_toon_mat(
    name: str,
    hex_col: str,
    emit: float = 0.34,
    rough: float = 0.80,
    metallic: float = 0.0,
    spec: float = 0.10,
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
    col = srgb_to_lin(hex_col)
    bsdf.inputs["Base Color"].default_value = col
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metallic
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = spec
    if "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = col
        bsdf.inputs["Emission Strength"].default_value = emit
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def add_ink_outline(obj: bpy.types.Object, thickness: float = 0.020):
    ink = get_ink_hull_mat()
    obj.data.materials.append(ink)
    mod = obj.modifiers.new("InkOutline", "SOLIDIFY")
    mod.thickness = thickness
    mod.offset = 1.0
    mod.use_flip_normals = True
    mod.use_rim = False
    mod.material_offset = len(obj.data.materials) - 1
    return mod


# ---------------------------------------------------------------------------
# Clean Seamless `@RicksClips3000` BMesh Builders (ZERO internal seam rings!)
# ---------------------------------------------------------------------------
def _empty(name: str, loc=(0.0, 0.0, 0.0), parent=None) -> bpy.types.Object:
    o = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(o)
    o.location = loc
    if parent:
        o.parent = parent
    return o


def _make_capsule_torso(
    name: str,
    mat: bpy.types.Material,
    parent: bpy.types.Object,
    height: float = 0.56,
    rx: float = 0.172,
    ry: float = 0.142,
    outline: float = 0.022,
    flare_bottom: float = 0.0,
) -> bpy.types.Object:
    """
    Authentic `@RicksClips3000` Sleek Rounded Capsule / Pill Torso:
    Clean straight-sided capsule with smooth hemispherical dome caps top & bottom.
    Significantly narrower than the head (`head_w ~= 1.8x torso_w`) for instant Ricks charm!
    Optional `flare_bottom` (e.g., 0.04 for royal robes/skirts).
    """
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=24, radius=1.0)
    cap_h = rx * 0.72
    mid_h = max(0.08, height - 2.0 * cap_h)
    for v in bm.verts:
        nz = v.co.z  # -1 .. 1
        # Map unit sphere smoothly into a straight-sided rounded capsule [0, height]
        if nz > 0.25:
            t = (nz - 0.25) / 0.75  # 0..1 top dome
            z_out = cap_h + mid_h + cap_h * math.sin(t * math.pi * 0.5)
            r_scale = math.cos(t * math.pi * 0.5)
            # blend smoothly from cylinder wall
            r_scale = math.sqrt(max(0.0, 1.0 - (t ** 2) * 0.995))
        elif nz < -0.25:
            t = (-0.25 - nz) / 0.75  # 0..1 bottom dome
            z_out = cap_h * (1.0 - math.sin(t * math.pi * 0.5))
            r_scale = math.sqrt(max(0.0, 1.0 - (t ** 2) * 0.995))
        else:
            t = (nz + 0.25) / 0.50  # 0..1 straight pill waist
            z_out = cap_h + mid_h * t
            r_scale = 1.0
        # Slight organic taper + optional robe/skirt flare near bottom
        u_h = z_out / max(1e-4, height)
        width_mul = 1.0 - 0.04 * u_h + flare_bottom * (1.0 - u_h)
        # Re-normalize radial XY of sphere slice so cylinder body stays perfectly crisp
        rad_orig = math.hypot(v.co.x, v.co.y)
        if rad_orig > 1e-6:
            nx = v.co.x / rad_orig
            ny = v.co.y / rad_orig
        else:
            nx, ny = 0.0, 0.0
        v.co.x = nx * rx * r_scale * width_mul
        v.co.y = ny * ry * r_scale * width_mul
        v.co.z = z_out

    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(mat)
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    o.parent = parent
    if outline > 0:
        add_ink_outline(o, outline)
    return o


def _make_bean_head(
    name: str,
    mat: bpy.types.Material,
    parent: bpy.types.Object,
    loc=(0, 0, 0),
    outline: float = 0.025,
) -> bpy.types.Object:
    """
    Authentic `@RicksClips3000` Big Plump Round Head:
    Slightly wider than tall (`rx=0.312, ry=0.275, rz=0.292`), ultra-smooth, big visual focal point!
    """
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=38, v_segments=26, radius=1.0)
    for v in bm.verts:
        cheek = 1.0 + 0.03 * max(0.0, -v.co.z)
        v.co.x *= 0.312 * cheek
        v.co.y *= 0.275
        v.co.z *= 0.292
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(mat)
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    o.location = loc
    o.parent = parent
    if outline > 0:
        add_ink_outline(o, outline)
    return o


def _make_d_grin_mesh(
    name: str,
    w: float,
    h: float,
    mat: bpy.types.Material,
    loc=(0, 0, 0),
    parent=None,
    flip_frown: bool = False,
) -> bpy.types.Object:
    """Smooth curved half-moon D-grin (or curved frown) on XZ plane facing -Y!"""
    bm = bmesh.new()
    segs = 20
    top_verts = []
    bot_verts = []
    for i in range(segs + 1):
        u = (i / segs) * 2.0 - 1.0
        x = u * (w * 0.5)
        z_top = 0.012 * (u ** 2) * h
        z_bot = -h * math.sqrt(max(0.0, 1.0 - u * u))
        if flip_frown:
            z_top, z_bot = -z_bot * 0.55, -z_top - 0.018
        top_verts.append(bm.verts.new((x, 0.0, z_top)))
        bot_verts.append(bm.verts.new((x, 0.0, z_bot)))
    for i in range(segs):
        bm.faces.new([top_verts[i], top_verts[i + 1], bot_verts[i + 1], bot_verts[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    o.location = loc
    if parent:
        o.parent = parent
    return o


def _make_curved_brow(
    name: str,
    w: float,
    arch: float,
    thick: float,
    mat: bpy.types.Material,
    loc=(0, 0, 0),
    rot_y_deg: float = 0.0,
    parent=None,
) -> bpy.types.Object:
    """Smooth arched eyebrow/mouth stroke (clean cartoon ink line!)."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = thick
    cu.bevel_resolution = 4
    cu.use_fill_caps = True
    sp = cu.splines.new("POLY")
    pts = []
    for i in range(9):
        u = (i / 8.0) * 2.0 - 1.0
        pts.append((u * (w * 0.5), 0.0, arch * (1.0 - u * u), 1.0))
    sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        sp.points[i].co = p
    o = bpy.data.objects.new(name, cu)
    bpy.context.collection.objects.link(o)
    o.data.materials.append(mat)
    o.location = loc
    o.rotation_euler = (0.0, math.radians(rot_y_deg), 0.0)
    if parent:
        o.parent = parent
    return o


LIMB_SEGS = 10


def _eval_quad_bezier(p0, p1, p2, segs: int = LIMB_SEGS) -> list[tuple[float, float, float, float]]:
    out = []
    for i in range(segs + 1):
        t = i / float(segs)
        u = 1.0 - t
        x = u * u * p0[0] + 2.0 * u * t * p1[0] + t * t * p2[0]
        y = u * u * p0[1] + 2.0 * u * t * p1[1] + t * t * p2[1]
        z = u * u * p0[2] + 2.0 * u * t * p1[2] + t * t * p2[2]
        out.append((x, y, z, 1.0))
    return out


def _make_bezier_limb(
    name: str,
    pts: list[tuple[float, float, float]],
    radius: float,
    mat: bpy.types.Material,
    parent: bpy.types.Object,
) -> bpy.types.Object:
    """Ultra-slim `@RicksClips3000` curved stick limb (zero joint gaps, exact endpoint lock!)."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = radius
    cu.bevel_resolution = 5
    cu.use_fill_caps = True
    sp = cu.splines.new("POLY")
    samples = _eval_quad_bezier(pts[0], pts[1], pts[2])
    sp.points.add(len(samples) - 1)
    for i, co in enumerate(samples):
        sp.points[i].co = co
    o = bpy.data.objects.new(name, cu)
    bpy.context.collection.objects.link(o)
    o.data.materials.append(mat)
    o.parent = parent
    return o


def _sphere_part(
    name: str,
    r: float,
    mat: bpy.types.Material,
    loc=(0, 0, 0),
    scale=(1, 1, 1),
    rot_deg=(0, 0, 0),
    parent=None,
    outline: float = 0.0,
    segs: int = 22,
) -> bpy.types.Object:
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segs, ring_count=max(10, segs // 2), radius=r, location=(0.0, 0.0, 0.0))
    o = bpy.context.active_object
    o.name = name
    o.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.location = loc
    o.rotation_euler = tuple(math.radians(a) for a in rot_deg)
    o.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    if outline > 0:
        add_ink_outline(o, outline)
    if parent:
        o.parent = parent
    return o


def _box_detail(
    name: str,
    scale,
    mat: bpy.types.Material,
    loc=(0, 0, 0),
    rot_deg=(0, 0, 0),
    bevel: float = 0.008,
    parent=None,
    outline: float = 0.0,
) -> bpy.types.Object:
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, 0.0))
    o = bpy.context.active_object
    o.name = name
    o.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.location = loc
    o.rotation_euler = tuple(math.radians(a) for a in rot_deg)
    if bevel > 0:
        b = o.modifiers.new("Bevel", "BEVEL")
        b.width = bevel
        b.segments = 2
    o.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    if outline > 0:
        add_ink_outline(o, outline)
    if parent:
        o.parent = parent
    return o


def _cyl_part(
    name: str,
    radius: float,
    depth: float,
    mat: bpy.types.Material,
    loc=(0, 0, 0),
    rot_deg=(0, 0, 0),
    parent=None,
    outline: float = 0.0,
    verts: int = 24,
) -> bpy.types.Object:
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius, depth=depth, location=(0.0, 0.0, 0.0))
    o = bpy.context.active_object
    o.name = name
    o.location = loc
    o.rotation_euler = tuple(math.radians(a) for a in rot_deg)
    o.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    if outline > 0:
        add_ink_outline(o, outline)
    if parent:
        o.parent = parent
    return o


# ---------------------------------------------------------------------------
# Archetype Definitions (12 Studio v8.4 `@RicksClips3000`-Grade Characters!)
# ---------------------------------------------------------------------------
ARCHETYPES: dict[str, dict] = {
    "midnight_kid": {
        "body_hex": "#2258D6",
        "accent_hex": "#163B99",
        "hair_style": "ricks_cowlick",
        "hair_hex": "#3B281E",
        "headphones": True,
        "outfit_type": "hoodie",
        "default_face": "smug_half",
    },
    "night_manager": {
        "body_hex": "#187556",
        "accent_hex": "#F2C12E",
        "hair_style": "trucker_cap",
        "hair_hex": "#C92A2A",
        "headphones": False,
        "outfit_type": "vest_clerk",
        "default_face": "smug_half",
    },
    "security_officer": {
        "body_hex": "#1D325E",
        "accent_hex": "#F5C230",
        "hair_style": "officer_cap",
        "hair_hex": "#1D325E",
        "headphones": False,
        "outfit_type": "uniform",
        "default_face": "angry",
    },
    "creepy_stranger": {
        "body_hex": "#8A6A4B",
        "accent_hex": "#4E3926",
        "hair_style": "fedora",
        "hair_hex": "#3B2B22",
        "headphones": False,
        "outfit_type": "trenchcoat",
        "default_face": "suspicious",
    },
    "shadow_entity": {
        "body_hex": "#0E1017",
        "accent_hex": "#1E2230",
        "hair_style": "dark_hood",
        "hair_hex": "#0E1017",
        "headphones": False,
        "outfit_type": "shadow_cloak",
        "default_face": "glowing_eyes",
        "shadow_head": True,
    },
    "rich_tycoon": {
        "body_hex": "#232630",
        "accent_hex": "#F5C542",
        "hair_style": "top_hat",
        "hair_hex": "#1E1C20",
        "headphones": False,
        "outfit_type": "suit_tie",
        "default_face": "wide_grin",
        "mustache": True,
    },
    "mad_doctor": {
        "body_hex": "#EDF1F7",
        "accent_hex": "#962436",
        "hair_style": "spiky_prof",
        "hair_hex": "#DCE4F0",
        "headphones": False,
        "outfit_type": "labcoat",
        "default_face": "shock",
        "glasses": True,
    },
    "hoodie_girl": {
        "body_hex": "#207D7A",
        "accent_hex": "#E86A50",
        "hair_style": "curly_bob",
        "hair_hex": "#9C4E1F",
        "headphones": False,
        "outfit_type": "sweater",
        "default_face": "happy",
        "glasses": True,
    },
    # --- MEDIEVAL TIME-TRAVEL & HISTORICAL CAST (12 Diverse Medieval Archetypes — Total 20!) ---
    "medieval_king": {
        "body_hex": "#8E1B28",
        "accent_hex": "#F2BD2E",
        "hair_style": "royal_crown",
        "hair_hex": "#4A3222",
        "headphones": False,
        "outfit_type": "royal_robe",
        "default_face": "smug_half",
        "mustache": True,
        "flare_bottom": 0.06,
    },
    "medieval_queen": {
        "body_hex": "#5E2B7A",
        "accent_hex": "#F5C542",
        "hair_style": "queen_tiara",
        "hair_hex": "#2E1E16",
        "headphones": False,
        "outfit_type": "royal_robe",
        "default_face": "smug_half",
        "flare_bottom": 0.10,
    },
    "medieval_knight": {
        "body_hex": "#7D8896",
        "accent_hex": "#D49B2A",
        "hair_style": "knight_helm",
        "hair_hex": "#7D8896",
        "headphones": False,
        "outfit_type": "knight_armor",
        "default_face": "shock",
    },
    "medieval_guard": {
        "body_hex": "#9E2A2B",
        "accent_hex": "#6C7885",
        "hair_style": "kettle_helm",
        "hair_hex": "#6C7885",
        "headphones": False,
        "outfit_type": "guard_tabard",
        "default_face": "angry",
    },
    "medieval_merchant": {
        "body_hex": "#2B6B46",
        "accent_hex": "#B87A35",
        "hair_style": "medieval_cap",
        "hair_hex": "#5C3A21",
        "headphones": False,
        "outfit_type": "tunic_belt",
        "default_face": "clenched_grin",
        "mustache": True,
    },
    "medieval_peasant": {
        "body_hex": "#A67C52",
        "accent_hex": "#5C4028",
        "hair_style": "parted_bob",
        "hair_hex": "#4A3525",
        "headphones": False,
        "outfit_type": "tunic_belt",
        "default_face": "nervous",
    },
    "medieval_blacksmith": {
        "body_hex": "#4A433E",
        "accent_hex": "#6E4226",
        "hair_style": "bandana",
        "hair_hex": "#8C271E",
        "headphones": False,
        "outfit_type": "smith_apron",
        "default_face": "smug_half",
        "beard": "short_dark",
    },
    "medieval_wizard": {
        "body_hex": "#21326B",
        "accent_hex": "#F5C542",
        "hair_style": "wizard_hat",
        "hair_hex": "#1B2959",
        "headphones": False,
        "outfit_type": "wizard_robe",
        "default_face": "wide_grin",
        "beard": "long_white",
        "flare_bottom": 0.08,
    },
    "medieval_monk": {
        "body_hex": "#6B4C35",
        "accent_hex": "#D6B88D",
        "hair_style": "monk_tonsure",
        "hair_hex": "#4A3321",
        "headphones": False,
        "outfit_type": "monk_robe",
        "default_face": "peaceful",
        "flare_bottom": 0.06,
    },
    "medieval_jester": {
        "body_hex": "#C92A2A",
        "accent_hex": "#F5C542",
        "hair_style": "jester_hat",
        "hair_hex": "#C92A2A",
        "headphones": False,
        "outfit_type": "jester_tunic",
        "default_face": "wink_smug",
    },
    "medieval_tavern_keeper": {
        "body_hex": "#7D2E35",
        "accent_hex": "#F7F4EC",
        "hair_style": "chef_toque",
        "hair_hex": "#F7F4EC",
        "headphones": False,
        "outfit_type": "tavern_apron",
        "default_face": "clenched_grin",
        "mustache": True,
    },
    "medieval_child": {
        "body_hex": "#3B7A57",
        "accent_hex": "#D94E34",
        "hair_style": "ricks_cowlick",
        "hair_hex": "#6E4427",
        "headphones": False,
        "outfit_type": "child_scarf",
        "default_face": "happy",
        "scale_mul": 0.78,
    },
}

# Named Arm Pose Presets (local offsets `[elbow_xyz, hand_xyz]` relative to shoulder!)
ARM_POSES: dict[str, dict[str, tuple[tuple[float, float, float], tuple[float, float, float]]]] = {
    "hang": {
        "L": ((-0.075, -0.01, -0.18), (-0.055, -0.025, -0.37)),
        "R": ((0.075, -0.01, -0.18), (0.055, -0.025, -0.37)),
    },
    "hip": {
        "L": ((-0.16, -0.02, -0.15), (-0.04, -0.05, -0.28)),
        "R": ((0.16, -0.02, -0.15), (0.04, -0.05, -0.28)),
    },
    "talk_open": {
        "L": ((-0.12, -0.06, -0.15), (-0.17, -0.18, -0.09)),
        "R": ((0.12, -0.08, -0.14), (0.19, -0.22, -0.03)),
    },
    "point": {
        "L": ((-0.08, -0.02, -0.17), (-0.06, -0.04, -0.35)),
        "R": ((0.13, -0.15, -0.02), (0.26, -0.34, 0.08)),
    },
    "wave": {
        "L": ((-0.08, -0.02, -0.17), (-0.06, -0.04, -0.35)),
        "R": ((0.15, -0.04, 0.09), (0.22, -0.08, 0.32)),
    },
    "cheer": {
        "L": ((-0.16, -0.03, 0.10), (-0.23, -0.06, 0.34)),
        "R": ((0.16, -0.03, 0.10), (0.23, -0.06, 0.34)),
    },
    "panic": {
        "L": ((-0.17, -0.08, 0.05), (-0.13, -0.15, 0.25)),
        "R": ((0.17, -0.08, 0.05), (0.13, -0.15, 0.25)),
    },
    "chin_think": {
        "L": ((-0.13, -0.02, -0.15), (-0.04, -0.05, -0.28)),
        "R": ((0.10, -0.14, -0.08), (0.02, -0.24, 0.15)),
    },
    "grab_neck": {
        "L": ((-0.13, -0.10, -0.04), (-0.05, -0.16, 0.06)),
        "R": ((0.13, -0.10, -0.04), (0.05, -0.16, 0.06)),
    },
    "hold_prop": {
        "L": ((-0.11, -0.12, -0.12), (-0.05, -0.28, -0.06)),
        "R": ((0.11, -0.12, -0.12), (0.05, -0.28, -0.06)),
    },
}


def _smoothstep(u: float) -> float:
    u = max(0.0, min(1.0, u))
    return u * u * (3.0 - 2.0 * u)


def _lerp3(a: tuple[float, float, float], b: tuple[float, float, float], t: float) -> tuple[float, float, float]:
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t)


class StudioCharacterV80:
    """
    Studio v8.4 Authentic `@RicksClips3000` 3D-Toon Character:
      - Big plump warm-white shaded round head + slim rounded capsule torso + ultra-slim Bezier stick limbs!
      - Faces local -Y. Total standing height ~1.62m (pelvis z=0.50, head center z=1.30).
      - Keeps class name `StudioCharacterV80` for 100% backwards compatibility with all existing scripts.
    """

    def __init__(self, name: str, archetype: str = "midnight_kid", location=(0.0, 0.0, 0.0), scale: float = 1.0):
        cfg = ARCHETYPES.get(archetype, ARCHETYPES["midnight_kid"])
        self.name = name
        self.archetype = archetype

        self.mat_ink = get_solid_ink_mat()
        # Soft luminous warm-white face (`emit=0.52`, `rough=0.88`, `spec=0.08`) -> bright yet catches warm lantern/cool rim shading!
        self.mat_white = get_toon_mat(
            f"{name}_HeadW",
            "#FFFDF9" if not cfg.get("shadow_head") else "#0B0D14",
            emit=0.52 if not cfg.get("shadow_head") else 0.08,
            rough=0.88,
            spec=0.08,
        )
        self.mat_pure_white = get_toon_mat(f"{name}_TeethW", "#FFFFFF", emit=0.82, rough=0.85, spec=0.05)
        self.mat_body = get_toon_mat(f"{name}_Body", cfg["body_hex"], emit=0.30, rough=0.78, spec=0.10)
        self.mat_acc = get_toon_mat(f"{name}_Acc", cfg["accent_hex"], emit=0.30, rough=0.72, spec=0.12)
        self.mat_hair = get_toon_mat(f"{name}_Hair", cfg["hair_hex"], emit=0.22, rough=0.68, spec=0.14)
        self.mat_hair_hi = get_toon_mat(f"{name}_HairHi", "#EFE7DC", emit=0.60, rough=0.60, spec=0.10)
        self.mat_shirt = get_toon_mat(f"{name}_Shirt", "#F7F8FA", emit=0.42, rough=0.76)
        self.mat_gold = get_toon_mat(f"{name}_Gold", "#F5BE20", emit=0.38, rough=0.32, metallic=0.50)
        self.mat_ruby = get_toon_mat(f"{name}_Ruby", "#D92338", emit=0.45, rough=0.30)
        self.mat_cyan = get_toon_mat(f"{name}_Cyan", "#26E6FF", emit=1.30, rough=0.22)
        self.mat_tongue = get_toon_mat(f"{name}_Tongue", "#E35460", emit=0.45, rough=0.70)
        self.mat_sweat = get_toon_mat(f"{name}_Sweat", "#54D4FF", emit=0.72, rough=0.25)
        self.mat_eye_glow = get_toon_mat(f"{name}_EyeGlow", "#FFFCE6", emit=5.5, rough=0.15)

        self.root = _empty(f"{name}_Root", location)
        eff_scale = scale * float(cfg.get("scale_mul", 1.0))
        self.root.scale = (eff_scale, eff_scale, eff_scale)
        # Pelvis at z=0.50 -> agile long `@RicksClips3000` stick legs!
        self.pelvis = _empty(f"{name}_Pelvis", (0.0, 0.0, 0.50), self.root)
        self.torso = _empty(f"{name}_Torso", (0.0, 0.0, 0.0), self.pelvis)

        # 1. Slim Straight-Sided Rounded Capsule/Pill Torso (head is ~1.8x wider than torso!)
        _make_capsule_torso(
            f"{name}_PearBody",
            self.mat_body,
            self.torso,
            height=0.56,
            rx=0.172,
            ry=0.142,
            outline=0.022,
            flare_bottom=cfg.get("flare_bottom", 0.0),
        )
        self._build_outfit_details(cfg["outfit_type"])
        self.hp_objs = []
        if cfg.get("headphones"):
            self._build_neck_headphones()

        # 2. Large Plump Round `@RicksClips3000` Head resting cleanly on capsule dome (`z=0.80`)
        self.head = _empty(f"{name}_Head", (0.0, 0.0, 0.80), self.torso)
        _make_bean_head(f"{name}_BeanHead", self.mat_white, self.head, outline=0.025)
        self._build_hair_or_hat(cfg["hair_style"])
        if cfg.get("glasses"):
            self._build_glasses()
        if cfg.get("mustache"):
            self._build_mustache()
        if cfg.get("beard"):
            self._build_beard(cfg["beard"])

        # 3. Ultra-Slim Curved Bezier Stick Arms (`r=0.0155`) + Compact Dark Rounded Hand Nubs (`r=0.023`)!
        self.sh_l_pos = Vector((-0.148, 0.0, 0.43))
        self.sh_r_pos = Vector((0.148, 0.0, 0.43))
        el_l, hd_l = ARM_POSES["hang"]["L"]
        el_r, hd_r = ARM_POSES["hang"]["R"]
        self.arm_curve_l = _make_bezier_limb(
            f"{name}_ArmL",
            [tuple(self.sh_l_pos), tuple(self.sh_l_pos + Vector(el_l)), tuple(self.sh_l_pos + Vector(hd_l))],
            0.0155,
            self.mat_ink,
            self.torso,
        )
        self.arm_curve_r = _make_bezier_limb(
            f"{name}_ArmR",
            [tuple(self.sh_r_pos), tuple(self.sh_r_pos + Vector(el_r)), tuple(self.sh_r_pos + Vector(hd_r))],
            0.0155,
            self.mat_ink,
            self.torso,
        )
        # Authentic Ricks compact dark ink hand nubs (ZERO bulky white gloves!)
        self.hand_l = _sphere_part(f"{name}_HandL", 0.023, self.mat_ink, tuple(self.sh_l_pos + Vector(hd_l)), parent=self.torso, segs=12)
        self.hand_r = _sphere_part(f"{name}_HandR", 0.023, self.mat_ink, tuple(self.sh_r_pos + Vector(hd_r)), parent=self.torso, segs=12)

        # 4. Agile Slender Bezier Stick Legs (`r=0.0165`) + Minimal `@RicksClips3000` Bent-Line Stick Feet!
        self.hip_l_pos = Vector((-0.072, 0.0, 0.03))
        self.hip_r_pos = Vector((0.072, 0.0, 0.03))
        self.leg_curve_l = _make_bezier_limb(
            f"{name}_LegL",
            [tuple(self.hip_l_pos), (-0.072, -0.01, -0.23), (-0.072, 0.0, -0.48)],
            0.0165,
            self.mat_ink,
            self.pelvis,
        )
        self.leg_curve_r = _make_bezier_limb(
            f"{name}_LegR",
            [tuple(self.hip_r_pos), (0.072, -0.01, -0.23), (0.072, 0.0, -0.48)],
            0.0165,
            self.mat_ink,
            self.pelvis,
        )
        self.foot_l = self._build_stick_foot(f"{name}_ShoeL", (-0.072, -0.025, -0.485))
        self.foot_r = self._build_stick_foot(f"{name}_ShoeR", (0.072, -0.025, -0.485))

        # 5. Full Top-10 `@RicksClips3000` 3D Expressions + Sweatdrop
        self.faces: dict[str, list[bpy.types.Object]] = {}
        self.mouth_talk_objs: dict[str, bpy.types.Object] = {}
        self._build_faces()
        self.sweat = self._build_sweatdrop()
        self.set_sweat(False)
        self.set_face(cfg["default_face"])

    def _build_stick_foot(self, sname: str, loc) -> bpy.types.Object:
        """Sleek `@RicksClips3000` minimal bent-line dark stick-foot (ZERO clunky 3D sneakers!)."""
        piv = _empty(sname, loc, self.pelvis)
        _sphere_part(f"{sname}_Tip", 0.026, self.mat_ink, (0.0, -0.014, 0.0), (0.68, 1.85, 0.56), parent=piv, segs=12)
        return piv

    def _build_outfit_details(self, otype: str):
        """Flush-mounted `@RicksClips3000` capsule outfit details WITHOUT extra SOLIDIFY hulls -> 0 stray rings!"""
        if otype == "hoodie":
            _box_detail(f"{self.name}_Pocket", (0.175, 0.032, 0.11), self.mat_acc, (0, -0.135, 0.17), rot_deg=(-4, 0, 0), bevel=0.016, parent=self.torso)
            for sx, hlen in ((-0.038, 0.14), (0.038, 0.115)):
                _box_detail(f"{self.name}_String_{sx}", (0.013, 0.018, hlen), self.mat_shirt, (sx, -0.138, 0.39 - hlen * 0.5), rot_deg=(6, 0, 0), bevel=0.005, parent=self.torso)
        elif otype == "vest_clerk":
            _box_detail(f"{self.name}_ShirtV", (0.095, 0.032, 0.22), self.mat_shirt, (0, -0.130, 0.36), rot_deg=(4, 0, 0), bevel=0.01, parent=self.torso)
            _box_detail(f"{self.name}_Badge", (0.068, 0.018, 0.038), self.mat_acc, (-0.072, -0.142, 0.35), rot_deg=(4, 0, 10), bevel=0.005, parent=self.torso)
            for bz in (0.18, 0.25, 0.32):
                _sphere_part(f"{self.name}_Btn_{bz}", 0.012, self.mat_ink, (0.0, -0.142, bz), (1.0, 0.4, 1.0), parent=self.torso, segs=10)
        elif otype in ("uniform", "suit_tie"):
            _box_detail(f"{self.name}_ShirtV", (0.092, 0.032, 0.21), self.mat_shirt, (0, -0.130, 0.37), rot_deg=(4, 0, 0), bevel=0.01, parent=self.torso)
            tie_col = "#D9232E" if otype == "uniform" else "#F2B629"
            tie_mat = get_toon_mat(f"{self.name}_TieCol", tie_col, emit=0.35)
            _box_detail(f"{self.name}_Tie", (0.032, 0.022, 0.21), tie_mat, (0, -0.144, 0.31), rot_deg=(3, 0, 0), bevel=0.005, parent=self.torso)
            _sphere_part(f"{self.name}_Badge", 0.024, self.mat_gold, (-0.074, -0.142, 0.36), (1.0, 0.35, 1.15), parent=self.torso, segs=12)
            for bz in (0.14, 0.20):
                _sphere_part(f"{self.name}_SBtn_{bz}", 0.012, self.mat_gold, (0.0, -0.143, bz), (1.0, 0.4, 1.0), parent=self.torso, segs=10)
        elif otype == "trenchcoat":
            _box_detail(f"{self.name}_LapelL", (0.058, 0.028, 0.23), self.mat_acc, (-0.048, -0.132, 0.35), rot_deg=(4, -14, 0), bevel=0.009, parent=self.torso)
            _box_detail(f"{self.name}_LapelR", (0.058, 0.028, 0.23), self.mat_acc, (0.048, -0.132, 0.35), rot_deg=(4, 14, 0), bevel=0.009, parent=self.torso)
            _box_detail(f"{self.name}_Belt", (0.355, 0.295, 0.034), self.mat_acc, (0, 0, 0.21), bevel=0.009, parent=self.torso)
        elif otype == "labcoat":
            _box_detail(f"{self.name}_InnerVest", (0.098, 0.032, 0.26), self.mat_acc, (0, -0.130, 0.33), rot_deg=(4, 0, 0), bevel=0.01, parent=self.torso)
        elif otype == "sweater":
            _box_detail(f"{self.name}_CollarL", (0.068, 0.025, 0.045), self.mat_shirt, (-0.042, -0.132, 0.43), rot_deg=(8, -18, 0), bevel=0.007, parent=self.torso)
            _box_detail(f"{self.name}_CollarR", (0.068, 0.025, 0.045), self.mat_shirt, (0.042, -0.132, 0.43), rot_deg=(8, 18, 0), bevel=0.007, parent=self.torso)
            _sphere_part(f"{self.name}_Brooch", 0.024, self.mat_acc, (0, -0.142, 0.40), (1.1, 0.35, 0.9), parent=self.torso, segs=12)
        elif otype == "royal_robe":
            # Gold vertical royal trim + ermine collar + gold sash!
            _box_detail(f"{self.name}_GoldTrim", (0.048, 0.032, 0.44), self.mat_gold, (0, -0.135, 0.26), bevel=0.008, parent=self.torso)
            _box_detail(f"{self.name}_RoyalBelt", (0.36, 0.30, 0.042), self.mat_gold, (0, 0, 0.23), bevel=0.01, parent=self.torso)
            _box_detail(f"{self.name}_Ermine", (0.31, 0.25, 0.055), self.mat_shirt, (0, 0, 0.46), bevel=0.018, parent=self.torso)
            _sphere_part(f"{self.name}_RoyalGem", 0.026, self.mat_ruby, (0, -0.155, 0.23), (1.0, 0.45, 1.0), parent=self.torso, segs=12)
        elif otype == "knight_armor":
            # Gold heraldic cross + steel belt + riveted pauldrons!
            _box_detail(f"{self.name}_CrossV", (0.036, 0.025, 0.22), self.mat_gold, (0, -0.138, 0.32), bevel=0.006, parent=self.torso)
            _box_detail(f"{self.name}_CrossH", (0.145, 0.025, 0.036), self.mat_gold, (0, -0.138, 0.35), bevel=0.006, parent=self.torso)
            _box_detail(f"{self.name}_ArmorBelt", (0.355, 0.295, 0.038), self.mat_ink, (0, 0, 0.20), bevel=0.008, parent=self.torso)
            for sx in (-0.17, 0.17):
                _sphere_part(f"{self.name}_Pauldron_{sx}", 0.068, self.mat_body, (sx, 0, 0.43), (0.85, 0.95, 0.72), parent=self.torso, outline=0.012, segs=14)
        elif otype == "tunic_belt":
            # Medieval leather belt + brass buckle + laced collar!
            _box_detail(f"{self.name}_MedBelt", (0.355, 0.295, 0.040), self.mat_acc, (0, 0, 0.21), bevel=0.009, parent=self.torso)
            _box_detail(f"{self.name}_Buckle", (0.052, 0.032, 0.050), self.mat_gold, (0, -0.142, 0.21), bevel=0.008, parent=self.torso)
            _box_detail(f"{self.name}_LaceV", (0.042, 0.024, 0.12), self.mat_acc, (0, -0.136, 0.40), bevel=0.006, parent=self.torso)
        elif otype == "guard_tabard":
            _box_detail(f"{self.name}_GuardBelt", (0.355, 0.295, 0.040), self.mat_ink, (0, 0, 0.20), bevel=0.008, parent=self.torso)
            _box_detail(f"{self.name}_GuardStrap", (0.040, 0.026, 0.36), self.mat_ink, (0, -0.138, 0.34), rot_deg=(0, 26, 0), bevel=0.006, parent=self.torso)
            _sphere_part(f"{self.name}_GuardCrest", 0.034, self.mat_gold, (0, -0.144, 0.34), (1.0, 0.35, 1.15), parent=self.torso, segs=12)
        elif otype in ("smith_apron", "tavern_apron"):
            # Iconic `@RicksClips3000` Chef / Blacksmith front apron wrap (`step_95_shot_1.png`)!
            _box_detail(f"{self.name}_ApronMain", (0.24, 0.040, 0.34), self.mat_acc, (0, -0.134, 0.24), bevel=0.016, parent=self.torso)
            _box_detail(f"{self.name}_ApronWaist", (0.355, 0.295, 0.032), self.mat_acc, (0, 0, 0.26), bevel=0.008, parent=self.torso)
            if otype == "tavern_apron":
                _sphere_part(f"{self.name}_Bowtie", 0.030, self.mat_ruby, (0, -0.146, 0.44), (1.45, 0.40, 0.65), parent=self.torso, segs=12)
        elif otype == "wizard_robe":
            _box_detail(f"{self.name}_WizSash", (0.36, 0.30, 0.042), self.mat_gold, (0, 0, 0.22), bevel=0.01, parent=self.torso)
            for sx, sz in ((-0.07, 0.36), (0.08, 0.30), (-0.04, 0.14), (0.06, 0.12)):
                _sphere_part(f"{self.name}_Star_{sx}_{sz}", 0.018, self.mat_gold, (sx, -0.142, sz), (1.0, 0.35, 1.0), parent=self.torso, segs=10)
        elif otype == "monk_robe":
            _box_detail(f"{self.name}_RopeBelt", (0.355, 0.295, 0.036), self.mat_acc, (0, 0, 0.22), bevel=0.012, parent=self.torso)
            _box_detail(f"{self.name}_RopeTail", (0.022, 0.024, 0.16), self.mat_acc, (0.06, -0.142, 0.14), bevel=0.007, parent=self.torso)
        elif otype == "jester_tunic":
            _box_detail(f"{self.name}_JesterHalf", (0.14, 0.040, 0.44), self.mat_acc, (0.072, -0.130, 0.27), bevel=0.014, parent=self.torso)
            for bx in (-0.08, 0.0, 0.08):
                _sphere_part(f"{self.name}_CollarBell_{bx}", 0.024, self.mat_gold, (bx, -0.142, 0.44), parent=self.torso, segs=10)
        elif otype == "child_scarf":
            _box_detail(f"{self.name}_ScarfWrap", (0.32, 0.26, 0.052), self.mat_acc, (0, 0, 0.46), bevel=0.018, parent=self.torso)
            _box_detail(f"{self.name}_ScarfTail", (0.058, 0.028, 0.17), self.mat_acc, (0.065, -0.142, 0.38), rot_deg=(4, -12, 0), bevel=0.009, parent=self.torso)

    def _build_neck_headphones(self):
        """Midnight Hoodie Kid's sleek optional collar headphones (hideable for medieval disguise!)."""
        mat_cup = get_toon_mat(f"{self.name}_CupDark", "#181B24", emit=0.22, rough=0.45)
        bpy.ops.mesh.primitive_torus_add(major_radius=0.132, minor_radius=0.015, major_segments=28, minor_segments=10, location=(0, -0.01, 0.50))
        band = bpy.context.active_object
        band.name = f"{self.name}_HPBand"
        band.scale = (1.0, 0.86, 0.72)
        band.rotation_euler = (math.radians(14), 0, 0)
        bpy.ops.object.transform_apply(scale=True)
        band.data.materials.append(self.mat_gold)
        bpy.ops.object.shade_smooth()
        band.parent = self.torso
        self.hp_objs.append(band)
        for side, sx in (("L", -0.110), ("R", 0.110)):
            cup = _sphere_part(f"{self.name}_HPCup{side}", 0.038, mat_cup, (sx, -0.105, 0.485), (0.80, 0.95, 1.05), rot_deg=(0, 0, -18 if sx < 0 else 18), parent=self.torso, outline=0.007, segs=16)
            ring = _sphere_part(f"{self.name}_HPLed{side}", 0.022, self.mat_cyan, (sx * 1.06, -0.130, 0.485), (0.75, 0.35, 0.95), parent=self.torso, segs=12)
            self.hp_objs.extend([cup, ring])

    def _build_glasses(self):
        """Crisp `@RicksClips3000` dark-rimmed rectangular glasses (`step_57_shot_2.png`)!"""
        fy = -0.285
        for sx in (-0.082, 0.082):
            _box_detail(f"{self.name}_GTop_{sx}", (0.11, 0.014, 0.014), self.mat_ink, (sx, fy, 0.062), bevel=0.004, parent=self.head)
            _box_detail(f"{self.name}_GBot_{sx}", (0.11, 0.014, 0.014), self.mat_ink, (sx, fy, -0.022), bevel=0.004, parent=self.head)
            _box_detail(f"{self.name}_GL_{sx}", (0.014, 0.014, 0.095), self.mat_ink, (sx - 0.050, fy, 0.020), bevel=0.004, parent=self.head)
            _box_detail(f"{self.name}_GR_{sx}", (0.014, 0.014, 0.095), self.mat_ink, (sx + 0.050, fy, 0.020), bevel=0.004, parent=self.head)
        _box_detail(f"{self.name}_GBridge", (0.068, 0.014, 0.014), self.mat_ink, (0.0, fy, 0.032), bevel=0.004, parent=self.head)

    def _build_mustache(self):
        """Iconic bushy `@RicksClips3000` handlebar mustache (positioned cleanly above mouth at z=-0.034!)."""
        fy = -0.282
        mat_m = get_toon_mat(f"{self.name}_MustacheMat", "#4D3222", emit=0.22, rough=0.72)
        _make_curved_brow(f"{self.name}_MustL", 0.092, 0.018, 0.016, mat_m, (-0.042, fy, -0.034), rot_y_deg=12.0, parent=self.head)
        _make_curved_brow(f"{self.name}_MustR", 0.092, 0.018, 0.016, mat_m, (0.042, fy, -0.034), rot_y_deg=-12.0, parent=self.head)

    def _build_beard(self, btype: str):
        """Sculpted 3D Wizard / Blacksmith beard sitting cleanly below chin!"""
        fy = -0.255
        if btype == "long_white":
            mat_b = get_toon_mat(f"{self.name}_BeardW", "#F0F2F7", emit=0.45, rough=0.80)
            _sphere_part(f"{self.name}_WizBeard", 0.16, mat_b, (0, fy + 0.03, -0.29), (0.95, 0.55, 1.75), parent=self.head, outline=0.014, segs=18)
            _make_curved_brow(f"{self.name}_WizMustL", 0.095, 0.018, 0.017, mat_b, (-0.044, fy - 0.026, -0.034), rot_y_deg=14.0, parent=self.head)
            _make_curved_brow(f"{self.name}_WizMustR", 0.095, 0.018, 0.017, mat_b, (0.044, fy - 0.026, -0.034), rot_y_deg=-14.0, parent=self.head)
        else:
            mat_b = get_toon_mat(f"{self.name}_BeardD", "#36251C", emit=0.20, rough=0.78)
            _sphere_part(f"{self.name}_SmithBeard", 0.14, mat_b, (0, fy + 0.04, -0.21), (1.20, 0.55, 0.85), parent=self.head, outline=0.012, segs=16)

    def _build_hair_or_hat(self, style: str):
        """
        Authentic `@RicksClips3000` 1-Piece Sculpted Hair & Period Hats sitting cleanly ON the crown
        so expressive eyebrows ALWAYS stay 100% legible underneath!
        """
        if style in ("ricks_cowlick", "parted_bob", "midnight_fringe"):
            # Smooth form-fitting `@RicksClips3000` dome hair cap with clean forehead arch + glossy highlight arc!
            bm = bmesh.new()
            bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=22, radius=1.0)
            for v in bm.verts:
                if v.co.y < -0.10:  # front forehead cleanly arched open above z=0.45 for high brows
                    sideburn = -0.22 * max(0.0, abs(v.co.x) - 0.72) / 0.28
                    part_dip = -0.05 * math.exp(-((v.co.x - 0.14) / 0.18) ** 2)
                    min_z = 0.45 + sideburn + part_dip
                    if v.co.z < min_z:
                        v.co.z = min_z
                else:
                    if v.co.z < -0.10:
                        v.co.z = -0.10
                v.co.x *= 0.324
                v.co.y *= 0.288
                v.co.z *= 0.305
            me = bpy.data.meshes.new(f"{self.name}_HairCap")
            bm.to_mesh(me)
            bm.free()
            for p in me.polygons:
                p.use_smooth = True
            me.materials.append(self.mat_hair)
            o = bpy.data.objects.new(f"{self.name}_HairCap", me)
            bpy.context.collection.objects.link(o)
            o.parent = self.head
            add_ink_outline(o, 0.018)
            # Crisp `@RicksClips3000` hair part line + highlight sheen!
            _make_curved_brow(f"{self.name}_HairPart", 0.11, 0.014, 0.006, self.mat_ink, (0.04, -0.225, 0.215), rot_y_deg=-20.0, parent=self.head)
            _make_curved_brow(f"{self.name}_HairSheen", 0.12, 0.016, 0.007, self.mat_hair_hi, (-0.09, -0.215, 0.215), rot_y_deg=18.0, parent=self.head)
            if style in ("ricks_cowlick", "midnight_fringe"):
                # Iconic `@RicksClips3000` cheeky top cowlick swirl (`step_57_shot_3.png`)!
                _make_curved_brow(f"{self.name}_Cowlick", 0.13, 0.055, 0.022, self.mat_hair, (0.04, -0.02, 0.335), rot_y_deg=-28.0, parent=self.head)
        elif style in ("trucker_cap", "crown_cap", "officer_cap"):
            _sphere_part(f"{self.name}_CapDome", 0.295, self.mat_hair, (0, 0.01, 0.155), (1.06, 0.96, 0.58), parent=self.head, outline=0.016, segs=24)
            brim_mat = self.mat_ink if style == "officer_cap" else self.mat_hair
            _box_detail(f"{self.name}_CapBrim", (0.36, 0.24, 0.028), brim_mat, (0, -0.22, 0.145), rot_deg=(7, 0, 0), bevel=0.012, parent=self.head, outline=0.009)
            if style == "trucker_cap":
                _sphere_part(f"{self.name}_TruckerFront", 0.23, self.mat_shirt, (0, -0.10, 0.185), (0.85, 0.85, 0.56), parent=self.head, segs=16)
            elif style == "officer_cap":
                _sphere_part(f"{self.name}_CapCrest", 0.038, self.mat_gold, (0, -0.275, 0.215), (1.35, 0.35, 0.85), parent=self.head, segs=12)
        elif style == "top_hat":
            # Iconic `@RicksClips3000` tall Tycoon Top Hat (`step_75_shot_4.png`, `step_88_shot_2.png`)!
            _cyl_part(f"{self.name}_TopHatBrim", 0.36, 0.032, self.mat_hair, (0, 0, 0.235), parent=self.head, outline=0.014)
            _cyl_part(f"{self.name}_TopHatCrown", 0.24, 0.34, self.mat_hair, (0, 0, 0.40), parent=self.head, outline=0.016)
            _cyl_part(f"{self.name}_TopHatBand", 0.248, 0.055, self.mat_gold, (0, 0, 0.275), parent=self.head)
        elif style == "fedora":
            _sphere_part(f"{self.name}_FedCrown", 0.255, self.mat_hair, (0, 0, 0.215), (1.02, 0.92, 0.68), parent=self.head, outline=0.015, segs=24)
            _sphere_part(f"{self.name}_FedBrim", 0.385, self.mat_hair, (0, -0.01, 0.160), (1.08, 0.95, 0.10), rot_deg=(4, 0, 0), parent=self.head, outline=0.012, segs=26)
        elif style == "dark_hood":
            _sphere_part(f"{self.name}_Hood", 0.335, self.mat_hair, (0, 0.065, 0.03), (1.06, 0.98, 1.05), parent=self.head, outline=0.018, segs=26)
        elif style == "spiky_prof":
            _sphere_part(f"{self.name}_ProfBase", 0.295, self.mat_hair, (0, 0.03, 0.155), (1.08, 0.95, 0.62), parent=self.head, outline=0.014, segs=22)
            for sx, rz in ((-0.24, 32), (0.0, 0), (0.24, -32)):
                _sphere_part(f"{self.name}_Spike_{sx}", 0.105, self.mat_hair, (sx, 0.02, 0.28), (0.85, 0.65, 1.45), rot_deg=(0, rz, 0), parent=self.head, outline=0.011, segs=14)
        elif style in ("curly_bob", "twin_puffs"):
            # Iconic `@RicksClips3000` puffy curly hair crown (`step_57_shot_2.png`)!
            _sphere_part(f"{self.name}_CurlyCore", 0.29, self.mat_hair, (0, 0.03, 0.15), (1.06, 0.96, 0.62), parent=self.head, outline=0.014, segs=20)
            for ang in range(-110, 115, 28):
                rad = math.radians(ang)
                px = 0.285 * math.sin(rad)
                py = -0.04 * math.cos(rad)
                pz = 0.255 * math.cos(rad * 0.72) + 0.04
                _sphere_part(f"{self.name}_Curl_{ang}", 0.088, self.mat_hair, (px, py, pz), (1.0, 0.92, 0.96), parent=self.head, outline=0.010, segs=12)
        elif style == "royal_crown":
            # Sculpted 3D Medieval Gold Crown with 5 spires & ruby gems!
            _cyl_part(f"{self.name}_CrownBase", 0.255, 0.12, self.mat_gold, (0, 0, 0.275), parent=self.head, outline=0.014, verts=24)
            _sphere_part(f"{self.name}_CrownVelvet", 0.225, self.mat_ruby, (0, 0, 0.305), (1.0, 0.95, 0.55), parent=self.head, segs=18)
            for i in range(6):
                a = (i / 6.0) * math.tau
                sx, sy = 0.235 * math.sin(a), -0.235 * math.cos(a)
                _sphere_part(f"{self.name}_CrownPt_{i}", 0.045, self.mat_gold, (sx, sy, 0.375), (0.85, 0.85, 1.45), parent=self.head, outline=0.008, segs=10)
            _sphere_part(f"{self.name}_CrownGemF", 0.032, self.mat_ruby, (0, -0.262, 0.275), (1.0, 0.45, 1.0), parent=self.head, segs=12)
        elif style == "knight_helm":
            # Sculpted 3D Medieval Steel Helmet with raised visor & bold crimson plume!
            _sphere_part(f"{self.name}_HelmDome", 0.318, self.mat_hair, (0, 0.02, 0.145), (1.04, 0.98, 0.68), parent=self.head, outline=0.016, segs=24)
            _box_detail(f"{self.name}_HelmRim", (0.58, 0.48, 0.045), self.mat_gold, (0, -0.03, 0.145), bevel=0.014, parent=self.head, outline=0.009)
            _sphere_part(f"{self.name}_Plume", 0.11, self.mat_ruby, (0, 0.06, 0.385), (0.42, 1.65, 0.88), rot_deg=(-18, 0, 0), parent=self.head, outline=0.012, segs=16)
        elif style == "medieval_cap":
            # Medieval merchant soft felt cap + jaunty feather!
            _sphere_part(f"{self.name}_MedCap", 0.305, self.mat_hair, (0, 0.01, 0.165), (1.12, 1.02, 0.58), rot_deg=(4, 8, 0), parent=self.head, outline=0.016, segs=22)
            _sphere_part(f"{self.name}_Feather", 0.042, self.mat_gold, (0.24, -0.02, 0.31), (0.45, 0.75, 2.8), rot_deg=(-12, -26, 0), parent=self.head, outline=0.008, segs=12)
        elif style == "queen_tiara":
            # Sculpted dark hair bun + pearl pins (`step_42_shot_1.png`) + gold royal tiara!
            _sphere_part(f"{self.name}_QHair", 0.312, self.mat_hair, (0, 0.025, 0.145), (1.05, 0.96, 0.62), parent=self.head, outline=0.016, segs=22)
            _sphere_part(f"{self.name}_QBun", 0.135, self.mat_hair, (0, 0.18, 0.25), (1.05, 0.90, 0.95), parent=self.head, outline=0.012, segs=16)
            _cyl_part(f"{self.name}_TiaraBand", 0.25, 0.075, self.mat_gold, (0, -0.02, 0.255), parent=self.head, outline=0.011, verts=20)
            for sx, sz in ((-0.12, 0.31), (0.0, 0.34), (0.12, 0.31)):
                _sphere_part(f"{self.name}_TPearl_{sx}", 0.028, self.mat_pure_white, (sx, -0.22, sz), parent=self.head, segs=10)
        elif style == "kettle_helm":
            # Wide-brimmed medieval iron kettle helmet!
            _sphere_part(f"{self.name}_KettleDome", 0.305, self.mat_hair, (0, 0.0, 0.18), (1.04, 0.98, 0.68), parent=self.head, outline=0.016, segs=24)
            _cyl_part(f"{self.name}_KettleBrim", 0.42, 0.036, self.mat_hair, (0, 0.0, 0.155), parent=self.head, outline=0.014, verts=28)
        elif style == "bandana":
            _sphere_part(f"{self.name}_BandCap", 0.305, self.mat_hair, (0, 0.01, 0.155), (1.05, 0.96, 0.56), parent=self.head, outline=0.016, segs=22)
            _sphere_part(f"{self.name}_BandKnot", 0.075, self.mat_hair, (0.28, 0.14, 0.12), (1.35, 0.65, 0.55), rot_deg=(0, 28, -20), parent=self.head, outline=0.010, segs=12)
        elif style == "wizard_hat":
            # Tall crooked pointed medieval Wizard Hat with gold starry band!
            _cyl_part(f"{self.name}_WizBrim", 0.44, 0.032, self.mat_hair, (0, 0, 0.215), rot_deg=(5, 0, 0), parent=self.head, outline=0.015, verts=28)
            bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.27, radius2=0.025, depth=0.58, location=(0.0, 0.02, 0.50))
            cone = bpy.context.active_object
            cone.name = f"{self.name}_WizCone"
            cone.rotation_euler = (math.radians(-10), math.radians(12), 0.0)
            cone.data.materials.append(self.mat_hair)
            bpy.ops.object.shade_smooth()
            add_ink_outline(cone, 0.016)
            cone.parent = self.head
            _cyl_part(f"{self.name}_WizBand", 0.275, 0.055, self.mat_gold, (0, 0, 0.255), parent=self.head, verts=24)
        elif style == "monk_tonsure":
            # Classic comedic medieval friar tonsure ring (bald top + ring of hair around sides)!
            bpy.ops.mesh.primitive_torus_add(major_radius=0.275, minor_radius=0.062, major_segments=28, minor_segments=12, location=(0, 0.02, 0.165))
            ring = bpy.context.active_object
            ring.name = f"{self.name}_Tonsure"
            ring.scale = (1.06, 0.94, 0.85)
            bpy.ops.object.transform_apply(scale=True)
            ring.data.materials.append(self.mat_hair)
            bpy.ops.object.shade_smooth()
            add_ink_outline(ring, 0.014)
            ring.parent = self.head
        elif style == "jester_hat":
            # 2-Horned Court Jester Hat with jingle bells!
            _sphere_part(f"{self.name}_JestCap", 0.30, self.mat_hair, (0, 0.01, 0.155), (1.05, 0.96, 0.56), parent=self.head, outline=0.015, segs=22)
            for side, sx, mat_h in (("L", -0.26, self.mat_hair), ("R", 0.26, self.mat_acc)):
                _sphere_part(f"{self.name}_JestHorn{side}", 0.11, mat_h, (sx, 0.0, 0.31), (1.45, 0.65, 0.72), rot_deg=(0, 32 if sx < 0 else -32, 0), parent=self.head, outline=0.012, segs=14)
                _sphere_part(f"{self.name}_JestBell{side}", 0.045, self.mat_gold, (sx * 1.55, 0.0, 0.26), parent=self.head, outline=0.008, segs=12)
        elif style == "chef_toque":
            # Iconic `@RicksClips3000` puffy pleated Chef / Tavern Keeper Toque (`step_95_shot_1.png`)!
            _cyl_part(f"{self.name}_ToqueBand", 0.255, 0.18, self.mat_hair, (0, 0, 0.29), parent=self.head, outline=0.015, verts=24)
            for sx in (-0.12, 0.0, 0.12):
                _sphere_part(f"{self.name}_ToquePuff_{sx}", 0.155, self.mat_hair, (sx, 0.0, 0.43 + (0.03 if sx == 0 else 0.0)), (1.05, 0.95, 0.85), parent=self.head, outline=0.013, segs=16)
        else:
            _sphere_part(f"{self.name}_Sweep", 0.295, self.mat_hair, (0, 0.02, 0.155), (1.06, 0.96, 0.56), parent=self.head, outline=0.014, segs=24)

    def _build_sweatdrop(self) -> bpy.types.Object:
        return _sphere_part(
            f"{self.name}_Sweat",
            0.034,
            self.mat_sweat,
            (0.235, -0.235, 0.095),
            (0.72, 0.55, 1.38),
            rot_deg=(0, -12, 0),
            parent=self.head,
            outline=0.007,
            segs=12,
        )

    def _build_faces(self):
        """
        12 Authentic Top-10 `@RicksClips3000` Expressions (`fy = -0.277` cleanly on front of plump head!):
        Includes `smug_half`, `clenched_grin`, `wink_smug`, `wide_grin`, `shock`, `shout`, `peaceful`!
        """
        fy = -0.277

        def dot_eyes(tag: str, sx: float = 0.076, z: float = 0.022):
            return [
                _sphere_part(f"{self.name}_{tag}_EL", 0.031, self.mat_ink, (-sx, fy, z), (0.90, 0.25, 1.28), parent=self.head, segs=16),
                _sphere_part(f"{self.name}_{tag}_ER", 0.031, self.mat_ink, (sx, fy, z), (0.90, 0.25, 1.28), parent=self.head, segs=16),
            ]

        def half_lid_eyes(tag: str):
            """Signature `@RicksClips3000` half-lidded flat-top eyes (`step_14_shot_1.png`, `step_95_shot_1.png`)!"""
            return [
                _sphere_part(f"{self.name}_{tag}_HL", 0.030, self.mat_ink, (-0.078, fy, 0.008), (1.02, 0.24, 0.78), parent=self.head, segs=14),
                _sphere_part(f"{self.name}_{tag}_HR", 0.030, self.mat_ink, (0.078, fy, 0.008), (1.02, 0.24, 0.78), parent=self.head, segs=14),
                _box_detail(f"{self.name}_{tag}_LidL", (0.078, 0.016, 0.016), self.mat_ink, (-0.078, fy - 0.004, 0.028), bevel=0.004, parent=self.head),
                _box_detail(f"{self.name}_{tag}_LidR", (0.078, 0.016, 0.016), self.mat_ink, (0.078, fy - 0.004, 0.028), bevel=0.004, parent=self.head),
            ]

        def ring_eyes(tag: str):
            """Signature `@RicksClips3000` wide white eyes with dark border + tiny pin-dot pupils (`step_95_shot_1.png`)!"""
            return [
                _sphere_part(f"{self.name}_{tag}_RBL", 0.058, self.mat_ink, (-0.080, fy + 0.005, 0.022), (1.0, 0.18, 1.04), parent=self.head, segs=18),
                _sphere_part(f"{self.name}_{tag}_RBR", 0.058, self.mat_ink, (0.080, fy + 0.005, 0.022), (1.0, 0.18, 1.04), parent=self.head, segs=18),
                _sphere_part(f"{self.name}_{tag}_RWL", 0.046, self.mat_pure_white, (-0.080, fy - 0.002, 0.022), (1.0, 0.20, 1.04), parent=self.head, segs=18),
                _sphere_part(f"{self.name}_{tag}_RWR", 0.046, self.mat_pure_white, (0.080, fy - 0.002, 0.022), (1.0, 0.20, 1.04), parent=self.head, segs=18),
                _sphere_part(f"{self.name}_{tag}_RPL", 0.014, self.mat_ink, (-0.080, fy - 0.012, 0.022), (1.0, 0.22, 1.0), parent=self.head, segs=12),
                _sphere_part(f"{self.name}_{tag}_RPR", 0.014, self.mat_ink, (0.080, fy - 0.012, 0.022), (1.0, 0.22, 1.0), parent=self.head, segs=12),
            ]

        def high_brows(tag: str, z: float = 0.098, arch: float = 0.016, tilt_l: float = 0.0, tilt_r: float | None = None):
            tr = -tilt_l if tilt_r is None else tilt_r
            return [
                _make_curved_brow(f"{self.name}_{tag}_BL", 0.084, arch, 0.010, self.mat_ink, (-0.082, fy - 0.003, z), rot_y_deg=tilt_l, parent=self.head),
                _make_curved_brow(f"{self.name}_{tag}_BR", 0.084, arch, 0.010, self.mat_ink, (0.082, fy - 0.003, z), rot_y_deg=tr, parent=self.head),
            ]

        def d_grin(tag: str, w: float = 0.20, h: float = 0.086, with_tongue: bool = False):
            m_bg = _make_d_grin_mesh(f"{self.name}_{tag}_M", w, h, self.mat_ink, (0.0, fy - 0.003, -0.054), parent=self.head)
            m_teeth = _make_d_grin_mesh(f"{self.name}_{tag}_Teeth", w * 0.86, h * 0.35, self.mat_pure_white, (0.0, fy - 0.006, -0.057), parent=self.head)
            objs = [m_bg, m_teeth]
            if with_tongue:
                tg = _sphere_part(f"{self.name}_{tag}_Tongue", 0.038, self.mat_tongue, (0.0, fy - 0.006, -0.054 - h * 0.72), (1.35, 0.20, 0.55), parent=self.head, segs=14)
                objs.append(tg)
            self.mouth_talk_objs[tag] = m_bg
            return objs

        def clenched_teeth_grid(tag: str, z: float = -0.078):
            """THE iconic `@RicksClips3000` clenched white teeth grid (`step_91_shot_1.png`, `step_57_shot_3.png`)!"""
            bg = _box_detail(f"{self.name}_{tag}_TGOut", (0.146, 0.012, 0.072), self.mat_ink, (0.0, fy - 0.002, z), bevel=0.022, parent=self.head)
            fg = _box_detail(f"{self.name}_{tag}_TGIn", (0.124, 0.014, 0.052), self.mat_pure_white, (0.0, fy - 0.005, z), bevel=0.016, parent=self.head)
            hline = _box_detail(f"{self.name}_{tag}_TGH", (0.128, 0.016, 0.008), self.mat_ink, (0.0, fy - 0.008, z), bevel=0.002, parent=self.head)
            vlines = [
                _box_detail(f"{self.name}_{tag}_TGV_{i}", (0.008, 0.016, 0.054), self.mat_ink, (vx, fy - 0.008, z), bevel=0.002, parent=self.head)
                for i, vx in enumerate((-0.032, 0.0, 0.032))
            ]
            self.mouth_talk_objs[tag] = bg
            return [bg, fg, hline] + vlines

        # 1. NEUTRAL (crisp oval eyes + high arched brows + gentle smile)
        m_neu = _make_curved_brow(f"{self.name}_NEU_M", 0.088, -0.018, 0.009, self.mat_ink, (0.0, fy - 0.004, -0.074), parent=self.head)
        self.mouth_talk_objs["neutral"] = m_neu
        self.faces["neutral"] = dot_eyes("NEU") + high_brows("NEU", 0.098, 0.015) + [m_neu]

        # 2. SMUG_HALF (signature `@RicksClips3000` half-lidded eyes + cocked brow + sly smirk!)
        m_smg = _make_curved_brow(f"{self.name}_SMG_M", 0.072, -0.012, 0.009, self.mat_ink, (0.010, fy - 0.004, -0.074), rot_y_deg=-9.0, parent=self.head)
        self.mouth_talk_objs["smug_half"] = m_smg
        self.faces["smug_half"] = half_lid_eyes("SMG") + high_brows("SMG", 0.088, 0.008, tilt_l=8.0, tilt_r=14.0) + [m_smg]
        self.faces["suspicious"] = self.faces["smug_half"]

        # 3. CLENCHED_GRIN (signature `@RicksClips3000` `^ ^` happy eyes + clenched teeth grid!)
        cl_eyes = [
            _make_curved_brow(f"{self.name}_CLN_EL", 0.072, 0.024, 0.010, self.mat_ink, (-0.078, fy - 0.004, 0.018), parent=self.head),
            _make_curved_brow(f"{self.name}_CLN_ER", 0.072, 0.024, 0.010, self.mat_ink, (0.078, fy - 0.004, 0.018), parent=self.head),
        ]
        self.faces["clenched_grin"] = cl_eyes + high_brows("CLN", 0.104, 0.014) + clenched_teeth_grid("clenched_grin")

        # 4. WINK_SMUG (iconic Lottery Winner `step_57_shot_3.png`: `>` wink + open eye + clenched teeth!)
        wk_eyes = [
            _box_detail(f"{self.name}_WNK_L1", (0.062, 0.014, 0.013), self.mat_ink, (-0.080, fy - 0.004, 0.030), rot_deg=(0, -22, 0), bevel=0.004, parent=self.head),
            _box_detail(f"{self.name}_WNK_L2", (0.062, 0.014, 0.013), self.mat_ink, (-0.080, fy - 0.004, 0.008), rot_deg=(0, 22, 0), bevel=0.004, parent=self.head),
            _sphere_part(f"{self.name}_WNK_ER", 0.031, self.mat_ink, (0.080, fy, 0.016), (1.0, 0.24, 0.85), parent=self.head, segs=14),
            _box_detail(f"{self.name}_WNK_LidR", (0.074, 0.015, 0.014), self.mat_ink, (0.080, fy - 0.004, 0.034), bevel=0.004, parent=self.head),
        ]
        self.faces["wink_smug"] = wk_eyes + high_brows("WNK", 0.098, 0.012, tilt_l=10.0, tilt_r=6.0) + clenched_teeth_grid("wink_smug")

        # 5. GRIN / WIDE_GRIN (tall oval eyes + wide open D-grin with upper teeth + tongue!)
        self.faces["grin"] = dot_eyes("GRN") + high_brows("GRN", 0.104, 0.018) + d_grin("grin", 0.20, 0.088, with_tongue=True)
        self.faces["wide_grin"] = self.faces["grin"]

        # 6. HAPPY (closed `^ ^` happy arc eyes + high brows + wide D-grin with tongue!)
        hap_eyes = [
            _make_curved_brow(f"{self.name}_HAP_EL", 0.072, 0.022, 0.010, self.mat_ink, (-0.078, fy - 0.004, 0.018), parent=self.head),
            _make_curved_brow(f"{self.name}_HAP_ER", 0.072, 0.022, 0.010, self.mat_ink, (0.078, fy - 0.004, 0.018), parent=self.head),
        ]
        self.faces["happy"] = hap_eyes + high_brows("HAP", 0.104, 0.016) + d_grin("happy", 0.20, 0.088, with_tongue=True)

        # 7. SHOCK (large white circle eyes + pin-dot pupils + high brows + dark oval 'O' mouth!)
        m_shk = _sphere_part(f"{self.name}_SHK_M", 0.034, self.mat_ink, (0.0, fy - 0.004, -0.080), (0.82, 0.22, 1.25), parent=self.head, segs=16)
        self.mouth_talk_objs["shock"] = m_shk
        self.faces["shock"] = ring_eyes("SHK") + high_brows("SHK", 0.112, 0.020) + [m_shk]

        # 8. SHOUT (angry/yelling face from `step_42_shot_1.png`: V-brows + oval eyes + big open mouth w/ tongue!)
        m_sht = _sphere_part(f"{self.name}_SHT_M", 0.062, self.mat_ink, (0.0, fy - 0.004, -0.078), (0.95, 0.22, 1.18), parent=self.head, segs=16)
        m_sht_tg = _sphere_part(f"{self.name}_SHT_Tg", 0.036, self.mat_tongue, (0.0, fy - 0.008, -0.108), (1.15, 0.20, 0.55), parent=self.head, segs=12)
        self.mouth_talk_objs["shout"] = m_sht
        self.faces["shout"] = dot_eyes("SHT") + high_brows("SHT", 0.088, 0.006, tilt_l=-22.0) + [m_sht, m_sht_tg]

        # 9. NERVOUS / PANIC (ring eyes + worried tilted brows + wavy squiggle mouth!)
        m_nrv = _make_curved_brow(f"{self.name}_NRV_M1", 0.058, 0.011, 0.008, self.mat_ink, (-0.026, fy - 0.004, -0.082), parent=self.head)
        m_nrv2 = _make_curved_brow(f"{self.name}_NRV_M2", 0.058, -0.011, 0.008, self.mat_ink, (0.026, fy - 0.004, -0.082), parent=self.head)
        self.mouth_talk_objs["nervous"] = m_nrv
        self.faces["nervous"] = ring_eyes("NRV") + high_brows("NRV", 0.106, 0.010, tilt_l=16.0) + [m_nrv, m_nrv2]

        # 10. ANGRY (sharp V-brows + half-lidded eyes + curved frown!)
        m_ang = _make_d_grin_mesh(f"{self.name}_ANG_M", 0.115, 0.040, self.mat_ink, (0.0, fy - 0.004, -0.080), parent=self.head, flip_frown=True)
        self.mouth_talk_objs["angry"] = m_ang
        self.faces["angry"] = dot_eyes("ANG") + high_brows("ANG", 0.084, 0.004, tilt_l=-24.0) + [m_ang]

        # 11. PEACEFUL (gentle closed `u u` sleeping/calm eyes + tiny mouth from `step_22_shot_1.png`)
        pc_eyes = [
            _make_curved_brow(f"{self.name}_PC_EL", 0.070, -0.018, 0.009, self.mat_ink, (-0.078, fy - 0.004, 0.016), parent=self.head),
            _make_curved_brow(f"{self.name}_PC_ER", 0.070, -0.018, 0.009, self.mat_ink, (0.078, fy - 0.004, 0.016), parent=self.head),
        ]
        m_pc = _sphere_part(f"{self.name}_PC_M", 0.018, self.mat_ink, (0.0, fy - 0.004, -0.076), (1.35, 0.22, 0.65), parent=self.head, segs=12)
        self.mouth_talk_objs["peaceful"] = m_pc
        self.faces["peaceful"] = pc_eyes + high_brows("PC", 0.092, 0.010) + [m_pc]

        # 12. LAUGH (`><` chevrons + wide D-grin with tongue!)
        lgh_eyes = [
            _box_detail(f"{self.name}_LGH_L1", (0.062, 0.014, 0.013), self.mat_ink, (-0.080, fy - 0.004, 0.030), rot_deg=(0, -24, 0), bevel=0.004, parent=self.head),
            _box_detail(f"{self.name}_LGH_L2", (0.062, 0.014, 0.013), self.mat_ink, (-0.080, fy - 0.004, 0.008), rot_deg=(0, 24, 0), bevel=0.004, parent=self.head),
            _box_detail(f"{self.name}_LGH_R1", (0.062, 0.014, 0.013), self.mat_ink, (0.080, fy - 0.004, 0.030), rot_deg=(0, 24, 0), bevel=0.004, parent=self.head),
            _box_detail(f"{self.name}_LGH_R2", (0.062, 0.014, 0.013), self.mat_ink, (0.080, fy - 0.004, 0.008), rot_deg=(0, -24, 0), bevel=0.004, parent=self.head),
        ]
        self.faces["laugh"] = lgh_eyes + high_brows("LGH", 0.106, 0.016) + d_grin("laugh", 0.205, 0.092, with_tongue=True)

        # 13. GLOWING EYES (for Shadow Entity / Doppelgänger!)
        self.faces["glowing_eyes"] = [
            _sphere_part(f"{self.name}_GLW_L", 0.034, self.mat_eye_glow, (-0.080, fy - 0.010, 0.020), (1.05, 0.35, 1.15), parent=self.head, segs=14),
            _sphere_part(f"{self.name}_GLW_R", 0.034, self.mat_eye_glow, (0.080, fy - 0.010, 0.020), (1.05, 0.35, 1.15), parent=self.head, segs=14),
        ]

    # -----------------------------------------------------------------------
    # 100% Per-Frame (`step=1`) Butter-Smooth Animation API (ZERO Stutter!)
    # -----------------------------------------------------------------------
    def set_face(self, expr: str, frame: int | None = None):
        if expr not in self.faces:
            expr = "neutral"
        active_set = set(self.faces[expr])
        seen: set[bpy.types.Object] = set()
        for objs in self.faces.values():
            for o in objs:
                if o in seen:
                    continue
                seen.add(o)
                hide = o not in active_set
                o.hide_viewport = hide
                o.hide_render = hide
                if frame is not None:
                    o.keyframe_insert("hide_viewport", frame=frame)
                    o.keyframe_insert("hide_render", frame=frame)

    def set_sweat(self, visible: bool, frame: int | None = None):
        self.sweat.hide_viewport = not visible
        self.sweat.hide_render = not visible
        if frame is not None:
            self.sweat.keyframe_insert("hide_viewport", frame=frame)
            self.sweat.keyframe_insert("hide_render", frame=frame)

    def set_headphones(self, visible: bool):
        for o in self.hp_objs:
            o.hide_viewport = not visible
            o.hide_render = not visible

    def _set_arm_curve_frame(self, side: str, elbow_rel: tuple[float, float, float], hand_rel: tuple[float, float, float], frame: int | None = None):
        sh = self.sh_l_pos if side == "L" else self.sh_r_pos
        cu_obj = self.arm_curve_l if side == "L" else self.arm_curve_r
        hd_obj = self.hand_l if side == "L" else self.hand_r
        pts = cu_obj.data.splines[0].points
        p0 = (sh.x, sh.y, sh.z)
        p1 = (sh.x + elbow_rel[0], sh.y + elbow_rel[1], sh.z + elbow_rel[2])
        p2 = (sh.x + hand_rel[0], sh.y + hand_rel[1], sh.z + hand_rel[2])
        for i, co in enumerate(_eval_quad_bezier(p0, p1, p2)):
            pts[i].co = co
            if frame is not None:
                pts[i].keyframe_insert("co", frame=frame)
        hd_obj.location = p2
        if frame is not None:
            hd_obj.keyframe_insert("location", frame=frame)

    def _set_leg_curve_frame(self, side: str, knee_rel: tuple[float, float, float], ankle_rel: tuple[float, float, float], foot_pitch_deg: float = 0.0, frame: int | None = None):
        hp = self.hip_l_pos if side == "L" else self.hip_r_pos
        cu_obj = self.leg_curve_l if side == "L" else self.leg_curve_r
        ft_obj = self.foot_l if side == "L" else self.foot_r
        pts = cu_obj.data.splines[0].points
        p0 = (hp.x, hp.y, hp.z)
        p1 = (hp.x + knee_rel[0], hp.y + knee_rel[1], hp.z + knee_rel[2])
        p2 = (hp.x + ankle_rel[0], hp.y + ankle_rel[1], hp.z + ankle_rel[2])
        for i, co in enumerate(_eval_quad_bezier(p0, p1, p2)):
            pts[i].co = co
            if frame is not None:
                pts[i].keyframe_insert("co", frame=frame)
        ft_obj.location = (p2[0], p2[1] - 0.024, p2[2] - 0.005)
        ft_obj.rotation_euler = (math.radians(foot_pitch_deg), 0.0, 0.0)
        if frame is not None:
            ft_obj.keyframe_insert("location", frame=frame)
            ft_obj.keyframe_insert("rotation_euler", frame=frame)

    def set_static_pose(self, pose_name: str = "hang", head_tilt_deg: float = 0.0):
        pose = ARM_POSES.get(pose_name, ARM_POSES["hang"])
        self._set_arm_curve_frame("L", pose["L"][0], pose["L"][1], frame=None)
        self._set_arm_curve_frame("R", pose["R"][0], pose["R"][1], frame=None)
        self.head.rotation_euler = (0.0, math.radians(head_tilt_deg), 0.0)

    def walk_to(self, f_start: int, f_end: int, p0: tuple[float, float, float], p1: tuple[float, float, float], fps: int = 24, sprint: bool = False):
        """
        100% Per-Frame (`step=1`) Butter-Smooth Bezier Walk/Sprint Cycle:
          - Auto-facing `atan2(dx, -dy)` so character NEVER moonwalks!
          - Agile curved stick legs + opposite curved stick arms!
        """
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        if abs(dx) > 1e-4 or abs(dy) > 1e-4:
            self.root.rotation_euler.z = math.atan2(dx, -dy)
            self.root.keyframe_insert("rotation_euler", index=2, frame=f_start)

        total = max(2, f_end - f_start)
        step_f = 13.0 if sprint else 20.0
        stride_y = 0.18 if sprint else 0.13
        lift_z = 0.12 if sprint else 0.075
        lean_x = 12.0 if sprint else 4.5

        for f in range(f_start, f_end + 1, 1):
            u = (f - f_start) / float(total)
            env = min(1.0, (f - f_start) / 6.0, (f_end - f + 1) / 6.0)
            s_pos = u * 0.85 + _smoothstep(u) * 0.15
            self.root.location = (p0[0] + dx * s_pos, p0[1] + dy * s_pos, p0[2] + (p1[2] - p0[2]) * s_pos)
            self.root.keyframe_insert("location", frame=f)

            ph = ((f - f_start) / step_f) * 2.0 * math.pi
            sl = math.sin(ph) * env
            sr = -sl
            cl = max(0.0, math.cos(ph)) * env
            cr = max(0.0, -math.cos(ph)) * env

            self._set_leg_curve_frame("L", (0.0, -sl * stride_y * 0.55 - cl * 0.05, -0.25 + cl * lift_z * 0.6), (0.0, -sl * stride_y, -0.51 + cl * lift_z), foot_pitch_deg=sl * 18.0, frame=f)
            self._set_leg_curve_frame("R", (0.0, -sr * stride_y * 0.55 - cr * 0.05, -0.25 + cr * lift_z * 0.6), (0.0, -sr * stride_y, -0.51 + cr * lift_z), foot_pitch_deg=sr * 18.0, frame=f)

            self._set_arm_curve_frame("L", (-0.08, sr * 0.06 - 0.02, -0.17), (-0.06, sr * 0.14 - 0.03, -0.34 + abs(sr) * 0.04), frame=f)
            self._set_arm_curve_frame("R", (0.08, sl * 0.06 - 0.02, -0.17), (0.06, sl * 0.14 - 0.03, -0.34 + abs(sl) * 0.04), frame=f)

            bob = abs(math.sin(ph)) * (0.050 if sprint else 0.030) * env
            self.pelvis.location.z = 0.50 + bob
            self.pelvis.keyframe_insert("location", index=2, frame=f)
            self.torso.rotation_euler = (math.radians(lean_x * env), math.radians(sl * 3.2), math.radians(sl * 5.0))
            self.head.rotation_euler = (math.radians(-lean_x * 0.5 * env), math.radians(-sl * 2.2), math.radians(-sl * 3.5))
            self.torso.keyframe_insert("rotation_euler", frame=f)
            self.head.keyframe_insert("rotation_euler", frame=f)

    def perform(self, f_start: int, f_end: int, pose_a: str = "hang", pose_b: str = "talk_open", fps: int = 24, talk: bool = True):
        """100% Per-Frame (`step=1`) Fluid Acting Performance with organic weight-shift & mouth talk-flap!"""
        pa = ARM_POSES.get(pose_a, ARM_POSES["hang"])
        pb = ARM_POSES.get(pose_b, ARM_POSES["talk_open"])

        for f in range(f_start, f_end + 1, 1):
            t = (f - f_start) / float(fps)
            w = 0.5 - 0.5 * math.cos(min(1.0, t / 0.45) * math.pi)
            drift = 0.18 * math.sin(t * 2.2)
            blend = max(0.0, min(1.0, w * 0.82 + drift))

            for side in ("L", "R"):
                el = _lerp3(pa[side][0], pb[side][0], blend)
                hd = _lerp3(pa[side][1], pb[side][1], blend)
                hd = (hd[0], hd[1] + 0.012 * math.sin(t * 2.6), hd[2] + 0.015 * math.cos(t * 2.1))
                self._set_arm_curve_frame(side, el, hd, frame=f)

            self.pelvis.location.z = 0.50 + 0.012 * math.sin(t * 2.1)
            self.pelvis.keyframe_insert("location", index=2, frame=f)
            self.torso.rotation_euler = (math.radians(1.8 * math.sin(t * 1.5)), math.radians(1.6 * math.cos(t * 1.1)), math.radians(2.5 * math.sin(t * 0.9)))
            self.head.rotation_euler = (math.radians(3.2 * math.sin(t * 2.1)), math.radians(3.8 * math.sin(t * 1.2)), math.radians(6.5 * math.sin(t * 0.85)))
            self.torso.keyframe_insert("rotation_euler", frame=f)
            self.head.keyframe_insert("rotation_euler", frame=f)

            if talk:
                flap = 0.82 + 0.28 * abs(math.sin(t * 9.5))
                for m_obj in self.mouth_talk_objs.values():
                    m_obj.scale = (1.0, 1.0, flap)
                    m_obj.keyframe_insert("scale", frame=f)


def spawn_character(archetype: str = "midnight_kid", name: str | None = None, location=(0.0, 0.0, 0.0), scale: float = 1.0) -> StudioCharacterV80:
    """1-Line Spawner for any Studio v8.4 `@RicksClips3000`-Style Character Archetype!"""
    cname = name or f"Char_{archetype}"
    return StudioCharacterV80(name=cname, archetype=archetype, location=location, scale=scale)
