"""Automated Blender 5.3+ 3D Physics, Collision, Texture, Lighting & Camera Auditor.

Emits structured JSON report (`--out qa/3d_audit.json`) and exits:
  - 0: PASS (0 P0 blocker defects)
  - 2: FAIL (>=1 P0 defect — prints exact defect codes, objects, frames, and owning agent)

Example:
  blender --background scene.blend --python audit_3d_scene.py -- \
    --frames 1,30,100 --enclosure-bounds "-0.16,0.16,-0.11,0.11,0.0,0.22" \
    --interior-collections "InteriorProps,Animals" --support-collections "Table,Soil,Terrain" \
    --ignore-collections "Glass,FX,Backdrop" --out qa/3d_audit.json
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from typing import Dict, List, Optional, Set, Tuple

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

OWNER_MAP = {
    "CLIP_WALL": "physics-animator",
    "MESH_OVERLAP": "physics-animator",
    "FLOATING": "physics-animator",
    "NO_MATERIAL": "asset-modeler",
    "BARE_UNTEXTURED": "texture-artist/asset-modeler",
    "MISSING_IMAGE": "texture-artist",
    "MISSING_UV": "asset-modeler",
    "BAD_COLOR_MGMT": "lighting-camera-td",
    "NO_LIGHT": "lighting-camera-td",
    "CAM_LENS_OOB": "lighting-camera-td",
    "CAM_CLIP_WALL": "lighting-camera-td",
    "CAM_JERK": "lighting-camera-td",
}


def parse_args() -> argparse.Namespace:
    argv = list(sys.argv[sys.argv.index("--") + 1 :]) if "--" in sys.argv else []
    # Allow `--enclosure-bounds "-0.16,0.16,..."` without argparse treating leading '-' as a flag
    for i in range(len(argv) - 1):
        if argv[i] == "--enclosure-bounds" and argv[i + 1].startswith("-"):
            argv[i : i + 2] = [f"--enclosure-bounds={argv[i + 1]}"]
            break
    p = argparse.ArgumentParser()
    p.add_argument("--frames", default="1", help="Comma-separated frame indices")
    p.add_argument("--enclosure-bounds", default="", help="xmin,xmax,ymin,ymax,zmin,zmax")
    p.add_argument("--interior-collections", default="", help="Collections constrained inside enclosure")
    p.add_argument("--support-collections", default="", help="Collections acting as ground/support surfaces")
    p.add_argument("--ignore-collections", default="Glass,FX,Backdrop", help="Collections skipped for solid/texture checks")
    p.add_argument("--max-float-m", type=float, default=0.003, help="Max allowed vertical gap above support (m)")
    p.add_argument("--min-overlap-polys", type=int, default=2, help="Triangle overlap count threshold for solid interpenetration")
    p.add_argument("--wall-tol-m", type=float, default=0.001, help="Allowed tolerance outside enclosure bounds (m)")
    p.add_argument("--cam-jerk-m", type=float, default=0.25, help="Flag camera jump exceeding this distance between adjacent sampled frames")
    p.add_argument("--out", default="qa/3d_audit.json", help="Output JSON report path")
    return p.parse_args(argv)


def csv_set(s: str) -> Set[str]:
    return {x.strip() for x in s.split(",") if x.strip()}


def objs_in_collections(col_names: Set[str]) -> List[bpy.types.Object]:
    found = []
    seen = set()
    for name in col_names:
        col = bpy.data.collections.get(name)
        if col is None:
            continue
        for o in col.all_objects:
            if o.type == "MESH" and o.name not in seen and not o.hide_render:
                seen.add(o.name)
                found.append(o)
    return found


def eval_world_bbox(obj: bpy.types.Object, depsgraph: bpy.types.Depsgraph) -> Tuple[Vector, Vector]:
    eo = obj.evaluated_get(depsgraph)
    pts = [eo.matrix_world @ Vector(c) for c in eo.bound_box]
    xs, ys, zs = [p.x for p in pts], [p.y for p in pts], [p.z for p in pts]
    return Vector((min(xs), min(ys), min(zs))), Vector((max(xs), max(ys), max(zs)))


def bvh_world(obj: bpy.types.Object, depsgraph: bpy.types.Depsgraph) -> Optional[BVHTree]:
    eo = obj.evaluated_get(depsgraph)
    mesh = eo.to_mesh()
    try:
        if len(mesh.polygons) == 0:
            return None
        mesh.calc_loop_triangles()
        if len(mesh.loop_triangles) == 0:
            return None
        mw = eo.matrix_world
        verts = [mw @ v.co for v in mesh.vertices]
        tris = [tuple(t.vertices) for t in mesh.loop_triangles]
        return BVHTree.FromPolygons(verts, tris)
    finally:
        eo.to_mesh_clear()


def is_parent_child(a: bpy.types.Object, b: bpy.types.Object) -> bool:
    p = a.parent
    while p is not None:
        if p == b:
            return True
        p = p.parent
    p = b.parent
    while p is not None:
        if p == a:
            return True
        p = p.parent
    return False


def audit_materials(objs: List[bpy.types.Object], defects: List[Dict]) -> None:
    for obj in objs:
        if len(obj.material_slots) == 0 or all(s.material is None for s in obj.material_slots):
            defects.append({
                "severity": "P0", "code": "NO_MATERIAL", "frame": None,
                "object": obj.name, "detail": "Mesh has no assigned material", "owner": OWNER_MAP["NO_MATERIAL"],
            })
            continue
        for slot in obj.material_slots:
            mat = slot.material
            if mat is None:
                continue
            nt = mat.node_tree
            if nt is None:
                defects.append({
                    "severity": "P0", "code": "BARE_UNTEXTURED", "frame": None,
                    "object": obj.name, "detail": f"Material '{mat.name}' has no node tree", "owner": OWNER_MAP["BARE_UNTEXTURED"],
                })
                continue
            node_types = {n.type for n in nt.nodes}
            tex_nodes = [n for n in nt.nodes if n.type == "TEX_IMAGE"]
            has_procedural = bool(node_types & {"TEX_NOISE", "TEX_VORONOI", "TEX_WAVE", "TEX_BRICK", "TEX_CHECKER", "TEX_GRADIENT", "TEX_MAGIC"})
            has_toon_ramp = "SHADERTORGB" in node_types and "VALTORGB" in node_types
            # Flag bare default Principled BSDF with zero texture/procedural/toon network
            if not tex_nodes and not has_procedural and not has_toon_ramp:
                defects.append({
                    "severity": "P0", "code": "BARE_UNTEXTURED", "frame": None,
                    "object": obj.name, "detail": f"Material '{mat.name}' is bare/untextured (nodes={sorted(node_types)})", "owner": OWNER_MAP["BARE_UNTEXTURED"],
                })
            if tex_nodes and len(obj.data.uv_layers) == 0:
                defects.append({
                    "severity": "P0", "code": "MISSING_UV", "frame": None,
                    "object": obj.name, "detail": f"Uses image texture in '{mat.name}' but has 0 UV layers", "owner": OWNER_MAP["MISSING_UV"],
                })
            for tn in tex_nodes:
                img = tn.image
                if img is None:
                    defects.append({
                        "severity": "P0", "code": "MISSING_IMAGE", "frame": None,
                        "object": obj.name, "detail": f"Empty TEX_IMAGE node in '{mat.name}'", "owner": OWNER_MAP["MISSING_IMAGE"],
                    })
                elif img.packed_file is None:
                    fp = bpy.path.abspath(img.filepath)
                    if not fp or not os.path.isfile(fp):
                        defects.append({
                            "severity": "P0", "code": "MISSING_IMAGE", "frame": None,
                            "object": obj.name, "detail": f"Missing image file '{fp}' in '{mat.name}'", "owner": OWNER_MAP["MISSING_IMAGE"],
                        })


def main() -> None:
    args = parse_args()
    scene = bpy.context.scene
    frames = [int(x.strip()) for x in args.frames.split(",") if x.strip()]
    bounds = None
    if args.enclosure_bounds:
        vals = [float(x.strip()) for x in args.enclosure_bounds.split(",")]
        if len(vals) != 6:
            raise ValueError("--enclosure-bounds must have 6 floats: xmin,xmax,ymin,ymax,zmin,zmax")
        bounds = tuple(vals)

    ignore_cols = csv_set(args.ignore_collections)
    support_cols = csv_set(args.support_collections)
    interior_cols = csv_set(args.interior_collections)

    ignored_objs = {o.name for o in objs_in_collections(ignore_cols)}
    support_objs = [o for o in objs_in_collections(support_cols) if o.name not in ignored_objs]
    interior_objs = [o for o in objs_in_collections(interior_cols) if o.name not in ignored_objs]

    # If no interior/support collections were explicitly listed, audit all non-ignored visible meshes
    all_solid = [
        o for o in scene.objects
        if o.type == "MESH" and not o.hide_render and o.name not in ignored_objs
    ]
    if not interior_objs:
        sup_names = {o.name for o in support_objs}
        interior_objs = [o for o in all_solid if o.name not in sup_names]

    defects: List[Dict] = []

    # 1. Color management & lighting
    if scene.view_settings.view_transform != "Standard":
        defects.append({
            "severity": "P0", "code": "BAD_COLOR_MGMT", "frame": None,
            "object": "Scene", "detail": f"view_transform='{scene.view_settings.view_transform}' (must be 'Standard')",
            "owner": OWNER_MAP["BAD_COLOR_MGMT"],
        })
    lights = [o for o in scene.objects if o.type == "LIGHT" and not o.hide_render and getattr(o.data, "energy", 0.0) > 0]
    if not lights:
        defects.append({
            "severity": "P0", "code": "NO_LIGHT", "frame": None,
            "object": "Scene", "detail": "No active visible lights with energy > 0",
            "owner": OWNER_MAP["NO_LIGHT"],
        })

    # 2. Materials & textures (static pass)
    audit_materials(all_solid, defects)

    # 3. Frame-by-frame physics, collisions, enclosure clipping & camera audit
    prev_cam_loc: Optional[Vector] = None
    prev_frame: Optional[int] = None
    for f in frames:
        scene.frame_set(f)
        bpy.context.view_layer.update()
        depsgraph = bpy.context.evaluated_depsgraph_get()

        # Enclosure bounds clipping
        if bounds is not None:
            xmin, xmax, ymin, ymax, zmin, zmax = bounds
            tol = args.wall_tol_m
            for obj in interior_objs:
                eo = obj.evaluated_get(depsgraph)
                mesh = eo.to_mesh()
                try:
                    mw = eo.matrix_world
                    max_out = 0.0
                    for v in mesh.vertices:
                        wp = mw @ v.co
                        out_d = max(
                            xmin - wp.x, wp.x - xmax,
                            ymin - wp.y, wp.y - ymax,
                            zmin - wp.z, wp.z - zmax,
                            0.0,
                        )
                        if out_d > max_out:
                            max_out = out_d
                    if max_out > tol:
                        defects.append({
                            "severity": "P0", "code": "CLIP_WALL", "frame": f,
                            "object": obj.name, "detail": f"Protrudes {max_out*1000:.2f} mm outside enclosure bounds",
                            "owner": OWNER_MAP["CLIP_WALL"],
                        })
                finally:
                    eo.to_mesh_clear()

        # BVHTree pairwise overlap among interior solids
        bvh_cache = []
        for obj in interior_objs:
            bvh_cache.append((obj, bvh_world(obj, depsgraph), eval_world_bbox(obj, depsgraph)))
        for i in range(len(bvh_cache)):
            oi, bi, (mi, Ma_i) = bvh_cache[i]
            if bi is None:
                continue
            for j in range(i + 1, len(bvh_cache)):
                oj, bj, (mj, Ma_j) = bvh_cache[j]
                if bj is None or is_parent_child(oi, oj):
                    continue
                if Ma_i.x < mj.x or Ma_j.x < mi.x or Ma_i.y < mj.y or Ma_j.y < mi.y or Ma_i.z < mj.z or Ma_j.z < mi.z:
                    continue
                ov = bi.overlap(bj)
                if len(ov) >= args.min_overlap_polys:
                    defects.append({
                        "severity": "P0", "code": "MESH_OVERLAP", "frame": f,
                        "object": f"{oi.name} <-> {oj.name}",
                        "detail": f"Interpenetrates ({len(ov)} overlapping polygon pairs)",
                        "owner": OWNER_MAP["MESH_OVERLAP"],
                    })

        # Floating check onto support surfaces
        if support_objs:
            sup_bvhs = [bvh_world(s, depsgraph) for s in support_objs]
            sup_bvhs = [b for b in sup_bvhs if b is not None]
            for obj, _bvh, (bmin, bmax) in bvh_cache:
                cx = (bmin.x + bmax.x) * 0.5
                cy = (bmin.y + bmax.y) * 0.5
                start = Vector((cx, cy, bmin.z + 0.015))
                best_gap: Optional[float] = None
                for sb in sup_bvhs:
                    loc, _n, _idx, dist = sb.ray_cast(start, Vector((0.0, 0.0, -1.0)), 1.0)
                    if loc is not None:
                        gap = bmin.z - loc.z
                        if best_gap is None or abs(gap) < abs(best_gap):
                            best_gap = gap
                if best_gap is not None and best_gap > args.max_float_m:
                    defects.append({
                        "severity": "P0", "code": "FLOATING", "frame": f,
                        "object": obj.name, "detail": f"Floats {best_gap*1000:.2f} mm above support surface",
                        "owner": OWNER_MAP["FLOATING"],
                    })

        # Camera checks
        cam = scene.camera
        if cam is not None:
            lens = float(cam.data.lens)
            if lens < 28.0 or lens > 70.0:
                defects.append({
                    "severity": "P1", "code": "CAM_LENS_OOB", "frame": f,
                    "object": cam.name, "detail": f"Lens {lens:.1f} mm outside recommended [28, 70] mm",
                    "owner": OWNER_MAP["CAM_LENS_OOB"],
                })
            cloc = cam.matrix_world.translation.copy()
            for obj, _bvh, (bmin, bmax) in bvh_cache:
                if bmin.x <= cloc.x <= bmax.x and bmin.y <= cloc.y <= bmax.y and bmin.z <= cloc.z <= bmax.z:
                    defects.append({
                        "severity": "P0", "code": "CAM_CLIP_WALL", "frame": f,
                        "object": f"{cam.name} inside {obj.name}",
                        "detail": f"Camera location {tuple(round(c,3) for c in cloc)} clips mesh bbox",
                        "owner": OWNER_MAP["CAM_CLIP_WALL"],
                    })
            if prev_cam_loc is not None and prev_frame is not None and (f - prev_frame) == 1:
                step = (cloc - prev_cam_loc).length
                if step > args.cam_jerk_m:
                    defects.append({
                        "severity": "P1", "code": "CAM_JERK", "frame": f,
                        "object": cam.name, "detail": f"Camera moved {step:.3f} m in 1 frame (threshold {args.cam_jerk_m} m)",
                        "owner": OWNER_MAP["CAM_JERK"],
                    })
            prev_cam_loc = cloc
            prev_frame = f

    p0 = [d for d in defects if d["severity"] == "P0"]
    p1 = [d for d in defects if d["severity"] == "P1"]
    status = "PASS" if len(p0) == 0 else "FAIL"
    report = {
        "status": status,
        "frames_checked": frames,
        "p0_count": len(p0),
        "p1_count": len(p1),
        "solid_meshes_audited": len(all_solid),
        "interior_meshes_audited": len(interior_objs),
        "support_meshes_used": len(support_objs),
        "lights_found": len(lights),
        "view_transform": scene.view_settings.view_transform,
        "defects": defects,
    }
    out_p = os.path.abspath(args.out)
    os.makedirs(os.path.dirname(out_p), exist_ok=True)
    with open(out_p, "w", encoding="utf-8", newline="\n") as fp:
        json.dump(report, fp, ensure_ascii=False, indent=2)
        fp.write("\n")

    print(f"AUDIT_{status}: P0={len(p0)} P1={len(p1)} out={out_p}")
    for d in defects[:25]:
        print(f"  [{d['severity']}] {d['code']} f={d['frame']} obj={d['object']} owner={d['owner']} :: {d['detail']}")
    if len(defects) > 25:
        print(f"  ... ({len(defects) - 25} more defects in {out_p})")

    sys.exit(0 if status == "PASS" else 2)


if __name__ == "__main__":
    main()
