"""Scratch Blender WINDOW (own settings folder): time the built Bake on the whole TANTRUM take, as a student would press it. Quits unsaved."""
import os, sys, time, traceback
import bpy
PARENT = os.environ["HIHO_TREE_PARENT"]; LOG = os.environ["BAKE_GUI_LOG"]
sys.path.insert(0, PARENT)
TAKE = "/Users/davidbayus/Desktop/HIHO_ALL/HIHO_CAPTURES/2026-11-25_15-19-23"
def log(*a):
    open(LOG, "a").write(" ".join(str(x) for x in a) + "\n")
def tick():
    try:
        import HIHO_MOCAP
        HIHO_MOCAP.register()
        log("addon", HIHO_MOCAP.bl_info["version"], "blender", bpy.app.version_string)
        win = bpy.context.window_manager.windows[0]
        area = [a for a in win.screen.areas if a.type == "VIEW_3D"][0]
        region = [r for r in area.regions if r.type == "WINDOW"][0]
        sc = bpy.context.scene
        sc.hiho_mocap.last_processed_path = os.path.join(TAKE, "output_data", "mediapipe_body_3d_xyz.npy")
        with bpy.context.temp_override(window=win, area=area, region=region):
            t = time.time(); log("spawn", bpy.ops.hiho_mocap.spawn_rig(), round(time.time() - t, 2), "s")
            rig = bpy.data.objects["HIHO_MOCAP_Rig_" + os.path.basename(TAKE)]
            bpy.context.view_layer.objects.active = rig; rig.select_set(True)
            t = time.time(); log("steady", bpy.ops.hiho_mocap.steady_hands(), round(time.time() - t, 2), "s")
            t = time.time(); log("lock", bpy.ops.hiho_mocap.lock_feet(), round(time.time() - t, 2), "s")
            bpy.context.view_layer.objects.active = rig
            t = time.time(); r = bpy.ops.hiho_mocap.bake_animation('INVOKE_DEFAULT'); log("bake", r, round(time.time() - t, 2), "s", "frames", sc.frame_end - sc.frame_start + 1)
        act = rig.animation_data.action
        log("action", act.name, "constraints left", sum(1 for pb in rig.pose.bones for c in pb.constraints if c.name.startswith("HIHO_")))
    except Exception:
        log(traceback.format_exc())
    bpy.ops.wm.quit_blender()
    return None
bpy.app.timers.register(tick, first_interval=2.0)
