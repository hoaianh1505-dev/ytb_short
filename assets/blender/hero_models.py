"""
Ultra-Detailed Hero 3D Model Builders for Blender 5.3 (bmesh + PBR + Micro-Details).
Replaces basic primitives with true curved silhouettes, balustrades, upturned pagoda roofs,
recessed glowing windows, taut rigging cables, curved billowing sails, and wave-displaced water.
"""

from __future__ import annotations

import math
import bmesh
import bpy
from mathutils import Vector


def _assign_mat(obj: bpy.types.Object, mat: bpy.types.Material):
    if obj.data.materials:
        obj.data.materials[0] = mat
    else:
        obj.data.materials.append(mat)


def _smooth(obj: bpy.types.Object):
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.shade_smooth()


def _make_cable(name: str, p1: Vector, p2: Vector, radius: float, mat: bpy.types.Material, parent: bpy.types.Object):
    diff = p2 - p1
    length = diff.length
    if length < 1e-4:
        return None
    mid = (p1 + p2) * 0.5
    bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=radius, depth=length, location=mid)
    obj = bpy.context.active_object
    obj.name = name
    obj.rotation_mode = "QUATERNION"
    obj.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(diff.normalized())
    _assign_mat(obj, mat)
    obj.parent = parent
    return obj


def _build_curved_hull_mesh(name: str) -> bpy.types.Object:
    """Create a true lofted, tapered, curved ancient East Asian warship hull using bmesh."""
    mesh = bpy.data.meshes.new(name)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)

    bm = bmesh.new()
    # Cross-section stations along X from stern (-2.5) to sweeping pointed bow (+2.9)
    # Each station: (x, half_width_bottom, half_width_top, z_bottom, z_top)
    stations = [
        (-2.55, 0.42, 0.78, 0.35, 1.38),
        (-1.80, 0.62, 0.96, 0.08, 1.22),
        (-0.80, 0.74, 1.08, 0.00, 1.12),
        (0.40, 0.74, 1.06, 0.00, 1.12),
        (1.40, 0.56, 0.88, 0.10, 1.26),
        (2.25, 0.24, 0.48, 0.38, 1.52),
        (2.90, 0.03, 0.06, 0.85, 1.82),
    ]

    rings = []
    for x, wb, wt, zb, zt in stations:
        zm = (zb + zt) * 0.52
        wm = (wb + wt) * 0.56
        pts = [
            (x, 0.0, zb - 0.06),   # keel
            (x, -wb, zb + 0.12),   # lower port
            (x, -wm, zm),          # mid port
            (x, -wt, zt),          # gunwale port
            (x, 0.0, zt - 0.04),   # deck center
            (x, wt, zt),           # gunwale starboard
            (x, wm, zm),           # mid starboard
            (x, wb, zb + 0.12),    # lower starboard
        ]
        rings.append([bm.verts.new(p) for p in pts])

    n = len(rings[0])
    for i in range(len(rings) - 1):
        r0, r1 = rings[i], rings[i + 1]
        for j in range(n):
            jn = (j + 1) % n
            bm.faces.new((r0[j], r1[j], r1[jn], r0[jn]))

    # Cap stern & bow
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

    sub = obj.modifiers.new("Subsurf", "SUBSURF")
    sub.levels = 1
    sub.render_levels = 2
    _smooth(obj)
    return obj


def _build_pagoda_roof(name: str, width_x: float, width_y: float, height: float, mat: bpy.types.Material, parent: bpy.types.Object, location=(0, 0, 0)):
    """Sweeping curved East Asian pagoda roof with upturned eaves."""
    mesh = bpy.data.meshes.new(name)
    obj = bpy.data.objects.new(name, mesh)
    obj.location = location
    bpy.context.collection.objects.link(obj)

    bm = bmesh.new()
    nx, ny = 8, 8
    grid = []
    for ix in range(nx + 1):
        u = (ix / nx) * 2.0 - 1.0  # -1..1
        row = []
        for iy in range(ny + 1):
            v = (iy / ny) * 2.0 - 1.0
            r = max(abs(u), abs(v))
            # Concave sweeping pagoda curve with upturned corners!
            z = height * (1.0 - r) ** 1.65 + 0.14 * (u * u * v * v)
            row.append(bm.verts.new((u * width_x * 0.5, v * width_y * 0.5, z)))
        grid.append(row)

    for ix in range(nx):
        for iy in range(ny):
            bm.faces.new((grid[ix][iy], grid[ix + 1][iy], grid[ix + 1][iy + 1], grid[ix][iy + 1]))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

    sol = obj.modifiers.new("Solidify", "SOLIDIFY")
    sol.thickness = 0.08
    _assign_mat(obj, mat)
    _smooth(obj)
    obj.parent = parent
    return obj


def _build_billowing_sail(name: str, width_y: float, height_z: float, bulge_x: float, mat: bpy.types.Material, parent: bpy.types.Object, location=(0, 0, 0)):
    """Wind-filled curved ribbed sail."""
    mesh = bpy.data.meshes.new(name)
    obj = bpy.data.objects.new(name, mesh)
    obj.location = location
    bpy.context.collection.objects.link(obj)

    bm = bmesh.new()
    ny, nz = 10, 10
    grid = []
    for iz in range(nz + 1):
        v = iz / nz  # 0..1
        row = []
        for iy in range(ny + 1):
            u = (iy / ny) * 2.0 - 1.0
            # Wind belly curve forward (+X)
            x = bulge_x * math.sin(v * math.pi) * (1.0 - 0.35 * u * u)
            y = u * width_y * 0.5 * (1.0 - 0.12 * v)
            z = (v - 0.5) * height_z
            row.append(bm.verts.new((x, y, z)))
        grid.append(row)

    for iz in range(nz):
        for iy in range(ny):
            bm.faces.new((grid[iz][iy], grid[iz][iy + 1], grid[iz + 1][iy + 1], grid[iz + 1][iy]))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

    sol = obj.modifiers.new("Solidify", "SOLIDIFY")
    sol.thickness = 0.035
    _assign_mat(obj, mat)
    _smooth(obj)
    obj.parent = parent
    return obj


def build_hero_warship(
    name: str,
    location,
    rot_z_deg: float,
    scale: float,
    mats: dict[str, bpy.types.Material],
) -> bpy.types.Object:
    """
    Build a 60+ sub-part hero ancient warship (facing +X by default):
      - Lofted curved hull + raised timber strakes + brass rivets
      - Carved wooden deck railings (balusters + handrails)
      - Multi-part stern pagoda cabin with corner pillars, recessed glowing windows, sweeping upturned tiled roof, golden finial & hanging lanterns
      - Tall tapered mast + crow's nest + curved billowing ribbed sail + taut rigging ropes
      - Embossed bronze war shields + wooden oars + dragon bowsprit
    """
    root = bpy.data.objects.new(name, None)
    root.location = location
    root.rotation_euler = (0, 0, math.radians(rot_z_deg))
    root.scale = (scale, scale, scale)
    bpy.context.collection.objects.link(root)

    # 1. Curved lofted hull
    hull = _build_curved_hull_mesh(f"{name}_Hull")
    _assign_mat(hull, mats["planks"])
    hull.parent = root

    # 2. Brass trim strakes + glowing rivet studs along port & starboard sides
    for side in (-1, 1):
        for rz, rw in ((0.62, 0.96), (1.06, 1.05)):
            bpy.ops.mesh.primitive_cube_add(size=1.0, location=(-0.15, side * rw, rz))
            strake = bpy.context.active_object
            strake.scale = (4.1, 0.055, 0.065)
            _assign_mat(strake, mats["brass"])
            strake.parent = root
            for rx in (-1.8, -1.2, -0.6, 0.0, 0.6, 1.2, 1.7):
                bpy.ops.mesh.primitive_uv_sphere_add(segments=8, ring_count=6, radius=0.028, location=(rx, side * (rw + 0.03), rz))
                riv = bpy.context.active_object
                _assign_mat(riv, mats["brass"])
                riv.parent = root

    # 3. Carved wooden deck balustrade railings (posts + top handrail)
    for side in (-1, 1):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.25, side * 0.96, 1.48))
        rail = bpy.context.active_object
        rail.scale = (3.1, 0.06, 0.06)
        _assign_mat(rail, mats["wood_trim"])
        rail.parent = root
        for px in (-1.1, -0.5, 0.1, 0.7, 1.3, 1.75):
            bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.032, depth=0.38, location=(px, side * 0.96, 1.29))
            post = bpy.context.active_object
            _assign_mat(post, mats["wood_trim"])
            post.parent = root

    # 4. Stern Pagoda War Cabin (-X stern) with pillars, recessed glowing windows & upturned roof!
    cx = -1.55
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(cx, 0, 1.72))
    cab = bpy.context.active_object
    cab.scale = (1.38, 1.32, 0.98)
    _assign_mat(cab, mats["crimson"])
    cab.parent = root

    # 4 corner timber columns
    for dx in (-0.68, 0.68):
        for dy in (-0.65, 0.65):
            bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.06, depth=1.06, location=(cx + dx, dy, 1.74))
            col = bpy.context.active_object
            _assign_mat(col, mats["wood_trim"])
            col.parent = root

    # Recessed glowing golden lattice windows on sides & front
    for side in (-1, 1):
        for wx in (-0.32, 0.32):
            bpy.ops.mesh.primitive_cube_add(size=1.0, location=(cx + wx, side * 0.665, 1.76))
            frame = bpy.context.active_object
            frame.scale = (0.36, 0.04, 0.42)
            _assign_mat(frame, mats["brass"])
            frame.parent = root

            bpy.ops.mesh.primitive_cube_add(size=1.0, location=(cx + wx, side * 0.68, 1.76))
            pane = bpy.context.active_object
            pane.scale = (0.28, 0.02, 0.34)
            _assign_mat(pane, mats["window_glow"])
            pane.parent = root

    # Sweeping curved pagoda roof + golden roof ridge + finial orb
    _build_pagoda_roof(f"{name}_PagodaRoof", 2.05, 1.95, 0.56, mats["roof_tile"], root, location=(cx, 0, 2.22))
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.05, depth=1.05, location=(cx, 0, 2.78))
    ridge = bpy.context.active_object
    ridge.rotation_euler = (0, math.radians(90), 0)
    _assign_mat(ridge, mats["brass"])
    ridge.parent = root
    bpy.ops.mesh.primitive_uv_sphere_add(segments=14, ring_count=10, radius=0.11, location=(cx, 0, 2.92))
    finial = bpy.context.active_object
    _assign_mat(finial, mats["brass"])
    _smooth(finial)
    finial.parent = root

    # Hanging glowing red lanterns at pagoda eaves!
    for side in (-1, 1):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.11, location=(cx + 0.85, side * 0.82, 2.02))
        lant = bpy.context.active_object
        lant.scale = (0.85, 0.85, 1.25)
        _assign_mat(lant, mats["lantern_glow"])
        _smooth(lant)
        lant.parent = root

    # 5. Tapered Mast + Crow's Nest + Billowing Curved Sail + Battens + Rigging Cables!
    mx = 0.25
    bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=0.11, radius2=0.055, depth=4.65, location=(mx, 0, 3.35))
    mast = bpy.context.active_object
    _assign_mat(mast, mats["bark"])
    _smooth(mast)
    mast.parent = root

    # Crow's nest wooden basket
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.32, depth=0.30, location=(mx, 0, 4.95))
    nest = bpy.context.active_object
    _assign_mat(nest, mats["wood_trim"])
    nest.parent = root

    # Billowing curved crimson sail + bamboo battens
    _build_billowing_sail(f"{name}_Sail", 2.45, 2.65, 0.42, mats["sail"], root, location=(mx + 0.14, 0, 3.35))
    for bz in (2.35, 2.95, 3.55, 4.15, 4.65):
        v = (bz - 2.02) / 2.65
        bx = mx + 0.14 + 0.42 * math.sin(max(0.0, min(1.0, v)) * math.pi)
        bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.032, depth=2.55, location=(bx, 0, bz))
        bat = bpy.context.active_object
        bat.rotation_euler = (math.radians(90), 0, 0)
        _assign_mat(bat, mats["wood_trim"])
        bat.parent = root

    # Taut rigging ropes (masthead to bow, stern, and gunwales!)
    mast_top = Vector((mx, 0, 5.45))
    _make_cable(f"{name}_RigBow", mast_top, Vector((2.75, 0, 1.75)), 0.014, mats["rope"], root)
    _make_cable(f"{name}_RigStern", mast_top, Vector((cx + 0.2, 0, 2.75)), 0.014, mats["rope"], root)
    for side in (-1, 1):
        _make_cable(f"{name}_RigSide_{side}", Vector((mx, 0, 4.85)), Vector((mx - 0.3, side * 0.96, 1.48)), 0.012, mats["rope"], root)
        _make_cable(f"{name}_RigSide2_{side}", Vector((mx, 0, 4.85)), Vector((mx + 0.5, side * 0.92, 1.48)), 0.012, mats["rope"], root)

    # 6. Embossed Bronze War Shields + Wooden Oars along both sides
    for side in (-1, 1):
        for sx in (-0.55, 0.15, 0.85, 1.45):
            bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.25, depth=0.06, location=(sx, side * 1.02, 1.42))
            sh = bpy.context.active_object
            sh.rotation_euler = (math.radians(90), 0, 0)
            _assign_mat(sh, mats["brass"])
            sh.parent = root

            bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.08, location=(sx, side * 1.06, 1.42))
            boss = bpy.context.active_object
            _assign_mat(boss, mats["crimson"])
            boss.parent = root

        # Wooden rowing oars poking out below deck
        for ox in (-0.7, 0.0, 0.7):
            _make_cable(f"{name}_Oar_{side}_{ox}", Vector((ox, side * 0.85, 0.82)), Vector((ox - 0.35, side * 2.15, 0.15)), 0.032, mats["wood_trim"], root)

    # 7. Golden Dragon-style Bowsprit ornament at front (+X)
    bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=0.11, radius2=0.025, depth=1.05, location=(3.15, 0, 1.98))
    sprit = bpy.context.active_object
    sprit.rotation_euler = (0, math.radians(68), 0)
    _assign_mat(sprit, mats["brass"])
    sprit.parent = root

    return root
