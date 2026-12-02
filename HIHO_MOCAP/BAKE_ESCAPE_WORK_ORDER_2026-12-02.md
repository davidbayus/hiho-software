# Escape inside Bake: WORK ORDER (2026-12-02)

**Status (2026-12-02 10:56 PST): BUILT as `1.5.16` (zip 10:42 PST, sha256 starts a498d72aeeaa4b6d), every gate passed. The planner's window checks of section 6 passed on Blender 5.3.0 and 5.2.0 LTS. In the tree and installed on the laptop, both Blenders, 10:56 PST. Not committed.**

Written by Fable 5.2 (planner) on the laptop, 2026-12-02 10:35 PST. Executor: Opus 5.5, on the laptop
(`Davids-MacBook-Pro`). Design: `BAKE_SPEED_AND_ESCAPE_DESIGN_2026-12-02.md`, sections 4 (stage 2) and 7.
David, about 10:25 PST, in the HIHO dev session: **"Add Escape too"**.
Build: **1.5.15 -> 1.5.16**. One file again: `operators/bake_animation.py`. **No git. No install.**

**What the planner verified.** The operator below is the planner's prototype
(`MEDIA/BAKE_BATCH_2026-12-02/scripts/bake_modal_proto.py`) with the add-on's names. The prototype was run in a real
Blender 5.3.0 window with simulated key presses: Escape in the middle of the reading left everything as it was, a
finished run gave curves equal to 1.5.14's Bake, Command-Z undid it (design note section 7). **Not run by the
planner: this class inside the operator file.** The headless gate here is that the straight-through path still gives
the same curves; the planner runs the window checks itself after you report.

It builds on **1.5.15 as built and verified** (the batch write: `_split_samples`, `_write_keys`). The session that
starts you gives the work root, says that 1.5.15 passed the planner's checks, and gives the checksum of
`operators/bake_animation.py` as 1.5.15 left it. If that checksum does not match, stop.

## 1. Goal

Pressed from the panel, Bake reads the motion in short chunks; **Esc while it reads cancels with nothing changed**.
Left alone it finishes exactly as 1.5.15 does. Called from a script (the tests, `bpy.ops.hiho_mocap.bake_animation()`)
it runs straight through, exactly as 1.5.15 does.

## 2. The change: `operators/bake_animation.py`

### 2.1 Imports and one constant

After `import bpy` / `import numpy as np` add `import time` (keep the imports in the file's own order: standard
library first, so `import time` goes above `import bpy`). After
`from ..core.bind_to_rig import clear_hiho_constraints` add `from . import STATE`.

Directly above the operator class:

```python
_READ_CHUNK_SECONDS = 0.05   # one timer tick reads this long, then hands the window back
```

### 2.2 The operator class: replace it whole

Replace everything from the line `class HIHO_MOCAP_OT_bake_animation(bpy.types.Operator):` down to the line just
above `    @staticmethod` (the `_hide_tracking_empties` method stays byte for byte, as the last method of the class)
with:

```python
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

```

The texts are exact: "Baking: reading the motion. Esc cancels.", "Baking: reading the motion, {done} in 100. Esc
cancels.", "Bake cancelled. Nothing changed.", "Bake stopped: the rig is gone. Nothing changed.", and the tooltip. The
report message of a finished bake is 1.5.15's, character for character. No em dashes in new strings.

The module docstring gets one more sentence after the 1.5.15 one: `Since 1.5.16 the panel button reads the motion in
chunks, and Esc cancels the reading with nothing changed.`

### 2.3 Version

`__init__.py`: `(1, 5, 15)` -> `(1, 5, 16)`. `blender_manifest.toml` line 4: `1.5.15` -> `1.5.16`.

### 2.4 The test file: one new part in `MOCAP_CALIBRATION_FILES/test_bake_batch.py`

- **I. The class has both paths.** `bpy.types.HIHO_MOCAP_OT_bake_animation` has `execute`, `invoke`, `modal` and
  `cancel`; `bpy.ops.hiho_mocap.bake_animation.get_rna_type().description` ends with "Esc cancels while it reads the
  motion". (The window path itself cannot run in a background Blender; the planner checks it in a window.)

Parts A to H stay as they are and must pass unchanged: they call the operator the script way, which is the
straight-through path.

## 3. Steps, in order

1. Start conditions: the host; the work root and the 1.5.15 checksum the starting session gave; `py_compile` clean on
   the file before you touch it. `ls -la ~/.hiho_mocap/` and its checksums, as in the 1.5.15 work order.
2. Edit `operators/bake_animation.py` (2.1, 2.2). `python3 -m py_compile`. Show the diff against the 1.5.15 file:
   only the imports, the constant, the docstring sentence and the class body up to `_hide_tracking_empties` differ;
   `_iter_fcurves`, `_quaternion_continuity_pass`, `_split_samples`, `_write_keys` and `_hide_tracking_empties` are
   byte for byte as 1.5.15 left them.
3. Part I in the test file (2.4). The version lines (2.3).
4. Build: `python3 build_zip.py` in the add-on folder. `hiho_mocap-1.5.16.zip`: the same 87 files; against the 1.5.15
   zip only `operators/bake_animation.py`, `__init__.py` and `blender_manifest.toml` differ. Every shipped file
   equals the work root's tree.
5. The suite on both Blenders with the 1.5.16 zip (background, wait): the twelve tests give exactly what they gave
   on 1.5.15 (11 pass; `test_env_prefs` fails, stale). `test_bake_batch`: every part passes, part I included; its
   speed line (part G) still under 20 s.
6. `~/.hiho_mocap/` unchanged.
7. Report (section 5). **Stop there. No install, no git, no docs, and do not open a Blender window: the planner runs
   the window checks.**

## 4. What NOT to touch

Every other file. In this file: the four module functions and `_hide_tracking_empties`. No new operator, no new
property, no change to the panel (`ui/panels.py` already draws this operator; a panel button calls `invoke` by
itself). No Escape handling anywhere else. The take folders, `~/.hiho_mocap/`, David's real Blender settings, git.

## 5. When to STOP, and what to report

Stop if: the checksum or a start condition fails; `py_compile` fails; any part A to H of `test_bake_batch` fails or
changes (say which, with the values; do not touch the reference function or the meaning of "Equal"); any other test
changes its result; the zip's file list or differences are not as step 4 says; `~/.hiho_mocap/` changed; the
permission system refuses an edit (report it, do not look for another way); anything asks for a change outside
section 2.

Report: where you stopped; the diff of `bake_animation.py` against 1.5.15; the suite's summary line on each Blender
and `test_bake_batch`'s PASS / FAIL / SKIP counts per part with its INFO lines; the zip's path, sha256 and what
differs from the 1.5.15 zip; the `~/.hiho_mocap/` check; every file created or changed; any deviation, however
small; anything that surprised you.

## 6. The planner's window checks (not yours; listed so the record is in one place)

With `MEDIA/BAKE_BATCH_2026-12-02/scripts/bake_modal_drive.py`, `BAKE_OP=hiho_mocap.bake_animation`, a scratch window
started with `--factory-startup --enable-event-simulate`, own settings folder, the TANTRUM take, Blender 5.3.0 and
5.2.0 LTS: (1) Esc about 0.2 s into the reading: the timeline is inside the range when Esc arrives; afterwards 77
HIHO constraints, no action on the rig, no empty hidden, no new action in the file, the timeline back on frame 50,
the status line "Bake cancelled. Nothing changed."; (2) an "A" sent while it reads changes nothing; (3) left alone it
finishes, and its dump equals the straight-through dump of the same build and 1.5.14's own
(`compare.py`, every difference 0.0); (4) Command-Z after it brings back the constraints and removes the baked
action.
