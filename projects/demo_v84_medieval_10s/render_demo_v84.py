"""
Studio v8.4 10-Second `@RicksClips3000` Medieval Time-Travel Demo (`demo_v84_medieval_10s`)
Proves EVERY Studio v8.4 Upgrade in 4 Snappy Shots (~10-12s @ 24fps, 1080x1920):
  - Shot 1 (`Col_Market`): Medieval cobblestone market twilight — Kid walks forward cleanly (`walk_to`, ZERO moonwalk!)
    past 3 reacting medieval townsfolk + `"YE OLDE TURNIP SHOP"` & `"ROYAL DECREE 1348"` signs + wooden wine barrels!
  - Shot 2 (`Col_Market` POV): Signature `@RicksClips3000` First-Person POV — slim stick hand clicks red button on 3D
    flashlight -> blinding 3D golden beam + shock ring + 3D `!` pop-in blinds the panicked medieval crowd!
  - Shot 3 (`Col_Throne`): Grand 3D Castle Throne Hall — 5 diverse v8.4 characters (Kid, King, Queen, Knight, Wizard)
    with volumetric sunbeams, Poly Haven castle walls/chandelier/shield/sword/goblets & `"ROYAL THRONE HALL"` banner!
  - Shot 4 (`Col_Cutaway` -> Dark Throne): Signature `@RicksClips3000` 3D Inside-Flashlight Mechanism Cutaway showing
    brass spring, copper coils & glowing red `1%` battery dying -> instant plunge into dark blue hall as Guards glare!
"""

from __future__ import annotations

import json
import math
import shutil
import subprocess
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, r"d:\YTB_SHORT\assets\blender")
from character_roster_v80 import (  # noqa: E402
    spawn_character,
    srgb_to_lin,
    add_ink_outline,
    get_toon_mat,
    get_solid_ink_mat,
)
from studio_v65_ultra import (  # noqa: E402
    setup_ultra_render,
    setup_hdri_sky,
    load_pbr_texture,
    import_polyhaven_model,
    animate_cam_dynamic,
    add_sunbeam_window,
)
from studio_v80_fx import (  # noqa: E402
    spawn_dust_motes_3d,
    spawn_3d_comic_mark,
    spawn_3d_shock_ring,
)

PROJECT_DIR = Path(r"d:\YTB_SHORT\projects\demo_v84_medieval_10s")
TEX_DIR = PROJECT_DIR / "tex"
QA_DIR = PROJECT_DIR / "qa_stills"
CLIPS_DIR = PROJECT_DIR / "clips"
TMP_DIR = PROJECT_DIR / "tmp_frames"
TIMING_PATH = Path(r"d:\YTB_SHORT\animated-shorts\episodes\demo_v84\timing.json")
FPS = 24


def move_to_col(obj: bpy.types.Object, col: bpy.types.Collection, recursive: bool = True):
    objs = [obj] + (list(obj.children_recursive) if recursive else [])
    for o in objs:
        for c in list(o.users_collection):
            c.objects.unlink(o)
        col.objects.link(o)


def make_col(name: str) -> bpy.types.Collection:
    c = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(c)
    return c


def set_active_cols(col_map: dict[str, bpy.types.Collection], active_names: set[str]):
    for k, c in col_map.items():
        hide = k not in active_names
        c.hide_viewport = hide
        c.hide_render = hide


def add_box(name: str, loc, scale, mat, col, rot_deg=(0, 0, 0), bevel: float = 0.0, outline: float = 0.0):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    o = bpy.context.active_object
    o.name = name
    o.scale = scale
    o.rotation_euler = tuple(math.radians(a) for a in rot_deg)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel > 0:
        b = o.modifiers.new("Bevel", "BEVEL")
        b.width = bevel
        b.segments = 2
    o.data.materials.append(mat)
    if outline > 0:
        add_ink_outline(o, outline)
    move_to_col(o, col, recursive=False)
    return o


def add_sign_board(name: str, img_path: Path, loc, width: float, height: float, col, rot_deg=(90, 0, 0), emit: float = 0.42, outline: float = 0.015):
    """Crisp readable in-world 3D wooden sign board with subtle `@RicksClips3000` ink outline!"""
    root = bpy.data.objects.new(f"{name}_Root", None)
    root.location = loc
    root.rotation_euler = tuple(math.radians(a) for a in rot_deg)
    col.objects.link(root)

    # Back plank backing
    mat_back = get_toon_mat(f"{name}_BackMat", "#3D2514", emit=0.14, rough=0.82)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, -0.025))
    bk = bpy.context.active_object
    bk.name = f"{name}_Back"
    bk.scale = (width + 0.06, height + 0.06, 0.045)
    bpy.ops.object.transform_apply(scale=True)
    bk.data.materials.append(mat_back)
    if outline > 0:
        add_ink_outline(bk, outline)
    bk.parent = root
    move_to_col(bk, col, recursive=False)

    # Front printed image plane
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(0, 0, 0.002))
    pl = bpy.context.active_object
    pl.name = f"{name}_Face"
    pl.scale = (width, height, 1.0)
    bpy.ops.object.transform_apply(scale=True)
    mat = bpy.data.materials.new(f"{name}_ImgMat")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(img_path), check_existing=True)
    bsdf.inputs["Roughness"].default_value = 0.72
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = emit
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    pl.data.materials.append(mat)
    pl.parent = root
    move_to_col(pl, col, recursive=False)
    return root


def build_wood_wine_barrel(name: str, loc, mat_wood, mat_iron, col, scale: float = 1.0):
    """Authentic Medieval Wooden Wine Barrel with dark iron hoops + subtle ink outline (ZERO modern oil drums!)."""
    root = bpy.data.objects.new(f"{name}_Root", None)
    root.location = loc
    root.scale = (scale, scale, scale)
    col.objects.link(root)

    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.32, depth=0.86, location=(0, 0, 0.43))
    body = bpy.context.active_object
    body.name = f"{name}_Staves"
    # Bulge center slightly for authentic wine barrel silhouette
    for v in body.data.vertices:
        z_norm = abs(v.co.z) / 0.43
        bulge = 1.0 + 0.14 * (1.0 - z_norm * z_norm)
        v.co.x *= bulge
        v.co.y *= bulge
    bpy.ops.object.shade_smooth()
    body.data.materials.append(mat_wood)
    add_ink_outline(body, 0.014)
    body.parent = root
    move_to_col(body, col, recursive=False)

    for hz, hr in ((0.14, 0.355), (0.43, 0.370), (0.72, 0.355)):
        bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=hr, depth=0.05, location=(0, 0, hz))
        hoop = bpy.context.active_object
        hoop.name = f"{name}_Hoop_{hz}"
        hoop.data.materials.append(mat_iron)
        bpy.ops.object.shade_smooth()
        hoop.parent = root
        move_to_col(hoop, col, recursive=False)
    return root


def build_3d_flashlight(name: str, col, scale: float = 1.0, parent=None, loc=(0, 0, 0), rot_deg=(0, 0, 0)):
    """Detailed metallic 3D Tactical Flashlight with glowing red click button & lens!"""
    root = bpy.data.objects.new(f"{name}_Root", None)
    root.location = loc
    root.rotation_euler = tuple(math.radians(a) for a in rot_deg)
    root.scale = (scale, scale, scale)
    col.objects.link(root)
    if parent:
        root.parent = parent

    mat_metal = get_toon_mat(f"{name}_Alum", "#2E3542", emit=0.14, rough=0.30, metallic=0.82)
    mat_ring = get_toon_mat(f"{name}_GoldRing", "#D9A438", emit=0.22, rough=0.28, metallic=0.85)
    mat_btn = get_toon_mat(f"{name}_RedBtn", "#FF2A2A", emit=1.6, rough=0.30)
    mat_lens = get_toon_mat(f"{name}_LensGlow", "#FFF6C2", emit=12.0, rough=0.10)

    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.045, depth=0.34, location=(0, 0, 0), rotation=(math.radians(90), 0, 0))
    tube = bpy.context.active_object
    tube.name = f"{name}_Tube"
    tube.data.materials.append(mat_metal)
    bpy.ops.object.shade_smooth()
    add_ink_outline(tube, 0.008)
    tube.parent = root
    move_to_col(tube, col, recursive=False)

    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.068, depth=0.095, location=(0, -0.19, 0), rotation=(math.radians(90), 0, 0))
    head = bpy.context.active_object
    head.name = f"{name}_Head"
    head.data.materials.append(mat_metal)
    bpy.ops.object.shade_smooth()
    add_ink_outline(head, 0.009)
    head.parent = root
    move_to_col(head, col, recursive=False)

    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.071, depth=0.022, location=(0, -0.15, 0), rotation=(math.radians(90), 0, 0))
    ring = bpy.context.active_object
    ring.name = f"{name}_Ring"
    ring.data.materials.append(mat_ring)
    bpy.ops.object.shade_smooth()
    ring.parent = root
    move_to_col(ring, col, recursive=False)

    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.020, depth=0.024, location=(0, -0.04, 0.048))
    btn = bpy.context.active_object
    btn.name = f"{name}_RedButton"
    btn.data.materials.append(mat_btn)
    bpy.ops.object.shade_smooth()
    btn.parent = root
    move_to_col(btn, col, recursive=False)

    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.058, depth=0.012, location=(0, -0.238, 0), rotation=(math.radians(90), 0, 0))
    lens = bpy.context.active_object
    lens.name = f"{name}_Lens"
    lens.data.materials.append(mat_lens)
    bpy.ops.object.shade_smooth()
    lens.parent = root
    move_to_col(lens, col, recursive=False)

    return root, lens, mat_lens, btn


def make_light_beam_cone(name: str, loc, rot_deg, length: float, rad_end: float, col):
    """Translucent glowing golden-white volumetric 3D beam cone for dramatic flashlight blast!"""
    bpy.ops.mesh.primitive_cone_add(vertices=28, radius1=rad_end, radius2=0.06, depth=length, location=(0, 0, 0))
    o = bpy.context.active_object
    o.name = name
    # Shift pivot to tip so beam shoots cleanly along -Y
    for v in o.data.vertices:
        v.co.z -= length * 0.5
    o.location = loc
    o.rotation_euler = tuple(math.radians(a) for a in rot_deg)
    bpy.ops.object.shade_smooth()
    mat = bpy.data.materials.new(f"{name}_Mat")
    mat.use_nodes = True
    try:
        mat.surface_render_method = "DITHERED"
    except Exception:
        pass
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (1.0, 0.94, 0.68, 1.0)
    em.inputs["Strength"].default_value = 3.2
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    mix.inputs[0].default_value = 0.24
    nt.links.new(tr.outputs["BSDF"], mix.inputs[1])
    nt.links.new(em.outputs["Emission"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    o.data.materials.append(mat)
    move_to_col(o, col, recursive=False)
    return o


def build_all_sets_and_shots(timing: dict):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    total_frames = sum(max(12, round((s["end"] - s["start"]) * FPS)) for s in timing["shots"])
    setup_ultra_render(scene, mode="eevee", frames=total_frames, fps=FPS, samples=16, exposure=0.22, motion_blur=False)

    # Rich blue-hour medieval twilight HDRI (`blaubeuren_night_2k.hdr`!) — fog_density=0.0 for lossless fast EEVEE!
    setup_hdri_sky(scene, "blaubeuren_night", strength=0.72, rotation_z_deg=35.0, fog_density=0.0)

    col_market = make_col("Col_Market")
    col_throne = make_col("Col_Throne")
    col_cutaway = make_col("Col_Cutaway")
    col_map = {"Market": col_market, "Throne": col_throne, "Cutaway": col_cutaway}

    # Shared 6-map Poly Haven PBR Materials (chunky authentic medieval UV scale — ZERO noisy tiny tiles!)
    mat_cobble = load_pbr_texture("PBR_Cobble", "mossy_cobblestone", uv_scale=1.15, roughness_mult=0.76)
    mat_castle = load_pbr_texture("PBR_CastleWall", "castle_brick_01", uv_scale=0.85, roughness_mult=0.88)
    mat_throne_wall = load_pbr_texture("PBR_ThroneWall", "castle_brick_07", uv_scale=0.78, roughness_mult=0.88)
    mat_timber = load_pbr_texture("PBR_Timber", "beam_wall_01", uv_scale=0.95, roughness_mult=0.85)
    mat_roof = load_pbr_texture("PBR_Roof", "clay_roof_tiles", uv_scale=1.25, roughness_mult=0.82)
    mat_wood = load_pbr_texture("PBR_DarkWood", "dark_wooden_planks", uv_scale=1.10, roughness_mult=0.80)
    mat_carpet = load_pbr_texture("PBR_Carpet", "dirty_carpet", uv_scale=1.4, tint=(0.68, 0.10, 0.14, 1.0), tint_factor=0.72, roughness_mult=0.90)
    mat_iron = get_toon_mat("PBR_Iron", "#2C3038", emit=0.06, rough=0.42, metallic=0.85)
    mat_gold = get_toon_mat("PBR_GoldTrim", "#E8B429", emit=0.25, rough=0.32, metallic=0.80)
    mat_crimson = get_toon_mat("PBR_CrimsonCloth", "#8E1B24", emit=0.20, rough=0.86)

    # =========================================================================
    # LOCATION A: MEDIEVAL VILLAGE MARKET SQUARE (`Col_Market`, Shots 1 & 2)
    # =========================================================================
    add_box("Mkt_Street", (0, 2.0, -0.10), (16.0, 24.0, 0.20), mat_cobble, col_market)
    # Left & Right Medieval Timber-Framed Houses + Clay Tile Roofs
    add_box("Mkt_HouseL_Base", (-4.8, 3.0, 1.8), (3.4, 14.0, 3.6), mat_castle, col_market)
    add_box("Mkt_HouseL_Top", (-4.6, 3.0, 4.9), (3.8, 14.2, 2.8), mat_timber, col_market)
    add_box("Mkt_RoofL", (-4.3, 3.0, 6.9), (4.6, 14.6, 0.35), mat_roof, col_market, rot_deg=(0, 28, 0))

    add_box("Mkt_HouseR_Base", (4.8, 3.0, 1.8), (3.4, 14.0, 3.6), mat_castle, col_market)
    add_box("Mkt_HouseR_Top", (4.6, 3.0, 4.9), (3.8, 14.2, 2.8), mat_timber, col_market)
    add_box("Mkt_RoofR", (4.3, 3.0, 6.9), (4.6, 14.6, 0.35), mat_roof, col_market, rot_deg=(0, -28, 0))

    # Distant Medieval Castle Gate Archway framing the street end!
    add_box("Mkt_GateWall", (0.0, 11.5, 4.2), (11.0, 1.2, 8.4), mat_castle, col_market)
    for gx in (-2.6, 2.6):
        add_box(f"Mkt_Tower_{gx}", (gx, 11.0, 5.2), (2.4, 2.4, 10.4), mat_castle, col_market, outline=0.016)
    gate_door = import_polyhaven_model("large_castle_door", (0.0, 10.8, 0.0), target_height=4.2)
    if gate_door:
        move_to_col(gate_door, col_market)

    # Wooden Market Stall on Left ("YE OLDE TURNIP SHOP"!) + Crates + Wine Barrels + Props
    add_box("Mkt_StallCounter", (-2.35, 3.6, 0.48), (1.35, 2.5, 0.96), mat_wood, col_market, bevel=0.02, outline=0.014)
    for py in (2.45, 4.75):
        add_box(f"Mkt_StallPost_{py}", (-2.9, py, 1.35), (0.14, 0.14, 2.7), mat_wood, col_market, outline=0.010)
        add_box(f"Mkt_StallPostF_{py}", (-1.75, py, 1.25), (0.12, 0.12, 2.5), mat_wood, col_market, outline=0.010)
    add_box("Mkt_StallAwning", (-2.32, 3.6, 2.68), (1.85, 2.85, 0.12), mat_crimson, col_market, rot_deg=(0, 16, 0), outline=0.014)
    add_sign_board("Sign_Turnip", TEX_DIR / "sign_turnip_shop.png", (-1.58, 3.45, 3.05), 2.05, 0.76, col_market, rot_deg=(90, 0, -24), emit=0.52)

    # Foreground Right Signpost (Layer G parallax + readable comedic decree!)
    add_box("Mkt_DecreePost", (1.85, 0.35, 1.35), (0.18, 0.18, 2.7), mat_wood, col_market, outline=0.012)
    add_sign_board("Sign_Decree", TEX_DIR / "sign_tax_notice.png", (1.68, 0.25, 1.65), 0.72, 0.90, col_market, rot_deg=(90, 0, 22))

    # Authentic Wooden Wine Barrels (ZERO metal oil drums!) + Poly Haven Brass/Ceramic Clutter!
    build_wood_wine_barrel("Mkt_WineB1", (2.35, 3.1, 0.0), mat_wood, mat_iron, col_market, scale=1.0)
    build_wood_wine_barrel("Mkt_WineB2", (2.55, 4.05, 0.0), mat_wood, mat_iron, col_market, scale=0.92)
    build_wood_wine_barrel("Mkt_WineB3", (-2.15, 6.2, 0.0), mat_wood, mat_iron, col_market, scale=1.05)

    for mname, mloc, mh in (
        ("WoodenTable_01", (2.25, 5.6, 0.0), 0.85),
        ("Lantern_01", (-1.85, 2.85, 0.96), 0.42),
        ("brass_diya_lantern", (2.35, 3.1, 0.86), 0.34),
        ("brass_pot_01", (-2.15, 3.55, 0.96), 0.32),
        ("jug_01", (-2.10, 4.25, 0.96), 0.36),
        ("brass_goblets", (2.25, 5.6, 0.86), 0.24),
    ):
        obj = import_polyhaven_model(mname, mloc, target_height=mh)
        if obj:
            move_to_col(obj, col_market)

    # Rich Warm-vs-Cool Medieval Twilight Contrast (saturated blue sky vs localized warm orange lanterns!)
    for idx, (lx, ly, lz, en) in enumerate(((-1.6, 2.7, 1.55, 380), (2.2, 3.0, 1.65, 340), (0.0, 8.8, 3.4, 520))):
        l = bpy.data.objects.new(f"Mkt_WarmLight_{idx}", bpy.data.lights.new(f"Mkt_WarmLight_{idx}", "POINT"))
        l.data.energy = en
        l.data.color = (1.0, 0.58, 0.20)
        l.data.shadow_soft_size = 0.45
        l.location = (lx, ly, lz)
        col_market.objects.link(l)

    l_mkt_fill = bpy.data.objects.new("Mkt_CoolSky", bpy.data.lights.new("Mkt_CoolSky", "AREA"))
    l_mkt_fill.data.energy = 820
    l_mkt_fill.data.size = 6.5
    l_mkt_fill.data.color = (0.34, 0.56, 1.0)
    l_mkt_fill.location = (0.0, -3.5, 5.4)
    l_mkt_fill.rotation_euler = (math.radians(48), 0, 0)
    col_market.objects.link(l_mkt_fill)

    # Subtle fine background dust motes (Layer F — scaled small so never distracting!)
    for dm in spawn_dust_motes_3d("MktDust", center=(0.0, 4.0, 2.1), span=(5.5, 6.0, 2.4), count=18, f_start=1, f_end=total_frames, seed=11):
        dm.scale = (0.35, 0.35, 0.35)
        move_to_col(dm, col_market)

    # Characters in Market (5 distinct Studio v8.4 `@RicksClips3000` characters, cleanly spaced with ZERO overlap!)
    kid_m = spawn_character("midnight_kid", name="MktKid", location=(0.0, 4.6, 0.0), scale=1.0)
    kid_m.set_headphones(False)
    move_to_col(kid_m.root, col_market)

    merch_m = spawn_character("medieval_merchant", name="MktMerch", location=(-1.35, 4.1, 0.0), scale=1.02)
    merch_m.root.rotation_euler.z = math.radians(38)
    move_to_col(merch_m.root, col_market)

    peas_m = spawn_character("medieval_peasant", name="MktPeas", location=(1.25, 4.5, 0.0), scale=0.98)
    peas_m.root.rotation_euler.z = math.radians(-32)
    move_to_col(peas_m.root, col_market)

    guard_m = spawn_character("medieval_guard", name="MktGuard", location=(-0.10, 6.2, 0.0), scale=1.06)
    guard_m.root.rotation_euler.z = math.radians(4)
    move_to_col(guard_m.root, col_market)

    child_m = spawn_character("medieval_child", name="MktChild", location=(1.55, 2.85, 0.0), scale=1.0)
    child_m.root.rotation_euler.z = math.radians(-58)
    move_to_col(child_m.root, col_market)

    # Kid's held 3D flashlight in Shot 1 (attached cleanly to right hand!)
    fl_s1, _, _, _ = build_3d_flashlight("FlashS1", col_market, scale=0.95, parent=kid_m.hand_r, loc=(0.0, -0.10, 0.0), rot_deg=(0, 0, 0))

    # Shot 2 First-Person POV Flashlight + Slim Stick Hand + Blinding Spotlight + Subtle Golden Beam!
    pov_root = bpy.data.objects.new("POV_FlashGroup", None)
    pov_root.location = (0.24, 0.58, 0.90)
    pov_root.rotation_euler = (math.radians(7), math.radians(-6), math.radians(174))
    col_market.objects.link(pov_root)
    fl_pov, fl_pov_lens, fl_pov_lmat, fl_pov_btn = build_3d_flashlight("FlashPOV", col_market, scale=1.45, parent=pov_root, loc=(0, 0, 0))
    # Slim stick arm gripping the POV flashlight from bottom-right!
    bpy.ops.mesh.primitive_cylinder_add(vertices=14, radius=0.036, depth=0.65, location=(0.22, 0.14, -0.22), rotation=(math.radians(38), math.radians(-44), 0))
    pov_arm = bpy.context.active_object
    pov_arm.name = "POV_StickArm"
    pov_arm.data.materials.append(get_solid_ink_mat())
    pov_arm.parent = pov_root
    move_to_col(pov_arm, col_market, recursive=False)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.058, location=(0.03, 0.02, 0.02))
    pov_hand = bpy.context.active_object
    pov_hand.name = "POV_StickHand"
    pov_hand.data.materials.append(get_solid_ink_mat())
    pov_hand.parent = pov_root
    move_to_col(pov_hand, col_market, recursive=False)

    beam_cone = make_light_beam_cone("POV_BeamCone", (0.20, 0.92, 0.94), (-88, 0, 174), length=6.5, rad_end=1.65, col=col_market)
    # Ultra-clean gossamer light beam (`mix=0.07` so shocked medieval faces stay 100% crisp behind the beam!)
    bc_mix = beam_cone.data.materials[0].node_tree.nodes.get("Mix Shader")
    if bc_mix:
        bc_mix.inputs[0].default_value = 0.07
    pov_spot = bpy.data.objects.new("POV_Spot", bpy.data.lights.new("POV_Spot", "SPOT"))
    pov_spot.data.energy = 0.0
    pov_spot.data.color = (1.0, 0.94, 0.72)
    pov_spot.data.spot_size = math.radians(52)
    pov_spot.data.spot_blend = 0.40
    pov_spot.location = (0.20, 0.88, 0.98)
    pov_spot.rotation_euler = (math.radians(88), 0.0, math.radians(176))
    col_market.objects.link(pov_spot)

    # =========================================================================
    # LOCATION B: GRAND ROYAL THRONE HALL (`Col_Throne`, Shot 3 & Shot 4 Part B)
    # =========================================================================
    add_box("Thr_Floor", (0, 3.0, -0.10), (14.0, 18.0, 0.20), mat_cobble, col_throne)
    add_box("Thr_Runner", (0, 2.2, 0.015), (2.3, 12.0, 0.025), mat_carpet, col_throne)
    for gx in (-1.18, 1.18):
        add_box(f"Thr_GoldBorder_{gx}", (gx, 2.2, 0.018), (0.09, 12.0, 0.026), mat_gold, col_throne)

    # Raised Stone Dais (2 steps!)
    add_box("Thr_Step1", (0, 5.2, 0.14), (6.2, 3.4, 0.28), mat_throne_wall, col_throne, outline=0.014)
    add_box("Thr_Step2", (0, 5.5, 0.38), (4.6, 2.4, 0.22), mat_throne_wall, col_throne, outline=0.014)

    # Grand Stone Walls + Side Stone Pillars + Tall Arched Windows!
    add_box("Thr_BackWall", (0, 7.2, 3.8), (14.0, 0.5, 7.6), mat_throne_wall, col_throne)
    add_box("Thr_WallL", (-5.2, 3.0, 3.8), (0.5, 16.0, 7.6), mat_throne_wall, col_throne)
    add_box("Thr_WallR", (5.2, 3.0, 3.8), (0.5, 16.0, 7.6), mat_throne_wall, col_throne)
    add_box("Thr_Ceiling", (0, 3.0, 7.5), (12.0, 16.0, 0.4), mat_wood, col_throne)
    for px in (-3.6, 3.6):
        for py in (1.2, 4.6):
            add_box(f"Thr_Pillar_{px}_{py}", (px, py, 3.6), (0.65, 0.65, 7.2), mat_castle, col_throne, outline=0.015)

    # Royal Heraldic Banners + Readable Sign `"ROYAL THRONE HALL — YEAR 1348 • STRICTLY NO MAGIC"`!
    add_sign_board("Sign_RoyalCourt", TEX_DIR / "sign_royal_court.png", (0.0, 6.85, 3.85), 3.4, 1.38, col_throne, rot_deg=(90, 0, 0), emit=0.52)
    for bx in (-2.5, 2.5):
        add_box(f"Thr_Banner_{bx}", (bx, 6.88, 3.4), (0.85, 0.06, 2.8), mat_crimson, col_throne, outline=0.012)
        add_box(f"Thr_BannerTrim_{bx}", (bx, 6.84, 3.4), (0.14, 0.07, 2.65), mat_gold, col_throne)

    # Poly Haven Royal Throne Hall Models!
    for mname, mloc, mh, rotz in (
        ("ArmChair_01", (0.0, 5.95, 0.49), 1.65, 0),
        ("GothicCabinet_01", (-3.8, 6.2, 0.0), 2.5, 0),
        ("GothicCommode_01", (3.7, 6.2, 0.0), 1.35, 0),
        ("kite_shield", (-2.5, 6.82, 3.65), 1.05, 0),
        ("kite_shield", (2.5, 6.82, 3.65), 1.05, 0),
        ("antique_estoc", (-2.5, 6.78, 3.55), 1.35, 0),
        ("lantern_chandelier_01", (0.0, 3.2, 4.85), 1.65, 0),
        ("brass_candleholders", (-1.8, 5.4, 0.49), 0.72, 0),
        ("brass_candleholders", (1.8, 5.4, 0.49), 0.72, 0),
        ("brass_goblets", (3.7, 6.2, 1.36), 0.28, 0),
    ):
        obj = import_polyhaven_model(mname, mloc, target_height=mh)
        if obj:
            obj.rotation_euler.z = math.radians(rotz)
            move_to_col(obj, col_throne)

    # Volumetric golden window sunbeam + Warm Throne Lights (we dim these to blue on Shot 4 Twist!)
    sunbeam = add_sunbeam_window("Thr_Sunbeam", (-4.7, 3.5, 3.8), (0.8, 3.6, 0.4), color=(1.0, 0.85, 0.45), energy=2200.0)
    move_to_col(sunbeam, col_throne)
    l_thr_gold = bpy.data.objects.new("Thr_GoldKey", bpy.data.lights.new("Thr_GoldKey", "AREA"))
    l_thr_gold.data.energy = 1400
    l_thr_gold.data.size = 4.5
    l_thr_gold.data.color = (1.0, 0.84, 0.52)
    l_thr_gold.location = (-1.6, 0.6, 4.6)
    l_thr_gold.rotation_euler = (math.radians(46), 0, math.radians(-18))
    col_throne.objects.link(l_thr_gold)

    l_thr_rim = bpy.data.objects.new("Thr_BlueRim", bpy.data.lights.new("Thr_BlueRim", "AREA"))
    l_thr_rim.data.energy = 580
    l_thr_rim.data.size = 4.2
    l_thr_rim.data.color = (0.35, 0.60, 1.0)
    l_thr_rim.location = (3.2, 3.0, 4.2)
    l_thr_rim.rotation_euler = (math.radians(52), 0, math.radians(125))
    col_throne.objects.link(l_thr_rim)

    l_thr_sun = bpy.data.objects.new("Thr_FlashHalo", bpy.data.lights.new("Thr_FlashHalo", "POINT"))
    l_thr_sun.data.energy = 1200
    l_thr_sun.data.color = (1.0, 0.92, 0.58)
    l_thr_sun.location = (0.0, 4.6, 2.35)
    col_throne.objects.link(l_thr_sun)

    for dm in spawn_dust_motes_3d("ThrDust", center=(0.0, 3.6, 2.2), span=(5.0, 5.0, 2.8), count=16, f_start=1, f_end=total_frames, seed=22):
        dm.scale = (0.35, 0.35, 0.35)
        move_to_col(dm, col_throne)

    # 5 Diverse v8.4 Characters in Royal Throne Hall (angled 3/4 so King, Queen, Knight & Wizard expressions SHOW!)
    kid_t = spawn_character("midnight_kid", name="ThrKid", location=(0.0, 4.85, 0.49), scale=1.0)
    kid_t.set_headphones(False)
    move_to_col(kid_t.root, col_throne)
    fl_t, fl_t_lens, fl_t_lmat, _ = build_3d_flashlight("FlashThr", col_throne, scale=1.05, parent=kid_t.hand_r, loc=(0.0, -0.08, 0.08), rot_deg=(75, 0, 0))

    king_t = spawn_character("medieval_king", name="ThrKing", location=(-1.12, 3.35, 0.0), scale=1.06)
    king_t.root.rotation_euler.z = math.radians(68)
    move_to_col(king_t.root, col_throne)

    queen_t = spawn_character("medieval_queen", name="ThrQueen", location=(1.12, 3.35, 0.0), scale=1.02)
    queen_t.root.rotation_euler.z = math.radians(-68)
    move_to_col(queen_t.root, col_throne)

    knight_t = spawn_character("medieval_knight", name="ThrKnight", location=(-1.72, 2.15, 0.0), scale=1.02)
    knight_t.root.rotation_euler.z = math.radians(48)
    move_to_col(knight_t.root, col_throne)

    wiz_t = spawn_character("medieval_wizard", name="ThrWizard", location=(1.72, 2.15, 0.0), scale=1.02)
    wiz_t.root.rotation_euler.z = math.radians(-48)
    move_to_col(wiz_t.root, col_throne)

    # =========================================================================
    # LOCATION C: 3D INSIDE-FLASHLIGHT MECHANISM CUTAWAY (`Col_Cutaway`, Shot 4A)
    # =========================================================================
    # Clean dark blueprint studio backdrop behind cutaway so HDRI outdoor trees NEVER leak into the cutaway macro!
    mat_cut_bg = get_toon_mat("Cut_DarkBackdrop", "#0D1324", emit=0.22, rough=0.95)
    add_box("Cut_Backdrop", (0.0, 2.2, 0.0), (12.0, 0.2, 12.0), mat_cut_bg, col_cutaway)
    # Cross-section metallic flashlight housing (upper half removed so camera sees inside mechanism!)
    mat_cut_steel = get_toon_mat("Cut_Steel", "#3B4454", emit=0.14, rough=0.30, metallic=0.85)
    mat_cut_copper = get_toon_mat("Cut_Copper", "#D97A32", emit=0.25, rough=0.26, metallic=0.88)
    mat_cut_batt = get_toon_mat("Cut_Batt", "#1B2230", emit=0.16, rough=0.35, metallic=0.45)

    # Outer split cylindrical cutaway casing
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.95, depth=3.8, location=(0, 0, 0), rotation=(0, math.radians(90), 0))
    casing = bpy.context.active_object
    casing.name = "Cut_Casing"
    # Carve front half open (`y < -0.05`) for clean 3D cutaway!
    bpy.ops.object.mode_set(mode="EDIT")
    import bmesh
    bm = bmesh.from_edit_mesh(casing.data)
    to_del = [f for f in bm.faces if f.calc_center_median().y < -0.10]
    bmesh.ops.delete(bm, geom=to_del, context="FACES")
    bmesh.update_edit_mesh(casing.data)
    bpy.ops.object.mode_set(mode="OBJECT")
    sol = casing.modifiers.new("Thick", "SOLIDIFY")
    sol.thickness = 0.09
    casing.data.materials.append(mat_cut_steel)
    bpy.ops.object.shade_smooth()
    add_ink_outline(casing, 0.020)
    move_to_col(casing, col_cutaway, recursive=False)

    # Inner metallic battery cell + copper rings + spiral brass spring!
    bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=0.58, depth=2.0, location=(0.15, 0.0, 0.0), rotation=(0, math.radians(90), 0))
    batt = bpy.context.active_object
    batt.name = "Cut_BatteryCell"
    batt.data.materials.append(mat_cut_batt)
    bpy.ops.object.shade_smooth()
    add_ink_outline(batt, 0.015)
    move_to_col(batt, col_cutaway, recursive=False)

    for rx in (-0.82, 1.12):
        bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.61, depth=0.12, location=(rx, 0, 0), rotation=(0, math.radians(90), 0))
        cap = bpy.context.active_object
        cap.name = f"Cut_Cap_{rx}"
        cap.data.materials.append(mat_cut_copper)
        bpy.ops.object.shade_smooth()
        move_to_col(cap, col_cutaway, recursive=False)

    # Brass coiled spring on left side!
    for i in range(6):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.32 - i * 0.02, minor_radius=0.045, location=(-1.55 + i * 0.13, 0, 0), rotation=(0, math.radians(90), 0))
        sp = bpy.context.active_object
        sp.name = f"Cut_Spring_{i}"
        sp.data.materials.append(mat_gold)
        bpy.ops.object.shade_smooth()
        move_to_col(sp, col_cutaway, recursive=False)

    # Glowing Red `1%` Battery HUD Screen mounted right on the cutaway battery cell!
    add_sign_board("Cut_Battery1Pct", TEX_DIR / "battery_1pct_hud.png", (0.15, -0.62, 0.02), 1.48, 0.78, col_cutaway, rot_deg=(90, 0, 0), emit=1.65, outline=0.012)

    l_cut_red = bpy.data.objects.new("Cut_RedAlarm", bpy.data.lights.new("Cut_RedAlarm", "POINT"))
    l_cut_red.data.energy = 520
    l_cut_red.data.color = (1.0, 0.18, 0.14)
    l_cut_red.location = (0.2, -1.8, 0.6)
    col_cutaway.objects.link(l_cut_red)

    l_cut_rim = bpy.data.objects.new("Cut_BlueKey", bpy.data.lights.new("Cut_BlueKey", "AREA"))
    l_cut_rim.data.energy = 650
    l_cut_rim.data.size = 3.5
    l_cut_rim.data.color = (0.45, 0.72, 1.0)
    l_cut_rim.location = (-1.8, -2.5, 2.2)
    l_cut_rim.rotation_euler = (math.radians(55), 0, math.radians(-28))
    col_cutaway.objects.link(l_cut_rim)

    # =========================================================================
    # CAMERA + PER-SHOT CHOREOGRAPHY (EXACT SYNC TO `timing.json`!)
    # =========================================================================
    cam_d = bpy.data.cameras.new("DemoCam")
    cam_d.lens = 24.0
    cam_d.dof.use_dof = True
    cam_d.dof.aperture_fstop = 2.4
    cam_o = bpy.data.objects.new("DemoCam", cam_d)
    scene.collection.objects.link(cam_o)
    scene.camera = cam_o

    shot_ranges = []
    cur = 1
    for sh in timing["shots"]:
        dur = max(0.5, float(sh["end"]) - float(sh["start"]))
        nf = max(12, round(dur * FPS))
        shot_ranges.append((int(sh["id"]), cur, cur + nf - 1))
        cur += nf

    # --- SHOT 1: Market Wide Flight + Kid Walking Forward cleanly down open cobblestone lane! ---
    _, s1_a, s1_b = shot_ranges[0]
    s1_mid = (s1_a + s1_b) // 2
    kid_m.set_face("smug_half", s1_a)
    kid_m.set_face("wink_smug", s1_mid)
    kid_m.walk_to(s1_a, s1_b, (0.05, 4.6, 0.0), (0.0, 1.85, 0.0), fps=FPS, sprint=False)
    merch_m.set_face("clenched_grin", s1_a)
    merch_m.perform(s1_a, s1_b, pose_a="hip", pose_b="talk_open", fps=FPS, talk=False)
    peas_m.set_face("nervous", s1_a)
    peas_m.perform(s1_a, s1_b, pose_a="hang", pose_b="chin_think", fps=FPS, talk=False)
    child_m.set_face("happy", s1_a)
    child_m.perform(s1_a, s1_b, pose_a="hang", pose_b="wave", fps=FPS, talk=False)
    guard_m.set_face("angry", s1_a)
    guard_m.perform(s1_a, s1_b, pose_a="hip", pose_b="point", fps=FPS, talk=False)

    # Hide POV props during Shot 1 (and EXPLICITLY keep `kid_m` body/head visible during Shot 1 without touching ANY face meshes!)
    kid_face_set = {o for objs in kid_m.faces.values() for o in objs} | {kid_m.sweat} | set(kid_m.hp_objs)
    for obj in [kid_m.root] + list(kid_m.root.children_recursive):
        if obj in kid_face_set:
            continue
        obj.hide_viewport = False
        obj.hide_render = False
        obj.keyframe_insert("hide_viewport", frame=s1_a)
        obj.keyframe_insert("hide_render", frame=s1_a)
    for obj in [pov_root] + list(pov_root.children_recursive) + [beam_cone]:
        obj.hide_viewport = True
        obj.hide_render = True
        obj.keyframe_insert("hide_viewport", frame=s1_a)
        obj.keyframe_insert("hide_render", frame=s1_a)

    animate_cam_dynamic(
        cam_o, s1_a, s1_b,
        (1.05, -2.15, 1.55), (-0.35, -1.25, 1.32),
        (0.10, 3.60, 1.15), (0.05, 2.35, 1.12),
        lens0=22.0, lens1=25.0, roll_deg=-2.5, orbit_arc=0.22, handheld=0.012,
    )

    # --- SHOT 2: First-Person POV Click -> Blinding Golden Beam + Crowd Shock + 3D `!` ---
    _, s2_a, s2_b = shot_ranges[1]
    s2_click = s2_a + int((s2_b - s2_a) * 0.32)

    # Hide MktKid in Shot 2 (we ARE looking through his First-Person POV!) & Show POV hand+flashlight!
    for obj in [kid_m.root] + list(kid_m.root.children_recursive):
        obj.hide_viewport = True
        obj.hide_render = True
        obj.keyframe_insert("hide_viewport", frame=s2_a)
        obj.keyframe_insert("hide_render", frame=s2_a)
    for obj in [pov_root] + list(pov_root.children_recursive):
        obj.hide_viewport = False
        obj.hide_render = False
        obj.keyframe_insert("hide_viewport", frame=s2_a)
        obj.keyframe_insert("hide_render", frame=s2_a)

    # Keep dithered cone hidden so real EEVEE 14,000W golden spotlight blasts crystal-clear onto shocked faces!
    beam_cone.hide_viewport = True
    beam_cone.hide_render = True
    beam_cone.keyframe_insert("hide_viewport", frame=s2_click)
    beam_cone.keyframe_insert("hide_render", frame=s2_click)

    pov_spot.data.energy = 0.0
    pov_spot.data.keyframe_insert("energy", frame=s2_a)
    pov_spot.data.keyframe_insert("energy", frame=s2_click - 1)
    pov_spot.data.energy = 14500.0
    pov_spot.data.keyframe_insert("energy", frame=s2_click)

    # Crowd snaps into SHOCK + PANIC + Sweatdrop right on the blinding click!
    for c_npc in (merch_m, peas_m, guard_m):
        c_npc.set_face("shock", s2_click)
        c_npc.set_sweat(True, s2_click)
        c_npc.perform(s2_click, s2_b, pose_a="hang", pose_b="panic", fps=FPS, talk=False)

    # Crisp 3D Inked `!` pop-in on blinding click (no screen-blocking ring!)
    cm1 = spawn_3d_comic_mark("Mkt_Bang", "!", (0.0, 4.5, 2.35), f_pop=s2_click, f_hide=s2_b + 1)
    move_to_col(cm1, col_market)

    animate_cam_dynamic(
        cam_o, s2_a, s2_b,
        (0.02, -0.05, 1.24), (0.04, 0.08, 1.22),
        (0.0, 4.50, 1.15), (0.0, 4.65, 1.18),
        lens0=22.0, lens1=25.0, roll_deg=1.8, handheld=0.015, shake_at=s2_click,
    )

    # --- SHOT 3: Grand Royal Throne Hall — King & Court Worship Kid! ---
    _, s3_a, s3_b = shot_ranges[2]
    kid_t.set_face("wink_smug", s3_a)
    kid_t.perform(s3_a, s3_b, pose_a="wave", pose_b="cheer", fps=FPS, talk=False)
    king_t.set_face("wide_grin", s3_a)
    king_t.perform(s3_a, s3_b, pose_a="talk_open", pose_b="cheer", fps=FPS, talk=False)
    queen_t.set_face("happy", s3_a)
    queen_t.perform(s3_a, s3_b, pose_a="hang", pose_b="wave", fps=FPS, talk=False)
    knight_t.set_face("shock", s3_a)
    knight_t.set_sweat(True, s3_a)
    knight_t.perform(s3_a, s3_b, pose_a="hip", pose_b="panic", fps=FPS, talk=False)
    wiz_t.set_face("angry", s3_a)
    wiz_t.perform(s3_a, s3_b, pose_a="hip", pose_b="point", fps=FPS, talk=False)

    animate_cam_dynamic(
        cam_o, s3_a, s3_b,
        (-1.45, -1.25, 1.05), (1.35, -0.85, 1.38),
        (0.0, 4.55, 1.55), (0.0, 4.75, 1.62),
        lens0=22.0, lens1=24.0, roll_deg=2.2, orbit_arc=0.35, handheld=0.010,
    )

    # --- SHOT 4: Part A = 3D Cutaway Inside Flashlight (`1%` red battery!), Part B = Dark Throne Panic Twist! ---
    _, s4_a, s4_b = shot_ranges[3]
    s4_split = s4_a + int((s4_b - s4_a) * 0.52)

    # Part A camera: dramatic dolly-out from inside glowing red 1% battery cutaway showing coiled brass spring!
    animate_cam_dynamic(
        cam_o, s4_a, s4_split - 1,
        (-0.25, -3.15, 0.16), (-0.10, -4.25, 0.28),
        (-0.15, 0.0, 0.0), (-0.15, 0.0, 0.0),
        lens0=26.0, lens1=23.0, roll_deg=-3.2, handheld=0.012,
    )
    # Flicker red alarm light in cutaway
    for f in range(s4_a, s4_split):
        l_cut_red.data.energy = 680.0 if ((f - s4_a) % 6 < 3) else 90.0
        l_cut_red.data.keyframe_insert("energy", frame=f)

    # Part B: Lights DIE in Throne Hall! Kid freezes in `nervous` + sweatdrop + `panic`, King/Knight glare ANGRY!
    l_thr_gold.data.energy = 1400.0
    l_thr_gold.data.keyframe_insert("energy", frame=s4_split - 1)
    l_thr_gold.data.energy = 75.0
    l_thr_gold.data.keyframe_insert("energy", frame=s4_split)
    l_thr_sun.data.energy = 1200.0
    l_thr_sun.data.keyframe_insert("energy", frame=s4_split - 1)
    l_thr_sun.data.energy = 0.0
    l_thr_sun.data.keyframe_insert("energy", frame=s4_split)
    l_thr_rim.data.energy = 580.0
    l_thr_rim.data.keyframe_insert("energy", frame=s4_split - 1)
    l_thr_rim.data.energy = 980.0
    l_thr_rim.data.keyframe_insert("energy", frame=s4_split)
    if sunbeam:
        sunbeam.hide_render = False
        sunbeam.keyframe_insert("hide_render", frame=s4_split - 1)
        sunbeam.hide_render = True
        sunbeam.keyframe_insert("hide_render", frame=s4_split)

    # Turn off Kid's flashlight lens glow!
    fl_bsdf = fl_t_lmat.node_tree.nodes.get("Principled BSDF")
    if fl_bsdf and "Emission Strength" in fl_bsdf.inputs:
        fl_bsdf.inputs["Emission Strength"].default_value = 12.0
        fl_bsdf.inputs["Emission Strength"].keyframe_insert("default_value", frame=s4_split - 1)
        fl_bsdf.inputs["Emission Strength"].default_value = 0.05
        fl_bsdf.inputs["Emission Strength"].keyframe_insert("default_value", frame=s4_split)

    kid_t.set_face("nervous", s4_split)
    kid_t.set_sweat(True, s4_split)
    kid_t.perform(s4_split, s4_b, pose_a="grab_neck", pose_b="panic", fps=FPS, talk=False)
    king_t.set_face("shout", s4_split)
    king_t.perform(s4_split, s4_b, pose_a="hip", pose_b="point", fps=FPS, talk=False)
    queen_t.set_face("angry", s4_split)
    queen_t.perform(s4_split, s4_b, pose_a="hip", pose_b="point", fps=FPS, talk=False)
    knight_t.set_face("angry", s4_split)
    knight_t.perform(s4_split, s4_b, pose_a="hip", pose_b="point", fps=FPS, talk=False)
    wiz_t.set_face("laugh", s4_split)
    wiz_t.perform(s4_split, s4_b, pose_a="hip", pose_b="cheer", fps=FPS, talk=False)
    cm2 = spawn_3d_comic_mark("Thr_QMark", "?", (0.0, 4.9, 2.55), f_pop=s4_split, f_hide=s4_b + 1)
    move_to_col(cm2, col_throne)

    animate_cam_dynamic(
        cam_o, s4_split, s4_b,
        (0.0, 0.25, 1.48), (0.15, -0.45, 1.38),
        (0.0, 4.85, 1.55), (0.0, 4.85, 1.50),
        lens0=25.0, lens1=21.0, roll_deg=-4.2, handheld=0.014, shake_at=s4_split,
    )

    # Shot-to-active-collections mapping for blazing-fast GPU rendering!
    return scene, col_map, shot_ranges, s2_click, s4_split


def main():
    timing = json.loads(TIMING_PATH.read_text(encoding="utf-8"))
    scene, col_map, shot_ranges, s2_click, s4_split = build_all_sets_and_shots(timing)

    qa_only = "--qa-only" in sys.argv
    QA_DIR.mkdir(parents=True, exist_ok=True)
    CLIPS_DIR.mkdir(parents=True, exist_ok=True)
    TMP_DIR.mkdir(parents=True, exist_ok=True)
    scene.render.image_settings.file_format = "JPEG"
    scene.render.image_settings.quality = 94

    if qa_only:
        # Save cached `base_scene.blend` so full 24fps render opens in 2s!
        bpy.ops.wm.save_as_mainfile(filepath=str(PROJECT_DIR / "base_scene.blend"))
        # Render 5 keyframe QA stills covering Shot 1, Shot 2 POV Blast, Shot 3 Throne, Shot 4A Cutaway, Shot 4B Dark Twist!
        qa_frames = [
            ("qa_s1_market.jpg", (shot_ranges[0][1] + shot_ranges[0][2]) // 2, {"Market"}),
            ("qa_s2_pov.jpg", min(shot_ranges[1][2], s2_click + 6), {"Market"}),
            ("qa_s3_throne.jpg", (shot_ranges[2][1] + shot_ranges[2][2]) // 2, {"Throne"}),
            ("qa_s4a_cutaway.jpg", (shot_ranges[3][1] + s4_split) // 2, {"Cutaway"}),
            ("qa_s4b_twist.jpg", min(shot_ranges[3][2], s4_split + 8), {"Throne"}),
        ]
        for fname, fr, cols in qa_frames:
            set_active_cols(col_map, cols)
            scene.frame_set(fr)
            scene.render.filepath = str(QA_DIR / fname)
            bpy.ops.render.render(write_still=True)
        print("[QA] Rendered 5 keyframe stills into", QA_DIR)
        return

    # Full 24fps GPU render via `animation=True` (skip already-rendered shots, encode cleanly with libx264!)
    for sid, fa, fb in shot_ranges:
        need = fb - fa + 1
        sdir = TMP_DIR / f"s{sid:02d}"
        sdir.mkdir(parents=True, exist_ok=True)
        clip_out = CLIPS_DIR / f"s{sid:02d}.mp4"
        existing = len(list(sdir.glob("f_*.jpg")))
        if existing < need:
            for p in sdir.glob("f_*.jpg"):
                p.unlink()
            scene.render.filepath = str(sdir / "f_")
            if sid in (1, 2):
                set_active_cols(col_map, {"Market"})
                scene.frame_start = fa
                scene.frame_end = fb
                bpy.ops.render.render(animation=True)
            elif sid == 3:
                set_active_cols(col_map, {"Throne"})
                scene.frame_start = fa
                scene.frame_end = fb
                bpy.ops.render.render(animation=True)
            else:
                set_active_cols(col_map, {"Cutaway"})
                scene.frame_start = fa
                scene.frame_end = s4_split - 1
                bpy.ops.render.render(animation=True)
                set_active_cols(col_map, {"Throne"})
                scene.frame_start = s4_split
                scene.frame_end = fb
                bpy.ops.render.render(animation=True)
        else:
            print(f"[SKIP] Shot {sid:02d} already has {existing}/{need} frames!", flush=True)

        subprocess.run([
            "ffmpeg", "-y", "-v", "error", "-framerate", str(FPS),
            "-start_number", str(fa), "-i", str(sdir / "f_%04d.jpg"),
            "-c:v", "libx264", "-preset", "fast", "-crf", "17", "-pix_fmt", "yuv420p",
            str(clip_out),
        ], check=True)
        print(f"[CLIP] Encoded {clip_out} ({need} frames)", flush=True)


if __name__ == "__main__":
    main()
