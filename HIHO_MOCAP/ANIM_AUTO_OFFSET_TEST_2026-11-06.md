# Animation Auto Offset on real HIHO takes — test report — 2026-11-06

**What this is.** David was referred a video (Fin / FinalMotion, "The Greatest Hidden Blender
Addon Feature Ever", youtu.be/UmNja2jUfiI, 2026-10-30) showing **Animation Auto Offset** by Marek
Zając: free, GPL-3.0-or-later, on the official Blender Extensions platform
(extensions.blender.org/add-ons/anim-auto-offset, source github.com/marekzajac97/anim-auto-offset),
Blender 4.4+. Its Offset Editing mode adds a pose change on top of the existing keys instead of
replacing them; with "Affect only selected keyframes" plus an easing window it is a temporal
proportional edit. That is essentially **rung 1, "Fix this spot"**, of
`MOCAP_CORRECTION_RESEARCH_2026-08-11.md`, already built and free. This report records a headless
test of version 1.5.0 on two real baked HIHO takes. Research only: no HIHO code changed.

**Correction to the 08-11 research doc:** its verdict "zero open-source players" was wrong. This
add-on was published 2025-06-20, before that doc was written.

## Setup

- Official package `add-on-anim-auto-offset-v1.5.0.zip`, sha256 `7a550ce1…41d34` matched the
  platform index; its `__init__.py` is identical to the GitHub source that was read first.
- Isolated Blender configs (`BLENDER_USER_RESOURCES`) with HIHO 1.5.9 + the add-on; David's real
  Blender settings were not touched. HIHO registers no depsgraph handlers, so the two cannot collide.
- Copies of two baked takes, both 63 bones, all quaternion, 630 fcurves, a key on every frame
  (2,268,000 keys), 3600 frames at 60 fps, bake pushed to an NLA strip:
  - `HIHO_MOCAP_2026-10-31_v1.5.9_GIANT_HOP_HOLD_TAKE1_BAKED&SMOOTHED.blend` (facing spread 57°)
  - `HIHO_NEWRING_TESTWALK2_REFILTERED60_1438_BUILDTEST_SMOOTHED.blend` (08-01 perimeter walk,
    facing spread 180°)
- A GUI drag was simulated as six small transform steps, each followed by a depsgraph update.
- Script: `MOCAP_CALIBRATION_FILES/test_anim_auto_offset_compat.py`. Blender 5.3.0 Beta and
  5.2.0 LTS gave **identical results** (timings aside).

## Results

| # | Test | Hop Hold | Turning walk |
|---|---|---|---|
| 1 | Nudge with the bake still pushed to NLA (no Tab into the strip) | nothing changes | nothing changes |
| 2 | Scrub 120 frames with Offset Editing ON | 0 keys changed, no slowdown (~1.3 ms/frame on or off) | same |
| 3 | "Fix this spot": arm +20°, 13 keys selected, window 30 keys (0.5 s), sine | 20.0° at the frame, 19.97–20.03° across the selection, smooth fade, 0 keys touched outside the window, only that bone's 4 channels | 20.0°, 19.83–20.01°, same fade; off from a perfect rotation by ≤2° where the arm swings 12° inside the selection |
| 4 | The video's "deep step": pelvis down 8 cm on one key, window 40 | −7.95 cm, −4.0 at ±20 frames, 0 at ±50, no sideways drift | identical |
| 5 | Whole take (no selection), arm +15° | 13.0–15.0°, none reversed | 11.0–15.2°, none reversed |
| 6 | Whole take, pelvis turned 10° about vertical | 8.3–16.7° (median 10.7), none reversed | **1,522 of 3,600 frames turned the WRONG way** (down to −10°); only 955 within 1° of 10° |
| 7 | Leave tweak mode: does the edit reach the NLA result? | yes, exactly | yes, exactly |

Drag responsiveness: 10–20 ms per update on these takes (the first step ~30–38 ms). Fine for
interactive use.

## Why test 6 fails on the walk

The add-on adds the change to each of the four quaternion numbers separately (like NLA "Add",
not "Combine"). Two effects follow, both measured:

1. **Wrong-way frames.** On the walk, HIHO's quaternion continuity pass (1.4.33) correctly stores
   1,952 frames with negative w after the performer turns around. Same pose, opposite spelling.
   Adding the same numbers to an opposite-spelled key rotates it backwards: 1,502 of the 1,522
   wrong-way frames are exactly those frames.
2. **Fading.** Even on same-spelled frames the turn shrinks the further the body faces away from
   the edited frame: median 9.3° (0–45° away), 7.6° (45–90°), 4.3° (90–135°), 1.0° (135–180°).

Short, local edits never meet either problem, because neighbouring frames sit close to the edited
pose with the same spelling. No new pops were introduced (largest frame-to-frame pelvis step
5.36° before, 5.56° after).

## What this means for HIHO

1. **Don't build rung 1 from scratch.** For local fixes on baked takes the add-on is precise,
   smooth, keeps the performance underneath, and survives into the NLA strip. Recommending it
   and teaching it costs zero code.
2. **Teach three rules with it:**
   - Tab into the NLA strip first. Otherwise nothing happens: the pose snaps back on the next
     frame, with no message.
   - The window counts keys, and HIHO bakes key every frame: at 60 fps, 30 = half a second.
   - Local fixes only. To turn or move a whole performance, transform the rig object instead.
3. **Possible thin HIHO wrapper (design first, David's call):** an "Edit Take" button that enters
   tweak mode on the baked strip, turns on Offset Editing, and sets the window from the take's fps.
4. **Possible upstream contribution (David's call, draft-only):** the wrong-way frames have a
   small fix in the add-on (when a key's quaternion points the opposite way from the edited one,
   flip the sign of the change for that key, or apply quaternion channels as a rotation). Marek
   would be the person to offer it to.
5. **Still HIHO's own work:** rung 2, "Hold it there" (pinning, planted-foot XY skate). The
   add-on has no contacts or pinning.

## Installed (2026-11-06 10:11, laptop)

Into David's **Blender 5.3** only (where he works), from the same verified 1.5.0 zip, as
`bl_ext.user_default.anim_auto_offset`. Installed from the file, not from the online repository,
so it stays pinned at the tested 1.5.0 and won't update itself before the December lock-in.
Before/after check of his 5.3 preferences: the add-on is the only change; HIHO's Save to folder,
both tracker env paths, A-pose and the Lock Feet box are identical. Backup of the old preferences:
the session scratchpad (`prefs_backup_53/userpref.blend`). **5.2 LTS (the student mirror) was left
alone.** Not yet seen on screen in the normal Blender window.

## Recording-day guide (first live try: Sat 11/7)

What it's for, in David's words: the moments where "even with floor lock on, something weird
happens," or "a foot or an arm goes too far out of a camera frame and the noise becomes a bit
too much."

**Order:** Record → Process → Spawn Rig → Lock Feet → Bake → (Butterworth smoothing) → push to NLA
→ **fixes last.** Fixes live on the baked animation, so re-running Lock Feet or Bake afterwards
throws them away.

1. **Save a copy first.** Naming is David's call; one idea: a new state tag after SMOOTHED,
   e.g. `..._FIXED.blend`. Never overwrite the BAKED or SMOOTHED file.
2. **Auto Keying OFF** (the record dot in the Timeline). With it on, Offset Editing silently
   does nothing.
3. **NLA Editor: select the baked strip, press Tab.** Without this, nothing happens and the pose
   snaps back on the next frame.
4. **Dope Sheet (or Graph Editor) header: click the Offset Editing button**, then the little arrow
   next to it, and set, **every new file** (the defaults are whole take, no fade):
   - **Affect only selected keyframes: ON**
   - **Window: 30** (half a second at 60 fps; 15 = a quarter second, 60 = a full second)
   - Curve **Sine**, Mode **In & Out**
5. **Select the bad stretch in the Dope Sheet, on the bone's own row** (box-select just the bad
   frames). Select there, not curve-by-curve in the Graph Editor: if only some of a bone's
   rotation curves are selected, only part of the rotation gets applied.
6. **Rotate or move the bone in the viewport.** Scrub to check. Ctrl+Z if it's wrong.
7. **Noisy stretch (limb out of a camera's view)?** Offset moves the limb but keeps the noise,
   because it keeps everything underneath. So first smooth just that stretch (Graph Editor,
   select those keys, Key > Smooth > Butterworth Smooth), then nudge it into place.
8. Click Offset Editing off, then Tab out of the strip. The fix carries into the NLA result.

**Don't:** use it with nothing selected to turn the pelvis across a whole take that turns around
(about 42% of frames go the wrong way). To turn or move a whole performance, transform the rig
object instead.

**Worth noting for the take log:** did Ctrl+Z work cleanly, did dragging feel instant, did the
fade look natural, how long each fix took, and any surprise.

## Not tested

Real mouse drags in the GUI, the header toggle and popover, the interactive "Adjust Easing
Window" button, Ctrl+Z undo (background Blender has no GUI undo stack), a rig bound to a
character mesh, and a fresh bake still on the active action (same code path, not exercised).
