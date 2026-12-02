# Bake writes its keys in one batch: WORK ORDER (2026-12-02)

**Status (2026-12-02 10:56 PST): BUILT as `1.5.15` (zip 10:26 PST, sha256 starts 85fc1b62a6a766d3), every gate passed, verified by the planner. Built in a scratch copy of the add-on folder, because a commit session was working in `SOFTWARE`; copied into the tree at 10:56 together with 1.5.16. One addition to the test on the way: parts A, B, D and E set the frame range to 180 frames themselves (a synthetic take leaves Blender's default end frame of 250).**

Written by Fable 5.2 (planner) on the laptop, 2026-12-02 10:30 PST. Executor: Opus 5.5, on the laptop
(`Davids-MacBook-Pro`). Design and evidence: `BAKE_SPEED_AND_ESCAPE_DESIGN_2026-12-02.md` (stage 1 only) and
`SOFTWARE/MEDIA/BAKE_BATCH_2026-12-02/`. Build: **1.5.14 -> 1.5.15**. One change: `operators/bake_animation.py`.
**No git. No install. No Escape or modal code in this build** (that is stage 2, David's call).

**What the planner verified.** The two new functions below are the planner's prototype
(`MEDIA/BAKE_BATCH_2026-12-02/scripts/bake_proto.py`) with new names. Run from a scratch script on the TANTRUM take,
they gave curves equal to 1.5.14's Bake in every case of section 5 (every difference 0.0), on Blender 5.3.0 and
5.2.0 LTS. **Not run by the planner: the functions inside the operator file, and the new test.** The gates decide.

`SW=/Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE`, `B52="/Applications/Blender.app/Contents/MacOS/Blender"` (5.2.0 LTS),
`B53="/Applications/Blender 5.3.app/Contents/MacOS/Blender"` (5.3.0), `C=~/Desktop/HIHO_ALL/HIHO_CAPTURES`.
Scratch files go in the folder the session that started you names, never in `SOFTWARE`.

## START CONDITIONS (all must hold; otherwise stop and report)

1. `scutil --get LocalHostName` = `Davids-MacBook-Pro`.
2. `blender_manifest.toml` reads `1.5.14`; `SOFTWARE/hiho_mocap-1.5.14.zip` exists (sha256 starts b33bba65639d1368).
3. Checksums (sha256), taken 10:20 PST today:
   - `operators/bake_animation.py` `1adc6a837c6d1a3f50ae217d1a4ce34792e7b5841f30d3b94eb79590f51749a3` (179 lines)
   - `diagnostics/run_headless_suite.sh` `f42c213d637101f4b6a179b3caa738d7c772f6cffb87b09666aac4ad217aade8`
   - `__init__.py` `78d645af7c5e6ca9b19876ded9ba5f545d1ec5a4804955493c770c53a998d407`
   - `blender_manifest.toml` `ecf8ce9f8968e463201be7d0b3c59af63c0acc5f53c134cb5fc1470099436be1`
4. No other session is editing these files (the session that started you says so).

## 1. Goal

Bake Animation gives exactly the curves it gives in 1.5.14, in about 2 seconds on a 60 second take instead of three
minutes. Nothing else about the button changes: label, tooltip, messages, what it removes and hides, Undo.

## 2. The change: `operators/bake_animation.py`

### 2.1 Two new module functions, placed between `_quaternion_continuity_pass` and the operator class

```python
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
```

### 2.2 In `HIHO_MOCAP_OT_bake_animation.execute`

Replace everything from the line `pose_bones = list(arm.pose.bones)` down to and including the last line of the
second `for i, f in enumerate(range(f0, f1 + 1)):` loop (`wm.progress_update(50 + int(50 * i / total))`), which is
lines 109 to 143 today, with:

```python
        pose_bones = list(arm.pose.bones)
        frames = list(range(f0, f1 + 1))
        total = len(frames)

        wm = context.window_manager
        wm.progress_begin(0, 100)

        # Pass 1: sample the constraint-driven pose per frame. Keys are only
        # written in pass 2, after the constraints are gone, so the sampling
        # is never contaminated by the keys being written.
        samples = []
        for i, f in enumerate(frames):
            scn.frame_set(f)
            samples.append([
                arm.convert_space(pose_bone=pb, matrix=pb.matrix,
                                  from_space='POSE', to_space='LOCAL')
                for pb in pose_bones
            ])
            wm.progress_update(int(50 * i / total))

        # Only OUR constraints come off. A character with its own rigging (a
        # downloaded rig, a student's IK, CloudRig) keeps it — removing every
        # constraint unconditionally destroyed that setup in one click.
        constraint_count = clear_hiho_constraints(arm)

        # Pass 2: every key in one batch per curve (1.5.15). No frame change.
        if total:
            channels = _split_samples(pose_bones, samples)
            wm.progress_update(75)
            _write_keys(arm, pose_bones, frames, channels)
```

Everything from `bones_respelled = keys_respelled = 0` to the end of the file stays byte for byte, and so does
everything above line 109 except the two inserted functions. The module docstring gets one sentence added before
"Design + David's locked choices": `Since 1.5.15 the keys are written one batch per curve
(BAKE_SPEED_AND_ESCAPE_DESIGN_2026-12-02.md).` Nothing else in the file changes.

### 2.3 Version

`__init__.py`: `"version": (1, 5, 14),` -> `(1, 5, 15),`. `blender_manifest.toml` line 4: `1.5.14` -> `1.5.15`.

## 3. The new test: `MOCAP_CALIBRATION_FILES/test_bake_batch.py` (the build writes it)

Same recipe as `test_steady_hands.py` (background, isolated config, `ADDON = "bl_ext.user_default.hiho_mocap"`,
`PASS` / `FAIL` / `INFO` / `SKIP` lines, non-zero exit on any failure, last line `ALL BAKE BATCH TESTS PASSED`,
`write_synthetic_take` from `synthetic_take.py`, the real takes found the way `test_lock_feet_ankle.py` finds them).

**The ruler is 1.5.14's own Bake, kept inside the test.** Copy the body of `execute` from the 1.5.14 zip
(`SOFTWARE/hiho_mocap-1.5.14.zip`, `operators/bake_animation.py`, lines 105 to 152: from `arm = context.object` to
`scn.frame_set(frame_before)`) into a plain function `bake_reference_1514(arm, scn, wm)` in the test file, changing
only what a function needs (`context.object` -> `arm`, `context.scene` -> `scn`, `self._hide_tracking_empties(arm)` ->
the operator class's static method called through `bpy.types.HIHO_MOCAP_OT_bake_animation._hide_tracking_empties` or a
copied helper, and the two imported helpers taken from the installed add-on's modules). Do not tidy it: it is the
ruler.

A helper `fresh_rig(body_npy)` gives a clean start each time: remove every object and every action the previous run
left (the test's own), set `scene.hiho_mocap.last_processed_path`, Spawn Rig, make the rig active and selected. A
helper `dump(arm, scn)` records, for every curve of the rig's action in order: data path, array index, group name,
number of keys, the `co`, `handle_left` and `handle_right` arrays, the set of (interpolation, left handle type, right
handle type, key type) over its keys, `auto_smoothing`, `extrapolation`; plus the action's name, the rig's action slot
identifier, the number of `HIHO_` constraints left on the rig, `scene.frame_current`, and every pose bone's matrix at
the first, middle and last frame of the baked range.

"Equal" below means: the same list of curves in the same order with the same groups; `np.array_equal` on every `co`,
`handle_left` and `handle_right` array; the same key kinds, smoothing and extrapolation; the same action name and
slot; the same constraint count and current frame; `np.array_equal` on every pose matrix. **No tolerance.**

- **A. Fresh bake, synthetic take, 180 frames.** `fresh_rig`, `bake_reference_1514`, dump. `fresh_rig`,
  `bpy.ops.hiho_mocap.bake_animation()`, dump. Equal. Also: 630 curves expected for a 63-bone rig (10 per bone) and
  180 keys on each: print the counts as `INFO`, and FAIL if any curve has a different number of keys than the range.
- **B. Baked twice.** As A, with the bake pressed twice in each run. Equal.
- **C. Overlapping ranges.** In each run: set the range to frames 1 to 120 and bake; then set it to 61 to 180 and
  bake. Equal, and every curve ends with 180 keys.
- **D. One Euler bone.** As A, but set one bone's `rotation_mode` to `'XYZ'` after Spawn Rig in both runs (use
  `forearm.L`; if the rig has no such bone, the first bone whose name starts with `forearm`). Equal.
- **E. Changed Preferences.** Set `preferences.edit.keyframe_new_interpolation_type = 'LINEAR'`,
  `keyframe_new_handle_type = 'VECTOR'`, `fcurve_new_auto_smoothing = 'NONE'`, then A and C again. Equal. Put the three
  Preferences back afterwards (the config is the test's own, but later parts run in the same process).
- **F. Real takes that are on the Mac, first 300 frames each** (`scene.frame_end = scene.frame_start + 299` after
  Spawn Rig, in both runs). Equal. `SKIP` with a clear line for a take that is missing or still in iCloud.
- **G. Speed, one real take if any is on the Mac, the whole range.** `fresh_rig`, time
  `bpy.ops.hiho_mocap.bake_animation()`. Print the seconds as `INFO`; FAIL above 20 s. (1.5.14 took 184 s on the
  TANTRUM take on this laptop; the prototype about 2 s.)
- **H. The operator still refuses what it refused:** with no armature active, `bpy.ops.hiho_mocap.bake_animation.poll()`
  is False.

`diagnostics/run_headless_suite.sh`: add `test_bake_batch` at the end of the `for t in ...` list, and "eleven" ->
"twelve" in the header comment.

## 4. Steps, in order

1. The start conditions. Record `ls -la ~/.hiho_mocap/` and `shasum -a 256 ~/.hiho_mocap/*.json` (at 08:32 today:
   `current_setup.json` 414093a5a58ab419, `camera_rotations.json` 6a81bab22fd72071).
2. The four reference takes' data files are on the Mac: for each,
   `find $C/<take> -type f -flags +dataless ! -name "*.mp4"` prints nothing. Do not download videos.
3. Edit `operators/bake_animation.py` (2.1, 2.2). `python3 -m py_compile` (bytecode to the scratch folder).
   `diff` against the 1.5.14 zip's copy: the only differences are the docstring sentence, the two new functions, and
   the replaced block.
4. Write `test_bake_batch.py` (section 3). It runs through the suite script in step 7, which installs the zip into
   its own settings folder; it must pass there before the build is reported.
5. Version lines (2.3). The suite script (section 3, last paragraph).
6. Build: `cd $SW/HIHO_MOCAP && python3 build_zip.py`. Output `$SW/hiho_mocap-1.5.15.zip`: the same 87 files as
   1.5.14, and only `operators/bake_animation.py`, `__init__.py`, `blender_manifest.toml` and
   `diagnostics/run_headless_suite.sh` differ from the 1.5.14 zip. Every shipped file equals the tree.
7. The suite on both Blenders: `diagnostics/run_headless_suite.sh "$B52" $SW/hiho_mocap-1.5.15.zip 52` and
   `"$B53" ... 53` (set `TMPDIR` to the scratch folder; run them in the background and wait). Expected: the eleven old
   tests exactly as on 1.5.14 today (10 pass; `test_env_prefs` fails, stale), and `test_bake_batch` passes. Read its
   log to the last line on both.
8. `~/.hiho_mocap/` unchanged (step 1's listing and checksums).
9. Docs, after the tests pass (run `date` for every time): one status line under the title of
   `BAKE_SPEED_AND_ESCAPE_DESIGN_2026-12-02.md` ("Stage 1 BUILT in 1.5.15, not installed, not committed"); one dated
   line at the end of `BAKE_ANIMATION_DESIGN_2026-07-02.md` ("2026-12-02, 1.5.15: the keys are written one batch per
   curve; the result is the same key for key; see BAKE_SPEED_AND_ESCAPE_DESIGN_2026-12-02.md"); a new top bullet in
   `STATUS.md` (1.5.15 built, the test numbers, NOT installed, NOT committed; 1.5.14 is what both laptop Blenders
   run); one dated entry at the end of `BUGS_AND_BACKLOG.md` (the 11-25 Bake freeze is cured in 1.5.15 by the batch
   write; still open: Escape inside Bake as stage 2, Save Out as FBX takes 133 s on a 60 s take). Not the handoff,
   memory or `TASKS.md`: the planner writes those.
10. Report (section 7). **Stop there: no install, no git.**

## 5. What the planner measured (the prototype against 1.5.14, TANTRUM take, `MEDIA/BAKE_BATCH_2026-12-02/results/`)

Every difference 0.0 (key values, left handles, right handles, the pose shown), the same curve order, groups, key
kinds, smoothing, extrapolation, action name and slot, in each of: the whole take (3,600 frames, 5.3.0); 300 frames
(5.3.0 and 5.2.0 LTS); baked twice (5.3.0); overlapping ranges 1 to 200 then 101 to 300 (5.3.0 and 5.2.0 LTS); the
same overlapping case and the 300 frames with the three Preferences changed. Times on the whole take: 1.5.14's Bake
183.8 s; the prototype 0.64 s reading, 0.30 s splitting, 0.22 s writing, 0.58 s for the quaternion pass, on 5.3.0
and within a few hundredths on 5.2.0 LTS.

## 6. What NOT to touch

Every file not named in sections 2 and 3. In `bake_animation.py`: `_iter_fcurves`, `_quaternion_continuity_pass`,
the class's texts, `poll`, `_hide_tracking_empties`, the report message. No modal operator, no timer, no Escape
handling, no new property, no change to Save Out. The take folders (read only), `~/.hiho_mocap/`, David's real
Blender settings (`~/Library/Application Support/Blender/`), git.

## 7. When to STOP and report instead of improvising, and what to report

Stop if: a start condition or checksum fails; `py_compile` fails; **any "Equal" check of the test fails** (say which
part, which curve, which array, the two values; do not touch the reference function or loosen "Equal" to make it
pass, and do not change the two functions of 2.1 beyond a fix you can show is needed, with the before and after
lines); any of the eleven old tests changes its result; the zip's file list or differences are not as step 6 says;
`~/.hiho_mocap/` changed; anything asks for a change outside sections 2 and 3.

Report: where you stopped; the diff of `bake_animation.py` against 1.5.14 (the changed regions); the test's PASS /
FAIL / SKIP counts per part and its INFO lines (the curve and key counts, the speed) on each Blender; the suite's
summary line on each Blender; the zip's sha256 and what differs from the 1.5.14 zip; the `~/.hiho_mocap/` check;
every file created or edited; any deviation, however small; anything that surprised you.
