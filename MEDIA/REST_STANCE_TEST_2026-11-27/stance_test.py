"""David's test (2026-11-27): run the new rest stance on a real take WITHOUT changing the add-on.

build_rig.py is read from SOFTWARE, the 1.5.12 work order's text edits are applied to it IN MEMORY, and the rig is built
and bound exactly the way the Spawn Rig button does it (same functions, same order). Compared against today's 1.5.11
build of the same take, every frame.

  Blender --background --factory-startup --python stance_test.py -- <take folder> <out.json> [save.blend]
"""
import json, math, os, sys, types
import bpy
import numpy as np
from mathutils import Euler, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import edits_1512 as E  # noqa

args = sys.argv[sys.argv.index("--") + 1:]
TAKE, OUT = args[0], args[1]
SAVE = args[2] if len(args) > 2 else None
SAVE_VARIANT = args[3] if len(args) > 3 else "B"
sys.path.insert(0, E.SOFTWARE)
from HIHO_MOCAP.core import build_rig as ORIG, bind_to_rig, output_rig, virtual_landmarks, scene_clock  # noqa
from HIHO_MOCAP.core.topology import BONE_HEAD_TAIL_MAP  # noqa

SRC = open(ORIG.__file__).read()


def load_patched(variant):
    mod = types.ModuleType(f"HIHO_MOCAP.core.build_rig_1512{variant}")
    mod.__package__ = "HIHO_MOCAP.core"
    mod.__file__ = ORIG.__file__
    sys.modules[mod.__name__] = mod
    exec(compile(E.apply(SRC, E.build_rig_edits(variant)), f"build_rig_1512{variant}.py", "exec"), mod.__dict__)
    return mod


NEW = {v: load_patched(v) for v in "AB"}
J = json.load(open(os.path.join(E.SOFTWARE, "HIHO_MOCAP", "REST_STANCE_TABLE_2026-11-27.json")))["table"]
res = {"take": os.path.basename(TAKE), "blender": bpy.app.version_string}
zdir = lambda rot: Euler(rot, "XYZ").to_matrix() @ Vector((0, 0, 1))

# ---------------- 1. the patched module itself ----------------
facts = {}
for v, mod in NEW.items():
    worst = 0.0
    for name, (rot, _roll) in J.items():
        if v == "B" and (name.startswith("shoulder") or name.startswith("heel")):
            continue
        worst = max(worst, math.degrees(zdir(mod._STANCE[name][0]).angle(zdir([math.radians(a) for a in rot]))))
    mirror = 0.0
    for name in mod._STANCE:
        if name.endswith(".R"):
            r, l = zdir(mod._STANCE[name][0]), zdir(mod._STANCE[name[:-1] + "L"][0])
            mirror = max(mirror, math.degrees(r.angle(Vector((-l.x, l.y, l.z)))),
                         abs(math.degrees(mod._STANCE[name][1] + mod._STANCE[name[:-1] + "L"][1])))
    facts[v] = {
        "APOSE_is_stance": mod._REST_POSES["APOSE"] is mod._STANCE,
        "TPOSE_is_tpose": mod._REST_POSES["TPOSE"] is mod._TPOSE,
        "default_is_stance": mod.rest_pose_table() is mod._STANCE,
        "upstream_Apose_kept_exact": mod._APOSE_UPSTREAM == ORIG._APOSE,
        "tpose_table_exact": mod._TPOSE == ORIG._TPOSE,
        "bones_in_table": len(mod._STANCE),
        "bones_changed_vs_upstream_Apose": sum(mod._STANCE[k] != ORIG._APOSE[k] for k in mod._STANCE),
        "bones_unchanged": sorted(k for k in mod._STANCE if mod._STANCE[k] == ORIG._APOSE[k]),
        "worst_direction_vs_approved_table_deg": round(worst, 4),
        "left_right_mirror_gap_deg": round(mirror, 6),
    }
res["module"] = facts


# ---------------- 2. rest pose ----------------
def build(mod, name, table=None, parent=None):
    keep = mod.rest_pose_table
    if table is not None:
        mod.rest_pose_table = lambda: table
    try:
        return mod.build_freemocap_armature(TAKE, name, parent_object=parent)
    finally:
        mod.rest_pose_table = keep


def rest(rig):
    return {b.name: (b.head_local.copy(), b.tail_local.copy(), b.matrix_local.to_3x3().copy()) for b in rig.data.bones}


def report(B):
    v = lambda n: B[n][1] - B[n][0]
    out = {"bones": len(B), "pelvis_z_m": round(B["pelvis"][0].z, 5)}
    for s in "RL":
        u, f_, t, sh = v(f"upper_arm.{s}"), v(f"forearm.{s}"), v(f"thigh.{s}"), v(f"shin.{s}")
        wrist = B[f"hand.{s}"][0]
        n = (B[f"palm.01.{s}"][1] - wrist).cross(B[f"palm.04.{s}"][1] - wrist).normalized()
        out[s] = {"arm_below_horizontal": round(math.degrees(math.atan2(-u.z, math.hypot(u.x, u.y))), 2),
                  "elbow_bend": round(math.degrees(u.angle(f_)), 2), "knee_bend": round(math.degrees(t.angle(sh)), 2),
                  "palm_down": round(abs(n.z), 3),
                  "toe_mm": round(B[f"foot.{s}"][1].z * 1000, 1), "heel_mm": round(B[f"heel.02.{s}"][1].z * 1000, 1),
                  "ankle_mm": round(B[f"shin.{s}"][1].z * 1000, 1)}
    out["lowest_foot_point_mm"] = round(min(min(B[n][0].z, B[n][1].z) for n in B if n.split(".")[0] in ("foot", "heel")) * 1000, 1)
    return out


def stand_in_rest(mod, table=None):
    """Landmarks placed at the rest joints, the add-on's own constraints: how far does each bone turn from rest?"""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rig = build(mod, "selftest", table)
    B = rest(rig)
    pos = {}
    for bone, (h, t) in BONE_HEAD_TAIL_MAP.items():
        pos.setdefault(h, B[bone][0]); pos[t] = B[bone][1]
    root = bpy.data.objects.new("root", None); bpy.context.collection.objects.link(root)
    for lm, p in pos.items():
        e = bpy.data.objects.new(f"hiho_{lm}", None); e.location = p; e.parent = root
        bpy.context.collection.objects.link(e)
    bound, skipped = bind_to_rig.apply_constraints(rig, root)
    bpy.context.view_layer.update()
    rig_e = rig.evaluated_get(bpy.context.evaluated_depsgraph_get())
    turned = {}
    for pb in rig_e.pose.bones:
        q = (pb.bone.matrix_local.to_3x3().inverted() @ pb.matrix.to_3x3()).to_quaternion()
        turned[pb.name] = math.degrees(q.angle)
    over = {k: round(v, 2) for k, v in turned.items() if v > 0.5}
    return {"bound": len(bound), "skipped": skipped, "worst_turn_deg": round(max(turned.values()), 2),
            "bones_turned_over_half_degree": len(over), "which": over if len(over) <= 6 else
            {k: over[k] for k in list(over)[:6]}}


rests, restrep = {}, {}
for key, mod, table in (("today_T", ORIG, ORIG._TPOSE), ("today_A", ORIG, None),
                        ("new_T_varA", NEW["A"], NEW["A"]._TPOSE), ("new_T_varB", NEW["B"], NEW["B"]._TPOSE),
                        ("stance_varA", NEW["A"], None), ("stance_varB", NEW["B"], None)):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rests[key] = rest(build(mod, key, table))
    restrep[key] = report(rests[key])
res["rest"] = restrep
tdiff = lambda a, b: max(max((rests[a][n][0] - rests[b][n][0]).length, (rests[a][n][1] - rests[b][n][1]).length,
                             max(abs(x) for row in (rests[a][n][2] - rests[b][n][2]) for x in row)) for n in rests[a])
res["tpose_regression_max_difference"] = {"varA": tdiff("today_T", "new_T_varA"), "varB": tdiff("today_T", "new_T_varB")}
res["stand_in_rest_pose"] = {"today_T": stand_in_rest(ORIG, ORIG._TPOSE), "today_A": stand_in_rest(ORIG),
                             "stance_varA": stand_in_rest(NEW["A"]), "stance_varB": stand_in_rest(NEW["B"])}


def axes_vs_carried(key, base="today_T"):
    worst, rows = 0.0, {}
    for n in rests[key]:
        MB, MS = rests[base][n][2], rests[key][n][2]
        yB, yS = MB.col[1].normalized(), MS.col[1].normalized()
        c = yB.rotation_difference(yS).to_matrix() @ MB
        ang = math.degrees(math.atan2(c.col[0].cross(MS.col[0]).dot(yS), c.col[0].dot(MS.col[0])))
        rows[n] = round(ang, 1); worst = max(worst, abs(ang))
    return {"worst_deg": round(worst, 2), "right_side_over_2deg": {k: v for k, v in rows.items() if abs(v) > 2 and not k.endswith(".L")}}


res["own_axes_kept (twist vs T-pose axes carried by the smallest turn)"] = {
    "today_A": axes_vs_carried("today_A"), "stance_varA": axes_vs_carried("stance_varA"),
    "stance_varB": axes_vs_carried("stance_varB")}

# ---------------- 3. playback, every frame ----------------
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
skelly = output_rig.spawn_skelly_from_recording(TAKE)
virtual_landmarks.ensure_virtual_empties(TAKE, skelly)
rigs, bind = {}, {}
for key, mod, table in (("today_A", ORIG, None), ("today_T", ORIG, ORIG._TPOSE), ("stance_varA", NEW["A"], None),
                        ("stance_varB", NEW["B"], None)):
    rig = build(mod, f"RIG_{key}", table, parent=skelly)
    bind_to_rig.clear_hiho_constraints(rig)
    bound, skipped = bind_to_rig.apply_constraints(rig, skelly)
    rigs[key] = rig
    bind[key] = {"bound": len(bound), "skipped": skipped,
                 "constraints": sum(len(pb.constraints) for pb in rig.pose.bones)}
res["bind"] = bind
body_npy = os.path.join(TAKE, "output_data", "mediapipe_body_3d_xyz.npy")
res["clock"] = scene_clock.set_scene_clock_from_take(scene, body_npy)[0]
names = [b.name for b in rigs["today_A"].data.bones]
N = scene.frame_end
res["frames"] = N
Y = {k: np.zeros((N, len(names), 3), np.float32) for k in rigs}
X = {k: np.zeros((N, len(names), 3), np.float32) for k in rigs}
H = {k: np.zeros((N, len(names), 3), np.float32) for k in rigs}
targets = {}
for key, rig in rigs.items():
    for i, n in enumerate(names):
        for c in rig.pose.bones[n].constraints:
            if c.type == "DAMPED_TRACK":
                targets[(key, i)] = c.target
PT = {k: np.zeros((N, len(names)), np.float32) for k in rigs}
WR = {k: np.zeros((N, 2), np.float32) for k in rigs}   # wrist twist R, L (hand relative to forearm, vs rest)
restrel = {}
for key, rig in rigs.items():
    for j, s in enumerate("RL"):
        hb, fb = rig.data.bones[f"hand.{s}"], rig.data.bones[f"forearm.{s}"]
        restrel[(key, j)] = fb.matrix_local.to_3x3().inverted() @ hb.matrix_local.to_3x3()
for f in range(1, N + 1):
    scene.frame_set(f)
    for key, rig in rigs.items():
        mw = rig.matrix_world
        pbs = rig.pose.bones
        for i, n in enumerate(names):
            m = mw @ pbs[n].matrix
            Y[key][f - 1, i] = m.col[1].xyz.normalized()
            X[key][f - 1, i] = m.col[0].xyz.normalized()
            H[key][f - 1, i] = m.translation
            t = targets.get((key, i))
            if t is not None:
                d = t.matrix_world.translation - m.translation
                PT[key][f - 1, i] = math.degrees(m.col[1].xyz.angle(d)) if d.length > 1e-6 else 0.0
        for j, s in enumerate("RL"):
            rel = pbs[f"forearm.{s}"].matrix.to_3x3().inverted() @ pbs[f"hand.{s}"].matrix.to_3x3()
            q = (restrel[(key, j)].inverted() @ rel).to_quaternion()
            WR[key][f - 1, j] = math.degrees(q.to_swing_twist("Y")[1])


def ang(a, b):
    return np.degrees(np.arccos(np.clip((a * b).sum(-1), -1, 1)))


def twist(key, base="today_A"):
    y = Y[base]
    xa = X[base] - (X[base] * y).sum(-1, keepdims=True) * y
    xb = X[key] - (X[key] * y).sum(-1, keepdims=True) * y
    xa /= np.linalg.norm(xa, axis=-1, keepdims=True); xb /= np.linalg.norm(xb, axis=-1, keepdims=True)
    return np.degrees(np.arctan2((np.cross(xa, xb) * y).sum(-1), (xa * xb).sum(-1)))


def flips(key):
    step = ang(X[key][1:], X[key][:-1])
    return {names[i]: int(c) for i, c in enumerate((step > 60).sum(0)) if c}


play = {}
for key in ("stance_varA", "stance_varB"):
    d = ang(Y[key], Y["today_A"])
    tw = twist(key)
    per = {}
    for i, n in enumerate(names):
        a = np.abs(tw[:, i])
        per[n] = {"direction_max": round(float(d[:, i].max()), 3), "twist_median": round(float(np.median(tw[:, i])), 1),
                  "twist_p95_abs": round(float(np.percentile(a, 95)), 1), "twist_max_abs": round(float(a.max()), 1)}
    play[key] = {
        "worst_direction_difference_deg": round(float(d.max()), 3),
        "worst_joint_position_difference_mm": round(float(np.linalg.norm(H[key] - H["today_A"], axis=-1).max() * 1000), 3),
        "bones_with_median_twist_over_15deg": sorted(n for n in per if abs(per[n]["twist_median"]) > 15),
        "bones_with_twist_over_15deg_on_any_frame": sum(per[n]["twist_max_abs"] > 15 for n in per),
        "per_bone": per,
    }
res["playback_vs_today"] = play
# the T-pose is the one upstream table whose rest agrees with its own constraints: use it as the reference for twist
ref = {}
for key in ("today_A", "stance_varA", "stance_varB"):
    tw = twist(key, "today_T")
    ref[key] = {n: [round(float(np.median(tw[:, i])), 1), round(float(np.percentile(np.abs(tw[:, i]), 95)), 1)]
                for i, n in enumerate(names) if not n.endswith(".L")}
res["twist_vs_Tpose_build (median, p95 abs) right side"] = ref
circ = lambda a: round(float(np.degrees(np.arctan2(np.sin(np.radians(a)).mean(), np.cos(np.radians(a)).mean()))), 1)
res["wrist_twist_from_rest_circular_mean_deg (R, L)"] = {k: [circ(WR[k][:, 0]), circ(WR[k][:, 1])] for k in rigs}
res["wrist_twist_offset_vs_varB_circular_mean_deg (R, L)"] = {
    k: [circ(WR[k][:, 0] - WR["stance_varB"][:, 0]), circ(WR[k][:, 1] - WR["stance_varB"][:, 1])] for k in rigs}
tot = lambda k: int((ang(X[k][1:], X[k][:-1]) > 60).sum())
res["sudden_axis_jumps_total"] = {k: tot(k) for k in rigs}
res["pointing_error_max_deg"] = {k: round(float(PT[k].max()), 3) for k in rigs}
res["sudden_axis_jumps_over_60deg_per_frame (bone: count)"] = {k: flips(k) for k in rigs}
res["wrist_twist_from_rest_deg (median R, median L, p5..p95 R)"] = {
    k: [round(float(np.median(WR[k][:, 0])), 1), round(float(np.median(WR[k][:, 1])), 1),
        [round(float(np.percentile(WR[k][:, 0], p)), 1) for p in (5, 95)]] for k in rigs}
json.dump(res, open(OUT, "w"), indent=1)
np.savez_compressed(OUT.replace(".json", "_wrist.npz"), **{k: WR[k] for k in rigs})
print("STANCE_TEST_DONE")

# ---------------- 4. a scene for David: the new rig alone, built the way Spawn Rig builds it ----------------
if SAVE:
    bpy.ops.wm.read_factory_settings(use_empty=False)
    for ob in list(bpy.data.objects):
        if ob.type == "MESH":
            bpy.data.objects.remove(ob, do_unlink=True)   # the default cube
    scene = bpy.context.scene
    label = os.path.basename(os.path.normpath(TAKE))
    skelly = output_rig.spawn_skelly_from_recording(TAKE)
    virtual_landmarks.ensure_virtual_empties(TAKE, skelly)
    rig = build(NEW[SAVE_VARIANT], f"HIHO_MOCAP_Rig_{label}", parent=skelly)
    bind_to_rig.clear_hiho_constraints(rig)
    bound, skipped = bind_to_rig.apply_constraints(rig, skelly)
    print("clock:", scene_clock.set_scene_clock_from_take(scene, body_npy))
    rig["hiho_preview_note"] = (f"1.5.12 PREVIEW (not a build): new rest stance, table variant {SAVE_VARIANT}, built "
                                "2026-11-27 by the planner test from the 1.5.11 code with the work order's edits applied in memory")
    scene.frame_set(1)
    bpy.ops.object.select_all(action="DESELECT")
    rig.select_set(True); bpy.context.view_layer.objects.active = rig
    bpy.ops.wm.save_as_mainfile(filepath=SAVE, check_existing=False)
    print("SAVED", SAVE, "skelly:", skelly.name, "bound", len(bound), "skipped", skipped)
