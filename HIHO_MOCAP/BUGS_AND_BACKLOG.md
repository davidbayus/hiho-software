# PPParty Addon — Bugs & Backlog

**Last updated:** 2026-05-12
**Source:** Real BASEMENT mocap sessions on May 9 and May 12, 2026.

This is the consolidated friction list from actually running the multi-cam pipeline end-to-end. Nothing here is theoretical — every item was hit in practice. The addon work checks itself against this list; each operator we ship gets to cross items off.

## Headline

**Every bug from May 12 was at the FreeMoCap GUI / orchestration layer.** The underlying pieces — Blender, Anipose, MediaPipe, the custom recorder, the calibration math — all worked fine when invoked directly. The 13-second CLI export vs 15-minute GUI hang is the proof. This list IS the case for the PPParty addon: the addon doesn't have to reinvent the engine, it has to replace the brittle layer above it.

---

## The 8 bugs from May 9 install (already worked around)

These are the obstacle course the May 9 install ran through. Working around them is now in our muscle memory; the addon's job is to make sure no student ever sees them.

1. **SABRENT hub physical power button** — must be pressed; cameras don't enumerate otherwise.
   *Stays external (physical).* → Setup guide.
2. **macOS UVC bandwidth ceiling** — 4× C922 on one hub fails. Working split: 2 cams on hub + 2 cams on Anker USB-C-to-A adapters into separate Mac USB-C ports.
   *Stays external (physical).* → Setup guide.
3. **opencv-python / opencv-contrib-python pip conflict** — FreeMoCap's auto-fix doesn't actually run pip. Manual: `pip uninstall opencv-python opencv-contrib-python; pip install opencv-contrib-python==4.8.1.78`.
   *Stays external (one-time env setup).* → Setup guide.
4. **FreeMoCap Issue #650** — built-in multi-cam recorder accumulates frames in RAM, save thread fails silently.
   *Already worked around.* → Custom `record_calibration.py` writes direct-to-disk. Absorb into addon as internal module.
5. **Frame-count parity required** — FreeMoCap rejects videos that differ by even 1 frame across cameras.
   *Already handled.* → Recorder is frame-count-bounded by design.
6. **Calibration radio buttons hidden** — until the synchronized-videos status check passes.
   *Eliminated by integration.* → Addon doesn't have hidden-because-not-ready UI states.
7. **Anipose hardcoded `len(o) >= 7`** at `freemocap_anipose.py:2089` — broken for 5×3 board (only 8 corners). Patched to `>= 6` on this laptop.
   *Active patch on this laptop.* → File upstream PR. Save patch snippet to `MOCAP_CALIBRATION_FILES/` so env is re-buildable.
8. **"Auto Open in Blender" checkbox** — does NOT trigger the .blend save. (See May 12 #10 — this escalated.)
   *Eliminated by integration.* → Addon doesn't subprocess Blender; it IS Blender.

---

## New bugs from May 12

9. **FreeMoCap doesn't save reprojection error to disk.** The calibration math computes the accuracy metric internally but no log line, no TOML field, no JSON output. The number disappears with the terminal. We had to write a post-hoc PnP-based scorer to recover it.
   *Severity: Medium.* → Addon displays accuracy badge right after calibration (excellent / good / workable / recalibrate). Prototype already at `MOCAP_CALIBRATION_FILES/check_calibration_accuracy.py`.

10. **Bug #8 escalated on macOS 26.4.1: "hang" → "SIGABRT crash."** What used to silently hang now actively crashes Python with EXC_CRASH. Thread name in crash report: `ProcessMotionCaptureDataThreadWorker`. All mocap data was already on disk; only the final Blender export step crashed.
    *Severity: **High** (data is recoverable, but pipeline appears to fail).* → Eliminated by integration.

11. **`Record_Calibration.command` is named for calibration but does body capture too.** Same script, different intent. Misleading for students.
    *Severity: Low.* → Rename to `record_take` with explicit Calibration / Body Capture toggle in the addon.

12. **FreeMoCap's "Choose Blender Executable" picker doesn't propagate the selection.** Selected `/Applications/Blender.app/Contents/MacOS/Blender` correctly via the file picker. Clicked Open. FreeMoCap's stored path stayed at the literal placeholder string `"BLENDER EXECUTABLE NOT FOUND"`. Subsequent exports failed.
    *Severity: **High** (the documented recovery path doesn't actually work).* → Eliminated by integration. Addon runs inside Blender; no path-picking needed.

13. **FreeMoCap's QProcess invocation of Blender hangs at 0% CPU for 15+ minutes.** The exact same `Blender --background --python run_simple.py -- [args]` command runs to completion in 13 seconds when invoked from a terminal. Bug is somewhere in how FreeMoCap's worker thread wires stdio / environment to the subprocess.
    *Severity: **Critical** (this is the load-bearing bug — without a workaround, you cannot get a .blend out of FreeMoCap on macOS 26).* → Eliminated by integration. Addon doesn't subprocess Blender at all.

14. **"Synchronize videos" checkbox in Import Videos dialog defaults to wrong value.** Checking it (the responsible-looking option) breaks the frame-locked custom-recorder workflow. Leaving unchecked is correct but non-obvious.
    *Severity: Medium.* → Eliminated by integration. Addon defaults are correct; checkbox doesn't exist.

15. **Tab navigation: Process Data → Export Data.** The natural workflow expectation is "I clicked Process, give me my .blend" but the user has to switch tabs to find the export button.
    *Severity: Low (compounds with #14 and #8 into general UI loss).* → Eliminated by integration. Addon is one N-panel.

16. **Exported .blend lives buried at `~/freemocap_data/recording_sessions/[session]/[session].blend`.** Non-obvious location, deeply nested, hard to find for non-experts.
    *Severity: Low.* → Addon writes (or auto-copies) to `MOCAP_TAKES/` automatically.

17. **The exported .blend includes ~80 tracker empties + bone-mesh cones + 4 video planes.** "FreeMoCap raw" structure. Students open it and see chaos instead of a clean rig.
    *Severity: Medium (this is the bottleneck for the library concept per May 10 handoff).* → "Tidy" operator hides these into a "FreeMoCap Raw Data" collection. Preserves, doesn't delete.

18. **Mocap rig is constraint-driven by tracker empties.** Each MediaPipe landmark has its own Action; 82 Actions live on the empties, not on the armature. Students can't push to NLA or layer takes until baked.
    *Severity: Medium.* → "Bake & Flatten" operator bakes constraint-driven rig pose into a single Action on the armature. Paper-prototyped manually on 2026-05-12; pattern validated.

19. **Video file paths in the exported .blend are relative to the FreeMoCap session folder.** Move the .blend (e.g., copy to `MOCAP_TAKES/`) → videos break → magenta-wall placeholders.
    *Severity: Medium.* → Addon writes absolute paths by default. Separate "Pack for sharing" operator for when student wants to take their work to another machine.

20. **Two similarly-named video folders confuse the "Find Missing Files" workflow.** `synchronized_videos/` holds raw `Camera_X.mp4`; `annotated_videos/` holds `Camera_X_mediapipe.mp4`. The .blend references the annotated ones. Naive "Find Missing Files" pointed at synchronized_videos doesn't help.
    *Severity: Low.* → Eliminated by integration. Addon manages references.

21. **macOS file picker doesn't dive into .app bundles by default.** Students need to know `⌘+Shift+G` to navigate to a path inside an .app, or that double-clicking an .app in a picker sometimes enters the bundle.
    *Severity: Low.* → Eliminated alongside #12.

22. **Third-party `Step_Motion.py` addon has buggy `unregister()`.** Throws `ValueError: list.remove(x): x not in list` on Blender shutdown. Harmless — fires after .blend is saved — but adds noise to the log and might confuse a student.
    *Severity: Cosmetic.* → Not our bug. Document in setup guide: either uninstall this addon, or note that the shutdown noise is benign.

---

## Eliminated by integration (the case for the addon, in one section)

These bugs simply don't exist when PPParty IS the front-end and runs inside Blender:

- Bug #6 (radio button visibility)
- Bug #8 (Auto-Open foot-gun)
- Bug #10 (SIGABRT crash on auto-open)
- Bug #12 (Blender executable picker doesn't propagate)
- Bug #13 (subprocess hangs at 0% CPU)
- Bug #14 (Synchronize checkbox default)
- Bug #15 (tab navigation)
- Bug #20 (which video folder to point at)
- Bug #21 (.app bundle file picker)

**Nine bugs deleted by architecture choice.** This is what "the addon IS the front-end" buys us.

---

## Needs an explicit operator

These need code in the addon:

- **Tidy operator** — handles Bug #17. Moves tracker empties, bone-mesh cones, video planes into a "FreeMoCap Raw Data" collection. Preserves everything.
- **Bake & Flatten operator** — handles Bug #18. Bakes constraint-driven rig pose into a single Action on the armature.
- **Retarget operator** (parametric rig system) — separate design doc; not on today's bug list but cross-references the May 10 handoff.
- **Save to Library operator** — handles Bug #16. Auto-copies the baked .blend to `MOCAP_TAKES/` (and eventually to `HIHO_MOCAP/`) with sensible default naming.
- **Pack for Sharing operator** — handles Bug #19. Packs video textures into the .blend for portability.
- **Calibration Accuracy badge** — handles Bug #9. Wraps `check_calibration_accuracy.py`. Shows green/yellow/red verdict + the pixel number right after calibration.
- **Capture operator** — replaces `Record_Calibration.command`. Toggles Calibration / Body Capture mode. Renames the script per Bug #11.

---

## Needs setup-guide documentation

These stay external concerns — physical/environmental — but a "first-time user" doc should cover them so no one re-runs the obstacle course:

- Bug #1 (hub power button)
- Bug #2 (USB topology — 2 on hub + 2 on adapters)
- Bug #3 (opencv pip conflict — one-time fix)
- Bug #7 (anipose patch — apply once after conda env creation; save snippet to `MOCAP_CALIBRATION_FILES/anipose_patch_line2089.txt`)
- Bug #22 (Step_Motion addon noise — uninstall or ignore)

Recording technique (lazy-Susan, face-up board, central overlap zone) also lives here.

---

## Pedagogy wins to preserve

Things the addon design should bake in, not strip out:

- **"Open your take and see your puppet skeleton move"** — annotated videos in the .blend show the MediaPipe skeleton overlay drawn on the original footage. Students see their captured performance with the rig overlaid. Keep this as a feature, not noise.
- **The accuracy badge after calibration** — a green / yellow / red verdict turns a hidden technical metric into a teachable concept. "0.33 px is excellent" is a number a student can be proud of.
- **Batch capture, batch process rhythm** — capture multiple takes in a row, process them while away from the rig. Teach this loop explicitly so students don't stall the human on the AI.
- **Movement-description naming** (David's design call) — clip names should describe what's in them (`walk_cycle.blend`, `wave_hello.blend`), not session-day numbers. Lets clips travel across projects and be searchable.
- **Local library is contribution, not consumption** — students aren't downloading clips, they're adding to the shared library. Citizenship moment.

---

## Post-v1.0 deferred cleanup

24. **"Open Camera Views" layout is asymmetric (1-left + 3-stacked-right) instead of clean 2x2.** Stage 3 Step 2 shipped 2026-05-23 with this known cosmetic flaw. Root cause: `bpy.ops.screen.area_split(factor=0.5)` on a brand-new window doesn't actually produce 50/50 splits, so the "split the biggest VIEW_3D" heuristic keeps picking right-side cells. All 4 cameras display live; only the visual symmetry is off. **v1.1 fix candidates:** (a) bundle a pre-built `.blend` with the 2x2 layout, append it instead of programmatic splits; (b) iterate splits with measured corrections; (c) switch to 4 separate windows per camera. Decide after observing v1.0 club usage.

23. **Rationalize the take/processing/output folder structure.** David flagged 2026-05-23 (during Stage 3 design sign-off): the current spread is genuinely hard to track —
    - `~/Desktop/CALIBRATION_RECORDINGS/<timestamp>/` (raw .mp4s from Camera Manager)
    - `MOCAP_TAKES/` (some takes)
    - `~/freemocap_data/recording_sessions/` (FreeMoCap's session output)
    - `~/Desktop/HIHO_MOCAP/` (baked rigs)
    - `HIHO_MOCAP_LIBRARY/` (curated library)

    Each of these landed for a different reason and they don't compose. v1.0 ships with the existing layout — the test gates in `STAGE_3_DESIGN.md` lean on the working CALIBRATION_RECORDINGS path. v1.1 work: consolidate to a single configurable HIHO MOCAP project folder with subfolders per take, where everything for one capture (raw videos, calibration TOML used, processed .npy, baked .blend) lives in one place.

    *Severity: Medium.* Not a bug, but compounding friction. Pre-v1.1 design pass needed.

---

## Source-of-truth pointers

- **Live recorder + launchers + accuracy scorer:** `SOFTWARE/PPPARTY/MOCAP_CALIBRATION_FILES/`
- **MOCAP_TAKES (raw exports, light, iCloud-synced):** `SOFTWARE/PPPARTY/MOCAP_TAKES/`
- **HIHO_MOCAP (baked, ready-to-use rigs):** `~/Desktop/HIHO_MOCAP/`
- **Raw FreeMoCap session folders (heavy, laptop-only):** `~/freemocap_data/recording_sessions/`
- **PPParty architecture doc:** `SOFTWARE/PPPARTY/ARCHITECTURE.md`
- **Memory: BASEMENT install state:** `project_basement_multicam_install`
- **Memory: PPParty V3 canonical state:** `project_ppparty_current_state`
- **Memory: deliverable framing:** `project_ppparty_deliverable_is_baked_animation`

---

## 2026-07-22 — Live-use paper cuts (the "artist intuition" list)

Found during the verification day at BASEMENT. All display/UX — none touched data
integrity. David's closing directive names the theme for the next design cycle:
**"it works — now streamline the design for artist intuition."** Design doc first
(ARTIST_INTUITION), then one build per fix. The common disease: **the panel makes
the artist read truncated file paths to know what's loaded.**

1. **Path fields hide identity.** The Calib field shows `…a_calibration.toml` —
   which day's? The lost-in-pickers episode came from this. Fields should show
   take names/dates ("Jul 22, 2:34 pm"), never squeezed paths.
2. **Pickers open wherever they last wandered.** Each should open in its home:
   Take → HIHO_CAPTURES, Calib → HIHO_CALIBRATIONS, Face take → HIHO_FACE_TAKES.
   Related: TWO calibration cabinets exist (Desktop `HIHO_CALIBRATIONS/` and
   FreeMoCap's own `~/freemocap_data/calibrations/`) — surface only ours.
3. **Load Face Take rejects a picked folder.** Students will pick the take
   folder every time; the operator should find the `_cal.csv` inside it.
4. **Map the Volume uses the panel Calib, not the take's own calibration.**
   Wrong-ruler episode: same take read ~0.50 m under a mismatched TOML, ~0.75 m
   under its own (each calibration defines its own origin → ring center shifts).
   Fix: auto-use the calibration the take was processed with. ALSO: the verdict
   can't distinguish "turbulence boundary" from "data ran out" — a center-hugging
   take (jitter 1.0× everywhere sampled) still headlines "~0.50 m" and reads as a
   shrunken volume. Say "clean as far as tested (~0.5 m); no data beyond."
5. **Idle status line lies.** After the camera picker closes, the Capture status
   still reads "Recording cameras 0,1,2,3,4,5." — should clear or say "Ready."
   (It fooled the AI assistant mid-session; it will fool students.)
6. **Add Camera Videos renders some planes upside down / mirrored.** Display
   only — solves are provably fine — the plane builder isn't applying per-camera
   rotation. Fix orientation so reference planes read naturally.

Also field-confirmed from the 07-18 out-of-scope list: a **mean≫median companion
note** ("a few points exploded — check blink window / volume edge") would have
explained the helmet take's tail (mean 36 / p95 173 / median 15.7) at a glance.

**Clapper thread (new, design-doc candidate):** fluorescent OFF-edge works as the
sync mark (restrike stutter = 5-dip fingerprint, matchable across all lenses; scan
script proved it on both sides — graduate `blink_scan.py` into `diagnostics/`).
Proper classroom clapper = remote-control lamp in the volume (keyfob in performer's
pocket) or thrift-store speedlight on a trigger; the automatic end-state is
per-frame timestamps (adoptable-innovations Tier 1). Protocol v2 meanwhile: blink
while standing still — blink frames are sacrificial, and the known, timestamped
blink window is the first customer for rung-2 constraint gap-fill.

## 2026-08-01 — Ring re-rig day (laptop at BASEMENT)

1. **Recorder never stops when one camera lags.** Camera 4 delivered ~5 fps
   (583 frames vs everyone else's 3600); the calibration recording blew past
   the 60 s length setting and ran until David pressed Q, then the solve
   failed on the mismatched stream. Three identical failures before diagnosis.
   Wanted: stop at the target duration no matter what, and say WHY loudly —
   "Camera 4 delivered 583 of 3600 expected frames" — instead of a generic
   "calibration failed." Same silent-failure disease as the 06-09 audit theme.
   Diagnosis recipe that worked, for reuse: per-camera file sizes in the
   attempt folder (laggard is ~¼ size, mtime later than the rest) →
   `mdls -name kMDItemDurationSeconds` per video → frame count via cv2 →
   pull a mid-frame to identify the camera and check brightness.

   **Code trace (verified, multi-agent pass 2026-08-01 evening):** the stop
   condition counts FRAMES, never the clock. `start_recording` sets
   target = duration × requested fps (`core/camera_manager.py:278`); each
   camera thread closes only at its own frame target
   (`camera_manager.py:135-141`); `is_recording` stays True while ANY camera
   is still writing (`camera_manager.py:337-349`); both wait loops in
   `external/record_take.py` (332-338 windowed, 340-341 headless) never
   compare elapsed time to `--duration`. A 5 fps camera therefore needs
   ~12 min to finish; a dead camera (`camera_manager.py:112-114` retries
   silently forever) runs the take FOREVER. The mismatch error fires at
   `record_take.py:347-352` on early stop; the mp4s stay orphaned, no
   sidecar JSON, take never registers in Blender. Also: end-of-take frame
   counts are emitted as INFO but `external_runner.py` has no INFO branch —
   Blender silently drops the one honest line. AND: the recording window
   only obeys ESC, not Q (`record_take.py:335`) — explains the "had to just
   quit out" experience.
   **Build A (recommended first, one file):** both wait loops exit at
   duration + ~2 s grace → existing stop machinery → plain-words error
   ("Camera 4 delivered 583 of 3600 expected frames, ~5 fps; stopped at
   60 s") + RECORDING_REPORT.txt in the take folder. Error channel to the
   panel already exists (`external_capture.py:69`).
   **Build B (second):** Camera Health preflight button — 3 s per-camera
   fps meter with a loud laggard badge; delivery rate is the one signal
   auto-exposure can't fake. Would have caught today's failure in 3 seconds.
   **Build C (cheap one-liner, bundle with A):** honor Q as well as ESC in
   the recording window.
   Full memo + file:line verification in the 2026-08-01 workflow output
   (see SESSION_HANDOFF_2026-08-01.md).
2. **`charuco_square_mm` defaults to 110, doctrine is 200.** TWO near-misses
   today alone: fresh scene in the morning (solve launched at 110 before the
   live connector caught it), and again after a Blender restart in the
   afternoon. Wanted: default = 200, and/or the square field gets the same
   loud-badge treatment as stale calibrations. One-line properties.py change
   plus zip; waiting on David's go.
3. **ROOT-CAUSED same day (David):** keyboard + mouse were plugged into one
   of the camera hubs during the re-rig. The hubs are already at the 2-camera
   bandwidth ceiling (May 9 bug #2); constantly-polling HID devices on the
   same hub tipped one camera into ~5 fps delivery with a normal-looking
   image. Survived reboot and port switch because the keyboard/mouse never
   moved. The USB tree scan had them in plain sight on the same chain as two
   C922s ("USB Optical Mouse" / "Dell USB Entry Keyboard", Device Speed 0).
   **Rule for the setup guide: camera hubs carry cameras ONLY — max 2 per
   hub, no keyboards, mice, drives, or chargers, ever.** A Camera Health
   preflight (backlog idea, this section) would have caught it in 3 seconds
   instead of three failed 60 s recordings + a reboot.
   Related still-useful lesson: a camera can run ~5 fps while its image
   looks NORMAL (auto-exposure hides trouble); per-camera fps is the honest
   signal, image quality is not. Connects to the uvcc exposure-lock thread
   (FOUR_CAM_OPTIMIZATION 2a).

## 2026-08-04 — Audit day + the Z-snap mystery (laptop, no code touched)

Three-track session while David built slides: full pre-semester audit, forensics on the
smoothing jitter, and per-region smoothing research. Docs: **AUDIT_2026-08-04.md** (the
findings + ranked fix list), **Z_JITTER_DIAGNOSIS_2026-08-04.md**,
**SMOOTHING_METHODOLOGY_2026-08-04.md**, **SMOOTHING_RESEARCH_PRIOR_ART_2026-08-04.md**.

1. **The 1-frame Z-snap-under-smoothing is OUR bake's bug.** `bake_animation.py:59`
   re-derives each frame's rotation from a matrix, which always returns the positive
   quaternion spelling, with no frame-to-frame memory — so every rotation past 180°
   flips the stored sign. Invisible raw (q and -q are the same pose), catastrophic under
   any filter (averaging +q with -q → near zero → the root swings the whole rig).
   The 08-01 perimeter walk had 7 pelvis flips + 12 finger bones; measured 78.7° error
   at flip frames vs 0.98° elsewhere. Euler Filter can't help (Euler channels only).
   Repair script validated pose-neutral and David live-verified the fixed take
   ("best yet", heavy spinning). Interim protocol: **run
   `HIHO_quaternion_continuity_repair.py` after every Bake, before any smoothing.**
   Permanent fix = continuity pass inside the bake (build 1 next session).
2. **Every take is pre-filtered at the wrong frame rate.** FreeMoCap's position
   pre-filter defaults to 30 fps and nothing ever overwrites it; our takes are 60 fps,
   so the intended 7 Hz pre-clean effectively cuts ~14 Hz — takes arrive half-filtered,
   and the surviving 8–14 Hz band is exactly where hand jitter lives. Live chain:
   `external/process_take.py:158` (defaults) → env freemocap 1.8.2
   `post_processing_parameter_models.py:32` → `post_process_skeleton.py:50`.
   Fix = one line in our `process_take.py` (build 2 next session). All smoothing
   numbers measured 08-04 re-derive after it lands.
3. **Audit net result:** golden path is clean (06-09 fixes all confirmed; 5.2 API
   compliant; no data-loss paths on disk) — remaining items + ranked easy wins live in
   AUDIT_2026-08-04.md. Next-session build order approved by David 08-04 (see STATUS.md).

## 2026-09-05 — BASEMENT test day (laptop): five builds, one day
1. **Recorder ran 51 s past its 60 s length** (Camera_0 at ~28 fps; probe later showed all six at 59.5 fps alone
   and together → situational, probe does not encode). BUILT as 1.4.48 (Build A + C from 08-01): stop at length +
   2 s, RECORDING_REPORT.txt, plain-words laggard error, Q = ESC. Live-verified on the next calibration.
2. **End-of-take countdown** (David: "so the student knows when the recording is about to end") → 1.4.49, live-verified.
3. **Live board-read badge per tile** (David: "so we can confirm each cam can see the board") → 1.4.50; full-res
   detection matches the solver 41/42; live-verified.
4. **Solo performer cannot see the badge** → 1.4.51 speaks the count of cameras reading; live-verified ("6... 4... 3... 5... 6").
5. Cosmetic: in the picker window the last-row tile's badge overlaps the bottom help line (cam 6 "board 0/8" over
   "Left-click: rotate"). Move the help line below the grid or skip the badge on excluded tiles. One-liner, queued.
6. Calibration: the Dance v3 (no chair) scored 2.90 px vs 3.67 for the hand sweep; far cameras fixed (E, F 0.3 / 0.2),
   close cameras B/C/D bad (4-10 px) with the most face-on views → solver design next: per-camera fixed intrinsics
   from each camera's own bow, then anipose for extrinsics only. Letters: tape runs clockwise (dance map default flipped).

## 2026-10-02 — Recording session on 1.5.6 (laptop): three finds, nothing fixed
Session facts: 1.5.6 installed that morning, countdown voice confirmed by ear. Calibration `13-48-18` = 1.287 px
workable; redo `13-58-31` = 0.940 px good. Take `2026-10-02_14-07-34` recorded 3600/3600 on all six, processed with
RTMPose in 354 s, body tracked 100%. Letters that session (derived): 0=F, 1=E, 2=A, 3=B, 4=D, 5=C.
1. **Solve Calibration readout sits at "(0%)" for the whole solve.** David: "the countdown just stays at zero. I can
   hear the machine going... the countdown clock is locked." Cause: `core/external_runner.py` `STAGES` only matches
   FreeMoCap's motion-processing lines ("detecting 2d", ...), which `external/calibrate.py` never prints, and the
   solve runs without the disk watcher. The status reads "starting backend (0%)" until done. Same in 1.5.5.
2. **Process (RTMPose) shows a number stuck at zero.** David: "again, the clock is stuck at zero." The status line
   does tick ("RTMPose: all cameras at once (1:48 so far)", `operators/process.py:94`) but it is pinned to the TOP of
   the panel and he was scrolled down at steps 3 to 6, so he never saw it. What he saw at 0 is most likely the mouse
   pointer number from `wm.progress_update(runner.progress_pct)`, which stays 0 on this path (not confirmed: the
   screenshot does not show the pointer). The honest six-at-once percentage is the build already owed by the V2
   changeover doc. Items 1 and 2 are one "honest progress" build; also put the running clock next to the Process
   button, where his eyes are.
3. **A new file shows an empty calibration section.** David saved the take as a .blend, opened a new file for the
   next take, and "the calibration section and everything, all of that is empty. What we should be seeing is the
   last good calibration file, no?" Cause: `calibration_toml_path`, `calibration_take_path`, the Quality and Floor
   badges and `last_take_path` are all per-scene properties (`properties.py`), so they live in the .blend and a new
   file starts blank. NOT a data loss: a blank Calib box falls back to
   `~/freemocap_data/logs_info_and_settings/last_successful_calibration.toml` (`operators/process.py:26,131`), which
   that day was byte-identical to the good 13-58-31 solve. So Process in the new file uses the right calibration, the
   panel just does not say so. Hit AGAIN the same session on the second new file; David: "can we check on that
   process and make sure that we have that corrected for the next version." → **PLANNED for the next build.** Not
   user error: the addon keeps the calibration inside the .blend, and nothing in the panel told him that or offered
   the last one. Claude filled the boxes by hand that time (toml + take + floor badge, then ran Check Calibration =
   0.561 px good). Design question for David before any code: on a new file, show the last solved
   calibration by name with its Quality and Floor badges (remembered per computer, like "Save to"), and say plainly
   when the box is blank which calibration will be used. Related: audit 09-25 B13 (old status message carries into
   new files) and 06-09 M2 (blank Calib box).
   **2026-11-19: hit again at the 241 ring test, and the RING half bites too:** File > New blanked the Cameras box,
   Show Cameras then started with every camera included, a 7th camera got into the treadmill take and the take was
   refused (salvaged by hand 11-19). David: "once we have a good calibration, even if I close down Blender and reopen
   it, we should still have that previous calibration still loaded." Design DRAFT: `REMEMBER_SETUP_DESIGN_2026-11-19.md`
   (four yes/no questions for David, then a Fable review, then a work order).
   **2026-11-20 12:01: BUILT in 1.5.10, live check owed** (work order `REMEMBER_SETUP_WORK_ORDER_2026-11-19.md`, answer B; installed into 5.3 + 5.2; Fable verification owed).
4. **Finger bones blow up to 36 cm on BOTH hands when ONE hand tracks badly.** Take `2026-10-02_15-27-28`, recorded
   after a camera was knocked and recalibrated (new solve 1.261 px workable, far cameras A/E/D placed much higher
   and further out than every earlier solve). David: "something really abnormal just happened to the hands... it's
   both hands, all the bones are exaggerated in scale." Mechanism, verified against the files and the live rig:
   - Raw data: right-hand fingertips wrong in about a third of the frames (index dip->tip over 15 cm in 1260 of
     3600 frames); LEFT hand clean (never past 11 cm). Good-calibration takes the same day: 0 to 78 bad frames.
   - `core/enforce_rigid_bodies.py` fixes every finger bone to its 90th-percentile measured length
     (`_FINGER_PERCENTILE = 90`, line 172) so foreshortened fingers are not built stubby. Here the top 10% is garbage:
     right index tip 69 cm, right thumb tip 48 cm.
   - `_symmetrize_fingers` (line 122) then averages left and right: (69 + 3.6) / 2 = 36 cm, and the live rig's
     `f_index.03.L` measures exactly 0.364 m. So the right hand's damage is copied onto the clean left hand and
     applied to all 3600 frames; `_translate_with_children` cascades it down each finger.
   - Docstring still says "Not wired into the load pipeline yet"; it IS wired (`core/loader.py:108`).
   Fix shape (one build, its own number, design note first): a human cap on finger bone targets (a fingertip bone
   is 2 to 3 cm; nothing on a hand is 10 cm), fall back to the median when the percentile is wildly above it, and
   do not mirror two hands whose targets disagree by more than ~2x (keep the sane one). Also the general case:
   even good takes have a few dozen fingertip-spike frames; a per-frame "finger sanity" clamp belongs in Cleanup
   next to Lock Feet (MOCAP_CORRECTION_RESEARCH_2026-08-11 territory).
   Session verdict in David's words: "I think it was just a mix of bad calibration... we'll just have to come back
   to it tomorrow."

---

## 2026-10-15 — Build day on the laptop: 1.5.7 (finger lengths) + 1.5.8 (A-pose rest), one new find

**Fixed today:** bug #4 finger blow-up (10-02) is 1.5.7: finger bones capped at a fraction of the performer's forearm, lengths
picked under the cap, and a hand that tracked badly copies the good hand (`FINGER_LENGTH_FIX_DESIGN_2026-10-04.md`; seven takes
match the design table; the blow-up take's fingers went from 364 mm to 27 mm). 1.5.8 adds the "Rig rest pose" preference,
A-pose default (`APOSE_REST_DESIGN_2026-10-15.md`).

**NEW FIND, FIXED the same day as 1.5.9 (influence 0 by default, David's go after the A/B in Blender): the wrist Limit Rotation points the hands wrong.** Measured with
`diagnostics/wrist_limit_check_2026-10-15.py` (hand bone direction vs its own tracking target, every 2nd frame):

| Take | Pose | Limit | hand.R frames >10° off | max | flips (Z jumps >120°) | hand.L >10° | flips |
|---|---|---|---|---|---|---|---|
| 09-19 clean | T | on | 43% | 101° | 0 | 45% | 0 |
| 09-19 clean | T | off | 0% | 0° | 0 | 0% | 0 |
| 09-19 clean | A | on | 64% | 102° | 0 | 68% | 0 |
| 09-19 clean | A | off | 0% | 0° | 0 | 0% | 0 |
| 10-02 noisy right hand | T | on | 58% | 135° | 16 | 85% | 0 |
| 10-02 noisy right hand | T | off | 0% | 0° | 21 | 0% | 2 |
| 10-02 noisy right hand | A | on | 85% | 135° | 8 | 96% | 0 |
| 10-02 noisy right hand | A | off | 0% | 0° | 21 | 0% | 2 |

Reading: the limit (added in 1.4.x against a 180-degree wrist flip, values verbatim from upstream) does not stop the flips
on a noisy hand (21 to 8 or 16) and on a CLEAN take it only hurts: nearly half the frames (T) or two thirds (A) have the
hand pointing more than 10 degrees away from where the data says, up to 100 degrees. With the limit off the hand aims
perfectly on every frame of both takes. A-pose makes the clamped share worse because the limit works in the bone's local
frame and the A-pose wrist roll is 0 instead of -90 (upstream applies one limit table to both poses, so their A-pose has
the same problem). **Options for the next build:** (a) wrist limit influence 0 by default (constraint stays, 1:1 in
structure), flips handled by a real per-frame hand cleanup later; (b) keep the limit, A-pose off by default until (a);
(c) upstream finding either way, with this table. Recommendation: (a).

**Also noticed (small):** Load Take runs `load_aligned_data` three times per take (the finger-length line prints three
times): measure lengths, spawn empties, virtual landmarks each reload. Cache per take folder; saves ~2 s per load.

**Parity with upstream (`RIG_PARITY_UPSTREAM_2026-10-15.md`), two one-line fixes, DONE in 1.5.9:** the left wrist
limit is not mirrored (ours copies the right hand's values); shoulder.R/L and heel.02.R/L are `connected=False` here,
`True` upstream. The thirteen body-bone rotation limits upstream applies and we skipped in May are a separate decision,
and after today's wrist numbers, not an obvious win.

## 2026-11-27 — 1.5.12 build (iMac): the A-pose hand roll

**A-pose rigs from 1.5.8 to 1.5.11 have the hand rolled 135 to 151 degrees from where the constraints hold it
(upstream's A-pose table); fixed for new rigs in 1.5.12; old files keep their rigs; an item for the FreeMoCap note.**
Found in the planner review of the rest stance (`REST_STANCE_DESIGN_2026-11-27.md` section 10, finding F1). A character
bound to, or sent motion from, an A-pose rig made by 1.5.8 to 1.5.11 has that hand turn in it; T-pose rigs do not. The
1.5.12 stance table (`REST_STANCE_TABLE_PLANNER_2026-11-27.json`) recomputes every roll, so standing in the rest pose
turns no bone (measured 0.0 degrees).

## 2026-11-27 — 1.5.13 build (iMac): Lock Feet's ankle kept the worst fit

Lock Feet's ankle re-solve kept the worst-fit height on 2 to 21 in 100 re-solved frames (1.4.44 to 1.5.12); fixed in
`1.5.13`. Still open, logged in `LOCK_FEET_REVIEW_2026-11-27.md`: the whole leg and body follow the ankle's change
(fix 2), no sideways hold, the undo store shared with Steady Hands.

## 2026-12-02 — 1.5.14 build (laptop): Steady Hands, and one shared Cleanup store

The 10-02 item "a per-frame finger sanity clamp belongs in Cleanup next to Lock Feet" is built as **Steady Hands** in
`1.5.14` (`core/steady_hands.py`, `operators/steady_hands.py`), and the 11-27 item "the undo store shared with Steady
Hands" is built as `operators/cleanup.py`. Still open from the 11-27 review (`STEADY_HANDS_WORK_ORDER_2026-11-27.md`
section 7): plane centring (fingers lean sideways, the fallback hand fans its fingers: both visible in the 1.5.14
pictures at TANTRUM 1266 and 1276, left hand), a palm that snaps in one frame (on TANTRUM 8 and 19 frames are left
over 30 degrees a frame after Steady Hands, from 149 and 146), the finger test take. Found on the way: the work
order's "no point moved more than 3 mm" was a one-axis number (3.28 mm as a distance); the test says so now.
`test_cleanup_store` takes about 237 s of the suite's 420 s per-test limit.

## 2026-12-02 — 1.5.15 and 1.5.16 (laptop): the Bake freeze, and Escape

The 11-25 find ("Bake froze Blender for minutes and Escape did nothing") is cured. It was never the reading: Bake
wrote one key at a time, about 2.3 million `keyframe_insert` calls on a 60 s take, each re-solving its whole curve
(184 s on TANTRUM). `1.5.15` writes each curve's keys in one batch (1.8 s, the same curves key for key: the new
`test_bake_batch` keeps 1.5.14's own Bake inside the test as the ruler). `1.5.16` makes the panel button read the
motion in chunks, so Esc cancels the reading with nothing changed. Still open: **Save Out as FBX holds Blender for
133 s on a 60 s take** (GLB 6 s; it is Blender's exporter in one call, so the add-on cannot interrupt it; its
settings have not been looked at); Process, Calibrate and the camera steps have a stop button but no Escape key;
the window checks of Escape live in `MEDIA/BAKE_BATCH_2026-12-02/scripts/bake_modal_drive.py` (they need a window and
`--enable-event-simulate`, so they are not in the headless suite); Bake on a character (after Send to Character) has
no test of its own yet. Learned: Python's `keyframe_insert` ignores the "new keyframe" Preferences, and right after
Spawn Rig the window's first redraw holds the first reading chunks back by a few tenths of a second.
