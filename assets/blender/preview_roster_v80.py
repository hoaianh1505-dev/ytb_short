"""
Build & Render Studio v8.0 Character Roster Showcase:
  1. Saves reusable `d:/YTB_SHORT/assets/blender/characters/roster_v80.blend` (all 8 archetypes!)
  2. Renders crisp 16:9 Character Roster Sheet (`roster_v80_raw.jpg`) on warm mustard-gold studio backdrop
  3. Renders close-up 8-Expression Sheet of Midnight Hoodie Kid v8.0 (`faces_v80_raw.jpg`)
  4. Renders a 6-second 30fps (180 frames) Butter-Smooth Motion Showcase (`motion_test_v80.mp4`)
     demonstrating zero-stutter Bezier walking -> smooth pose blend -> pointing -> shock reaction!
"""

from __future__ import annotations

import math
import shutil
import subprocess
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, r"d:\YTB_SHORT\assets\blender")
from character_roster_v80 import spawn_character, srgb_to_lin  # noqa: E402
from studio_v65_ultra import setup_ultra_render, animate_cam_dynamic, load_pbr_texture, import_polyhaven_model  # noqa: E402

OUT_DIR = Path(r"d:\YTB_SHORT\assets\blender\characters")
OUT_DIR.mkdir(parents=True, exist_ok=True)


def setup_clean_studio(res_x: int, res_y: int, bg_hex: str = "#EEC45E", fps: int = 30):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    setup_ultra_render(scene, mode="eevee", frames=1, fps=fps, samples=24, exposure=0.12, motion_blur=False)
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
    bg.inputs[1].default_value = 1.0

    sun = bpy.data.objects.new("KeySun", bpy.data.lights.new("KeySun", "SUN"))
    scene.collection.objects.link(sun)
    sun.data.energy = 1.65
    sun.data.angle = math.radians(18)
    sun.rotation_euler = (math.radians(52), 0, math.radians(-28))

    fill = bpy.data.objects.new("SoftFill", bpy.data.lights.new("SoftFill", "AREA"))
    scene.collection.objects.link(fill)
    fill.data.energy = 260
    fill.data.size = 8.0
    fill.location = (0, -6.5, 2.2)
    fill.rotation_euler = (math.radians(78), 0, 0)

    cam_d = bpy.data.cameras.new("Cam")
    cam_d.type = "ORTHO"
    cam_o = bpy.data.objects.new("Cam", cam_d)
    scene.collection.objects.link(cam_o)
    scene.camera = cam_o
    return scene, cam_o


def render_roster_sheet():
    scene, cam = setup_clean_studio(2400, 1350, bg_hex="#ECC05B")
    order = [
        ("midnight_kid", "wave", "grin", -3.15, 1.02),
        ("night_manager", "hip", "suspicious", -1.05, 1.02),
        ("security_officer", "point", "angry", 1.05, 1.02),
        ("creepy_stranger", "chin_think", "suspicious", 3.15, 1.02),
        ("shadow_entity", "hang", "glowing_eyes", -3.15, -1.05),
        ("rich_tycoon", "talk_open", "grin", -1.05, -1.05),
        ("mad_doctor", "panic", "shock", 1.05, -1.05),
        ("hoodie_girl", "wave", "happy", 3.15, -1.05),
    ]
    for arch, pose, face, cx, cz in order:
        c = spawn_character(arch, name=f"Roster_{arch}", location=(cx, 0.0, cz - 0.68), scale=0.88)
        c.set_static_pose(pose, head_tilt_deg=-3.0 if cx < 0 else 3.0)
        c.set_face(face)
        if arch == "mad_doctor":
            c.set_sweat(True)

    # Save reusable master `.blend` library of all 8 Studio v8.0 characters!
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_DIR / "roster_v80.blend"))

    cam.data.ortho_scale = 8.6
    cam.location = (0.0, -6.0, 0.72)
    cam.rotation_euler = (math.radians(90), 0.0, 0.0)
    scene.render.image_settings.file_format = "JPEG"
    scene.render.image_settings.quality = 96
    scene.render.filepath = str(OUT_DIR / "roster_v80_raw.jpg")
    bpy.ops.render.render(write_still=True)
    print("[ROSTER] Saved roster_v80.blend + roster_v80_raw.jpg")


def render_faces_sheet():
    scene, cam = setup_clean_studio(2000, 1150, bg_hex="#8CC8F5")
    exprs = [
        ("grin", "hang", False),
        ("happy", "wave", False),
        ("shock", "panic", False),
        ("nervous", "grab_neck", True),
        ("suspicious", "chin_think", False),
        ("angry", "point", False),
        ("laugh", "talk_open", False),
        ("neutral", "hip", False),
    ]
    for idx, (ex, pose, sw) in enumerate(exprs):
        col = idx % 4
        row = idx // 4
        cx = -2.40 + col * 1.60
        cz = 0.85 if row == 0 else -0.88
        c = spawn_character("midnight_kid", name=f"Face_{ex}", location=(cx, 0.0, cz - 0.85), scale=0.88)
        c.set_static_pose(pose)
        c.set_face(ex)
        c.set_sweat(sw)

    cam.data.ortho_scale = 6.8
    cam.location = (0.0, -6.0, -0.02)
    cam.rotation_euler = (math.radians(90), 0.0, 0.0)
    scene.render.image_settings.file_format = "JPEG"
    scene.render.image_settings.quality = 96
    scene.render.filepath = str(OUT_DIR / "faces_v80_raw.jpg")
    bpy.ops.render.render(write_still=True)
    print("[FACES] Saved faces_v80_raw.jpg")


def render_smooth_motion_test():
    """6-second 30fps (180f) 9:16 Showcase proving ZERO stray lines & ZERO motion stutter!"""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    fps = 30
    frames = 180
    setup_ultra_render(scene, mode="eevee", frames=frames, fps=fps, samples=16, exposure=0.22, motion_blur=False)

    w = bpy.data.worlds.new("MotionWorld")
    scene.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = srgb_to_lin("#182848")
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.85

    # Clean PBR street stage + warm lamp so we see Kid v8.0 & Manager v8.0 in a real 3D set!
    mat_floor = load_pbr_texture("DemoFloor", "concrete_floor_02", uv_scale=1.8, roughness_mult=0.55)
    mat_wall = load_pbr_texture("DemoWall", "brick_wall_001", uv_scale=1.8, tint=(0.55, 0.60, 0.72, 1.0), tint_factor=0.4)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 1.5, -0.10))
    fl = bpy.context.active_object
    fl.scale = (12.0, 12.0, 0.20)
    fl.data.materials.append(mat_floor)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 4.8, 2.2))
    wl = bpy.context.active_object
    wl.scale = (12.0, 0.3, 4.6)
    wl.data.materials.append(mat_wall)
    import_polyhaven_model("street_lamp_01", (-2.4, 3.2, 0.0), target_height=4.4)
    import_polyhaven_model("painted_wooden_bench", (2.1, 3.2, 0.0), target_height=0.82)
    import_polyhaven_model("potted_plant_01", (-1.6, 3.8, 0.0), target_height=1.25)

    key = bpy.data.objects.new("WarmKey", bpy.data.lights.new("WarmKey", "AREA"))
    scene.collection.objects.link(key)
    key.data.energy = 850
    key.data.size = 3.5
    key.data.color = (1.0, 0.92, 0.78)
    key.location = (-2.2, -2.5, 3.6)
    key.rotation_euler = (math.radians(52), 0, math.radians(-28))

    rim = bpy.data.objects.new("CoolRim", bpy.data.lights.new("CoolRim", "AREA"))
    scene.collection.objects.link(rim)
    rim.data.energy = 520
    rim.data.size = 3.0
    rim.data.color = (0.45, 0.82, 1.0)
    rim.location = (2.8, 2.5, 3.2)
    rim.rotation_euler = (math.radians(58), 0, math.radians(135))

    # Spawn Hero Midnight Hoodie Kid v8.0 + Night Manager v8.0!
    kid = spawn_character("midnight_kid", name="KidV80", location=(-1.2, 1.8, 0.0), scale=1.0)
    mgr = spawn_character("night_manager", name="MgrV80", location=(0.85, 1.2, 0.0), scale=1.02)
    mgr.root.rotation_euler.z = math.radians(-28)

    # Phase 1 (f 1..72): Kid walks smoothly from (-1.3, 2.2) to (-0.25, 0.7), smiling -> grin!
    kid.set_face("grin", 1)
    kid.walk_to(1, 72, (-1.3, 2.2, 0.0), (-0.25, 0.7, 0.0), fps=fps, sprint=False)
    # Smoothly turn Kid toward camera/manager & transition into fluid talking/pointing (f 73..135) -> shock (f 136..180)!
    for f in range(73, 90):
        u = (f - 73) / 17.0
        s = u * u * (3.0 - 2.0 * u)
        kid.root.rotation_euler.z = (1.0 - s) * math.atan2(1.05, 1.5) + s * math.radians(12)
        kid.root.keyframe_insert("rotation_euler", index=2, frame=f)
    kid.perform(73, 134, pose_a="hang", pose_b="point", fps=fps, talk=True)
    kid.set_face("happy", 96)
    kid.set_face("shock", 135)
    kid.set_sweat(True, 135)
    kid.perform(135, 180, pose_a="point", pose_b="panic", fps=fps, talk=False)

    # Supporting character reacts continuously too (Layer D: Reactors!)
    mgr.set_face("suspicious", 1)
    mgr.perform(1, 130, pose_a="hip", pose_b="chin_think", fps=fps, talk=False)
    mgr.set_face("grin", 132)
    mgr.perform(131, 180, pose_a="chin_think", pose_b="talk_open", fps=fps, talk=True)

    cam_d = bpy.data.cameras.new("MotionCam")
    cam_d.lens = 25.0
    cam_d.dof.use_dof = True
    cam_d.dof.aperture_fstop = 2.8
    cam_o = bpy.data.objects.new("MotionCam", cam_d)
    scene.collection.objects.link(cam_o)
    scene.camera = cam_o
    animate_cam_dynamic(
        cam_o, 1, 180,
        (-0.85, -2.55, 1.25), (0.35, -2.15, 1.18),
        (-0.25, 1.2, 0.98), (0.15, 0.95, 0.96),
        lens0=24.0, lens1=28.0, roll_deg=2.2, orbit_arc=0.22, handheld=0.010,
    )

    tmp = OUT_DIR / "_tmp_motion"
    tmp.mkdir(parents=True, exist_ok=True)
    scene.render.image_settings.file_format = "JPEG"
    scene.render.image_settings.quality = 95
    for fr in range(1, frames + 1):
        fp = tmp / f"f_{fr:04d}.jpg"
        if fp.exists() and fp.stat().st_size > 5000:
            continue
        scene.frame_set(fr)
        scene.render.filepath = str(fp)
        bpy.ops.render.render(write_still=True)

    mp4 = OUT_DIR / "motion_test_v80.mp4"
    subprocess.run([
        "ffmpeg", "-y", "-v", "error", "-framerate", str(fps),
        "-i", str(tmp / "f_%04d.jpg"),
        "-c:v", "libx264", "-preset", "fast", "-crf", "17", "-pix_fmt", "yuv420p",
        str(mp4),
    ], check=True)
    shutil.rmtree(tmp, ignore_errors=True)
    print(f"[MOTION] Saved smooth showcase -> {mp4}")


if __name__ == "__main__":
    if "--motion-only" not in sys.argv:
        render_roster_sheet()
        render_faces_sheet()
    render_smooth_motion_test()
