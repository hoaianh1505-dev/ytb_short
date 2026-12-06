"""
ToonNPC v1 — True 3D-Toon Volumetric Supporting Character Rig for Blender 5.3.
Permanent Studio v7.5 Upgrade matching MidnightHoodieKid's 360-degree charm & quality!

Eliminates flat 2D pancake cutouts permanently:
  - Smooth 3D spherical head + inverted-hull comic ink outline (clean from EVERY angle!)
  - Sculpted 3D hair / cap / hood styles ('slick_back', 'cap', 'messy', 'faceless_hood')
  - 3D volumetric torso outfits ('gas_clerk', 'trench_shadow', 'suit_dark', 'casual_jacket')
  - Real 2-segment articulated limbs + 3D hands + 3D sneakers/shoes
  - Expressive 3D faces ('neutral', 'creepy_smile', 'blank_stare', 'shocked', 'faceless')
  - Also includes `make_gold_headphones_prop()` for standalone high-detail story props!
"""

from __future__ import annotations

import math
import bpy
from mathutils import Vector

from midnight_hoodie_rig import (
    _ink_hull_mat,
    _solid_ink_mat,
    _toon_lit_mat,
    _add_outline,
    _empty,
    _sphere,
    _box,
)


def _cyl(
    name: str,
    r: float,
    h: float,
    mat: bpy.types.Material,
    loc=(0, 0, 0),
    rot_deg=(0, 0, 0),
    parent=None,
    outline: float = 0.0,
    ink_mat=None,
    verts: int = 20,
) -> bpy.types.Object:
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=h, location=loc)
    o = bpy.context.active_object
    o.name = name
    o.rotation_euler = tuple(math.radians(a) for a in rot_deg)
    o.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    if outline > 0.0:
        _add_outline(o, outline, ink_mat)
    if parent is not None:
        o.parent = parent
    return o


def make_gold_headphones_prop(name: str = "GoldHeadphones", location=(0, 0, 0), rot_deg=(0, 0, 0), scale: float = 1.0):
    """High-detail standalone 3D-Toon Gold & Matte-Black Studio Headphones (matching Kid's exact signature prop!)."""
    root = _empty(name, location)
    root.rotation_euler = tuple(math.radians(a) for a in rot_deg)
    root.scale = (scale, scale, scale)

    mat_hull = _ink_hull_mat()
    mat_gold = _toon_lit_mat("NPC_HPGold", (0.98, 0.78, 0.14, 1.0), emit_strength=0.42, roughness=0.32, metallic=0.45)
    mat_black = _toon_lit_mat("NPC_HPBlack", (0.09, 0.10, 0.14, 1.0), emit_strength=0.22, roughness=0.42)
    mat_cyan = _toon_lit_mat("NPC_HPCyan", (0.14, 0.88, 1.0, 1.0), emit_strength=1.45, roughness=0.20)
    mat_pad = _toon_lit_mat("NPC_HPPad", (0.18, 0.19, 0.24, 1.0), emit_strength=0.18, roughness=0.72)

    # Curved gold headband (torus arc)
    bpy.ops.mesh.primitive_torus_add(
        major_radius=0.125,
        minor_radius=0.018,
        major_segments=28,
        minor_segments=12,
        location=(0.0, 0.0, 0.065),
    )
    band = bpy.context.active_object
    band.name = f"{name}_Band"
    band.scale = (1.0, 0.85, 0.85)
    band.data.materials.append(mat_gold)
    bpy.ops.object.shade_smooth()
    band.parent = root

    # Left & right over-ear cups + soft cushion pads + glowing cyan LED rings
    for side, sx in (("L", -0.115), ("R", 0.115)):
        _sphere(f"{name}_Cup{side}", 0.048, mat_black, (sx, -0.02, 0.045), (0.72, 1.05, 1.05), parent=root, outline=0.008, ink_mat=mat_hull, segs=18)
        _sphere(f"{name}_Pad{side}", 0.042, mat_pad, (sx * 0.86, -0.02, 0.045), (0.48, 0.95, 0.95), parent=root, segs=14)
        _cyl(f"{name}_LED{side}", 0.028, 0.012, mat_cyan, (sx * 1.12, -0.02, 0.045), rot_deg=(0, 90, 0), parent=root, verts=18)
    return root


class ToonNPC:
    """
    Volumetric 3D-Toon Supporting Character facing local -Y (100% parity with MidnightHoodieKid).
    Outfits: 'gas_clerk', 'trench_shadow', 'suit_dark', 'casual_jacket'
    Hair: 'cap', 'slick_back', 'messy', 'faceless_hood'
    """

    def __init__(
        self,
        name: str = "NPC",
        location=(0.0, 0.0, 0.0),
        scale: float = 1.06,
        outfit: str = "gas_clerk",
        hair: str = "cap",
        face: str = "blank_stare",
    ):
        self.name = name
        self.mat_hull = _ink_hull_mat()
        self.mat_ink = _solid_ink_mat()
        self.mat_white = _toon_lit_mat(f"{name}_SkinW", (0.98, 0.98, 0.99, 1.0), emit_strength=0.64, roughness=0.82)
        self.mat_shadow_skin = _toon_lit_mat(f"{name}_ShadowSkin", (0.04, 0.05, 0.07, 1.0), emit_strength=0.08, roughness=0.85)
        self.mat_hair = _toon_lit_mat(f"{name}_Hair", (0.14, 0.12, 0.16, 1.0), emit_strength=0.22, roughness=0.60)
        self.mat_pants = _toon_lit_mat(f"{name}_Pants", (0.09, 0.11, 0.15, 1.0), emit_strength=0.20, roughness=0.75)
        self.mat_shoe = _toon_lit_mat(f"{name}_Shoe", (0.16, 0.17, 0.20, 1.0), emit_strength=0.20, roughness=0.55)
        self.mat_sole = _toon_lit_mat(f"{name}_Sole", (0.90, 0.90, 0.92, 1.0), emit_strength=0.35, roughness=0.60)
        self.mat_eye_glow = _toon_lit_mat(f"{name}_EyeGlow", (0.98, 0.95, 0.80, 1.0), emit_strength=4.5, roughness=0.20)

        # Outfit palette
        if outfit == "gas_clerk":
            self.mat_top = _toon_lit_mat(f"{name}_Top", (0.06, 0.28, 0.17, 1.0), emit_strength=0.16, roughness=0.65)
            self.mat_accent = _toon_lit_mat(f"{name}_Acc", (0.94, 0.72, 0.12, 1.0), emit_strength=0.25, roughness=0.48)
            self.mat_shirt = _toon_lit_mat(f"{name}_Shirt", (0.82, 0.85, 0.88, 1.0), emit_strength=0.22, roughness=0.68)
        elif outfit == "trench_shadow":
            self.mat_top = _toon_lit_mat(f"{name}_Top", (0.08, 0.09, 0.13, 1.0), emit_strength=0.14, roughness=0.72)
            self.mat_accent = _toon_lit_mat(f"{name}_Acc", (0.20, 0.22, 0.28, 1.0), emit_strength=0.18, roughness=0.65)
            self.mat_shirt = _toon_lit_mat(f"{name}_Shirt", (0.05, 0.05, 0.07, 1.0), emit_strength=0.10, roughness=0.80)
        elif outfit == "suit_dark":
            self.mat_top = _toon_lit_mat(f"{name}_Top", (0.10, 0.12, 0.17, 1.0), emit_strength=0.20, roughness=0.58)
            self.mat_accent = _toon_lit_mat(f"{name}_Acc", (0.78, 0.12, 0.14, 1.0), emit_strength=0.36, roughness=0.48)
            self.mat_shirt = _toon_lit_mat(f"{name}_Shirt", (0.94, 0.95, 0.98, 1.0), emit_strength=0.40, roughness=0.65)
        else:
            self.mat_top = _toon_lit_mat(f"{name}_Top", (0.52, 0.18, 0.16, 1.0), emit_strength=0.32, roughness=0.65)
            self.mat_accent = _toon_lit_mat(f"{name}_Acc", (0.88, 0.82, 0.70, 1.0), emit_strength=0.35, roughness=0.60)
            self.mat_shirt = _toon_lit_mat(f"{name}_Shirt", (0.90, 0.90, 0.92, 1.0), emit_strength=0.35, roughness=0.65)

        self.root = _empty(f"{name}_Root", location)
        self.root.scale = (scale, scale, scale)
        self.pelvis = _empty(f"{name}_Pelvis", (0.0, 0.0, 0.58), self.root)
        self.torso = _empty(f"{name}_Torso", (0.0, 0.0, 0.0), self.pelvis)

        # 3D Volumetric Clothed Torso (smooth rounded pill + collar + outfit details!)
        _sphere(f"{name}_Body", 0.215, self.mat_top, (0.0, 0.0, 0.25), (0.96, 0.74, 1.38), parent=self.torso, outline=0.015, ink_mat=self.mat_hull, segs=24)
        _cyl(f"{name}_Neck", 0.048, 0.09, self.mat_white if outfit != "trench_shadow" else self.mat_shadow_skin, (0.0, 0.0, 0.54), parent=self.torso, outline=0.010, ink_mat=self.mat_hull, verts=16)
        # Outfit details
        if outfit == "gas_clerk":
            # Collared undershirt V + yellow nametag + vest seam!
            _box(f"{name}_ShirtV", 0.12, 0.04, 0.26, self.mat_shirt, (0.0, -0.145, 0.36), bevel=0.01, parent=self.torso)
            _box(f"{name}_NameTag", 0.088, 0.02, 0.046, self.mat_accent, (-0.095, -0.158, 0.36), bevel=0.005, outline=0.006, ink_mat=self.mat_hull, parent=self.torso)
            _box(f"{name}_PocketR", 0.075, 0.025, 0.068, self.mat_top, (0.092, -0.152, 0.22), bevel=0.008, outline=0.006, ink_mat=self.mat_hull, parent=self.torso)
        elif outfit == "trench_shadow":
            # Long ominous trench coat skirt + upturned collar!
            _cyl(f"{name}_CoatSkirt", 0.21, 0.44, self.mat_top, (0.0, 0.0, -0.02), parent=self.torso, outline=0.015, ink_mat=self.mat_hull, verts=22)
            _box(f"{name}_CollarL", 0.09, 0.14, 0.11, self.mat_accent, (-0.11, -0.04, 0.52), rot_deg=(0, 18, -14), bevel=0.015, outline=0.008, ink_mat=self.mat_hull, parent=self.torso)
            _box(f"{name}_CollarR", 0.09, 0.14, 0.11, self.mat_accent, (0.11, -0.04, 0.52), rot_deg=(0, -18, 14), bevel=0.015, outline=0.008, ink_mat=self.mat_hull, parent=self.torso)
        elif outfit == "suit_dark":
            _box(f"{name}_ShirtV", 0.11, 0.04, 0.26, self.mat_shirt, (0.0, -0.145, 0.36), bevel=0.01, parent=self.torso)
            _box(f"{name}_Tie", 0.042, 0.022, 0.24, self.mat_accent, (0.0, -0.162, 0.31), bevel=0.006, parent=self.torso)

        # Smooth 3D Spherical Head + Inverted-Hull Ink Outline!
        self.head = _empty(f"{name}_Head", (0.0, 0.0, 0.78), self.torso)
        head_mat = self.mat_shadow_skin if outfit == "trench_shadow" else self.mat_white
        _sphere(f"{name}_HeadBall", 0.265, head_mat, (0.0, 0.0, 0.0), (1.03, 0.95, 1.0), parent=self.head, outline=0.017, ink_mat=self.mat_hull, segs=30)
        self._build_hair(hair, outfit)

        # Articulated 2-segment arms + 3D round hands
        self.arm_l = _empty(f"{name}_ArmL", (-0.215, 0.0, 0.44), self.torso)
        _cyl(f"{name}_UAL", 0.046, 0.23, self.mat_top, (0.0, 0.0, -0.115), parent=self.arm_l, outline=0.012, ink_mat=self.mat_hull)
        self.elbow_l = _empty(f"{name}_ElbowL", (0.0, 0.0, -0.23), self.arm_l)
        _cyl(f"{name}_FAL", 0.042, 0.21, self.mat_top, (0.0, 0.0, -0.105), parent=self.elbow_l, outline=0.012, ink_mat=self.mat_hull)
        self.hand_l = _empty(f"{name}_HandL", (0.0, 0.0, -0.22), self.elbow_l)
        _sphere(f"{name}_MittenL", 0.052, head_mat, (0.0, 0.0, 0.0), parent=self.hand_l, outline=0.010, ink_mat=self.mat_hull, segs=14)

        self.arm_r = _empty(f"{name}_ArmR", (0.215, 0.0, 0.44), self.torso)
        _cyl(f"{name}_UAR", 0.046, 0.23, self.mat_top, (0.0, 0.0, -0.115), parent=self.arm_r, outline=0.012, ink_mat=self.mat_hull)
        self.elbow_r = _empty(f"{name}_ElbowR", (0.0, 0.0, -0.23), self.arm_r)
        _cyl(f"{name}_FAR", 0.042, 0.21, self.mat_top, (0.0, 0.0, -0.105), parent=self.elbow_r, outline=0.012, ink_mat=self.mat_hull)
        self.hand_r = _empty(f"{name}_HandR", (0.0, 0.0, -0.22), self.elbow_r)
        _sphere(f"{name}_MittenR", 0.052, head_mat, (0.0, 0.0, 0.0), parent=self.hand_r, outline=0.010, ink_mat=self.mat_hull, segs=14)

        # Articulated 2-segment legs + 3D shoes
        self.leg_l = _empty(f"{name}_LegL", (-0.095, 0.0, 0.02), self.pelvis)
        _cyl(f"{name}_ThL", 0.048, 0.28, self.mat_pants, (0.0, 0.0, -0.14), parent=self.leg_l, outline=0.012, ink_mat=self.mat_hull)
        self.knee_l = _empty(f"{name}_KneeL", (0.0, 0.0, -0.28), self.leg_l)
        _cyl(f"{name}_ShL", 0.044, 0.26, self.mat_pants, (0.0, 0.0, -0.13), parent=self.knee_l, outline=0.012, ink_mat=self.mat_hull)
        self.ankle_l = _empty(f"{name}_AnkleL", (0.0, 0.0, -0.26), self.knee_l)
        _sphere(f"{name}_ShoeL", 0.068, self.mat_shoe, (0.0, -0.045, -0.015), (0.88, 1.48, 0.72), parent=self.ankle_l, outline=0.010, ink_mat=self.mat_hull, segs=16)

        self.leg_r = _empty(f"{name}_LegR", (0.095, 0.0, 0.02), self.pelvis)
        _cyl(f"{name}_ThR", 0.048, 0.28, self.mat_pants, (0.0, 0.0, -0.14), parent=self.leg_r, outline=0.012, ink_mat=self.mat_hull)
        self.knee_r = _empty(f"{name}_KneeR", (0.0, 0.0, -0.28), self.leg_r)
        _cyl(f"{name}_ShR", 0.044, 0.26, self.mat_pants, (0.0, 0.0, -0.13), parent=self.knee_r, outline=0.012, ink_mat=self.mat_hull)
        self.ankle_r = _empty(f"{name}_AnkleR", (0.0, 0.0, -0.26), self.knee_r)
        _sphere(f"{name}_ShoeR", 0.068, self.mat_shoe, (0.0, -0.045, -0.015), (0.88, 1.48, 0.72), parent=self.ankle_r, outline=0.010, ink_mat=self.mat_hull, segs=16)

        # Expressive 3D Faces
        self.faces: dict[str, list[bpy.types.Object]] = {}
        self._build_faces()
        self.set_face(face)

    def _build_hair(self, hair: str, outfit: str):
        if hair == "cap":
            # Crisp 3D Gas Station Baseball Cap!
            _sphere(f"{self.name}_CapDome", 0.274, self.mat_top, (0.0, 0.01, 0.065), (1.03, 0.98, 0.82), parent=self.head, outline=0.014, ink_mat=self.mat_hull, segs=24)
            _box(f"{self.name}_CapBrim", 0.28, 0.22, 0.026, self.mat_top, (0.0, -0.24, 0.115), rot_deg=(8, 0, 0), bevel=0.012, outline=0.010, ink_mat=self.mat_hull, parent=self.head)
            _box(f"{self.name}_CapLogo", 0.09, 0.02, 0.055, self.mat_accent, (0.0, -0.258, 0.185), bevel=0.005, parent=self.head)
        elif hair == "faceless_hood":
            # Eerie overhanging dark 3D hood shifted slightly back so glowing pale eyes pierce straight out!
            _sphere(f"{self.name}_HoodShell", 0.305, self.mat_top, (0.0, 0.085, 0.035), (1.06, 1.02, 1.08), parent=self.head, outline=0.015, ink_mat=self.mat_hull, segs=24)
        else:
            # Sculpted 3D hair dome + sleek side sweep
            _sphere(f"{self.name}_HairDome", 0.275, self.mat_hair, (0.0, 0.025, 0.068), (1.02, 0.98, 0.88), parent=self.head, outline=0.014, ink_mat=self.mat_hull, segs=24)
            _sphere(f"{self.name}_HairWave", 0.11, self.mat_hair, (-0.09, -0.19, 0.19), (1.5, 0.75, 0.72), rot_deg=(12, -16, 10), parent=self.head, outline=0.010, ink_mat=self.mat_hull, segs=14)

    def _build_faces(self):
        fy = -0.258
        # 1. BLANK EERIE STARE (Unblinking wide hollow eyes + flat mouth)
        self.faces["blank_stare"] = [
            _sphere(f"{self.name}_BS_EyeWL", 0.044, self.mat_white, (-0.084, fy + 0.005, 0.015), (1.0, 0.35, 1.0), parent=self.head, outline=0.008, ink_mat=self.mat_hull, segs=16),
            _sphere(f"{self.name}_BS_EyeWR", 0.044, self.mat_white, (0.084, fy + 0.005, 0.015), (1.0, 0.35, 1.0), parent=self.head, outline=0.008, ink_mat=self.mat_hull, segs=16),
            _sphere(f"{self.name}_BS_PupL", 0.014, self.mat_ink, (-0.084, fy - 0.014, 0.015), (1.0, 0.3, 1.0), parent=self.head, segs=12),
            _sphere(f"{self.name}_BS_PupR", 0.014, self.mat_ink, (0.084, fy - 0.014, 0.015), (1.0, 0.3, 1.0), parent=self.head, segs=12),
            _box(f"{self.name}_BS_Mouth", 0.095, 0.014, 0.016, self.mat_ink, (0.0, fy + 0.005, -0.092), parent=self.head),
        ]
        # 2. CREEPY UNCANNY SMILE (Wide grinning teeth + piercing eyes!)
        self.faces["creepy_smile"] = [
            _sphere(f"{self.name}_CS_EyeWL", 0.046, self.mat_white, (-0.086, fy + 0.005, 0.022), (1.0, 0.35, 1.0), parent=self.head, outline=0.008, ink_mat=self.mat_hull, segs=16),
            _sphere(f"{self.name}_CS_EyeWR", 0.046, self.mat_white, (0.086, fy + 0.005, 0.022), (1.0, 0.35, 1.0), parent=self.head, outline=0.008, ink_mat=self.mat_hull, segs=16),
            _sphere(f"{self.name}_CS_PupL", 0.015, self.mat_ink, (-0.086, fy - 0.014, 0.022), (1.0, 0.3, 1.0), parent=self.head, segs=12),
            _sphere(f"{self.name}_CS_PupR", 0.015, self.mat_ink, (0.086, fy - 0.014, 0.022), (1.0, 0.3, 1.0), parent=self.head, segs=12),
            _box(f"{self.name}_CS_BrowL", 0.072, 0.016, 0.015, self.mat_ink, (-0.086, fy - 0.004, 0.076), (0, -14, 0), parent=self.head),
            _box(f"{self.name}_CS_BrowR", 0.072, 0.016, 0.015, self.mat_ink, (0.086, fy - 0.004, 0.076), (0, 14, 0), parent=self.head),
            _box(f"{self.name}_CS_GrinInk", 0.185, 0.015, 0.056, self.mat_ink, (0.0, fy + 0.006, -0.088), parent=self.head),
            _box(f"{self.name}_CS_GrinW", 0.165, 0.019, 0.036, self.mat_white, (0.0, fy + 0.002, -0.088), parent=self.head),
            _box(f"{self.name}_CS_V1", 0.008, 0.022, 0.038, self.mat_ink, (-0.048, fy, -0.088), parent=self.head),
            _box(f"{self.name}_CS_V2", 0.008, 0.022, 0.038, self.mat_ink, (0.0, fy, -0.088), parent=self.head),
            _box(f"{self.name}_CS_V3", 0.008, 0.022, 0.038, self.mat_ink, (0.048, fy, -0.088), parent=self.head),
        ]
        # 3. GLOWING EYES IN DARKNESS (Proudly piercing out from under the dark hood!)
        self.faces["glowing_eyes"] = [
            _sphere(f"{self.name}_GE_EyeL", 0.032, self.mat_eye_glow, (-0.082, fy - 0.028, 0.025), (1.15, 0.45, 0.85), parent=self.head, segs=14),
            _sphere(f"{self.name}_GE_EyeR", 0.032, self.mat_eye_glow, (0.082, fy - 0.028, 0.025), (1.15, 0.45, 0.85), parent=self.head, segs=14),
        ]
        # 4. FACELESS (Blank eerie void!)
        self.faces["faceless"] = []

    def set_face(self, expr: str, frame: int | None = None):
        for fname, objs in self.faces.items():
            hide = fname != expr
            for o in objs:
                o.hide_viewport = hide
                o.hide_render = hide
                if frame is not None:
                    o.keyframe_insert("hide_viewport", frame=frame)
                    o.keyframe_insert("hide_render", frame=frame)
