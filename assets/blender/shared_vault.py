"""
Studio v8.1 Shared Asset Vault & Live Character Re-Hydration Engine (`d:\YTB_SHORT\assets\blender\shared_vault.py`)

Directly implements User Feedback Upgrades:
  1. `import_shared_vehicle()`: Imports real sculpted CC0 GLB vehicles (sedans, taxis, vans, police,
     ambulances, trucks, motorcycles, photoreal ToyCar) from `library/vehicles/` with auto-scaling,
     grounding to z=0, and glossy clearcoat material enhancement — ZERO sloppy 2-box cube cars!
  2. `animate_saved_character_v81()`: Drives REAL per-frame (`step=1`) curved Quadratic-Bezier arm &
     leg animation on saved `StudioCharacterV80` rigs (natural stride swing, expressive talking gestures,
     pointing, head-grab panic, holding phone/props, breathing, and torso lean — ZERO stiff sliding!).
"""

from __future__ import annotations

import math
from pathlib import Path
import bpy
from mathutils import Vector

VEH_ROOT = Path(r"d:\YTB_SHORT\assets\blender\library\vehicles")


def list_shared_vehicles() -> list[Path]:
    if not VEH_ROOT.exists():
        return []
    return sorted(VEH_ROOT.rglob("*.glb"))


def import_shared_vehicle(
    keyword: str = "sedan",
    location: tuple[float, float, float] = (0.0, 0.0, 0.0),
    target_length: float = 4.2,
    rot_z_deg: float = 0.0,
    name: str | None = None,
) -> bpy.types.Object | None:
    """Import a real sculpted CC0 GLB vehicle from the shared mega-library with auto-scaling & grounding."""
    glbs = list_shared_vehicles()
    kw = keyword.lower()
    chosen = next((p for p in glbs if kw in p.stem.lower()), None)
    if chosen is None and glbs:
        chosen = glbs[0]
    if chosen is None:
        print(f"[SharedVault] No vehicle GLB found for '{keyword}' in {VEH_ROOT}")
        return None

    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(chosen))
    imported = [o for o in bpy.data.objects if o not in before]
    if not imported:
        return None

    root = bpy.data.objects.new(name or f"Veh_{chosen.stem}", None)
    bpy.context.collection.objects.link(root)
    top_objs = [o for o in imported if o.parent not in imported]
    for o in top_objs:
        o.parent = root

    bpy.context.view_layer.update()
    # Compute world bounding box across imported meshes
    pts = []
    for o in imported:
        if o.type == "MESH":
            for v in o.bound_box:
                pts.append(o.matrix_world @ Vector(v))
    if pts:
        xs = [p.x for p in pts]
        ys = [p.y for p in pts]
        zs = [p.z for p in pts]
        span = max(max(xs) - min(xs), max(ys) - min(ys), 1e-4)
        sc = target_length / span
        root.scale = (sc, sc, sc)
        bpy.context.view_layer.update()
        # Ground tires cleanly to location[2]
        min_z = min((o.matrix_world @ Vector(v)).z for o in imported if o.type == "MESH" for v in o.bound_box)
        root.location = (location[0], location[1], location[2] - min_z)
    else:
        root.location = location

    root.rotation_euler = (0.0, 0.0, math.radians(rot_z_deg))
    # Upgrade imported vehicle materials with crisp automotive clearcoat sheen!
    for o in imported:
        if o.type == "MESH":
            for m in o.data.materials:
                if m and m.use_nodes:
                    bsdf = m.node_tree.nodes.get("Principled BSDF")
                    if bsdf:
                        bsdf.inputs["Roughness"].default_value = min(0.32, bsdf.inputs["Roughness"].default_value)
                        if "Coat Weight" in bsdf.inputs:
                            bsdf.inputs["Coat Weight"].default_value = 0.85
    return root


def _eval_quad_bezier(p0, p1, p2, segs: int = 10):
    out = []
    for i in range(segs + 1):
        t = i / float(segs)
        u = 1.0 - t
        out.append((
            u * u * p0[0] + 2.0 * u * t * p1[0] + t * t * p2[0],
            u * u * p0[1] + 2.0 * u * t * p1[1] + t * t * p2[1],
            u * u * p0[2] + 2.0 * u * t * p1[2] + t * t * p2[2],
            1.0,
        ))
    return out


def _set_curve_pts(cu_obj: bpy.types.Object | None, p0, p1, p2, frame: int):
    if not cu_obj or cu_obj.type != "CURVE" or not cu_obj.data.splines:
        return
    pts = cu_obj.data.splines[0].points
    samples = _eval_quad_bezier(p0, p1, p2, segs=len(pts) - 1)
    for i, co in enumerate(samples):
        pts[i].co = co
        pts[i].keyframe_insert("co", frame=frame)


def animate_saved_character_v81(
    char_prefix: str,
    f0: int,
    f1: int,
    p0: tuple[float, float, float],
    p1: tuple[float, float, float],
    mode: str = "auto",
    rot_z_deg: float | None = None,
    sprint: bool = False,
):
    """
    Studio v8.1 Real Full-Body Curved Bezier Animation on Saved Characters (`step=1`):
      - Drives actual Quadratic-Bezier leg strides + knee lifts + shoe pitch + opposite arm swing when moving!
      - Drives expressive standing acting poses (`talk`, `panic`, `point`, `hold_phone`, `look_around`) when stationary!
      - Eliminates 100% of stiff sliding or frozen-arm motion!
    """
    root = bpy.data.objects.get(f"{char_prefix}_Root")
    if not root:
        return
    root.hide_viewport = False
    root.hide_render = False
    for ch in root.children_recursive:
        if "_Face_" not in ch.name and not ch.name.endswith("_Sweat"):
            ch.hide_viewport = False
            ch.hide_render = False

    pelvis = bpy.data.objects.get(f"{char_prefix}_Pelvis")
    torso = bpy.data.objects.get(f"{char_prefix}_Torso")
    head = bpy.data.objects.get(f"{char_prefix}_Head")
    arm_l = bpy.data.objects.get(f"{char_prefix}_ArmL")
    arm_r = bpy.data.objects.get(f"{char_prefix}_ArmR")
    hand_l = bpy.data.objects.get(f"{char_prefix}_HandL")
    hand_r = bpy.data.objects.get(f"{char_prefix}_HandR")
    leg_l = bpy.data.objects.get(f"{char_prefix}_LegL")
    leg_r = bpy.data.objects.get(f"{char_prefix}_LegR")
    foot_l = bpy.data.objects.get(f"{char_prefix}_ShoeL") or bpy.data.objects.get(f"{char_prefix}_FootL")
    foot_r = bpy.data.objects.get(f"{char_prefix}_ShoeR") or bpy.data.objects.get(f"{char_prefix}_FootR")

    dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
    dist = math.hypot(dx, dy)
    is_walking = (mode == "walk") or (mode == "auto" and dist > 0.12)

    # Studio v8.2 Anti-Moonwalk Lock: When walking, ALWAYS auto-face travel direction `atan2(dx, -dy)`!
    if is_walking and dist > 1e-4:
        rz = math.atan2(dx, -dy)
    else:
        rz = math.radians(rot_z_deg) if rot_z_deg is not None else root.rotation_euler.z
    root.rotation_euler = (0.0, 0.0, rz)
    root.keyframe_insert("rotation_euler", frame=f0)

    # Local anchor origins matching Studio v8.4 `@RicksClips3000` Character proportions
    pelvis_z0 = pelvis.location.z if pelvis else 0.50
    sh_l, sh_r = (-0.148, 0.0, 0.43), (0.148, 0.0, 0.43)
    hp_l, hp_r = (-0.072, 0.0, 0.03), (0.072, 0.0, 0.03)
    total = max(2, f1 - f0)
    step_f = 13.0 if sprint else 20.0
    stride_y = 0.18 if sprint else 0.13
    lift_z = 0.12 if sprint else 0.075

    for f in range(f0, f1 + 1, 1):
        u = (f - f0) / float(total)
        t = (f - f0) / 24.0
        s = u * u * (3.0 - 2.0 * u)
        root.location = (p0[0] + dx * s, p0[1] + dy * s, p0[2] + dz * s)
        root.keyframe_insert("location", frame=f)

        if is_walking:
            env = min(1.0, (f - f0) / 6.0, (f1 - f + 1) / 6.0)
            ph = ((f - f0) / step_f) * 2.0 * math.pi
            sl, sr = math.sin(ph) * env, -math.sin(ph) * env
            cl, cr = max(0.0, math.cos(ph)) * env, max(0.0, -math.cos(ph)) * env

            # Curved Bezier legs + foot pitch
            for side, hp, leg_cu, ft, sv, cv in (("L", hp_l, leg_l, foot_l, sl, cl), ("R", hp_r, leg_r, foot_r, sr, cr)):
                k_pt = (hp[0], hp[1] - sv * stride_y * 0.55 - cv * 0.05, hp[2] - 0.25 + cv * lift_z * 0.6)
                a_pt = (hp[0], hp[1] - sv * stride_y, hp[2] - 0.51 + cv * lift_z)
                _set_curve_pts(leg_cu, hp, k_pt, a_pt, f)
                if ft:
                    ft.location = (a_pt[0], a_pt[1] - 0.024, a_pt[2] - 0.005)
                    ft.rotation_euler = (math.radians(sv * 18.0), 0.0, 0.0)
                    ft.keyframe_insert("location", frame=f)
                    ft.keyframe_insert("rotation_euler", frame=f)

            # Opposite curved Bezier arms!
            el_l = (sh_l[0] - 0.08, sh_l[1] + sr * 0.06 - 0.02, sh_l[2] - 0.17)
            hd_l = (sh_l[0] - 0.06, sh_l[1] + sr * 0.14 - 0.03, sh_l[2] - 0.34 + abs(sr) * 0.04)
            el_r = (sh_r[0] + 0.08, sh_r[1] + sl * 0.06 - 0.02, sh_r[2] - 0.17)
            hd_r = (sh_r[0] + 0.06, sh_r[1] + sl * 0.14 - 0.03, sh_r[2] - 0.34 + abs(sl) * 0.04)
            _set_curve_pts(arm_l, sh_l, el_l, hd_l, f)
            _set_curve_pts(arm_r, sh_r, el_r, hd_r, f)
            if hand_l:
                hand_l.location = hd_l
                hand_l.keyframe_insert("location", frame=f)
            if hand_r:
                hand_r.location = hd_r
                hand_r.keyframe_insert("location", frame=f)

            if pelvis:
                pelvis.location.z = pelvis_z0 + abs(math.sin(ph)) * (0.048 if sprint else 0.028) * env
                pelvis.keyframe_insert("location", index=2, frame=f)
            if torso:
                torso.rotation_euler = (math.radians((10.0 if sprint else 4.0) * env), math.radians(sl * 3.0), math.radians(sl * 5.0))
                torso.keyframe_insert("rotation_euler", frame=f)
            if head:
                head.rotation_euler = (math.radians(-(5.0 if sprint else 2.0) * env), math.radians(-sl * 2.0), math.radians(-sl * 3.0))
                head.keyframe_insert("rotation_euler", frame=f)
        else:
            # Expressive standing acting poses (`talk`, `panic`, `point`, `hold_phone`, `look_around`)
            w = 0.5 + 0.5 * math.sin(t * 2.4)
            if mode == "panic":
                el_l, hd_l = (sh_l[0] - 0.17, sh_l[1] - 0.08, sh_l[2] + 0.05), (sh_l[0] - 0.13, sh_l[1] - 0.15, sh_l[2] + 0.25 + 0.02 * w)
                el_r, hd_r = (sh_r[0] + 0.17, sh_r[1] - 0.08, sh_r[2] + 0.05), (sh_r[0] + 0.13, sh_r[1] - 0.15, sh_r[2] + 0.25 + 0.02 * w)
            elif mode == "point":
                el_l, hd_l = (sh_l[0] - 0.08, sh_l[1] - 0.02, sh_l[2] - 0.17), (sh_l[0] - 0.06, sh_l[1] - 0.04, sh_l[2] - 0.35)
                el_r, hd_r = (sh_r[0] + 0.13, sh_r[1] - 0.15, sh_r[2] - 0.02), (sh_r[0] + 0.25, sh_r[1] - 0.34, sh_r[2] + 0.09 + 0.02 * w)
            elif mode == "hold_phone":
                el_l, hd_l = (sh_l[0] - 0.08, sh_l[1] - 0.02, sh_l[2] - 0.17), (sh_l[0] - 0.06, sh_l[1] - 0.04, sh_l[2] - 0.35)
                el_r, hd_r = (sh_r[0] + 0.10, sh_r[1] - 0.14, sh_r[2] - 0.08), (sh_r[0] + 0.02, sh_r[1] - 0.28, sh_r[2] + 0.04 + 0.012 * w)
            else:  # natural `talk` / `look_around`
                el_l, hd_l = (sh_l[0] - 0.11, sh_l[1] - 0.05, sh_l[2] - 0.15), (sh_l[0] - 0.14, sh_l[1] - 0.15 - 0.02 * w, sh_l[2] - 0.13 + 0.03 * w)
                el_r, hd_r = (sh_r[0] + 0.12, sh_r[1] - 0.06, sh_r[2] - 0.14), (sh_r[0] + 0.16, sh_r[1] - 0.17 + 0.02 * w, sh_r[2] - 0.09 + 0.04 * (1 - w))

            _set_curve_pts(arm_l, sh_l, el_l, hd_l, f)
            _set_curve_pts(arm_r, sh_r, el_r, hd_r, f)
            if hand_l:
                hand_l.location = hd_l
                hand_l.keyframe_insert("location", frame=f)
            if hand_r:
                hand_r.location = hd_r
                hand_r.keyframe_insert("location", frame=f)
            if pelvis:
                pelvis.location.z = pelvis_z0 + 0.012 * math.sin(t * 2.1)
                pelvis.keyframe_insert("location", index=2, frame=f)
            if torso:
                torso.rotation_euler = (math.radians(1.8 * math.sin(t * 1.5)), math.radians(1.5 * math.cos(t * 1.1)), math.radians(2.5 * math.sin(t * 0.9)))
                torso.keyframe_insert("rotation_euler", frame=f)
            if head:
                yaw = 14.0 * math.sin(t * 1.2) if mode == "look_around" else 6.0 * math.sin(t * 0.9)
                head.rotation_euler = (math.radians(3.0 * math.sin(t * 2.0)), math.radians(3.5 * math.sin(t * 1.2)), math.radians(yaw))
                head.keyframe_insert("rotation_euler", frame=f)
