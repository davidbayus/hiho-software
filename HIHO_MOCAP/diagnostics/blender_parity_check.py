"""HIHO MOCAP: Blender-build parity check on REAL data (written 2026-10-24 for the 5.3 beta).

Runs inside headless Blender with the hiho_mocap extension installed in the config it is
given: Spawn Rig on a processed take, optionally Bake + Save Out FBX, and writes the numbers
(bones, constraints, empties, fcurves, keyframes, a keyframe-value hash, a mid-take pose
sample, baked key count, FBX size) to a JSON file. Run it once per Blender build and diff
the JSONs: identical numbers = the build did not change what HIHO produces.

    HIHO_TAKE=~/Desktop/HIHO_ALL/HIHO_CAPTURES/<take> HIHO_OUT=/tmp/real53.json HIHO_BAKE=0 \
    BLENDER_USER_RESOURCES=<cfg with hiho_mocap in extensions/user_default> \
    "/Applications/Blender 5.3 Beta.app/Contents/MacOS/Blender" --background --python-exit-code 1 \
    --python diagnostics/blender_parity_check.py

HIHO_BAKE=1 adds Bake + Save Out (needs HIHO_EXPORT_DIR). The 5 s smoke take
HIHO_CAPTURES/TEST_151_SMOKE5S_safe_to_delete is the quick one for the bake leg.
10-24 reference: 5.2.0 LTS and 5.3.0 Beta identical on take 2026-10-02_15-27-28 (63 bones,
77 constraints, 874,800 keys) and on the smoke take (bake 189,000 keys, FBX 26,166,268 bytes).
"""
import bpy, os, json, hashlib
import numpy as np
ADDON = "bl_ext.user_default.hiho_mocap"
TAKE = os.environ["HIHO_TAKE"]; OUT = os.environ["HIHO_OUT"]
DO_BAKE = os.environ.get("HIHO_BAKE") == "1"
res = {"blender": bpy.app.version_string, "take": os.path.basename(TAKE)}
bpy.ops.preferences.addon_enable(module=ADDON)
od = os.path.join(TAKE, "output_data")
req = ["mediapipe_body_3d_xyz.npy", "mediapipe_right_hand_3d_xyz.npy", "mediapipe_left_hand_3d_xyz.npy",
       os.path.join("raw_data", "mediapipe_3dData_numFrames_numTrackedPoints_reprojectionError.npy")]
res["required_present"] = all(os.path.exists(os.path.join(od, r)) for r in req)
s = bpy.context.scene.hiho_mocap
s.last_processed_path = os.path.join(od, "mediapipe_body_3d_xyz.npy")
res["spawn"] = list(bpy.ops.hiho_mocap.spawn_rig())
name = os.path.basename(os.path.normpath(TAKE))
rig = bpy.data.objects.get(f"HIHO_MOCAP_Rig_{name}"); sk = bpy.data.objects.get(f"HIHO_MOCAP_Skelly_{name}")
res["rig_found"] = rig is not None; res["skelly_found"] = sk is not None
sc = bpy.context.scene
res["frame_range"] = [sc.frame_start, sc.frame_end]; res["fps"] = sc.render.fps / sc.render.fps_base
if rig:
    res["bones"] = len(rig.pose.bones)
    res["hiho_constraints"] = sum(1 for pb in rig.pose.bones for c in pb.constraints if c.name.startswith("HIHO_"))
if sk:
    emp = list(sk.children_recursive); res["empties"] = len(emp)
    nfc = nkp = 0; h = hashlib.sha256()
    for o in emp:
        ad = o.animation_data
        if not ad or not ad.action: continue
        for layer in ad.action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for fc in bag.fcurves:
                        nfc += 1; n = len(fc.keyframe_points); nkp += n
                        co = np.empty(2 * n, dtype=np.float32); fc.keyframe_points.foreach_get("co", co)
                        h.update(np.round(co, 3).tobytes())
    res["fcurves"] = nfc; res["keyframes"] = nkp; res["key_hash"] = h.hexdigest()[:16]
if rig:
    mid = (sc.frame_start + sc.frame_end) // 2; sc.frame_set(mid); bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get(); rig_e = rig.evaluated_get(dg)
    res["pose_sample_frame"] = mid
    res["pose_sample"] = {pb.name: [round(v, 3) for v in (rig_e.matrix_world @ pb.head)] for pb in list(rig_e.pose.bones)[:8]}
if DO_BAKE and rig:
    for o in bpy.context.view_layer.objects: o.select_set(False)
    rig.select_set(True); bpy.context.view_layer.objects.active = rig
    try:
        res["bake_poll"] = bpy.ops.hiho_mocap.bake_animation.poll()
        res["bake"] = list(bpy.ops.hiho_mocap.bake_animation())
        ad = rig.animation_data
        res["rig_action_after_bake"] = ad.action.name if ad and ad.action else None
        res["constraints_after_bake"] = sum(1 for pb in rig.pose.bones for c in pb.constraints if c.name.startswith("HIHO_"))
        res["nla_tracks"] = len(ad.nla_tracks) if ad else None
        act = None
        if ad:
            act = ad.action
            if act is None and ad.nla_tracks:
                strips = [st for tr in ad.nla_tracks for st in tr.strips]; act = strips[0].action if strips else None
        if act:
            res["baked_action"] = act.name
            res["baked_keys"] = sum(len(fc.keyframe_points) for layer in act.layers for strip in layer.strips for bag in strip.channelbags for fc in bag.fcurves)
    except Exception as e:
        res["bake_error"] = repr(e)
    try:
        fp = os.path.join(os.environ["HIHO_EXPORT_DIR"], f"{name}_{bpy.app.version_string.split()[0].replace('.', '')}.fbx")
        s.export_format = 'FBX'
        res["saveout_poll"] = bpy.ops.hiho_mocap.save_out.poll()
        res["saveout"] = list(bpy.ops.hiho_mocap.save_out(filepath=fp))
        res["fbx_bytes"] = os.path.getsize(fp) if os.path.exists(fp) else 0
    except Exception as e:
        res["saveout_error"] = repr(e)
json.dump(res, open(OUT, "w"), indent=1)
print("RESULT_JSON_WRITTEN", OUT)
