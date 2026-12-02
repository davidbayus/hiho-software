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
