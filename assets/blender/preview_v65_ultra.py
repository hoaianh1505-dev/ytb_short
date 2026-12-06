"""
Studio v6.5 Ultra — Live Visual Benchmark Preview (`preview_v65_ultra.py`)
Renders a high-detail Midnight Bus Cabin PBR preview frame (EEVEE Raytracing + Cycles OptiX Thumbnail)
featuring:
  - Wet puddle-reflective ribbed bus floor + brushed aluminum handrails & hanging straps
  - Beveled stitched red leather back bench + glowing raindrop-refracting bus windows
  - Real glowing city streetlights & volumetric crimson alarm mist outside
  - Midnight Hoodie Kid (from `midnight_hoodie_rig.py`) grounded with real shadows & crisp rim light!
"""

from __future__ import annotations

import math
import sys
from pathlib import Path
import bpy

sys.path.insert(0, r"d:\YTB_SHORT\assets\blender")
from studio_v65_ultra import (  # noqa: E402
    setup_ultra_render,
    setup_ultra_world,
    setup_ultra_compositor,
    make_brushed_metal,
    make_stitched_leather,
    make_wet_asphalt,
    make_raindrop_glass,
    make_mirror_mat,
    setup_camera_dof,
)
from midnight_hoodie_rig import MidnightHoodieKid  # noqa: E402

OUT_DIR = Path(r"d:\YTB_SHORT\projects\05_last_bus_seat\output\v65_preview")
OUT_DIR.mkdir(parents=True, exist_ok=True)


def add_beveled_box(name, loc, scale, mat, bevel=0.035, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.transform_apply(scale=True)
    if bevel > 0:
        b = obj.modifiers.new("Bevel", "BEVEL")
        b.width = bevel
        b.segments = 3
    if mat:
        obj.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    return obj


def add_cyl(name, loc, r, h, mat, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=r, depth=h, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    if mat:
        obj.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    return obj


def make_emissive(name, color, strength=8.0):
    mat = bpy.data.materials.get(name)
    if mat:
        return mat
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = color
    em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return mat


def build_ultra_bus_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene

    setup_ultra_world(
        scene,
        bg_color=(0.01, 0.018, 0.038, 1.0),
        bg_strength=0.65,
        fog_density=0.018,
        fog_color=(0.14, 0.05, 0.08, 1.0),
    )

    mat_floor = make_wet_asphalt("BusWetFloor", color=(0.035, 0.042, 0.058, 1.0))
    mat_metal = make_brushed_metal("BusBrushedSteel", color=(0.62, 0.66, 0.74, 1.0), roughness=0.22, metallic=0.92)
    mat_dark_metal = make_brushed_metal("BusDarkTrim", color=(0.09, 0.11, 0.15, 1.0), roughness=0.32, metallic=0.75)
    mat_yellow_rail = make_brushed_metal("YellowGrabRail", color=(0.92, 0.68, 0.08, 1.0), roughness=0.26, metallic=0.35)
    mat_red_leather = make_stitched_leather("RedBackBench", color=(0.52, 0.04, 0.06, 1.0), roughness=0.34)
    mat_blue_leather = make_stitched_leather("SideSeatLeather", color=(0.08, 0.14, 0.26, 1.0), roughness=0.42)
    mat_glass = make_raindrop_glass("BusRainGlass")
    mat_mirror = make_mirror_mat("BusOverheadMirror")
    mat_led_red = make_emissive("CrimsonCeilingLED", (1.0, 0.12, 0.16, 1.0), strength=14.0)
    mat_led_cyan = make_emissive("CyanNeonOutside", (0.12, 0.85, 1.0, 1.0), strength=16.0)
    mat_led_amber = make_emissive("AmberStreetlight", (1.0, 0.62, 0.14, 1.0), strength=18.0)
    mat_strip_yellow = make_emissive("AisleStrip", (0.95, 0.72, 0.12, 1.0), strength=1.8)

    # Wet reflective bus floor + yellow aisle safety strips
    add_beveled_box("BusFloor", (0, 0, -0.08), (2.7, 8.6, 0.16), mat_floor, bevel=0.01)
    add_beveled_box("StripL", (-0.54, 0, 0.005), (0.055, 7.6, 0.01), mat_strip_yellow, bevel=0.002)
    add_beveled_box("StripR", (0.54, 0, 0.005), (0.055, 7.6, 0.01), mat_strip_yellow, bevel=0.002)

    # Ceiling + recessed aluminum ribs + glowing crimson LED strips
    add_beveled_box("BusCeiling", (0, 0, 2.52), (2.8, 8.6, 0.14), mat_dark_metal, bevel=0.02)
    for y in (-2.4, -0.8, 0.8, 2.4):
        add_beveled_box(f"CeilRib_{y}", (0, y, 2.44), (2.55, 0.12, 0.06), mat_metal, bevel=0.015)
        add_beveled_box(f"LED_{y}", (0, y, 2.42), (0.28, 0.95, 0.04), mat_led_red, bevel=0.01)

    # Lower side panels + beveled brushed-metal window pillars + Raindrop Glass
    add_beveled_box("WallLowL", (-1.32, 0, 0.48), (0.14, 8.6, 0.96), mat_dark_metal, bevel=0.02)
    add_beveled_box("WallLowR", (1.32, 0, 0.48), (0.14, 8.6, 0.96), mat_dark_metal, bevel=0.02)
    add_beveled_box("GlassL", (-1.32, 0, 1.62), (0.03, 8.2, 1.3), mat_glass, bevel=0.0)
    add_beveled_box("GlassR", (1.32, 0, 1.62), (0.03, 8.2, 1.3), mat_glass, bevel=0.0)
    for y in (-3.6, -2.0, -0.4, 1.2, 2.8):
        add_beveled_box(f"PillarL_{y}", (-1.30, y, 1.62), (0.16, 0.18, 1.48), mat_metal, bevel=0.02)
        add_beveled_box(f"PillarR_{y}", (1.30, y, 1.62), (0.16, 0.18, 1.48), mat_metal, bevel=0.02)

    # Back Wall + Overhead Reflective Mirror Frame + Beveled Stitched Red Back Bench
    add_beveled_box("BackWallLow", (0, -3.95, 0.55), (2.7, 0.18, 1.1), mat_dark_metal, bevel=0.02)
    add_beveled_box("BackGlass", (0, -3.92, 1.72), (2.4, 0.04, 1.25), mat_glass, bevel=0.0)
    # 3D Extruded "DON'T SIT" glowing etched warning behind glass (facing +Y toward camera)
    bpy.ops.object.text_add(location=(0, -3.86, 1.72), rotation=(math.pi / 2, 0, math.pi))
    txt = bpy.context.active_object
    txt.data.body = "DON'T SIT"
    txt.data.align_x = "CENTER"
    txt.data.align_y = "CENTER"
    txt.data.size = 0.42
    txt.data.extrude = 0.015
    txt.data.materials.append(make_emissive("EtchedWhite", (0.95, 0.97, 1.0, 1.0), strength=3.5))

    # Stitched Red Back Bench (3 plush beveled cushions!)
    for i, bx in enumerate((-0.78, 0.0, 0.78)):
        add_beveled_box(f"BackSeatCushion_{i}", (bx, -3.42, 0.36), (0.74, 0.62, 0.18), mat_red_leather, bevel=0.06)
        add_beveled_box(f"BackSeatRest_{i}", (bx, -3.72, 0.84), (0.74, 0.18, 0.76), mat_red_leather, bevel=0.06)
    add_beveled_box("BackBenchFrame", (0, -3.45, 0.14), (2.38, 0.55, 0.26), mat_metal, bevel=0.02)

    # Side passenger seats with brushed steel grab handles
    for sy in (-1.8, -0.5, 0.8):
        for sx in (-0.98, 0.98):
            add_beveled_box(f"Seat_{sx}_{sy}", (sx, sy, 0.36), (0.58, 0.52, 0.14), mat_blue_leather, bevel=0.05)
            add_beveled_box(f"SeatBack_{sx}_{sy}", (sx, sy - 0.22, 0.76), (0.58, 0.14, 0.68), mat_blue_leather, bevel=0.05)
            add_cyl(f"SeatHandle_{sx}_{sy}", (sx * 0.72, sy - 0.22, 1.14), 0.018, 0.34, mat_yellow_rail, rot=(0, math.pi / 2, 0))

    # Overhead Yellow Grab Rails + Hanging Straps + Vertical Poles
    for rx in (-0.58, 0.58):
        add_cyl(f"TopRail_{rx}", (rx, -0.4, 2.18), 0.022, 6.8, mat_yellow_rail, rot=(math.pi / 2, 0, 0))
        add_cyl(f"VertPole_{rx}", (rx * 1.05, -2.55, 1.12), 0.022, 2.24, mat_metal)
        for hy in (-2.2, -1.0, 0.2):
            add_beveled_box(f"Strap_{rx}_{hy}", (rx, hy, 1.98), (0.025, 0.03, 0.26), mat_dark_metal, bevel=0.005)
            add_beveled_box(f"Handle_{rx}_{hy}", (rx, hy, 1.82), (0.09, 0.03, 0.09), mat_yellow_rail, bevel=0.015)

    # Real Reflective Mirror Panel mounted near ceiling to showcase raytraced reflections
    add_beveled_box("MirrorFrame", (0, -3.82, 2.24), (1.12, 0.06, 0.24), mat_dark_metal, bevel=0.015)
    add_beveled_box("MirrorGlass", (0, -3.78, 2.24), (1.04, 0.02, 0.18), mat_mirror, bevel=0.0)

    # Rushing Neon City Lights Outside Windows (Refracted through Raindrop Glass!)
    for i, ny in enumerate((-4.5, -2.2, 0.2, 2.5)):
        add_beveled_box(f"NeonOutL_{i}", (-3.4, ny, 1.85), (0.14, 1.4, 0.18), mat_led_cyan if i % 2 == 0 else mat_led_amber, bevel=0.02)
        add_beveled_box(f"NeonOutR_{i}", (3.4, ny + 0.6, 1.85), (0.14, 1.4, 0.18), mat_led_amber if i % 2 == 0 else mat_led_cyan, bevel=0.02)

    # Hero: Midnight Hoodie Kid facing camera (+Y), shocked right in front of the red back seat!
    kid = MidnightHoodieKid(name="HeroKid", location=(0.0, -2.95, 0.0), scale=1.02)
    kid.root.rotation_euler.z = math.pi
    expr = "shocked" if "shocked" in kid.faces else ("shock" if "shock" in kid.faces else list(kid.faces.keys())[0])
    kid.set_face(expr, frame=1)
    kid.set_sweat(True, frame=1)
    kid.set_pose(1, arm_l=(0.0, -2.2, 0.0), arm_r=(0.0, 2.2, 0.0))

    # Cinema Lighting: Overhead Crimson Area + Cool Cyan Rim from Rainy Window + Warm Key on Kid!
    bpy.ops.object.light_add(type="AREA", location=(0.0, -2.4, 2.34))
    l_red = bpy.context.active_object
    l_red.data.energy = 110.0
    l_red.data.color = (1.0, 0.14, 0.18)
    l_red.data.size = 1.6

    bpy.ops.object.light_add(type="AREA", location=(-1.8, -2.6, 1.5), rotation=(0, math.pi / 2.2, 0))
    l_cyan = bpy.context.active_object
    l_cyan.data.energy = 140.0
    l_cyan.data.color = (0.25, 0.82, 1.0)
    l_cyan.data.size = 1.8

    bpy.ops.object.light_add(type="SPOT", location=(0.8, -1.1, 2.15))
    l_key = bpy.context.active_object
    l_key.data.energy = 180.0
    l_key.data.color = (1.0, 0.88, 0.72)
    l_key.data.spot_size = math.radians(48)
    l_key.data.spot_blend = 0.45
    l_key.rotation_euler = (math.radians(52), 0, math.radians(22))

    # Camera (9:16 Cinema Lens 32mm with smooth f/2.4 DOF focused on Midnight Hoodie Kid!)
    bpy.ops.object.camera_add(location=(0.0, -0.55, 1.38))
    cam = bpy.context.active_object
    cam.data.lens = 30.0
    scene.camera = cam
    setup_camera_dof(cam, (0.0, -2.95, 1.15), fstop=2.4)

    return scene


if __name__ == "__main__":
    scene = build_ultra_bus_scene()

    # 1. Render EEVEE Raytraced Cinema Preview (~15-20s on RTX 3050!)
    setup_ultra_render(scene, mode="eevee", frames=1, samples=32, exposure=0.25, motion_blur=False)
    setup_ultra_compositor(scene, glare_threshold=1.05)
    scene.render.image_settings.file_format = "JPEG"
    scene.render.image_settings.quality = 94
    eevee_out = str(OUT_DIR / "preview_v65_eevee.jpg")
    scene.render.filepath = eevee_out
    bpy.ops.render.render(write_still=True)
    print(f"[DONE] EEVEE Raytraced preview -> {eevee_out}")
