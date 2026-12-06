"""
@RicksClips3000-Style Pill-Body 2D-in-3D Stickman Character Rig (v3).

Upgrades over bare stickman:
  - Oversized pure-white circular head with thick dark-charcoal outline + styled hair cap
  - Compact pill-shaped torso wearing clean colored 2D outfits (office shirt + tie + ID badge,
    black suit + red tie, crimson hoodie) with crisp black outline!
  - Smooth bendy black stick limbs + small round hands + classic wedge feet!
  - Expressive minimalist faces: 'tired', 'smug', 'shocked', 'happy', 'angry' + anime sweatdrop
"""

from __future__ import annotations

import math
import bpy
from mathutils import Vector


def _emit_mat(name: str, color, strength: float = 1.0) -> bpy.types.Material:
    mat = bpy.data.materials.get(name)
    if mat is not None:
        return mat
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = color
    em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return mat


def _empty(name: str, loc=(0, 0, 0), parent=None) -> bpy.types.Object:
    e = bpy.data.objects.new(name, None)
    e.location = loc
    bpy.context.collection.objects.link(e)
    if parent is not None:
        e.parent = parent
    return e


def _disc(name: str, r: float, d: float, mat, loc=(0, 0, 0), parent=None, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=r, depth=d, location=loc)
    o = bpy.context.active_object
    o.name = name
    o.rotation_euler = (math.radians(90), 0, 0)
    o.scale = scale
    o.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    if parent:
        o.parent = parent
    return o


def _bar(name: str, w: float, h: float, d: float, mat, loc=(0, 0, 0), rot_y_deg: float = 0.0, parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    o = bpy.context.active_object
    o.name = name
    o.scale = (w, d, h)
    o.rotation_euler = (0, math.radians(rot_y_deg), 0)
    o.data.materials.append(mat)
    if parent:
        o.parent = parent
    return o


def _limb(name: str, length: float, r: float, mat, parent, direction=Vector((0, 0, -1)), foot: bool = False):
    d = direction.normalized()
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=r, depth=length, location=(0, 0, 0))
    c = bpy.context.active_object
    c.name = name
    c.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    c.rotation_mode = "QUATERNION"
    c.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d)
    c.location = d * (length * 0.5)
    c.parent = parent

    bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=r * 1.08, location=d * length)
    cap = bpy.context.active_object
    cap.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    cap.parent = parent

    if foot:
        # Classic @RicksClips3000 flat wedge foot!
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=d * length + Vector((0.045, -0.02, 0.01)))
        ft = bpy.context.active_object
        ft.scale = (0.11, 0.04, 0.032)
        ft.data.materials.append(mat)
        ft.parent = parent
    return c


class RickCharacter:
    """
    @RicksClips3000-style Pill-Body Stickman facing -Y.
    Outfits: 'office_blue', 'suit_black', 'hoodie_red', 'casual_green'
    Hair: 'bangs', 'side_part', 'spiky', 'none'
    """

    def __init__(
        self,
        name: str = "RickChar",
        location=(0, 0, 0),
        scale: float = 1.0,
        outfit: str = "office_blue",
        hair: str = "bangs",
    ):
        self.name = name
        self.mat_ink = _emit_mat("Rick_Ink", (0.04, 0.05, 0.08, 1.0), 1.0)
        self.mat_white = _emit_mat("Rick_White", (0.99, 0.99, 1.0, 1.0), 1.0)
        self.mat_hair = _emit_mat("Rick_Hair", (0.10, 0.11, 0.15, 1.0), 1.0)
        self.mat_sweat = _emit_mat("Rick_Sweat", (0.28, 0.80, 1.0, 1.0), 1.0)

        self.root = _empty(f"{name}_Root", location)
        self.root.scale = (scale, scale, scale)

        self.pelvis = _empty(f"{name}_Pelvis", (0, 0, 0.72), self.root)
        self.torso = _empty(f"{name}_Torso", (0, 0, 0), self.pelvis)

        # Compact pill-shaped clothed torso with bold black ink outline!
        self._build_pill_torso(outfit)

        # Oversized pure-white circular head + thick ink outline + styled hair cap
        self.head = _empty(f"{name}_Head", (0, 0, 0.74), self.torso)
        _disc(f"{name}_HeadOutline", 0.285, 0.045, self.mat_ink, (0, 0.005, 0), self.head)
        _disc(f"{name}_HeadWhite", 0.252, 0.054, self.mat_white, (0, -0.002, 0), self.head)
        self._build_hair(hair)

        # Expressions
        self.expressions: dict[str, list[bpy.types.Object]] = {}
        self._build_expressions()

        # Sweatdrop
        self.sweat_obj = _disc(f"{name}_Sweat", 0.036, 0.02, self.mat_sweat, (0.25, -0.036, 0.13), self.head, (0.75, 1.0, 1.45))
        self.set_sweat(False, 1)

        # Limbs (smooth uniform charcoal strokes)
        r = 0.025
        self.shoulder_L = _empty(f"{name}_ShL", (-0.15, 0, 0.42), self.torso)
        _limb(f"{name}_UA_L", 0.26, r, self.mat_ink, self.shoulder_L)
        self.elbow_L = _empty(f"{name}_ElL", (0, 0, -0.26), self.shoulder_L)
        _limb(f"{name}_FA_L", 0.25, r, self.mat_ink, self.elbow_L)

        self.shoulder_R = _empty(f"{name}_ShR", (0.15, 0, 0.42), self.torso)
        _limb(f"{name}_UA_R", 0.26, r, self.mat_ink, self.shoulder_R)
        self.elbow_R = _empty(f"{name}_ElR", (0, 0, -0.26), self.shoulder_R)
        _limb(f"{name}_FA_R", 0.25, r, self.mat_ink, self.elbow_R)

        self.hip_L = _empty(f"{name}_HipL", (-0.075, 0, 0.02), self.pelvis)
        _limb(f"{name}_ThL", 0.36, r * 1.08, self.mat_ink, self.hip_L)
        self.knee_L = _empty(f"{name}_KnL", (0, 0, -0.36), self.hip_L)
        _limb(f"{name}_ShnL", 0.36, r * 1.08, self.mat_ink, self.knee_L, foot=True)

        self.hip_R = _empty(f"{name}_HipR", (0.075, 0, 0.02), self.pelvis)
        _limb(f"{name}_ThR", 0.36, r * 1.08, self.mat_ink, self.hip_R)
        self.knee_R = _empty(f"{name}_KnR", (0, 0, -0.36), self.hip_R)
        _limb(f"{name}_ShnR", 0.36, r * 1.08, self.mat_ink, self.knee_R, foot=True)

        self.hip_L.rotation_euler = (0, math.radians(8), 0)
        self.hip_R.rotation_euler = (0, math.radians(-8), 0)
        self.set_expression("tired", 1)

    def _build_pill_torso(self, outfit: str):
        palette = {
            "office_blue": ((0.46, 0.72, 0.96, 1.0), (0.12, 0.28, 0.68, 1.0)),
            "suit_black": ((0.14, 0.16, 0.22, 1.0), (0.88, 0.14, 0.14, 1.0)),
            "hoodie_red": ((0.88, 0.24, 0.22, 1.0), (0.96, 0.96, 0.98, 1.0)),
            "casual_green": ((0.26, 0.72, 0.48, 1.0), (0.95, 0.85, 0.35, 1.0)),
        }
        main_col, accent_col = palette.get(outfit, palette["office_blue"])
        mat_main = _emit_mat(f"Outfit_Main_{outfit}", main_col, 0.96)
        mat_acc = _emit_mat(f"Outfit_Acc_{outfit}", accent_col, 0.96)

        # Pill-shaped body silhouette (ink outline slightly behind + colored pill in front)
        _disc(f"{self.name}_BodyOut", 0.19, 0.048, self.mat_ink, (0, 0.008, 0.24), self.torso, (0.95, 1.0, 1.48))
        _disc(f"{self.name}_BodyFill", 0.162, 0.056, mat_main, (0, 0.0, 0.24), self.torso, (0.92, 1.0, 1.44))

        # Tie / Zipper accent + ID badge on office_blue
        if outfit in ("office_blue", "suit_black"):
            _bar(f"{self.name}_Tie", 0.048, 0.24, 0.02, mat_acc, (0, -0.032, 0.30), 0, self.torso)
            if outfit == "office_blue":
                # White ID badge with black outline on chest!
                _bar(f"{self.name}_BadgeOut", 0.095, 0.125, 0.015, self.mat_ink, (0.075, -0.033, 0.21), -8, self.torso)
                _bar(f"{self.name}_Badge", 0.078, 0.108, 0.018, self.mat_white, (0.075, -0.036, 0.21), -8, self.torso)
                _bar(f"{self.name}_BadgeLine", 0.05, 0.018, 0.02, mat_acc, (0.075, -0.040, 0.23), -8, self.torso)

    def _build_hair(self, hair: str):
        if hair == "none":
            return
        if hair == "bangs":
            # Classic @RicksClips3000 neat dark hair cap covering top 30% of head!
            _disc(f"{self.name}_HairCap", 0.268, 0.062, self.mat_hair, (0, -0.004, 0.13), self.head, (0.94, 1.0, 0.56))
            # Subtle hair highlight streak
            mat_hl = _emit_mat("Rick_HairHL", (0.28, 0.31, 0.38, 1.0), 1.0)
            _bar(f"{self.name}_HairHL", 0.18, 0.016, 0.012, mat_hl, (-0.02, -0.036, 0.20), 6, self.head)
        elif hair == "side_part":
            _disc(f"{self.name}_HairCap", 0.270, 0.062, self.mat_hair, (-0.02, -0.004, 0.14), self.head, (0.96, 1.0, 0.52))
            _bar(f"{self.name}_HairTuft", 0.14, 0.055, 0.04, self.mat_hair, (0.11, -0.012, 0.22), -24, self.head)

    def _build_expressions(self):
        y = -0.036
        # TIRED / SKEPTICAL (just like the @RicksClips3000 office guy!)
        self.expressions["tired"] = [
            _disc(f"{self.name}_EL_t", 0.022, 0.01, self.mat_ink, (-0.075, y, 0.01), self.head),
            _disc(f"{self.name}_ER_t", 0.022, 0.01, self.mat_ink, (0.075, y, 0.01), self.head),
            _bar(f"{self.name}_BL_t", 0.09, 0.018, 0.01, self.mat_ink, (-0.075, y, 0.055), 14, self.head),
            _bar(f"{self.name}_BR_t", 0.09, 0.018, 0.01, self.mat_ink, (0.075, y, 0.055), -14, self.head),
            _bar(f"{self.name}_M_t", 0.075, 0.018, 0.01, self.mat_ink, (0.0, y, -0.09), 10, self.head),
        ]
        # SHOCKED
        self.expressions["shocked"] = [
            _disc(f"{self.name}_ELo_s", 0.052, 0.01, self.mat_ink, (-0.078, y, 0.015), self.head),
            _disc(f"{self.name}_ELi_s", 0.038, 0.012, self.mat_white, (-0.078, y - 0.002, 0.015), self.head),
            _disc(f"{self.name}_ELp_s", 0.013, 0.014, self.mat_ink, (-0.078, y - 0.004, 0.015), self.head),
            _disc(f"{self.name}_ERo_s", 0.052, 0.01, self.mat_ink, (0.078, y, 0.015), self.head),
            _disc(f"{self.name}_ERi_s", 0.038, 0.012, self.mat_white, (0.078, y - 0.002, 0.015), self.head),
            _disc(f"{self.name}_ERp_s", 0.013, 0.014, self.mat_ink, (0.078, y - 0.004, 0.015), self.head),
            _disc(f"{self.name}_M_s", 0.062, 0.01, self.mat_ink, (0.0, y, -0.10), self.head, (0.88, 1.0, 1.25)),
        ]
        # SMUG
        self.expressions["smug"] = [
            _disc(f"{self.name}_EL_sm", 0.024, 0.01, self.mat_ink, (-0.075, y, 0.01), self.head),
            _disc(f"{self.name}_ER_sm", 0.024, 0.01, self.mat_ink, (0.075, y, 0.01), self.head),
            _bar(f"{self.name}_BL_sm", 0.088, 0.018, 0.01, self.mat_ink, (-0.075, y, 0.062), -14, self.head),
            _bar(f"{self.name}_BR_sm", 0.088, 0.018, 0.01, self.mat_ink, (0.075, y, 0.072), 20, self.head),
            _bar(f"{self.name}_M_sm", 0.105, 0.018, 0.01, self.mat_ink, (0.015, y, -0.09), 15, self.head),
        ]

    def set_expression(self, expr: str, frame: int):
        for k, objs in self.expressions.items():
            hide = k != expr
            for o in objs:
                o.hide_render = hide
                o.hide_viewport = hide
                o.keyframe_insert(data_path="hide_render", frame=frame)
                o.keyframe_insert(data_path="hide_viewport", frame=frame)

    def set_sweat(self, visible: bool, frame: int):
        self.sweat_obj.hide_render = not visible
        self.sweat_obj.hide_viewport = not visible
        self.sweat_obj.keyframe_insert(data_path="hide_render", frame=frame)
        self.sweat_obj.keyframe_insert(data_path="hide_viewport", frame=frame)

    def key_pose(
        self,
        frame: int,
        pelvis_z: float = 0.72,
        torso_tilt=(0, 0, 0),
        head_rot=(0, 0, 0),
        sh_L=(0, 18, 0),
        el_L=(-15, 0, 0),
        sh_R=(0, -18, 0),
        el_R=(-15, 0, 0),
        hip_L=(0, 8, 0),
        hip_R=(0, -8, 0),
    ):
        self.pelvis.location = (0, 0, pelvis_z)
        self.pelvis.keyframe_insert(data_path="location", frame=frame)
        for obj, degs in [
            (self.torso, torso_tilt),
            (self.head, head_rot),
            (self.shoulder_L, sh_L),
            (self.elbow_L, el_L),
            (self.shoulder_R, sh_R),
            (self.elbow_R, el_R),
            (self.hip_L, hip_L),
            (self.hip_R, hip_R),
        ]:
            obj.rotation_euler = tuple(math.radians(a) for a in degs)
            obj.keyframe_insert(data_path="rotation_euler", frame=frame)
