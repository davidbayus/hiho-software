"""Real Blender viewport screenshots for David (run in a Blender WINDOW, factory settings, quits by itself).
  Blender --factory-startup -p 60 60 1500 1000 --python gui_shots.py -- <mode> <out dir> [args]
modes:  survey <blend> <n>      n evenly spaced frames of the saved preview scene (to see what the motion is)
        play <blend> f1,f2,..   the saved preview scene at chosen frames
        rest <take>             today's A-pose and the new stance at rest, side by side
        hand <take> <frame>     a flat test glove bound to each build's hand bones, same frame, same view
The add-on on disk is not changed: the 1.5.12 edits are applied in memory (edits_1512.py)."""
import json, math, os, sys, traceback, types
import bpy
from mathutils import Euler, Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import edits_1512 as E  # noqa
argv = sys.argv[sys.argv.index("--") + 1:]
MODE, OUT = argv[0], argv[1]
LOG = os.path.join(OUT, f"gui_log_{MODE}.txt")


def log(*a):
    with open(LOG, "a") as f:
        f.write(" ".join(str(x) for x in a) + "\n")


def ctx():
    win = bpy.context.window_manager.windows[0]
    area = max((a for a in win.screen.areas if a.type == "VIEW_3D"), key=lambda a: a.width * a.height)
    region = [r for r in area.regions if r.type == "WINDOW"][0]
    return win, area, region


def ov():
    win, area, region = ctx()
    return bpy.context.temp_override(window=win, area=area, region=region, screen=win.screen)


def look(target, viewer_offset, dist, persp="PERSP"):
    win, area, region = ctx()
    r3d = area.spaces.active.region_3d
    r3d.view_perspective = persp
    r3d.view_rotation = Vector(viewer_offset).to_track_quat("Z", "Y")
    r3d.view_location = Vector(target)
    r3d.view_distance = dist


def shot(name):
    with ov():
        bpy.ops.screen.screenshot_area(filepath=os.path.join(OUT, name))
    log("shot", name)


def tidy_view(color_type="MATERIAL"):
    win, area, region = ctx()
    sp = area.spaces.active
    sp.shading.type = "SOLID"
    sp.shading.color_type = color_type
    sp.shading.light = "STUDIO"
    sp.overlay.show_stats = False
    sp.overlay.show_text = False
    sp.overlay.show_cursor = False
    sp.overlay.show_relationship_lines = False
    sp.overlay.show_axis_z = False
    sp.show_gizmo = False
    sp.lens = 50
    return sp


def load_mods():
    sys.path.insert(0, E.SOFTWARE)
    from HIHO_MOCAP.core import build_rig as ORIG, bind_to_rig, output_rig, virtual_landmarks, scene_clock
    src = open(ORIG.__file__).read()
    new = {}
    for v in "AB":
        mod = types.ModuleType(f"HIHO_MOCAP.core.build_rig_1512{v}")
        mod.__package__ = "HIHO_MOCAP.core"; mod.__file__ = ORIG.__file__
        sys.modules[mod.__name__] = mod
        exec(compile(E.apply(src, E.build_rig_edits(v)), f"build_rig_1512{v}.py", "exec"), mod.__dict__)
        new[v] = mod
    return ORIG, new, bind_to_rig, output_rig, virtual_landmarks, scene_clock


def text(body, loc, size=0.07, color=(0.95, 0.95, 0.95, 1)):
    cu = bpy.data.curves.new("label", "FONT"); cu.body = body; cu.size = size; cu.align_x = "CENTER"
    ob = bpy.data.objects.new("LABEL", cu); ob.location = loc; ob.rotation_euler = (math.radians(90), 0, 0)
    ob.color = color
    bpy.context.collection.objects.link(ob)
    return ob


def steps():
    with ov():
        bpy.ops.screen.screen_full_area(use_hide_panels=True)
    yield 1.5
    scene = bpy.context.scene
    if MODE in ("survey", "play"):
        scene = bpy.context.scene            # the .blend is opened from the command line (a file load would stop this timer)
        sp = tidy_view()
        rig = [o for o in bpy.data.objects if o.type == "ARMATURE"][0]
        rig.show_in_front = True
        for o in bpy.data.objects:
            o.select_set(False)
        if MODE == "survey":
            n = int(argv[3]); frames = [1 + round(i * (scene.frame_end - 1) / (n - 1)) for i in range(n)]
        else:
            frames = [int(x) for x in argv[3].split(",")]
        hips = [o for o in bpy.data.objects if o.name.startswith("hiho_hips_center")][0]
        for f in frames:
            scene.frame_set(f)
            bpy.context.view_layer.update()
            c = hips.matrix_world.translation
            look((c.x, c.y, 0.95), (-0.45, -1.0, 0.28), 3.6 if MODE == "survey" else 2.45)
            yield 0.6
            shot(f"{MODE}_f{f:04d}.png")
            yield 0.2
        return
    ORIG, NEW, bind_to_rig, output_rig, virtual_landmarks, scene_clock = load_mods()
    TAKE = argv[2]
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)

    def build(mod, name, parent=None, table=None):
        keep = mod.rest_pose_table
        if table is not None:
            mod.rest_pose_table = lambda: table
        try:
            with ov():
                return mod.build_freemocap_armature(TAKE, name, parent_object=parent)
        finally:
            mod.rest_pose_table = keep

    if MODE == "rest":
        sp = tidy_view("OBJECT")
        a = build(ORIG, "TODAY"); b = build(NEW["B"], "NEW")
        a.location.x, b.location.x = 0.95, -0.95
        for r in (a, b):
            r.show_in_front = True; r.select_set(False)
        text("Today (1.5.11 A-pose)", (0.95, 0, 1.78)); text("New stance (1.5.12 A-pose)", (-0.95, 0, 1.78))
        bpy.context.view_layer.objects.active = None
        look((0, 0, 0.95), (0, -1, 0), 2.9, "ORTHO")
        yield 1.0
        shot("rest_front.png")
        look((0, 0, 0.9), (-0.55, -1.0, 0.35), 3.5)
        yield 1.0
        shot("rest_threequarter.png")
        look((-0.95, 0, 0.9), (-1, 0, 0), 2.6, "ORTHO")
        a.hide_set(True)
        yield 1.0
        shot("rest_new_side.png")
        return

    if MODE == "hand":
        FRAME = int(argv[3]); SIDE = argv[4] if len(argv) > 4 else "R"
        sp = tidy_view("OBJECT")
        with ov():
            skelly = output_rig.spawn_skelly_from_recording(TAKE)
            virtual_landmarks.ensure_virtual_empties(TAKE, skelly)
        scene_clock.set_scene_clock_from_take(scene, os.path.join(TAKE, "output_data", "mediapipe_body_3d_xyz.npy"))
        builds = (("1_installed_today", ORIG, "Installed today (1.5.11)"),
                  ("2_table_as_written", NEW["A"], "New stance, table as written"),
                  ("3_rolls_corrected", NEW["B"], "New stance, rolls corrected"))
        rigs, gloves = {}, {}
        BACK, PALM = (0.16, 0.38, 0.85, 1), (0.95, 0.55, 0.15, 1)
        fingers = [f"{f}.0{j}" for f in ("thumb", "f_index", "f_middle", "f_ring", "f_pinky") for j in (1, 2, 3)]

        def slab(name, rig, bone, n, width, thick, grow=1.0):
            """Two flat boxes glued to one bone: blue = back of the hand side, orange = palm side."""
            b = rig.data.bones[bone]
            h, t = b.head_local, b.tail_local
            y = (t - h).normalized(); z = (n - n.dot(y) * y).normalized(); x = y.cross(z)
            L = (t - h).length * grow
            out = []
            for sign, col in ((1, BACK), (-1, PALM)):
                me = bpy.data.meshes.new(name)
                hw, ht = width / 2, thick / 2
                vs = [(sx * hw, yy, zz) for yy in (0, L) for sx in (-1, 1) for zz in (0, sign * ht * 2)]
                me.from_pydata(vs, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
                ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob)
                ob.color = col
                M = Matrix((x, y, z)).transposed().to_4x4(); M.translation = h
                ob.parent = rig; ob.parent_type = "BONE"; ob.parent_bone = bone
                bpy.context.view_layer.update()
                ob.matrix_world = rig.matrix_world @ M
                out.append(ob)
            return out

        for key, mod, title in builds:
            rig = build(mod, f"RIG_{key}", parent=skelly)
            rig.data.pose_position = "REST"
            bpy.context.view_layer.update()
            objs = []
            for s in "RL":
                w = rig.data.bones[f"hand.{s}"].head_local
                k1, k4 = rig.data.bones[f"palm.01.{s}"].tail_local, rig.data.bones[f"palm.04.{s}"].tail_local
                n = (k1 - w).cross(k4 - w).normalized()
                if n.z < 0:
                    n = -n                       # back of the hand = the side that faces up at rest
                objs += slab(f"glove_{key}_palm_{s}", rig, f"hand.{s}", n, (k1 - k4).length * 1.15, 0.022, grow=1.0)
                for fb in fingers:
                    objs += slab(f"glove_{key}_{fb}_{s}", rig, f"{fb}.{s}", n, 0.017, 0.012)
            rigs[key], gloves[key] = rig, objs
        yield 0.5
        # picture 0: the glove at rest on the new rig (how it was "modeled")
        for key in rigs:
            for o in [rigs[key]] + gloves[key]:
                o.hide_set(key != "3_rolls_corrected")
        for o in skelly.children_recursive:
            if o.type == "EMPTY":
                o.hide_set(True)
        rigs["3_rolls_corrected"].show_in_front = False
        rb = rigs["3_rolls_corrected"]
        c = rb.matrix_world @ rb.data.bones[f"hand.{SIDE}"].tail_local
        sx = -1 if SIDE == "R" else 1
        look(c, (sx * 0.35, -0.7, 1.0), 0.46)
        yield 1.0
        shot("hand_0_glove_at_rest.png")
        # now play the take
        for key, (k2, mod, title) in zip(rigs, builds):
            rig = rigs[key]
            rig.data.pose_position = "POSE"
            bind_to_rig.clear_hiho_constraints(rig)
            bind_to_rig.apply_constraints(rig, skelly)
        scene.frame_set(FRAME)
        bpy.context.view_layer.update()
        rb = rigs["3_rolls_corrected"]
        pb = rb.pose.bones[f"hand.{SIDE}"]
        c = rb.matrix_world @ pb.tail
        hand_z = (rb.matrix_world @ pb.matrix).col[2].xyz.normalized()     # back of the hand, per the constraint
        hand_y = (rb.matrix_world @ pb.matrix).col[1].xyz.normalized()
        slab_b = [o for o in gloves["3_rolls_corrected"] if o.name.startswith(f"glove_3_rolls_corrected_palm_{SIDE}")][0]
        back = slab_b.matrix_world.col[2].xyz.normalized()                 # the back of the test glove in the corrected build
        viewer = (back * 1.0 + hand_y * -0.25 + Vector((0, 0, 0.2))).normalized()
        knuckles = [o for o in skelly.children_recursive if any(o.name.startswith(f"hiho_{'right' if SIDE == 'R' else 'left'}_hand_{k}")
                    for k in ("wrist", "index_finger_mcp", "middle_finger_mcp", "ring_finger_mcp", "pinky_mcp", "thumb_cmc",
                              "index_finger_tip", "middle_finger_tip", "ring_finger_tip", "pinky_tip", "thumb_tip"))]
        json.dump({"frame": FRAME, "hand_center": list(c), "viewer": list(viewer)}, open(os.path.join(OUT, "hand_view.json"), "w"))
        for key in rigs:
            for k2 in rigs:
                for o in [rigs[k2]] + gloves[k2]:
                    o.hide_set(k2 != key)
            rigs[key].show_in_front = False
            for o in knuckles:
                o.hide_set(False); o.empty_display_type = "SPHERE"; o.empty_display_size = 0.007; o.show_in_front = True
            look(c, viewer, 0.44)
            yield 1.0
            shot(f"hand_{key}_f{FRAME:04d}.png")
            look(c, (sx * 0.9, -1.0, 0.5), 1.9)
            yield 0.8
            shot(f"arm_{key}_f{FRAME:04d}.png")
        return


_gen = None


def tick():
    global _gen
    try:
        if _gen is None:
            _gen = steps()
        return next(_gen)
    except StopIteration:
        log("DONE")
        bpy.ops.wm.quit_blender()
        return None
    except Exception:  # noqa: BLE001
        log("FAILED", traceback.format_exc())
        bpy.ops.wm.quit_blender()
        return None


bpy.app.timers.register(tick, first_interval=3.0, persistent=True)
