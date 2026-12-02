"""Planner's scratch prototype (Fable, 2026-12-02): Bake with Escape.

Pressed from the panel it reads the motion in short chunks (a modal operator on a timer); Escape during the
reading cancels with nothing changed. Called from a script it runs straight through. Not add-on code: it uses
the batch pieces of bake_proto.py and the add-on's own helpers from the 1.5.14 tree.
"""
import time

import bpy

from HIHO_MOCAP.core.bind_to_rig import clear_hiho_constraints
from HIHO_MOCAP.operators import STATE
from HIHO_MOCAP.operators.bake_animation import HIHO_MOCAP_OT_bake_animation as REAL, _quaternion_continuity_pass
import bake_proto as P

CHUNK_SECONDS = 0.05      # how long one timer tick may read before it hands the window back
LAST = {}                 # for the test driver only


class HIHO_PROTO_OT_bake_modal(bpy.types.Operator):
    """Bake with Escape (prototype)"""
    bl_idname = "hiho_proto.bake_modal"
    bl_label = "Bake Animation (proto)"
    bl_options = {'REGISTER', 'UNDO'}

    @classmethod
    def poll(cls, context):
        return context.object is not None and context.object.type == 'ARMATURE'

    # ---- the three steps -------------------------------------------------------------------
    def _begin(self, context):
        arm = context.object
        scn = context.scene
        self._arm_name = arm.name
        self._frame_before = scn.frame_current
        self._frames = list(range(scn.frame_start, scn.frame_end + 1))
        self._bone_names = [pb.name for pb in arm.pose.bones]
        self._samples = []
        self._timer = None
        context.window_manager.progress_begin(0, 100)

    def _read_some(self, context, arm, budget):
        """Read frames until `budget` seconds are used (None = all of them). True once every frame is read."""
        scn = context.scene
        pose_bones = [arm.pose.bones[n] for n in self._bone_names]
        total = len(self._frames)
        t0 = time.perf_counter()
        while len(self._samples) < total:
            scn.frame_set(self._frames[len(self._samples)])
            self._samples.append([
                arm.convert_space(pose_bone=pb, matrix=pb.matrix, from_space='POSE', to_space='LOCAL')
                for pb in pose_bones
            ])
            if budget is not None and time.perf_counter() - t0 >= budget:
                break
        context.window_manager.progress_update(int(50 * len(self._samples) / max(total, 1)))
        return len(self._samples) >= total

    def _finish(self, context, arm):
        scn = context.scene
        wm = context.window_manager
        pose_bones = [arm.pose.bones[n] for n in self._bone_names]
        total = len(self._frames)
        constraint_count = clear_hiho_constraints(arm)
        if total:
            channels = P.decompose(pose_bones, self._samples)
            wm.progress_update(75)
            P.write_keys(arm, pose_bones, self._frames, channels)
        bones_respelled = keys_respelled = 0
        if arm.animation_data and arm.animation_data.action:
            action = arm.animation_data.action
            action.name = f"{arm.name}_baked"
            bones_respelled, keys_respelled = _quaternion_continuity_pass(action)
        hidden = REAL._hide_tracking_empties(arm)
        scn.frame_set(self._frame_before)
        wm.progress_end()
        spelling = (f"{keys_respelled} keys re-spelled on {bones_respelled} bones"
                    if keys_respelled else "verified continuous")
        self.report({'INFO'},
                    f"Baked {len(pose_bones)} bones x {total} frames; "
                    f"{constraint_count} HIHO constraints removed; {hidden} tracking "
                    f"empties hidden; quaternion spelling: {spelling}. "
                    f"The bones own the keyframes now.")
        LAST.update(result="finished", read=len(self._samples), finished_at=time.time())
        return {'FINISHED'}

    # ---- script path: straight through --------------------------------------------------------
    def execute(self, context):
        self._begin(context)
        arm = context.object
        self._read_some(context, arm, None)
        return self._finish(context, arm)

    # ---- panel path: chunks on a timer, Escape cancels ----------------------------------------
    def invoke(self, context, event):
        self._begin(context)
        wm = context.window_manager
        self._timer = wm.event_timer_add(0.01, window=context.window)
        wm.modal_handler_add(self)
        context.workspace.status_text_set("Baking: reading the motion. Esc cancels.")
        LAST.clear(); LAST.update(result="running", started_at=time.time(), ticks=0, other_events=0)
        return {'RUNNING_MODAL'}

    def modal(self, context, event):
        if event.type == 'ESC' and event.value == 'PRESS':
            return self._stop(context, "Bake cancelled. Nothing changed.")
        if event.type != 'TIMER':
            LAST["other_events"] = LAST.get("other_events", 0) + 1
            return {'RUNNING_MODAL'}          # nothing else gets through while the motion is being read
        LAST["ticks"] = LAST.get("ticks", 0) + 1
        LAST.setdefault("tick_times", []).append(round(time.time() - LAST.get("started_at", time.time()), 3))
        arm = bpy.data.objects.get(self._arm_name)
        if arm is None or arm.type != 'ARMATURE':
            return self._stop(context, "Bake stopped: the rig is gone. Nothing changed.")
        if not self._read_some(context, arm, CHUNK_SECONDS):
            done = int(100 * len(self._samples) / max(len(self._frames), 1))
            context.workspace.status_text_set(f"Baking: reading the motion, {done} in 100. Esc cancels.")
            return {'RUNNING_MODAL'}
        self._end_modal(context)
        return self._finish(context, arm)

    def _end_modal(self, context):
        if self._timer is not None:
            context.window_manager.event_timer_remove(self._timer)
            self._timer = None
        context.workspace.status_text_set(None)

    def _stop(self, context, message):
        self._end_modal(context)
        context.scene.frame_set(self._frame_before)
        context.window_manager.progress_end()
        self.report({'INFO'}, message)
        STATE["status_text"] = message
        LAST.update(result="cancelled", read=len(self._samples), message=message)
        return {'CANCELLED'}
