"""Reusable Blender 5.3+ NPR cel-shading & Freestyle/GPv3 core for Sil 3D-style videos.

Verified API notes (Blender 5.3.1):
- Render engine identifier is 'BLENDER_EEVEE'.
- Color management MUST use 'Standard' (never 'AgX') for vibrant flat cel colors.
- Empty scenes create Freestyle linesets with ls.linestyle == None; allocate explicitly.
- Grease Pencil v3 Line Art modifier uses `mod.radius` (no `thickness` attribute).
"""

from __future__ import annotations

import math
from typing import Iterable, Optional, Tuple

import bpy
from mathutils import Vector


def srgb_to_linear(c: float) -> float:
    if c <= 0.04045:
        return c / 12.92
    return ((c + 0.055) / 1.055) ** 2.4


def hex_to_linear_rgba(hex_color: str, alpha: float = 1.0) -> Tuple[float, float, float, float]:
    """Convert '#RRGGBB' sRGB hex string to Blender linear RGBA tuple."""
    h = hex_color.lstrip("#")
    if len(h) != 6:
        raise ValueError(f"Expected #RRGGBB hex color, got {hex_color!r}")
    r = srgb_to_linear(int(h[0:2], 16) / 255.0)
    g = srgb_to_linear(int(h[2:4], 16) / 255.0)
    b = srgb_to_linear(int(h[4:6], 16) / 255.0)
    return (r, g, b, alpha)


def get_or_create_collection(name: str, parent: Optional[bpy.types.Collection] = None) -> bpy.types.Collection:
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
        target_parent = parent or bpy.context.scene.collection
        target_parent.children.link(col)
    return col


def configure_sil3d_render(
    scene: bpy.types.Scene,
    width: int = 1080,
    height: int = 1920,
    fps: int = 30,
    samples: int = 16,
    bg_hex: str = "#DECEB8",
) -> None:
    """Configure Blender 5.3+ EEVEE + Standard color management for Sil 3D cel look."""
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = width
    scene.render.resolution_y = height
    scene.render.resolution_percentage = 100
    scene.render.fps = fps
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"

    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = 0.0
    scene.view_settings.gamma = 1.0

    if hasattr(scene.eevee, "taa_render_samples"):
        scene.eevee.taa_render_samples = samples

    if scene.world is None:
        scene.world = bpy.data.worlds.new("Sil3DWorld")
    nt = scene.world.node_tree
    if nt is not None:
        bg = next((n for n in nt.nodes if n.type == "BACKGROUND"), None)
        if bg is None:
            bg = nt.nodes.new("ShaderNodeBackground")
        bg.inputs["Color"].default_value = hex_to_linear_rgba(bg_hex)
        bg.inputs["Strength"].default_value = 0.65


def make_toon_material(
    name: str,
    shadow_hex: str,
    mid_hex: str,
    highlight_hex: Optional[str] = None,
    tex_path: Optional[str] = None,
    interpolation: str = "CONSTANT",
    mid_pos: float = 0.34,
    high_pos: float = 0.78,
) -> bpy.types.Material:
    """Create a 2- or 3-band Diffuse -> ShaderToRGB -> ColorRamp cel shader."""
    existing = bpy.data.materials.get(name)
    if existing is not None:
        bpy.data.materials.remove(existing, do_unlink=True)

    mat = bpy.data.materials.new(name)
    nt = mat.node_tree
    nt.nodes.clear()

    diff = nt.nodes.new("ShaderNodeBsdfDiffuse")
    s2r = nt.nodes.new("ShaderNodeShaderToRGB")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    out = nt.nodes.new("ShaderNodeOutputMaterial")

    cr = ramp.color_ramp
    cr.interpolation = interpolation
    cr.elements[0].position = 0.0
    cr.elements[0].color = hex_to_linear_rgba(shadow_hex)
    cr.elements[1].position = mid_pos
    cr.elements[1].color = hex_to_linear_rgba(mid_hex)
    if highlight_hex is not None:
        el = cr.elements.new(high_pos)
        el.color = hex_to_linear_rgba(highlight_hex)

    nt.links.new(diff.outputs["BSDF"], s2r.inputs["Shader"])
    nt.links.new(s2r.outputs["Color"], ramp.inputs["Fac"])

    if tex_path:
        tex_img = nt.nodes.new("ShaderNodeTexImage")
        img = bpy.data.images.load(tex_path, check_existing=True)
        tex_img.image = img
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.blend_type = "MULTIPLY"
        mix.inputs["Factor"].default_value = 0.85
        nt.links.new(tex_img.outputs["Color"], diff.inputs["Color"])
        nt.links.new(tex_img.outputs["Color"], mix.inputs[6])
        nt.links.new(ramp.outputs["Color"], mix.inputs[7])
        nt.links.new(mix.outputs[2], out.inputs["Surface"])
    else:
        nt.links.new(ramp.outputs["Color"], out.inputs["Surface"])

    return mat


def make_glass_material(
    name: str = "Sil3DAcrylic",
    tint_hex: str = "#F4E4CD",
    opacity: float = 0.14,
) -> bpy.types.Material:
    """Fast NPR acrylic/glass shader (no expensive refraction)."""
    mat = bpy.data.materials.new(name)
    nt = mat.node_tree
    nt.nodes.clear()
    transp = nt.nodes.new("ShaderNodeBsdfTransparent")
    emit = nt.nodes.new("ShaderNodeEmission")
    emit.inputs["Color"].default_value = hex_to_linear_rgba(tint_hex)
    mix = nt.nodes.new("ShaderNodeMixShader")
    mix.inputs["Fac"].default_value = opacity
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(transp.outputs["BSDF"], mix.inputs[1])
    nt.links.new(emit.outputs["Emission"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return mat


def setup_freestyle_ink(
    scene: bpy.types.Scene,
    thickness: float = 3.0,
    color_hex: str = "#140703",
    crease_deg: float = 70.0,
    exclude_collections: Iterable[str] = ("Glass",),
) -> None:
    """Enable uniform screen-space Freestyle ink outlines (Blender 5.3+ safe)."""
    scene.render.use_freestyle = True
    vl = scene.view_layers[0]
    vl.use_freestyle = True
    fs = vl.freestyle_settings
    fs.crease_angle = math.radians(crease_deg)

    ls = fs.linesets[0] if len(fs.linesets) > 0 else fs.linesets.new("Sil3DInk")
    if ls.linestyle is None:
        ls.linestyle = bpy.data.linestyles.new("Sil3DInkStyle")

    ls.select_silhouette = True
    ls.select_border = True
    ls.select_crease = True
    ls.select_edge_mark = True
    ls.select_external_contour = True

    rgba = hex_to_linear_rgba(color_hex)
    ls.linestyle.color = (rgba[0], rgba[1], rgba[2])
    ls.linestyle.thickness = thickness

    for col_name in exclude_collections:
        col = bpy.data.collections.get(col_name)
        if col is not None:
            ls.select_by_collection = True
            ls.collection = col
            ls.collection_negation = "EXCLUSIVE"
            break


def setup_gpv3_lineart(
    scene: bpy.types.Scene,
    source_collection: bpy.types.Collection,
    radius: float = 0.006,
    color_hex: str = "#140703",
) -> bpy.types.Object:
    """Enable Blender 5.3+ Grease Pencil v3 Line Art (uses `radius`, NOT `thickness`)."""
    scene.render.use_freestyle = False
    gp_data = bpy.data.grease_pencils.new("Sil3DLineArt")
    gp_obj = bpy.data.objects.new("Sil3DLineArt", gp_data)
    scene.collection.objects.link(gp_obj)

    layer = gp_data.layers.new("Lines")
    layer.frames.new(1)

    gp_mat = bpy.data.materials.new("Sil3DInkGPMat")
    bpy.data.materials.create_gpencil_data(gp_mat)
    gp_mat.grease_pencil.color = hex_to_linear_rgba(color_hex)
    gp_data.materials.append(gp_mat)

    mod = gp_obj.modifiers.new("LineArt", type="LINEART")
    mod.source_type = "COLLECTION"
    mod.source_collection = source_collection
    mod.target_layer = layer.name
    mod.target_material = gp_mat
    mod.use_contour = True
    mod.use_crease = True
    mod.radius = radius
    return gp_obj


def clamp_mesh_to_bounds(
    obj: bpy.types.Object,
    xmin: Optional[float] = None,
    xmax: Optional[float] = None,
    ymin: Optional[float] = None,
    ymax: Optional[float] = None,
    zmin: Optional[float] = None,
    zmax: Optional[float] = None,
) -> int:
    """Clamp mesh vertices in world space so moss/bedding/props never clip through glass walls."""
    if obj.type != "MESH" or obj.data is None:
        return 0
    mw = obj.matrix_world
    mwi = mw.inverted()
    clamped = 0
    for v in obj.data.vertices:
        wp = mw @ v.co
        orig = wp.copy()
        if xmin is not None and wp.x < xmin:
            wp.x = xmin
        if xmax is not None and wp.x > xmax:
            wp.x = xmax
        if ymin is not None and wp.y < ymin:
            wp.y = ymin
        if ymax is not None and wp.y > ymax:
            wp.y = ymax
        if zmin is not None and wp.z < zmin:
            wp.z = zmin
        if zmax is not None and wp.z > zmax:
            wp.z = zmax
        if wp != orig:
            v.co = mwi @ wp
            clamped += 1
    if clamped > 0:
        obj.data.update()
    return clamped


def ensure_camera_look_at(
    cam_obj: bpy.types.Object,
    loc: Tuple[float, float, float],
    target: Tuple[float, float, float],
    lens_mm: float = 42.0,
) -> None:
    """Position camera and point its -Z axis cleanly at `target`."""
    cam_obj.location = Vector(loc)
    direction = Vector(target) - cam_obj.location
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    cam_obj.data.lens = lens_mm
