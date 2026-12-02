"""Measure and draw the right hand of Blender's bundled Rigify Human metarig at rest, with the same
sticks, colors, cameras and numbers as rest_hands.py, plus the arm angle and finger curl.
Scratch only."""
import json
import math
import os
import sys

import bpy
from mathutils import Vector

exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "rest_hands.py")).read().split("\nreport = {}")[0])

RIGIFY_FINGERS = {
    "thumb": ["thumb.01", "thumb.02", "thumb.03"],
    "index": ["palm.01", "f_index.01", "f_index.02", "f_index.03"],
    "middle": ["palm.02", "f_middle.01", "f_middle.02", "f_middle.03"],
    "ring": ["palm.03", "f_ring.01", "f_ring.02", "f_ring.03"],
    "pinky": ["palm.04", "f_pinky.01", "f_pinky.02", "f_pinky.03"],
}

clear()
bpy.ops.preferences.addon_enable(module="rigify")
bpy.ops.object.armature_human_metarig_add()
rig = bpy.context.active_object
bones = {b.name: (rig.matrix_world @ b.head_local, rig.matrix_world @ b.tail_local) for b in rig.data.bones}
height = max(v.z for h, t in bones.values() for v in (h, t))

mats = {k: mat(k, v) for k, v in COLORS.items()}
for finger, chain in RIGIFY_FINGERS.items():
    for bn in chain:
        h, t = bones[f"{bn}.R"]
        stick(h, t, 0.0035, mats[finger])
for bn in ("upper_arm.R", "forearm.R", "hand.R"):
    h, t = bones[bn]
    stick(h, t, 0.006, mats["arm"])
rig.hide_render = True

ua = bones["upper_arm.R"][1] - bones["upper_arm.R"][0]
arm_drop = math.degrees(math.atan2(-ua.z, math.hypot(ua.x, ua.y)))
wrist = bones["hand.R"][0]
kn = {f: bones[f"{c[1]}.R"][0] for f, c in RIGIFY_FINGERS.items() if f != "thumb"}
tips = {f: bones[f"{c[-1]}.R"][1] for f, c in RIGIFY_FINGERS.items()}
n = (kn["index"] - wrist).cross(kn["pinky"] - wrist).normalized()
order = ["index", "middle", "ring", "pinky"]
curl = {}
for f in order:
    c = RIGIFY_FINGERS[f]
    d1 = bones[f"{c[1]}.R"][1] - bones[f"{c[1]}.R"][0]
    d3 = bones[f"{c[3]}.R"][1] - bones[f"{c[3]}.R"][0]
    curl[f] = round(math.degrees(d1.angle(d3)), 1)
report = {
    "metarig height m": round(height, 3),
    "upper arm drop below horizontal deg": round(arm_drop, 1),
    "palm normal (x,y,z)": [round(c, 3) for c in n],
    "tip gaps mm (true 3D)": {f"{a}-{b}": round((tips[b] - tips[a]).length * 1000, 1) for a, b in zip(order[:-1], order[1:])},
    "tip gaps mm seen from front (X,Z)": {f"{a}-{b}": round(math.hypot((tips[b] - tips[a]).x, (tips[b] - tips[a]).z) * 1000, 1) for a, b in zip(order[:-1], order[1:])},
    "finger curl, first to last bone, deg": curl,
    "wrist to middle tip mm": round((tips["middle"] - wrist).length * 1000, 1),
}
OUT = sys.argv[sys.argv.index("--") + 1]
centre = (wrist + tips["middle"]) / 2
for vname, loc in {"front": centre + Vector((0, -1.0, 0)), "palm": centre + n * 1.0, "top": centre + Vector((0, 0, 1.0))}.items():
    cam = camera(f"cam_{vname}", loc, centre, 0.26)
    render(cam, os.path.join(OUT, f"RIGIFY_right_hand_{vname}.png"))
with open(os.path.join(OUT, "rigify_measurements.json"), "w") as f:
    json.dump(report, f, indent=2)
print(json.dumps(report, indent=2))
