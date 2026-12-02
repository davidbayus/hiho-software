"""Run INSIDE a Blender 5.2 window (not background): build four rigs side by side, all scaled so the hip joints sit at
the same height, take real viewport screenshots, save one .blend for David, quit.
  ARP     Auto-Rig Pro's Add Armature > Human (its reference bones, the ones a user fits to the mesh)
  RIGIFY  Rigify's Add > Armature > Human (Meta-Rig)
  TODAY   the HIHO rig as the add-on builds it today (A-pose, bone lengths from a real take)
  NEW     HIHO approved, a mockup: public-data limb lengths, the standard hand, and slight elbow and knee bends like Rigify's
Writes only into OUT and the SAVE path."""
import json
import math
import os
import sys
import traceback

import bpy
from mathutils import Euler, Matrix, Vector

argv = sys.argv[sys.argv.index("--") + 1:]
OUT, SAVE = argv[0], argv[1]
SOFTWARE = "/Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE"
TAKE = "/Users/davidbayus/Desktop/HIHO_ALL/HIHO_CAPTURES/2026-11-25_15-19-23"
sys.path.insert(0, SOFTWARE)
LOG = os.path.join(OUT, "gui_log.txt")
H = 1.75
HIP = 0.53 * H
XS = {"ARP": -3.3, "ARPST": -1.1, "TODAY": 1.1, "RIGIFY": 3.3, "NEW": 5.5}
TITLES = {"ARP": "Auto-Rig Pro", "ARPST": "HIHO, Auto-Rig Pro stance", "TODAY": "HIHO today", "RIGIFY": "Rigify", "NEW": "HIHO, Rigify bends"}
ELBOW_BEND, KNEE_BEND = 20.0, 10.0          # degrees, about what Rigify's metarig has (21.5 and 10)
FAN = {"thumb": 45.0, "index": 17.0, "middle": 5.5, "ring": -7.3, "pinky": -19.0}
HIHO_FINGERS = {
    "thumb": ["thumb.carpal", "thumb.01", "thumb.02", "thumb.03"],
    "index": ["palm.01", "f_index.01", "f_index.02", "f_index.03"],
    "middle": ["palm.02", "f_middle.01", "f_middle.02", "f_middle.03"],
    "ring": ["palm.03", "f_ring.01", "f_ring.02", "f_ring.03"],
    "pinky": ["palm.04", "f_pinky.01", "f_pinky.02", "f_pinky.03"],
}
RIGIFY_FINGERS = {"thumb": ["thumb.01", "thumb.02", "thumb.03"],
                  **{f: [p] + [f"f_{f}.0{i}" for i in (1, 2, 3)] for f, p in
                     (("index", "palm.01"), ("middle", "palm.02"), ("ring", "palm.03"), ("pinky", "palm.04"))}}
rigs = {}          # key -> {"objs": [...], "root": empty, "arm": armature}
report = {}


def log(*a):
    with open(LOG, "a") as f:
        f.write(" ".join(str(x) for x in a) + "\n")


def ctx():
    win = bpy.context.window_manager.windows[0]
    areas = [a for a in win.screen.areas if a.type == "VIEW_3D"]
    area = max(areas, key=lambda a: a.width * a.height)
    region = [r for r in area.regions if r.type == "WINDOW"][0]
    return win, area, region


def ov():
    win, area, region = ctx()
    return bpy.context.temp_override(window=win, area=area, region=region, screen=win.screen)


def object_mode():
    if bpy.context.object and bpy.context.object.mode != "OBJECT":
        bpy.ops.object.mode_set(mode="OBJECT")


def new_root(key, objs, hip_z):
    root = bpy.data.objects.new(f"ROOT_{key}", None)
    bpy.context.scene.collection.objects.link(root)
    for o in objs:
        if o.parent is None:
            o.parent = root
    f = HIP / hip_z
    root.scale = (f, f, f)
    root.location = (XS[key], 0, 0)
    rigs[key]["root"] = root
    rigs[key]["scale"] = f


def label(key):
    cu = bpy.data.curves.new(f"LABEL_{key}", "FONT")
    cu.body = TITLES[key]
    cu.size = 0.13
    cu.align_x = "CENTER"
    ob = bpy.data.objects.new(f"LABEL_{key}", cu)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = (XS[key], 0, 2.12)
    ob.rotation_euler = (math.radians(90), 0, 0)


# ---------------- builders ----------------
def build_arp():
    before = set(bpy.data.objects)
    bpy.ops.arp.append_arp(rig_preset="human")
    object_mode()
    new = [o for o in bpy.data.objects if o not in before]
    arm = None
    for o in new:
        if o.type == "ARMATURE" and any(b.name.endswith("_ref.r") for b in o.data.bones):
            arm = o
    log("ARP new objects:", [(o.name, o.type, o.hide_viewport, o.hide_get()) for o in new])
    log("ARP collections:", [(c.name, c.is_visible) for c in arm.data.collections_all])
    for c in arm.data.collections_all:
        c.is_visible = (c.name == "Reference")
    for b in arm.data.bones:
        b.hide = not (b.name.endswith("_ref.r") or b.name.endswith("_ref.l") or b.name.endswith("_ref.x"))
    try:
        arm.data.show_bone_custom_shapes = False
    except AttributeError:
        log("no show_bone_custom_shapes")
    log("ARP mode after append:", arm.mode, "| non-ref bones not hidden:",
        sum(1 for b in arm.data.bones if "_ref." not in b.name and not b.hide),
        "| ref bones:", sum(1 for b in arm.data.bones if "_ref." in b.name))
    arm.hide_set(False)
    arm.hide_viewport = False
    rigs["ARP"] = {"objs": new, "arm": arm}
    hip = arm.matrix_world @ arm.data.bones["thigh_ref.r"].head_local
    log("ARP ref bones:", sorted(b.name for b in arm.data.bones if "_ref." in b.name))
    new_root("ARP", new, hip.z)


def build_rigify():
    before = set(bpy.data.objects)
    bpy.ops.preferences.addon_enable(module="rigify")
    bpy.ops.object.armature_human_metarig_add()
    object_mode()
    new = [o for o in bpy.data.objects if o not in before]
    arm = [o for o in new if o.type == "ARMATURE"][0]
    rigs["RIGIFY"] = {"objs": new, "arm": arm}
    new_root("RIGIFY", new, (arm.matrix_world @ arm.data.bones["thigh.R"].head_local).z)


def hiho_build(name, lengths=None):
    from HIHO_MOCAP.core import build_rig
    build_rig.rest_pose_table = lambda: build_rig._APOSE
    orig = build_rig.measure_bone_lengths
    if lengths is not None:
        build_rig.measure_bone_lengths = lambda folder: dict(lengths)
    try:
        before = set(bpy.data.objects)
        arm = build_rig.build_freemocap_armature(TAKE, name)
        object_mode()
    finally:
        build_rig.measure_bone_lengths = orig
    return arm, [o for o in bpy.data.objects if o not in before], orig


def public_lengths(take_lengths):
    L = dict(take_lengths)
    for n in list(L):                                    # make left and right the same
        if n.endswith(".R") and n[:-2] + ".L" in L:
            avg = (L[n] + L[n[:-2] + ".L"]) / 2
            L[n] = L[n[:-2] + ".L"] = avg
    s = 0.245 * H / L["thigh.R"]
    L = {n: v * s for n, v in L.items()}
    for side in ("R", "L"):
        L[f"upper_arm.{side}"] = 0.186 * H
        L[f"forearm.{side}"] = 0.146 * H
        L[f"thigh.{side}"] = 0.245 * H
        L[f"shin.{side}"] = 0.246 * H
    chain = sum(L[f"{b}.R"] for b in HIHO_FINGERS["middle"])
    k = 0.108 * H / chain                               # wrist to middle fingertip = hand length
    for n in list(L):
        if n.split(".")[0] in ("hand", "palm", "thumb", "f_index", "f_middle", "f_ring", "f_pinky"):
            L[n] *= k
    return L


def t_dir(fan_deg, curl_deg):
    z, c = math.radians(fan_deg), math.radians(curl_deg)
    return Vector((-math.cos(z) * math.cos(c), -math.sin(z) * math.cos(c), -math.sin(c)))


def edit_new_rig(arm):
    """Standard hand on both sides (right computed, left mirrored), then the elbows and knees moved out of line."""
    bpy.context.view_layer.objects.active = arm
    for o in bpy.context.selected_objects:
        o.select_set(False)
    arm.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm.data.edit_bones
    swing = Matrix.Rotation(math.radians(-45), 3, "Y")
    wrist = eb["hand.R"].head.copy()
    for finger, chain in HIHO_FINGERS.items():
        p, curl = wrist.copy(), 0.0
        for i, n in enumerate(chain):
            L = eb[f"{n}.R"].length
            if i >= 1:
                curl += 5.0 if finger == "thumb" else 8.0
            q = p + (swing @ t_dir(FAN[finger], curl)).normalized() * L
            eb[f"{n}.R"].head, eb[f"{n}.R"].tail = p, q
            p = q
    for finger, chain in HIHO_FINGERS.items():
        for n in chain:
            r, l = eb[f"{n}.R"], eb[f"{n}.L"]
            l.head = Vector((-r.head.x, r.head.y, r.head.z))
            l.tail = Vector((-r.tail.x, r.tail.y, r.tail.z))
    for side in ("R", "L"):
        ua = eb[f"upper_arm.{side}"]
        ua.tail = ua.tail + Vector((0, 1, 0)) * ua.length * math.sin(math.radians(ELBOW_BEND / 2))   # elbow back
        th = eb[f"thigh.{side}"]
        th.tail = th.tail + Vector((0, -1, 0)) * th.length * math.sin(math.radians(KNEE_BEND / 2))   # knee forward
    bpy.ops.object.mode_set(mode="OBJECT")


def build_arpst():
    """HIHO's own 63 bones, lengths from public data, every bone aimed the way its Auto-Rig Pro counterpart points."""
    from HIHO_MOCAP.core import build_rig
    arpa = rigs["ARP"]["arm"]

    def P(n, end):
        b = arpa.data.bones[n]
        return arpa.matrix_world @ (b.head_local if end == "head" else b.tail_local)

    def d(a, ae, b, be):
        return (P(b, be) - P(a, ae)).normalized()

    dirs = {}
    for S, s_ in (("R", "r"), ("L", "l")):
        bone = lambda n: (f"{n}_ref.{s_}", "head", f"{n}_ref.{s_}", "tail")
        dirs[f"shoulder.{S}"] = d(*bone("shoulder"))
        dirs[f"upper_arm.{S}"] = d(*bone("arm"))
        dirs[f"forearm.{S}"] = d(*bone("forearm"))
        dirs[f"hand.{S}"] = d(*bone("hand"))
        dirs[f"thigh.{S}"] = d(*bone("thigh"))
        dirs[f"shin.{S}"] = d(*bone("leg"))
        dirs[f"foot.{S}"] = d(f"foot_ref.{s_}", "head", f"toes_ref.{s_}", "tail")
        dirs[f"heel.02.{S}"] = d(f"foot_ref.{s_}", "head", f"foot_heel_ref.{s_}", "head")
        for i, f in enumerate(("index", "middle", "ring", "pinky"), start=1):
            dirs[f"palm.0{i}.{S}"] = d(f"hand_ref.{s_}", "head", f"{f}1_ref.{s_}", "head")
            for j in (1, 2, 3):
                dirs[f"f_{f}.0{j}.{S}"] = d(*bone(f"{f}{j}"))
        dirs[f"thumb.carpal.{S}"] = d(f"hand_ref.{s_}", "head", f"thumb1_ref.{s_}", "head")
        for j in (1, 2, 3):
            dirs[f"thumb.0{j}.{S}"] = d(*bone(f"thumb{j}"))
    lengths = public_lengths(build_rig.measure_bone_lengths(TAKE))
    arm, new, _ = hiho_build("HIHO_ARP_stance_mockup", lengths)
    bpy.context.view_layer.objects.active = arm
    for o in bpy.context.selected_objects:
        o.select_set(False)
    arm.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm.data.edit_bones
    newpos = {}
    for name, info in build_rig._ARMATURE_DEFINITION.items():
        b = eb[name]
        L = b.length
        if info["parent"] is None:
            head = b.head.copy()
        else:
            ph, pt = newpos[info["parent"]]
            head = ph if info["parent_position"] == "head" else pt
        newpos[name] = (head, head + dirs.get(name, (b.tail - b.head).normalized()) * L)
    for name, (h, t) in newpos.items():
        eb[name].head, eb[name].tail = h, t
    bpy.ops.object.mode_set(mode="OBJECT")
    low = min(min(b.head_local.z, b.tail_local.z) for b in arm.data.bones
              if b.name.split(".")[0] in ("foot", "heel"))
    arm.location.z -= low                                 # feet back on the floor after the knee bend
    bpy.context.view_layer.update()
    log("ARPST bones aimed like ARP:", len([n for n in newpos if n in dirs]), "of", len(newpos))
    rigs["ARPST"] = {"objs": new, "arm": arm}
    new_root("ARPST", new, (arm.matrix_world @ arm.data.bones["thigh.R"].head_local).z)


def build_hiho():
    arm, new, orig = hiho_build("HIHO_today")
    rigs["TODAY"] = {"objs": new, "arm": arm}
    new_root("TODAY", new, (arm.matrix_world @ arm.data.bones["thigh.R"].head_local).z)
    lengths = public_lengths(orig(TAKE))
    arm2, new2, _ = hiho_build("HIHO_approved_mockup", lengths)
    edit_new_rig(arm2)
    rigs["NEW"] = {"objs": new2, "arm": arm2}
    new_root("NEW", new2, (arm2.matrix_world @ arm2.data.bones["thigh.R"].head_local).z)


# ---------------- measuring ----------------
def W(arm, name, end):
    b = arm.data.bones[name]
    return arm.matrix_world @ (b.head_local if end == "head" else b.tail_local)


def measure(key, arm, names, fingers):
    up, lo, th, sh, hand = names
    r = {}
    try:
        u = W(arm, up, "tail") - W(arm, up, "head")
        l = W(arm, lo, "tail") - W(arm, lo, "head")
        r["arm_below_horizontal_deg"] = round(math.degrees(math.atan2(-u.z, math.hypot(u.x, u.y))), 1)
        r["elbow_bend_deg"] = round(math.degrees(u.angle(l)), 1)
        t = W(arm, th, "tail") - W(arm, th, "head")
        s = W(arm, sh, "tail") - W(arm, sh, "head")
        r["knee_bend_deg"] = round(math.degrees(t.angle(s)), 1)
        wrist = W(arm, hand, "head")
        tips = {f: W(arm, c[-1], "tail") for f, c in fingers.items()}
        kn = {f: W(arm, c[1] if len(c) == 4 else c[0], "head") for f, c in fingers.items()}
        n = (kn["index"] - wrist).cross(kn["pinky"] - wrist).normalized()
        r["palm_faces_down"] = round(-n.z if n.z < 0 else n.z, 2)
        hl = (tips["middle"] - wrist).length
        order = ["index", "middle", "ring", "pinky"]
        r["fingertip_gaps_as_pct_of_hand"] = [round((tips[b] - tips[a]).length / hl * 100, 1) for a, b in zip(order[:-1], order[1:])]
        curls = []
        for f in order:
            c = fingers[f]
            d1 = W(arm, c[-3], "tail") - W(arm, c[-3], "head")
            d3 = W(arm, c[-1], "tail") - W(arm, c[-1], "head")
            curls.append(round(math.degrees(d1.angle(d3)), 1))
        r["finger_curl_deg"] = curls
        r["hand_center"] = list((wrist + tips["middle"]) / 2)
    except Exception as e:  # noqa: BLE001
        r["error"] = repr(e)
    report[key] = r


def arp_fingers(arm):
    out = {}
    for f in ("thumb", "index", "middle", "ring", "pinky"):
        out[f] = sorted(b.name for b in arm.data.bones if b.name.startswith(f) and b.name.endswith("_ref.r"))
    return out


# ---------------- views + screenshots ----------------
def set_view(rot_euler, loc, dist, persp="ORTHO"):
    win, area, region = ctx()
    r3d = area.spaces.active.region_3d
    r3d.view_perspective = persp
    r3d.view_rotation = Euler(rot_euler).to_quaternion()
    r3d.view_location = Vector(loc)
    r3d.view_distance = dist


def shot(name):
    with ov():
        bpy.ops.screen.screenshot_area(filepath=os.path.join(OUT, name))
    log("shot", name)


FRONT = (math.radians(90), 0, 0)
SIDE = (math.radians(90), 0, math.radians(90))          # looking from the character's left, front of body to the right
TOP = (0, 0, 0)
THREEQ = (math.radians(72), 0, math.radians(-28))
HAND34 = (math.radians(48), 0, math.radians(-30))


def steps():
    with ov():
        bpy.ops.screen.screen_full_area(use_hide_panels=True)
    yield 1.5
    win, area, region = ctx()
    sp = area.spaces.active
    sp.shading.type = "SOLID"
    sp.overlay.show_stats = False
    sp.lens = 50
    for o in list(bpy.data.objects):          # the default cube, camera and light
        bpy.data.objects.remove(o)
    with ov():
        build_arp()
        build_rigify()
        build_hiho()
        build_arpst()
        for k in XS:
            label(k)
    for k, d in rigs.items():
        d["arm"].show_in_front = True
        d["arm"].data.display_type = "OCTAHEDRAL"
    for o in rigs["ARP"]["objs"]:
        if o is not rigs["ARP"]["arm"]:
            o.hide_set(True)                 # ARP's control shapes and helper rig: hidden, as ARP keeps them
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    sp.overlay.show_relationship_lines = False
    for k in XS:
        rigs[k]["root"].empty_display_size = 0.001
        rigs[k]["root"].hide_set(True)
    sp.overlay.show_cursor = False
    bpy.context.view_layer.update()
    measure("ARP", rigs["ARP"]["arm"], ("arm_ref.r", "forearm_ref.r", "thigh_ref.r", "leg_ref.r", "hand_ref.r"), arp_fingers(rigs["ARP"]["arm"]))
    measure("RIGIFY", rigs["RIGIFY"]["arm"], ("upper_arm.R", "forearm.R", "thigh.R", "shin.R", "hand.R"), {f: [n + ".R" for n in c] for f, c in RIGIFY_FINGERS.items()})
    for k in ("TODAY", "NEW", "ARPST"):
        measure(k, rigs[k]["arm"], ("upper_arm.R", "forearm.R", "thigh.R", "shin.R", "hand.R"), {f: [n + ".R" for n in c] for f, c in HIHO_FINGERS.items()})
    with open(os.path.join(OUT, "compare_measurements.json"), "w") as f:
        json.dump(report, f, indent=2)
    yield 1.0
    set_view(FRONT, (1.1, 0, 1.05), 9.6)
    yield 1.0
    shot("A_all_front.png")
    yield 0.3
    set_view(FRONT, (-1.1, 0, 1.0), 5.6)
    yield 1.0
    shot("A2_three_front.png")
    yield 0.3
    set_view(THREEQ, (-1.1, 0, 0.95), 6.4, "PERSP")
    yield 1.0
    shot("B_all_threequarter.png")
    yield 0.3
    def only(key):
        for k in XS:
            for o in (rigs[k]["arm"], bpy.data.objects[f"LABEL_{k}"]):
                o.hide_set(key is not None and k != key)
    for i, k in enumerate(("ARP", "ARPST", "TODAY")):
        only(k)
        set_view(SIDE, (XS[k], 0, 1.0), 2.9)
        yield 0.8
        shot(f"C{i + 1}_{k}_side.png")
        yield 0.3
    only(None)
    for i, k in enumerate(("ARP", "ARPST", "TODAY")):
        c = report[k].get("hand_center")
        if not c:
            continue
        set_view(HAND34, c, 0.42, "PERSP")
        yield 0.8
        shot(f"D{i + 1}_{k}_hand_threequarter.png")
        yield 0.3
        set_view(TOP, c, 0.36)
        yield 0.8
        shot(f"E{i + 1}_{k}_hand_top.png")
        yield 0.3
    with ov():
        bpy.ops.screen.back_to_previous()
    yield 0.8
    set_view(FRONT, (1.1, 0, 1.05), 9.6)
    bpy.ops.wm.save_as_mainfile(filepath=SAVE)
    log("saved", SAVE)


_gen = None


def tick():
    global _gen
    try:
        if _gen is None:
            _gen = steps()
        return next(_gen)
    except StopIteration:
        bpy.ops.wm.quit_blender()
        return None
    except Exception:  # noqa: BLE001
        log("FAILED", traceback.format_exc())
        bpy.ops.wm.quit_blender()
        return None


bpy.app.timers.register(tick, first_interval=3.0)
