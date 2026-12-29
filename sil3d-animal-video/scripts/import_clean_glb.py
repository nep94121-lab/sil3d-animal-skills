"""Import, clean, normalize, and toonify an AI-generated GLB/GLTF mesh (Tripo3D / Meshy / Hunyuan3D).

Usage:
  blender --background --python import_clean_glb.py -- \\
    --input raw.glb --output assets_library/animals/hero.blend \\
    --target-size 0.12 --decimate 0.35 --mid-hex "#615F60" --shadow-hex "#3B393A" \\
    --asset-name hero_animal --preview preview_turnaround.png
"""

from __future__ import annotations

import argparse
import os
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import bpy
from mathutils import Vector

import npr_core


def parse_args() -> argparse.Namespace:
    argv = sys.argv
    if "--" in argv:
        argv = argv[argv.index("--") + 1 :]
    else:
        argv = []
    p = argparse.ArgumentParser(description="Clean & toonify AI GLB asset for Sil 3D pipeline")
    p.add_argument("--input", required=True, help="Path to input .glb or .gltf")
    p.add_argument("--output", required=True, help="Output .blend path")
    p.add_argument("--target-size", type=float, default=0.12, help="Longest dimension in meters")
    p.add_argument("--decimate", type=float, default=0.0, help="Decimate ratio (0=skip, e.g. 0.35)")
    p.add_argument("--mid-hex", default="#615F60", help="Mid cel-tone hex")
    p.add_argument("--shadow-hex", default="#3B393A", help="Shadow cel-tone hex")
    p.add_argument("--highlight-hex", default="", help="Optional highlight cel-tone hex")
    p.add_argument("--asset-name", default="hero_asset", help="Cleaned object name")
    p.add_argument("--preview", default="", help="Optional preview PNG path (540x540)")
    p.add_argument("--export-glb", default="", help="Optional cleaned .glb export path")
    return p.parse_args(argv)


def main() -> None:
    args = parse_args()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    npr_core.configure_sil3d_render(scene, width=720, height=720, fps=30, samples=16, bg_hex="#FEF2CF")

    bpy.ops.import_scene.gltf(filepath=os.path.abspath(args.input))
    meshes = [o for o in scene.objects if o.type == "MESH"]
    if not meshes:
        raise RuntimeError(f"No mesh objects found in {args.input}")

    bpy.ops.object.select_all(action="DESELECT")
    for o in meshes:
        o.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    if len(meshes) > 1:
        bpy.ops.object.join()

    obj = bpy.context.view_layer.objects.active
    obj.name = args.asset_name
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

    # Move bottom-center bbox to world origin (0, 0, 0)
    bbox_world = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    xs = [v.x for v in bbox_world]
    ys = [v.y for v in bbox_world]
    zs = [v.z for v in bbox_world]
    cx = (min(xs) + max(xs)) * 0.5
    cy = (min(ys) + max(ys)) * 0.5
    zmin = min(zs)
    obj.location -= Vector((cx, cy, zmin))
    bpy.ops.object.transform_apply(location=True, rotation=False, scale=False)

    # Scale longest dimension to target_size meters
    span = max(max(xs) - min(xs), max(ys) - min(ys), max(zs) - min(zs))
    if span > 1e-6:
        scale_f = args.target_size / span
        obj.scale = (scale_f, scale_f, scale_f)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)

    # Clean topology
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.remove_doubles(threshold=0.0002)
    bpy.ops.mesh.normals_make_consistent(inside=False)
    bpy.ops.object.mode_set(mode="OBJECT")

    if 0.0 < args.decimate < 1.0:
        mod = obj.modifiers.new("Decimate", type="DECIMATE")
        mod.ratio = args.decimate
        bpy.ops.object.modifier_apply(modifier=mod.name)

    # Replace PBR materials with Sil 3D cel shader
    hi = args.highlight_hex if args.highlight_hex else None
    toon = npr_core.make_toon_material(f"{args.asset_name}_Toon", args.shadow_hex, args.mid_hex, hi)
    obj.data.materials.clear()
    obj.data.materials.append(toon)

    col = npr_core.get_or_create_collection("HeroAssets")
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)

    os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(args.output))
    print("SAVED_BLEND:", os.path.abspath(args.output), "VERTS:", len(obj.data.vertices), "FACES:", len(obj.data.polygons))

    if args.export_glb:
        os.makedirs(os.path.dirname(os.path.abspath(args.export_glb)), exist_ok=True)
        bpy.ops.export_scene.gltf(filepath=os.path.abspath(args.export_glb), use_selection=True, export_format="GLB")
        print("EXPORTED_GLB:", os.path.abspath(args.export_glb))

    if args.preview:
        cam_data = bpy.data.cameras.new("PreviewCam")
        cam_obj = bpy.data.objects.new("PreviewCam", cam_data)
        scene.collection.objects.link(cam_obj)
        scene.camera = cam_obj
        d = args.target_size * 2.4
        npr_core.ensure_camera_look_at(cam_obj, (d * 0.75, -d, d * 0.55), (0.0, 0.0, args.target_size * 0.32), lens_mm=45.0)
        sun_data = bpy.data.lights.new("Sun", type="SUN")
        sun_data.energy = 3.0
        sun_obj = bpy.data.objects.new("Sun", sun_data)
        scene.collection.objects.link(sun_obj)
        sun_obj.rotation_euler = (0.7, 0.25, 0.55)
        npr_core.setup_freestyle_ink(scene, thickness=2.6, color_hex="#140703")
        scene.render.filepath = os.path.abspath(args.preview)
        os.makedirs(os.path.dirname(os.path.abspath(args.preview)), exist_ok=True)
        bpy.ops.render.render(write_still=True)
        print("SAVED_PREVIEW:", os.path.abspath(args.preview))


if __name__ == "__main__":
    main()
