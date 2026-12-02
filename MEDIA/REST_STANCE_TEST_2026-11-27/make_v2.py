"""Compute roll numbers that really keep each bone's own axes (read-only on the add-on).
Directions = the approved JSON, untouched. Roll per bone = upstream T-pose axes carried by the smallest turn onto the
new direction; the hand's roll = the roll its own tracking constraint asks for at rest (local Z toward the thumb base).
Shoulders are left at upstream's entry (variant flag)."""
import json, math, os, sys
import bpy
from mathutils import Euler, Vector

SOFTWARE = "/Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE"
TAKE, OUT = sys.argv[sys.argv.index("--") + 1], sys.argv[sys.argv.index("--") + 2]
sys.path.insert(0, SOFTWARE)
from HIHO_MOCAP.core import build_rig  # noqa

J = json.load(open(os.path.join(SOFTWARE, "HIHO_MOCAP", "REST_STANCE_TABLE_2026-11-27.json")))
A, T = build_rig._APOSE, build_rig._TPOSE
S1 = dict(A)
for k, (rot, roll) in J["table"].items():
    S1[k] = (tuple(math.radians(v) for v in rot), math.radians(roll))


def build(table, name):
    build_rig.rest_pose_table = lambda: table
    return build_rig.build_freemocap_armature(TAKE, name)


bpy.ops.wm.read_factory_settings(use_empty=True)
rigT = build(T, "T")
MT = {b.name: b.matrix_local.to_3x3().copy() for b in rigT.data.bones}
rigA = build(A, "A")
MA = {b.name: b.matrix_local.to_3x3().copy() for b in rigA.data.bones}
rigS = build(S1, "S")
bpy.context.view_layer.objects.active = rigS
bpy.ops.object.mode_set(mode="EDIT")
eb = rigS.data.edit_bones
rolls, info = {}, {}
for name in J["table"]:
    b = eb[name]
    yS = (b.tail - b.head).normalized()
    yT = MT[name].col[1].normalized()
    carried = yT.rotation_difference(yS).to_matrix() @ MT[name]
    if name.startswith("hand."):
        side = name[-1]
        zref = eb[f"thumb.carpal.{side}"].tail - b.head
        b.align_roll(zref)
        zc = carried.col[2]
        zb = b.matrix.to_3x3().col[2]
        info[name] = {"carried_T_vs_constraint_deg": round(math.degrees(zc.angle(zb)), 2)}
    else:
        b.align_roll(carried.col[2])
    rolls[name] = math.degrees(b.roll)
bpy.ops.object.mode_set(mode="OBJECT")
# does upstream's own A-pose carry the T axes? (expected: arms yes, hand and fingers no)
a_vs_t = {}
for name in J["table"]:
    if not name.endswith(".R"):
        continue
    yT, yA = MT[name].col[1].normalized(), MA[name].col[1].normalized()
    c = yT.rotation_difference(yA).to_matrix() @ MT[name]
    xc, xa = c.col[0], MA[name].col[0]
    a_vs_t[name] = round(math.degrees(math.atan2(xc.cross(xa).dot(yA), xc.dot(xa))), 1)
mirror_gap = max(abs(rolls[n] + rolls[n[:-1] + "L"]) for n in rolls if n.endswith(".R"))
table = {}
for n, (rot, _r) in J["table"].items():
    if n.endswith(".R"):
        r = round(rolls[n], 3)
        table[n] = [rot, r]
        table[n[:-1] + "L"] = [J["table"][n[:-1] + "L"][0], round(-r, 3) + 0.0]
json.dump({"rolls_deg": {k: round(v, 3) for k, v in rolls.items()}, "mirror_gap_deg": mirror_gap, "hand_info": info,
           "upstream_Apose_axes_vs_carried_Tpose_deg": a_vs_t, "table": table}, open(OUT, "w"), indent=1)
print("V2_DONE mirror_gap", mirror_gap, info)
print("A vs carried T:", a_vs_t)
print({k: round(v, 2) for k, v in rolls.items() if k.endswith(".R")})
