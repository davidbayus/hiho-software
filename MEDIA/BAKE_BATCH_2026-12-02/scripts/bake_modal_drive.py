"""Planner's driver (Fable, 2026-12-02) for bake_modal_proto.py. Needs a WINDOW and the flag --enable-event-simulate:
  Blender --factory-startup --enable-event-simulate --python bake_modal_drive.py
1. Press the modal Bake, then a simulated Escape: nothing may have changed.
2. Press it again and let it finish: its curves are dumped for comparison with the straight-through bake.
Quits unsaved. Env: HIHO_TREE_PARENT (folder holding HIHO_MOCAP), BAKE_MODAL_OUT (folder for results),
BAKE_OP (operator to press, default hiho_proto.bake_modal).
"""
import json, os, sys, time, traceback
import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PARENT = os.environ.get("HIHO_TREE_PARENT", "/Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE")
OUT = os.environ["BAKE_MODAL_OUT"]
OP = os.environ.get("BAKE_OP", "hiho_proto.bake_modal")
sys.path.insert(0, HERE); sys.path.insert(1, PARENT)
TAKE = "/Users/davidbayus/Desktop/HIHO_ALL/HIHO_CAPTURES/2026-11-25_15-19-23"
NAME = os.path.basename(TAKE)
R = {"op": OP, "blender": bpy.app.version_string}
S = {"n": 0, "waited": 0.0}


def log(*a):
    open(os.path.join(OUT, "drive_log.txt"), "a").write(" ".join(str(x) for x in a) + "\n")


def ctx():
    win = bpy.context.window_manager.windows[0]
    area = [a for a in win.screen.areas if a.type == "VIEW_3D"][0]
    region = [r for r in area.regions if r.type == "WINDOW"][0]
    return win, area, region


def press(*args):
    mod, name = OP.split(".")
    return getattr(getattr(bpy.ops, mod), name)(*args)


def snap():
    scn = bpy.context.scene
    arm = bpy.data.objects["HIHO_MOCAP_Rig_" + NAME]; root = bpy.data.objects["HIHO_MOCAP_Skelly_" + NAME]
    empties = [o for o in [root, *root.children_recursive] if o.type == 'EMPTY']
    ad = arm.animation_data
    return {"constraints": sum(1 for pb in arm.pose.bones for c in pb.constraints if c.name.startswith("HIHO_")),
            "action": ad.action.name if ad and ad.action else None, "frame": scn.frame_current,
            "empties": len(empties), "hidden_empties": sum(1 for o in empties if o.hide_get()),
            "actions_in_file": len(bpy.data.actions), "active": bpy.context.view_layer.objects.active.name,
            "basis_identity": bool(all(np.allclose(np.array(pb.matrix_basis), np.eye(4), atol=1e-7) for pb in arm.pose.bones))}


def dump(path):
    from HIHO_MOCAP.operators.bake_animation import _iter_fcurves
    scn = bpy.context.scene
    arm = bpy.data.objects["HIHO_MOCAP_Rig_" + NAME]
    action = arm.animation_data.action
    d = {}
    meta = {"action": action.name, "slot": arm.animation_data.action_slot.identifier if arm.animation_data.action_slot else None,
            "layers": len(action.layers), "strips": [s.type for l in action.layers for s in l.strips], "curves": 0,
            "constraints_left": sum(1 for pb in arm.pose.bones for c in pb.constraints if c.name.startswith("HIHO_")),
            "frame_current": scn.frame_current, "order": []}
    for fc in _iter_fcurves(action):
        key = f"{fc.data_path}[{fc.array_index}]"; n = len(fc.keyframe_points)
        co = np.empty(2 * n); hl = np.empty(2 * n); hr = np.empty(2 * n)
        fc.keyframe_points.foreach_get("co", co); fc.keyframe_points.foreach_get("handle_left", hl); fc.keyframe_points.foreach_get("handle_right", hr)
        d[key + "|co"] = co; d[key + "|hl"] = hl; d[key + "|hr"] = hr
        kinds = sorted({(k.interpolation, k.handle_left_type, k.handle_right_type, k.type, k.easing) for k in fc.keyframe_points})
        meta["order"].append([key, fc.group.name if fc.group else None, n, fc.auto_smoothing, fc.extrapolation, [list(k) for k in kinds], fc.mute, fc.lock])
        meta["curves"] += 1
    f0, f1 = scn.frame_start, scn.frame_end
    poses = {}
    for f in (f0, (f0 + f1) // 2, f1):
        scn.frame_set(f); poses[str(f)] = np.array([np.array(pb.matrix) for pb in arm.pose.bones])
    scn.frame_set(meta["frame_current"])
    np.savez_compressed(path, **d, **{"pose_" + k: v for k, v in poses.items()})
    json.dump({"meta": meta, "timings": R, "mode": "modal", "blender": bpy.app.version_string}, open(path + ".json", "w"), indent=1)


def last():
    if OP.startswith("hiho_proto"):
        import bake_modal_proto as M
        return dict(M.LAST)
    return {}


def tick():
    try:
        n = S["n"]
        win, area, region = ctx()
        scn = bpy.context.scene
        if n == 0:
            import HIHO_MOCAP
            HIHO_MOCAP.register()
            R["addon"] = list(HIHO_MOCAP.bl_info["version"])
            if OP.startswith("hiho_proto"):
                import bake_modal_proto as M
                bpy.utils.register_class(M.HIHO_PROTO_OT_bake_modal)
            scn.hiho_mocap.last_processed_path = os.path.join(TAKE, "output_data", "mediapipe_body_3d_xyz.npy")
            with bpy.context.temp_override(window=win, area=area, region=region):
                bpy.ops.hiho_mocap.spawn_rig()
            rig = bpy.data.objects["HIHO_MOCAP_Rig_" + NAME]
            bpy.context.view_layer.objects.active = rig; rig.select_set(True)
            scn.frame_set(50)
            S["n"] = 0.2
            return 2.0                      # let the window draw the new rig once, or the first ticks wait behind that draw
        if n == 0.2:
            R["before"] = snap()
            with bpy.context.temp_override(window=win, area=area, region=region):
                R["esc_run_returned"] = sorted(press('INVOKE_DEFAULT'))
            if os.environ.get('SIM_A', '1') == '1':
                win.event_simulate(type='A', value='PRESS'); win.event_simulate(type='A', value='RELEASE')   # must not get through
            delay = float(os.environ.get("ESC_DELAY", "0"))
            if delay <= 0:
                win.event_simulate(type='ESC', value='PRESS'); win.event_simulate(type='ESC', value='RELEASE')
                S["n"] = 1
                return 1.5
            S["n"] = 0.5
            return delay
        if n == 0.5:
            R["mid_read_before_esc"] = last()
            R["frame_seen_just_before_esc"] = scn.frame_current        # inside the range and not 50 = the reading was under way
            win.event_simulate(type='ESC', value='PRESS'); win.event_simulate(type='ESC', value='RELEASE')
            S["n"] = 1
            return 1.5
        if n == 1:
            R["after_esc"] = snap(); R["esc_last"] = last()
            from HIHO_MOCAP.operators import STATE
            R["status_after_esc"] = STATE.get("status_text", "")
            scn.frame_set(1)
            rig = bpy.data.objects["HIHO_MOCAP_Rig_" + NAME]
            bpy.context.view_layer.objects.active = rig
            with bpy.context.temp_override(window=win, area=area, region=region):
                bpy.ops.ed.undo_push(message="before Bake (test)")   # a button press would have left this step
            S["t0"] = time.time()
            with bpy.context.temp_override(window=win, area=area, region=region):
                R["full_run_returned"] = sorted(press('INVOKE_DEFAULT'))
            S["n"] = 2
            return 0.1
        if n == 2:
            done = snap()["constraints"] == 0
            S["waited"] += 0.1
            if not done and S["waited"] < 120:
                return 0.1
            R["full_run_seconds_seen"] = round(time.time() - S["t0"], 2); R["full_last"] = last()
            R["after_full"] = snap()
            if done:
                dump(os.path.join(OUT, "modal_full.npz"))
                try:                                   # Command-Z after a finished Bake
                    with bpy.context.temp_override(window=win, area=area, region=region):
                        R["undo_returned"] = sorted(bpy.ops.ed.undo())
                    R["after_undo"] = snap()
                except Exception as exc:
                    R["undo_error"] = str(exc)[:200]
            S["n"] = 3
            return 0.2
    except Exception:
        log(traceback.format_exc()); R["error"] = traceback.format_exc()[-600:]
    json.dump(R, open(os.path.join(OUT, "drive_result.json"), "w"), indent=1, default=str)
    bpy.ops.wm.quit_blender()
    return None


bpy.app.timers.register(tick, first_interval=2.0)
