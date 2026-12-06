"""
Build & Render Studio v8.4 `@RicksClips3000` Character Roster Showcase & Medieval 3D Diorama QA:
  1. Re-bakes `d:/YTB_SHORT/assets/blender/characters/roster_v80.blend` with ALL 12 v8.4 archetypes
     (8 Modern + 4 Medieval Time-Travel cast!)
  2. Renders `roster_v84_ricks_showcase.jpg` (all 12 characters!)
  3. Renders `faces_v84_ricks_showcase.jpg` (8 signature `@RicksClips3000` expressions!)
  4. Renders `medieval_diorama_v84_preview.jpg` (9:16 live 3D PBR medieval diorama test with
     Midnight Kid + Medieval King + Medieval Knight + Poly Haven stone/cobblestone + warm-vs-cool lighting!)
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import bpy

sys.path.insert(0, r"d:\YTB_SHORT\assets\blender")
from character_roster_v80 import spawn_character, srgb_to_lin, add_ink_outline  # noqa: E402
from studio_v65_ultra import (  # noqa: E402
    setup_ultra_render,
    load_pbr_texture,
    import_polyhaven_model,
)

OUT_DIR = Path(r"d:\YTB_SHORT\assets\blender\characters")
OUT_DIR.mkdir(parents=True, exist_ok=True)


def setup_clean_studio(res_x: int, res_y: int, bg_hex: str = "#EEC45E"):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    setup_ultra_render(scene, mode="eevee", frames=1, fps=24, samples=24, exposure=0.14, motion_blur=False)
    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    try:
        scene.view_settings.view_transform = "Standard"
        scene.view_settings.look = "None"
    except Exception:
        pass

    w = bpy.data.worlds.new("RosterWorld")
    scene.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs[0].default_value = srgb_to_lin(bg_hex)
    bg.inputs[1].default_value = 0.85

    sun = bpy.data.objects.new("KeySun", bpy.data.lights.new("KeySun", "SUN"))
    scene.collection.objects.link(sun)
    sun.data.energy = 1.85
    sun.data.angle = math.radians(16)
    sun.rotation_euler = (math.radians(48), 0, math.radians(-34))

    fill = bpy.data.objects.new("SoftFill", bpy.data.lights.new("SoftFill", "AREA"))
    scene.collection.objects.link(fill)
    fill.data.energy = 240
    fill.data.size = 9.0
    fill.location = (-2.0, -6.5, 2.5)
    fill.rotation_euler = (math.radians(78), 0, math.radians(-14))

    cam_d = bpy.data.cameras.new("Cam")
    cam_d.type = "ORTHO"
    cam_o = bpy.data.objects.new("Cam", cam_d)
    scene.collection.objects.link(cam_o)
    scene.camera = cam_o
    return scene, cam_o


def render_roster_sheet():
    scene, cam = setup_clean_studio(2500, 2000, bg_hex="#ECC05B")
    order = [
        # Row 1: Core Modern Heroes
        ("midnight_kid", "wave", "smug_half", -4.0, 2.90),
        ("night_manager", "hip", "clenched_grin", -2.0, 2.90),
        ("security_officer", "point", "angry", 0.0, 2.90),
        ("rich_tycoon", "cheer", "wink_smug", 2.0, 2.90),
        ("hoodie_girl", "wave", "happy", 4.0, 2.90),
        # Row 2: Modern + Royal Court
        ("creepy_stranger", "chin_think", "suspicious", -4.0, 0.95),
        ("mad_doctor", "panic", "shock", -2.0, 0.95),
        ("shadow_entity", "hang", "glowing_eyes", 0.0, 0.95),
        ("medieval_king", "hip", "smug_half", 2.0, 0.95),
        ("medieval_queen", "wave", "smug_half", 4.0, 0.95),
        # Row 3: Medieval Warriors & Townsfolk
        ("medieval_knight", "point", "shock", -4.0, -1.00),
        ("medieval_guard", "point", "angry", -2.0, -1.00),
        ("medieval_merchant", "talk_open", "clenched_grin", 0.0, -1.00),
        ("medieval_peasant", "panic", "shout", 2.0, -1.00),
        ("medieval_blacksmith", "hip", "smug_half", 4.0, -1.00),
        # Row 4: Medieval Fantasy & Tavern Cast
        ("medieval_wizard", "cheer", "wide_grin", -4.0, -2.95),
        ("medieval_monk", "hang", "peaceful", -2.0, -2.95),
        ("medieval_jester", "cheer", "wink_smug", 0.0, -2.95),
        ("medieval_tavern_keeper", "talk_open", "clenched_grin", 2.0, -2.95),
        ("medieval_child", "wave", "happy", 4.0, -2.95),
    ]
    for arch, pose, face, cx, cz in order:
        c = spawn_character(arch, name=f"Roster_{arch}", location=(cx, 0.0, cz - 0.72), scale=0.82)
        c.set_static_pose(pose, head_tilt_deg=-3.5 if cx < 0 else 3.5)
        c.set_face(face)
        if arch in ("mad_doctor", "medieval_knight"):
            c.set_sweat(True)

    # Save master reusable `.blend` with ALL 20 Studio v8.4 characters!
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_DIR / "roster_v80.blend"))

    cam.data.ortho_scale = 10.6
    cam.location = (0.0, -6.0, 0.02)
    cam.rotation_euler = (math.radians(90), 0.0, 0.0)
    scene.render.image_settings.file_format = "JPEG"
    scene.render.image_settings.quality = 95
    scene.render.filepath = str(OUT_DIR / "roster_v84_20cast.jpg")
    bpy.ops.render.render(write_still=True)
    print("[ROSTER v8.4 20-CAST] Saved roster_v80.blend + roster_v84_20cast.jpg")


def render_faces_sheet():
    scene, cam = setup_clean_studio(2000, 1150, bg_hex="#8CC8F5")
    exprs = [
        ("smug_half", "hip", False),
        ("clenched_grin", "wave", False),
        ("wink_smug", "cheer", False),
        ("wide_grin", "talk_open", False),
        ("shock", "panic", True),
        ("shout", "point", False),
        ("nervous", "grab_neck", True),
        ("peaceful", "hang", False),
    ]
    for idx, (ex, pose, sw) in enumerate(exprs):
        col = idx % 4
        row = idx // 4
        cx = -2.40 + col * 1.60
        cz = 0.85 if row == 0 else -0.88
        c = spawn_character("midnight_kid", name=f"Face_{ex}", location=(cx, 0.0, cz - 0.90), scale=0.88)
        c.set_static_pose(pose)
        c.set_face(ex)
        c.set_sweat(sw)

    cam.data.ortho_scale = 6.8
    cam.location = (0.0, -6.0, -0.02)
    cam.rotation_euler = (math.radians(90), 0.0, 0.0)
    scene.render.image_settings.file_format = "JPEG"
    scene.render.image_settings.quality = 95
    scene.render.filepath = str(OUT_DIR / "faces_v84_ricks_showcase.jpg")
    bpy.ops.render.render(write_still=True)
    print("[FACES v8.4] Saved faces_v84_ricks_showcase.jpg")


def render_medieval_diorama_preview():
    """Live 9:16 PBR Medieval Diorama Test proving `@RicksClips3000` characters + textured 3D world synergy!"""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    setup_ultra_render(scene, mode="eevee", frames=1, fps=24, samples=28, exposure=0.28, motion_blur=False)
    scene.render.resolution_x = 1080
    scene.render.resolution_y = 1920

    # Deep rich indigo twilight world (warm-vs-cool contrast!)
    w = bpy.data.worlds.new("MedWorld")
    scene.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = srgb_to_lin("#1A2347")
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.72

    # Real 4-map Poly Haven cobblestone street + medieval castle stone walls!
    mat_cobble = load_pbr_texture("MedCobble", "cobblestone_floor_08", uv_scale=3.2, roughness_mult=0.72)
    mat_wall = load_pbr_texture("MedWall", "medieval_blocks_03", uv_scale=2.2, roughness_mult=0.88)
    mat_wood = load_pbr_texture("MedWood", "brown_planks_03", uv_scale=2.0, roughness_mult=0.82)

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 2.0, -0.10))
    fl = bpy.context.active_object
    fl.scale = (14.0, 14.0, 0.20)
    fl.data.materials.append(mat_cobble)

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 4.4, 2.6))
    bw = bpy.context.active_object
    bw.scale = (14.0, 0.4, 5.4)
    bw.data.materials.append(mat_wall)

    # Side stone pillars framing the courtyard
    for sx in (-2.5, 2.5):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(sx, 3.6, 2.5))
        pil = bpy.context.active_object
        pil.scale = (0.75, 0.75, 5.2)
        pil.data.materials.append(mat_wall)
        add_ink_outline(pil, 0.015)

    # Rich Medieval Poly Haven PBR Props (Barrels, Lanterns, Goblet, Wooden table!)
    import_polyhaven_model("Barrel_01", (-1.85, 2.65, 0.0), target_height=0.95)
    import_polyhaven_model("Barrel_02", (-1.20, 3.10, 0.0), target_height=0.92)
    import_polyhaven_model("brass_diya_lantern", (-1.85, 2.65, 0.95), target_height=0.38)
    import_polyhaven_model("brass_goblets", (1.65, 2.75, 0.88), target_height=0.24)
    import_polyhaven_model("GothicCabinet_01", (2.05, 3.65, 0.0), target_height=2.2)

    # Wooden market crate on right
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(1.65, 2.75, 0.44))
    cr = bpy.context.active_object
    cr.scale = (0.85, 0.65, 0.88)
    cr.data.materials.append(mat_wood)
    add_ink_outline(cr, 0.014)

    # Warm amber lantern/torch practical light vs cool moonlight rim!
    l_warm = bpy.data.objects.new("WarmTorch", bpy.data.lights.new("WarmTorch", "POINT"))
    scene.collection.objects.link(l_warm)
    l_warm.data.energy = 620
    l_warm.data.color = (1.0, 0.66, 0.28)
    l_warm.data.shadow_soft_size = 0.45
    l_warm.location = (-1.65, 1.85, 1.55)

    l_key = bpy.data.objects.new("WarmKey", bpy.data.lights.new("WarmKey", "AREA"))
    scene.collection.objects.link(l_key)
    l_key.data.energy = 680
    l_key.data.size = 3.2
    l_key.data.color = (1.0, 0.86, 0.68)
    l_key.location = (-1.8, -2.4, 3.2)
    l_key.rotation_euler = (math.radians(52), 0, math.radians(-24))

    l_rim = bpy.data.objects.new("MoonRim", bpy.data.lights.new("MoonRim", "AREA"))
    scene.collection.objects.link(l_rim)
    l_rim.data.energy = 620
    l_rim.data.size = 3.5
    l_rim.data.color = (0.42, 0.65, 1.0)
    l_rim.location = (2.6, 2.6, 3.6)
    l_rim.rotation_euler = (math.radians(56), 0, math.radians(138))

    # 3 Characters standing in the courtyard (`>= 3 characters` crowd rule!)
    kid = spawn_character("midnight_kid", name="TestKid", location=(-0.15, 0.95, 0.0), scale=1.0)
    kid.set_face("wink_smug")
    kid.set_static_pose("cheer", head_tilt_deg=-4.0)
    kid.root.rotation_euler.z = math.radians(10)

    king = spawn_character("medieval_king", name="TestKing", location=(-1.15, 1.65, 0.0), scale=1.08)
    king.set_face("smug_half")
    king.set_static_pose("hip", head_tilt_deg=4.0)
    king.root.rotation_euler.z = math.radians(24)

    knight = spawn_character("medieval_knight", name="TestKnight", location=(1.05, 1.55, 0.0), scale=1.04)
    knight.set_face("shock")
    knight.set_sweat(True)
    knight.set_static_pose("panic", head_tilt_deg=-5.0)
    knight.root.rotation_euler.z = math.radians(-22)

    cam_d = bpy.data.cameras.new("MedCam")
    cam_d.lens = 24.0
    cam_d.dof.use_dof = True
    cam_d.dof.aperture_fstop = 2.4
    cam_d.dof.focus_distance = 3.6
    cam_o = bpy.data.objects.new("MedCam", cam_d)
    scene.collection.objects.link(cam_o)
    scene.camera = cam_o
    cam_o.location = (0.0, -2.85, 1.38)
    # Look at (0, 1.2, 0.98)
    from mathutils import Vector
    direction = Vector((0.0, 1.2, 0.98)) - cam_o.location
    cam_o.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()

    scene.render.image_settings.file_format = "JPEG"
    scene.render.image_settings.quality = 95
    scene.render.filepath = str(OUT_DIR / "medieval_diorama_v84_preview.jpg")
    bpy.ops.render.render(write_still=True)
    print("[MEDIEVAL PREVIEW v8.4] Saved medieval_diorama_v84_preview.jpg")


if __name__ == "__main__":
    render_roster_sheet()
    if "--roster-only" not in sys.argv:
        render_faces_sheet()
        render_medieval_diorama_preview()
