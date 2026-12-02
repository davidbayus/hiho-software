"""Exploration (read-only on the add-on): rest geometry of T / A / stance on a take. Blender headless."""
import json, math, os, sys
import bpy
from mathutils import Euler, Vector, Matrix

SOFTWARE = "/Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE"
TAKE = sys.argv[sys.argv.index("--") + 1]
OUT = sys.argv[sys.argv.index("--") + 2]
sys.path.insert(0, SOFTWARE)
from HIHO_MOCAP.core import build_rig, bind_to_rig  # noqa
from HIHO_MOCAP.core.topology import BONE_HEAD_TAIL_MAP

J = json.load(open(os.path.join(SOFTWARE, "HIHO_MOCAP", "REST_STANCE_TABLE_2026-11-27.json")))
A, T = build_rig._APOSE, build_rig._TPOSE
S = dict(A)
for k, (rot, roll) in J["table"].items():
    S[k] = (tuple(math.radians(v) for v in rot), math.radians(roll))

# mirror check on the JSON itself (rounded numbers)
mirror_bad = []
for k, (rot, roll) in J["table"].items():
    if k.endswith(".R"):
        lrot, lroll = J["table"][k[:-1] + "L"]
        exp = [rot[0], -rot[1], -rot[2]]
        if any(abs(a - b) > 1e-9 for a, b in zip(exp, lrot)) or abs(lroll + roll) > 1e-9:
            mirror_bad.append(k)

L = build_rig.measure_bone_lengths(TAKE)
res = {"take": TAKE, "json_mirror_exceptions": mirror_bad, "blender": bpy.app.version_string,
       "lengths_m": {k: round(v, 4) for k, v in L.items() if k.split(".")[0] in ("thigh", "shin", "foot", "heel")}}


def build(table, name):
    build_rig.rest_pose_table = lambda: table
    return build_rig.build_freemocap_armature(TAKE, name)


def rest(rig):
    return {b.name: (b.head_local.copy(), b.tail_local.copy(), b.matrix_local.to_3x3().copy()) for b in rig.data.bones}


def report(B):
    v = lambda n: B[n][1] - B[n][0]
    u, f_, t, s = v("upper_arm.R"), v("forearm.R"), v("thigh.R"), v("shin.R")
    wrist = B["hand.R"][0]
    kn = {i: B[f"palm.0{i}.R"][1] for i in (1, 4)}
    n = (kn[1] - wrist).cross(kn[4] - wrist).normalized()
    return {
        "bones": len(B),
        "pelvis_z": round(B["pelvis"][0].z, 5),
        "arm_below_horizontal": round(math.degrees(math.atan2(-u.z, math.hypot(u.x, u.y))), 2),
        "elbow_bend": round(math.degrees(u.angle(f_)), 2),
        "knee_bend": round(math.degrees(t.angle(s)), 2),
        "palm_down": round(abs(n.z), 3),
        "ankle_z": [round(B[f"shin.{x}"][1].z, 4) for x in "RL"],
        "toe_z": [round(B[f"foot.{x}"][1].z, 4) for x in "RL"],
        "heel_z": [round(B[f"heel.02.{x}"][1].z, 4) for x in "RL"],
        "foot_dir_R": [round(c, 4) for c in v("foot.R").normalized()],
        "thigh_dir_R": [round(c, 4) for c in t.normalized()],
        "shin_dir_R": [round(c, 4) for c in s.normalized()],
    }


def reach(table, name):
    return -(Euler(table[name][0], "XYZ").to_matrix() @ Vector((0, 0, 1))).z


def new_pelvis(table):
    return sum(reach(table, f"{b}.{s}") * L.get(f"{b}.{s}", d) for s in "RL"
               for b, d in (("thigh", 0.4), ("shin", 0.4), ("foot", 0.2))) / 2


rests = {}
for key, table in (("T", T), ("A", A), ("S", S)):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rig = build(table, f"rig_{key}")
    rests[key] = rest(rig)
    r = report(rests[key])
    r["pelvis_z_design_formula"] = round(new_pelvis(table), 5)
    r["shift_mm"] = round((new_pelvis(table) - rests[key]["pelvis"][0].z) * 1000, 3)
    sh = r["shift_mm"] / 1000
    r["after_design_formula"] = {"toe_z": [round(z + sh, 4) for z in r["toe_z"]], "heel_z": [round(z + sh, 4) for z in r["heel_z"]]}
    res[key] = r

# direction error of the stance build vs the ARP targets is in the earlier proof; here: rounded-JSON direction vs A,
# and the axes question: does "same roll number" keep the bone's own axes (A axes carried by the smallest turn)?
tw = {}
for name in J["table"]:
    MA, MS = rests["A"][name][2], rests["S"][name][2]
    yA, yS = MA.col[1].normalized(), MS.col[1].normalized()
    q = yA.rotation_difference(yS)
    carried = q.to_matrix() @ MA
    xc, xs = carried.col[0], MS.col[0]
    ang = math.degrees(math.atan2(xc.cross(xs).dot(yS), xc.dot(xs)))
    tw[name] = (round(math.degrees(yA.angle(yS)), 2), round(ang, 2))
res["axes_vs_smallest_turn_deg (turn, twist)"] = {k: v for k, v in tw.items() if k.endswith(".R")}
res["axes_twist_worst_deg"] = max(abs(v[1]) for v in tw.values())

# The "stand exactly in the rest pose" test: landmarks at the rest joints, add-on constraints, how far does each bone
# turn from rest? 0 everywhere = a character bound at rest is undeformed when the performer matches the rest pose.
def self_test(key, table):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rig = build(table, f"rig_{key}")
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
    dg = bpy.context.evaluated_depsgraph_get()
    rig_e = rig.evaluated_get(dg)
    out = {}
    for pb in rig_e.pose.bones:
        d = pb.bone.matrix_local.to_3x3().inverted() @ pb.matrix.to_3x3()
        qd = d.to_quaternion()
        tot = math.degrees(qd.angle)
        swing, twist = qd.to_swing_twist("Y")
        out[pb.name] = (round(tot, 2), round(math.degrees(twist), 2))
    return {"bound": len(bound), "skipped": skipped, "turned_over_0.5deg (total, twist about bone)":
            {k: v for k, v in out.items() if abs(v[0]) > 0.5}}

res["stand_in_rest_pose"] = {k: self_test(k, t) for k, t in (("T", T), ("A", A), ("S", S))}
json.dump(res, open(OUT, "w"), indent=1)
print("EXPLORE_DONE")
