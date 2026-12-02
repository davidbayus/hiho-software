# Remember the Setup Across Files and Restarts: Design (DECIDED, 2026-11-19)

Status: **BUILT 1.5.10 (2026-11-20 12:01, laptop), see `REMEMBER_SETUP_WORK_ORDER_2026-11-19.md`.** David's A/B answer:
**B** ("B, the newest": every finished solve is remembered, a failed floor comes back with its red badge). Live check +
Fable verification owed.
Was: DECIDED 2026-11-19 (David: "yes, all four" = the four recommendations in section 5). Written by Opus 5.5 on the
laptop from a code read; no code changed. Next: Fable review + work order, then the build. December lock-in applies (finalize tools, no new
experiments after December).

## 1. The ask

David, 2026-11-19, after the 241 treadmill take: "once we have a good calibration, even if I close down Blender and
reopen it, we should still have that previous calibration still loaded in when we open up Hi-ho."

He asked the same thing on 2026-10-02 at BASEMENT: "the calibration section and everything, all of that is empty.
What we should be seeing is the last good calibration file, no?" That became BUGS_AND_BACKLOG 2026-10-02 item 3,
marked PLANNED, never built (1.5.9 is still the installed build).

## 2. What happens now (1.5.9, code read 2026-11-19)

Everything the setup steps produce is stored in the open .blend file (`Scene.hiho_mocap`, `properties.py`), so a new
file (File > New, or a fresh Blender start) begins blank:

| Panel item | Property | Set by |
|---|---|---|
| Cameras box (the ring) | `camera_ids` (properties.py:117) | Show Cameras closing with Q (`operators/external_capture.py:86`) |
| Board take | `calibration_take_path` | Record Calibration |
| Calib box | `calibration_toml_path` (properties.py:101) | Solve (`operators/calibration.py:181`) |
| Quality badge | `calibration_verdict`, `calibration_quality_px`, `calibration_badge_take` | Check |
| Floor badge | `groundplane_status`, `groundplane_badge_take` | Solve |

What a blank file then does:
- **Calibration is not actually lost.** A blank Calib box falls back to
  `~/freemocap_data/logs_info_and_settings/last_successful_calibration.toml` (`operators/process.py:26,131`), which
  every successful Solve overwrites. On 11-18 it was byte-identical to the good 15:41 solve. But the panel shows
  nothing, so it LOOKS lost, and the fallback is "the most recent solve", not "the last GOOD one".
- **The ring IS lost, and that is the dangerous half.** A blank Cameras box makes Show Cameras start with EVERY
  detected camera included (`external/record_take.py:13`). On 11-18 that let a 7th camera (30 fps) into the
  treadmill take; the recorder then marked the take MISMATCH and it would not process. Salvaged by hand on 11-19.
  (Record itself refuses a blank box, `external_capture.py:191`, so the harm comes through the picker.)

Only machine settings survive today: Preferences (Save to, the two env paths; per Blender version) and
`~/.hiho_mocap/camera_rotations.json` (per computer, shared by 5.2 and 5.3).

## 3. Proposal: remember the setup per computer

One small file, `~/.hiho_mocap/current_setup.json`, next to `camera_rotations.json`, so 5.2 and 5.3 share it:

```
{ "cameras": "0,1,2,3,4,5", "cameras_saved": "2026-11-18 15:30",
  "calibration_toml": "~/freemocap_data/calibrations/2026-11-18_15-41-00_camera_calibration.toml",
  "calibration_take": "~/Desktop/HIHO_ALL/HIHO_CALIBRATIONS/2026-11-18_15-41-00",
  "quality_verdict": "workable", "quality_px": 1.23, "floor_status": "OK: ...",
  "calibration_saved": "2026-11-18 15:45" }
```

- **Write it** when Show Cameras closes with a ring (cameras), when Solve finishes with the floor OK (calibration +
  floor; quality cleared), and when Check finishes (quality). A failed floor check does NOT replace the remembered
  calibration (so "last" means "last good").
  **CHANGED 2026-11-19 (Fable review, David's answer "B, the newest"):** every finished Solve is remembered, floor OK or
  not; a failed floor comes back with its red Floor badge, so a new file never quietly switches to an older calibration.
- **Read it** when a file opens or Blender starts (a `load_post` handler plus once at register): if the scene's boxes
  are blank, fill them from the file. A .blend that already has its own setup keeps it (an old file opens as it was).
- **Say it in the panel**, one line under step 2: "Using the calibration from Wed Nov 18, 3:41 PM." If that is from an
  earlier day, the line turns amber: "This calibration is from an earlier day. If the cameras were moved, calibrate
  again." (The panel already says "start of every session"; in 241 the kit is set up fresh each class.)
- **The ring after a restart:** fill the Cameras box, and the status line says "Cameras 0-5 remembered from last time.
  Open Show Cameras to check them." Reason: camera numbers can shuffle when cameras are unplugged or the computer
  restarts (CAMERA_PICKER_DESIGN_2026-07-06), and a shuffled ring with an old calibration gives wrong motion with no
  error. The picker opens with the remembered ring already included, so checking it is one Q.

## 4. Not in this change

- No change to the recorder, the processors, or the calibration math.
- No stable hardware camera IDs (still rejected, see the picker design).
- Later idea, logged only: a "Has anything moved?" check that compares one live frame from each camera with the
  calibration's own video. On 11-19 this exact comparison (SSIM, one frame per camera) proved the treadmill take's
  cameras matched the calibration, camera for camera. It would catch both moved and shuffled cameras before a take.

## 5. Questions for David (each a yes/no). ANSWERED 2026-11-19: "yes, all four" (all four recommendations)

1. Remember the setup per COMPUTER (every new file and every restart), not per file? (Recommended: yes.)
2. Fill the boxes automatically, rather than adding a "Use last setup" button? (Recommended: automatic, with the
   panel line saying which calibration is in use.)
3. A calibration from an earlier day: still fill it in, with the amber warning? Or leave the box blank so a fresh
   calibration is the only path? (Recommended: fill + amber, since a fixed rig like BASEMENT can reuse one.)
4. After a restart, nudge (status line) rather than block Record until Show Cameras has been opened once? (Recommended:
   nudge. A block is safer but adds a step to every session; his call.)

## 6. Build sketch (for the work order, after the answers)

Files: new `core/setup_memory.py` (read/write the JSON, never raises; a broken file = ignored + one status line);
`operators/external_capture.py` (write ring on picker close); `operators/calibration.py` (write on Solve OK and on
Check); `__init__.py` (register a persistent `load_post` handler, unregister it); `ui/panels.py` (the one line).
Tests: headless (write memory, `read_homefile`, boxes filled; a .blend with its own setup untouched; broken JSON
ignored; failed floor does not overwrite); then David's live check at the next ring session: calibrate, quit Blender,
reopen, see the calibration line and ring; File > New, same. Build into BOTH 5.3 and 5.2.
