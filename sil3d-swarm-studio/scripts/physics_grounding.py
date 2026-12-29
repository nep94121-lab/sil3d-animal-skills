"""Blender 5.3+ physics grounding, collision separation, enclosure clamping & smooth camera helpers.

Eliminates floating/sinking props, mesh-through-mesh interpenetration, wall/glass clipping,
and jerky camera zoom/dolly motion for Sil 3D-style multi-agent scenes.
"""

from __future__ import annotations

import math
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple, Union

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree


def _world_bbox(obj: bpy.types.Object) -> Tuple[Vector, Vector]:
    pts = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    xs = [p.x for p in pts]
    ys = [p.y for p in pts]
    zs = [p.z for p in pts]
    return Vector((min(xs), min(ys), min(zs))), Vector((max(xs), max(ys), max(zs)))


def _bvh_from_object(obj: bpy.types.Object, depsgraph: bpy.types.Depsgraph) -> Optional[BVHTree]:
    if obj.type != "MESH" or obj.data is None or len(obj.data.polygons) == 0:
        return None
    eval_obj = obj.evaluated_get(depsgraph)
    mesh = eval_obj.to_mesh()
    try:
        if len(mesh.polygons) == 0:
            return None
        mesh.calc_loop_triangles()
        if len(mesh.loop_triangles) == 0:
            return None
        mw = eval_obj.matrix_world
        verts = [mw @ v.co for v in mesh.vertices]
        tris = [tuple(t.vertices) for t in mesh.loop_triangles]
        return BVHTree.FromPolygons(verts, tris)
    finally:
        eval_obj.to_mesh_clear()


def snap_object_to_surface(
    obj: bpy.types.Object,
    support_objs: Sequence[bpy.types.Object],
    z_offset: float = 0.0,
    max_drop: float = 2.0,
) -> bool:
    """Raycast downward from object's bottom-center footprint onto `support_objs` and ground cleanly."""
    if obj.type != "MESH" or not support_objs:
        return False
    depsgraph = bpy.context.evaluated_depsgraph_get()
    bmin, bmax = _world_bbox(obj)
    cx = (bmin.x + bmax.x) * 0.5
    cy = (bmin.y + bmax.y) * 0.5
    ray_start = Vector((cx, cy, bmax.z + 0.05))
    ray_dir = Vector((0.0, 0.0, -1.0))

    best_hit_z: Optional[float] = None
    best_dist = max_drop + (bmax.z - bmin.z) + 0.1
    for sup in support_objs:
        if sup == obj:
            continue
        bvh = _bvh_from_object(sup, depsgraph)
        if bvh is None:
            continue
        loc, _norm, _idx, dist = bvh.ray_cast(ray_start, ray_dir, best_dist)
        if loc is not None and dist < best_dist:
            best_dist = dist
            best_hit_z = loc.z

    if best_hit_z is None:
        return False
    delta_z = (best_hit_z + z_offset) - bmin.z
    obj.location.z += delta_z
    bpy.context.view_layer.update()
    return True


def clamp_object_inside_enclosure(
    obj: bpy.types.Object,
    bounds: Tuple[float, float, float, float, Optional[float], Optional[float]],
    margin: float = 0.005,
) -> int:
    """Clamp world-space vertices strictly inside (xmin, xmax, ymin, ymax, zmin, zmax) minus `margin`."""
    if obj.type != "MESH" or obj.data is None:
        return 0
    xmin, xmax, ymin, ymax, zmin, zmax = bounds
    xmin += margin
    xmax -= margin
    ymin += margin
    ymax -= margin
    if zmin is not None:
        zmin += margin
    if zmax is not None:
        zmax -= margin

    bpy.context.view_layer.update()
    mw = obj.matrix_world
    mwi = mw.inverted()
    moved = 0
    for v in obj.data.vertices:
        wp = mw @ v.co
        orig = wp.copy()
        if wp.x < xmin:
            wp.x = xmin
        elif wp.x > xmax:
            wp.x = xmax
        if wp.y < ymin:
            wp.y = ymin
        elif wp.y > ymax:
            wp.y = ymax
        if zmin is not None and wp.z < zmin:
            wp.z = zmin
        elif zmax is not None and wp.z > zmax:
            wp.z = zmax
        if wp != orig:
            v.co = mwi @ wp
            moved += 1
    if moved:
        obj.data.update()
    return moved


def separate_overlapping_objects(
    objs: Sequence[bpy.types.Object],
    min_gap: float = 0.002,
    max_iters: int = 30,
    lock_z: bool = True,
) -> int:
    """Iteratively push apart overlapping solid meshes using BVHTree overlap tests.

    Returns the number of pairwise overlaps remaining (0 means fully separated).
    """
    meshes = [o for o in objs if o.type == "MESH"]
    remaining = 0
    for _ in range(max_iters):
        bpy.context.view_layer.update()
        depsgraph = bpy.context.evaluated_depsgraph_get()
        bvhs = [(_bvh_from_object(o, depsgraph), _world_bbox(o)) for o in meshes]
        any_overlap = 0
        for i in range(len(meshes)):
            bvh_i, (min_i, max_i) = bvhs[i]
            if bvh_i is None:
                continue
            ci = (min_i + max_i) * 0.5
            for j in range(i + 1, len(meshes)):
                bvh_j, (min_j, max_j) = bvhs[j]
                if bvh_j is None:
                    continue
                if max_i.x < min_j.x or max_j.x < min_i.x or max_i.y < min_j.y or max_j.y < min_i.y or max_i.z < min_j.z or max_j.z < min_i.z:
                    continue
                pairs = bvh_i.overlap(bvh_j)
                if not pairs:
                    continue
                any_overlap += 1
                cj = (min_j + max_j) * 0.5
                diff = cj - ci
                if lock_z:
                    diff.z = 0.0
                if diff.length < 1e-6:
                    diff = Vector((1.0, 0.25, 0.0))
                push_dir = diff.normalized()
                step = min_gap + 0.004
                meshes[i].location -= push_dir * (step * 0.5)
                meshes[j].location += push_dir * (step * 0.5)
        remaining = any_overlap
        if remaining == 0:
            break
    bpy.context.view_layer.update()
    return remaining


def settle_props_rigidbody(
    scene: bpy.types.Scene,
    prop_objs: Iterable[bpy.types.Object],
    collider_objs: Iterable[bpy.types.Object],
    sim_frames: int = 45,
) -> None:
    """Drop and settle loose props onto static colliders with Blender Rigid Body physics, then bake static poses."""
    if scene.rigidbody_world is None:
        bpy.ops.rigidbody.world_add()
    rbw = scene.rigidbody_world
    rbw.substeps_per_frame = 10
    rbw.solver_iterations = 20

    prev_frame = scene.frame_current
    props = [o for o in prop_objs if o.type == "MESH"]
    colliders = [o for o in collider_objs if o.type == "MESH"]

    for c in colliders:
        bpy.context.view_layer.objects.active = c
        if c.rigid_body is None:
            bpy.ops.rigidbody.object_add(type="PASSIVE")
        c.rigid_body.collision_shape = "MESH"
        c.rigid_body.friction = 0.8
        c.rigid_body.restitution = 0.05

    for p in props:
        bpy.context.view_layer.objects.active = p
        if p.rigid_body is None:
            bpy.ops.rigidbody.object_add(type="ACTIVE")
        p.rigid_body.collision_shape = "CONVEX_HULL"
        p.rigid_body.friction = 0.75
        p.rigid_body.restitution = 0.05
        p.rigid_body.linear_damping = 0.35
        p.rigid_body.angular_damping = 0.5

    scene.frame_set(1)
    for f in range(1, sim_frames + 1):
        scene.frame_set(f)

    # Capture settled world transforms and strip rigid bodies
    depsgraph = bpy.context.evaluated_depsgraph_get()
    settled = {p.name: p.evaluated_get(depsgraph).matrix_world.copy() for p in props}
    for o in props + colliders:
        if o.rigid_body is not None:
            bpy.context.view_layer.objects.active = o
            bpy.ops.rigidbody.object_remove()
    for p in props:
        p.matrix_world = settled[p.name]
    scene.frame_set(prev_frame)
    bpy.context.view_layer.update()


def _iter_action_fcurves(anim_data: Optional[bpy.types.AnimData]) -> List[Any]:
    """Iterate F-Curves across both Blender 5.x layered action channelbags and legacy 4.x actions."""
    if anim_data is None or anim_data.action is None:
        return []
    action = anim_data.action
    result: List[Any] = []
    layers = getattr(action, "layers", None)
    if layers:
        for layer in layers:
            for strip in getattr(layer, "strips", []):
                for cb in getattr(strip, "channelbags", []):
                    result.extend(list(getattr(cb, "fcurves", [])))
    if not result:
        fcurves = getattr(action, "fcurves", None)
        if fcurves:
            result.extend(list(fcurves))
    return result


def animate_camera_smooth(
    cam_obj: bpy.types.Object,
    frame_start: int,
    frame_end: int,
    loc_start: Tuple[float, float, float],
    loc_end: Tuple[float, float, float],
    target_start: Tuple[float, float, float],
    target_end: Tuple[float, float, float],
    lens_start: float = 42.0,
    lens_end: float = 42.0,
    handle_type: str = "AUTO_CLAMPED",
) -> None:
    """Insert smooth eased Bezier keyframes for camera position, rotation-to-target, and focal zoom."""
    cam_data = cam_obj.data
    steps = [(frame_start, Vector(loc_start), Vector(target_start), lens_start)]
    if frame_end > frame_start:
        steps.append((frame_end, Vector(loc_end), Vector(target_end), lens_end))

    for frame, loc, tgt, lens in steps:
        cam_obj.location = loc
        direction = tgt - loc
        cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
        cam_data.lens = lens
        cam_obj.keyframe_insert(data_path="location", frame=frame)
        cam_obj.keyframe_insert(data_path="rotation_euler", frame=frame)
        cam_data.keyframe_insert(data_path="lens", frame=frame)

    # Set eased Bezier handles across Blender 4.x/5.x action API
    for anim in (cam_obj.animation_data, cam_data.animation_data):
        for fc in _iter_action_fcurves(anim):
            for kp in fc.keyframe_points:
                kp.interpolation = "BEZIER"
                kp.handle_left_type = handle_type
                kp.handle_right_type = handle_type
            fc.update()


def _parse_camera_waypoint(
    wp: Union[Dict[str, Any], Sequence[Any]]
) -> Tuple[int, Vector, Vector, float, bool]:
    """Normalize dict or tuple waypoint into (frame, loc_vec, target_vec, lens_mm, cut_before)."""
    if isinstance(wp, dict):
        frame = int(wp["frame"])
        loc = Vector(wp["loc"])
        target = Vector(wp["target"])
        lens_mm = float(wp.get("lens_mm", wp.get("lens", 42.0)))
        cut_before = bool(wp.get("cut_before", False))
        return frame, loc, target, lens_mm, cut_before
    if len(wp) == 3:
        frame, loc, target = wp
        return int(frame), Vector(loc), Vector(target), 42.0, False
    if len(wp) == 4:
        frame, loc, target, lens_mm = wp
        return int(frame), Vector(loc), Vector(target), float(lens_mm), False
    if len(wp) >= 5:
        frame, loc, target, lens_mm, cut_before = wp[:5]
        return int(frame), Vector(loc), Vector(target), float(lens_mm), bool(cut_before)
    raise ValueError(f"Unsupported waypoint format: {wp!r}")


def animate_camera_spline_path(
    cam_obj: bpy.types.Object,
    waypoints: Sequence[Union[Dict[str, Any], Sequence[Any]]],
    target_empty: Optional[bpy.types.Object] = None,
    handle_type: str = "AUTO_CLAMPED",
) -> bpy.types.Object:
    """Animate a continuous multi-waypoint spline camera glide with optional motivated CONSTANT cuts.

    Each waypoint may be:
      - dict:  {"frame": int, "loc": (x,y,z), "target": (x,y,z), "lens_mm": 42.0, "cut_before": False}
      - tuple: (frame, loc, target) | (frame, loc, target, lens_mm) | (frame, loc, target, lens_mm, cut_before)

    Creates/updates a tracked target Empty + `TRACK_TO` constraint (`-Z` forward, `Y` up) so camera
    aim stays locked smoothly onto the moving target without Euler gimbal flips. Sets eased Bezier
    `AUTO_CLAMPED` handles across Blender 4.x/5.x layered action channelbags, and inserts clean
    zero-overshoot `CONSTANT` step transitions immediately before any waypoint with `cut_before=True`.
    Returns the target Empty object.
    """
    if not waypoints:
        raise ValueError("waypoints must contain at least one waypoint")

    parsed = [_parse_camera_waypoint(wp) for wp in waypoints]
    parsed.sort(key=lambda item: item[0])

    # Create or reuse tracked target Empty
    if target_empty is None:
        tgt_name = f"{cam_obj.name}_Target"
        target_empty = bpy.data.objects.get(tgt_name)
        if target_empty is None:
            target_empty = bpy.data.objects.new(tgt_name, None)
            target_empty.empty_display_type = "PLAIN_AXES"
            target_empty.empty_display_size = 0.05
            if cam_obj.users_collection:
                cam_obj.users_collection[0].objects.link(target_empty)
            else:
                bpy.context.scene.collection.objects.link(target_empty)

    # Ensure single TRACK_TO constraint pointing at target_empty
    track_con = None
    for con in cam_obj.constraints:
        if con.type == "TRACK_TO" and con.name == "Sil3D_TrackTarget":
            track_con = con
            break
    if track_con is None:
        track_con = cam_obj.constraints.new(type="TRACK_TO")
        track_con.name = "Sil3D_TrackTarget"
    track_con.target = target_empty
    track_con.track_axis = "TRACK_NEGATIVE_Z"
    track_con.up_axis = "UP_Y"
    cam_obj.rotation_euler = (0.0, 0.0, 0.0)

    cam_data = cam_obj.data
    cut_frames = {frame for frame, _loc, _tgt, _lens, cut_before in parsed if cut_before}

    for frame, loc, target, lens_mm, _cut in parsed:
        cam_obj.location = loc
        cam_obj.keyframe_insert(data_path="location", frame=frame)
        target_empty.location = target
        target_empty.keyframe_insert(data_path="location", frame=frame)
        cam_data.lens = lens_mm
        cam_data.keyframe_insert(data_path="lens", frame=frame)

    # Apply smooth Bezier handles and isolate motivated CONSTANT cuts with zero handle bleed
    for anim in (cam_obj.animation_data, target_empty.animation_data, cam_data.animation_data):
        for fc in _iter_action_fcurves(anim):
            kps = fc.keyframe_points
            for kp in kps:
                kp.interpolation = "BEZIER"
                kp.handle_left_type = handle_type
                kp.handle_right_type = handle_type
            fc.update()

            n_kp = len(kps)
            for idx in range(1, n_kp):
                kp_curr = kps[idx]
                f_curr = int(round(kp_curr.co.x))
                if f_curr not in cut_frames:
                    continue
                kp_prev = kps[idx - 1]
                # Hold exact pre-cut value until f_curr, then hard-step onto kp_curr at f_curr
                kp_prev.interpolation = "CONSTANT"
                # Flatten incoming handle before cut so huge cut jump cannot distort approach curve
                if idx - 1 > 0:
                    dx_in = max(0.25, (kp_prev.co.x - kps[idx - 2].co.x) / 3.0)
                    kp_prev.handle_left_type = "FREE"
                    kp_prev.handle_left.x = kp_prev.co.x - dx_in
                    kp_prev.handle_left.y = kp_prev.co.y
                # Flatten outgoing handle after cut so pre-cut jump cannot cause post-cut overshoot
                kp_curr.handle_left_type = "FREE"
                kp_curr.handle_left.x = kp_curr.co.x
                kp_curr.handle_left.y = kp_curr.co.y
                if idx + 1 < n_kp:
                    dx_out = max(0.25, (kps[idx + 1].co.x - kp_curr.co.x) / 3.0)
                    kp_curr.handle_right_type = "FREE"
                    kp_curr.handle_right.x = kp_curr.co.x + dx_out
                    kp_curr.handle_right.y = kp_curr.co.y
            fc.update()

    bpy.context.view_layer.update()
    return target_empty
