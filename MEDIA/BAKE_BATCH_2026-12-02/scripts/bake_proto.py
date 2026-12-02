"""Planner's scratch prototype (Fable, 2026-12-02): Bake that reads first, then writes every key in one batch.

Not add-on code. It exists to prove, before any design is signed, that a batch write gives the SAME
curves as 1.5.14's Bake (one keyframe_insert per bone per frame), and to time both.

Three pieces, the shape the add-on would get:
  read_pose(arm, scn, frame)            one frame of pass 1 (the part a modal operator runs in chunks)
  decompose(arm, pose_bones, samples)   matrices -> the bones' own location / rotation / scale numbers
  write_keys(arm, pose_bones, frames, channels)   every key, one batch per curve
"""
import numpy as np


def read_pose(arm, scn, frame, pose_bones):
    scn.frame_set(frame)
    return [arm.convert_space(pose_bone=pb, matrix=pb.matrix, from_space='POSE', to_space='LOCAL')
            for pb in pose_bones]


def decompose(pose_bones, samples):
    """Let Blender itself split each matrix, exactly as `pb.matrix_basis = m` does in 1.5.14's pass 2.
    Returns per bone a list of (data_path_suffix, array (frames, n))."""
    n = len(samples)
    out = []
    for b, pb in enumerate(pose_bones):
        quat = pb.rotation_mode == 'QUATERNION'
        loc = np.empty((n, 3)); rot = np.empty((n, 4 if quat else 3)); scl = np.empty((n, 3))
        for i in range(n):
            pb.matrix_basis = samples[i][b]
            loc[i] = pb.location
            rot[i] = pb.rotation_quaternion if quat else pb.rotation_euler
            scl[i] = pb.scale
        out.append([("location", loc), ("rotation_quaternion" if quat else "rotation_euler", rot), ("scale", scl)])
    return out


def write_keys(arm, pose_bones, frames, channels):
    """One batch per curve. A curve that already has keys takes Blender's own replace path instead."""
    import bpy
    ad = arm.animation_data or arm.animation_data_create()
    if ad.action is None:
        ad.action = bpy.data.actions.new(f"{arm.name}Action")
    action = ad.action
    n = len(frames)
    fr = np.asarray(frames, dtype=np.float64)
    fast = slow = 0
    for pb, chans in zip(pose_bones, channels):
        base = pb.path_from_id()
        for suffix, arr in chans:
            for idx in range(arr.shape[1]):
                fc = action.fcurve_ensure_for_datablock(arm, f"{base}.{suffix}", index=idx, group_name=pb.name)
                if len(fc.keyframe_points) == 0:
                    fc.keyframe_points.add(count=n)
                    co = np.empty(2 * n)
                    co[0::2] = fr; co[1::2] = arr[:, idx]
                    fc.keyframe_points.foreach_set("co", co)
                    fast += 1
                else:
                    kp = fc.keyframe_points
                    for i in range(n):
                        kp.insert(frames[i], float(arr[i, idx]), options={'FAST'})
                    slow += 1
                fc.update()
    # leave the bones on the last frame's pose, as 1.5.14's pass 2 does before it restores the frame
    return action, fast, slow
