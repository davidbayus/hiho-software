"""Build the HIHO mocap rig at rest (A-pose and T-pose) from a real take, measure the
right hand's fingertips, and render one picture per view. Read-only on the add-on:
imports its build code, writes only into OUT."""
import json
import math
import os
import sys

import bpy
from mathutils import Vector

SOFTWARE = "/Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE"
TAKE = "/Users/davidbayus/Desktop/HIHO_ALL/HIHO_CAPTURES/2026-11-25_15-19-23"
OUT = sys.argv[sys.argv.index("--") + 1]
sys.path.insert(0, SOFTWARE)

from HIHO_MOCAP.core import build_rig  # noqa: E402

FINGERS = {
    "thumb": ["thumb.carpal", "thumb.01", "thumb.02", "thumb.03"],
    "index": ["palm.01", "f_index.01", "f_index.02", "f_index.03"],
    "middle": ["palm.02", "f_middle.01", "f_middle.02", "f_middle.03"],
    "ring": ["palm.03", "f_ring.01", "f_ring.02", "f_ring.03"],
    "pinky": ["palm.04", "f_pinky.01", "f_pinky.02", "f_pinky.03"],
}
COLORS = {"thumb": (0.9, 0.1, 0.1, 1), "index": (1.0, 0.55, 0.0, 1), "middle": (0.95, 0.9, 0.1, 1),
          "ring": (0.1, 0.75, 0.2, 1), "pinky": (0.15, 0.35, 1.0, 1), "arm": (0.6, 0.6, 0.6, 1)}


def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def mat(name, rgba):
    m = bpy.data.materials.new(name)
    m.diffuse_color = rgba
    return m


def stick(a, b, radius, material):
    d = b - a
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=radius, depth=d.length, location=(a + b) / 2)
    ob = bpy.context.active_object
    ob.rotation_mode = "QUATERNION"
    ob.rotation_quaternion = d.to_track_quat("Z", "Y")
    ob.data.materials.append(material)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=radius * 1.4, location=b)
    bpy.context.active_object.data.materials.append(material)


def build(pose_name):
    clear()
    table = build_rig._APOSE if pose_name == "APOSE" else build_rig._TPOSE
    build_rig.rest_pose_table = lambda: table
    rig = build_rig.build_freemocap_armature(TAKE, f"rig_{pose_name}")
    bones = {b.name: (rig.matrix_world @ b.head_local, rig.matrix_world @ b.tail_local) for b in rig.data.bones}
    mats = {k: mat(k, v) for k, v in COLORS.items()}
    for finger, chain in FINGERS.items():
        for bn in chain:
            h, t = bones[f"{bn}.R"]
            stick(h, t, 0.0035, mats[finger])
    for bn in ("upper_arm.R", "forearm.R", "hand.R"):
        h, t = bones[bn]
        stick(h, t, 0.006, mats["arm"])
    rig.hide_render = True
    return bones


def measure(bones):
    tips = {f: bones[f"{chain[-1]}.R"][1] for f, chain in FINGERS.items()}
    knuckles = {f: bones[f"{chain[1]}.R"][0] for f, chain in FINGERS.items()}
    order = ["thumb", "index", "middle", "ring", "pinky"]
    wrist = bones["hand.R"][0]
    # palm plane: from the index and pinky knuckles and the wrist
    n = (knuckles["index"] - wrist).cross(knuckles["pinky"] - wrist).normalized()
    out = {"palm_normal": [round(c, 3) for c in n]}
    for a, b in zip(order[1:], order[2:]):
        d = tips[b] - tips[a]
        out[f"{a}-{b} tip gap mm"] = {
            "true 3D": round(d.length * 1000, 1),
            "seen from front (X,Z)": round(math.hypot(d.x, d.z) * 1000, 1),
            "seen from top (X,Y)": round(math.hypot(d.x, d.y) * 1000, 1),
        }
    mid = bones["f_middle.03.R"][1] - wrist
    out["wrist to middle tip mm"] = round(mid.length * 1000, 1)
    return out, wrist, tips, n


def camera(name, loc, look_at, ortho_scale):
    cam = bpy.data.cameras.new(name)
    cam.type = "ORTHO"
    cam.ortho_scale = ortho_scale
    ob = bpy.data.objects.new(name, cam)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    ob.rotation_mode = "QUATERNION"
    ob.rotation_quaternion = (look_at - loc).to_track_quat("-Z", "Y")
    return ob


def render(cam, path):
    sc = bpy.context.scene
    sc.camera = cam
    sc.render.engine = "BLENDER_WORKBENCH"
    sc.display.shading.light = "STUDIO"
    sc.display.shading.color_type = "MATERIAL"
    sc.render.resolution_x = 1400
    sc.render.resolution_y = 1400
    sc.render.film_transparent = False
    sc.world = bpy.data.worlds.new("w") if not sc.world else sc.world
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)


report = {}
for pose in ("APOSE", "TPOSE"):
    bones = build(pose)
    m, wrist, tips, n = measure(bones)
    report[pose] = m
    centre = (wrist + tips["middle"]) / 2
    views = {
        "front": centre + Vector((0, -1.0, 0)),   # what a modeler sees in Front view (numpad 1)
        "top": centre + Vector((0, 0, 1.0)),      # Top view (numpad 7)
        "palm": centre + n * 1.0,                 # looking straight at the palm plane
    }
    for vname, loc in views.items():
        cam = camera(f"cam_{vname}", loc, centre, 0.26)
        if vname == "top":
            cam.rotation_quaternion = (centre - loc).to_track_quat("-Z", "Y")
        render(cam, os.path.join(OUT, f"{pose}_right_hand_{vname}.png"))

with open(os.path.join(OUT, "measurements.json"), "w") as f:
    json.dump(report, f, indent=2)
print(json.dumps(report, indent=2))
