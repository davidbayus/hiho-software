"""Blender window, factory startup: the right hand through frames 1216-1336 (2 s), camera riding on the hand
(the steadied hand's own frame, same for both), drawn before and after Steady hands. Quits unsaved."""
import os, sys
import bpy
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import steady_gui as g
CLIP = os.path.join(HERE, "steady_clip"); os.makedirs(CLIP, exist_ok=True)
F0, F1 = 1216, 1336


def run():
    from HIHO_MOCAP.core.output_rig import spawn_skelly_from_recording
    from HIHO_MOCAP.core.virtual_landmarks import ensure_virtual_empties
    from HIHO_MOCAP.core.build_rig import build_freemocap_armature
    from HIHO_MOCAP.core.bind_to_rig import apply_constraints, clear_hiho_constraints, strip_dup_suffix
    from HIHO_MOCAP.core.loader import MEDIAPIPE_RIGHT_HAND_LANDMARK_NAMES
    sc = bpy.context.scene; sc.render.fps = 60; sc.frame_start = 1; sc.frame_end = 3600
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    root = spawn_skelly_from_recording(g.TAKE); ensure_virtual_empties(g.TAKE, root)
    rig = build_freemocap_armature(recording_folder=g.TAKE, rig_name="RIG", parent_object=root)
    clear_hiho_constraints(rig); apply_constraints(rig, root)
    win, area, space, region = g.view3d(); ov = space.overlay
    for attr in ("show_floor", "show_axis_x", "show_axis_y", "show_axis_z", "show_cursor", "show_relationship_lines", "show_text"):
        if hasattr(ov, attr): setattr(ov, attr, False)
    empties = {strip_dup_suffix(o.name): o for o in root.children_recursive if o.type == "EMPTY"}
    for o in empties.values(): o.hide_set(True)
    root.hide_set(True)
    for o in bpy.context.selected_objects: o.select_set(False)
    names = ["hiho_" + n for n in MEDIAPIPE_RIGHT_HAND_LANDMARK_NAMES]
    Y = np.load(os.path.join(HERE, "steady_right_after.npy"))
    stash = {}
    for k, nm in enumerate(names):
        stash[nm] = g.get_curve(empties[nm]); g.set_values(empties[nm], Y[:, k])
    for nm, arr in {"hiho_right_index": Y[:, 5], "hiho_right_pinky": Y[:, 17], "hiho_right_thumb": Y[:, 2], "hiho_right_hand_middle": (Y[:, 5] + Y[:, 17]) / 2}.items():
        if nm in empties:
            stash[nm] = g.get_curve(empties[nm]); g.set_values(empties[nm], arr)
    views = {}
    for fr in range(F0, F1):
        sc.frame_set(fr); views[fr] = g.hand_view(rig, "R")
        g.OUT = CLIP; g.draw(f"after_{fr:05d}", views[fr], half=0.13, size=800)
    for nm, vals in stash.items():
        g.restore(empties[nm], vals)
    for fr in range(F0, F1):
        sc.frame_set(fr); g.draw(f"before_{fr:05d}", views[fr], half=0.13, size=800)
    g.log("clip done", len(os.listdir(CLIP)))


def tick():
    import traceback
    try:
        run()
    except Exception:
        g.log(traceback.format_exc())
    bpy.ops.wm.quit_blender()


bpy.app.timers.register(tick, first_interval=2.0)
