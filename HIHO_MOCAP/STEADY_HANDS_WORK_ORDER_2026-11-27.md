# Steady Hands and the shared Cleanup store: WORK ORDER (2026-11-27)

Written by Fable 5.2 (planner) on the iMac, 2026-11-27 21:42 PST, from a full read of `operators/lock_feet.py`,
`core/foot_locking.py`, `ui/panels.py`, `properties.py`, `operators/spawn_rig.py`, `operators/__init__.py`,
`core/loader.py`, `core/output_rig.py`, `core/virtual_landmarks.py` and `core/bind_to_rig.py`.
Executor: Opus 5.5, on either Mac. **No git on either Mac in this work order.** On the iMac, no git command of any
kind in `SOFTWARE`. The commit is a separate step on the laptop, on David's word.
Design being built: `STEADY_HANDS_DESIGN_2026-11-27.md`, **section 9 (the review) and section 10 (David's answers)**.
Where sections 2 to 7 of that note disagree with section 9 or with this work order, section 9 and this work order win.
Build: **1.5.13 -> 1.5.14**. Three stages, tested one after the other, one version number.

**What the planner verified, and what it did not.** The hand maths is verified: it exists as a scratch reference
(`steady_ref.py`) that was run on the four November takes on Blender 5.3.0 and 5.2.0 LTS with the same result, and on
every edge case in section 5. Lock Feet's behaviour today is recorded as fingerprints. **The store, the two operators,
the panel and the tests in section 3 are specified here but were NOT run by the planner** (this work order was
written while the 1.5.13 build was running, documents only). The code blocks for them are the planner's text to start
from; the tests in section 3.11 and the gates in section 4 decide when they are right.

`R` = `SOFTWARE/MEDIA/HAND_NOISE_2026-11-27/STEADY_HANDS_REVIEW` everywhere below.

---

## START CONDITIONS (all four must be true; otherwise stop and report)

1. **1.5.13 (the Lock Feet ankle fix) is built and verified.** (Verified by Fable 2026-11-27 21:55 PST: PASS WITH
   NOTES, block at the end of `DR_BAYUS/SESSION_HANDOFF_2026-11-27_HIHO_1513_ANKLE_BUILD.md`.) `blender_manifest.toml` reads `1.5.13`,
   `SOFTWARE/hiho_mocap-1.5.13.zip` exists, and the top bullet of `STATUS.md` says 1.5.13 was built and its tests
   passed. If the manifest reads 1.5.13 but STATUS does not say so yet, that build is still running: wait.
2. **No other session is editing the files in section 3.** Ask the session that started you. One writer at a time on
   `operators/lock_feet.py`.
3. **David's answers are in** (design note section 10, 2026-11-27 21:36 PST, his picks on the question card):
   - the fallback hand in long blurry stretches: **"Yes, build it"**
   - button or automatic: **"Button in Cleanup"**, with Unsteady Hands to compare
   - who sees it: **"Both always shown"** (Lock Feet and Steady Hands, no checkbox to tick)
   - order: the ankle fix is 1.5.13, **Steady Hands is 1.5.14**
4. Both Blenders are on this Mac (5.2.0 LTS and 5.3.0), and the session can run them in the background.

### What David will see (no decision needed; say so if any is wrong)

1. **A "Cleanup (optional)" block between "5. Rig" and "6. Bake + Export", always there**, with two rows: **Lock
   Feet** and, under it, **Steady Hands**. Nobody has to tick anything.
2. **The "Lock Feet (cleanup)" checkbox at the bottom of the panel is gone.** "Studio tools" stays where it is.
3. Press **Steady Hands** after Spawn Rig and before Bake: a few seconds, then the row reads **Unsteady Hands**.
   Press that and the hands are back as recorded. Same idea as Lock Feet and Unlock Feet.
4. The two tools no longer undo each other. Lock Feet on, Steady Hands on, Unlock Feet: the hands stay steady.
5. The status line says how much it rebuilt, per hand, for example "right hand rebuilt on 33 frames in 100 (17 from
   open or closed only)".
6. **Lock Feet works as it does in 1.5.13.** Two small things read differently: after Spawn Rig the row always
   starts on "Lock Feet" (it could show a stale "Unlock Feet" before), and a Lock Feet that finds no foot plants
   leaves the row on "Lock Feet".
7. What the hands look like is what he approved in the clip and the preview. At his three frames the build differs
   from those pictures by 1.6 cm at most (right hand, frame 1266) and a few millimetres elsewhere.

## 1. Goal

A student presses one button and every hand in the take is a hand: no finger folded backward, crossed into a knot or
pointing at where the hand used to be. Fingers the cameras lost are rebuilt from the good frames around them, and in
long blurry stretches from how open or closed the hand reads. The take on disk is never touched, Load Take always
brings the raw take back, and Unsteady Hands flips back for comparison. Lock Feet and Steady Hands share one copy of
the take, so neither can undo the other.

## 2. Findings the build must honor (design note 9.2 and 9.6)

| # | Finding | How this work order handles it |
|---|---|---|
| F1 | The palm side must come from the hand's name, never from a vote. | `steady_hand(X, side, ...)`; the vote is only a warning in the report. |
| F2 | Every time setting in seconds. | In the reference already; the operator passes the take's real fps. |
| F3 | Untracked frames: the empties hold a frozen hand left behind in the room. None of the four takes has one. | The operator builds `tracked` from hand wrist against body wrist and anchors the hand on the body wrist. Tested on a synthetic take with a gap (3.11). |
| F4 | A hand or finger bad all take. | In the reference: the finger falls back for the whole take; a hand with no trusted palm is returned unchanged with `report["skipped"]`. The operator says so in words. |
| F5 | A lost palm rides with the forearm; a palm bent more than 100 degrees from the forearm is untrusted. | In the reference (`carry_palm`, `wrist_limit_deg`); the operator passes the elbow points. |
| F6 | Bone lengths exact, palm included. | In the reference. |
| F7 | The body's index, pinky and thumb points and the hand-middle point follow the steadied hand; hand-middle keeps the hand bone's length. | `aim_points()` in the reference, applied by the store's hands step. |
| F8 | Lock Feet rewrites all 81 tracking points (44 are hand points), so two stores can never be safe. | One shared store: `operators/cleanup.py` (3.2). |
| F9 | Lock Feet and Steady Hands give the same result in either order (0.0 mm apart). | Fixed order feet, then hands, so the same buttons always give the same take. |
| F10 | Plane centring was measured and NOT adopted (design note 9.4). | Its switch is left out of the port. Do not add it. |

## 3. Files (3 new code files, 5 edited code files, 2 version lines, 2 new tests, 1 edited script, docs)

All paths relative to `SOFTWARE/HIHO_MOCAP/` unless they start with `R/`.

Checksums (sha256) the planner recorded on 2026-11-27, 21:40 PST. The 1.5.13 build does not edit these five files, so
they must still match before you start; if one does not, stop.

- `operators/lock_feet.py` `528eedccfade2752c936f271643aba78108549344471f9b357bff1ecc7711afe` (300 lines)
- `operators/__init__.py` `ace061ea08c591fcdd823bebc6545f4e7cf91e6d93455807566a0ee2d19035bf` (127 lines)
- `operators/spawn_rig.py` `fc8efcd1357e708306b9fa3c7da668428027790e5d4798bb2e48556567a24a07` (132 lines)
- `ui/panels.py` `2bfedeb6815e7506bc08bae994505404e9b4c4360bee8b3b1770b2bdf440d7ca` (294 lines)
- `properties.py` `8f497f823161c67950e72208959f6539dbc1a660903fd0a8a5a4163353282272` (344 lines)
- `R/scripts/steady_ref.py` `48deeda96d140b7efcd9f9f0b9c4c17543b21e42f4a99975a22bbbfbb8b116e2` (378 lines)
- `R/scripts/steady_proto.py` `ecad59dcecfb52d118e5e1a02c062102f9f48c72f6696d08468cbb3823ffc354` (355 lines)
- `R/scripts/cleanup_baseline.py` `8d54ef359083cecbbd9b3de8548957350858188c44d68d60273c5f3369e7b561`
- `R/ref_results.json` `bbd6780341cf8e4099ca15eecb4f1a76faa8527acbe0700886b0b7bcdd836bc5`

### 3.1 NEW `core/steady_hands.py` (stage 1): a port of the reference, not a rewrite

Pure numpy, no `bpy`, like `core/foot_locking.py`. Make it by **copying**, in this order, into one file:

1. From `R/scripts/steady_proto.py`, unchanged: the constants `FINGERS`, `THUMB`, `PALM`, `DIP_OF_PIP`, `A_RANGE`,
   `B_RANGE`, `T1_RANGE`, `T2_RANGE`, `PRESETS`, and the functions `unit`, `dot`, `raw_frames`, `kabsch_pinned`,
   `quat_from_mat`, `mat_from_quat`, `gaps`, `gauss_smooth`, `chain_table`, `best_on_table`, `refine`. Do NOT copy
   `SPREAD_MAX`, `THUMB_CONE`, `fit_palm`, `fill` or `steady_hand` from the prototype (the reference replaces them).
2. From `R/scripts/steady_ref.py`, everything: `DEFAULTS`, `_fill_nonfinite`, `fit_palm`, `_arc`, `_bridge_palm`,
   `_fill`, `_cone`, `_cone_dir`, `steady_hand`, `aim_points`, `tracked_mask`.

Allowed changes while copying, and nothing else:

- the `P.` prefixes and the `import steady_proto as P` line go (everything is in one module now);
- **remove the plane centring** (F10): the keys `centre_planes` and `usual_plane_max_deg` in `DEFAULTS`, and inside
  `steady_hand` the four lines under `if o["centre_planes"]:` together with that `if` line. `centre = h0` and
  `usual[name] = centre` stay, so the fallback keeps using the knuckle-line plane exactly as the reference does with
  the switch off;
- a module docstring in the house style (what it does, where it came from: the design note and `R/`, pure numpy, the
  operator owns all Blender work), and type hints where they are obvious;
- `steady_hand` may return a smaller `info` dict, but `Y` and every key of `report` must stay
  (`side`, `frames`, `skipped`, `palm_untrusted_pct`, `palm_side_vote_agrees`, `untracked_pct`,
  `any_finger_bridged_pct`, `any_finger_fallback_pct`, `bridged_pct_by_finger`).

Do not "improve" the maths, rename settings, vectorise the loops or change a default. The gate is equality with the
reference (section 5.1), and a tidy-up that moves a number by a hair fails it.

Public names the rest of the add-on uses: `steady_hand(X, side, fps, wrist=None, elbow=None, tracked=None, **opts)`,
`aim_points(Y, wrist, hand_len)`, `tracked_mask(hand_wrist, body_wrist, tol_m=0.001)`.

### 3.2 NEW `operators/cleanup.py` (stage 2): the shared store

Planner's text. Not run. The six helpers named in the comment are MOVED from `operators/lock_feet.py` byte for byte
(cut there, paste here).

```python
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
```

Notes for the build:

- The feet step gets `scene.render.fps` exactly as Lock Feet does today, so its result cannot move. The hands step
  gets `fps / fps_base`.
- The order is fixed: feet, then hands. Do not make it depend on which button was pressed first.
- `store["seen"]` only grows (one short string per result written this session). That is intended.

### 3.3 EDIT `operators/lock_feet.py` (stage 2): Lock Feet moves onto the store, behaviour unchanged

- **Seven functions leave this file.** Six move to `operators/cleanup.py` (3.2): `_location_fcurves`,
  `_read_curve`, `_gather_markers`, `_write_marker`, `_find_skelly_root`, `_rig_is_baked`. The seventh,
  `_restore_stash`, is no longer needed and is removed (the store does its job). Import the six back so anything
  that reads them from here still works (`R/scripts/cleanup_baseline.py` does):

  ```python
  from ..core.foot_locking import FOOT_MARKERS
  from . import STATE, cleanup
  from .cleanup import (  # noqa: F401  (kept importable from here)
      _find_skelly_root, _gather_markers, _location_fcurves, _read_curve,
      _rig_is_baked, _write_marker,
  )
  ```

  Drop the imports this file no longer uses (`os`, `numpy`, `strip_dup_suffix`, `lock_feet`, `norm_path`) only if
  nothing left in the file uses them.
- **Class properties, labels, tooltips, `bl_options`: untouched.**
- **`HIHO_MOCAP_OT_lock_feet.execute`**: keep everything from the top down to and including the "missing foot
  markers" error. Then replace the lines from `markers = {name: g["array"] ...` down to the loop that calls
  `_write_marker` (the stash block, the `fps` line, the `lock_feet(...)` call and the write loop) with:

  ```python
        store = cleanup.sync(root, gathered)
        steps = dict(store["steps"])
        steps["feet"] = {
            "contact_height": self.contact_height,
            "floor_height": self.floor_height,
            "knees_absorb": self.knees_absorb,
            "steady_body": self.steady_body,
            "sides": tuple(usable_sides),
        }
        out, steps = cleanup.run(context, root, gathered, store, steps)
        stats = out["feet"]
  ```

  The `n_ref` lines inside the `for side in sides:` loop are no longer needed there (the store works it out). Keep
  the "No foot plants found" warning and the success message **text exactly as they are**; delete the line
  `stash["locked"] = True`.
- **`HIHO_MOCAP_OT_unlock_feet.execute`**: keep the "Load a take first." error. Then:

  ```python
        gathered = _gather_markers(root)
        store = cleanup.sync(root, gathered)
        if not store["steps"]["feet"]:
            ...  # the existing "Nothing to unlock" self.report and return {'CANCELLED'}, text unchanged
        steps = dict(store["steps"])
        steps["feet"] = None
        out, steps = cleanup.run(context, root, gathered, store, steps)
        restored = out["written"]
  ```

  The "Couldn't restore" branch goes (the store cannot reach it). The closing message keeps its text when Steady Hands
  is off. When `steps["hands"]` is on, use instead:
  `f"Feet unlocked. Steady Hands is still on ({restored} markers rewritten). Lock Feet flips it back."`
  The "already baked" warning stays as it is.

Three corners that read differently from 1.5.13, all accepted (design note 9.6): the row after Spawn Rig, a lock that
finds no plants, and the number in "markers restored" (it now counts the points that really changed; with the default
dials that is still all 81).

### 3.4 NEW `operators/steady_hands.py` (stage 3)

Two operators, same shape as Lock Feet's pair. Planner's text, not run. No em dashes in any string.

```python
"""Steady Hands operator: keep each hand a hand, before Bake.

Runs core/steady_hands.py on the take's hiho_* hand empties through the Cleanup slot's
shared store (operators/cleanup.py), so the live rig follows at once, Bake writes the
result onto the bones, and Lock Feet cannot undo it. Design and review:
STEADY_HANDS_DESIGN_2026-11-27.md (section 9). Nothing on disk changes.
"""

import bpy

from . import STATE, cleanup

_SIDES = {'BOTH': ("right", "left"), 'RIGHT': ("right",), 'LEFT': ("left",)}
_WHY = {
    "never tracked": "it was never tracked in this take",
    "palm never trusted": "it was never tracked well enough to steady",
}


class HIHO_MOCAP_OT_steady_hands(bpy.types.Operator):
    """Keep each hand a hand. Fingers the cameras lost (crossed, folded backward,
    blurred) are rebuilt from the good frames around them. Works on the tracking
    empties: run before Bake"""
    bl_idname = "hiho_mocap.steady_hands"
    bl_label = "Steady Hands"
    bl_options = {'REGISTER', 'UNDO'}

    target_hands: bpy.props.EnumProperty(
        name="Hands",
        items=[('BOTH', "Both", ""),
               ('LEFT', "Left only", ""),
               ('RIGHT', "Right only", "")],
        default='BOTH',
    )

    def execute(self, context):
        root = cleanup._find_skelly_root(context)
        if root is None:
            self.report({'ERROR'},
                        "Load a take first. Steady Hands works on the tracking "
                        "empties, before Bake.")
            return {'CANCELLED'}

        gathered = cleanup._gather_markers(root)
        store = cleanup.sync(root, gathered)
        steps = dict(store["steps"])
        steps["hands"] = {"sides": _SIDES[self.target_hands]}
        out, steps = cleanup.run(context, root, gathered, store, steps)

        parts, swapped = [], []
        for side, rep in out["hands"].items():
            if "skipped" in rep:
                parts.append(f"{side} hand left as recorded ({_WHY[rep['skipped']]})")
                continue
            parts.append(
                f"{side} hand rebuilt on {rep['any_finger_bridged_pct']:.0f} frames in 100 "
                f"({rep['any_finger_fallback_pct']:.0f} from open or closed only)")
            if not rep["palm_side_vote_agrees"]:
                swapped.append(side)

        if not steps["hands"]:
            msg = "Steady Hands changed nothing: " + "; ".join(parts) + "."
            self.report({'WARNING'}, msg)
            STATE["status_text"] = msg
            return {'FINISHED'}

        msg = "Steadied: " + "; ".join(parts) + "."
        for side in swapped:
            msg += (f" The {side} hand curls the wrong way for a {side} hand in this "
                    "take: left and right may be swapped.")
        if cleanup._rig_is_baked(root):
            msg += (" This take is already baked. Spawn Rig again and steady "
                    "BEFORE Bake to see it on the rig.")
            self.report({'WARNING'}, msg)
        else:
            msg += (" Play to check. Unsteady Hands flips back for comparison. "
                    "Bake writes it onto the rig.")
            self.report({'WARNING'} if swapped else {'INFO'}, msg)
        STATE["status_text"] = msg
        return {'FINISHED'}


class HIHO_MOCAP_OT_unsteady_hands(bpy.types.Operator):
    """Put the hands back exactly as the cameras saw them, so you can compare.
    Steady Hands flips it back on. The take on disk is never touched"""
    bl_idname = "hiho_mocap.unsteady_hands"
    bl_label = "Unsteady Hands"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        root = cleanup._find_skelly_root(context)
        if root is None:
            self.report({'ERROR'}, "Load a take first.")
            return {'CANCELLED'}

        gathered = cleanup._gather_markers(root)
        store = cleanup.sync(root, gathered)
        if not store["steps"]["hands"]:
            self.report({'ERROR'},
                        "Nothing to put back: Steady Hands is not on for this take. "
                        "(Load Take always brings the raw take back.)")
            return {'CANCELLED'}

        steps = dict(store["steps"])
        steps["hands"] = None
        out, steps = cleanup.run(context, root, gathered, store, steps)
        tail = "Lock Feet is still on" if steps["feet"] else "this is the raw take"
        msg = (f"Hands as recorded again, {tail} ({out['written']} markers put back). "
               "Steady Hands flips it back.")
        if cleanup._rig_is_baked(root):
            msg += (" This take is already baked: the rig keeps the baked motion; "
                    "only the tracking empties changed.")
            self.report({'WARNING'}, msg)
        else:
            self.report({'INFO'}, msg)
        STATE["status_text"] = msg
        return {'FINISHED'}
```

No dials beyond "Hands" in this build. The limits live in `DEFAULTS` in the core and are not shown to students.

### 3.5 EDIT `operators/__init__.py` (stage 2)

- In the `STATE` dict, after `"ring_seen_csv"`: `"cleanup": None,  # the Cleanup slot's shared store (operators/cleanup.py)`
- At the end of `shutdown()`: `STATE["cleanup"] = None`

### 3.6 EDIT `operators/spawn_rig.py` (stage 2)

- Import: `from .cleanup import forget as forget_cleanup`
- In `execute`, on the line after `_purge_existing(rig_name, skelly_name)`: `forget_cleanup(skelly_name)`

Nothing else in Spawn Rig changes. Steady Hands does NOT run by itself there (David: "Button in Cleanup").

### 3.7 EDIT `ui/panels.py` (stage 3)

- Import: `from ..operators.cleanup import panel_state`
- Replace the whole block from the comment line `# --- Cleanup (opt-in; Lock Feet is its first tenant) ---` down to
  and including `layout.operator("hiho_mocap.lock_feet", icon='SNAP_ON')` (18 lines, 223 to 240) with:

  ```python
        # --- Cleanup (always shown since 1.5.14) -----------------------------
        # David, 2026-11-27: "Both always shown". Both tools edit the tracking
        # empties, so they sit BEFORE Bake. Each row has two states: while a tool
        # is on for the current take its row offers the opposite, for before/after
        # comparison. One shared store behind both: operators/cleanup.py.
        layout.separator()
        layout.label(text="Cleanup (optional)", icon='BRUSH_DATA')
        feet_on, hands_on = panel_state(scene_settings.last_processed_path)
        if feet_on:
            layout.operator("hiho_mocap.unlock_feet", icon='SNAP_OFF')
        else:
            layout.operator("hiho_mocap.lock_feet", icon='SNAP_ON')
        if hands_on:
            layout.operator("hiho_mocap.unsteady_hands", icon='LOOP_BACK')
        else:
            layout.operator("hiho_mocap.steady_hands", icon='VIEW_PAN')
  ```

  (`VIEW_PAN` is the hand icon. All five icon names were checked on Blender 5.2.0 LTS and 5.3.0 on 11-27.)
- At the bottom ("Opt-in extras"): delete the line `layout.prop(prefs, "show_lock_feet")`. The separator and the
  `show_studio_tools` line stay. Change the comment's "unfinished tools" wording only if it no longer reads true.
- `STATE`, `os` and `norm_path` are still used elsewhere in this file; leave the imports.

### 3.8 EDIT `properties.py` (stage 3): what happens to the "Lock Feet (cleanup)" checkbox

David: "Both always shown". So the checkbox has nothing left to switch.

- **The preference `show_lock_feet` stays defined, and is no longer drawn or read anywhere.** Reason: a rollback to
  1.5.13 then still finds the choice a machine had made, and nobody's saved preferences change shape. Edit only its
  texts:
  - `name="Lock Feet (cleanup)"` -> `name="Lock Feet (cleanup), not used since 1.5.14"`
  - description -> `"Not used since 1.5.14: the Cleanup tools (Lock Feet, Steady Hands) are always shown. Kept so an older build installed over this one still finds the setting"`
  - `default=False` stays.
- In `HIHO_MOCAP_AddonPreferences.draw`: delete the line `self.layout.prop(self, "show_lock_feet")`.
- The comment above the two properties ("The two opt-in checkboxes ...") becomes one sentence about the one checkbox
  that is left, plus one sentence saying why `show_lock_feet` is still defined.

After this build `grep -rn show_lock_feet` in the code finds the property definition and nothing else.

### 3.9 EDIT `__init__.py` (stage 3)

- After the `from .operators.lock_feet import (...)` block:

  ```python
  from .operators.steady_hands import (
      HIHO_MOCAP_OT_steady_hands,
      HIHO_MOCAP_OT_unsteady_hands,
  )
  ```
- In `_classes`, after `HIHO_MOCAP_OT_unlock_feet,`: the two new classes.
- Version: `"version": (1, 5, 13),` -> `"version": (1, 5, 14),`

### 3.10 Version (the other line)

`blender_manifest.toml` line 4: `version = "1.5.13"` -> `version = "1.5.14"`.

### 3.11 NEW tests in `MOCAP_CALIBRATION_FILES/` (the build writes them; what each must check)

Same recipe as `test_nan_guards.py` and `test_lock_feet_ankle.py`: run inside Blender, background, isolated config,
`ADDON = "bl_ext.user_default.hiho_mocap"`, `bpy.ops.preferences.addon_enable(module=ADDON)`, print `PASS` / `FAIL` /
`INFO` / `SKIP` lines, exit non-zero on any failure, last line `ALL ... TESTS PASSED`. Find the four reference takes
the way `test_lock_feet_ankle.py` does (`HIHO_DATA_HOME`, skip a take that is missing or not downloaded, say which).
A reported ERROR from an operator arrives in a test as `RuntimeError`: catch it where a refusal is the expected
result.

**`test_steady_hands.py`**

- **A. The core alone, made-up input** (no take needed). The made-up hand is one clean open RIGHT hand (TANTRUM,
  frame 126), in millimetres from the wrist, in the order of the 21 hand points:

  ```python
  HAND_MM = [
      (0.0, 0.0, 0.0),
      (26.3, -22.6, -18.8), (45.7, -44.0, -47.5), (48.0, -51.1, -79.5), (54.0, -52.1, -109.0),
      (3.5, -58.9, -68.1), (8.9, -64.0, -108.3), (22.4, -58.0, -127.7), (37.2, -47.4, -140.4),
      (-17.2, -40.7, -76.0), (-7.3, -43.4, -115.8), (10.6, -35.1, -130.9), (29.7, -27.1, -139.3),
      (-25.4, -19.8, -80.2), (-14.4, -20.6, -115.7), (2.6, -12.0, -127.8), (20.3, -4.8, -133.6),
      (-29.1, 0.5, -80.9), (-19.8, 4.1, -109.8), (-5.4, 10.3, -120.6), (10.8, 16.8, -126.7),
  ]
  ELBOW_TO_WRIST_MM = (-65.2, -84.7, -212.3)
  ```

  The LEFT hand is the same with every x negated (hand and forearm). The take: 120 frames at 60 fps; the wrist
  travels from (0.3, 0.1, 1.0) m by (0.2, 0.0, 0.1) m in a straight line; hand points = wrist + hand + noise of
  0.2 mm (`np.random.default_rng(3).normal(0, 0.0002, (120, 21, 3))`), point 0 set back exactly onto the wrist;
  elbow = wrist minus the forearm vector. The planner ran the reference on exactly this, both sides. The port must
  give:
  - not skipped, the palm-side vote agrees, 0 frames bridged, all finite, the wrist exactly on the `wrist` given, no
    point moved more than 3 mm (measured 2.75), every bone length (20 bones, wrist spokes included) within 1e-9 m of
    the input's median length;
  - called with the other side's name: the vote disagrees; a `side` that is neither "right" nor "left" is refused;
  - frames 60 to 89 frozen at frame 59 (the hand stays behind while the wrist goes on) with
    `tracked=tracked_mask(X[:, 0], wrist)`: exactly 30 frames untracked (`untracked_pct` 25.0), all finite, the wrist
    still on the body wrist, frames 0 to 54 and 95 to 119 within 1 mm of the untouched run;
  - frames 40 to 69 NaN: all finite, `untracked_pct` 25.0;
  - all NaN: returned unchanged, `skipped == "never tracked"`; the first 3 frames only: the same skip;
  - every point but the wrist replaced by noise of 4 cm for the whole take: returned unchanged,
    `skipped == "palm never trusted"`.
- **B. The core equals the reference** on every reference take that is on the Mac, both hands. Only when
  `R/scripts/steady_ref.py` exists (it is not in the zip: find it from the test file's own location, three folders
  up, then `MEDIA/HAND_NOISE_2026-11-27/STEADY_HANDS_REVIEW/scripts`; `SKIP` with a clear line otherwise). Load with
  the add-on's `load_aligned_data`, call both with `wrist`, `elbow` and `tracked_mask(...)` exactly as
  `R/scripts/ref_run.py` does, and require `abs(core - reference).max() <= 1e-9` metres and equal `report` numbers.
  Print the section 5.2 numbers as `INFO` lines.
- **C. The buttons on a synthetic take with a gap.** `write_synthetic_take(folder, frames=180)`, then add a steady
  sideways walk of 300 mm over the take to the body and both hand files, then set frames 60 to 89 of the right hand
  file to NaN. Spawn Rig, press Steady Hands. Check: `{'FINISHED'}`; every `hiho_*` hand curve finite; the
  `hiho_right_hand_wrist` curve equals the `hiho_right_wrist` curve on every frame (before the press they are up to
  5 cm apart inside the gap); frame numbers untouched; Unsteady Hands gives the take back exactly; a second Unsteady
  Hands is refused. Do not assert any hand SHAPE number on this take: its hand is a stick figure, not a hand (the
  planner's run of the reference on it: every finger on the fallback, the palm-side vote disagrees, all finite).
- **D. The buttons on the reference takes that are on the Mac.** After Spawn Rig and Steady Hands, the 21 hand
  curves of each side equal the core's own result on the raw curves within 1e-6 m, and the `*_hand_middle` curve
  sits at the hand bone's length from the wrist (the median it had before, within 1e-6 m).
- **E. The student path, synthetic take, 180 frames.** Spawn Rig, Lock Feet (on this take it may finish with its
  "No foot plants found" warning: that is fine), Steady Hands, select the rig, Bake Animation: `{'FINISHED'}`, the
  rig has no `HIHO_` constraints left, every finger bone has finite rotation keys. Then Steady Hands again: finishes
  with the "already baked" warning, no crash.

**`test_cleanup_store.py`** (synthetic take with the left ankle dipped the way `test_lock_feet_ankle.py` part B does
it, so Lock Feet finds plants; plus the reference takes that are on the Mac). Write `fp()` as in
`R/scripts/cleanup_baseline.py`. RAW = the fingerprint right after Spawn Rig.

- **S1** Lock Feet = A. Unlock = RAW. Second Unlock refused. Lock with `contact_height=0.03` = B, different from A.
  Lock with defaults = A again. Unlock = RAW.
- **S2** Steady Hands = H. Unsteady = RAW. Steady again = H.
- **S3** Lock then Steady = FH. From RAW, Steady then Lock = FH too (press order does not matter).
- **S4** From FH: Unlock Feet = H. From FH: Unsteady Hands = A.
- **S5** From FH: Lock with `contact_height=0.03`. The hands are still steady: each hand point minus its wrist equals
  the same in H within 1e-6 m.
- **S6** (what Undo leaves behind) From FH, write state A's arrays straight onto the curves with the store's own
  `_write_marker`. Then `sync` + `panel_state` give (True, False); Unsteady Hands is refused; Steady Hands = FH.
- **S7** (curves the store does not know) From A, add 1 mm to one marker by hand. Lock Feet, then Unlock Feet: the
  take returns to the hand-edited curves, not to RAW.
- **S8** Spawn Rig again: `panel_state` is (False, False), the curves are RAW, `STATE["cleanup"]` is None.
- **S9** Two takes in one scene (the `test_bind_two_takes.py` setup): presses on take B never change a curve of
  take A, and `panel_state` is (False, False) for the take the store does not belong to.
- **S10** The panel's four operator ids and five icon names exist
  (`bpy.types.UILayout.bl_rna.functions['operator'].parameters['icon'].enum_items`), and `show_lock_feet` is still a
  property of the add-on preferences.

### 3.12 EDIT `diagnostics/run_headless_suite.sh` (stage 3)

- Add `test_steady_hands test_cleanup_store` to the end of the `for t in ...` list (after `test_lock_feet_ankle`).
- Header comment, line 2: "the nine headless tests" -> "the eleven headless tests".

### 3.13 Docs, AFTER the tests pass (run `date` for every time you write)

- `STEADY_HANDS_DESIGN_2026-11-27.md`: one status line under the title ("BUILT 1.5.14, see the work order"). Do not
  edit its sections.
- `LOCK_FEET_REVIEW_2026-11-27.md`: one status line under the title ("The gate, one shared Cleanup store, built in
  1.5.14").
- `UNLOCK_TOGGLE_DESIGN_2026-08-12.md`: one dated line at the end ("1.5.14: the stash became the Cleanup slot's
  shared store, `operators/cleanup.py`; Lock Feet's own behaviour unchanged").
- `PANEL_REDESIGN_DESIGN_2026-09-19.md`: one dated line at the end of section 9 ("1.5.14: the Cleanup block is always
  shown, the 'Lock Feet (cleanup)' checkbox is gone, David 2026-11-27: 'Both always shown'").
- `STATUS.md`: new top bullet (1.5.14 built, which Mac, the test numbers, installed or not and into which Blenders,
  David's live look owed, not committed).
- `BUGS_AND_BACKLOG.md`: one dated entry: the item "a per-frame finger sanity clamp belongs in Cleanup next to Lock
  Feet" is built as Steady Hands in 1.5.14; still open from the review: plane centring (fingers lean sideways, the
  fallback hand fans its fingers), a palm that snaps in one frame, the finger test take.
- The day's handoff at `DR_BAYUS/` root (a new block in the build day's handoff).

## 4. Stages and commands, in order

`B52="/Applications/Blender.app/Contents/MacOS/Blender"` (5.2.0 LTS), `B53="/Applications/Blender 5.3.app/Contents/MacOS/Blender"`
(5.3.0), both verified on the iMac 11-27 (on the laptop the 5.3 app may be named differently:
`ls /Applications | grep -i blender`). `SW=/Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE`,
`R=$SW/MEDIA/HAND_NOISE_2026-11-27/STEADY_HANDS_REVIEW`, `C=~/Desktop/HIHO_ALL/HIHO_CAPTURES`.
Absolute paths. Scratch files go in the session scratchpad, never in `SOFTWARE`.
The scripts in `R/scripts` carry the iMac's absolute `SOFTWARE` path at the top; it is the same on the laptop.

**Stage 0: where am I, and the baselines (no edit yet)**

1. `scutil --get LocalHostName` (write it in the handoff). The four start conditions hold. The checksums of section 3
   match. `ls $SW/HIHO_MOCAP/core/ $SW/HIHO_MOCAP/operators/ | grep -i "steady\|cleanup"` prints nothing.
2. The four takes are local (the `find ... -flags +dataless` line of the 1.5.13 work order, step 6; `brctl download`
   what it prints). On 11-27 all four were on the iMac.
3. **The suite on both Blenders with the 1.5.13 zip**:
   `$SW/HIHO_MOCAP/diagnostics/run_headless_suite.sh "$B52" $SW/hiho_mocap-1.5.13.zip base52` and `"$B53" ... base53`.
   Write down which tests pass and fail; that list is the baseline. (Known on the iMac: `test_env_prefs` stale since
   10-24, `test_capture_feedback` needs `freemocap-env`.)
4. **Lock Feet's fingerprints on 1.5.13, both Blenders** (the ankle fix changed Lock Feet's result on purpose, so
   `R/baseline_53.json`, taken on 1.5.12, no longer applies to the lock lines):
   `"$B53" --background --factory-startup --python $R/scripts/cleanup_baseline.py -- $C/2026-11-16_16-01-48 $C/2026-11-18_15-46-32 $C/2026-11-18_16-02-38 $C/2026-11-25_15-19-23 > <scratch>/baseline_1513_53.log 2>&1`
   and the same with `"$B52"` into `baseline_1513_52.log`. Keep the block between `BASELINE_JSON_START` and
   `BASELINE_JSON_END` of each. Check now: `"addon": "1.5.13"`; per take `unlock` equals `raw`, `unlock_again` starts
   with "refused", `lock_default_again` equals `lock_default`, `unlock_last` equals `raw`; 81 markers. On the iMac the
   four `raw` fingerprints must equal the planner's (section 5.3). If any of these fails, stop.
   **Added 2026-11-27 21:55 PST: the planner took these on the built 1.5.13 while verifying it:
   `R/baseline_1513_53.json` and `R/baseline_1513_52.json`.** On the iMac your two blocks must equal those files in
   every field except `seconds`; if they do, use the files as the stage 0 baseline. On the laptop take your own (a
   different processor can change the last digit). Fingerprints only compare inside the same Blender: never compare
   one with a run made in the Mac's own Python.
5. **The reference still gives the planner's numbers on this Mac**:
   `cd $R/scripts && "$B53" --background --factory-startup --python ref_run.py > <scratch>/ref_53.log 2>&1`, then
   compare `$R/scripts/ref_results.json` (just written) with `$R/ref_results.json`. On the iMac they are identical.
   On the laptop the fingerprints may differ in the last digits of a different processor; every other number must be
   equal. Move the three files `ref_run.py` wrote (`ref_results.json`, `ref_tantrum_right.npy`, `ref_tantrum_left.npy`)
   out of `R/scripts` into the scratchpad afterwards.

**Stage 1: the core**

6. Write `core/steady_hands.py` (3.1). `python3 -m py_compile` on it.
7. Core against reference, from the tree, both Blenders. Save this as `<scratch>/core_vs_ref.py`:

   ```python
   import os, sys
   import numpy as np
   SW = "/Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE"
   sys.path.insert(0, SW + "/MEDIA/HAND_NOISE_2026-11-27/STEADY_HANDS_REVIEW/scripts"); sys.path.insert(1, SW)
   import steady_ref as ref
   from HIHO_MOCAP.core import steady_hands as core
   from HIHO_MOCAP.core.loader import load_aligned_data
   C = os.path.expanduser("~/Desktop/HIHO_ALL/HIHO_CAPTURES/")
   worst = 0.0
   for t in ("2026-11-16_16-01-48", "2026-11-18_15-46-32", "2026-11-18_16-02-38", "2026-11-25_15-19-23"):
       d = load_aligned_data(C + t); P = d["positions"]
       for side in ("right", "left"):
           X = d[side + "_hand"].astype(np.float64); w = P[side + "_wrist"].astype(np.float64); e = P[side + "_elbow"].astype(np.float64)
           trk = ref.tracked_mask(X[:, 0], w)
           Yr, rr, _ = ref.steady_hand(X, side, 60.0, wrist=w, elbow=e, tracked=trk)
           Yc, rc, _ = core.steady_hand(X, side, 60.0, wrist=w, elbow=e, tracked=core.tracked_mask(X[:, 0], w))
           diff = float(np.abs(Yc - Yr).max()); worst = max(worst, diff)
           same = all(rc[k] == rr[k] for k in rr)
           print(("PASS" if diff <= 1e-9 and same else "FAIL"), t, side, "largest difference m:", diff, "report equal:", same)
   print("WORST", worst)
   ```

   `"$B53" --background --factory-startup --python <scratch>/core_vs_ref.py 2>&1 | grep -E "^(PASS|FAIL|WORST)"` and
   the same with `"$B52"`. **Eight PASS lines on each Blender, WORST at most 1e-9.** Do not go on until this holds.

**Stage 2: the store, Lock Feet on it**

8. `operators/cleanup.py` (3.2), `operators/lock_feet.py` (3.3), `operators/__init__.py` (3.5),
   `operators/spawn_rig.py` (3.6). `python3 -m py_compile` on each.
9. **Lock Feet unchanged.** Run step 4's two commands again into `after_1514_53.log` and `after_1514_52.log`. The JSON
   block of each must equal the stage 0 block of the same Blender in every field except `seconds` (and `addon`, which
   reads 1.5.13 in both, because the version lines change later). In particular all four fingerprints per take (`lock_default`, `unlock`,
   `lock_contact_0.03`, `lock_default_again`) and the first 60 characters of the status text.
   If a fingerprint differs: stop, do not adjust anything to make it match, report which take and which line.

**Stage 3: the buttons, the panel, the tests**

10. `operators/steady_hands.py` (3.4), `ui/panels.py` (3.7), `properties.py` (3.8), `__init__.py` (3.9).
    `python3 -m py_compile` on each. `grep -rn show_lock_feet $SW/HIHO_MOCAP --include="*.py"` finds only the
    property definition in `properties.py`.
11. The two test files (3.11) and the suite script (3.12).
12. The version line in `blender_manifest.toml` (3.10; `__init__.py` was done in step 10).
13. **Build:** `cd $SW/HIHO_MOCAP && python3 build_zip.py`. Output `$SW/hiho_mocap-1.5.14.zip`. The printed list has
    three files more than the 1.5.13 zip's (`core/steady_hands.py`, `operators/cleanup.py`,
    `operators/steady_hands.py`) and no docs, no `MOCAP_CALIBRATION_FILES/`, `vendor/`, `wheels/`,
    `mediapipe_models/`.
14. **The suite on both Blenders:** `diagnostics/run_headless_suite.sh "$B52" $SW/hiho_mocap-1.5.14.zip 52` and
    `"$B53" ... 53`. Expected: the nine old tests give exactly the stage 0 result, and `test_steady_hands` and
    `test_cleanup_store` pass. Read both logs to the last line.
15. `ls -la ~/.hiho_mocap/ 2>/dev/null`: nothing in it changed during testing. If `current_setup.json` appeared or
    changed, stop and report.
16. **Pictures for the planner, before David sees anything** (memory: Fable is the first visual verifier). With the
    1.5.14 tree, the same three frames and views as `STEADY_HANDS_PROTOTYPE/shots/` (126, 1266, 1276, both hands, the
    TANTRUM take), made by pressing the real Steady Hands button in a scratch Blender window started with
    `--factory-startup` (adapt `STEADY_HANDS_PROTOTYPE/scripts/steady_gui.py`: replace its hand-swapping block with
    `bpy.ops.hiho_mocap.steady_hands()` and `bpy.ops.hiho_mocap.unsteady_hands()`). Never David's open file. If his
    Blender is in front, ask before a second Blender window opens on his screen. Put them in
    `SOFTWARE/MEDIA/HAND_NOISE_2026-11-27/STEADY_HANDS_BUILD_1514/` and report. The planner compares them with
    `R/pictures/stick_*.png`.
17. Report the numbers of steps 7, 9 and 14 before installing. **Install only on David's go** for this Mac, with the
    install and verify commands of the 1.5.13 work order, step 9, and the 1.5.14 zip. `pgrep -x Blender` must print
    nothing first; if Blender is open, ask David to quit it, never kill it. On the laptop an install also brings
    1.5.12 and 1.5.13 if they are not there yet: say so to David first.
18. Docs (3.13). Then report. **No `git` command.** The commit happens on the laptop, on David's word, path-limited to
    `HIHO_MOCAP/` plus `MEDIA/HAND_NOISE_2026-11-27/`.

Rollback, if David asks: install the 1.5.13 zip the same way. The "Lock Feet (cleanup)" checkbox comes back with
whatever that machine had set. No saved file, setting or take is changed by this build.

## 5. Checks that must pass

### 5.1 Equality gates (no margin)

- Stage 1: core against reference, eight hands, largest difference at most 1e-9 m, reports equal, on both Blenders.
- Stage 2: Lock Feet's fingerprints after equal the 1.5.13 baseline, four takes, both Blenders.
- The suite's nine old tests give the stage 0 result.

### 5.2 The reference's numbers (verified by the planner 11-27 on the iMac, Blender 5.3.0 and 5.2.0 LTS, identical)

Because stage 1 demands equality, `test_steady_hands` part B must print exactly these (right / left hand):

| Take | Bent back past 60 deg, before -> after | Any finger bridged | of which fallback | Kept frames moved, median | Fingertip shake mm/frame | Worst fingertip jump after | Wrist past a right angle, before -> after |
|---|---|---|---|---|---|---|---|
| 2026-11-16_16-01-48 | 8.3 / 5.8 % -> 0 / 0 | 32.8 / 31.2 % | 17.4 / 7.1 % | 1.38 / 1.67 mm | 3.85 -> 2.78 / 4.17 -> 3.05 | 22.4 / 25.0 mm | 0.72 -> 0.11 / 0.42 -> 0 % |
| 2026-11-18_15-46-32 | 6.5 / 6.6 % -> 0 / 0 | 21.5 / 44.6 % | 8.5 / 11.0 % | 1.28 / 1.65 mm | 2.80 -> 2.16 / 4.01 -> 2.91 | 33.3 / 19.8 mm | 1.22 -> 0 / 0.22 -> 0.08 % |
| 2026-11-18_16-02-38 | 0.1 / 0.2 % -> 0 / 0 | 0.9 / 14.1 % | 0 / 0 % | 1.22 / 1.36 mm | 1.71 -> 1.54 / 2.53 -> 2.26 | 9.5 / 16.2 mm | 0 -> 0 / 0 -> 0 % |
| 2026-11-25_15-19-23 (TANTRUM) | 24.6 / 25.4 % -> 0 / 0 | 69.6 / 67.6 % | 32.1 / 40.8 % | 2.38 / 1.98 mm | 9.54 -> 3.10 / 9.00 -> 2.89 | 40.1 / 28.5 mm | 1.33 -> 0 / 3.83 -> 0.19 % |

Per finger and every other number: `R/ref_results.json`. On every hand: bone length error 0.0 mm (20 bones), wrist
moved 0.0 mm, 0 untracked frames, the palm-side vote agrees. TANTRUM right hand, frames 1216 to 1335: worst fingertip
jump 15.5 mm.

Edge cases the reference passes (`ref_results.json`, block `edge`); the port passes them through stage 1 and part A:

- a hand frozen for half a second while the arm moves on: all 30 frames seen as untracked, the wrist stays on the
  body wrist, frames outside the stretch change by less than 1 mm;
- NaN for half a second: finite output; never tracked: returned unchanged, `skipped`; pure noise all take: returned
  unchanged, `skipped`; one finger pure noise all take: that finger bridged on all frames, its worst jump 9.4 mm, the
  other fingers 0 bridged;
- 40 and 12 frames: finite; 3 frames: skipped;
- a 30 fps copy (every second frame) of two takes: bridged 21.1 against 21.5 in 100, and 69.0 against 69.6;
- the whole hand lifted and lowered first, then steadied, against steadied then lifted: 0.0 mm apart;
- a right hand called "left": the vote disagrees.

### 5.3 Lock Feet today (verified by the planner 11-27 on the iMac, Blender 5.3.0, add-on **1.5.12**, `R/baseline_53.json`)

True on all four takes then, and still required after stage 2 on 1.5.13: 81 markers, 3600 frames, 60 fps; the empties
equal the loader's output (0.0 mm); the hand wrist sits on the body wrist (0.0 mm); Unlock gives the raw take back; a
second Unlock is refused; a re-lock with another dial does not stack; locking again with the defaults gives the first
result again.

Raw-take fingerprints on the iMac (they do not depend on Lock Feet, so 1.5.13 must give the same on the iMac):
`2026-11-16_16-01-48` `1ff4397c6657a4f6`, `2026-11-18_15-46-32` `b56188a866ef0438`,
`2026-11-18_16-02-38` `2217cb5a1137ecea`, `2026-11-25_15-19-23` `a21e72e71a6992d5`.

**Re-taken on 1.5.13 by the planner (iMac, Blender 5.3.0 and 5.2.0 LTS, identical; `R/baseline_1513_53.json`):**
the plant counts are the same as on 1.5.12 (92, 129, 90, 137), Lock Feet still changes all 81 markers, 44 of them
hand points, and the lock fingerprints are new, as the ankle fix intends. Lock with the defaults / lock with
`contact_height=0.03`:
`2026-11-16_16-01-48` `7198c3ac3232c79c` / `51ab2e78e4a2389f`, `2026-11-18_15-46-32` `c29fa28e6fcb474a` / `180845b1f9fa04ef`,
`2026-11-18_16-02-38` `d0c0c526147f12d5` / `2239d26c4d7732b4`, `2026-11-25_15-19-23` `7845f1c08aeb7d1e` / `fc61dbd93fd738c2`.
After stage 2 the same run must print these again on the iMac.

### 5.4 Speed

Steady Hands on a 60 s take (3600 frames, both hands) finishes in under 15 s on the iMac. The planner measured about
2 s per hand for the reference.

## 6. What NOT to touch

- `core/foot_locking.py` (1.5.13's file) and Lock Feet's dials, labels and messages, apart from the lines of 3.3.
  Lock Feet's own improvements (leave the body alone, hold sideways, plants by "low and still") are a separate design
  and are NOT part of this work order.
- `core/loader.py`, `core/enforce_rigid_bodies.py`, `core/output_rig.py`, `core/virtual_landmarks.py`,
  `core/bind_to_rig.py`, `core/build_rig.py`, `operators/bake_animation.py`, `operators/load_take.py`, Send to
  Character, Save Out, the Studio panel, `build_zip.py`.
- The maths and the defaults of the reference. No plane centring, no new limits, no smoothing changes.
- No automatic run at Spawn Rig, no extra dials in the redo panel, no new preference.
- The take folders (read only), `~/.hiho_mocap/`, David's open Blender file and its STEADY_HANDS_PREVIEW collection.
- Git, on either Mac.

## 7. Logged, not built (add to BUGS_AND_BACKLOG only as 3.13 says)

- Plane centring (design note 9.4): fixes the fingers leaning sideways and the fallback hand fanning its fingers, but
  fingers cross more on noisy takes. First thing to revisit after David's finger test take.
- A palm that snaps in one frame (up to 48 to 83 degrees on the noisy takes): a turn-speed test.
- Bridges that ease instead of running at one speed.
- The open/closed reading set by eye at one frame; the finger test take should check it.
- After Undo the row's label can be one press behind (as Lock Feet's is today); the next press puts it right.

## 8. When to STOP and report instead of improvising

- A start condition does not hold, or a checksum of section 3 does not match.
- Stage 0, step 4: a raw fingerprint on the iMac differs from section 5.3, or Unlock does not give the raw take back.
- Stage 1: any FAIL line, or WORST above 1e-9, on either Blender. Do not edit `steady_ref.py` to make it match.
- Stage 2: any fingerprint or status text differs from the 1.5.13 baseline.
- Any of the nine old suite tests changes result.
- A test of 3.11 cannot be written as described because the add-on does not behave as this work order assumes (say
  what you found; the store's design may need the planner).
- A reference take is an iCloud placeholder and `brctl download` does not bring it down.
- `~/.hiho_mocap/current_setup.json` appears or changes during testing.
- Blender is open on the Mac at install time and David is not there to quit it.
- Anything asks for a change to a file not listed in section 3, or to Lock Feet's own behaviour.

## 9. David's live look (Blender opened from Finder; about ten minutes; only after an install on his go)

The build session sends him a screen grab of the Cleanup block with both rows marked, before he looks.

1. N-panel, HIHO MOCAP: between "5. Rig" and "6. Bake + Export" there is "Cleanup (optional)" with **Lock Feet** and
   **Steady Hands**, without ticking anything. The "Lock Feet (cleanup)" checkbox at the bottom is gone.
2. Load Take on `2026-11-25_15-19-23` (TANTRUM). Go to frame 1276 and look at the right hand: the knot.
3. Press **Steady Hands**. A few seconds. The row now reads **Unsteady Hands**, the status line says how much was
   rebuilt, and the right hand at 1276 is a fist.
4. Play from about frame 1216 at real speed: the hands stay hands.
5. Press **Unsteady Hands**: the knot is back. Press **Steady Hands** again.
6. Press **Lock Feet**, then **Unlock Feet**: the hands stay steady the whole time.
7. Bake Animation, then play: the baked rig has the steady hands.
8. Load Take on a calm take (`2026-11-18_16-02-38`), Steady Hands: the hands should look the same as before the
   press.

Anything that reads or looks wrong, in his own words: a follow-up, not part of this build.

---

## 10. LAPTOP ADDENDUM (planner, Fable 5.2, 2026-12-02 08:32 PST, `Davids-MacBook-Pro`)

David, 2026-12-02: "lets get back to work on the HIHO Dev Todo, steady hands etc." The build runs on the **laptop**.
Where this section and sections 1 to 9 disagree, this section wins. Everything else stands as written.

**Checked by the planner on the laptop today, before any edit:**

- Start conditions 1 to 4 hold. Tree and manifest read 1.5.13, `SOFTWARE/hiho_mocap-1.5.13.zip` is there, the
  STATUS top bullet says 1.5.13 built and Fable verified. All nine checksums of section 3 match. No
  `core/steady_hands.py`, `operators/cleanup.py` or `operators/steady_hands.py` yet. No iCloud conflict copies in
  the add-on folder.
- `B52="/Applications/Blender.app/Contents/MacOS/Blender"` is 5.2.0 LTS and
  `B53="/Applications/Blender 5.3.app/Contents/MacOS/Blender"` is 5.3.0: the same names as on the iMac.
- The laptop's own Blenders have **1.5.12** installed (both). No Blender was running at 08:30.
- The only other session today (the reel research, Opus) reads `HIHO_MOCAP/` and never writes there. You are the
  one writer.

**What is different on the laptop:**

1. **The takes (stage 0 step 2).** Most files of the four takes were iCloud placeholders here. The planner
   downloaded every file that is NOT a video; the videos (about 1.9 GB) stay in iCloud on purpose, because the
   loader reads only `output_data/`. The check becomes: for each of the four takes,
   `find <take> -type f -flags +dataless ! -name "*.mp4"` prints nothing. If it prints something, `brctl download`
   those files and check again. **Do not download videos.** If a script or test turns out to need one, stop and
   report.
2. **Fingerprints (stage 0 steps 4 and 5).** Take your own baselines on the laptop, as step 4 says. The iMac's
   fingerprints in section 5.3 and in `R/baseline_1513_*.json` are NOT a gate here (another processor can change
   the last digit); write down whether the laptop's happen to equal them. Every other rule of step 4 is still a gate
   (`"addon": "1.5.13"`, unlock equals raw, a second unlock refused, lock again equals the first lock, 81 markers),
   and so is stage 2's rule: after equals before, same Blender, same Mac. Save the laptop's two baseline blocks
   as `R/baseline_1513_53_laptop.json` and `R/baseline_1513_52_laptop.json` (new files; do not touch the iMac's).
3. **`~/.hiho_mocap/` exists on the laptop** (step 15 was written for the iMac, where it did not). Before stage 0:
   `ls -la ~/.hiho_mocap/` and `shasum -a 256 ~/.hiho_mocap/*.json`. At 08:32 today `current_setup.json` started
   414093a5a58ab419 and `camera_rotations.json` 6a81bab22fd72071. After step 14 both must be byte for byte the
   same and no file may have appeared. If not, stop and report.
4. **The suite's baseline (stage 0 step 3)** is whatever the 1.5.13 zip gives on this laptop today. Record it. Last
   known here (11-20, on 1.5.11): everything passed except the stale `test_env_prefs`. The gate is unchanged: the
   nine old tests give the same result after as before.
5. **Speed (5.4):** the 15 second limit holds on the laptop too. Record the seconds.
6. **Pictures (step 16).** Run `pgrep -x Blender` first. If a Blender is running that you did not start, David has
   opened one: do not open a window, finish everything else and say so in your report. Otherwise go ahead, and
   quit only the Blender you started (by its process id).
8. **Correction to 3.11 part A (planner, 2026-12-02 09:00 PST, David's OK on the question card: "Yes, correct and
   rerun").** "No point moved more than 3 mm (measured 2.75)" was measured along ONE axis (`np.abs(Y - X).max()`,
   the ruler `ref_run.py` uses). Read as a straight-line distance the same made-up hand gives 3.28 mm (right) and
   3.21 mm (left), on the reference and on the core alike, so the build's first test stopped at that line, rightly.
   The test now uses the one-axis ruler for that one check and says so in its printed line. Nothing else in 3.11
   changes (the frozen-stretch check reads 0.65 mm on either ruler), and no add-on file changes.
7. **Stop after step 16 and report.** No install (step 17) and no git: the planner checks the build first, then
   David gives the go. Do the docs of 3.13 now, with "built on the laptop, NOT installed, NOT committed" in the
   STATUS bullet, **except** the handoff at the `DR_BAYUS/` root, the memory notes and `TASKS.md`: the planner
   writes those.
