# The HIHO stance as the A-pose: WORK ORDER (2026-11-27)

Written by Fable 5.2 (plan + review) on the iMac, 2026-11-27 11:27 PST, from a full read of the 1.5.11 code.
Executor: Opus 5.5, on either Mac (HIHO dev runs on both since 2026-11-27). **No git on either Mac in this work order.**
On the iMac, no git command of any kind in `SOFTWARE` until the git switch is finished
(`GIT_TWO_MACS_PROPOSAL_2026-11-27.md`). The commit is a separate step on the laptop, on David's word.
Design being built: `REST_STANCE_DESIGN_2026-11-27.md`, sections 0 to 9 (all four of David's questions answered) **as
corrected by its section 10, the planner review**. Where they disagree, section 10 and this work order win.
Build: **1.5.11 -> 1.5.12**. One logical change: the "A-pose" choice builds the HIHO stance. No add-on code was
changed by the review; every edit below was applied to a scratch copy and tested there (section 5).

---

## NEEDS DAVID'S CALL (one question; do not start until it is answered)

**David's answer: B** (2026-11-27 11:48 PST, his words in chat: "Yes, table B". All three parts of B: rolls, straight shoulders, heel from his takes.)

**The question, in plain language.** The stance you approved does not change. The numbers that store it need a
correction: FreeMoCap's A-pose table leaves the hand bones rolled the wrong way at rest, the approved table inherited
that, and a character's hand would turn a quarter turn at the wrist as soon as a take plays (in the build installed
today it is more than a third of a turn; the T-pose never had it). Picture: `STANCE_TEST_3_HAND_ROLL.jpg`.

- **A (the table as approved, `REST_STANCE_TABLE_2026-11-27.json`):** hands turned 90 degrees on any bound character.
- **B (Fable recommends, `REST_STANCE_TABLE_PLANNER_2026-11-27.json`):** the same stance, with (1) every bone's roll
  recomputed so the bone really keeps its own axes and the hand sits where the motion holds it, (2) the two shoulder
  bones left straight, as they always are in a take, (3) the heel bone angled the way the heel sits in five of his
  takes, so toe and heel both rest on the floor.

**This work order is written for B.** If the answer is A, or B without one of its three parts, **stop**: the planner
re-issues the table block and the test numbers (they are generated, a few minutes).

### Things David will see that the design did not spell out (no decision needed; say so if any is wrong)

1. **The rig looks exactly like the mockup he approved.** B changes how the bones are rolled about their own length,
   which cannot be seen on the plain rig. It shows on a character.
2. **Hands on characters sit differently from today's A-pose builds, on purpose.** A character bound to a 1.5.12 rig
   keeps its hands the way they were modeled. Files made with 1.5.8 to 1.5.11 keep their own rigs and are not touched.
3. **The rig stands about 3 cm lower at rest** than a 1.5.11 rig of the same take (0.805 m hip against 0.836 m on the
   11-25 take): the knees are bent and the legs angled, and the feet stay on the floor. Playback height is unchanged
   (the hips follow the take).
4. **The heel bone points further back at rest** than before (40 degrees from straight down instead of 15).
5. **The menu still says "A-pose".** Its tooltip now describes the new stance. Nothing to switch on any machine.
6. **T-pose is untouched**, to the last digit.

## 1. Goal

"Rig rest pose: A-pose" (the default, stored as `APOSE`) builds the HIHO stance: Auto-Rig Pro's articulation on HIHO's
own 63 bones (arms 21 degrees below horizontal, elbows bent 12, knees 7, hands flat, fingers curled), standing with
its feet on the floor. "T-pose" builds exactly what 1.5.11 builds. Upstream's 45-degree A-pose is no longer offered.
Why now: students model and bind around this rig at rest, baked clips are rest-pose specific, and the clip library
does not exist yet, so this is the cheap moment to settle the rest pose.

## 2. Review findings the build must honor (design vs. the 1.5.11 code and David's takes)

| # | Finding | How this work order handles it |
|---|---|---|
| F1 | "Keep the A-pose roll" does not keep a bone's axes in Blender. The hand would turn 90 degrees from rest whenever a take plays (151 in installed 1.5.11, 0 in the T-pose). | Table B: rolls recomputed, hand's roll = where its constraints hold it. Test: standing in the rest pose turns no bone. |
| F2 | The design's hip formula sinks the heel 1.1 to 3.1 cm under the floor on David's takes. | Hip height rests the lowest point of each foot (toe or heel) on the floor; heel bone at 40 degrees (from five takes). |
| F3 | The design's formula would move the T-pose hip 0.12 mm, over its own 0.1 mm limit. | The T-pose keeps upstream's three lines untouched; only other poses use the new rule. T-pose difference: exactly 0. |
| F4 | The two shoulder bones are one straight line in every take (the neck point is their midpoint). Auto-Rig Pro's 1.6 degree forward angle cannot occur and would read as a chest twist at rest. | Shoulders are left out of the table (upstream's entry stays). 54 bones change. |
| F5 | The stored identifier `APOSE` is read in exactly three places (`_REST_POSES`, `rest_pose_table()`, the enum). Nothing writes it into a .blend. | Identifier unchanged. Test sets the real preference both ways. |
| F6 | Five research scripts in `SOFTWARE/MEDIA/` read `build_rig._APOSE` and stop running after the rename. | Left as they are (records). Do not edit them. |
| F7 | The headless suite's result differs per Mac: the iMac has no `freemocap-env`, so `test_capture_feedback` fails there as well as the stale `test_env_prefs`. | The rule is "same result as the baseline on this Mac", not a fixed count (section 4, steps 2 and 8). |
| F8 | The iMac's Blenders run HIHO **1.5.9** (not 1.5.11). | Install step and rollback name the version actually found on the Mac (step 12). |

## 3. Files (2 edited code files, 2 version lines, 1 new test, 1 edited script, 4 docs)

All paths relative to `SOFTWARE/HIHO_MOCAP/` unless they start with `MEDIA/`. `M` = `SOFTWARE/MEDIA/REST_STANCE_TEST_2026-11-27`.

**How to make the two code edits: use the tested edit script, then compare with the expected files.** `M/edits_1512.py`
holds every edit below as (old text, new text) and refuses to run if an old text is not found exactly once. The
result must be byte-identical to `M/expected_after_edit/build_rig.py.txt` and `properties.py.txt` (made the same way
from the 1.5.11 files and tested). The texts are also written out below so the change can be read and, if the script
cannot be used, made by hand.

Before editing, the two files must still be the 1.5.11 files (sha256 first 16 characters):
`core/build_rig.py` = `c4999c0cf120bd20`, `properties.py` = `885752a3a6235056`.
Anything else = someone changed them since this was written: stop.

### 3.1 EDIT `core/build_rig.py` (six small edits; 286 lines become 367)

**E1. Rename upstream's A-pose table and say what it is now.** Replace

```python
# A-pose: the arm chain swings 45° down from the T-pose, the wrist roll goes
# to 0, everything else is identical. Verbatim from ajc27 freemocap_apose.py
# (the rest pose upstream's 2.0 GUI offers since 2026-09-24, addon PR #77).
_APOSE: Dict[str, Tuple[Tuple[float, float, float], float]] = {
```

with

```python
# Upstream's A-pose: the arm chain swings 45° down from the T-pose, the wrist
# roll goes to 0, everything else is identical. Verbatim from ajc27
# freemocap_apose.py (the rest pose upstream's 2.0 GUI offers since 2026-09-24,
# addon PR #77). Not in the menu since 1.5.12: the HIHO stance below took its
# place. Kept as the record of what 1.5.8 to 1.5.11 built, as the base the
# stance table starts from, and for diagnostics that compare against it.
_APOSE_UPSTREAM: Dict[str, Tuple[Tuple[float, float, float], float]] = {
```

(The eight entries inside that dict and its closing brace stay exactly as they are.)

**E2. Add the stance table and point the menu's "A-pose" at it.** Replace the one line

```python
_REST_POSES = {"APOSE": _APOSE, "TPOSE": _TPOSE}
```

with (27 right-side bones; generated from `REST_STANCE_TABLE_PLANNER_2026-11-27.json`; the same text is in
`M/results/stance_block_variant_B.txt`):

```python
# The HIHO stance (1.5.12): Auto-Rig Pro's articulation on HIHO's own bones.
# Arms 21° below horizontal, elbows bent 12°, knees 7°, hands flat, fingers
# gently curled. The menu calls it "A-pose" and the stored identifier stays
# "APOSE", so every machine that saved "A-pose" builds the stance by itself.
# RIGHT side only, in DEGREES: ((Euler X, Y, Z), roll). The left side is the
# exact mirror (Euler Y, Euler Z and the roll change sign). Bones not listed
# keep upstream's entry. 27 right-side bones = 54 bones changed.
# How the numbers were made and proven: REST_STANCE_DESIGN_2026-11-27.md.
# Generated from the table file; do not edit by hand.
_STANCE_RIGHT_DEG: Dict[str, Tuple[Tuple[float, float, float], float]] = {
    "upper_arm.R":    ((-8.981, -111.419, 3.357), -110.16),
    "forearm.R":      ((7.827, -111.032, -1.987), -112.235),
    "hand.R":         ((19.944, -89.621, -20.258), -90.034),
    "thumb.carpal.R": ((87.505, -91.198, -39.62), -0.134),
    "thumb.01.R":     ((-24.597, -110.873, 54.58), -34.021),
    "thumb.02.R":     ((-61.675, -114.773, 65.773), -16.389),
    "thumb.03.R":     ((97.193, -69.456, -96.93), -3.558),
    "palm.01.R":      ((22.278, -87.15, -8.04), 3.454),
    "f_index.01.R":   ((16.805, -94.483, -13.935), -4.406),
    "f_index.02.R":   ((13.368, -100.366, -8.588), -10.555),
    "f_index.03.R":   ((0.274, -106.177, -0.134), -16.197),
    "palm.02.R":      ((16.142, -83.882, -15.331), 6.205),
    "f_middle.01.R":  ((8.858, -97.978, -6.312), -8.07),
    "f_middle.02.R":  ((-2.519, -100.138, 1.631), -10.049),
    "f_middle.03.R":  ((-0.643, -107.102, 0.3), -17.048),
    "palm.03.R":      ((34.322, -88.246, -44.085), 1.252),
    "f_ring.01.R":    ((-24.556, -95.382, 19.661), -4.699),
    "f_ring.02.R":    ((-3.575, -101.908, 2.137), -11.734),
    "f_ring.03.R":    ((7.878, -108.592, -3.42), -19.227),
    "palm.04.R":      ((-14.304, -93.638, -6.716), -2.484),
    "f_pinky.01.R":   ((-9.353, -101.507, 5.701), -11.002),
    "f_pinky.02.R":   ((-3.883, -106.794, 1.843), -16.454),
    "f_pinky.03.R":   ((-2.34, -115.02, 0.708), -24.633),
    "thigh.R":        ((3.478, -169.985, -0.393), 10.426),
    "shin.R":         ((-3.559, -171.353, 0.345), 8.326),
    "foot.R":         ((106.213, 0, 0), 0),
    "heel.02.R":      ((-140, 0, 0), 0),
}


def _stance_table() -> Dict[str, Tuple[Tuple[float, float, float], float]]:
    table = dict(_APOSE_UPSTREAM)
    for name, ((x, y, z), roll) in _STANCE_RIGHT_DEG.items():
        table[name] = (
            (math.radians(x), math.radians(y), math.radians(z)), math.radians(roll))
        table[name[:-1] + "L"] = (
            (math.radians(x), math.radians(-y), math.radians(-z)), math.radians(-roll))
    return table


_STANCE = _stance_table()

_REST_POSES = {"APOSE": _STANCE, "TPOSE": _TPOSE}
```

**E3 and E4. `rest_pose_table()`: docstring and fallback.** Replace

```python
    """The rest pose the preferences ask for (A-pose unless switched to T)."""
```

with

```python
    """The rest pose the preferences ask for: the A-pose (since 1.5.12 the
    HIHO stance) unless switched to T."""
```

and replace

```python
    return _REST_POSES.get(choice, _APOSE)
```

with

```python
    return _REST_POSES.get(choice, _STANCE)
```

**E5. A helper for the hip height.** Replace the line

```python
# ---- Public API -------------------------------------------------------------
```

with

```python
def _standing_height(rest_pose, bone_lengths: Dict[str, float]) -> float:
    """Hip height that rests the lowest point of the feet on the floor.

    For each leg: how far down the thigh and the shin reach in this rest pose
    (bone length times how steeply the bone points down), plus the foot or the
    heel, whichever ends lower. The two legs are averaged, as upstream does.
    """
    def reach(bone_name: str) -> float:
        rotation, _roll = rest_pose[bone_name]
        direction = mathutils.Euler(rotation, "XYZ").to_matrix() @ mathutils.Vector((0.0, 0.0, 1.0))
        default = _ARMATURE_DEFINITION[bone_name].get("default_length", 0.05)
        return -direction.z * bone_lengths.get(bone_name, default)

    total = 0.0
    for side in ("R", "L"):
        total += reach(f"thigh.{side}") + reach(f"shin.{side}")
        total += max(reach(f"foot.{side}"), reach(f"heel.02.{side}"))
    return total / 2.0


# ---- Public API -------------------------------------------------------------
```

**E6. Use it for every pose except upstream's T-pose.** Inside `build_freemocap_armature`, replace

```python
    pelvis_z = avg_ankle_proj + avg_shin + avg_thigh
```

with

```python
    pelvis_z = avg_ankle_proj + avg_shin + avg_thigh
    # The lines above are upstream's straight-leg sum and stay as they are for
    # upstream's T-pose (1:1). Any other rest pose bends or angles the legs, so
    # its hip height comes from the table's own angles instead.
    if rest_pose is not _TPOSE:
        pelvis_z = _standing_height(rest_pose, bone_lengths)
```

(The five lines above it that compute `avg_ankle_proj`, `avg_shin`, `avg_thigh` do not change.)

Nothing else in this file changes: `_ARMATURE_DEFINITION`, `_TPOSE`, `_finger_chain_pose`, `measure_bone_lengths`, and
the bone-building loop stay as they are.

### 3.2 EDIT `properties.py` (two text edits in the `rest_pose` preference; the identifier and default do not change)

Replace

```python
            "A-pose (arms 45 degrees down) is what characters are modeled "
            "around and what rigging tools expect; T-pose matches "
```

with

```python
            "A-pose (arms a little down, soft elbows and knees, hands flat) "
            "is what characters are modeled around and what rigging tools "
            "expect; T-pose matches "
```

and replace

```python
            ('APOSE', "A-pose", "Arms 45 degrees down, fingers fanned (HIHO default)"),
```

with

```python
            ('APOSE', "A-pose", "Arms a little down with soft elbows and knees, hands flat, "
                                "fingers curled: the standard rigging stance (HIHO default)"),
```

### 3.3 Version (two lines)

- `blender_manifest.toml` line 4: `version = "1.5.11"` -> `version = "1.5.12"`.
- `__init__.py` line 14: `"version": (1, 5, 11),` -> `"version": (1, 5, 12),`.

### 3.4 NEW test `MOCAP_CALIBRATION_FILES/test_rest_stance.py`

Copy `M/test_rest_stance.py` there unchanged (sha256 starts `3b0d3580fd539a42`). It was run on 2026-11-27 against a
scratch copy of the patched add-on on Blender 5.2 LTS and 5.3: all cases pass. What it checks, through the real
preference and the real Spawn Rig button:

1. T-pose: arms level, hip height = upstream's straight-leg sum, all 63 directions from the T table; and, when
   `HIHO_REST_BASELINE` names a file written by the previous build, identical to that build bone for bone.
2. The table in the code equals `REST_STANCE_TABLE_PLANNER_2026-11-27.json` (54 bones); the other 9 keep upstream's entry.
3. A-pose (default) on the synthetic take: arm 21.14, elbow 11.83, knee 7.05 (each within 0.05), palm flat, 63 bones,
   77 constraints, the two feet's lowest points average to the floor within 0.1 mm.
4. Standing exactly in the rest pose turns no bone (under 0.05 degrees).
5. On each reference take that is on the Mac and downloaded (`2026-11-25_15-19-23`, `2026-09-19_16-06-36`): the hip
   height and the four foot heights the planner measured; then, every 30th frame, against a rig built from upstream's
   A-pose under the same dots: every bone points the same way (under 0.5 degrees), every bone hits its target (under
   0.05), the hand's orientation in space is unchanged (under 0.5). A take that is missing or still in iCloud is
   skipped with a printed line, never opened.

### 3.5 EDIT `diagnostics/run_headless_suite.sh`

- Add `test_rest_stance` to the end of the `for t in ...` list.
- Header comment: "the seven headless tests" -> "the eight headless tests".

### 3.6 Docs, AFTER the tests pass (run `date` for every time you write)

- `STATUS.md`: new top bullet (1.5.12 built, which Mac, tests, installed into which Blenders, live check owed,
  David's answer B, not committed).
- `REST_STANCE_DESIGN_2026-11-27.md`: one status line under the title ("BUILT 1.5.12, see work order"). Do not edit
  its sections.
- `BUGS_AND_BACKLOG.md`: one dated entry: "A-pose rigs from 1.5.8 to 1.5.11 have the hand rolled 135 to 151 degrees
  from where the constraints hold it (upstream's A-pose table); fixed for new rigs in 1.5.12; old files keep their
  rigs; an item for the FreeMoCap note."
- `STUDIO_FOR_STUDENTS_DESIGN_2026-10-15.md`, build H row: "upper arm 45 degrees below horizontal" -> "upper arm 21
  degrees below horizontal (the 1.5.12 stance)". That one phrase only.
- The day's handoff at `DR_BAYUS/` root.

## 4. Commands, in order

`B52="/Applications/Blender.app/Contents/MacOS/Blender"` (5.2.0 LTS), `B53="/Applications/Blender 5.3.app/Contents/MacOS/Blender"`
(5.3.0), both verified on the iMac 11-27. `SW=/Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE`, `M=$SW/MEDIA/REST_STANCE_TEST_2026-11-27`.
Use absolute paths. Put scratch files in the session scratchpad, not in `SOFTWARE`.

1. `scutil --get LocalHostName` (write the answer in the handoff). David's answer line at the top is filled in with B.
   `shasum -a 256 $SW/HIHO_MOCAP/core/build_rig.py $SW/HIHO_MOCAP/properties.py` matches section 3.
2. **Baseline suite, before any edit**, on both Blenders:
   `$SW/HIHO_MOCAP/diagnostics/run_headless_suite.sh "$B52" $SW/hiho_mocap-1.5.11.zip base52` and the same with `"$B53"`
   and `base53`. Write down which tests pass and fail. Measured 11-27 on the iMac, both Blenders: 5 pass, 2 fail
   (`test_env_prefs`, stale since 10-24, and `test_capture_feedback`, no `freemocap-env` on the iMac). On the laptop
   on 11-20: 6 pass, `test_env_prefs` fails. Any other failure = stop.
3. **Baseline T-pose, before any edit.** The suite prints `work: <folder>`; its `cfg` subfolder is an isolated
   1.5.11 install. Copy the test into the scratchpad next to the helper and the table so it can run before it is
   added to the tree:
   `mkdir -p <scratch>/t/MOCAP_CALIBRATION_FILES && cp $SW/HIHO_MOCAP/MOCAP_CALIBRATION_FILES/synthetic_take.py $M/test_rest_stance.py <scratch>/t/MOCAP_CALIBRATION_FILES/ && cp $SW/HIHO_MOCAP/REST_STANCE_TABLE_PLANNER_2026-11-27.json <scratch>/t/`
   then, for each Blender, with that Blender's own `base` work folder:
   `BLENDER_USER_RESOURCES=<work>/cfg HIHO_REST_BASELINE=<scratch>/tpose_52.json "$B52" --background --python-exit-code 1 --python <scratch>/t/MOCAP_CALIBRATION_FILES/test_rest_stance.py`
   Expected last line: `BASELINE WRITTEN ...`, exit code 0. (`tpose_53.json` for 5.3.)
4. **The code edits (3.1, 3.2)** with the tested script:
   ```
   python3 - <<'EOF'
   import sys
   sys.path.insert(0, "/Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE/MEDIA/REST_STANCE_TEST_2026-11-27")
   import edits_1512 as E
   for path, edits in (("/Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE/HIHO_MOCAP/core/build_rig.py", E.build_rig_edits("B")),
                       ("/Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE/HIHO_MOCAP/properties.py", E.properties_edits())):
       text = open(path).read()
       open(path, "w").write(E.apply(text, edits))
       print("edited", path)
   EOF
   ```
   Then both of these must print nothing:
   `diff $SW/HIHO_MOCAP/core/build_rig.py $M/expected_after_edit/build_rig.py.txt`
   `diff $SW/HIHO_MOCAP/properties.py $M/expected_after_edit/properties.py.txt`
5. The version lines (3.3), the test file (3.4: `cp $M/test_rest_stance.py $SW/HIHO_MOCAP/MOCAP_CALIBRATION_FILES/`),
   the suite script (3.5).
6. `python3 -m py_compile` on `core/build_rig.py`, `properties.py`, `__init__.py`, `MOCAP_CALIBRATION_FILES/test_rest_stance.py`.
7. **Tree check with factory settings, both Blenders** (no install involved):
   `"$B52" --background --factory-startup --python-exit-code 1 --python $M/tree_check.py -- $SW` and the same with `"$B53"`.
   Expected on a Mac that has both reference takes downloaded: two lines of numbers that match section 5, then
   `TREE CHECK PASSED on 2 take(s)`. Before running, check the takes are not iCloud placeholders:
   `find ~/Desktop/HIHO_ALL/HIHO_CAPTURES/2026-11-25_15-19-23/output_data ~/Desktop/HIHO_ALL/HIHO_CAPTURES/2026-09-19_16-06-36/output_data -name "mediapipe*" -flags +dataless`
   must print nothing; if it prints files, `brctl download <each file>` first (on the iMac they were local on 11-27).
8. **Build:** `cd $SW/HIHO_MOCAP && python3 build_zip.py`. Output `$SW/hiho_mocap-1.5.12.zip`. The printed list contains
   `core/build_rig.py` and `properties.py` and no docs, no `MOCAP_CALIBRATION_FILES/`, `vendor/`, `wheels/`,
   `mediapipe_models/`. Then the suite on both Blenders:
   `diagnostics/run_headless_suite.sh "$B52" $SW/hiho_mocap-1.5.12.zip 52` and `"$B53" ... 53`.
   Expected: the seven old tests give exactly the baseline result of step 2, and `test_rest_stance` passes.
9. **T-pose against the previous build**, for each Blender, with the NEW run's work folder and the file from step 3:
   `BLENDER_USER_RESOURCES=<work>/cfg HIHO_REST_BASELINE=<scratch>/tpose_52.json "$B52" --background --python-exit-code 1 --python $SW/HIHO_MOCAP/MOCAP_CALIBRATION_FILES/test_rest_stance.py`
   Expected: `PASS  T-pose rest identical to the previous build (largest difference 0.0e+00)` and
   `ALL REST STANCE TESTS PASSED`.
10. `ls -la ~/.hiho_mocap/ 2>/dev/null`: nothing in it changed during testing (on the iMac the folder did not exist
    on 11-27). If `current_setup.json` appeared or changed, stop and report.
11. Report the numbers of steps 7 to 9 before installing. **Install only on David's go** for this Mac.
12. **Install.** `pgrep -x Blender` must print nothing; if Blender is open, ask David to quit it, never kill it. Read
    the installed version first: `grep '^version' ~/Library/Application\ Support/Blender/5.2/extensions/user_default/hiho_mocap/blender_manifest.toml`
    (and `5.3`). On the iMac it was **1.5.9** on 11-27, so this install also brings 1.5.10 and 1.5.11 (Remember the
    Setup) to the iMac: say so to David before installing there. Confirm the flags with
    `"$B53" --command extension install-file --help | tail -25`, then:
    `"$B53" --command extension install-file -r user_default --enable $SW/hiho_mocap-1.5.12.zip`
    `"$B52" --command extension install-file -r user_default --enable $SW/hiho_mocap-1.5.12.zip`
13. Verify installed == zip == tree for both Blenders: unzip the zip to the scratchpad and
    `diff -r -x __pycache__ -x .DS_Store` against `~/Library/Application Support/Blender/5.3/extensions/user_default/hiho_mocap`
    and `.../5.2/...`; both manifests read `1.5.12`.
14. Docs (3.6). Then report. **No `git` command.** The commit happens on the laptop, on David's word, path-limited to
    `HIHO_MOCAP/` plus the `MEDIA/REST_STANCE_TEST_2026-11-27/` folder.

Rollback, if David asks: the same two install commands with the zip of the version step 12 found on that Mac
(`hiho_mocap-1.5.11.zip` on the laptop, `hiho_mocap-1.5.9.zip` on the iMac). Nothing else to undo: the preference
keeps saying "A-pose" either way.

## 5. Checks that must pass

"Must hold" numbers below were measured by the planner on 2026-11-27, on the 1.5.11 code with these exact edits
applied, Blender 5.2.0 LTS and 5.3.0 (identical on both).

| Design check (section 7) | Must hold | Where it is checked |
|---|---|---|
| 1. Stance on real takes | arm 21.14, elbow 11.83, knee 7.05 (each within 0.05); 63 bones; 63 bound, 77 constraints; it plays | steps 7, 8 |
| 1. Feet on the floor | 11-25: hip 0.80545 m, toes -0.9 / +4.0 mm, heels -2.2 / +2.2 mm. 09-19: hip 0.81695 m, toes +4.7 / +15.6, heels -5.5 / +5.5 (within 0.3 mm). On any take the two feet's lowest points average to 0 within 0.1 mm | steps 7, 8 |
| 2. T-pose regression | every bone's head, tail and axes identical to 1.5.11 (largest difference 0.0); hip 0.83637 m on 11-25, 0.84047 m on 09-19 | steps 7, 9 |
| 2. Preference | `APOSE` builds the stance with no switching and no warning; `TPOSE` builds the T-pose | step 8 (`test_rest_stance` sets the real preference) |
| 3. Playback against upstream's A-pose | every bone points the same way (under 0.5 degrees; measured 0.04 over all 3,600 frames); every bone hits its target (under 0.05; measured 0.0); hand orientation in space unchanged | step 8 |
| 3. Twist, for David's eye | Report only, no pass or fail. Measured on 11-25 against today's build: thigh 1, shin 2, foot 9, heel 4, upper arm 5, forearm 0 degrees (typical); palm, fingers, thumb 68 to 99 degrees, which is F1 being corrected (against a T-pose build no bone's typical twist is over 13). Sudden axis jumps: 4,061 against today's 4,470; none new | planner's run, `M/results/` |
| New: rest pose agrees with its own constraints | standing in the rest pose turns no bone (under 0.05 degrees; measured 0.0) | step 8 |
| Suite | the seven existing tests give the same result as this Mac's baseline | steps 2, 8 |
| Install | installed == zip == tree, both Blenders, manifests 1.5.12 | step 13 |

Design checks 4 (Studio chain on the chibi), 5 (FBX round trip) and 6 (David's eye) are live checks: section 9.
They were **not** run by the planner and are not claimed.

## 6. What NOT to touch

- `_TPOSE`, `_finger_chain_pose`, `_ARMATURE_DEFINITION`, `measure_bone_lengths`, the bone-building loop, and the five
  hip-height lines above E6.
- The numbers in the table. They are generated; a wrong-looking number is a question for the planner, not an edit.
- `core/bind_to_rig.py` (the constraint table, the wrist limit at influence 0), `core/marker_fit.py` (it already reads
  `rest_pose_table()`), `core/topology.py`, `core/loader.py`, `core/enforce_rigid_bodies.py`.
- The preference's identifier (`'APOSE'`, `'TPOSE'`), its default, its name "Rig rest pose", the menu word "A-pose".
- Load Take, Spawn Rig, Bake, Lock Feet, Save Out, Send to Character.
- The head bone (`face`), the one-point knuckle structure, the bone count: each is its own conversation (design
  section 6).
- `REST_STANCE_TABLE_2026-11-27.json` (the approved table stays as the record), `REST_STANCE_TABLE_PLANNER_2026-11-27.json`,
  everything in `MEDIA/`, the five research scripts that read `_APOSE`, `vendor/`, `wheels/`, `mediapipe_models/`.
- `test_env_prefs` (stale, do not "fix" it here). Old zips in `SOFTWARE/` (do not move or tidy). Never delete a file.
- David's saved .blend files and takes. Nothing in `~/Desktop/HIHO_ALL/` is written by this build.
- No shipped rest-pose rig file (Studio build H), no proportions table, no FreeMoCap note: later, separate.
- No git, no GitHub.

## 7. Logged, not built (add to BUGS_AND_BACKLOG only if David asks)

- A take whose two legs measure different lengths leaves one foot a few mm under the floor and the other the same
  amount over it (5.5 mm on 09-19). Upstream averages the legs the same way; 1.5.11 has its right heel 10.8 mm under
  the floor on that take.
- The hand tracking in both takes jumps on its own (30 to 54 single-frame hand flips per hand on 11-25, hundreds on
  the fingertips), in every build. A per-frame finger cleanup is already on the backlog next to Lock Feet.
- Send to Character from an OLD A-pose rig (1.5.8 to 1.5.11) onto a character rigged with 1.5.12 mixes the two hand
  conventions. Spawn the take again in 1.5.12 instead (David's answer to question 3 covers this).
- The Studio auto-rig takes its hand roll from the same table, so auto-rigged characters made with 1.5.8 to 1.5.11
  carry the old hand roll. Auto-rig them again after 1.5.12 if hands matter.

## 8. When to STOP and report instead of improvising

- David's answer line at the top is blank, or is not B.
- The sha256 of `core/build_rig.py` or `properties.py` before editing does not match section 3.
- `edits_1512.py` refuses an edit ("edit anchor found N times"), or either `diff` in step 4 prints anything.
- The baseline (step 2) shows a failure other than `test_env_prefs` and, on a Mac without `freemocap-env`,
  `test_capture_feedback`.
- Any of the seven existing tests changes result after the build.
- `test_rest_stance` or `tree_check.py` fails on either Blender, or a number differs from section 5 by more than its
  stated margin. Do not loosen a margin or change a number to make it pass.
- A reference take is an iCloud placeholder and `brctl download` does not bring it down.
- `~/.hiho_mocap/current_setup.json` appears or changes during testing.
- `extension install-file` flags differ from step 12, the install diff (step 13) is not clean, or Blender is open and
  David is not there to quit it.
- Anything asks for a change to a file not listed in section 3.

## 9. David's live check (Blender opened from Finder; about ten minutes)

1. Edit > Preferences > Add-ons > HIHO MOCAP: "Rig rest pose" reads **A-pose**, with nothing switched by hand. Hover
   it: the tooltip talks about soft elbows and knees.
2. Load Take on `2026-11-25_15-19-23`, press Space: the motion plays as before.
3. With the rig selected, switch the armature to **Rest Position** (Object Data properties, Skeleton). The rig
   stands in the stance he approved, feet on the floor. Switch back to **Pose Position**.
4. Open `~/Desktop/HIHO_ALL/HIHO_RIG_REST_COMPARE_2026-11-27.blend` and Spawn a rig next to Auto-Rig Pro's: same stance.
5. Design check 4: on the chibi, markers > auto-rig > bind > load take > Send to Character > bake > Save Out. Look at
   the hands: they sit the way the character was modeled.
6. Design check 5: open the saved FBX in a fresh Blender: its rest pose is the stance.
7. Switch the preference to T-pose, Spawn Rig once: the old T-pose. Switch back to A-pose.
8. The same on the other Mac after it has the build.

Anything that reads or looks wrong, in his own words: a follow-up, not part of this build.
