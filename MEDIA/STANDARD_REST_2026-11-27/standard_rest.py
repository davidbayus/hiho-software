"""Pictures for David of the two decisions of 2026-11-27, drawn as sticks. Scratch mockups only; the add-on is unchanged.
1. The approved standard hand on the HIHO rig (real bone lengths from a take): palms to the floor, thumb forward,
   fingers spread (each keeps its knuckle bone's fan angle), a slight curl at each finger joint. Also today's hand.
2. A 7.5-heads average figure built from the Drillis and Contini ratios (DRAFT: the table still has to be copied from
   Winter's book before anything goes in code), in the A-pose, with the head bands marked."""
import json
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, "rest_hands.py")).read().split("\nreport = {}")[0])

FAN = {"thumb": 45.0, "index": 17.0, "middle": 5.5, "ring": -7.3, "pinky": -19.0}
SWING = Matrix.Rotation(math.radians(-45), 3, "Y")          # T-pose arm -> A-pose arm, right side
CURL_FINGER = 8.0                                            # degrees per finger joint, toward the palm
CURL_THUMB = 5.0


def t_dir(fan_deg, curl_deg=0.0):
    """Right hand in the T-pose frame: fingers point -X, the palm faces the floor (-Z)."""
    z, c = math.radians(fan_deg), math.radians(curl_deg)
    return Vector((-math.cos(z) * math.cos(c), -math.sin(z) * math.cos(c), -math.sin(c)))


def a_dir_today(fan_deg):
    y, z = math.radians(-135), math.radians(fan_deg)
    return Vector((math.sin(y) * math.cos(z), math.sin(y) * math.sin(z), math.cos(y)))


def hand_points(bones, variant):
    wrist = bones["hand.R"][0]
    pts = {}
    for finger, chain in FINGERS.items():
        lengths = [(bones[f"{b}.R"][1] - bones[f"{b}.R"][0]).length for b in chain]
        p, seq, curl = wrist.copy(), [wrist.copy()], 0.0
        for i, L in enumerate(lengths):
            if variant == "today":
                fan = FAN[finger] if (finger == "thumb" or i == 0) else 0.0
                d = a_dir_today(fan)
            else:
                if i >= 1:
                    curl += CURL_THUMB if finger == "thumb" else CURL_FINGER
                d = SWING @ t_dir(FAN[finger], curl)
            p = p + d.normalized() * L
            seq.append(p.copy())
        pts[finger] = seq
    return wrist, pts


def persp_camera(name, loc, look_at, lens=60):
    cam = bpy.data.cameras.new(name)
    cam.lens = lens
    ob = bpy.data.objects.new(name, cam)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    ob.rotation_mode = "QUATERNION"
    ob.rotation_quaternion = (look_at - loc).to_track_quat("-Z", "Y")
    return ob


OUT = sys.argv[sys.argv.index("--") + 1]
info = {}

# ---------- 1. hands ----------
for variant in ("standard", "today"):
    clear()
    build_rig.rest_pose_table = lambda: build_rig._APOSE
    rig = build_rig.build_freemocap_armature(TAKE, "rig")
    bones = {b.name: (rig.matrix_world @ b.head_local, rig.matrix_world @ b.tail_local) for b in rig.data.bones}
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob)
    wrist, pts = hand_points(bones, variant)
    mats = {k: mat(k, v) for k, v in COLORS.items()}
    for finger, seq in pts.items():
        for a, b in zip(seq[:-1], seq[1:]):
            stick(a, b, 0.0035, mats[finger])
    for bn in ("forearm.R", "hand.R"):
        h, t = bones[bn]
        stick(h, t, 0.006, mats["arm"])
    tips = {f: s[-1] for f, s in pts.items()}
    kn = {f: s[1] for f, s in pts.items()}
    n = (kn["index"] - wrist).cross(kn["pinky"] - wrist).normalized()
    order = ["index", "middle", "ring", "pinky"]
    info[variant] = {f"{a}-{b} tip gap mm": round((tips[b] - tips[a]).length * 1000, 1) for a, b in zip(order[:-1], order[1:])}
    centre = (wrist + tips["middle"]) / 2
    views = {"palm": centre + n * 1.0, "top": centre + Vector((0, 0, 1.0)), "front": centre + Vector((0, -1.0, 0))}
    for vname, loc in views.items():
        render(camera(f"cam_{vname}", loc, centre, 0.26), os.path.join(OUT, f"HAND_{variant}_{vname}.png"))
    # three-quarter view from in front, outside and above, the way a modeler orbits to the hand
    loc = centre + Vector((-0.28, -0.42, 0.30))
    render(persp_camera("cam_34", loc, centre), os.path.join(OUT, f"HAND_{variant}_threequarter.png"))

# ---------- 2. the 7.5-heads figure ----------
clear()
H = 1.75                       # metres; any height works, the ratios scale with it
head = H / 7.5
R = {"upper_arm": 0.186, "forearm": 0.146, "hand": 0.108, "thigh": 0.245, "shank": 0.246, "foot": 0.152,
     "hip_height": 0.53, "shoulder_height": 0.818, "shoulder_width": 0.259, "hip_width": 0.191}
mats = {k: mat(k, v) for k, v in COLORS.items()}
grey = mats["arm"]
band = mat("band", (0.25, 0.25, 0.25, 1))
crown = Vector((0, 0, H))
chin = Vector((0, 0, H - head))
sh_c = Vector((0, 0, R["shoulder_height"] * H))
hip_c = Vector((0, 0, R["hip_height"] * H))
bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=0.5, location=(chin + crown) / 2)
hd = bpy.context.active_object
hd.scale = (head * 0.78, head * 0.85, head)            # an oval exactly one head tall
hd.data.materials.append(grey)
stick(sh_c, chin, 0.012, grey)                        # neck
stick(hip_c, sh_c, 0.016, grey)                       # spine
for side in (-1, 1):                                  # -1 = character's right (screen left in Front view)
    sh = sh_c + Vector((side * R["shoulder_width"] * H / 2, 0, 0))
    hp = hip_c + Vector((side * R["hip_width"] * H / 2, 0, 0))
    stick(sh_c, sh, 0.010, grey)
    stick(hip_c, hp, 0.010, grey)
    arm_dir = Vector((side * math.cos(math.radians(45)), 0, -math.sin(math.radians(45))))
    el = sh + arm_dir * R["upper_arm"] * H
    wr = el + arm_dir * R["forearm"] * H
    ft = wr + arm_dir * R["hand"] * H
    stick(sh, el, 0.010, grey); stick(el, wr, 0.009, grey); stick(wr, ft, 0.007, mats["index"])
    kn = hp + Vector((0, 0, -R["thigh"] * H))
    an = kn + Vector((0, 0, -R["shank"] * H))
    stick(hp, kn, 0.012, grey); stick(kn, an, 0.011, grey)
    stick(an, an + Vector((0, -R["foot"] * H * 0.75, -an.z)), 0.008, grey)
# head bands: a thin line every head height, from the floor up
for i in range(1, 8):
    z = H - i * head
    bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.002, depth=1.4, location=(0, 0.05, z),
                                        rotation=(0, math.radians(90), 0))
    bpy.context.active_object.data.materials.append(band)
bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.004, depth=1.6, location=(0, 0.05, hip_c.z),
                                    rotation=(0, math.radians(90), 0))
bpy.context.active_object.data.materials.append(mats["middle"])
bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.004, depth=1.6, location=(0, 0.05, 0.0),
                                    rotation=(0, math.radians(90), 0))
bpy.context.active_object.data.materials.append(grey)
cam = camera("cam_fig", Vector((0, -5, H / 2)), Vector((0, 0, H / 2)), 2.0)
render(cam, os.path.join(OUT, "FIGURE_7p5_heads_front.png"))
info["figure"] = {"height_m": H, "head_m": round(head, 4), "hip_line_m": round(hip_c.z, 3),
                  "band_heights_m": [round(H - i * head, 3) for i in range(1, 8)]}
with open(os.path.join(OUT, "standard_rest_info.json"), "w") as f:
    json.dump(info, f, indent=2)
print(json.dumps(info, indent=2))
