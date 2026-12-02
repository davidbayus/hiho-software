"""Planner's experiment (Fable, 2026-12-02): old Bake against the batch prototype, same take, same frames.
  Blender --background --factory-startup --python bake_exp.py -- <mode> <take> <frames> <out.npz>
mode: old | new | old2 (bake twice) | new2 (bake twice) | time (timings only, full range)
Runs the add-on from the TREE. Nothing is saved to the take or the project.
"""
import json, os, sys, time
import bpy
import numpy as np
SW = os.environ.get("HIHO_TREE_PARENT", "/Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE")   # the folder that holds HIHO_MOCAP
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(1, SW)
import HIHO_MOCAP
HIHO_MOCAP.register()
from HIHO_MOCAP.core.bind_to_rig import clear_hiho_constraints
from HIHO_MOCAP.operators.bake_animation import _quaternion_continuity_pass, _iter_fcurves
import bake_proto as P

args = sys.argv[sys.argv.index("--") + 1:]
mode, take, nfr, out = args[:4]
nfr = int(nfr)
if "prefs" in args[4:]:
    e = bpy.context.preferences.edit
    e.keyframe_new_interpolation_type = 'LINEAR'; e.keyframe_new_handle_type = 'VECTOR'; e.fcurve_new_auto_smoothing = 'NONE'
scn = bpy.context.scene
scn.hiho_mocap.last_processed_path = os.path.join(take, "output_data", "mediapipe_body_3d_xyz.npy")
T = {}
t0 = time.time(); bpy.ops.hiho_mocap.spawn_rig(); T["spawn_rig_s"] = round(time.time() - t0, 2)
name = os.path.basename(take)
arm = bpy.data.objects["HIHO_MOCAP_Rig_" + name]
bpy.context.view_layer.objects.active = arm; arm.select_set(True)
if nfr > 0:
    scn.frame_end = scn.frame_start + nfr - 1
f0, f1 = scn.frame_start, scn.frame_end
T["frames"] = f1 - f0 + 1; T["bones"] = len(arm.pose.bones)


def new_bake():
    frame_before = scn.frame_current
    pbs = list(arm.pose.bones)
    frames = list(range(f0, f1 + 1))
    t = time.time(); samples = [P.read_pose(arm, scn, f, pbs) for f in frames]; T.setdefault("new_read_s", []).append(round(time.time() - t, 2))
    cc = clear_hiho_constraints(arm)
    t = time.time(); chans = P.decompose(pbs, samples); T.setdefault("new_decompose_s", []).append(round(time.time() - t, 2))
    t = time.time(); action, fast, slow = P.write_keys(arm, pbs, frames, chans); T.setdefault("new_write_s", []).append(round(time.time() - t, 2))
    action.name = f"{arm.name}_baked"
    t = time.time(); T.setdefault("respelled", []).append(_quaternion_continuity_pass(action)); T.setdefault("new_continuity_s", []).append(round(time.time() - t, 2))
    scn.frame_set(frame_before)
    T.setdefault("curves_fast_slow", []).append([fast, slow]); T.setdefault("constraints_removed", []).append(cc)


def old_bake():
    t = time.time(); r = bpy.ops.hiho_mocap.bake_animation(); T.setdefault("old_bake_s", []).append(round(time.time() - t, 2))


if mode == "time":
    new_bake()
else:
    bake = old_bake if mode.startswith("old") else new_bake
    if mode.endswith("p"):            # overlapping ranges: frames 1-200, then 101-300
        scn.frame_end = f0 + 199; f1 = scn.frame_end; bake()
        scn.frame_start = f0 + 100; scn.frame_end = f0 + 299; f0, f1 = scn.frame_start, scn.frame_end; bake()
    else:
        for _ in range(2 if mode.endswith("2") else 1):
            bake()

action = arm.animation_data.action
dump = {}
meta = {"action": action.name, "slot": arm.animation_data.action_slot.identifier if arm.animation_data.action_slot else None,
        "layers": len(action.layers), "strips": [s.type for l in action.layers for s in l.strips], "curves": 0,
        "constraints_left": sum(1 for pb in arm.pose.bones for c in pb.constraints if c.name.startswith("HIHO_")),
        "frame_current": scn.frame_current, "order": []}
for fc in _iter_fcurves(action):
    key = f"{fc.data_path}[{fc.array_index}]"
    n = len(fc.keyframe_points)
    co = np.empty(2 * n); hl = np.empty(2 * n); hr = np.empty(2 * n)
    fc.keyframe_points.foreach_get("co", co); fc.keyframe_points.foreach_get("handle_left", hl); fc.keyframe_points.foreach_get("handle_right", hr)
    dump[key + "|co"] = co; dump[key + "|hl"] = hl; dump[key + "|hr"] = hr
    kinds = sorted({(k.interpolation, k.handle_left_type, k.handle_right_type, k.type, k.easing) for k in fc.keyframe_points})
    meta["order"].append([key, fc.group.name if fc.group else None, n, fc.auto_smoothing, fc.extrapolation, [list(k) for k in kinds], fc.mute, fc.lock])
    meta["curves"] += 1
# the pose the rig shows after the bake, at three frames (what the student sees)
poses = {}
for f in (f0, (f0 + f1) // 2, f1):
    scn.frame_set(f)
    poses[str(f)] = np.array([np.array(pb.matrix) for pb in arm.pose.bones])
scn.frame_set(meta["frame_current"])
np.savez_compressed(out, **dump, **{"pose_" + k: v for k, v in poses.items()})
json.dump({"meta": meta, "timings": T, "mode": mode, "blender": bpy.app.version_string}, open(out + ".json", "w"), indent=1)
if "export" in args[4:]:
    for fmt in ("FBX", "GLB", "BLEND"):
        scn.hiho_mocap.export_format = fmt
        bpy.context.view_layer.objects.active = arm; arm.select_set(True)
        t = time.time()
        try:
            r = bpy.ops.hiho_mocap.save_out(filepath=out + "_export_" + fmt)
            T["save_out_" + fmt + "_s"] = round(time.time() - t, 2)
        except Exception as exc:
            T["save_out_" + fmt + "_s"] = "failed: " + str(exc)[:80]
print("EXP", mode, json.dumps(T))
