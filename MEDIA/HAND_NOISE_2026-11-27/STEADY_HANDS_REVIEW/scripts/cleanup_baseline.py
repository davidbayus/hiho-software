"""Cleanup slot baseline (Fable review 2026-11-27): what Lock Feet / Unlock Feet do TODAY, as fingerprints.

Runs the add-on's own operators from the tree (not an install), headless, on one take. Nothing is saved.
  Blender --background --factory-startup --python cleanup_baseline.py -- <take folder> [more take folders]
Run it BEFORE touching operators/lock_feet.py and keep the output; after the shared store is built the same run
must print the same fingerprints (on the same computer and Blender).
"""
import hashlib, json, os, sys, time
import bpy
import numpy as np
SOFTWARE = "/Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE"
sys.path.insert(0, SOFTWARE)
import HIHO_MOCAP
HIHO_MOCAP.register()
from HIHO_MOCAP.operators import STATE
from HIHO_MOCAP.operators import lock_feet as LF
from HIHO_MOCAP.core.loader import load_aligned_data, fill_untracked_frames, MEDIAPIPE_RIGHT_HAND_LANDMARK_NAMES

def markers(root):
    g = LF._gather_markers(root)
    return {k: v["array"].copy() for k, v in g.items()}
def fp(m):
    h = hashlib.blake2b(digest_size=8)
    for k in sorted(m):
        h.update(k.encode()); h.update(np.ascontiguousarray(m[k], dtype=np.float32).tobytes())
    return h.hexdigest()
out = {"blender": bpy.app.version_string, "addon": ".".join(str(v) for v in HIHO_MOCAP.bl_info["version"]), "takes": {}}
for take in sys.argv[sys.argv.index("--") + 1:]:
    t0 = time.time()
    scene = bpy.context.scene
    scene.hiho_mocap.last_processed_path = os.path.join(take, "output_data", "mediapipe_body_3d_xyz.npy")
    r = {"spawn": sorted(bpy.ops.hiho_mocap.spawn_rig())}
    root = LF._find_skelly_root(bpy.context)
    raw = markers(root)
    r["markers"] = len(raw); r["frames"] = int(next(iter(raw.values())).shape[1]); r["fps"] = scene.render.fps
    r["raw"] = fp(raw)
    d = load_aligned_data(take)
    hand = np.stack([raw[n].T for n in MEDIAPIPE_RIGHT_HAND_LANDMARK_NAMES], 1)
    r["empties_equal_loader_right_hand_mm_max"] = round(float(np.abs(hand - d["right_hand"].astype(np.float64)).max() * 1000), 6)
    r["hand_wrist_on_body_wrist_mm_max"] = round(float(np.abs(raw["right_hand_wrist"] - raw["right_wrist"]).max() * 1000), 6)
    r["lock_default"] = [sorted(bpy.ops.hiho_mocap.lock_feet()), fp(markers(root)), STATE.get("status_text", "")[:60]]
    changed = [k for k, v in markers(root).items() if not np.array_equal(v.astype(np.float32), raw[k].astype(np.float32))]
    r["lock_default_markers_changed"] = len(changed)
    r["lock_default_hand_points_changed"] = sum(1 for k in changed if "_hand_" in k)
    r["unlock"] = [sorted(bpy.ops.hiho_mocap.unlock_feet()), fp(markers(root))]
    try:
        r["unlock_again"] = sorted(bpy.ops.hiho_mocap.unlock_feet())
    except RuntimeError as exc:                      # a reported ERROR arrives here as an exception
        r["unlock_again"] = "refused: " + str(exc).strip()[:60]
    r["lock_contact_0.03"] = [sorted(bpy.ops.hiho_mocap.lock_feet(contact_height=0.03)), fp(markers(root))]
    r["lock_default_again"] = [sorted(bpy.ops.hiho_mocap.lock_feet()), fp(markers(root))]
    r["unlock_last"] = [sorted(bpy.ops.hiho_mocap.unlock_feet()), fp(markers(root))]
    r["seconds"] = round(time.time() - t0, 1)
    out["takes"][os.path.basename(take)] = r
print("BASELINE_JSON_START"); print(json.dumps(out, indent=1)); print("BASELINE_JSON_END")
