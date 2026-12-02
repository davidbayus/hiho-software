"""Derive a HIHO rest table in Auto-Rig Pro's stance, from the saved comparison file, and prove it.
For each HIHO bone with an Auto-Rig Pro counterpart: take ARP's rest direction, rotate the A-pose table's rotation by
the smallest turn that carries the A-pose direction onto ARP's (so each bone keeps its own axes), store as Euler XYZ,
keep the A-pose roll. Then build the HIHO rig from the new table and measure it. Read-only on the .blend."""
import json
import math
import os
import sys

import bpy
from mathutils import Euler, Vector

SOFTWARE = "/Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE"
TAKE = "/Users/davidbayus/Desktop/HIHO_ALL/HIHO_CAPTURES/2026-11-25_15-19-23"
BLEND = "/Users/davidbayus/Desktop/HIHO_ALL/HIHO_RIG_REST_COMPARE_2026-11-27.blend"
OUT = sys.argv[sys.argv.index("--") + 1]
sys.path.insert(0, SOFTWARE)

bpy.ops.wm.open_mainfile(filepath=BLEND, load_ui=False)
arp = [o for o in bpy.data.objects if o.type == "ARMATURE" and "thigh_ref.r" in o.data.bones][0]


def P(n, end):
    b = arp.data.bones[n]
    return arp.matrix_world @ (b.head_local if end == "head" else b.tail_local)


def d(a, ae, b, be):
    return (P(b, be) - P(a, ae)).normalized()


def arp_dirs(s_):
    bone = lambda n: (f"{n}_ref.{s_}", "head", f"{n}_ref.{s_}", "tail")
    S = "R" if s_ == "r" else "L"
    out = {
        f"shoulder.{S}": d(*bone("shoulder")), f"upper_arm.{S}": d(*bone("arm")),
        f"forearm.{S}": d(*bone("forearm")), f"hand.{S}": d(*bone("hand")),
        f"thigh.{S}": d(*bone("thigh")), f"shin.{S}": d(*bone("leg")),
        f"foot.{S}": d(f"foot_ref.{s_}", "head", f"toes_ref.{s_}", "tail"),
        f"heel.02.{S}": d(f"foot_ref.{s_}", "head", f"foot_heel_ref.{s_}", "head"),
        f"thumb.carpal.{S}": d(f"hand_ref.{s_}", "head", f"thumb1_ref.{s_}", "head"),
    }
    for i, f in enumerate(("index", "middle", "ring", "pinky"), start=1):
        out[f"palm.0{i}.{S}"] = d(f"hand_ref.{s_}", "head", f"{f}1_ref.{s_}", "head")
        for j in (1, 2, 3):
            out[f"f_{f}.0{j}.{S}"] = d(*bone(f"{f}{j}"))
    for j in (1, 2, 3):
        out[f"thumb.0{j}.{S}"] = d(*bone(f"thumb{j}"))
    return out


from HIHO_MOCAP.core import build_rig  # noqa: E402

A = build_rig._APOSE
dirs = {**arp_dirs("r"), **arp_dirs("l")}
new_table, rows, worst = dict(A), [], 0.0
for name, target in dirs.items():
    rot, roll = A[name]
    M = Euler(rot, "XYZ").to_matrix()
    a_dir = M @ Vector((0, 0, 1))
    q = a_dir.rotation_difference(target)
    M2 = q.to_matrix() @ M
    e = M2.to_euler("XYZ")
    new_table[name] = ((e.x, e.y, e.z), roll)
    check = (Euler((e.x, e.y, e.z), "XYZ").to_matrix() @ Vector((0, 0, 1))).angle(target)
    worst = max(worst, math.degrees(check))
    if name.endswith(".R"):
        rows.append({
            "bone": name,
            "turn_from_Apose_deg": round(math.degrees(a_dir.angle(target)), 1),
            "below_horizontal_deg": round(math.degrees(math.atan2(-target.z, math.hypot(target.x, target.y))), 1),
            "forward_deg": round(math.degrees(math.atan2(-target.y, math.hypot(target.x, target.z))), 1),
            "euler_xyz_deg": [round(math.degrees(v), 2) for v in (e.x, e.y, e.z)],
            "roll_deg_kept": round(math.degrees(roll), 1),
        })
# left/right mirror check: a left bone should be the right bone mirrored in X
sym = 0.0
for name in dirs:
    if name.endswith(".R"):
        r, l = dirs[name], dirs[name[:-2] + ".L"]
        sym = max(sym, math.degrees(r.angle(Vector((-l.x, l.y, l.z)))))

# prove it: build the HIHO rig from the new table, measure like the comparison did
bpy.ops.wm.read_factory_settings(use_empty=True)
build_rig.rest_pose_table = lambda: new_table
rig = build_rig.build_freemocap_armature(TAKE, "check")
B = {b.name: (b.head_local.copy(), b.tail_local.copy()) for b in rig.data.bones}
v = lambda n: B[n][1] - B[n][0]
u, f_, t, s = v("upper_arm.R"), v("forearm.R"), v("thigh.R"), v("shin.R")
low = min(min(B[n][0].z, B[n][1].z) for n in B if n.split(".")[0] in ("foot", "heel"))
wrist = B["hand.R"][0]
kn = {f: B[f"palm.0{i}.R"][1] for i, f in enumerate(("index", "middle", "ring", "pinky"), start=1)}
n = (kn["index"] - wrist).cross(kn["pinky"] - wrist).normalized()
proof = {
    "arm_below_horizontal_deg": round(math.degrees(math.atan2(-u.z, math.hypot(u.x, u.y))), 1),
    "elbow_bend_deg": round(math.degrees(u.angle(f_)), 1),
    "knee_bend_deg": round(math.degrees(t.angle(s)), 1),
    "palm_faces_down": round(abs(n.z), 2),
    "lowest_foot_point_m_with_todays_pelvis_formula": round(low, 3),
    "worst_direction_error_deg": round(worst, 4),
    "left_right_mirror_mismatch_deg": round(sym, 2),
}
# what the pelvis height must become so the feet touch the floor: vertical reach of thigh + shin + foot
L = build_rig.measure_bone_lengths(TAKE)
avg = lambda b: (L[f"{b}.R"] + L[f"{b}.L"]) / 2
dz = lambda nm: -(Euler(new_table[nm][0], "XYZ").to_matrix() @ Vector((0, 0, 1))).z
proof["pelvis_height_formula_m"] = {
    "today (straight legs, 23 deg foot)": round(math.sin(math.radians(23)) * avg("foot") + avg("shin") + avg("thigh"), 3),
    "stance (from the table's own directions)": round(dz("foot.R") * avg("foot") + dz("shin.R") * avg("shin") + dz("thigh.R") * avg("thigh"), 3),
}
json.dump({"rows_right_side": rows, "proof": proof,
           "table_right_and_left": {k: [[round(math.degrees(x), 3) for x in v[0]], round(math.degrees(v[1]), 3)]
                                    for k, v in new_table.items() if k in dirs}},
          open(os.path.join(OUT, "stance_table.json"), "w"), indent=1)
print("PROOF " + json.dumps(proof))
