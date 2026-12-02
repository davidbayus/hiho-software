"""Run INSIDE a Blender 5.3 window started with --factory-startup (not background, not David's file).
Spawns the TANTRUM rig with the add-on's own steps (from SOFTWARE, = 1.5.12), draws each hand at a few frames,
swaps the hand tracking points for the Steady hands prototype's, draws again from the same views, quits unsaved."""
import os
import struct
import sys
import traceback
import zlib

import bpy
import gpu
import numpy as np
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "steady_shots")
os.makedirs(OUT, exist_ok=True)
LOG = os.path.join(OUT, "gui_log.txt")
sys.path.insert(0, "/Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE")
TAKE = "/Users/davidbayus/Desktop/HIHO_ALL/HIHO_CAPTURES/2026-11-25_15-19-23"
FRAMES = (1276, 1266, 126)


def log(*a):
    with open(LOG, "a") as f:
        f.write(" ".join(str(x) for x in a) + "\n")


def write_png(path, rgba):
    h, w, _ = rgba.shape
    raw = b"".join(b"\x00" + rgba[y].tobytes() for y in range(h - 1, -1, -1))
    def chunk(t, d):
        c = struct.pack(">I", len(d)) + t + d
        return c + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    open(path, "wb").write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0))
                           + chunk(b"IDAT", zlib.compress(raw, 6)) + chunk(b"IEND", b""))


def view3d():
    win = bpy.context.window_manager.windows[0]
    area = [a for a in win.screen.areas if a.type == "VIEW_3D"][0]
    return win, area, area.spaces.active, [r for r in area.regions if r.type == "WINDOW"][0]


def draw(name, view, half=0.12, size=1400):
    win, area, space, region = view3d()
    near, far = 0.84, 1.16
    proj = Matrix(((1 / half, 0, 0, 0), (0, 1 / half, 0, 0), (0, 0, -2 / (far - near), -(far + near) / (far - near)), (0, 0, 0, 1)))
    off = gpu.types.GPUOffScreen(size, size)
    off.draw_view3d(bpy.context.scene, bpy.context.view_layer, space, region, view, proj, do_color_management=True)
    buf = off.texture_color.read()
    buf.dimensions = size * size * 4
    a = np.array(buf, dtype=np.uint8).reshape(size, size, 4).copy()
    off.free()
    a[..., 3] = 255
    write_png(os.path.join(OUT, name + ".png"), a)


def hand_view(rig, side):
    M = rig.matrix_world; pb = rig.pose.bones
    wrist = M @ pb[f"hand.{side}"].head
    idx = M @ pb[f"palm.01.{side}"].tail; mid = M @ pb[f"palm.02.{side}"].tail; pink = M @ pb[f"palm.04.{side}"].tail
    pts = [M @ b.tail for b in pb if b.name.endswith("." + side) and b.name.startswith(("f_", "thumb", "palm"))] + [wrist]
    centre = sum(pts, Vector()) / len(pts)
    y = (mid - wrist).normalized()
    n = (idx - pink).cross(y).normalized()
    if side == "L":
        n = -n
    look = -n                                         # camera on the back of the hand
    x = y.cross(-look).normalized(); up = (-look).cross(x).normalized()
    cam = Matrix.Identity(4)
    cam.col[0][:3] = x; cam.col[1][:3] = up; cam.col[2][:3] = -look; cam.col[3][:3] = centre - look * 1.0
    return cam.inverted()


def loc_fcurves(obj):
    ad = obj.animation_data
    fcs = []
    for layer in getattr(ad.action, "layers", []) or []:
        for strip in layer.strips:
            for bag in strip.channelbags:
                fcs.extend(bag.fcurves)
    if not fcs:
        fcs = list(ad.action.fcurves)
    by = {fc.array_index: fc for fc in fcs if fc.data_path == "location"}
    return [by[0], by[1], by[2]]


def get_curve(obj):
    fcs = loc_fcurves(obj)
    vals = []
    for fc in fcs:
        buf = np.empty(2 * len(fc.keyframe_points)); fc.keyframe_points.foreach_get("co", buf); vals.append(buf)
    return vals


def set_values(obj, xyz):
    for i, fc in enumerate(loc_fcurves(obj)):
        buf = np.empty(2 * len(fc.keyframe_points)); fc.keyframe_points.foreach_get("co", buf)
        n = min(len(buf) // 2, len(xyz))
        buf[1:2 * n:2] = xyz[:n, i]
        fc.keyframe_points.foreach_set("co", buf); fc.update()


def restore(obj, vals):
    for fc, buf in zip(loc_fcurves(obj), vals):
        fc.keyframe_points.foreach_set("co", buf); fc.update()


state = {"step": 0}


def run():
    from HIHO_MOCAP.core.output_rig import spawn_skelly_from_recording
    from HIHO_MOCAP.core.virtual_landmarks import ensure_virtual_empties
    from HIHO_MOCAP.core.build_rig import build_freemocap_armature
    from HIHO_MOCAP.core.bind_to_rig import apply_constraints, clear_hiho_constraints, strip_dup_suffix
    from HIHO_MOCAP.core.loader import MEDIAPIPE_RIGHT_HAND_LANDMARK_NAMES, MEDIAPIPE_LEFT_HAND_LANDMARK_NAMES
    sc = bpy.context.scene
    sc.render.fps = 60; sc.frame_start = 1; sc.frame_end = 3600
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    root = spawn_skelly_from_recording(TAKE)
    ensure_virtual_empties(TAKE, root)
    rig = build_freemocap_armature(recording_folder=TAKE, rig_name="RIG", parent_object=root)
    clear_hiho_constraints(rig)
    bound, skipped = apply_constraints(rig, root)
    log("bound", len(bound), "skipped", skipped)
    win, area, space, region = view3d()
    ov = space.overlay
    for attr in ("show_floor", "show_axis_x", "show_axis_y", "show_axis_z", "show_cursor", "show_relationship_lines", "show_text"):
        if hasattr(ov, attr):
            setattr(ov, attr, False)
    empties = {strip_dup_suffix(o.name): o for o in root.children_recursive if o.type == "EMPTY"}
    for o in empties.values():
        o.hide_set(True)
    root.hide_set(True)
    for o in bpy.context.selected_objects:
        o.select_set(False)
    # views fixed from the STEADIED pose, so before and after share their framing
    names = {"right": ["hiho_" + n for n in MEDIAPIPE_RIGHT_HAND_LANDMARK_NAMES], "left": ["hiho_" + n for n in MEDIAPIPE_LEFT_HAND_LANDMARK_NAMES]}
    stash = {}
    for side in ("right", "left"):
        Y = np.load(os.path.join(HERE, f"steady_{side}_after.npy"))
        X = np.load(os.path.join(HERE, f"steady_{side}_before.npy"))
        for k, nm in enumerate(names[side]):
            stash[nm] = get_curve(empties[nm]); set_values(empties[nm], Y[:, k])
        extra = {f"hiho_{side}_index": Y[:, 5], f"hiho_{side}_pinky": Y[:, 17], f"hiho_{side}_thumb": Y[:, 2],
                 f"hiho_{side}_hand_middle": (Y[:, 5] + Y[:, 17]) / 2}
        for nm, arr in extra.items():
            if nm in empties:
                stash[nm] = get_curve(empties[nm]); set_values(empties[nm], arr)
        cur = get_curve(empties[names[side][12]])
        log(side, "check before-file vs empties (mm):", float(np.abs(stash[names[side][12]][0][1::2][:100] - X[:100, 12, 0]).max() * 1000))
    views = {}
    for fr in FRAMES:
        sc.frame_set(fr)
        for side in ("R", "L"):
            views[(fr, side)] = hand_view(rig, side)
            draw(f"f{fr}_{side}_AFTER", views[(fr, side)])
    for nm, vals in stash.items():
        restore(empties[nm], vals)
    for fr in FRAMES:
        sc.frame_set(fr)
        for side in ("R", "L"):
            draw(f"f{fr}_{side}_BEFORE", views[(fr, side)])
    log("done", sorted(os.listdir(OUT)))


def tick():
    try:
        run()
    except Exception:
        log(traceback.format_exc())
    bpy.ops.wm.quit_blender()
    return None


if __name__ == "__main__":
    bpy.app.timers.register(tick, first_interval=2.0)
