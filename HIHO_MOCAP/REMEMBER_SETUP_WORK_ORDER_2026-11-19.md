# Remember the Setup: WORK ORDER (2026-11-19)

Written by Fable (plan + review) on the laptop, 2026-11-19 12:50 PST, from a full read of the 1.5.9 code.
Executor: Opus 5.5, on the LAPTOP only (`scutil --get LocalHostName` must print `Davids-MacBook-Pro`; anything else = stop).
Design being built: `REMEMBER_SETUP_DESIGN_2026-11-19.md` (DECIDED, David: "yes, all four"). Do not reopen its section 5.
Build: **1.5.9 -> 1.5.10**. One logical change. No code was written by this review.

---

## NEEDS DAVID'S CALL (one question; do not start until it is answered)

**David's answer: B** (2026-11-19 12:52, his words in chat: "B, the newest". Build the B branch at every **[A/B]** marker.)

**The question, in plain language.** Sometimes a calibration solves but its floor check fails (red "Floor: FAILED" badge).
Today, for the rest of that file, HIHO still uses that newest calibration. The design says a failed floor is not
"remembered". Put together, that means: after a floor-failed calibration, the next File > New would quietly go back to
the OLDER calibration with the good floor. If the cameras were moved between the two (the usual reason to calibrate
again), that older one gives wrong motion with no error, and the panel would show a same-day time so nothing turns
yellow.

- **A (the design as written):** a new file fills in the last calibration whose floor was OK. Matches "the last good
  calibration". Risk: the quiet switch-back described above.
- **B (Fable recommends):** a new file fills in the NEWEST solved calibration, and if its floor failed, the red Floor
  badge comes back with it. No quiet switch; what the new file shows is what the last file was using.

Either answer is a one-line difference in the build (marked **[A/B]** below).

### Things David will see that the design did not spell out (no decision needed, say so if any is wrong)

1. **"Amber" will be a yellow warning triangle, not amber text.** Blender can only tint a panel row red, and red is
   kept for real failures. The earlier-day line gets the yellow triangle icon.
2. **The "Using the calibration from Wed Nov 18, 3:41 PM" line reads the time from the calibration file's own name**
   (the board take's time stamp). A calibration file with no time in its name (hand-picked, or an old imported one)
   shows no line. The line describes whatever is in the Calib box, so it is also right for a file's own calibration.
3. **Only Show Cameras and Solve "remember".** Typing in the Cameras box by hand, or hand-picking a file in the Calib
   box, changes that file only. The next new file still comes up with the last picker ring and the last solve.
4. **Closing Show Cameras with a small ring (for example just the laptop camera, at home) becomes the remembered ring.**
   Safe, because the next session's Show Cameras shows every camera and he re-includes them, but it is a few right-clicks.
5. **The nudge only appears after a restart.** File > New in the same Blender session, after he already closed Show
   Cameras once, fills the ring quietly (no "check them" message).

---

## 1. Goal

A new file (File > New) or a fresh Blender start comes up with the last ring in the Cameras box and the last
calibration in the Calib box, with its badges, instead of blank. The setup is remembered per computer in
`~/.hiho_mocap/current_setup.json` (shared by Blender 5.2 and 5.3). A .blend that already has its own setup keeps it.
Why it matters: on 2026-11-18 a blank Cameras box let a 7th camera into a take (BUGS_AND_BACKLOG 2026-10-02 item 3).

## 2. Review findings the build must honor (design vs. the 1.5.9 code)

| # | Finding | How this work order handles it |
|---|---|---|
| F1 | Floor-failed solve + "last good" = quiet switch to an older calibration on File > New (`_poll_calibration` still puts the failed-floor toml in the box, calibration.py:180-181). | David's call above, **[A/B]**. |
| F2 | The headless suite runs under David's real home folder. With this build every `read_homefile` would READ his real `current_setup.json`, and a test could WRITE it. | Memory path honors env var `HIHO_SETUP_MEMORY_FILE`; the suite script and the new test set it to a temp path. |
| F3 | Check can score a toml that is NOT the remembered one (hand-picked Calib box, or blank box = `last_successful_calibration.toml`). Saving that verdict would pin a quality badge on the wrong calibration (the stale-badge trap, `STALE_BADGE_DESIGN_2026-07-18.md`). | Quality is saved only when the checked toml is the remembered toml (normalized path compare). |
| F4 | Restored badges must stay NAMED (stale-badge design): `calibration_badge_take`, `groundplane_badge_take`. The design's table lists them but the JSON has no fields for them. | Derived on restore: quality name from the toml file name (`_take_from_toml_name`), floor name from the remembered take folder's base name. Nothing extra stored. |
| F5 | Remembered toml no longer on disk. Filling the box would make Process refuse later with a path error; a blank box silently falls back to `last_successful_calibration.toml` (process.py:131, also calibration.py:63, volume_map.py:50). | Calibration group is NOT filled; one status line says so. The fallback is unchanged (not this change). |
| F6 | Remembered board-take folder gone but toml present. A dead Board take path would un-grey Solve (poll = non-blank path, calibration.py:200) and be passed to the scorer as `--recording`. | Fill the Calib box and badges; leave Board take blank. `_board_take_unsolved` (panels.py:27) stays quiet either way: a missing folder returns False, and a remembered take is a solved one. |
| F7 | "A .blend with its own setup keeps it" needs an exact rule. | Cameras: fill only if `camera_ids` is blank. Calibration: fill only if ALL FOUR are blank: `calibration_toml_path`, `calibration_take_path`, `calibration_verdict`, `groundplane_status`. All-or-nothing, never a mix of file and memory. |
| F8 | `load_post` pitfalls. | Section 4.5: `@persistent`; `*_args` signature; walks `bpy.data.scenes`, never `bpy.context.scene`; whole body in try/except; no double-append; removed on unregister. At register time `bpy.data` can be restricted and no file may be loaded, so the "once at register" fill is a 0.2 s one-shot timer, not a direct call. Timers do not run in `--background`, so tests exercise the handler through `read_homefile` and the fill function directly. |
| F9 | Undo. Blender builds the "Original" undo step after `load_post` runs, so the fill should be part of it (Ctrl+Z must not blank the boxes). Believed, not proven headless (undo is unreliable in background mode). | One step in David's live check (section 9). If it fails: stop, report, do not improvise. |
| F10 | The panel must not read the JSON while drawing. | The calibration line is pure string work on the scene's `calibration_toml_path` (no disk, no JSON). |
| F11 | Both Blenders can be open at once and share the file. | Read-merge-write, atomic (`tempfile` + `os.replace`), same pattern as `_write_sentinel` in `external/calibrate.py:49`. Last writer wins. |
| F12 | Status line is shared with running jobs (`STATE["status_text"]`). | The restore sets it only when no capture and no processor is live. |
| F13 | Square size (`charuco_square_mm`) is per file too and is NOT remembered. Default is 200 = the house board, so Check stays right for the house kit. | Out of scope. Logged in section 7. |

## 3. Files (2 new code files, 5 edited code files, 1 new test, 1 edited script, 3 docs)

All paths relative to `SOFTWARE/HIHO_MOCAP/`.

### 3.1 NEW `core/setup_memory.py` (no `bpy` import; testable standalone, like `core/external_runner.py`)

- `memory_path() -> Path`: `os.environ["HIHO_SETUP_MEMORY_FILE"]` if set and non-empty, else
  `Path.home() / ".hiho_mocap" / "current_setup.json"`. Evaluated at every call (never cached at import).
- `load() -> dict`: returns `{}` when the file is missing. On unreadable / not-a-dict JSON returns `{}` and sets a
  module flag readable via `last_load_was_broken() -> bool`. NEVER raises.
- `save_cameras(csv: str) -> bool`: accepts only `^\d+(,\d+)*$`; merges `cameras` + `cameras_saved`
  ("YYYY-MM-DD HH:MM", local time) into the existing dict; writes.
- `save_calibration(toml: str, take: str, floor_status: str) -> bool`: merges `calibration_toml`, `calibration_take`,
  `floor_status`, `calibration_saved`, and CLEARS `quality_verdict` / `quality_px` (a fresh solve has no quality yet,
  same rule as calibration.py:169-174). Paths stored as given (absolute).
- `save_quality(toml: str, verdict: str, px: float) -> bool`: writes only if `toml` is the remembered
  `calibration_toml` (compare `os.path.normpath(os.path.expanduser(...))` on both sides); otherwise returns False and
  writes nothing (F3).
- `clear_quality(toml: str) -> bool`: same-toml guard; removes the two quality keys (used when Check fails).
- `_write(data)`: `mkdir(parents=True, exist_ok=True)`; if the existing file is broken, first rename it to
  `current_setup.json.broken` (never delete; overwrite an older `.broken`); temp file in the same folder +
  `os.replace`. Every public function catches `OSError`/`ValueError` and returns False. Nothing here ever raises.
- Readers validate types: `cameras` str matching the regex; paths str; `quality_px` number; anything else = that
  group is ignored.

### 3.2 NEW `operators/setup_restore.py` (the bpy side)

- `fill_blank_scenes() -> None`: `data = setup_memory.load()`; for every `scene in bpy.data.scenes` with a
  `hiho_mocap` attribute:
  - **Cameras:** if `s.camera_ids.strip() == ""` and remembered cameras valid -> `s.camera_ids = csv`.
  - **Calibration (F7):** only if all four props are blank AND the remembered toml `os.path.isfile` (after
    `expanduser`): set `calibration_toml_path`; `calibration_take_path` only if that folder `isdir` (F6);
    `groundplane_status` = remembered `floor_status`; `groundplane_badge_take` = base name of the remembered take path
    (string work, even if the folder is gone); and if a verdict is remembered: `calibration_verdict`,
    `calibration_quality_px`, `calibration_badge_take = _take_from_toml_name(toml)` (import from `.calibration`).
  - **Status line (F12)**, only when `STATE["capture"] is None and STATE["processor"] is None`, first match wins:
    1. memory file broken: `"The remembered setup file could not be read, so nothing was filled in."`
    2. cameras were filled in at least one scene AND `csv != STATE.get("ring_seen_csv", "")`:
       `f"Cameras {csv} remembered from last time. Open Show Cameras to check them."`
    3. remembered toml missing on disk (and the calibration group was blank):
       `"The remembered calibration file was not found. Calibrate again (step 2)."`
    Otherwise leave `status_text` alone.
- `@bpy.app.handlers.persistent def _on_load_post(*_args)`: `try: fill_blank_scenes() except Exception as exc:
  print(f"HIHO MOCAP: setup restore skipped: {exc!r}")`.
- `_fill_after_register()`: same try/except, returns `None` (one-shot timer).
- `register_handlers()`: append `_on_load_post` to `bpy.app.handlers.load_post` only if not already there;
  `bpy.app.timers.register(_fill_after_register, first_interval=0.2)`.
- `unregister_handlers()`: remove the handler if present; unregister the timer if `bpy.app.timers.is_registered`.

### 3.3 EDIT `__init__.py`

- Line 14: `"version": (1, 5, 9)` -> `(1, 5, 10)`.
- Import `register_handlers, unregister_handlers` from `.operators.setup_restore` (with the other operator imports,
  after line 64).
- `register()` (line 167): call `register_handlers()` as the LAST line (after `Scene.hiho_mocap` exists).
- `unregister()` (line 173): call `unregister_handlers()` as the FIRST line.
- Do not touch the RETIRED ajc27 block (lines 105-164).

### 3.4 EDIT `operators/__init__.py`

- `STATE` dict (line 12): add `"ring_seen_csv": "",  # ring the picker returned in THIS Blender session`.
- `shutdown()` (line 103): reset it to `""` with the other resets. Nothing else.

### 3.5 EDIT `operators/external_capture.py`

- `_poll_capture`, the `if csv:` branch (lines 84-87), right after `s.camera_ids = csv`:
  `setup_memory.save_cameras(csv)` and `STATE["ring_seen_csv"] = csv`. Import `from ..core import setup_memory`.
- The `elif csv == "":` branch (everything excluded) writes NOTHING. The record and calibration branches write nothing.

### 3.6 EDIT `operators/calibration.py`

- New helper `_remember_solve(toml: str, take_dir: str, gp: str) -> None`:
  **[A/B]** A: `if toml and gp.startswith("OK"): setup_memory.save_calibration(toml, take_dir, gp)`.
  B: `if toml: setup_memory.save_calibration(toml, take_dir, gp)`.
- `_poll_calibration` (line 153): in the success branch, after line 181 (`scene.calibration_toml_path = runner.output_path`),
  call `_remember_solve(runner.output_path or "", runner.recording_dir, gp)`. The existing scene writes
  (lines 165-181) stay exactly as they are.
- New helper `_remember_quality(toml: str, ok: bool, verdict: str = "", px: float = -1.0) -> None`:
  ok -> `save_quality(toml, verdict, px)`; not ok -> `clear_quality(toml)`.
- `HIHO_MOCAP_OT_check_calibration.execute`: call it after line 75 (success) and after line 82 (failure). `toml` there
  is already the resolved path from line 63.
- Do not change `DEFAULT_CALIBRATION_TOML`, the Solve operator, or Record Calibration.

### 3.7 EDIT `ui/panels.py`

- New pure function near `_badge_take` (line 19):
  `_calibration_line(toml_path: str, today=None) -> tuple[str, bool] | None`. Take the file's base name; if it ends
  with `_camera_calibration.toml`, parse the rest with `datetime.strptime(take, "%Y-%m-%d_%H-%M-%S")`; on any failure
  return `None`. Text: `"Using the calibration from Wed Nov 18, 3:41 PM."` built WITHOUT `%-d` / `%-I` (those break on
  Windows): `dt.strftime("%a %b ") + str(dt.day) + ", " + str(dt.hour % 12 or 12) + dt.strftime(":%M %p")`.
  Second value = `dt.date() < (today or date.today())`. When True the text is
  `"This calibration is from an earlier day (Wed Nov 18, 3:41 PM). If the cameras were moved, calibrate again."`
  No disk access, no JSON (F10).
- Draw it in step 2, after the `charuco_square_mm` row (line 112) and before the Quality badge (line 113): a box, a
  column, rows from `_rows(text)`; first row icon `'INFO'` (today) or `'ERROR'` (earlier day; that is the yellow
  triangle). Do NOT set `.alert` (red is for failures). Use `scene_settings.calibration_toml_path` as stored (string
  only; do not call `norm_path` here unless needed for `//` paths, and never touch disk).
- Nothing else in the panel changes. `_board_take_unsolved` is not edited.

### 3.8 NEW test `MOCAP_CALIBRATION_FILES/test_setup_memory.py`

Same shape as `test_env_prefs.py` (`ADDON = "bl_ext.user_default.hiho_mocap"`, enable, asserts, `PASS` prints, a final
`ALL ... PASSED`). FIRST LINES, before the add-on is enabled: make a temp dir and set
`os.environ["HIHO_SETUP_MEMORY_FILE"]` to a file inside it, then assert `setup_memory.memory_path()` is inside that
temp dir. No personal paths or names in the file (the repo is public). Cases, each its own PASS line:

1. Round trip: `save_cameras("0,1,2,3,4,5")` then `load()`; junk csv (`"banana"`, `""`) is refused.
2. Fill on new file: memory holds cameras + a real temp toml named `2026-01-02_03-04-05_camera_calibration.toml` + a
   temp take folder named `2026-01-02_03-04-05` containing a copy of that toml + floor `"OK: test"` + quality
   (`good`, 0.9). `bpy.ops.wm.read_homefile(use_empty=True)`. Assert on EVERY scene: all seven props filled, both
   badge-take names = `2026-01-02_03-04-05`, `_board_take_unsolved(take) is False`, status text contains
   `"remembered from last time"`.
3. Same-session quiet fill: set `STATE["ring_seen_csv"]` to the csv, clear status, `read_homefile` again: cameras
   filled, status text does NOT contain `"remembered"`.
4. A .blend's own setup is kept: set `camera_ids = "7,8"` and only `calibration_take_path` (toml blank), save to a
   temp .blend (`save_as_mainfile`), `open_mainfile` it: `camera_ids == "7,8"`, `calibration_toml_path == ""`
   (group not mixed).
5. Broken JSON (`"{not json"`): `read_homefile` raises nothing, boxes blank, status text says it could not be read;
   then `save_cameras` succeeds and `current_setup.json.broken` exists.
6. Missing toml: memory points at a path that does not exist: calibration group blank, cameras still filled, status
   text says the calibration file was not found.
7. Missing take folder, toml present: Calib box filled, Board take blank, floor badge still named.
8. `_remember_solve`: OK floor writes toml + take + floor and clears quality. Then a `"FAILED: test"` solve with a
   different toml: **[A/B]** A = memory unchanged; B = memory now holds the new toml and the FAILED text.
9. `_remember_quality`: same toml saves verdict + px; a different toml saves nothing; `ok=False` on the same toml
   clears them.
10. Picker hook: a fake runner (copy `FakeRunner` from `test_capture_feedback.py`, add `cameras_csv = "0,1,2"`,
    `error = None`, `output_path = None`, `is_done = True`), `STATE["capture_kind"] = "preview"`, call
    `external_capture._poll_capture()`: memory cameras == `"0,1,2"`, `STATE["ring_seen_csv"] == "0,1,2"`. With
    `cameras_csv = ""`: memory unchanged.
11. `_calibration_line`: today -> (text, False); an earlier date -> (text with "earlier day", True);
    `last_successful_calibration.toml` and `""` -> `None`. Pass `today=` explicitly; never depend on the real date.
12. Handler hygiene: `_on_load_post` appears exactly once in `bpy.app.handlers.load_post` after enable, still once
    after two `read_homefile` calls, and zero times after `bpy.ops.preferences.addon_disable(module=ADDON)` (do this
    case last).

### 3.9 EDIT `diagnostics/run_headless_suite.sh`

- Before the `for t in ...` loop: `export HIHO_SETUP_MEMORY_FILE="$WORK/current_setup.json"` (F2: keeps all seven
  tests off David's real file).
- Add `test_setup_memory` to the end of the test list. Update the header comment ("six" -> "seven", example zip name).

### 3.10 `blender_manifest.toml`

- Line 4: `version = "1.5.9"` -> `"1.5.10"`. Nothing else.

### 3.11 Docs, AFTER the tests pass (run `date` for every time you write)

- `STATUS.md`: new top bullet (1.5.10 built, tests, installed into both, live check owed, David's A/B answer).
- `BUGS_AND_BACKLOG.md`, the 2026-10-02 item 3 block (near line 353): one dated line, "BUILT in 1.5.10, live check owed".
- `REMEMBER_SETUP_DESIGN_2026-11-19.md`: status line only ("BUILT 1.5.10, see work order"), plus David's A/B answer.

## 4. Commands, in order

`B53="/Applications/Blender 5.3.app/Contents/MacOS/Blender"`; `B52="/Applications/Blender.app/Contents/MacOS/Blender"`
(5.2.0 LTS, verified 11-19). Use absolute paths. `SW=/Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE`.

1. `scutil --get LocalHostName` (must be `Davids-MacBook-Pro`).
2. Baseline, before any edit: `$SW/HIHO_MOCAP/diagnostics/run_headless_suite.sh "$B53" $SW/hiho_mocap-1.5.9.zip base53`.
   Expected: `5 passed, 1 failed`, the failure = `test_env_prefs` (known stale since 10-24: Record checks the Cameras
   box before the env path). Anything else = stop.
3. Make the edits in section 3, in this order: 3.1, 3.2, 3.4, 3.5, 3.6, 3.3, 3.7, 3.10, 3.8, 3.9.
4. `python3 -m py_compile` on every edited / new `.py`.
5. Build: `cd $SW/HIHO_MOCAP && python3 build_zip.py`. Output `$SW/hiho_mocap-1.5.10.zip`. Check the printed list
   contains `core/setup_memory.py` and `operators/setup_restore.py` and no docs, `vendor/`, `wheels/`, or
   `mediapipe_models/`.
6. `diagnostics/run_headless_suite.sh "$B53" $SW/hiho_mocap-1.5.10.zip 53` and the same with `"$B52"` and label `52`.
   Expected on BOTH: `6 passed, 1 failed`, the one failure = `test_env_prefs` only.
7. `ls -la ~/.hiho_mocap/` : `current_setup.json` must NOT exist yet (proof the tests stayed off the real file; it was
   absent on 11-19 12:45). If it exists, stop and report.
8. Install (only after 6 and 7 pass). `pgrep -x Blender` must print nothing; if Blender is open, ask David to quit
   it, never kill it. Confirm the flags first with `"$B53" --command extension install-file --help | tail -25`, then:
   `"$B53" --command extension install-file -r user_default --enable $SW/hiho_mocap-1.5.10.zip`
   `"$B52" --command extension install-file -r user_default --enable $SW/hiho_mocap-1.5.10.zip`
   (same command that installed Quadre 0.4.12 on 11-10).
9. Verify installed == zip == tree for BOTH: unzip the zip to the scratchpad and `diff -r -x __pycache__ -x .DS_Store`
   against `~/Library/Application Support/Blender/5.3/extensions/user_default/hiho_mocap` and `.../5.2/...`; both
   manifests read `1.5.10`.
10. Docs (3.11). Then report. NO `git commit`, NO `git push` (the index holds unrelated staged Quadre files; the
    commit is a separate step on David's word, path-limited to `HIHO_MOCAP/`).

Rollback, if David asks: the same two install commands with `hiho_mocap-1.5.9.zip`. `current_setup.json` is ignored
by 1.5.9 and can stay.

## 5. Tests that must pass

- `test_setup_memory`: all 12 cases, on 5.3 AND 5.2.
- The existing six: unchanged result (5 pass + the stale `test_env_prefs`). Do not "fix" `test_env_prefs` here.
- Step 7 (real memory file untouched by tests) and step 9 (installed == zip == tree).

## 6. What NOT to touch

- `external/` (recorder, `calibrate.py`, processors, scorer): no change. `_parse_selected` and the "blank = all
  included" rule stay. No change to the calibration math or to `last_successful_calibration.toml` handling.
- The blank-box fallbacks in `process.py:131`, `calibration.py:63`, `volume_map.py:50`.
- The Record / Record Calibration refusals on a blank Cameras box.
- `_board_take_unsolved`, the Quality / Floor badge drawing, the stale-badge stamps' existing writes.
- `properties.py` (no new scene or preference properties; nothing here needs one).
- The RETIRED modules and the ajc27 block. `vendor/`, `wheels/`, `mediapipe_models/`.
- `~/.hiho_mocap/camera_rotations.json` and David's real `current_setup.json`.
- Old zips in `SOFTWARE/` (do not move or tidy them). Never delete any file.
- No stable hardware camera IDs, no "has anything moved?" check, no blocking Record until Show Cameras is opened
  (Q4 = nudge), no remembering of square size, tracker, or take paths.
- No git commit or push. No GitHub. Nothing on the desktop Mac.

## 7. Logged, not built (add to BUGS_AND_BACKLOG only if David asks)

- Square size is per file and not remembered (F13).
- A new Scene made inside one file (Scene > New) starts blank until the next file load.
- Hand-typed Cameras box / hand-picked Calib box are not remembered (David's item 3 above).
- The ring and the calibration are remembered separately, so a laptop that moves between two rooms can show one room's
  ring with the other's calibration. The nudge and the earlier-day line are the guard.

## 8. When to STOP and report instead of improvising

- David's A/B line at the top is blank.
- Hostname is not `Davids-MacBook-Pro`.
- Baseline (step 2) is anything other than 5 pass + `test_env_prefs`.
- Any of the six existing tests changes result after the build.
- A test case can only pass by changing behavior described in sections 3 or 6, or by editing a file not listed in
  section 3.
- `bpy.data.scenes` is not writable inside `load_post` on either Blender, or the handler does not fire on
  `read_homefile` in background mode. (Do not swap in a different mechanism; report.)
- `current_setup.json` appears in the real `~/.hiho_mocap/` during testing.
- `extension install-file` flags differ from step 8, or the install diff (step 9) is not clean.
- Blender is open at install time and David is not there to quit it.
- More than about 250 new lines of add-on code (tests not counted): the change has grown past its design.

## 9. David's live check (next ring session, Blender opened from Finder)

1. Show Cameras, pick the ring, press Q. Calibrate (Record Calibration, Solve, Check) as usual.
2. Under step 2 a new line reads "Using the calibration from (today's day and time)".
3. File > New. The Cameras box, the Calib box, the Board take, and the Quality and Floor badges are all still there.
   No "check them" message (same session).
4. Press Ctrl+Z once. The boxes must stay filled. (If they go blank, tell Claude; that is finding F9.)
5. Quit Blender. Open it again from Finder. Same boxes filled, and the status line at the top says
   "Cameras ... remembered from last time. Open Show Cameras to check them."
6. Open Show Cameras: the remembered ring is already included, any extra camera (the laptop's own) is excluded. Q.
7. Open Blender 5.2 LTS once: it shows the same ring and calibration (the two Blenders share the memory).
8. On a later day, without calibrating: the calibration line shows the yellow triangle and "from an earlier day".
9. Open an old saved take .blend that has its own ring: its own boxes are unchanged.

Report anything that reads wrong in his own words; wording changes are a follow-up, not part of this build.
