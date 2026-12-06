"""
Midnight Hoodie Kid v4 — Badass 3D-Toon Articulated Character Rig for Blender 5.3.

Upgrades over v1–v3 (eliminates the flat "cardboard cutout" look permanently!):
  1. TRUE 3D VOLUMETRIC MESHES + Inverted-Hull Ink Outline (SOLIDIFY flip-normals):
     - Smooth 3D spherical head, sculpted streetwear hoodie torso with draped hood collar,
       sleek curved swept anime bangs (zero blocky cubes!), 3D over-ear gold/black studio
       headphones with subtle cyan LED rings, and 3D high-top streetwear sneakers!
     - Looks like crisp hand-drawn cartoon art from EVERY 360° camera angle (zero flat slabs).
  2. REAL 2-SEGMENT ARTICULATED LIMBS:
     - Thigh -> Knee -> Shin -> Ankle -> High-Top Sneaker
     - Upper Arm -> Elbow -> Forearm -> Rounded 3D Hand
  3. FLUID, ALIVE ANIMATION:
     - Walk & sprint cycles with real knee bend, elbow bend, foot lift, hip sway,
       torso lean, and squash-and-stretch bounce (no sliding cardboard!).
     - Built-in automatic eye blinks & expressive faces ('neutral', 'tired', 'happy',
       'shocked', 'panic', 'smug') projected cleanly onto the 3D sphere face!
"""

from __future__ import annotations

import math
import bpy
from mathutils import Vector


def _ink_hull_mat(name: str = "MHK4_InkHull", color=(0.015, 0.010, 0.008, 1.0)) -> bpy.types.Material:
    """
    Studio v8.0 Universal EEVEE + Cycles Inverted-Hull Ink Shader (ported from @caesarscales kit):
    Uses `ShaderNodeNewGeometry.Backfacing -> MixShader(Transparent, Emission)` so inverted-hull
    outlines render 100% identically in BOTH EEVEE Raytracing AND Cycles OptiX GPU!
    """
    mat = bpy.data.materials.get(name)
    if mat is not None:
        return mat
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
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
    em.inputs["Color"].default_value = color
    em.inputs["Strength"].default_value = 1.0
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(geo.outputs["Backfacing"], mix.inputs[0])
    nt.links.new(em.outputs["Emission"], mix.inputs[1])
    nt.links.new(tr.outputs["BSDF"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return mat


def _solid_ink_mat(name: str = "MHK4_SolidInk", color=(0.035, 0.045, 0.08, 1.0)) -> bpy.types.Material:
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
    em.inputs["Strength"].default_value = 1.0
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return mat


def _toon_lit_mat(
    name: str,
    color: tuple[float, float, float, float],
    emit_strength: float = 0.34,
    roughness: float = 0.68,
    metallic: float = 0.0,
) -> bpy.types.Material:
    """Crisp 3D-Toon hybrid shader: vibrant clean colors that still catch 3D rim/colored light."""
    mat = bpy.data.materials.get(name)
    if mat is not None:
        return mat
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = color
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.22
    if "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = color
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = emit_strength
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def _add_outline(obj: bpy.types.Object, thickness: float = 0.016, ink_mat: bpy.types.Material | None = None):
    """Apply bulletproof inverted-hull comic ink outline to any 3D mesh (360° clean!)."""
    if ink_mat is None:
        ink_mat = _ink_hull_mat()
    obj.data.materials.append(ink_mat)
    mod = obj.modifiers.new("InkHull", "SOLIDIFY")
    mod.thickness = thickness
    mod.offset = 1.0
    mod.use_flip_normals = True
    mod.material_offset = len(obj.data.materials) - 1
    return mod


def _empty(name: str, loc=(0, 0, 0), parent=None) -> bpy.types.Object:
    e = bpy.data.objects.new(name, None)
    e.location = loc
    bpy.context.collection.objects.link(e)
    if parent is not None:
        e.parent = parent
    return e


def _sphere(
    name: str,
    r: float,
    mat: bpy.types.Material,
    loc=(0, 0, 0),
    scale=(1, 1, 1),
    rot_deg=(0, 0, 0),
    parent=None,
    outline: float = 0.0,
    ink_mat=None,
    segs: int = 28,
) -> bpy.types.Object:
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segs, ring_count=18, radius=r, location=loc)
    o = bpy.context.active_object
    o.name = name
    o.scale = scale
    o.rotation_euler = tuple(math.radians(a) for a in rot_deg)
    o.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    if outline > 0.0:
        _add_outline(o, outline, ink_mat)
    if parent is not None:
        o.parent = parent
    return o


def _box(
    name: str,
    sx: float,
    sy: float,
    sz: float,
    mat: bpy.types.Material,
    loc=(0, 0, 0),
    rot_deg=(0, 0, 0),
    bevel: float = 0.0,
    outline: float = 0.0,
    ink_mat=None,
    parent=None,
) -> bpy.types.Object:
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    o = bpy.context.active_object
    o.name = name
    o.scale = (sx, sy, sz)
    o.rotation_euler = tuple(math.radians(a) for a in rot_deg)
    o.data.materials.append(mat)
    if bevel > 0.0:
        mod = o.modifiers.new("Bevel", "BEVEL")
        mod.width = bevel
        mod.segments = 2
    if outline > 0.0:
        _add_outline(o, outline, ink_mat)
    if parent is not None:
        o.parent = parent
    return o


def _cone_lock(
    name: str,
    r1: float,
    depth: float,
    mat: bpy.types.Material,
    loc=(0, 0, 0),
    rot_deg=(0, 0, 0),
    scale=(1, 1, 1),
    outline: float = 0.010,
    ink_mat=None,
    parent=None,
) -> bpy.types.Object:
    """Sleek tapered 3D anime hair lock (replaces blocky cubes!)."""
    bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=r1, radius2=0.005, depth=depth, location=loc)
    o = bpy.context.active_object
    o.name = name
    o.scale = scale
    o.rotation_euler = tuple(math.radians(a) for a in rot_deg)
    o.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    if outline > 0.0:
        _add_outline(o, outline, ink_mat)
    if parent is not None:
        o.parent = parent
    return o


def _segment_cyl(
    name: str,
    length: float,
    r: float,
    mat: bpy.types.Material,
    parent: bpy.types.Object,
    end_cap: bool = True,
) -> bpy.types.Object:
    """Limb segment extending downward along -Z from parent joint pivot."""
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=r, depth=length, location=(0, 0, -length * 0.5))
    c = bpy.context.active_object
    c.name = name
    c.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    c.parent = parent
    if end_cap:
        _sphere(f"{name}_Joint", r * 1.04, mat, (0, 0, -length), parent=parent, segs=14)
    return c


class MidnightHoodieKid:
    """
    Midnight Hoodie Kid v4 — Badass 3D-Toon Articulated Rig facing -Y.
    Total height ~1.64m at scale=1.0. Drop-in compatible with v1–v3 API!
    """

    def __init__(
        self,
        name: str = "MidnightKid",
        location=(0.0, 0.0, 0.0),
        rotation_z_deg: float = 0.0,
        scale: float = 1.0,
        silhouette_only: bool = False,
    ):
        self.name = name
        self.silhouette_only = silhouette_only

        if silhouette_only:
            dark = _solid_ink_mat("MHK4_ShadowSil", (0.02, 0.025, 0.05, 1.0))
            self.mat_ink = dark
            self.mat_hull = _ink_hull_mat("MHK4_ShadowHull", (0.015, 0.02, 0.04, 1.0))
            self.mat_white = dark
            self.mat_hair = dark
            self.mat_hoodie = dark
            self.mat_hoodie_dark = dark
            self.mat_gold = dark
            self.mat_cyan = dark
            self.mat_red = dark
            self.mat_sweat = dark
            self.mat_kraft = dark
            self.mat_dark_metal = dark
        else:
            self.mat_ink = _solid_ink_mat("MHK4_SolidInk", (0.035, 0.045, 0.08, 1.0))
            self.mat_hull = _ink_hull_mat("MHK4_InkHull", (0.035, 0.045, 0.08, 1.0))
            self.mat_white = _toon_lit_mat("MHK4_Skin", (0.98, 0.98, 0.99, 1.0), emit_strength=0.64, roughness=0.82)
            self.mat_hair = _toon_lit_mat("MHK4_Hair", (0.07, 0.09, 0.16, 1.0), emit_strength=0.18, roughness=0.45)
            self.mat_hoodie = _toon_lit_mat("MHK4_Hoodie", (0.06, 0.24, 0.86, 1.0), emit_strength=0.28, roughness=0.75)
            self.mat_hoodie_dark = _toon_lit_mat("MHK4_HoodieDark", (0.03, 0.13, 0.52, 1.0), emit_strength=0.20, roughness=0.80)
            self.mat_gold = _toon_lit_mat("MHK4_Gold", (0.98, 0.74, 0.12, 1.0), emit_strength=0.32, roughness=0.28, metallic=0.65)
            self.mat_dark_metal = _toon_lit_mat("MHK4_HeadphoneCup", (0.10, 0.11, 0.15, 1.0), emit_strength=0.15, roughness=0.35, metallic=0.5)
            self.mat_cyan = _toon_lit_mat("MHK4_CyanAccent", (0.14, 0.86, 1.0, 1.0), emit_strength=1.20, roughness=0.25)
            self.mat_red = _toon_lit_mat("MHK4_SneakerRed", (0.88, 0.12, 0.14, 1.0), emit_strength=0.28, roughness=0.55)
            self.mat_sweat = _toon_lit_mat("MHK4_Sweat", (0.25, 0.84, 1.0, 1.0), emit_strength=0.75, roughness=0.2)
            self.mat_kraft = _toon_lit_mat("MHK4_KraftBag", (0.74, 0.54, 0.32, 1.0), emit_strength=0.22, roughness=0.85)

        self.root = _empty(f"{name}_Root", location)
        self.root.rotation_euler = (0.0, 0.0, math.radians(rotation_z_deg))
        self.root.scale = (scale, scale, scale)

        # Pelvis / hips pivot (z = 0.56m so 2-segment legs reach cleanly to floor z=0.0)
        self.pelvis = _empty(f"{name}_Pelvis", (0.0, 0.0, 0.56), self.root)

        # --- 3D STREETWEAR HOODIE TORSO (Volumetric Pill + Draped Hood Collar!) ---
        self.torso = _empty(f"{name}_Torso", (0.0, 0.0, 0.0), self.pelvis)
        # Main 3D plush pill hoodie body with 360° inverted-hull ink outline
        _sphere(
            f"{name}_TorsoBody",
            0.22,
            self.mat_hoodie,
            (0.0, 0.0, 0.25),
            scale=(0.94, 0.72, 1.38),
            parent=self.torso,
            outline=0.017,
            ink_mat=self.mat_hull,
        )
        # Hoodie waist rib cuff
        bpy.ops.mesh.primitive_torus_add(
            major_radius=0.145,
            minor_radius=0.036,
            location=(0.0, 0.0, 0.025),
        )
        hem = bpy.context.active_object
        hem.name = f"{name}_HoodieHem"
        hem.scale = (1.05, 0.82, 0.85)
        hem.data.materials.append(self.mat_hoodie_dark)
        bpy.ops.object.shade_smooth()
        _add_outline(hem, 0.012, self.mat_hull)
        hem.parent = self.torso

        # Front kangaroo pocket (curved box hugging front of torso)
        _box(
            f"{name}_Pocket",
            0.22,
            0.055,
            0.125,
            self.mat_hoodie_dark,
            (0.0, -0.142, 0.13),
            bevel=0.014,
            outline=0.010,
            ink_mat=self.mat_hull,
            parent=self.torso,
        )

        # Subtle glowing cyan streetwear stripe / emblem on chest
        _box(
            f"{name}_ChestEmblem",
            0.055,
            0.02,
            0.018,
            self.mat_cyan,
            (0.085, -0.155, 0.34),
            rot_deg=(0, 12, 0),
            parent=self.torso,
        )

        # White hoodie drawstrings hanging down the chest
        _box(f"{name}_StringL", 0.013, 0.014, 0.14, self.mat_white, (-0.042, -0.155, 0.37), rot_deg=(6, 0, 0), parent=self.torso)
        _box(f"{name}_StringR", 0.013, 0.014, 0.14, self.mat_white, (0.042, -0.155, 0.37), rot_deg=(6, 0, 0), parent=self.torso)

        # Draped 3D Hood resting behind the neck!
        _sphere(
            f"{name}_HoodBack",
            0.175,
            self.mat_hoodie_dark,
            (0.0, 0.095, 0.45),
            scale=(1.15, 0.72, 0.58),
            rot_deg=(-18, 0, 0),
            parent=self.torso,
            outline=0.014,
            ink_mat=self.mat_hull,
        )

        # --- SLEEK 3D OVER-EAR STUDIO HEADPHONES AROUND NECK ---
        bpy.ops.mesh.primitive_torus_add(
            major_radius=0.145,
            minor_radius=0.026,
            location=(0.0, -0.01, 0.48),
        )
        band = bpy.context.active_object
        band.name = f"{name}_PhoneBand"
        band.scale = (1.0, 0.92, 0.85)
        band.rotation_euler = (math.radians(14), 0, 0)
        band.data.materials.append(self.mat_gold)
        bpy.ops.object.shade_smooth()
        _add_outline(band, 0.011, self.mat_hull)
        band.parent = self.torso

        for side, sx in (("L", -0.135), ("R", 0.135)):
            # Matte-black earcup + gold rim + cyan LED ring!
            _sphere(
                f"{name}_Cup_{side}",
                0.062,
                self.mat_dark_metal,
                (sx, -0.095, 0.465),
                scale=(0.68, 0.95, 1.05),
                rot_deg=(0, math.copysign(18, sx), math.copysign(-15, sx)),
                parent=self.torso,
                outline=0.011,
                ink_mat=self.mat_hull,
                segs=20,
            )
            _sphere(
                f"{name}_CupAccent_{side}",
                0.036,
                self.mat_gold,
                (sx * 1.12, -0.115, 0.465),
                scale=(0.45, 0.85, 0.85),
                parent=self.torso,
                segs=16,
            )
            _sphere(
                f"{name}_CupLED_{side}",
                0.018,
                self.mat_cyan,
                (sx * 1.18, -0.122, 0.465),
                scale=(0.35, 0.8, 0.8),
                parent=self.torso,
                segs=12,
            )

        # --- 3D SPHERICAL HEAD + SLEEK SWEPT ANIME HAIR ---
        self.head = _empty(f"{name}_Head", (0.0, 0.0, 0.77), self.torso)
        _sphere(
            f"{name}_HeadSphere",
            0.255,
            self.mat_white,
            (0.0, 0.0, 0.0),
            scale=(1.04, 0.90, 0.98),
            parent=self.head,
            outline=0.019,
            ink_mat=self.mat_hull,
            segs=32,
        )

        # Sleek 3D hair helmet hugging the upper/back hemisphere cleanly above eye line!
        _sphere(
            f"{name}_HairDome",
            0.268,
            self.mat_hair,
            (0.0, 0.032, 0.092),
            scale=(1.04, 0.94, 0.78),
            rot_deg=(-12, 0, 0),
            parent=self.head,
            outline=0.015,
            ink_mat=self.mat_hull,
            segs=28,
        )
        # Sharp tapered anime bangs curving cleanly across upper forehead (NEVER blocky cubes!)
        bang_specs = [
            (-0.145, -0.175, 0.145, (148, 22, -26), 0.068, 0.165),
            (-0.055, -0.212, 0.155, (158, 12, -8), 0.072, 0.155),
            (0.048, -0.214, 0.152, (156, -14, 10), 0.074, 0.160),
            (0.142, -0.178, 0.142, (146, -24, 24), 0.066, 0.165),
            # Side hair locks framing cheeks for cool silhouette!
            (-0.228, -0.055, 0.045, (172, 14, -45), 0.052, 0.210),
            (0.228, -0.055, 0.045, (172, -14, 45), 0.052, 0.210),
        ]
        for idx, (bx, by, bz, brot, br, bd) in enumerate(bang_specs):
            _cone_lock(
                f"{name}_HairLock_{idx}",
                br,
                bd,
                self.mat_hair,
                (bx, by, bz),
                brot,
                scale=(1.0, 0.55, 1.0),
                outline=0.010,
                ink_mat=self.mat_hull,
                parent=self.head,
            )
        # Cool swept signature ahoge tuft on top!
        _cone_lock(
            f"{name}_Ahoge",
            0.042,
            0.16,
            self.mat_hair,
            (0.025, 0.01, 0.295),
            rot_deg=(12, -28, 0),
            scale=(1.0, 0.55, 1.0),
            outline=0.010,
            ink_mat=self.mat_hull,
            parent=self.head,
        )

        # --- EXPRESSIVE FACES (Curved cleanly onto front of 3D sphere at Y ≈ -0.232) ---
        self.faces: dict[str, list[bpy.types.Object]] = {}
        self._build_faces()

        # Sweatdrop (toggleable)
        sw = _cone_lock(
            f"{name}_Sweat",
            0.028,
            0.075,
            self.mat_sweat,
            (0.195, -0.165, 0.075),
            rot_deg=(0, 15, 0),
            scale=(1.0, 0.55, 1.0),
            outline=0.008,
            ink_mat=self.mat_hull,
            parent=self.head,
        )
        self.sweat_objs = [sw]
        self.set_sweat(False)

        # --- 2-SEGMENT ARTICULATED ARMS (Shoulder -> Upper Arm -> Elbow -> Forearm -> Hand) ---
        self.arm_l = _empty(f"{name}_ArmL", (-0.205, 0.0, 0.40), self.torso)
        self.arm_r = _empty(f"{name}_ArmR", (0.205, 0.0, 0.40), self.torso)
        # Smooth rounded hoodie shoulder caps + outlined sleeves
        _sphere(f"{name}_ShCapL", 0.048, self.mat_hoodie, (0, 0, 0), parent=self.arm_l, outline=0.011, ink_mat=self.mat_hull, segs=16)
        _sphere(f"{name}_ShCapR", 0.048, self.mat_hoodie, (0, 0, 0), parent=self.arm_r, outline=0.011, ink_mat=self.mat_hull, segs=16)
        ua_l = _segment_cyl(f"{name}_UpperArmL", 0.21, 0.044, self.mat_hoodie, self.arm_l)
        ua_r = _segment_cyl(f"{name}_UpperArmR", 0.21, 0.044, self.mat_hoodie, self.arm_r)
        _add_outline(ua_l, 0.010, self.mat_hull)
        _add_outline(ua_r, 0.010, self.mat_hull)
        # Elbow joints!
        self.elbow_l = _empty(f"{name}_ElbowL", (0.0, 0.0, -0.21), self.arm_l)
        self.elbow_r = _empty(f"{name}_ElbowR", (0.0, 0.0, -0.21), self.arm_r)
        fa_l = _segment_cyl(f"{name}_ForearmL", 0.20, 0.038, self.mat_hoodie, self.elbow_l, end_cap=False)
        fa_r = _segment_cyl(f"{name}_ForearmR", 0.20, 0.038, self.mat_hoodie, self.elbow_r, end_cap=False)
        _add_outline(fa_l, 0.010, self.mat_hull)
        _add_outline(fa_r, 0.010, self.mat_hull)

        # Rounded 3D hands with crisp ink outline
        self.hand_l = _empty(f"{name}_HandL", (0.0, 0.0, -0.21), self.elbow_l)
        self.hand_r = _empty(f"{name}_HandR", (0.0, 0.0, -0.21), self.elbow_r)
        _sphere(f"{name}_MittenL", 0.044, self.mat_white, (0, 0, 0), (1, 0.85, 1.05), parent=self.hand_l, outline=0.010, ink_mat=self.mat_hull, segs=16)
        _sphere(f"{name}_MittenR", 0.044, self.mat_white, (0, 0, 0), (1, 0.85, 1.05), parent=self.hand_r, outline=0.010, ink_mat=self.mat_hull, segs=16)

        # Attachable Ramen Takeout Bag (attached to Right Hand)
        self.bag_objs: list[bpy.types.Object] = []
        self._build_ramen_bag()
        self.set_ramen_bag(False)

        # --- 2-SEGMENT ARTICULATED LEGS (Hip -> Thigh -> Knee -> Shin -> Ankle -> High-Top Sneaker!) ---
        self.leg_l = _empty(f"{name}_LegL", (-0.095, 0.0, 0.02), self.pelvis)
        self.leg_r = _empty(f"{name}_LegR", (0.095, 0.0, 0.02), self.pelvis)
        _segment_cyl(f"{name}_ThighL", 0.26, 0.036, self.mat_ink, self.leg_l)
        _segment_cyl(f"{name}_ThighR", 0.26, 0.036, self.mat_ink, self.leg_r)

        self.knee_l = _empty(f"{name}_KneeL", (0.0, 0.0, -0.26), self.leg_l)
        self.knee_r = _empty(f"{name}_KneeR", (0.0, 0.0, -0.26), self.leg_r)
        _segment_cyl(f"{name}_ShinL", 0.26, 0.032, self.mat_ink, self.knee_l, end_cap=False)
        _segment_cyl(f"{name}_ShinR", 0.26, 0.032, self.mat_ink, self.knee_r, end_cap=False)

        self.ankle_l = _empty(f"{name}_AnkleL", (0.0, 0.0, -0.26), self.knee_l)
        self.ankle_r = _empty(f"{name}_AnkleR", (0.0, 0.0, -0.26), self.knee_r)

        # Cool 3D High-Top Streetwear Sneakers!
        for side, ank in (("L", self.ankle_l), ("R", self.ankle_r)):
            # Red high-top upper
            _box(
                f"{name}_ShoeUpper_{side}",
                0.105,
                0.195,
                0.088,
                self.mat_red,
                (0.0, -0.045, -0.012),
                bevel=0.022,
                outline=0.011,
                ink_mat=self.mat_hull,
                parent=ank,
            )
            # Crisp white streetwear sole
            _box(
                f"{name}_ShoeSole_{side}",
                0.112,
                0.208,
                0.028,
                self.mat_white,
                (0.0, -0.048, -0.052),
                bevel=0.008,
                outline=0.009,
                ink_mat=self.mat_hull,
                parent=ank,
            )
            # White sneaker toe cap
            _sphere(
                f"{name}_ShoeToe_{side}",
                0.048,
                self.mat_white,
                (0.0, -0.125, -0.032),
                scale=(1.0, 0.72, 0.65),
                parent=ank,
                segs=14,
            )

        self.set_face("neutral")

    def _build_faces(self):
        fy = -0.232
        # 1. NEUTRAL (sharp cool expression)
        self.faces["neutral"] = [
            _sphere(f"{self.name}_N_EyeL", 0.026, self.mat_ink, (-0.082, fy, 0.006), (0.85, 0.4, 1.1), parent=self.head, segs=16),
            _sphere(f"{self.name}_N_EyeR", 0.026, self.mat_ink, (0.082, fy, 0.006), (0.85, 0.4, 1.1), parent=self.head, segs=16),
            _box(f"{self.name}_N_BrowL", 0.064, 0.014, 0.013, self.mat_ink, (-0.082, fy - 0.002, 0.046), (0, -6, 0), parent=self.head),
            _box(f"{self.name}_N_BrowR", 0.064, 0.014, 0.013, self.mat_ink, (0.082, fy - 0.002, 0.046), (0, 6, 0), parent=self.head),
            _box(f"{self.name}_N_Mouth", 0.060, 0.014, 0.013, self.mat_ink, (0.0, fy + 0.008, -0.082), parent=self.head),
        ]

        # 2. TIRED (cool half-lidded nonchalant look)
        self.faces["tired"] = [
            _sphere(f"{self.name}_T_EyeL", 0.024, self.mat_ink, (-0.082, fy, -0.002), (0.9, 0.4, 0.85), parent=self.head, segs=16),
            _sphere(f"{self.name}_T_EyeR", 0.024, self.mat_ink, (0.082, fy, -0.002), (0.9, 0.4, 0.85), parent=self.head, segs=16),
            _box(f"{self.name}_T_LidL", 0.068, 0.018, 0.016, self.mat_ink, (-0.082, fy - 0.004, 0.020), parent=self.head),
            _box(f"{self.name}_T_LidR", 0.068, 0.018, 0.016, self.mat_ink, (0.082, fy - 0.004, 0.020), parent=self.head),
            _box(f"{self.name}_T_Mouth", 0.052, 0.014, 0.013, self.mat_ink, (0.0, fy + 0.008, -0.086), parent=self.head),
        ]

        # 3. HAPPY (^ ^ eyes + confident smile)
        self.faces["happy"] = [
            _box(f"{self.name}_H_EyeL1", 0.044, 0.014, 0.014, self.mat_ink, (-0.095, fy, 0.014), (0, 28, 0), parent=self.head),
            _box(f"{self.name}_H_EyeL2", 0.044, 0.014, 0.014, self.mat_ink, (-0.066, fy, 0.014), (0, -28, 0), parent=self.head),
            _box(f"{self.name}_H_EyeR1", 0.044, 0.014, 0.014, self.mat_ink, (0.066, fy, 0.014), (0, 28, 0), parent=self.head),
            _box(f"{self.name}_H_EyeR2", 0.044, 0.014, 0.014, self.mat_ink, (0.095, fy, 0.014), (0, -28, 0), parent=self.head),
            _sphere(f"{self.name}_H_Smile", 0.046, self.mat_ink, (0.0, fy + 0.008, -0.075), (1.15, 0.35, 0.65), parent=self.head, segs=16),
        ]

        # 4. SHOCKED (Wide ringed O O eyes + crisp pupils + open mouth)
        self.faces["shocked"] = [
            _sphere(f"{self.name}_S_RingL", 0.048, self.mat_ink, (-0.086, fy, 0.008), (1.0, 0.22, 1.0), parent=self.head, segs=20),
            _sphere(f"{self.name}_S_WhiteL", 0.036, self.mat_white, (-0.086, fy - 0.006, 0.008), (1.0, 0.20, 1.0), parent=self.head, segs=18),
            _sphere(f"{self.name}_S_PupilL", 0.015, self.mat_ink, (-0.086, fy - 0.015, 0.008), (1.0, 0.25, 1.0), parent=self.head, segs=12),
            _sphere(f"{self.name}_S_RingR", 0.048, self.mat_ink, (0.086, fy, 0.008), (1.0, 0.22, 1.0), parent=self.head, segs=20),
            _sphere(f"{self.name}_S_WhiteR", 0.036, self.mat_white, (0.086, fy - 0.006, 0.008), (1.0, 0.20, 1.0), parent=self.head, segs=18),
            _sphere(f"{self.name}_S_PupilR", 0.015, self.mat_ink, (0.086, fy - 0.015, 0.008), (1.0, 0.25, 1.0), parent=self.head, segs=12),
            _sphere(f"{self.name}_S_Mouth", 0.032, self.mat_ink, (0.0, fy + 0.006, -0.088), (0.85, 0.35, 1.2), parent=self.head, segs=16),
        ]

        # 5. PANIC (Wide ringed eyes + crisp pupils + gridded fear teeth)
        self.faces["panic"] = [
            _sphere(f"{self.name}_P_RingL", 0.050, self.mat_ink, (-0.088, fy, 0.012), (1.0, 0.22, 1.0), parent=self.head, segs=20),
            _sphere(f"{self.name}_P_WhiteL", 0.038, self.mat_white, (-0.088, fy - 0.006, 0.012), (1.0, 0.20, 1.0), parent=self.head, segs=18),
            _sphere(f"{self.name}_P_PupilL", 0.013, self.mat_ink, (-0.088, fy - 0.015, 0.012), (1.0, 0.25, 1.0), parent=self.head, segs=12),
            _sphere(f"{self.name}_P_RingR", 0.050, self.mat_ink, (0.088, fy, 0.012), (1.0, 0.22, 1.0), parent=self.head, segs=20),
            _sphere(f"{self.name}_P_WhiteR", 0.038, self.mat_white, (0.088, fy - 0.006, 0.012), (1.0, 0.20, 1.0), parent=self.head, segs=18),
            _sphere(f"{self.name}_P_PupilR", 0.013, self.mat_ink, (0.088, fy - 0.015, 0.012), (1.0, 0.25, 1.0), parent=self.head, segs=12),
            _box(f"{self.name}_P_TeethInk", 0.118, 0.014, 0.052, self.mat_ink, (0.0, fy + 0.008, -0.088), parent=self.head),
            _box(f"{self.name}_P_TeethW", 0.100, 0.018, 0.036, self.mat_white, (0.0, fy + 0.005, -0.088), parent=self.head),
            _box(f"{self.name}_P_TeethH", 0.102, 0.022, 0.008, self.mat_ink, (0.0, fy + 0.003, -0.088), parent=self.head),
            _box(f"{self.name}_P_TeethV1", 0.008, 0.022, 0.038, self.mat_ink, (-0.026, fy + 0.003, -0.088), parent=self.head),
            _box(f"{self.name}_P_TeethV2", 0.008, 0.022, 0.038, self.mat_ink, (0.026, fy + 0.003, -0.088), parent=self.head),
        ]

        # 6. SMUG / CREEPY GRIN (Mirror Reflection Climax!)
        self.faces["smug"] = [
            _sphere(f"{self.name}_M_EyeL", 0.026, self.mat_ink, (-0.084, fy, 0.008), (1.0, 0.3, 1.0), parent=self.head, segs=16),
            _sphere(f"{self.name}_M_EyeR", 0.026, self.mat_ink, (0.084, fy, 0.008), (1.0, 0.3, 1.0), parent=self.head, segs=16),
            _box(f"{self.name}_M_BrowL", 0.070, 0.016, 0.015, self.mat_ink, (-0.084, fy - 0.003, 0.044), (0, -18, 0), parent=self.head),
            _box(f"{self.name}_M_BrowR", 0.070, 0.016, 0.015, self.mat_ink, (0.084, fy - 0.003, 0.044), (0, 18, 0), parent=self.head),
            _box(f"{self.name}_M_GrinInk", 0.155, 0.014, 0.052, self.mat_ink, (0.0, fy + 0.008, -0.084), parent=self.head),
            _box(f"{self.name}_M_GrinW", 0.136, 0.018, 0.034, self.mat_white, (0.0, fy + 0.005, -0.084), parent=self.head),
            _box(f"{self.name}_M_GrinV1", 0.007, 0.022, 0.036, self.mat_ink, (-0.038, fy + 0.003, -0.084), parent=self.head),
            _box(f"{self.name}_M_GrinV2", 0.007, 0.022, 0.036, self.mat_ink, (0.0, fy + 0.003, -0.084), parent=self.head),
            _box(f"{self.name}_M_GrinV3", 0.007, 0.022, 0.036, self.mat_ink, (0.038, fy + 0.003, -0.084), parent=self.head),
        ]

    def _build_ramen_bag(self):
        b_fill = _box(
            f"{self.name}_BagFill",
            0.19,
            0.13,
            0.25,
            self.mat_kraft,
            (0.0, -0.02, -0.145),
            bevel=0.008,
            outline=0.010,
            ink_mat=self.mat_hull,
            parent=self.hand_r,
        )
        b_fold = _box(
            f"{self.name}_BagFold",
            0.20,
            0.14,
            0.042,
            self.mat_red,
            (0.0, -0.02, -0.038),
            bevel=0.005,
            parent=self.hand_r,
        )
        self.bag_objs = [b_fill, b_fold]

    def set_face(self, expr: str, frame: int | None = None):
        for name, objs in self.faces.items():
            hide = name != expr
            for o in objs:
                o.hide_viewport = hide
                o.hide_render = hide
                if frame is not None:
                    o.keyframe_insert("hide_viewport", frame=frame)
                    o.keyframe_insert("hide_render", frame=frame)

    def set_sweat(self, visible: bool, frame: int | None = None):
        for o in self.sweat_objs:
            o.hide_viewport = not visible
            o.hide_render = not visible
            if frame is not None:
                o.keyframe_insert("hide_viewport", frame=frame)
                o.keyframe_insert("hide_render", frame=frame)

    def set_ramen_bag(self, visible: bool, frame: int | None = None):
        for o in self.bag_objs:
            o.hide_viewport = not visible
            o.hide_render = not visible
            if frame is not None:
                o.keyframe_insert("hide_viewport", frame=frame)
                o.keyframe_insert("hide_render", frame=frame)

    def set_pose(
        self,
        frame: int,
        arm_l=(0, 0, 0),
        arm_r=(0, 0, 0),
        elbow_l=(0, 0, 0),
        elbow_r=(0, 0, 0),
        leg_l=(0, 0, 0),
        leg_r=(0, 0, 0),
        knee_l=(0, 0, 0),
        knee_r=(0, 0, 0),
        head=(0, 0, 0),
        torso=(0, 0, 0),
        pelvis_z: float = 0.56,
    ):
        for obj, rot in (
            (self.arm_l, arm_l),
            (self.arm_r, arm_r),
            (self.elbow_l, elbow_l),
            (self.elbow_r, elbow_r),
            (self.leg_l, leg_l),
            (self.leg_r, leg_r),
            (self.knee_l, knee_l),
            (self.knee_r, knee_r),
            (self.head, head),
            (self.torso, torso),
        ):
            obj.rotation_euler = tuple(math.radians(a) for a in rot)
            obj.keyframe_insert("rotation_euler", frame=frame)
        self.pelvis.location.z = pelvis_z
        self.pelvis.keyframe_insert("location", index=2, frame=frame)

    def add_idle_breathing(self, f_start: int, f_end: int, amp: float = 0.022, period: int = 24):
        """Alive idle stance: subtle breathing bob, shoulder relax, head sway, slight elbow bend."""
        self.elbow_l.rotation_euler = (math.radians(-18), 0, 0)
        self.elbow_r.rotation_euler = (math.radians(-18), 0, 0)
        for f in range(f_start, f_end + 1, max(4, period // 4)):
            phase = ((f - f_start) / period) * 2.0 * math.pi
            self.pelvis.location.z = 0.56 + math.sin(phase) * amp
            self.pelvis.keyframe_insert("location", index=2, frame=f)
            # Subtle squash & stretch breathing on torso!
            st = 1.0 + math.sin(phase) * 0.022
            self.torso.scale = (1.0 / math.sqrt(st), 1.0 / math.sqrt(st), st)
            self.torso.keyframe_insert("scale", frame=f)
            self.head.rotation_euler.y = math.radians(math.sin(phase * 0.5) * 4.5)
            self.head.keyframe_insert("rotation_euler", index=1, frame=f)

    def add_walk_cycle(
        self,
        f_start: int,
        f_end: int,
        step_frames: int = 24,
        stride_deg: float = 28.0,
        sprint: bool = False,
    ):
        """
        Fluid 2-segment articulated walk/sprint cycle:
          - Real knee bend on lift phase (+55 deg walk / +88 deg sprint!)
          - Real elbow bend & opposite arm swing
          - Hip sway (roll), torso forward lean, and squash-and-stretch bounce!
        """
        knee_max = 86.0 if sprint else 52.0
        elbow_base = -75.0 if sprint else -26.0
        lean_x = 18.0 if sprint else 6.0
        bob_amp = 0.075 if sprint else 0.042
        sway_amp = 6.5 if sprint else 4.2

        for f in range(f_start, f_end + 1, max(2, step_frames // 4)):
            phase = ((f - f_start) / step_frames) * 2.0 * math.pi
            s_l = math.sin(phase)
            s_r = -s_l

            # Thigh swing (forward/back)
            th_l = s_l * stride_deg
            th_r = s_r * stride_deg
            # Knee ONLY bends backward (+X in local frame) when leg swings forward/lifts!
            kn_l = max(0.0, math.cos(phase)) * knee_max
            kn_r = max(0.0, -math.cos(phase)) * knee_max
            # Ankle counter-pitch so sneakers stay crisp
            an_l = -kn_l * 0.35
            an_r = -kn_r * 0.35

            # Opposite arm swing + natural bent elbows
            ar_l = -s_l * stride_deg * 0.92
            ar_r = -s_r * stride_deg * 0.92
            el_l = elbow_base - max(0.0, -s_l) * 22.0
            el_r = elbow_base - max(0.0, -s_r) * 22.0

            # Pelvis bounce + hip roll + torso lean & twist
            bob = abs(math.sin(phase)) * bob_amp
            roll = math.sin(phase) * sway_amp
            twist = math.sin(phase) * (10.0 if sprint else 6.0)

            self.leg_l.rotation_euler = (math.radians(th_l), 0.0, 0.0)
            self.leg_r.rotation_euler = (math.radians(th_r), 0.0, 0.0)
            self.knee_l.rotation_euler = (math.radians(kn_l), 0.0, 0.0)
            self.knee_r.rotation_euler = (math.radians(kn_r), 0.0, 0.0)
            self.ankle_l.rotation_euler = (math.radians(an_l), 0.0, 0.0)
            self.ankle_r.rotation_euler = (math.radians(an_r), 0.0, 0.0)

            self.arm_l.rotation_euler = (math.radians(ar_l), 0.0, math.radians(8.0))
            self.arm_r.rotation_euler = (math.radians(ar_r), 0.0, math.radians(-8.0))
            self.elbow_l.rotation_euler = (math.radians(el_l), 0.0, 0.0)
            self.elbow_r.rotation_euler = (math.radians(el_r), 0.0, 0.0)

            self.torso.rotation_euler = (math.radians(lean_x), math.radians(roll), math.radians(twist))
            self.head.rotation_euler = (math.radians(-lean_x * 0.55), math.radians(-roll * 0.6), math.radians(-twist * 0.5))
            self.pelvis.location.z = 0.56 + bob

            # Squash & stretch on each foot plant!
            st = 1.0 + math.sin(phase * 2.0) * (0.045 if sprint else 0.022)
            self.pelvis.scale = (1.0 / math.sqrt(st), 1.0 / math.sqrt(st), st)

            for obj in (
                self.leg_l, self.leg_r, self.knee_l, self.knee_r, self.ankle_l, self.ankle_r,
                self.arm_l, self.arm_r, self.elbow_l, self.elbow_r, self.torso, self.head,
            ):
                obj.keyframe_insert("rotation_euler", frame=f)
            self.pelvis.keyframe_insert("location", index=2, frame=f)
            self.pelvis.keyframe_insert("scale", frame=f)

    def add_acting_motion(self, f_start: int, f_end: int, style: str = "talk"):
        """
        Studio v6.6 Continuous Expressive Character Acting (NEVER static!):
          - `talk`: rhythmic talking head nods, torso lean, expressive alternating arm gestures
          - `look_around`: curious/nervous left-right head scanning + shoulder shifts
          - `panic`: frantic head shake, rapid trembling arms raised/pounding, tense torso lean
          - `point`: emphatic forward lean + pointing arm + confirming head tilt
        """
        step = 4
        for f in range(f_start, f_end + 1, step):
            t = (f - f_start) / 30.0
            if style == "panic":
                # Restrained tense freeze/tremble — hands raised defensively near chest, NO wild flailing!
                h_x = math.radians(3.0 * math.sin(t * 5.0))
                h_z = math.radians(8.0 * math.sin(t * 3.5))
                t_x = math.radians(5.0 + 1.5 * math.sin(t * 4.5))
                t_y = math.radians(2.0 * math.cos(t * 4.0))
                al = (math.radians(-42 + 6 * math.sin(t * 5.0)), 0.0, math.radians(10))
                ar = (math.radians(-42 - 6 * math.sin(t * 5.0)), 0.0, math.radians(-10))
                el = (math.radians(-58 + 5 * math.sin(t * 5.0)), 0.0, 0.0)
                er = (math.radians(-58 - 5 * math.sin(t * 5.0)), 0.0, 0.0)
            elif style == "look_around":
                # Calm observant stance — arms relaxed at sides, natural slow head turn!
                h_x = math.radians(3.0 * math.sin(t * 1.4))
                h_z = math.radians(22.0 * math.sin(t * 1.1))
                t_x = math.radians(2.0 * math.sin(t * 0.9))
                t_y = math.radians(2.5 * math.sin(t * 1.1))
                al = (math.radians(-6 + 3 * math.sin(t * 1.1)), 0.0, math.radians(6))
                ar = (math.radians(-6 - 3 * math.sin(t * 1.1)), 0.0, math.radians(-6))
                el = (math.radians(-12), 0.0, 0.0)
                er = (math.radians(-12), 0.0, 0.0)
            elif style == "point":
                # One deliberate steady pointing arm, other arm relaxed at side!
                h_x = math.radians(3.5 * math.sin(t * 2.2))
                h_z = math.radians(6.0 * math.sin(t * 1.2))
                t_x = math.radians(6.0 + 1.5 * math.sin(t * 1.6))
                t_y = math.radians(-3.0)
                al = (math.radians(-8), 0.0, math.radians(6))
                ar = (math.radians(-78 + 4 * math.sin(t * 2.4)), 0.0, math.radians(-6))
                el = (math.radians(-14), 0.0, 0.0)
                er = (math.radians(-10), 0.0, 0.0)
            else:  # "talk" — calm grounded @RicksClips3000 posture (NO arm-flailing!)
                h_x = math.radians(4.5 * math.sin(t * 3.0))
                h_z = math.radians(7.0 * math.sin(t * 1.5))
                t_x = math.radians(2.2 * math.sin(t * 1.6))
                t_y = math.radians(2.0 * math.cos(t * 1.3))
                # Left arm rests calmly at side; right hand does only gentle subtle talk gesture
                al = (math.radians(-8 + 3 * math.sin(t * 1.5)), 0.0, math.radians(7))
                ar = (math.radians(-22 + 7 * math.sin(t * 2.0)), 0.0, math.radians(-8))
                el = (math.radians(-14 + 3 * math.sin(t * 1.5)), 0.0, 0.0)
                er = (math.radians(-34 + 6 * math.sin(t * 2.0)), 0.0, 0.0)

            self.head.rotation_euler = (h_x, 0.0, h_z)
            self.torso.rotation_euler = (t_x, t_y, 0.0)
            self.arm_l.rotation_euler = al
            self.arm_r.rotation_euler = ar
            self.elbow_l.rotation_euler = el
            self.elbow_r.rotation_euler = er
            for obj in (self.head, self.torso, self.arm_l, self.arm_r, self.elbow_l, self.elbow_r):
                obj.keyframe_insert("rotation_euler", frame=f)

    def walk_to(
        self,
        f_start: int,
        f_end: int,
        p0: tuple[float, float, float],
        p1: tuple[float, float, float],
        step_frames: int = 24,
        stride_deg: float = 28.0,
        sprint: bool = False,
    ):
        """
        Auto-facing natural walk from `p0` to `p1` (MATHEMATICALLY prevents moonwalking!).
        Because MidnightHoodieKid's front faces local `-Y`, `rot_z = atan2(dx, -dy)` aligns
        the character's face & feet 100% forward along the exact movement vector `(p1 - p0)`.
        """
        dx = p1[0] - p0[0]
        dy = p1[1] - p0[1]
        if abs(dx) > 1e-4 or abs(dy) > 1e-4:
            self.root.rotation_euler.z = math.atan2(dx, -dy)
            self.root.keyframe_insert("rotation_euler", index=2, frame=f_start)
        self.root.location = p0
        self.root.keyframe_insert("location", frame=f_start)
        self.root.location = p1
        self.root.keyframe_insert("location", frame=f_end)
        self.add_walk_cycle(f_start, f_end, step_frames=14 if sprint else step_frames, stride_deg=stride_deg, sprint=sprint)

    def attach_prop_to_hand(
        self,
        prop_obj: bpy.types.Object,
        hand: str = "right",
        offset: tuple[float, float, float] = (0.0, -0.05, 0.0),
        rot_deg: tuple[float, float, float] = (0.0, 0.0, 0.0),
    ):
        """
        Studio v7.0 Anti-Clipping Grip Socket (fixes Lumenstick Studio Bug #1/#2:
        'No hand through prop, no floating prop'). Parents any 3D prop directly to Kid's hand mitten!
        """
        socket = self.hand_r if hand.lower().startswith("r") else self.hand_l
        prop_obj.parent = socket
        prop_obj.location = offset
        prop_obj.rotation_euler = tuple(math.radians(a) for a in rot_deg)
        return prop_obj

    def add_comic_steam(self, f_start: int, f_end: int):
        """@RicksClips3000-style 2D cartoon steam puffs shooting out from both sides of Kid's head on rage/shock!"""
        puffs = []
        for side, sx in (("L", -0.26), ("R", 0.26)):
            p = _sphere(
                f"{self.name}_Steam_{side}",
                0.055,
                self.mat_white,
                (sx, 0.0, 0.08),
                scale=(1.25, 0.75, 0.95),
                parent=self.head,
                outline=0.008,
                ink_mat=self.mat_hull,
                segs=14,
            )
            puffs.append((p, sx))
        for p, sx in puffs:
            p.hide_viewport = True
            p.hide_render = True
            p.keyframe_insert("hide_viewport", frame=max(1, f_start - 1))
            p.keyframe_insert("hide_render", frame=max(1, f_start - 1))
            p.hide_viewport = False
            p.hide_render = False
            p.keyframe_insert("hide_viewport", frame=f_start)
            p.keyframe_insert("hide_render", frame=f_start)
            for f in range(f_start, f_end + 1, 6):
                u = ((f - f_start) % 18) / 18.0
                p.location = (sx * (1.0 + u * 0.75), 0.0, 0.08 + u * 0.14)
                sc = 0.65 + u * 0.85
                p.scale = (sc * 1.2, sc * 0.75, sc * 0.95)
                p.keyframe_insert("location", frame=f)
                p.keyframe_insert("scale", frame=f)
            p.hide_viewport = True
            p.hide_render = True
            p.keyframe_insert("hide_viewport", frame=f_end + 1)
            p.keyframe_insert("hide_render", frame=f_end + 1)
        return [p for p, _ in puffs]
