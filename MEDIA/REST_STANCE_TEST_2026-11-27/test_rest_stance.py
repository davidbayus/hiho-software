"""Rest stance test (1.5.12): the "A-pose" choice now builds the HIHO stance, the T-pose is untouched.

Design: REST_STANCE_DESIGN_2026-11-27.md (with its Planner review). Work order: REST_STANCE_WORK_ORDER_2026-11-27.md.

Runs inside Blender (background, isolated config), same recipe as test_bind_two_takes.py:

    BLENDER_USER_RESOURCES=<tmpcfg> Blender --background --python-exit-code 1 --python test_rest_stance.py

Optional: HIHO_REST_BASELINE=<a json path>. If that file does not exist yet, this run WRITES the T-pose rest of the
build under test into it and stops (run it once that way under the PREVIOUS build). If it exists, the T-pose rest must
match it bone for bone. Without the variable that one comparison is skipped; every other check still runs.

Real takes are checked only where they are on this Mac and downloaded (never opened as iCloud placeholders).
"""
import json
import math
import os
import stat
import sys
import tempfile
from pathlib import Path

import bpy
from mathutils import Euler, Vector

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from synthetic_take import write_synthetic_take  # noqa: E402

ADDON = "bl_ext.user_default.hiho_mocap"
TABLE_JSON = HERE.parent / "REST_STANCE_TABLE_PLANNER_2026-11-27.json"
CAPTURES = Path(os.environ.get("HIHO_DATA_HOME", str(Path.home() / "Desktop" / "HIHO_ALL"))) / "HIHO_CAPTURES"
# measured by the planner on 2026-11-27 (Blender 5.2 LTS and 5.3, identical): take -> (hip height m, toe mm R/L, heel mm R/L)
REAL_TAKES = {
    "2026-11-25_15-19-23": (0.80545, (-0.9, 4.0), (-2.2, 2.2)),
    "2026-09-19_16-06-36": (0.81695, (4.7, 15.6), (-5.5, 5.5)),
}
NEEDED = ("mediapipe_body_3d_xyz.npy", "mediapipe_right_hand_3d_xyz.npy", "mediapipe_left_hand_3d_xyz.npy",
          "raw_data/mediapipe_3dData_numFrames_numTrackedPoints_reprojectionError.npy")


def _local(path: Path) -> bool:
    """True when the file is really on this disk (not an iCloud placeholder)."""
    try:
        st = os.stat(path)
    except OSError:
        return False
    return not (getattr(st, "st_flags", 0) & getattr(stat, "SF_DATALESS", 0x40000000))


def _zdir(rot):
    return Euler(rot, "XYZ").to_matrix() @ Vector((0.0, 0.0, 1.0))


def _rest(rig):
    return {b.name: (b.head_local.copy(), b.tail_local.copy(), b.matrix_local.to_3x3().copy()) for b in rig.data.bones}


def _angles(B, side="R"):
    v = lambda n: B[n][1] - B[n][0]
    u, f, t, s = v(f"upper_arm.{side}"), v(f"forearm.{side}"), v(f"thigh.{side}"), v(f"shin.{side}")
    w = B[f"hand.{side}"][0]
    n = (B[f"palm.01.{side}"][1] - w).cross(B[f"palm.04.{side}"][1] - w).normalized()
    return (math.degrees(math.atan2(-u.z, math.hypot(u.x, u.y))), math.degrees(u.angle(f)),
            math.degrees(t.angle(s)), abs(n.z))


def _spawn(body_npy):
    bpy.context.scene.hiho_mocap.last_processed_path = str(body_npy)
    assert bpy.ops.hiho_mocap.spawn_rig() == {'FINISHED'}, "Spawn Rig did not finish"
    name = Path(body_npy).parent.parent.name
    rig = bpy.data.objects.get(f"HIHO_MOCAP_Rig_{name}")
    skelly = bpy.data.objects.get(f"HIHO_MOCAP_Skelly_{name}")
    assert rig is not None and skelly is not None, "rig or skelly missing after Spawn Rig"
    return rig, skelly


def main() -> None:
    bpy.ops.preferences.addon_enable(module=ADDON)
    from bl_ext.user_default.hiho_mocap.core import build_rig, bind_to_rig
    from bl_ext.user_default.hiho_mocap.core.topology import BONE_HEAD_TAIL_MAP
    prefs = bpy.context.preferences.addons[ADDON].preferences
    baseline = os.environ.get("HIHO_REST_BASELINE", "")

    tmp = Path(tempfile.mkdtemp())
    body = write_synthetic_take(str(tmp / "take_S"))
    take = str(tmp / "take_S")

    # ---- T-pose first: it must be exactly what the previous build made ----
    prefs.rest_pose = 'TPOSE'
    rig_t, _ = _spawn(body)
    BT = _rest(rig_t)
    dump = {n: [list(h), list(t), [list(r) for r in m]] for n, (h, t, m) in BT.items()}
    if baseline and not os.path.exists(baseline):
        json.dump(dump, open(baseline, "w"))
        prefs.rest_pose = 'APOSE'
        print(f"BASELINE WRITTEN  T-pose rest of this build -> {baseline}  (run again under the new build)")
        return
    assert abs(_angles(BT)[0]) < 0.01, "T-pose arms are not horizontal"
    L = build_rig.measure_bone_lengths(take)
    upstream = (math.sin(math.radians(23)) * (L["foot.R"] + L["foot.L"]) / 2
                + (L["shin.R"] + L["shin.L"]) / 2 + (L["thigh.R"] + L["thigh.L"]) / 2)
    assert abs(BT["pelvis"][0].z - upstream) < 1e-6, "T-pose hip height is no longer upstream's straight-leg sum"
    for n, (rot, _roll) in build_rig._TPOSE.items():
        d = (BT[n][1] - BT[n][0]).normalized()
        assert math.degrees(d.angle(_zdir(rot))) < 0.01, f"T-pose bone {n} points the wrong way"
    print("PASS  T-pose: arms level, upstream's hip height, 63 directions from the T table")
    if baseline:
        old = json.load(open(baseline))
        worst = 0.0
        for n in dump:
            for a, b in zip(dump[n][:2], old[n][:2]):
                worst = max(worst, max(abs(x - y) for x, y in zip(a, b)))
            for ra, rb in zip(dump[n][2], old[n][2]):
                worst = max(worst, max(abs(x - y) for x, y in zip(ra, rb)))
        assert worst < 1e-7, f"T-pose differs from the previous build by {worst}"
        print(f"PASS  T-pose rest identical to the previous build (largest difference {worst:.1e})")
    else:
        print("SKIP  T-pose vs previous build (set HIHO_REST_BASELINE to run it)")

    # ---- the table in the code is the table in the file ----
    prefs.rest_pose = 'APOSE'
    assert build_rig._REST_POSES["APOSE"] is build_rig._STANCE and build_rig._REST_POSES["TPOSE"] is build_rig._TPOSE
    assert build_rig.rest_pose_table() is build_rig._STANCE, "the A-pose preference does not give the stance"
    J = json.load(open(TABLE_JSON))["table"]
    for n, (rot, roll) in J.items():
        crot, croll = build_rig._STANCE[n]
        assert max(abs(math.radians(a) - b) for a, b in zip(rot, crot)) < 1e-9 and abs(math.radians(roll) - croll) < 1e-9, \
            f"code table differs from {TABLE_JSON.name} at {n}"
    for n in build_rig._STANCE:
        if n not in J:
            assert build_rig._STANCE[n] == build_rig._APOSE_UPSTREAM[n], f"{n} should keep upstream's entry"
    print(f"PASS  code table == {TABLE_JSON.name} ({len(J)} bones), the other {63 - len(J)} keep upstream's entry")

    # ---- the stance on the synthetic take, through the real button ----
    rig, skelly = _spawn(body)
    B = _rest(rig)
    assert len(B) == 63, f"{len(B)} bones, expected 63"
    ncon = sum(1 for pb in rig.pose.bones for c in pb.constraints if c.name.startswith("HIHO_"))
    assert ncon == 77, f"{ncon} HIHO constraints, expected 77"
    for side in "RL":
        arm, elbow, knee, palm = _angles(B, side)
        assert abs(arm - 21.14) < 0.05 and abs(elbow - 11.83) < 0.05 and abs(knee - 7.05) < 0.05 and palm > 0.98, \
            f"stance angles off on side {side}: arm {arm:.2f} elbow {elbow:.2f} knee {knee:.2f} palm {palm:.3f}"
    low = [min(B[f"foot.{s}"][1].z, B[f"heel.02.{s}"][1].z) for s in "RL"]
    assert abs(sum(low) / 2) < 1e-4, f"feet are not on the floor: lowest points {low}"
    print("PASS  stance: arm 21.1, elbow 11.8, knee 7.1, palm flat, 63 bones, 77 constraints, feet on the floor")

    # ---- stand exactly in the rest pose: no bone may turn ----
    bpy.ops.wm.read_homefile(use_empty=True)
    bpy.ops.preferences.addon_enable(module=ADDON)
    rig = build_rig.build_freemocap_armature(take, "selftest")
    B = _rest(rig)
    pos = {}
    for bone, (h, t) in BONE_HEAD_TAIL_MAP.items():
        pos.setdefault(h, B[bone][0])
        pos[t] = B[bone][1]
    root = bpy.data.objects.new("root", None)
    bpy.context.collection.objects.link(root)
    for lm, p in pos.items():
        e = bpy.data.objects.new(f"hiho_{lm}", None)
        e.location = p
        e.parent = root
        bpy.context.collection.objects.link(e)
    bound, skipped = bind_to_rig.apply_constraints(rig, root)
    assert len(bound) == 63 and not skipped, f"bound {len(bound)}, skipped {skipped}"
    bpy.context.view_layer.update()
    rig_e = rig.evaluated_get(bpy.context.evaluated_depsgraph_get())
    turned = {pb.name: math.degrees((pb.bone.matrix_local.to_3x3().inverted() @ pb.matrix.to_3x3()).to_quaternion().angle)
              for pb in rig_e.pose.bones}
    worst = max(turned, key=turned.get)
    assert turned[worst] < 0.05, f"standing in the rest pose turns {worst} by {turned[worst]:.2f} degrees"
    print(f"PASS  standing in the rest pose turns no bone (worst {turned[worst]:.3f} degrees, {worst})")

    # ---- real takes, where they are on this Mac ----
    for name, (hip, toes, heels) in REAL_TAKES.items():
        folder = CAPTURES / name
        if not all(_local(folder / "output_data" / f) for f in NEEDED):
            print(f"SKIP  real take {name}: not on this Mac (or still in iCloud)")
            continue
        bpy.ops.wm.read_homefile(use_empty=True)
        bpy.ops.preferences.addon_enable(module=ADDON)
        rig, skelly = _spawn(folder / "output_data" / "mediapipe_body_3d_xyz.npy")
        B = _rest(rig)
        assert abs(B["pelvis"][0].z - hip) < 2e-4, f"{name}: hip height {B['pelvis'][0].z:.5f}, measured {hip}"
        for i, s in enumerate("RL"):
            assert abs(B[f"foot.{s}"][1].z * 1000 - toes[i]) < 0.3 and abs(B[f"heel.02.{s}"][1].z * 1000 - heels[i]) < 0.3, \
                f"{name}: foot {s} toe {B[f'foot.{s}'][1].z * 1000:.1f} heel {B[f'heel.02.{s}'][1].z * 1000:.1f} mm"
        # same take on upstream's A-pose table, under the same dots: every bone must point the same way
        keep = build_rig.rest_pose_table
        build_rig.rest_pose_table = lambda: build_rig._APOSE_UPSTREAM
        try:
            ref = build_rig.build_freemocap_armature(str(folder), "upstream_A", parent_object=skelly)
        finally:
            build_rig.rest_pose_table = keep
        bind_to_rig.apply_constraints(ref, skelly)
        scene = bpy.context.scene
        worst_dir = worst_aim = worst_hand = 0.0
        for f in range(scene.frame_start, scene.frame_end + 1, 30):
            scene.frame_set(f)
            for pb in rig.pose.bones:
                y = pb.matrix.col[1].xyz
                worst_dir = max(worst_dir, math.degrees(y.angle(ref.pose.bones[pb.name].matrix.col[1].xyz)))
                for c in pb.constraints:
                    if c.type == 'DAMPED_TRACK':
                        d = c.target.matrix_world.translation - (rig.matrix_world @ pb.matrix).translation
                        if d.length > 1e-6:
                            worst_aim = max(worst_aim, math.degrees((rig.matrix_world.to_3x3() @ y).angle(d)))
            for s in "RL":
                a, b = rig.pose.bones[f"hand.{s}"].matrix.col[0].xyz, ref.pose.bones[f"hand.{s}"].matrix.col[0].xyz
                worst_hand = max(worst_hand, math.degrees(a.angle(b)))
        assert worst_dir < 0.5, f"{name}: a bone points {worst_dir:.2f} degrees away from the upstream-A build"
        assert worst_aim < 0.05, f"{name}: a bone misses its target by {worst_aim:.2f} degrees"
        assert worst_hand < 0.5, f"{name}: the hand's world orientation changed by {worst_hand:.2f} degrees"
        print(f"PASS  real take {name}: hip {hip} m, feet as measured, 120 frames: directions within {worst_dir:.2f}, "
              f"aim within {worst_aim:.3f}, hand orientation within {worst_hand:.2f} degrees of the upstream-A build")

    print("\nALL REST STANCE TESTS PASSED")


main()
