# Lock Feet, the ankle keeps its best-fit height: WORK ORDER (2026-11-27)

Written by Fable 5.2 (planner) on the iMac, 2026-11-27 14:25 PST, from a full read of `core/foot_locking.py` and
`operators/lock_feet.py` as they are in the 1.5.12 tree. Executor: Opus 5.5, on either Mac.
Design being built: `ANKLE_BEST_FIT_DESIGN_2026-11-27.md`. Where the two disagree, stop and ask the planner.
**No git on either Mac in this work order.** On the iMac, no git command of any kind in `SOFTWARE` (its `.git` is
broken). The commit is a separate step on the laptop, on David's word.
One logical change: `_solve_ankle_z` keeps the highest real answer of its cubic. No add-on file was changed by the
planner; every edit below was applied to a throwaway copy of the 1.5.12 zip and tested there (section 5).

---

## NEEDS DAVID'S CALL (do not start until both lines are filled in)

**David's go to build:** "Ankle fix now, alone (Recommended)" (his pick on the question card, 2026-11-27 21:36 PST, iMac main session; the card read: "Small, one file; built now as 1.5.13 by an Opus session from Fable's work order. Steady Hands is next.")

**Version number for this build:** 1.5.13 (filled in by the main session: Steady Hands is built after this one and takes 1.5.14; still do step 1 of section 4 and stop if the tree is not at 1.5.12)

- **The go.** David said "Yes, plan the fix" on 2026-11-27. That was the go for this plan, not for the build. The
  design asks him two things (ship alone or with fix 2; this or Steady Hands first). Build only after he answers.
- **The number.** The tree is at 1.5.12. This build takes **the next free number at build time**. Steady Hands also
  wants the next free number after 1.5.12. Before writing a number, do step 1 of section 4. If Steady Hands has taken
  1.5.13 (in the tree, as a zip, or as a line in `STATUS.md`), this build is the number after it. If you cannot tell,
  stop and ask. Everywhere below, `<N>` is that number (for example `1.5.13`) and `<P>` is the version found in the
  tree before the edit (expected `1.5.12`).

### Things David will see (no decision needed; say so if any is wrong)

1. **Nothing in the panel changes.** Same Lock Feet and Unlock Feet buttons, same four dials, same message.
2. **The sudden drops are gone.** On TANTRUM, frames 941 to 983, the right leg and hips no longer drop and pop.
3. **The body sits a touch higher while feet are held** (on a typical frame up to three quarters of a centimetre more
   than before). Expected, explained in the design, section 5. It is not a new fault.
4. **Takes locked with the old build are not changed.** Press Lock Feet again on a loaded take to get the new result.

## 1. Goal

When Lock Feet re-places the ankle after moving the heel and toe, it keeps the height that fits the foot's length
best. Today it sometimes keeps the worst-fitting height (ankle flat on the floor), on 2 to 21 in 100 of the frames it
re-solves, and the knee, hip and body drop 5 to 8 cm with it for a frame. After this build that never happens.

## 2. Findings the build must honor

| # | Finding | How this work order handles it |
|---|---|---|
| F1 | The cubic's highest real root is always a minimum of the error (positive leading term). Measured: true on all 18,204 re-solved frames of four takes and 2,000 made-up feet. | The rule is "keep the highest real root". No second-derivative test in the code. |
| F2 | The review's stand-in (`MEDIA/LOCK_FEET_REVIEW_2026-11-27/scripts/standin_variants.py`, `solve_best`) tests the second derivative with a wrong factor (6, should be 3). | Do not copy it. Do not edit it either (it is a record). |
| F3 | On 377 frames there is no minimum above the higher of heel and toe (one point is in the air, 6 to 24 cm above the other); the cubic then has ONE real root and today's code keeps it. | The new rule keeps the same root. No clamp to the foot, no "keep the recorded height": both were measured and are worse. |
| F4 | The rule changes exactly the worst-fit frames; every other re-solved frame is identical to today. | Nothing else in `lock_feet()` is touched. |
| F5 | `current_z` is no longer used to choose. | The parameter stays (same call, same signature); it is only the guard for "no real root". |
| F6 | Most of the knee jumps that remain (116 / 41 / 7 / 38 on the four takes) come from the whole leg following the ankle's change. That is fix 2. | Out of scope. Do not smooth, fade, clamp or re-bend anything. |
| F7 | The iMac's two Blenders and the tree are at 1.5.12; the laptop's Blenders are at 1.5.11. The headless suite's baseline differs per Mac. | Version found is read, not assumed (steps 1 and 9). Suite rule = "same result as this Mac's baseline". |
| F8 | The four reference takes may not be on the laptop (iCloud). | The test skips a take that is not downloaded and says so; parts A and B need no take and fail on the old code by themselves. |

## 3. Files (1 edited code file, 2 version lines, 1 new test, 1 edited script, docs)

All paths relative to `SOFTWARE/HIHO_MOCAP/` unless they start with `MEDIA/`.
`A` = `SOFTWARE/MEDIA/LOCK_FEET_REVIEW_2026-11-27/ankle_fix`.

**How to make the code edit: use the tested edit script, then compare with the expected file.** `A/edits_ankle.py`
holds every edit below as (old text, new text) and refuses to run if an old text is not found exactly once. The
result must be byte-identical to `A/expected_after_edit/foot_locking.py.txt`. The texts are also written out here so
the change can be read and, if the script cannot be used, made by hand.

Checksums (sha256) the planner recorded on 2026-11-27:
- `core/foot_locking.py` BEFORE the edit: `6e9f8dbc52a21a70d8e938ac850fa31dc0f7da22cf516e2cd5996e18fdf741b0` (222 lines)
- `A/expected_after_edit/foot_locking.py.txt` (= AFTER): `b34ad9156f8476e1a4c837a7bba9625ae489994ad37386c20c2ef284c3378848` (234 lines)
- `A/edits_ankle.py`: `93f51ff9824ff7e83ce54c76b9bb6053c0b62994520356f14592641e75090dc6`
- `A/test_lock_feet_ankle.py`: `b90dbd1a9879482ff15eb8ced85fd184066a3b5b5787248e6e131e47c3262116`

### 3.1 EDIT `core/foot_locking.py` (three edits, all inside the header comment and `_solve_ankle_z`)

**E1, the file's header comment.** Old:

```
lock_xy switch dropped, missing markers skipped, set-based upper body,
exact cubic ankle solve where upstream's gradient descent under-steps):
FOOT_LOCKING_DESIGN_2026-08-11.md.
```

New:

```
lock_xy switch dropped, missing markers skipped, set-based upper body,
exact cubic ankle solve where upstream's gradient descent under-steps):
FOOT_LOCKING_DESIGN_2026-08-11.md. The ankle solve keeps the best-fit
answer only: ANKLE_BEST_FIT_DESIGN_2026-11-27.md.
```

**E2, the end of `_solve_ankle_z`'s docstring.** Old:

```
    has f'(z)/4 cubic in z, so we solve it exactly and keep the physical
    root (above the foot) nearest the ankle's current height.
    """
```

New:

```
    has f'(z)/4 cubic in z with a positive leading term, so its HIGHEST
    real root is always a minimum of f (f' crosses from negative to
    positive there): the best fit with the ankle above the foot. We solve
    the cubic exactly and keep that root.

    Until 2026-11-27 this kept "the root at or above the foot nearest the
    ankle's current height" without checking it was a minimum. With heel
    and toe level on the floor, z = floor is a root too, and a local
    MAXIMUM (the worst fit, ankle flat on the floor); it was kept on 2 to
    21 in 100 re-solved frames of real takes, a 5 to 8 cm one-frame drop of
    the leg and body (ANKLE_BEST_FIT_DESIGN_2026-11-27.md).

    current_z is only a guard for "no real root", which a real cubic
    cannot produce.
    """
```

**E3, the choice of root (the only change in behaviour).** Old:

```
    real = roots[np.abs(roots.imag) < 1e-9].real
    cand = real[real >= max(zt, zh)]
    if cand.size == 0:
        cand = real if real.size else np.array([current_z])
    return float(cand[np.argmin(np.abs(cand - current_z))])
```

New:

```
    real = roots[np.abs(roots.imag) < 1e-9].real
    if real.size == 0:
        return float(current_z)
    return float(real.max())
```

Nothing else in the function changes: the same six inputs, the same four coefficients handed to `np.roots`, the same
`1e-9` test for a real root. Nothing outside the function changes.

### 3.2 Version (two lines)

- `blender_manifest.toml` line 4: `version = "<P>"` -> `version = "<N>"`.
- `__init__.py` line 14: `"version": (1, 5, 12),` -> the tuple for `<N>` (for 1.5.13: `"version": (1, 5, 13),`).

### 3.3 NEW test `MOCAP_CALIBRATION_FILES/test_lock_feet_ankle.py`

Copy `A/test_lock_feet_ankle.py` there unchanged. What it checks:

- **A. The solver alone** (no take): a flat foot whose true ankle height is 9 cm gives 9 cm from 21 different starting
  heights; on 2,000 made-up feet (seeded) every answer is a number, is a best fit, does not depend on the starting
  height, and has no better fit above it.
- **B. The real Lock Feet and Unlock Feet buttons on a synthetic take** (180 frames, the left ankle dipped 6 cm for
  four frames): plants are found; 0 worst-fit ankle frames; no NaN; frame numbers untouched; heights only; a second
  press gives the same result; Unlock Feet gives the take back exactly.
- **C. The same on four reference takes**, each only if it is on the Mac and downloaded: 0 worst-fit frames, 0 body
  jumps over 2 cm, and the knee jumps at or under the limit in section 5.

`HIHO_ANKLE_REPORT_ONLY=1` makes it print every number and never fail (use it for the baseline in step 2).

### 3.4 EDIT `diagnostics/run_headless_suite.sh`

- Add `test_lock_feet_ankle` to the end of the `for t in ...` list (after `test_rest_stance`).
- Header comment, line 2: "the eight headless tests" -> "the nine headless tests".

### 3.5 Docs, AFTER the tests pass (run `date` for every time you write)

- `FOOT_LOCKING_DESIGN_2026-08-11.md`: the addendum under deviation g. Use `A/edits_ankle.py` `DESIGN_EDITS` (step 10).
  It adds one paragraph after the line `   under-step.` and changes nothing else. The text:

  ```
     **Addendum 2026-11-27 (ANKLE_BEST_FIT_DESIGN_2026-11-27.md):** "the physical
     root nearest the current ankle height" could be the WORST fit. With heel and
     toe level on the floor the cubic has a root at floor height that is a local
     maximum of the objective, and it was kept whenever the recorded ankle was
     nearer to the floor than to the true answer (2 to 21 in 100 re-solved frames
     on the four November takes; ankle 5 to 8 cm off, leg and body dropped with
     it for a frame). The solve now keeps the HIGHEST real root, which for this
     cubic is always a minimum, and no longer looks at the current height. Still
     exact, still deterministic; the upstream note above is unchanged (their GD
     never had this problem, it had the under-step).
  ```
- `ANKLE_BEST_FIT_DESIGN_2026-11-27.md`: one status line under the title ("BUILT `<N>`, see the work order"). Do not
  edit its sections.
- `LOCK_FEET_REVIEW_2026-11-27.md`: one status line under the title ("Rank 1 built in `<N>`:
  `ANKLE_BEST_FIT_DESIGN_2026-11-27.md`"). Do not edit its sections.
- `STATUS.md`: new top bullet (`<N>` built, which Mac, the test numbers, installed or not and into which Blenders,
  David's live look owed, not committed).
- `BUGS_AND_BACKLOG.md`: one dated entry: "Lock Feet's ankle re-solve kept the worst-fit height on 2 to 21 in 100
  re-solved frames (1.4.44 to 1.5.12); fixed in `<N>`. Still open, logged in `LOCK_FEET_REVIEW_2026-11-27.md`: the
  whole leg and body follow the ankle's change (fix 2), no sideways hold, the undo store shared with Steady Hands."
- The day's handoff at `DR_BAYUS/` root: append a dated block to `SESSION_HANDOFF_2026-11-27_LOCK_FEET.md` (or the
  build day's own handoff if it is another day).

## 4. Commands, in order

`B52="/Applications/Blender.app/Contents/MacOS/Blender"` (5.2.0 LTS), `B53="/Applications/Blender 5.3.app/Contents/MacOS/Blender"`
(5.3.0), both verified on the iMac 11-27 (on the laptop the 5.3 app may be named differently: `ls /Applications | grep -i blender`).
`SW=/Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE`, `A=$SW/MEDIA/LOCK_FEET_REVIEW_2026-11-27/ankle_fix`.
Use absolute paths. Put scratch files in the session scratchpad, not in `SOFTWARE`.

1. **Where am I, and which number.** `scutil --get LocalHostName` (write the answer in the handoff). The two lines at
   the top of this work order are filled in. Then:
   `grep '^version' $SW/HIHO_MOCAP/blender_manifest.toml` (expected `1.5.12` = `<P>`),
   `ls $SW/hiho_mocap-1.5.1*.zip`, `head -3 $SW/HIHO_MOCAP/STATUS.md | cut -c1-300`,
   `ls $SW/HIHO_MOCAP/core/ | grep -i steady`.
   If the tree is not at 1.5.12, or a zip or a STATUS line already uses `<N>`, or a `core/steady_hands.py` exists and
   the top lines do not say which number it has: **stop and report.**
   `shasum -a 256 $SW/HIHO_MOCAP/core/foot_locking.py $A/edits_ankle.py $A/test_lock_feet_ankle.py $A/expected_after_edit/foot_locking.py.txt`
   matches section 3.
2. **Baseline, before any edit.**
   - `python3 $A/unit_check.py` prints `FAIL ... 9.000 cm` and exits 1 (the bug, seen in ten seconds).
   - The suite on both Blenders with the previous zip:
     `$SW/HIHO_MOCAP/diagnostics/run_headless_suite.sh "$B52" $SW/hiho_mocap-<P>.zip base52` and the same with `"$B53"`
     and `base53`. Write down which tests pass and fail. Expected on the iMac for 1.5.12, both Blenders (from the
     11-27 build report; the planner did not re-run the suite): 6 pass, 2 fail (`test_env_prefs`, stale since 10-24,
     and `test_capture_feedback`, no `freemocap-env` on the iMac). On the laptop `test_capture_feedback` should pass.
     Any other failure = stop.
   - The new test against the OLD build, numbers only. The suite printed `work: <folder>`; its `cfg` subfolder is an
     isolated install of `<P>`. Copy the test next to its helper in the scratchpad:
     `mkdir -p <scratch>/t && cp $SW/HIHO_MOCAP/MOCAP_CALIBRATION_FILES/synthetic_take.py $A/test_lock_feet_ankle.py <scratch>/t/`
     then
     `HIHO_SETUP_MEMORY_FILE=<scratch>/current_setup.json HIHO_ANKLE_REPORT_ONLY=1 BLENDER_USER_RESOURCES=<work>/cfg "$B52" --background --python-exit-code 1 --python <scratch>/t/test_lock_feet_ankle.py 2>&1 | grep -E "^(PASS|FAIL|INFO|SKIP|ALL|REPORT)"`
     Expected: `FAIL  A1 ...  9.000 cm`, FAIL lines for the worst-fit counts, and the "today" numbers of section 5 for
     every take that is on the Mac. If A1 PASSES on the old build, stop: you are not testing the old build.
3. **The code edit (3.1)** with the tested script:
   ```
   python3 - <<'EOF'
   import sys
   sys.path.insert(0, "/Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE/MEDIA/LOCK_FEET_REVIEW_2026-11-27/ankle_fix")
   import edits_ankle as E
   path = "/Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE/HIHO_MOCAP/core/foot_locking.py"
   text = open(path).read()
   open(path, "w").write(E.apply(text, E.FOOT_LOCKING_EDITS))
   print("edited", path)
   EOF
   ```
   Then this must print nothing:
   `diff $SW/HIHO_MOCAP/core/foot_locking.py $A/expected_after_edit/foot_locking.py.txt`
4. The version lines (3.2), the test file (3.3: `cp $A/test_lock_feet_ankle.py $SW/HIHO_MOCAP/MOCAP_CALIBRATION_FILES/`),
   the suite script (3.4).
5. `python3 -m py_compile` on `core/foot_locking.py`, `__init__.py`, `MOCAP_CALIBRATION_FILES/test_lock_feet_ankle.py`.
   `python3 $A/unit_check.py` now prints `PASS ... 0.000 cm` and exits 0.
6. Before the take checks, see which reference takes are really on this Mac:
   `find ~/Desktop/HIHO_ALL/HIHO_CAPTURES/2026-11-16_16-01-48/output_data ~/Desktop/HIHO_ALL/HIHO_CAPTURES/2026-11-18_15-46-32/output_data ~/Desktop/HIHO_ALL/HIHO_CAPTURES/2026-11-18_16-02-38/output_data ~/Desktop/HIHO_ALL/HIHO_CAPTURES/2026-11-25_15-19-23/output_data -name "mediapipe*" -flags +dataless`
   Nothing printed and the folders exist = all four are local (true on the iMac on 11-27). If it prints files,
   `brctl download <each file>` first. A take that is not on the Mac at all is skipped by the test; say which in the
   report. At least on ONE Mac all four must have been run before David is told it is verified (the planner's run on
   the iMac counts for the numbers in section 5, not for your build).
7. **Build:** `cd $SW/HIHO_MOCAP && python3 build_zip.py`. Output `$SW/hiho_mocap-<N>.zip`. The printed list contains
   `core/foot_locking.py` and no docs, no `MOCAP_CALIBRATION_FILES/`, `vendor/`, `wheels/`, `mediapipe_models/`.
   `unzip -p $SW/hiho_mocap-<N>.zip core/foot_locking.py | shasum -a 256` gives the AFTER checksum of section 3.
   Then the suite on both Blenders:
   `diagnostics/run_headless_suite.sh "$B52" $SW/hiho_mocap-<N>.zip 52` and `"$B53" ... 53`.
   Expected: the eight old tests give exactly the baseline result of step 2, and `test_lock_feet_ankle` passes.
   Read its log (`<work>/logs/test_lock_feet_ankle.log`): the last line is `ALL LOCK FEET ANKLE TESTS PASSED`, there
   are 63 `PASS` lines when all four takes are local (15 without any take, 12 more per take), and the `INFO` lines
   match the "with the fix" numbers of section 5.
8. `ls -la ~/.hiho_mocap/ 2>/dev/null`: nothing in it changed during testing. If `current_setup.json` appeared or
   changed, stop and report.
9. Report the numbers of step 7 before installing. **Install only on David's go** for this Mac. Then:
   `pgrep -x Blender` must print nothing; if Blender is open, ask David to quit it, never kill it (on 11-27 his
   Blender 5.3 was open on the iMac with the 1.5.12 preview scene). Read the installed version first:
   `grep '^version' ~/Library/Application\ Support/Blender/5.2/extensions/user_default/hiho_mocap/blender_manifest.toml`
   (and `5.3`). On the iMac it was 1.5.12 on both on 11-27; on the laptop 1.5.11, so an install there also brings
   1.5.12 (the new rest stance): say so to David before installing on the laptop. Confirm the flags with
   `"$B53" --command extension install-file --help | tail -25`, then:
   `"$B53" --command extension install-file -r user_default --enable $SW/hiho_mocap-<N>.zip`
   `"$B52" --command extension install-file -r user_default --enable $SW/hiho_mocap-<N>.zip`
   Verify installed == zip == tree for both Blenders: unzip the zip to the scratchpad and
   `diff -r -x __pycache__ -x .DS_Store` against `~/Library/Application Support/Blender/5.3/extensions/user_default/hiho_mocap`
   and `.../5.2/...`; both manifests read `<N>`.
10. Docs (3.5). For the 08-11 design addendum:
    ```
    python3 - <<'EOF'
    import sys
    sys.path.insert(0, "/Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE/MEDIA/LOCK_FEET_REVIEW_2026-11-27/ankle_fix")
    import edits_ankle as E
    path = "/Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE/HIHO_MOCAP/FOOT_LOCKING_DESIGN_2026-08-11.md"
    text = open(path).read()
    open(path, "w").write(E.apply(text, E.DESIGN_EDITS))
    print("edited", path)
    EOF
    ```
    Then report. **No `git` command.** The commit happens on the laptop, on David's word, path-limited to
    `HIHO_MOCAP/` plus `MEDIA/LOCK_FEET_REVIEW_2026-11-27/`.

Rollback, if David asks: the same two install commands with the zip of the version step 9 found on that Mac
(`hiho_mocap-1.5.12.zip` on the iMac, `hiho_mocap-1.5.11.zip` on the laptop). Nothing else to undo: no setting, no
saved file and no take is changed by this build.

## 5. Checks that must pass

Every number below was measured by the planner on 2026-11-27 on the iMac, through the real Spawn Rig, Lock Feet and
Unlock Feet buttons, with the 1.5.12 zip in an isolated config ("today") and the same zip with `core/foot_locking.py`
replaced by the expected file ("with the fix"), on Blender 5.2.0 LTS and 5.3.0 (identical on both).

| Check | Today (1.5.12) | With the fix (must hold) | Where |
|---|---|---|---|
| Solver, flat foot with true ankle height 9 cm | misses by 9.000 cm from low starting heights | 9 cm from every starting height (within a billionth of a metre) | `unit_check.py`; test part A1 |
| Solver, 2,000 made-up feet | 196 worst fits; 258 answers depend on the start | 0 worst fits; 0 depend on the start; 0 have a better fit above | test part A2 |
| Synthetic take, worst-fit ankle frames | 358 of 360 | **0** of 360 | test part B |
| 11-16 crouch (`2026-11-16_16-01-48`): worst-fit frames / knee jumps / body jumps over 2 cm | 890 of 5,931 / 237 / 119 | **0** / 116 (limit 125) / **0** | test part C |
| 11-18 the TA (`2026-11-18_15-46-32`) | 103 of 5,900 / 71 / 31 | **0** / 41 (limit 50) / **0** | test part C |
| 11-18 treadmill (`2026-11-18_16-02-38`, as Load Take loads it) | 260 of 3,853 / 17 / 10 | **0** / 7 (limit 12) / **0** | test part C |
| 11-25 TANTRUM (`2026-11-25_15-19-23`) | 611 of 5,254 / 135 / 80 | **0** / 38 (limit 45) / **0** | test part C |
| Unlock Feet gives the take back exactly (all 81 points, values and frame numbers) | yes | yes | parts B, C |
| A second press of Lock Feet gives the same result as the first | yes | yes | parts B, C |
| Frame numbers untouched; heights only (no point moves sideways); no NaN | yes | yes | parts B, C |
| Suite | | the eight existing tests give the same result as this Mac's baseline | steps 2, 7 |
| Built file | | `core/foot_locking.py` in the zip has the AFTER checksum | step 7 |
| Install (only after David's go) | | installed == zip == tree, both Blenders, manifests `<N>` | step 9 |

"Knee jumps" = frames where Lock Feet moved a knee more than 1 cm from one frame to the next, both legs. The limits
sit a little above the measured numbers so a different numpy build cannot fail the test on one frame, and well under
today's numbers. A knee count OVER its limit is a failure, not a reason to raise the limit.

Not checked by the planner and not claimed: the foot-angle numbers of the review (foot turned 3 to 21 degrees on flat
plants today, 2 to 4 with the fix); how it looks to David's eye (section 9).

## 6. What NOT to touch

- Anything in `core/foot_locking.py` outside the header comment's one sentence and `_solve_ankle_z`: `lock_feet()`,
  `_runs_below`, `_ease_values`, `FOOT_MARKERS`, `_LOWER_BODY`, the call to `_solve_ankle_z`, how the change is added
  to knee, hip and upper body.
- `_solve_ankle_z`'s name, its six inputs, its four `np.roots` coefficients, the `1e-9` real-root test.
- `operators/lock_feet.py` (the operator, the four dials and their defaults, the report line, Unlock Feet, the undo
  store `STATE["lock_feet_stash"]`). The store's clash with Steady Hands (review 4.9) is a separate design.
- "Knees absorb" and "Steady the body" defaults (measured in the design, section 5: not changed).
- No smoothing, fading, clamping to the foot, floor on the ankle height, or knee re-bend. Those are fix 2 and later.
- Load Take, Spawn Rig, Bake, the panel, `properties.py`, the rest stance.
- Any Steady Hands file (`STEADY_HANDS_*`, `HAND_NOISE_*`, `core/steady_hands.py` if it exists). Do not read them for
  this build either.
- `MEDIA/LOCK_FEET_REVIEW_2026-11-27/scripts/` and `results/` (the review's record, including the wrong factor in
  `solve_best`), and the planner's files in `ankle_fix/`.
- `test_env_prefs` (stale, do not "fix" it here). Old zips in `SOFTWARE/` (do not move or tidy). Never delete a file.
- David's saved .blend files and takes. Nothing in `~/Desktop/HIHO_ALL/` is written by this build or its tests.
- David's open Blender. Use background Blenders only, each with its own `BLENDER_USER_RESOURCES`.
- No git, no GitHub, on either Mac.

## 7. Logged, not built (add to BUGS_AND_BACKLOG only if David asks)

- The leg and body are handed "new ankle height minus recorded ankle height", so a jittery recorded ankle shakes the
  whole leg and body (95 of the 116 knee jumps left on the crouch take, 28 of 38 on TANTRUM). Fix 2 of the review.
- The best-fit ankle is honestly within 3 cm of the foot on about 4 to 12 in 100 re-solved frames (the foot's points
  are recorded further apart than the foot is long there). Same as today.
- The body rides higher and more steadily with the fix (design, section 5). Fix 2.
- The synthetic take in the test shows the first item on purpose: its dipped ankle lifts the body 3 cm for four
  frames with the fix too. The test does not count body jumps on that take.

## 8. When to STOP and report instead of improvising

- Either line at the top (David's go, the version number) is blank.
- Step 1 finds a tree that is not at 1.5.12, a number already in use, or Steady Hands code whose number is unclear.
- A checksum in step 1 does not match section 3 (the file changed since the plan: the planner re-issues the edits).
- `edits_ankle.py` refuses an edit ("edit anchor found N times"), or the `diff` in step 3 prints anything.
- The baseline (step 2) shows a failure other than `test_env_prefs` and, on a Mac without `freemocap-env`,
  `test_capture_feedback`; or part A1 of the new test passes on the old build.
- Any of the eight existing tests changes result after the build.
- `test_lock_feet_ankle` fails on either Blender, or an `INFO` number differs from section 5 (a worst-fit count that
  is not 0, a body-jump count that is not 0, a knee count over its limit). Do not loosen a limit or change a number to
  make it pass.
- A reference take is an iCloud placeholder and `brctl download` does not bring it down (report which; the others
  still run).
- `~/.hiho_mocap/current_setup.json` appears or changes during testing.
- `extension install-file` flags differ from step 9, the install diff is not clean, or Blender is open and David is
  not there to quit it.
- Anything asks for a change to a file not listed in section 3.
- A usage or spend limit: stop and say so. Do not hand the work to another model.

## 9. David's live look (Blender opened from Finder; about five minutes; only after an install on his go)

1. Load the TANTRUM take (`2026-11-25_15-19-23`). Tick "Lock Feet (cleanup)" and press Lock Feet.
2. Go to frames 941 to 983 and step through with the arrow keys, watching the right leg and the hips. Before this
   build they dropped about 5 cm at frame 982 and popped back at 983. Now they should not.
3. Press Unlock Feet, step through the same frames, press Lock Feet again: this is the before and after of Lock Feet
   as a whole, with the pops gone.
4. Anything that looks worse than before, anywhere in the take: say the frame number. The body sitting slightly
   higher while a foot is held is expected (design, section 5).
