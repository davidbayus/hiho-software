"""Lock Feet operator — stop planted feet from sliding, before Bake.

Runs core/foot_locking.py (ported from the vendored ajc27 operator, see
FOOT_LOCKING_DESIGN_2026-08-11.md) on the take's hiho_* tracking empties.
Edits the empties' location keys in place — values only, frame numbers
untouched — so the live constraint rig follows immediately and Bake writes
the locked result onto the bones. Fine-tuning lives in the redo panel;
frame-count parameters derive from the take's real fps, never hardcoded.
"""

import bpy

from ..core.foot_locking import FOOT_MARKERS
from . import STATE, cleanup
from .cleanup import (  # noqa: F401  (kept importable from here)
    _find_skelly_root, _gather_markers, _location_fcurves, _read_curve,
    _rig_is_baked, _write_marker,
)


class HIHO_MOCAP_OT_lock_feet(bpy.types.Operator):
    """Find every stretch where a heel or toe stays on the floor and hold it
    still there, easing in and out. Fixes foot sliding. Works on the tracking
    empties — run before Bake."""
    bl_idname = "hiho_mocap.lock_feet"
    bl_label = "Lock Feet"
    bl_options = {'REGISTER', 'UNDO'}

    target_feet: bpy.props.EnumProperty(
        name="Feet",
        items=[('BOTH', "Both", ""),
               ('LEFT', "Left only", ""),
               ('RIGHT', "Right only", "")],
        default='BOTH',
    )
    contact_height: bpy.props.FloatProperty(
        name="Contact height",
        description="Below this height a heel or toe counts as touching the floor",
        default=0.02, min=0.001, max=0.2, precision=3, subtype='DISTANCE',
    )
    floor_height: bpy.props.FloatProperty(
        name="Floor height",
        description="Planted markers are held exactly here "
                    "(calibration puts the floor at 0)",
        default=0.0, precision=3, subtype='DISTANCE',
    )
    knees_absorb: bpy.props.FloatProperty(
        name="Knees absorb",
        description="How much of the ankle's correction the knee and hip "
                    "take up (lower if the character rig runs its own leg IK)",
        default=1.0, min=0.0, max=1.0,
    )
    steady_body: bpy.props.BoolProperty(
        name="Steady the body",
        description="Carry the hip shift through the whole upper body",
        default=True,
    )

    def execute(self, context):
        if self.floor_height >= self.contact_height:
            self.report({'ERROR'},
                        "Floor height must be below Contact height — the foot "
                        "has to dip under the contact line to be held on the floor.")
            return {'CANCELLED'}

        root = _find_skelly_root(context)
        if root is None:
            self.report({'ERROR'},
                        "Load a take first — Lock Feet works on the tracking "
                        "empties, before Bake.")
            return {'CANCELLED'}

        gathered = _gather_markers(root)

        sides = {'BOTH': ("left", "right"),
                 'LEFT': ("left",),
                 'RIGHT': ("right",)}[self.target_feet]

        # Only markers matching the ankle's key count can play; a take is
        # only lockable on sides whose three foot markers all exist.
        usable_sides = []
        missing = []
        for side in sides:
            spec = FOOT_MARKERS[side]
            needed = spec["base"] + [spec["ankle"]]
            absent = [m for m in needed if m not in gathered]
            if absent:
                missing += absent
                continue
            usable_sides.append(side)
        if not usable_sides:
            self.report({'ERROR'},
                        "This take is missing foot markers: "
                        f"{', '.join(sorted(set(missing)))}. Nothing to lock.")
            return {'CANCELLED'}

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

        total_windows = sum(stats["windows"].values())
        if not total_windows and not stats["clamped_frames"]:
            self.report({'WARNING'},
                        f"No foot plants found below {self.contact_height:.3f} m "
                        "— is the floor at height 0 in this take? Try raising "
                        "Contact height.")
            return {'FINISHED'}

        per_side = ", ".join(f"{stats['windows'].get(s, 0)} {s}"
                             for s in usable_sides)
        msg = (f"Locked {total_windows} foot plants ({per_side}): "
               f"{stats['planted_frames']} frames held to the floor, "
               f"ankle re-solved on {stats['ankle_adjusted']}, "
               f"body steadied on {stats['body_frames']}.")
        if stats["skipped_feet"]:
            msg += f" Skipped (markers missing): {', '.join(stats['skipped_feet'])}."
        if _rig_is_baked(root):
            msg += (" This take is already baked — Spawn Rig again and lock "
                    "BEFORE Bake to see it on the rig.")
            self.report({'WARNING'}, msg)
        else:
            msg += (" Play to check — Unlock Feet flips back for comparison; "
                    "Bake writes it onto the rig.")
            self.report({'INFO'}, msg)
        STATE["status_text"] = msg
        return {'FINISHED'}


class HIHO_MOCAP_OT_unlock_feet(bpy.types.Operator):
    """Put the feet back exactly as the cameras saw them, so you can compare.
    Lock Feet flips it back on. The take on disk is never touched."""
    bl_idname = "hiho_mocap.unlock_feet"
    bl_label = "Unlock Feet"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        root = _find_skelly_root(context)
        if root is None:
            self.report({'ERROR'}, "Load a take first.")
            return {'CANCELLED'}

        gathered = _gather_markers(root)
        store = cleanup.sync(root, gathered)
        if not store["steps"]["feet"]:
            self.report({'ERROR'},
                        "Nothing to unlock — Lock Feet hasn't run on this take "
                        "since Blender opened. (Load Take always brings the "
                        "raw take back.)")
            return {'CANCELLED'}
        steps = dict(store["steps"])
        steps["feet"] = None
        out, steps = cleanup.run(context, root, gathered, store, steps)
        restored = out["written"]

        if steps["hands"]:
            msg = (f"Feet unlocked. Steady Hands is still on ({restored} markers "
                   "rewritten). Lock Feet flips it back.")
        else:
            msg = (f"Feet unlocked — this is the raw take ({restored} markers "
                   "restored). Lock Feet flips it back.")
        if _rig_is_baked(root):
            msg += (" This take is already baked — the rig keeps the baked "
                    "motion; only the tracking empties changed.")
            self.report({'WARNING'}, msg)
        else:
            self.report({'INFO'}, msg)
        STATE["status_text"] = msg
        return {'FINISHED'}
