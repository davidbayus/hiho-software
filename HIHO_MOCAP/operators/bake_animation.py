"""Bake Animation operator — write real keyframes onto the selected rig's bones.

Until baking, HIHO rigs animate through live constraints (skelly bones follow
the tracking empties; characters copy rotations from the skelly bones), so
there are no keyframes to clean up, retime, or export. Baking samples the
final visual pose on every frame of the scene range, writes keyframes the
bones own, strips the live constraints, and hides the tracking empties.
Re-running Load Take + Spawn Rig rebuilds the live version any time.
Since 1.5.15 the keys are written one batch per curve
(BAKE_SPEED_AND_ESCAPE_DESIGN_2026-12-02.md).
Since 1.5.16 the panel button reads the motion in chunks, and Esc cancels
the reading with nothing changed.
Design + David's locked choices: BAKE_ANIMATION_DESIGN_2026-07-02.md.
"""
import time

import bpy
import numpy as np

from ..core.bind_to_rig import clear_hiho_constraints
from . import STATE


def _iter_fcurves(action):
    """Blender 5.x slotted actions keep curves in layers/strips/channelbags."""
    curves = []
    layers = getattr(action, "layers", None)
    if layers:
        for layer in layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    curves.extend(bag.fcurves)
    if not curves:
        curves = list(action.fcurves)
    return curves


def _quaternion_continuity_pass(action):
    """Keep every quaternion channel on one spelling of the pose.

    The bake derives each frame's rotation independently, so a bone turning
    past 180° flips between q and -q — the same pose, opposite numbers.
    Smoothing later averages across the flip and swings the bone. Negating
    whole keyframes is pose-neutral. Each frame must be compared against the
    previous frame AS ALREADY CORRECTED — comparing against the raw previous
    frame only fixes the first frame of a flipped run.
    Diagnosis + validation: Z_JITTER_DIAGNOSIS_2026-08-04.md.
    """
    grouped = {}
    for fc in _iter_fcurves(action):
        if fc.data_path.endswith("rotation_quaternion"):
            grouped.setdefault(fc.data_path, {})[fc.array_index] = fc

    bones_fixed = 0
    keys_fixed = 0
    for data_path, channels in grouped.items():
        if len(channels) != 4:
            continue

        counts = {len(channels[i].keyframe_points) for i in range(4)}
        if len(counts) != 1 or 0 in counts:
            continue

        def read(fc, attr):
            buf = np.empty(len(fc.keyframe_points) * 2)
            fc.keyframe_points.foreach_get(attr, buf)
            return buf

        q = np.stack([read(channels[i], "co")[1::2] for i in range(4)], axis=1)

        signs = np.ones(len(q))
        reference = q[0].copy()
        for i in range(1, len(q)):
            if np.dot(q[i], reference) < 0.0:
                signs[i] = -1.0
                reference = -q[i]
            else:
                reference = q[i]

        flipped = int(np.count_nonzero(signs < 0))
        if flipped == 0:
            continue

        for i in range(4):
            fc = channels[i]
            for attr in ("co", "handle_left", "handle_right"):
                buf = read(fc, attr)
                buf[1::2] *= signs          # values only, never the frame numbers
                fc.keyframe_points.foreach_set(attr, buf)
            fc.update()

        bones_fixed += 1
        keys_fixed += flipped

    return bones_fixed, keys_fixed


def _split_samples(pose_bones, samples):
    """Matrices -> each bone's own location / rotation / scale numbers, frame by frame.

    Blender does the split itself, exactly as 1.5.14 did it: assign matrix_basis,
    read the properties back. That needs no frame change, so it is quick.
    """
    total = len(samples)
    channels = []
    for b, pb in enumerate(pose_bones):
        quat = pb.rotation_mode == 'QUATERNION'
        loc = np.empty((total, 3))
        rot = np.empty((total, 4 if quat else 3))
        scale = np.empty((total, 3))
        for i in range(total):
            pb.matrix_basis = samples[i][b]
            loc[i] = pb.location
            rot[i] = pb.rotation_quaternion if quat else pb.rotation_euler
            scale[i] = pb.scale
        channels.append((
            ("location", loc),
            ("rotation_quaternion" if quat else "rotation_euler", rot),
            ("scale", scale),
        ))
    return channels


def _write_keys(arm, pose_bones, frames, channels):
    """Every key of the bake, one batch per curve.

    Until 1.5.14 Bake called keyframe_insert once per bone per frame: about 2.3
    million calls on a 60 s take, each making Blender re-solve the whole curve so
    far (three minutes of frozen Blender). A new curve now gets all its keys at
    once, the way core/output_rig.py writes the tracking empties. A curve that
    already holds keys (a second bake, a rig keyed by hand) goes through Blender's
    own replace-or-insert call instead, so keys outside the baked range survive
    as they always did. Same curves either way, checked key for key against
    1.5.14: BAKE_SPEED_AND_ESCAPE_DESIGN_2026-12-02.md.
    """
    anim = arm.animation_data or arm.animation_data_create()
    if anim.action is None:
        anim.action = bpy.data.actions.new(f"{arm.name}Action")
    action = anim.action
    total = len(frames)
    frame_numbers = np.asarray(frames, dtype=np.float64)
    for pb, bone_channels in zip(pose_bones, channels):
        base = pb.path_from_id()
        for prop, values in bone_channels:
            for index in range(values.shape[1]):
                fc = action.fcurve_ensure_for_datablock(
                    arm, f"{base}.{prop}", index=index, group_name=pb.name)
                if len(fc.keyframe_points) == 0:
                    fc.keyframe_points.add(count=total)
                    co = np.empty(2 * total)
                    co[0::2] = frame_numbers
                    co[1::2] = values[:, index]
                    fc.keyframe_points.foreach_set("co", co)
                else:
                    points = fc.keyframe_points
                    for i in range(total):
                        points.insert(frames[i], float(values[i, index]), options={'FAST'})
                fc.update()
    return action


_READ_CHUNK_SECONDS = 0.05   # one timer tick reads this long, then hands the window back


class HIHO_MOCAP_OT_bake_animation(bpy.types.Operator):
    """Write one keyframe per frame onto the selected rig's bones over the
    scene frame range, then remove the live tracking constraints and hide the
    tracking empties. Load Take + Spawn Rig rebuilds the live rig anytime."""
    bl_description = ("Step 6. Turns the motion into real keyframes on the rig, so you can edit it "
                      "or export it. Click the rig first. Esc cancels while it reads the motion")
    bl_idname = "hiho_mocap.bake_animation"
    bl_label = "Bake Animation"
    bl_options = {'REGISTER', 'UNDO'}

    @classmethod
    def poll(cls, context):
        return context.object is not None and context.object.type == 'ARMATURE'

    # Bake has two halves. READING the motion changes nothing but the current
    # frame, so it can be stopped at any moment: pressed from the panel it runs
    # in short chunks on a timer, and Esc cancels with nothing changed (1.5.16).
    # WRITING (constraints off, keys on, empties hidden) happens in one go at
    # the end. A script that calls the operator gets both halves straight
    # through. Design: BAKE_SPEED_AND_ESCAPE_DESIGN_2026-12-02.md.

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
        """Sample the constraint-driven pose frame by frame until `budget`
        seconds are used (None = every frame). True once all frames are read.
        Keys are only written afterwards, with the constraints gone, so the
        sampling is never contaminated by the keys being written."""
        scn = context.scene
        pose_bones = [arm.pose.bones[name] for name in self._bone_names]
        total = len(self._frames)
        started = time.perf_counter()
        while len(self._samples) < total:
            scn.frame_set(self._frames[len(self._samples)])
            self._samples.append([
                arm.convert_space(pose_bone=pb, matrix=pb.matrix,
                                  from_space='POSE', to_space='LOCAL')
                for pb in pose_bones
            ])
            if budget is not None and time.perf_counter() - started >= budget:
                break
        context.window_manager.progress_update(
            int(50 * len(self._samples) / max(total, 1)))
        return len(self._samples) >= total

    def _finish(self, context, arm):
        scn = context.scene
        wm = context.window_manager
        pose_bones = [arm.pose.bones[name] for name in self._bone_names]
        frames = self._frames
        total = len(frames)

        # Only OUR constraints come off. A character with its own rigging (a
        # downloaded rig, a student's IK, CloudRig) keeps it — removing every
        # constraint unconditionally destroyed that setup in one click.
        constraint_count = clear_hiho_constraints(arm)

        # Every key in one batch per curve (1.5.15). No frame change.
        if total:
            channels = _split_samples(pose_bones, self._samples)
            wm.progress_update(75)
            _write_keys(arm, pose_bones, frames, channels)

        bones_respelled = keys_respelled = 0
        if arm.animation_data and arm.animation_data.action:
            action = arm.animation_data.action
            action.name = f"{arm.name}_baked"
            bones_respelled, keys_respelled = _quaternion_continuity_pass(action)

        hidden = self._hide_tracking_empties(arm)
        scn.frame_set(self._frame_before)
        wm.progress_end()

        spelling = (f"{keys_respelled} keys re-spelled on {bones_respelled} bones"
                    if keys_respelled else "verified continuous")
        self.report({'INFO'},
                    f"Baked {len(pose_bones)} bones x {total} frames; "
                    f"{constraint_count} HIHO constraints removed; {hidden} tracking "
                    f"empties hidden; quaternion spelling: {spelling}. "
                    f"The bones own the keyframes now.")
        return {'FINISHED'}

    def execute(self, context):
        self._begin(context)
        arm = context.object
        self._read_some(context, arm, None)
        return self._finish(context, arm)

    def invoke(self, context, event):
        self._begin(context)
        wm = context.window_manager
        self._timer = wm.event_timer_add(0.01, window=context.window)
        wm.modal_handler_add(self)
        context.workspace.status_text_set("Baking: reading the motion. Esc cancels.")
        return {'RUNNING_MODAL'}

    def modal(self, context, event):
        if event.type == 'ESC' and event.value == 'PRESS':
            return self._stop(context, "Bake cancelled. Nothing changed.")
        if event.type != 'TIMER':
            # Nothing else gets through while the motion is being read: a
            # click or a key could change the scene under the reading.
            return {'RUNNING_MODAL'}
        arm = bpy.data.objects.get(self._arm_name)
        if arm is None or arm.type != 'ARMATURE':
            return self._stop(context, "Bake stopped: the rig is gone. Nothing changed.")
        if not self._read_some(context, arm, _READ_CHUNK_SECONDS):
            done = int(100 * len(self._samples) / max(len(self._frames), 1))
            context.workspace.status_text_set(
                f"Baking: reading the motion, {done} in 100. Esc cancels.")
            return {'RUNNING_MODAL'}
        self._end_modal(context)
        return self._finish(context, arm)

    def cancel(self, context):
        # Blender ends the operator from outside (the window closes, a file loads).
        self._end_modal(context)
        context.window_manager.progress_end()

    def _end_modal(self, context):
        if self._timer is not None:
            context.window_manager.event_timer_remove(self._timer)
            self._timer = None
        workspace = getattr(context, "workspace", None)
        if workspace is not None:
            workspace.status_text_set(None)

    def _stop(self, context, message):
        self._end_modal(context)
        context.scene.frame_set(self._frame_before)
        context.window_manager.progress_end()
        self.report({'INFO'}, message)
        STATE["status_text"] = message
        return {'CANCELLED'}

    @staticmethod
    def _hide_tracking_empties(arm):
        # Only the skelly hangs from the tracking root empty; a baked character
        # has no empties of its own, so this quietly does nothing there.
        root = arm.parent
        if root is None or root.type != 'EMPTY':
            return 0
        hidden = 0
        for obj in [root, *root.children_recursive]:
            if obj.type == 'EMPTY':
                try:
                    obj.hide_set(True)
                    hidden += 1
                except RuntimeError:
                    pass
        return hidden
