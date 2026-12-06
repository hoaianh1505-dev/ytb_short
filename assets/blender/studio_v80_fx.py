"""
Studio v8.0 Living-World & 3D Inked Comic FX Engine for Blender 5.3 (`Midnight Hoodie`)
Distilled & adapted from @caesarscales' 33,000-frame Ricks Clips study:
  1. `add_world_ink_outline`: Universal EEVEE+Cycles dark-espresso comic ink outline for hero 3D props
  2. `spawn_dust_motes_3d`: Floating 3D luminous dust/fog motes (eliminates dead frames in dark horror sets!)
  3. `spawn_moths_around_light`: Fluttering 3D nocturnal moths around streetlamps & neon signs
  4. `spawn_3d_comic_mark`: Real 3D inked `!` and `?` reaction pop-ins (ZERO flat 2D stickers!)
  5. `spawn_3d_shock_ring`: Expanding 3D glowing torus shockwave ring for twist/impact beats
  6. `clamp_camera_to_room`: Clamps every camera keyframe inside room walls/ceiling (Rule #51)
"""

from __future__ import annotations

import math
import random
import bpy

from midnight_hoodie_rig import _ink_hull_mat, _toon_lit_mat


def add_world_ink_outline(obj: bpy.types.Object, thickness: float = 0.012):
    """Apply universal EEVEE+Cycles dark-espresso inverted-hull ink outline to any hero 3D prop mesh."""
    ink = _ink_hull_mat("StudioV80_WorldInk", (0.015, 0.010, 0.008, 1.0))
    targets = [obj] if obj.type == "MESH" else [c for c in obj.children_recursive if c.type == "MESH"]
    for m in targets:
        if any(mod.name == "WorldInkHull" for mod in m.modifiers):
            continue
        m.data.materials.append(ink)
        mod = m.modifiers.new("WorldInkHull", "SOLIDIFY")
        mod.thickness = thickness
        mod.offset = 1.0
        mod.use_flip_normals = True
        mod.use_rim = False
        mod.material_offset = len(m.data.materials) - 1
    return obj


def _make_emissive_mat(name: str, color, strength: float = 4.0) -> bpy.types.Material:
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


def spawn_dust_motes_3d(
    prefix: str,
    center: tuple[float, float, float],
    span: tuple[float, float, float] = (4.0, 4.0, 2.4),
    count: int = 16,
    f_start: int = 1,
    f_end: int = 240,
    color=(1.0, 0.95, 0.80, 1.0),
    seed: int = 42,
) -> list[bpy.types.Object]:
    """Spawn real 3D octahedron/icosphere dust motes drifting across light shafts (Layer F: Living Environment!)."""
    rng = random.Random(seed)
    mat = _make_emissive_mat(f"{prefix}_DustMat", color, strength=3.6)
    motes = []
    for i in range(count):
        bx = center[0] + (rng.random() - 0.5) * span[0]
        by = center[1] + (rng.random() - 0.5) * span[1]
        bz = center[2] + (rng.random() - 0.5) * span[2]
        rad = 0.012 + rng.random() * 0.016
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=rad, location=(bx, by, bz))
        o = bpy.context.active_object
        o.name = f"{prefix}_Mote_{i:02d}"
        o.data.materials.append(mat)
        try:
            o.visible_shadow = False
        except Exception:
            pass
        ph = rng.random() * math.pi * 2.0
        sp = 0.5 + rng.random() * 0.7
        for f in range(f_start, f_end + 1, 6):
            t = (f - f_start) / 24.0
            o.location = (
                bx + math.sin(t * sp + ph) * 0.24,
                by + math.cos(t * sp * 0.8 + ph) * 0.22,
                bz + math.sin(t * sp * 0.6 + ph * 1.3) * 0.16,
            )
            o.keyframe_insert("location", frame=f)
        motes.append(o)
    return motes


def spawn_moths_around_light(
    prefix: str,
    light_loc: tuple[float, float, float],
    count: int = 4,
    f_start: int = 1,
    f_end: int = 240,
    seed: int = 77,
) -> list[bpy.types.Object]:
    """Spawn fluttering 3D nocturnal moths orbiting a streetlamp or neon sign (instant eerie night atmosphere!)."""
    rng = random.Random(seed)
    mat_body = _toon_lit_mat(f"{prefix}_MothBody", (0.12, 0.10, 0.14, 1.0), emit_strength=0.25)
    mat_wing = _make_emissive_mat(f"{prefix}_MothWing", (0.88, 0.92, 1.0, 1.0), strength=2.2)
    moths = []
    for i in range(count):
        root = bpy.data.objects.new(f"{prefix}_Moth_{i}", None)
        bpy.context.collection.objects.link(root)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=8, ring_count=6, radius=0.018, location=(0, 0, 0))
        b = bpy.context.active_object
        b.data.materials.append(mat_body)
        b.parent = root
        for side, sx in (("L", -0.022), ("R", 0.022)):
            bpy.ops.mesh.primitive_plane_add(size=1.0, location=(sx, 0, 0.005))
            w = bpy.context.active_object
            w.scale = (0.032, 0.022, 1.0)
            w.data.materials.append(mat_wing)
            w.parent = root
        r_orb = 0.28 + rng.random() * 0.38
        ph = rng.random() * math.pi * 2.0
        sp = 2.2 + rng.random() * 1.4
        for f in range(f_start, f_end + 1, 3):
            t = (f - f_start) / 24.0
            root.location = (
                light_loc[0] + math.cos(t * sp + ph) * r_orb,
                light_loc[1] + math.sin(t * sp * 1.15 + ph) * r_orb,
                light_loc[2] + math.sin(t * sp * 2.1 + ph) * 0.14,
            )
            root.rotation_euler = (math.sin(f * 1.4) * 0.45, math.cos(f * 1.4) * 0.45, t * sp)
            root.keyframe_insert("location", frame=f)
            root.keyframe_insert("rotation_euler", frame=f)
        moths.append(root)
    return moths


def spawn_3d_comic_mark(
    name: str,
    kind: str = "!",
    location: tuple[float, float, float] = (0.0, 0.0, 1.85),
    f_pop: int = 1,
    f_hide: int = 36,
) -> bpy.types.Object:
    """Real 3D inked `!` or `?` comic badge with elastic pop-in scale animation (Rule #22b: NO flat 2D stickers!)."""
    root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(root)
    root.location = location

    col = (1.0, 0.84, 0.18, 1.0) if kind == "!" else (0.28, 0.86, 1.0, 1.0)
    mat = _toon_lit_mat(f"{name}_Mat", col, emit_strength=0.75, roughness=0.35)
    ink = _ink_hull_mat()

    if kind == "!":
        bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=0.032, radius2=0.062, depth=0.26, location=(0, 0, 0.16))
        bar = bpy.context.active_object
        bar.data.materials.append(mat)
        bar.parent = root
    else:
        bpy.ops.mesh.primitive_torus_add(major_radius=0.075, minor_radius=0.026, location=(0, 0, 0.20))
        arc = bpy.context.active_object
        arc.rotation_euler = (math.radians(90), 0, 0)
        arc.data.materials.append(mat)
        arc.parent = root

    bpy.ops.mesh.primitive_uv_sphere_add(segments=14, ring_count=10, radius=0.042, location=(0, 0, -0.02))
    dot = bpy.context.active_object
    dot.data.materials.append(mat)
    dot.parent = root

    for ch in root.children:
        if ch.type == "MESH":
            ch.data.materials.append(ink)
            md = ch.modifiers.new("Ink", "SOLIDIFY")
            md.thickness = 0.011
            md.offset = 1.0
            md.use_flip_normals = True
            md.material_offset = len(ch.data.materials) - 1

    # Elastic pop-in -> hold -> pop-out
    for f, sc in ((max(1, f_pop - 1), 0.001), (f_pop + 3, 1.28), (f_pop + 6, 1.0), (max(f_pop + 7, f_hide - 3), 1.0), (f_hide, 0.001)):
        root.scale = (sc, sc, sc)
        root.keyframe_insert("scale", frame=f)
    return root


def spawn_3d_shock_ring(
    name: str,
    center: tuple[float, float, float],
    f_start: int,
    duration: int = 14,
    color=(0.35, 0.92, 1.0, 1.0),
) -> bpy.types.Object:
    """Expanding 3D glowing torus shockwave ring on twist/impact beats."""
    mat = _make_emissive_mat(f"{name}_RingMat", color, strength=8.5)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.35, minor_radius=0.024, major_segments=36, minor_segments=10, location=center)
    ring = bpy.context.active_object
    ring.name = name
    ring.data.materials.append(mat)
    try:
        ring.visible_shadow = False
    except Exception:
        pass
    for f, sc in ((max(1, f_start - 1), 0.001), (f_start, 0.35), (f_start + duration, 3.6), (f_start + duration + 1, 0.001)):
        ring.scale = (sc, sc, sc * 0.35)
        ring.keyframe_insert("scale", frame=f)
    return ring


def clamp_camera_to_room(
    cam_obj: bpy.types.Object,
    bounds_min: tuple[float, float, float],
    bounds_max: tuple[float, float, float],
    margin: float = 0.25,
):
    """Rule #51: Clamp every camera location keyframe inside room walls & ceiling so cameras NEVER clip behind walls!"""
    if not cam_obj.animation_data or not cam_obj.animation_data.action:
        return
    lo = [bounds_min[i] + margin for i in range(3)]
    hi = [bounds_max[i] - margin for i in range(3)]
    action = cam_obj.animation_data.action
    fcurves = getattr(action, "fcurves", [])
    for fc in fcurves:
        if fc.data_path == "location" and fc.array_index in (0, 1, 2):
            idx = fc.array_index
            for kp in fc.keyframe_points:
                kp.co.y = max(lo[idx], min(hi[idx], kp.co.y))
            fc.update()
