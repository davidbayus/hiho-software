"""After the 1.5.12 edits: check the add-on TREE (not an installed copy) with factory settings.
  Blender --background --factory-startup --python-exit-code 1 --python tree_check.py -- <SOFTWARE folder>
Builds the stance and the T-pose on the two reference takes (where they are on this Mac) and compares with the numbers
the planner measured on 2026-11-27. No preferences are involved here (the add-on is not registered): the default must
be the stance. The preference path is covered by MOCAP_CALIBRATION_FILES/test_rest_stance.py."""
import math, os, stat, sys
import bpy

SOFTWARE = sys.argv[sys.argv.index("--") + 1]
sys.path.insert(0, SOFTWARE)
from HIHO_MOCAP.core import build_rig  # noqa: E402

CAPTURES = os.path.expanduser("~/Desktop/HIHO_ALL/HIHO_CAPTURES")
GOLD = {"2026-11-25_15-19-23": {"T_hip": 0.83637, "hip": 0.80545, "toe": (-0.9, 4.0), "heel": (-2.2, 2.2)},
        "2026-09-19_16-06-36": {"T_hip": 0.84047, "hip": 0.81695, "toe": (4.7, 15.6), "heel": (-5.5, 5.5)}}
NEEDED = ("mediapipe_body_3d_xyz.npy", "mediapipe_right_hand_3d_xyz.npy", "mediapipe_left_hand_3d_xyz.npy",
          "raw_data/mediapipe_3dData_numFrames_numTrackedPoints_reprojectionError.npy")
local = lambda p: os.path.exists(p) and not (os.stat(p).st_flags & getattr(stat, "SF_DATALESS", 0x40000000))
assert build_rig.rest_pose_table() is build_rig._STANCE, "the default rest pose is not the stance"
ran = 0
for name, g in GOLD.items():
    take = os.path.join(CAPTURES, name)
    if not all(local(os.path.join(take, "output_data", f)) for f in NEEDED):
        print(f"SKIP  {name}: not on this Mac (or still in iCloud)")
        continue
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rig = build_rig.build_freemocap_armature(take, "stance")
    B = {b.name: (b.head_local.copy(), b.tail_local.copy()) for b in rig.data.bones}
    v = lambda n: B[n][1] - B[n][0]
    u, f = v("upper_arm.R"), v("forearm.R")
    arm = math.degrees(math.atan2(-u.z, math.hypot(u.x, u.y)))
    elbow, knee = math.degrees(u.angle(f)), math.degrees(v("thigh.R").angle(v("shin.R")))
    hip = B["pelvis"][0].z
    toe = [B[f"foot.{s}"][1].z * 1000 for s in "RL"]
    heel = [B[f"heel.02.{s}"][1].z * 1000 for s in "RL"]
    keep = build_rig.rest_pose_table
    build_rig.rest_pose_table = lambda: build_rig._TPOSE
    try:
        t_hip = build_rig.build_freemocap_armature(take, "tpose").data.bones["pelvis"].head_local.z
    finally:
        build_rig.rest_pose_table = keep
    print(f"{name}: bones {len(B)}  arm {arm:.2f}  elbow {elbow:.2f}  knee {knee:.2f}  hip {hip:.5f} m  "
          f"toe mm {toe[0]:.1f}/{toe[1]:.1f}  heel mm {heel[0]:.1f}/{heel[1]:.1f}  T-pose hip {t_hip:.5f} m")
    assert len(B) == 63 and abs(arm - 21.14) < 0.05 and abs(elbow - 11.83) < 0.05 and abs(knee - 7.05) < 0.05
    assert abs(hip - g["hip"]) < 2e-4 and abs(t_hip - g["T_hip"]) < 2e-5, "hip height differs from the measured value"
    assert all(abs(a - b) < 0.3 for a, b in zip(toe + heel, g["toe"] + g["heel"])), "feet differ from the measured values"
    ran += 1
print(f"TREE CHECK PASSED on {ran} take(s)" if ran else "TREE CHECK: no reference take on this Mac, nothing compared")
