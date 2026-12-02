"""Mock three right-hand rest layouts with the SAME bone lengths (from a real take), for David's eye.
current      = today's A-pose table (fan turned about world Z, fingers parallel past the knuckles)
fan_kept     = the T-pose hand swung down 45 degrees with the arm (keeps the T-pose spread)
fan_splay    = fan_kept, and each finger keeps its knuckle bone's fan angle instead of going parallel
Scratch only: nothing in the add-on changes."""
import json
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

SOFTWARE = "/Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE"
TAKE = "/Users/davidbayus/Desktop/HIHO_ALL/HIHO_CAPTURES/2026-11-25_15-19-23"
OUT = sys.argv[sys.argv.index("--") + 1]
sys.path.insert(0, SOFTWARE)
from HIHO_MOCAP.core import build_rig  # noqa: E402

exec(open(os.path.join(os.path.dirname(__file__), "rest_hands.py")).read().split("\nreport = {}")[0])

FAN = {"thumb": 45.0, "index": 17.0, "middle": 5.5, "ring": -7.3, "pinky": -19.0}
SWING = Matrix.Rotation(math.radians(-45), 3, "Y")      # T-pose arm -> A-pose arm, right side


def t_dir(z_deg):
    """T-pose right-hand bone direction for a fan angle (verbatim maths of Euler(0,-90,z) on +Z)."""
    z = math.radians(z_deg)
    return Vector((-math.cos(z), -math.sin(z), 0.0))


def a_dir_current(z_deg):
    y, z = math.radians(-135), math.radians(z_deg)
    return Vector((math.sin(y) * math.cos(z), math.sin(y) * math.sin(z), math.cos(y)))


def layout(bones, variant):
    wrist = bones["hand.R"][0]
    pts = {}
    for finger, chain in FINGERS.items():
        lengths = [(bones[f"{b}.R"][1] - bones[f"{b}.R"][0]).length for b in chain]
        p = wrist.copy()
        seq = [p.copy()]
        for i, L in enumerate(lengths):
            knuckle_fan = FAN[finger]
            if finger == "thumb":
                fan = knuckle_fan                      # every thumb bone carries 45 today
            elif i == 0:
                fan = knuckle_fan                      # palm (knuckle) bone
            else:
                fan = knuckle_fan if variant == "fan_splay" else 0.0
            d = a_dir_current(fan) if variant == "current" else SWING @ t_dir(fan)
            p = p + d.normalized() * L
            seq.append(p.copy())
        pts[finger] = seq
    return wrist, pts


def draw(wrist, pts, bones):
    mats = {k: mat(k, v) for k, v in COLORS.items()}
    for finger, seq in pts.items():
        for a, b in zip(seq[:-1], seq[1:]):
            stick(a, b, 0.0035, mats[finger])
    for bn in ("forearm.R", "hand.R"):
        h, t = bones[bn]
        stick(h, t, 0.006, mats["arm"])


report = {}
for variant in ("current", "fan_kept", "fan_splay"):
    clear()
    build_rig.rest_pose_table = lambda: build_rig._APOSE
    rig = build_rig.build_freemocap_armature(TAKE, "rig")
    bones = {b.name: (rig.matrix_world @ b.head_local, rig.matrix_world @ b.tail_local) for b in rig.data.bones}
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob)
    wrist, pts = layout(bones, variant)
    draw(wrist, pts, bones)
    tips = {f: s[-1] for f, s in pts.items()}
    kn = {f: s[1] for f, s in pts.items()}
    n = (kn["index"] - wrist).cross(kn["pinky"] - wrist).normalized()
    order = ["index", "middle", "ring", "pinky"]
    report[variant] = {f"{a}-{b} tip gap mm": round((tips[b] - tips[a]).length * 1000, 1)
                       for a, b in zip(order[:-1], order[1:])}
    centre = (wrist + tips["middle"]) / 2
    for vname, loc in {"palm": centre + n * 1.0, "front": centre + Vector((0, -1.0, 0))}.items():
        cam = camera(f"cam_{vname}", loc, centre, 0.26)
        render(cam, os.path.join(OUT, f"MOCK_{variant}_{vname}.png"))

print(json.dumps(report, indent=2))
