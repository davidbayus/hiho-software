"""Cleanup slot: one shared store for the tools that edit the tracking empties before Bake.

Lock Feet and Steady Hands both rewrite the hiho_* empties' location keys. With one "as
recorded" copy each, one tool's copy silently undid the other (Lock Feet rewrites all 81
empties, hand points included). So the slot keeps ONE copy of the take per session. Every
press rebuilds from that copy with the steps that are on, in a fixed order (feet, then
hands), and writes the result once. Before acting it recognises what is really on the
curves by fingerprint, so Undo, Redo, the redo panel and a fresh Spawn Rig never leave it
believing something that is not there. Curves it does not recognise become a new copy with
every step off, which is what Lock Feet's own stash did.
Design: STEADY_HANDS_DESIGN_2026-11-27.md section 9.6; UNLOCK_TOGGLE_DESIGN_2026-08-12.md.
"""

import hashlib
import os

import bpy
import numpy as np

from ..core.bind_to_rig import strip_dup_suffix
from ..core.foot_locking import FOOT_MARKERS, lock_feet
from ..core.loader import (
    MEDIAPIPE_LEFT_HAND_LANDMARK_NAMES,
    MEDIAPIPE_RIGHT_HAND_LANDMARK_NAMES,
)
from ..core.steady_hands import aim_points, steady_hand, tracked_mask
from . import STATE, norm_path

HAND_NAMES = {"right": MEDIAPIPE_RIGHT_HAND_LANDMARK_NAMES,
              "left": MEDIAPIPE_LEFT_HAND_LANDMARK_NAMES}
NO_STEPS = {"feet": None, "hands": None}

# --- moved here unchanged from operators/lock_feet.py -------------------------
# _location_fcurves, _read_curve, _gather_markers, _write_marker,
# _find_skelly_root, _rig_is_baked


def _location_fcurves(obj):
    """The 3 location fcurves of an empty, wherever 5.x actions keep them."""
    ad = obj.animation_data
    if not ad or not ad.action:
        return None
    fcs = []
    layers = getattr(ad.action, "layers", None)
    if layers:
        for layer in layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    fcs.extend(bag.fcurves)
    if not fcs:
        fcs = list(ad.action.fcurves)
    by_index = {fc.array_index: fc for fc in fcs if fc.data_path == "location"}
    if set(by_index) < {0, 1, 2}:
        return None
    return [by_index[0], by_index[1], by_index[2]]


def _read_curve(fc):
    buf = np.empty(2 * len(fc.keyframe_points))
    fc.keyframe_points.foreach_get("co", buf)
    return buf[0::2].copy(), buf[1::2].copy()


def _gather_markers(root):
    """name → {fcurves, frames, array} for every animated hiho_* empty."""
    gathered = {}
    for child in root.children_recursive:
        if child.type != 'EMPTY':
            continue
        name = strip_dup_suffix(child.name)
        if not name.startswith("hiho_"):
            continue
        fcs = _location_fcurves(child)
        if fcs is None:
            continue
        counts = {len(fc.keyframe_points) for fc in fcs}
        if len(counts) != 1 or 0 in counts:
            continue
        frames, values = zip(*(_read_curve(fc) for fc in fcs))
        gathered[name[len("hiho_"):]] = {
            "fcurves": fcs,
            "frames": frames,
            "array": np.stack(values, axis=0),
        }
    return gathered


def _write_marker(g):
    for axis in range(3):
        fc = g["fcurves"][axis]
        buf = np.empty(2 * len(g["frames"][axis]))
        buf[0::2] = g["frames"][axis]
        buf[1::2] = g["array"][axis]
        fc.keyframe_points.foreach_set("co", buf)
        fc.update()


def _find_skelly_root(context):
    path = norm_path(context.scene.hiho_mocap.last_processed_path)
    if path:
        folder = os.path.basename(os.path.dirname(os.path.dirname(path)))
        root = bpy.data.objects.get(f"HIHO_MOCAP_Skelly_{folder}")
        if root is not None:
            return root
    roots = [o for o in bpy.data.objects
             if o.name.startswith("HIHO_MOCAP_Skelly_")]
    return roots[0] if len(roots) == 1 else None


def _rig_is_baked(root):
    """True when a rig for this take exists but carries no HIHO_ constraints."""
    rig_name = root.name.replace("HIHO_MOCAP_Skelly_", "HIHO_MOCAP_Rig_", 1)
    rig = bpy.data.objects.get(rig_name)
    if rig is None or rig.type != 'ARMATURE':
        return False
    return not any(c.name.startswith("HIHO_")
                   for pb in rig.pose.bones for c in pb.constraints)


def take_arrays(gathered):
    return {name: g["array"] for name, g in gathered.items()}


def fingerprint(arrays):
    """What is on the curves, as one short string (float32, the curves' own precision)."""
    h = hashlib.blake2b(digest_size=16)
    for name in sorted(arrays):
        h.update(name.encode())
        h.update(np.ascontiguousarray(arrays[name], dtype=np.float32).tobytes())
    return h.hexdigest()


def sync(root, gathered):
    """The store for this take, with its steps matching what is really on the curves."""
    current = take_arrays(gathered)
    store = STATE.get("cleanup")
    if (store and store["take"] == root.name
            and set(store["base"]) == set(current)
            and all(store["base"][n].shape == current[n].shape for n in current)):
        steps = store["seen"].get(fingerprint(current))
        if steps is not None:
            store["steps"] = dict(steps)
            return store
    store = {
        "take": root.name,
        "base": {name: arr.copy() for name, arr in current.items()},
        "steps": dict(NO_STEPS),
        "seen": {},
    }
    store["seen"][fingerprint(current)] = dict(NO_STEPS)
    STATE["cleanup"] = store
    return store


def forget(take_name):
    """Spawn Rig rebuilt this take's empties: whatever the store knew is gone."""
    store = STATE.get("cleanup")
    if store and store["take"] == take_name:
        STATE["cleanup"] = None


def panel_state(last_processed_path):
    """(feet_on, hands_on) for the take the panel shows. Never reads the curves."""
    store = STATE.get("cleanup")
    path = norm_path(last_processed_path)
    if not store or not path:
        return False, False
    folder = os.path.basename(os.path.dirname(os.path.dirname(path)))
    if store["take"] != f"HIHO_MOCAP_Skelly_{folder}":
        return False, False
    return bool(store["steps"]["feet"]), bool(store["steps"]["hands"])


def _run_feet(arrays, p, fps):
    n_ref = arrays[FOOT_MARKERS[p["sides"][0]]["ankle"]].shape[1]
    markers = {name: arr for name, arr in arrays.items() if arr.shape[1] == n_ref}
    # Frame counts follow the take's real clock (the 30-vs-60 lesson of 1.4.34):
    # minimum hold 1/3 s, ease in/out 1/6 s each.
    return lock_feet(
        markers,
        z_threshold=p["contact_height"],
        ground_level=p["floor_height"],
        frame_window_min_size=max(2, round(fps / 3)),
        initial_attenuation_count=max(1, round(fps / 6)),
        final_attenuation_count=max(1, round(fps / 6)),
        knee_hip_compensation_coefficient=p["knees_absorb"],
        compensate_upper_body=p["steady_body"],
        target_feet=p["sides"],
    )


def _run_hands(arrays, p, fps):
    reports = {}
    for side in p["sides"]:
        names = HAND_NAMES[side]
        wrist = arrays.get(f"{side}_wrist")
        if wrist is None or any(n not in arrays or arrays[n].shape != wrist.shape
                                for n in names):
            reports[side] = {"skipped": "never tracked"}
            continue
        X = np.stack([arrays[n].T for n in names], axis=1)      # (frames, 21, 3)
        w = wrist.T
        elbow = arrays.get(f"{side}_elbow")
        e = elbow.T if elbow is not None and elbow.shape == wrist.shape else None
        middle = arrays.get(f"{side}_hand_middle")
        hand_len = None
        if middle is not None and middle.shape == wrist.shape:
            hand_len = float(np.median(np.linalg.norm(middle.T - w, axis=1)))
        Y, rep, _ = steady_hand(X, side, fps, wrist=w, elbow=e,
                                tracked=tracked_mask(X[:, 0], w))
        reports[side] = rep
        if "skipped" in rep:
            continue
        for k, n in enumerate(names):
            arrays[n][:] = Y[:, k].T
        for short, pts in aim_points(Y, w, hand_len or 0.07).items():
            if short == "hand_middle" and not hand_len:
                continue
            target = arrays.get(f"{side}_{short}")
            if target is not None and target.shape == wrist.shape:
                target[:] = pts.T
    return reports


def run(context, root, gathered, store, steps):
    """Rebuild the take from the store's copy with `steps`, write what changed, remember it.
    Returns (results per step plus 'written', the steps that are really on afterwards)."""
    arrays = {name: arr.copy() for name, arr in store["base"].items()}
    steps = dict(steps)
    out = {}
    scene = context.scene
    if steps["feet"]:
        out["feet"] = _run_feet(arrays, steps["feet"], scene.render.fps)
        if not any(out["feet"]["windows"].values()) and not out["feet"]["clamped_frames"]:
            steps["feet"] = None
    if steps["hands"]:
        out["hands"] = _run_hands(arrays, steps["hands"],
                                  scene.render.fps / scene.render.fps_base)
        if all("skipped" in r for r in out["hands"].values()):
            steps["hands"] = None
    written = 0
    for name, arr in arrays.items():
        g = gathered[name]
        if not np.array_equal(arr.astype(np.float32), g["array"].astype(np.float32)):
            np.copyto(g["array"], arr)
            _write_marker(g)
            written += 1
    store["steps"] = steps
    # Fingerprint what the curves really hold now, read back, not what we meant to write.
    store["seen"][fingerprint(take_arrays(_gather_markers(root)))] = dict(steps)
    out["written"] = written
    return out, steps
