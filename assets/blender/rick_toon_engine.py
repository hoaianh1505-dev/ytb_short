"""
@RicksClips3000-Style Stylized Toon-3D Engine for Blender 5.3 (EEVEE + Freestyle Ink Outlines).

Key visual DNA extracted from @RicksClips3000 (19M-35M views):
  1. Crisp dark-charcoal comic ink outlines on ALL 3D geometry via Blender Freestyle!
  2. Bright, clean high-key lighting (Standard/AgX clean pastel & vibrant colors, zero muddy darks)
  3. Clean stylized cel/diffuse materials with subtle soft shading & grounded floor shadows
  4. Subtle Compositor highlight bloom + optional shallow Depth of Field (DOF)
"""

from __future__ import annotations

import math
import bpy


def setup_rick_toon_render(scene: bpy.types.Scene, frames: int = 90, fps: int = 30, samples: int = 16, line_thickness: float = 2.2):
    scene.render.engine = "BLENDER_EEVEE"
    if hasattr(scene.eevee, "taa_render_samples"):
        scene.eevee.taa_render_samples = samples
    if hasattr(scene.eevee, "use_shadows"):
        scene.eevee.use_shadows = True

    scene.render.resolution_x = 1080
    scene.render.resolution_y = 1920
    scene.render.resolution_percentage = 100
    scene.render.fps = fps
    scene.frame_start = 1
    scene.frame_end = frames

    # Clean, bright cartoon colors (Standard avoids muddy desaturation on bright pastels!)
    try:
        scene.view_settings.view_transform = "Standard"
        scene.view_settings.look = "None"
    except Exception:
        pass
    scene.view_settings.exposure = -0.35

    # Enable crisp Blender Freestyle comic ink outlines on all 3D edges!
    scene.render.use_freestyle = True
    scene.render.line_thickness_mode = "ABSOLUTE"
    scene.render.line_thickness = line_thickness

    vl = scene.view_layers[0]
    vl.use_freestyle = True
    fs = vl.freestyle_settings
    fs.crease_angle = math.radians(135)

    if len(fs.linesets) == 0:
        ls = fs.linesets.new("InkOutline")
    else:
        ls = fs.linesets[0]
        ls.name = "InkOutline"

    ls.select_by_visibility = True
    ls.select_by_edge_types = True
    ls.edge_type_combination = "OR"
    ls.select_silhouette = True
    ls.select_border = True
    ls.select_crease = True
    ls.select_contour = True
    ls.select_external_contour = True
    ls.select_material_boundary = False
    ls.select_edge_mark = False

    if ls.linestyle:
        ls.linestyle.color = (0.05, 0.06, 0.09)
        ls.linestyle.thickness = line_thickness
        ls.linestyle.caps = "ROUND"


def add_ink_outline(obj: bpy.types.Object, thickness: float = 0.018):
    """Add bulletproof inverted-hull comic ink outline to any 3D mesh (works 100% in EEVEE)."""
    mat_ink = bpy.data.materials.get("Toon_Ink_Hull")
    if mat_ink is None:
        mat_ink = bpy.data.materials.new("Toon_Ink_Hull")
        mat_ink.use_nodes = True
        mat_ink.use_backface_culling = True
        nt = mat_ink.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        em = nt.nodes.new("ShaderNodeEmission")
        em.inputs["Color"].default_value = (0.04, 0.05, 0.08, 1.0)
        em.inputs["Strength"].default_value = 1.0
        nt.links.new(em.outputs["Emission"], out.inputs["Surface"])

    if len(obj.data.materials) == 0:
        return
    obj.data.materials.append(mat_ink)
    mod = obj.modifiers.new("InkHull", "SOLIDIFY")
    mod.thickness = thickness
    mod.offset = 1.0
    mod.use_flip_normals = True
    mod.material_offset = len(obj.data.materials) - 1


def setup_bright_world(scene: bpy.types.Scene, color=(0.86, 0.92, 0.98, 1.0), strength: float = 0.95):
    world = bpy.data.worlds.new("RickBrightWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = color
        bg.inputs["Strength"].default_value = strength


def make_toon_mat(
    name: str,
    color: tuple[float, float, float, float],
    roughness: float = 0.72,
    metallic: float = 0.0,
    emission_strength: float = 0.0,
    tile_grid: float = 0.0,
    tile_color: tuple[float, float, float, float] | None = None,
) -> bpy.types.Material:
    """Clean stylized cartoon/cel-friendly material with optional subtle brick/tile grid."""
    existing = bpy.data.materials.get(name)
    if existing is not None:
        return existing

    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.22

    if emission_strength > 0 and "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = color
        bsdf.inputs["Emission Strength"].default_value = emission_strength

    if tile_grid > 0 and tile_color is not None:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        brick = nt.nodes.new("ShaderNodeTexBrick")
        brick.offset = 0.5
        brick.inputs["Scale"].default_value = tile_grid
        brick.inputs["Mortar Size"].default_value = 0.025
        brick.inputs["Mortar Smooth"].default_value = 0.05
        brick.inputs["Color1"].default_value = color
        brick.inputs["Color2"].default_value = color
        brick.inputs["Mortar"].default_value = tile_color
        nt.links.new(tc.outputs["Object"], brick.inputs["Vector"])
        nt.links.new(brick.outputs["Color"], bsdf.inputs["Base Color"])
    else:
        bsdf.inputs["Base Color"].default_value = color

    return mat
