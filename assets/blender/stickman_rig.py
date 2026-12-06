"""
Reusable 2D-in-3D Stickman Rig v2 for Blender 5.x (EEVEE).

Features:
- Pure-white circular 2D head with bold black outline (flat-shaded emission so it stays crisp 2D in moody 3D lighting)
- Swappable 2D facial expressions: 'neutral', 'smug', 'shocked', 'panic', 'laugh', 'angry', 'dizzy'
- Optional animated cyan anime sweatdrop
- Historical & modern costumes/hats: 'viet_general', 'nam_han_helmet', 'conical', 'hardhat'
- Hand props: 'sword', 'flag', 'paddle', 'hammer'
- Articulated thin black stick limbs casting real 3D shadows on the 3D world
"""

from __future__ import annotations

import math
import bpy
from mathutils import Vector


def _get_or_create_emission_mat(name: str, color: tuple[float, float, float, float], strength: float = 1.0) -> bpy.types.Material:
    mat = bpy.data.materials.get(name)
    if mat is not None:
        return mat
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    emit = nt.nodes.new("ShaderNodeEmission")
    emit.inputs["Color"].default_value = color
    emit.inputs["Strength"].default_value = strength
    nt.links.new(emit.outputs["Emission"], out.inputs["Surface"])
    return mat


def _get_or_create_pbr_mat(
    name: str,
    color: tuple[float, float, float, float],
    metallic: float = 0.0,
    roughness: float = 0.35,
    emission_strength: float = 0.0,
) -> bpy.types.Material:
    mat = bpy.data.materials.get(name)
    if mat is not None:
        return mat
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = color
        bsdf.inputs["Metallic"].default_value = metallic
        bsdf.inputs["Roughness"].default_value = roughness
        if emission_strength > 0 and "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = color
            bsdf.inputs["Emission Strength"].default_value = emission_strength
    return mat


def _make_capsule(name: str, length: float, radius: float, mat: bpy.types.Material, parent: bpy.types.Object, direction: Vector = Vector((0, 0, -1))) -> bpy.types.Object:
    d = direction.normalized()
    mid = d * (length * 0.5)

    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=radius, depth=length, location=(0, 0, 0))
    cyl = bpy.context.active_object
    cyl.name = name
    cyl.data.materials.append(mat)
    bpy.ops.object.shade_smooth()

    rot_quat = Vector((0, 0, 1)).rotation_difference(d)
    cyl.rotation_mode = "QUATERNION"
    cyl.rotation_quaternion = rot_quat
    cyl.location = mid
    cyl.parent = parent

    for suffix, pos in (("_cap", d * length), ("_base", Vector((0, 0, 0)))):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=radius * 1.05, location=pos)
        cap = bpy.context.active_object
        cap.name = f"{name}{suffix}"
        cap.data.materials.append(mat)
        bpy.ops.object.shade_smooth()
        cap.parent = parent

    return cyl


def _make_empty(name: str, location=(0, 0, 0), parent=None) -> bpy.types.Object:
    emp = bpy.data.objects.new(name, None)
    emp.empty_display_type = "PLAIN_AXES"
    emp.empty_display_size = 0.08
    emp.location = location
    bpy.context.collection.objects.link(emp)
    if parent is not None:
        emp.parent = parent
    return emp


def _make_2d_disc(name: str, radius: float, depth: float, mat: bpy.types.Material, location=(0, 0, 0), parent=None, scale=(1, 1, 1)) -> bpy.types.Object:
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=radius, depth=depth, location=location)
    obj = bpy.context.active_object
    obj.name = name
    obj.rotation_euler = (math.radians(90), 0, 0)
    obj.scale = scale
    obj.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    if parent is not None:
        obj.parent = parent
    return obj


def _make_2d_bar(name: str, width: float, height: float, depth: float, mat: bpy.types.Material, location=(0, 0, 0), rot_y_deg: float = 0.0, parent=None) -> bpy.types.Object:
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=location)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (width, depth, height)
    obj.rotation_euler = (0, math.radians(rot_y_deg), 0)
    obj.data.materials.append(mat)
    if parent is not None:
        obj.parent = parent
    return obj


class StickmanRig:
    """
    Hierarchical 2D-in-3D Stickman rig facing -Y by default.
    Total height ~1.72m (feet at Z=0).
    Rotation convention:
      +Y rotation swings -Z limb toward -X (character's left);
      -Y rotation swings -Z limb toward +X (character's right).
    """

    def __init__(
        self,
        name: str = "Stickman",
        location=(0.0, 0.0, 0.0),
        scale: float = 1.0,
        hat: str | None = None,
        right_prop: str | None = None,
        left_prop: str | None = None,
    ):
        self.name = name
        self.mat_black = _get_or_create_emission_mat("Stickman_Black", (0.008, 0.008, 0.012, 1.0), strength=1.0)
        self.mat_white = _get_or_create_emission_mat("Stickman_White", (0.98, 0.98, 0.99, 1.0), strength=1.05)
        self.mat_sweat = _get_or_create_pbr_mat("Stickman_Sweat", (0.15, 0.78, 1.0, 1.0), roughness=0.08, emission_strength=0.6)

        self.root = _make_empty(f"{name}_Root", location=location)
        self.root.scale = (scale, scale, scale)

        self.pelvis = _make_empty(f"{name}_Pelvis", location=(0, 0, 0.72), parent=self.root)
        self.torso = _make_empty(f"{name}_Torso", location=(0, 0, 0), parent=self.pelvis)

        limb_r = 0.026
        _make_capsule(f"{name}_Spine", 0.50, limb_r * 1.15, self.mat_black, self.torso, Vector((0, 0, 1)))

        self.neck = _make_empty(f"{name}_Neck", location=(0, 0, 0.50), parent=self.torso)
        self.head = _make_empty(f"{name}_Head", location=(0, 0, 0.25), parent=self.neck)

        # Pure white circular head + crisp black outline ring
        _make_2d_disc(f"{name}_HeadOutline", 0.262, 0.045, self.mat_black, location=(0, 0.004, 0), parent=self.head)
        _make_2d_disc(f"{name}_HeadWhiteFront", 0.23, 0.052, self.mat_white, location=(0, -0.002, 0), parent=self.head)

        # Expressions
        self.expressions: dict[str, list[bpy.types.Object]] = {}
        self._build_expressions()

        # Sweatdrop (hidden by default)
        self.sweat_pivot = _make_empty(f"{name}_SweatPivot", location=(0.24, -0.035, 0.14), parent=self.head)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=12, radius=0.038, location=(0, 0, 0))
        sweat = bpy.context.active_object
        sweat.name = f"{name}_Sweatdrop"
        sweat.scale = (0.75, 0.55, 1.45)
        sweat.data.materials.append(self.mat_sweat)
        bpy.ops.object.shade_smooth()
        sweat.parent = self.sweat_pivot
        self.sweat_obj = sweat
        self.set_sweat(False, frame=1)

        # Shoulders & Arms
        self.shoulder_L = _make_empty(f"{name}_Shoulder_L", location=(-0.03, 0, 0.44), parent=self.torso)
        _make_capsule(f"{name}_UpperArm_L", 0.27, limb_r, self.mat_black, self.shoulder_L, Vector((0, 0, -1)))
        self.elbow_L = _make_empty(f"{name}_Elbow_L", location=(0, 0, -0.27), parent=self.shoulder_L)
        _make_capsule(f"{name}_ForeArm_L", 0.26, limb_r, self.mat_black, self.elbow_L, Vector((0, 0, -1)))
        self.hand_L = _make_empty(f"{name}_Hand_L", location=(0, 0, -0.26), parent=self.elbow_L)

        self.shoulder_R = _make_empty(f"{name}_Shoulder_R", location=(0.03, 0, 0.44), parent=self.torso)
        _make_capsule(f"{name}_UpperArm_R", 0.27, limb_r, self.mat_black, self.shoulder_R, Vector((0, 0, -1)))
        self.elbow_R = _make_empty(f"{name}_Elbow_R", location=(0, 0, -0.27), parent=self.shoulder_R)
        _make_capsule(f"{name}_ForeArm_R", 0.26, limb_r, self.mat_black, self.elbow_R, Vector((0, 0, -1)))
        self.hand_R = _make_empty(f"{name}_Hand_R", location=(0, 0, -0.26), parent=self.elbow_R)

        # Legs
        self.hip_L = _make_empty(f"{name}_Hip_L", location=(-0.05, 0, 0), parent=self.pelvis)
        _make_capsule(f"{name}_Thigh_L", 0.36, limb_r * 1.05, self.mat_black, self.hip_L, Vector((0, 0, -1)))
        self.knee_L = _make_empty(f"{name}_Knee_L", location=(0, 0, -0.36), parent=self.hip_L)
        _make_capsule(f"{name}_Shin_L", 0.36, limb_r * 1.05, self.mat_black, self.knee_L, Vector((0, 0, -1)))

        self.hip_R = _make_empty(f"{name}_Hip_R", location=(0.05, 0, 0), parent=self.pelvis)
        _make_capsule(f"{name}_Thigh_R", 0.36, limb_r * 1.05, self.mat_black, self.hip_R, Vector((0, 0, -1)))
        self.knee_R = _make_empty(f"{name}_Knee_R", location=(0, 0, -0.36), parent=self.hip_R)
        _make_capsule(f"{name}_Shin_R", 0.36, limb_r * 1.05, self.mat_black, self.knee_R, Vector((0, 0, -1)))

        # Optional hat/costume & props
        if hat:
            self._attach_hat(hat)
        if right_prop:
            self._attach_prop(right_prop, self.hand_R)
        if left_prop:
            self._attach_prop(left_prop, self.hand_L)

        # Natural A-stance
        self.hip_L.rotation_euler = (0, math.radians(10), 0)
        self.hip_R.rotation_euler = (0, math.radians(-10), 0)
        self.set_expression("neutral", frame=1)

    def _attach_hat(self, hat: str):
        mat_red = _get_or_create_pbr_mat("Costume_Red", (0.78, 0.06, 0.05, 1.0), metallic=0.15, roughness=0.35)
        mat_gold = _get_or_create_pbr_mat("Costume_Gold", (0.95, 0.72, 0.12, 1.0), metallic=0.88, roughness=0.22)
        mat_iron = _get_or_create_pbr_mat("Costume_Iron", (0.18, 0.20, 0.24, 1.0), metallic=0.88, roughness=0.30)
        mat_straw = _get_or_create_pbr_mat("Costume_Straw", (0.78, 0.64, 0.32, 1.0), roughness=0.72)

        if hat == "viet_general":
            # Lacquered red & gold ancient Vietnamese general helmet (raised to keep eyes 100% visible!)
            bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, radius=0.23, location=(0, 0.0, 0.24))
            dome = bpy.context.active_object
            dome.scale = (1.06, 0.55, 0.58)
            dome.data.materials.append(mat_red)
            bpy.ops.object.shade_smooth()
            dome.parent = self.head

            bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=0.255, depth=0.048, location=(0, 0.0, 0.21))
            rim = bpy.context.active_object
            rim.scale = (1.0, 0.58, 1.0)
            rim.data.materials.append(mat_gold)
            bpy.ops.object.shade_smooth()
            rim.parent = self.head

            # Golden crest & red plume on top
            bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=0.052, radius2=0.01, depth=0.14, location=(0, 0.0, 0.42))
            crest = bpy.context.active_object
            crest.data.materials.append(mat_gold)
            crest.parent = self.head

            bpy.ops.mesh.primitive_uv_sphere_add(segments=14, ring_count=10, radius=0.06, location=(0, 0.04, 0.51))
            plume = bpy.context.active_object
            plume.scale = (0.75, 1.35, 1.25)
            plume.data.materials.append(mat_red)
            bpy.ops.object.shade_smooth()
            plume.parent = self.head

            # Crimson general cape behind torso
            bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0.07, 0.22))
            cape = bpy.context.active_object
            cape.scale = (0.36, 0.03, 0.52)
            cape.rotation_euler = (math.radians(-10), 0, 0)
            cape.data.materials.append(mat_red)
            cape.parent = self.torso

        elif hat == "nam_han_helmet":
            # Dark iron admiral helmet raised cleanly above eyes
            bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, radius=0.23, location=(0, 0.0, 0.24))
            dome = bpy.context.active_object
            dome.scale = (1.08, 0.58, 0.62)
            dome.data.materials.append(mat_iron)
            bpy.ops.object.shade_smooth()
            dome.parent = self.head

            bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=0.265, depth=0.045, location=(0, 0.0, 0.20))
            rim = bpy.context.active_object
            rim.scale = (1.0, 0.62, 1.0)
            rim.data.materials.append(mat_gold)
            rim.parent = self.head

            bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=0.04, radius2=0.005, depth=0.22, location=(0, 0.0, 0.46))
            spike = bpy.context.active_object
            spike.data.materials.append(mat_iron)
            spike.parent = self.head

            # Dark iron chest plate accent
            bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, -0.02, 0.30))
            plate = bpy.context.active_object
            plate.scale = (0.24, 0.06, 0.28)
            plate.data.materials.append(mat_iron)
            plate.parent = self.torso

        elif hat == "conical":
            # Traditional Vietnamese Nón Lá conical hat
            bpy.ops.mesh.primitive_cone_add(vertices=32, radius1=0.38, radius2=0.015, depth=0.22, location=(0, 0.0, 0.26))
            cone = bpy.context.active_object
            cone.data.materials.append(mat_straw)
            bpy.ops.object.shade_smooth()
            cone.parent = self.head

    def _attach_prop(self, prop: str, hand_empty: bpy.types.Object):
        mat_wood = _get_or_create_pbr_mat("Prop_Wood", (0.32, 0.18, 0.08, 1.0), roughness=0.65)
        mat_steel = _get_or_create_pbr_mat("Prop_Steel", (0.72, 0.76, 0.82, 1.0), metallic=0.92, roughness=0.18)
        mat_gold = _get_or_create_pbr_mat("Costume_Gold", (0.95, 0.72, 0.12, 1.0), metallic=0.88, roughness=0.22)
        mat_red = _get_or_create_pbr_mat("Costume_Red", (0.85, 0.05, 0.04, 1.0), roughness=0.38)

        if prop == "sword":
            bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.02, depth=0.18, location=(0, -0.06, 0))
            hilt = bpy.context.active_object
            hilt.rotation_euler = (math.radians(90), 0, 0)
            hilt.data.materials.append(mat_gold)
            hilt.parent = hand_empty

            bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, -0.14, 0))
            guard = bpy.context.active_object
            guard.scale = (0.18, 0.03, 0.04)
            guard.data.materials.append(mat_gold)
            guard.parent = hand_empty

            bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, -0.52, 0))
            blade = bpy.context.active_object
            blade.scale = (0.06, 0.74, 0.016)
            blade.data.materials.append(mat_steel)
            blade.parent = hand_empty

        elif prop == "flag":
            bpy.ops.mesh.primitive_cylinder_add(vertices=14, radius=0.022, depth=1.65, location=(0, 0, 0.52))
            pole = bpy.context.active_object
            pole.data.materials.append(mat_wood)
            pole.parent = hand_empty

            bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.34, 0, 1.08))
            cloth = bpy.context.active_object
            cloth.scale = (0.68, 0.025, 0.44)
            cloth.data.materials.append(mat_red)
            cloth.parent = hand_empty

            bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.34, -0.016, 1.08))
            emblem = bpy.context.active_object
            emblem.scale = (0.22, 0.015, 0.22)
            emblem.rotation_euler = (0, math.radians(45), 0)
            emblem.data.materials.append(mat_gold)
            emblem.parent = hand_empty

        elif prop == "paddle":
            bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.018, depth=1.25, location=(0, -0.25, -0.15))
            shaft = bpy.context.active_object
            shaft.rotation_euler = (math.radians(55), 0, 0)
            shaft.data.materials.append(mat_wood)
            shaft.parent = hand_empty

            bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, -0.68, -0.45))
            blade = bpy.context.active_object
            blade.scale = (0.14, 0.36, 0.022)
            blade.rotation_euler = (math.radians(55), 0, 0)
            blade.data.materials.append(mat_wood)
            blade.parent = hand_empty

        elif prop == "hammer":
            bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.022, depth=0.68, location=(0, -0.28, 0))
            handle = bpy.context.active_object
            handle.rotation_euler = (math.radians(90), 0, 0)
            handle.data.materials.append(mat_wood)
            handle.parent = hand_empty

            bpy.ops.mesh.primitive_cylinder_add(vertices=18, radius=0.11, depth=0.30, location=(0, -0.58, 0))
            head = bpy.context.active_object
            head.data.materials.append(mat_wood)
            head.parent = hand_empty

    def _build_expressions(self):
        y_face = -0.032

        # 1. NEUTRAL
        self.expressions["neutral"] = [
            _make_2d_disc(f"{self.name}_EyeL_neutral", 0.024, 0.01, self.mat_black, (-0.072, y_face, 0.03), self.head, (0.85, 1.0, 1.35)),
            _make_2d_disc(f"{self.name}_EyeR_neutral", 0.024, 0.01, self.mat_black, (0.072, y_face, 0.03), self.head, (0.85, 1.0, 1.35)),
            _make_2d_bar(f"{self.name}_Mouth_neutral", 0.09, 0.016, 0.01, self.mat_black, (0.0, y_face, -0.075), 0.0, self.head),
        ]

        # 2. SMUG
        self.expressions["smug"] = [
            _make_2d_disc(f"{self.name}_EyeL_smug", 0.024, 0.01, self.mat_black, (-0.072, y_face, 0.02), self.head, (0.95, 1.0, 1.2)),
            _make_2d_disc(f"{self.name}_EyeR_smug", 0.024, 0.01, self.mat_black, (0.072, y_face, 0.02), self.head, (0.95, 1.0, 1.2)),
            _make_2d_bar(f"{self.name}_BrowL_smug", 0.085, 0.016, 0.01, self.mat_black, (-0.075, y_face, 0.085), -14.0, self.head),
            _make_2d_bar(f"{self.name}_BrowR_smug", 0.085, 0.016, 0.01, self.mat_black, (0.075, y_face, 0.095), 22.0, self.head),
            _make_2d_bar(f"{self.name}_Mouth_smug", 0.105, 0.018, 0.01, self.mat_black, (0.015, y_face, -0.075), 14.0, self.head),
        ]

        # 3. LAUGH (squinting happy eyes + big open laughing mouth)
        self.expressions["laugh"] = [
            _make_2d_bar(f"{self.name}_EyeL1_lgh", 0.06, 0.016, 0.01, self.mat_black, (-0.082, y_face, 0.045), 28.0, self.head),
            _make_2d_bar(f"{self.name}_EyeL2_lgh", 0.06, 0.016, 0.01, self.mat_black, (-0.055, y_face, 0.045), -28.0, self.head),
            _make_2d_bar(f"{self.name}_EyeR1_lgh", 0.06, 0.016, 0.01, self.mat_black, (0.055, y_face, 0.045), 28.0, self.head),
            _make_2d_bar(f"{self.name}_EyeR2_lgh", 0.06, 0.016, 0.01, self.mat_black, (0.082, y_face, 0.045), -28.0, self.head),
            _make_2d_disc(f"{self.name}_Mouth_lgh", 0.072, 0.01, self.mat_black, (0.0, y_face, -0.075), self.head, (1.35, 1.0, 0.85)),
        ]

        # 4. ANGRY / DETERMINED
        self.expressions["angry"] = [
            _make_2d_disc(f"{self.name}_EyeL_ang", 0.025, 0.01, self.mat_black, (-0.072, y_face, 0.025), self.head),
            _make_2d_disc(f"{self.name}_EyeR_ang", 0.025, 0.01, self.mat_black, (0.072, y_face, 0.025), self.head),
            _make_2d_bar(f"{self.name}_BrowL_ang", 0.095, 0.020, 0.01, self.mat_black, (-0.072, y_face, 0.088), -26.0, self.head),
            _make_2d_bar(f"{self.name}_BrowR_ang", 0.095, 0.020, 0.01, self.mat_black, (0.072, y_face, 0.088), 26.0, self.head),
            _make_2d_disc(f"{self.name}_Mouth_ang", 0.055, 0.01, self.mat_black, (0.0, y_face, -0.085), self.head, (1.3, 1.0, 0.7)),
        ]

        # 5. SHOCKED
        self.expressions["shocked"] = [
            _make_2d_disc(f"{self.name}_EyeL_out_shk", 0.048, 0.01, self.mat_black, (-0.075, y_face, 0.035), self.head),
            _make_2d_disc(f"{self.name}_EyeL_in_shk", 0.036, 0.012, self.mat_white, (-0.075, y_face - 0.002, 0.035), self.head),
            _make_2d_disc(f"{self.name}_EyeL_pup_shk", 0.012, 0.014, self.mat_black, (-0.075, y_face - 0.004, 0.035), self.head),
            _make_2d_disc(f"{self.name}_EyeR_out_shk", 0.048, 0.01, self.mat_black, (0.075, y_face, 0.035), self.head),
            _make_2d_disc(f"{self.name}_EyeR_in_shk", 0.036, 0.012, self.mat_white, (0.075, y_face - 0.002, 0.035), self.head),
            _make_2d_disc(f"{self.name}_EyeR_pup_shk", 0.012, 0.014, self.mat_black, (0.075, y_face - 0.004, 0.035), self.head),
            _make_2d_bar(f"{self.name}_BrowL_shk", 0.075, 0.015, 0.01, self.mat_black, (-0.08, y_face, 0.115), 22.0, self.head),
            _make_2d_bar(f"{self.name}_BrowR_shk", 0.075, 0.015, 0.01, self.mat_black, (0.08, y_face, 0.115), -22.0, self.head),
            _make_2d_disc(f"{self.name}_Mouth_shk", 0.058, 0.01, self.mat_black, (0.0, y_face, -0.085), self.head, (0.85, 1.0, 1.25)),
        ]

        # 6. PANIC
        self.expressions["panic"] = [
            _make_2d_disc(f"{self.name}_EyeL_out_pan", 0.056, 0.01, self.mat_black, (-0.075, y_face, 0.04), self.head),
            _make_2d_disc(f"{self.name}_EyeL_in_pan", 0.043, 0.012, self.mat_white, (-0.075, y_face - 0.002, 0.04), self.head),
            _make_2d_disc(f"{self.name}_EyeL_pup_pan", 0.011, 0.014, self.mat_black, (-0.070, y_face - 0.004, 0.052), self.head),
            _make_2d_disc(f"{self.name}_EyeR_out_pan", 0.046, 0.01, self.mat_black, (0.078, y_face, 0.035), self.head),
            _make_2d_disc(f"{self.name}_EyeR_in_pan", 0.034, 0.012, self.mat_white, (0.078, y_face - 0.002, 0.035), self.head),
            _make_2d_disc(f"{self.name}_EyeR_pup_pan", 0.011, 0.014, self.mat_black, (0.074, y_face - 0.004, 0.048), self.head),
            _make_2d_bar(f"{self.name}_BrowL_pan", 0.08, 0.015, 0.01, self.mat_black, (-0.082, y_face, 0.125), 28.0, self.head),
            _make_2d_bar(f"{self.name}_BrowR_pan", 0.08, 0.015, 0.01, self.mat_black, (0.082, y_face, 0.120), -28.0, self.head),
            _make_2d_disc(f"{self.name}_Mouth_pan", 0.072, 0.01, self.mat_black, (0.0, y_face, -0.085), self.head, (1.15, 1.0, 0.95)),
        ]

        # 7. DIZZY (X-eyes + wavy mouth)
        self.expressions["dizzy"] = [
            _make_2d_bar(f"{self.name}_XL1_diz", 0.075, 0.016, 0.01, self.mat_black, (-0.075, y_face, 0.035), 45.0, self.head),
            _make_2d_bar(f"{self.name}_XL2_diz", 0.075, 0.016, 0.01, self.mat_black, (-0.075, y_face, 0.035), -45.0, self.head),
            _make_2d_bar(f"{self.name}_XR1_diz", 0.075, 0.016, 0.01, self.mat_black, (0.075, y_face, 0.035), 45.0, self.head),
            _make_2d_bar(f"{self.name}_XR2_diz", 0.075, 0.016, 0.01, self.mat_black, (0.075, y_face, 0.035), -45.0, self.head),
            _make_2d_disc(f"{self.name}_Mouth_diz", 0.045, 0.01, self.mat_black, (0.0, y_face, -0.085), self.head, (1.2, 1.0, 0.75)),
        ]

    def set_expression(self, expr: str, frame: int):
        for key, objs in self.expressions.items():
            hide = key != expr
            for obj in objs:
                obj.hide_render = hide
                obj.hide_viewport = hide
                obj.keyframe_insert(data_path="hide_render", frame=frame)
                obj.keyframe_insert(data_path="hide_viewport", frame=frame)

    def set_sweat(self, visible: bool, frame: int):
        self.sweat_obj.hide_render = not visible
        self.sweat_obj.hide_viewport = not visible
        self.sweat_obj.keyframe_insert(data_path="hide_render", frame=frame)
        self.sweat_obj.keyframe_insert(data_path="hide_viewport", frame=frame)

    def key_pose(
        self,
        frame: int,
        pelvis_z: float = 0.72,
        torso_tilt: tuple[float, float, float] = (0, 0, 0),
        head_rot: tuple[float, float, float] = (0, 0, 0),
        sh_L: tuple[float, float, float] = (0, 22, 0),
        el_L: tuple[float, float, float] = (-20, 0, 0),
        sh_R: tuple[float, float, float] = (0, -22, 0),
        el_R: tuple[float, float, float] = (-20, 0, 0),
        hip_L: tuple[float, float, float] = (0, 10, 0),
        hip_R: tuple[float, float, float] = (0, -10, 0),
    ):
        self.pelvis.location = (0, 0, pelvis_z)
        self.pelvis.keyframe_insert(data_path="location", frame=frame)

        pairs = [
            (self.torso, torso_tilt),
            (self.head, head_rot),
            (self.shoulder_L, sh_L),
            (self.elbow_L, el_L),
            (self.shoulder_R, sh_R),
            (self.elbow_R, el_R),
            (self.hip_L, hip_L),
            (self.hip_R, hip_R),
        ]
        for obj, degs in pairs:
            obj.rotation_euler = tuple(math.radians(a) for a in degs)
            obj.keyframe_insert(data_path="rotation_euler", frame=frame)
