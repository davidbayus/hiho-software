# Bake speed, and Escape: design note (2026-12-02)

**Status (2026-12-02 10:56 PST): stage 1 BUILT as `1.5.15`, stage 2 BUILT as `1.5.16`. 1.5.16 is in the tree and installed on the laptop, both Blenders. Not committed. Stage 3 (Save Out as FBX) is open.**

*Laptop (`Davids-MacBook-Pro`), Fable 5.2 as planner, 10:09 to 10:30 PST. Status: **measured, a scratch prototype
proven equal to today's Bake, stage 1 ordered as build 1.5.15. No add-on code changed by this note.** Evidence
(scripts and results): `SOFTWARE/MEDIA/BAKE_BATCH_2026-12-02/`. It answers the parked to-do in
`DR_BAYUS/SESSION_HANDOFF_2026-12-02_BAKE_ESCAPE_TODO.md`.*

## 1. What David asked

- 2026-11-25, after Bake froze Blender and Escape did nothing: "whenever we start a process, if we press escape, it
  cancels and clears it."
- 2026-12-02, about 09:35, to the rig reel session: what he tests with students is "a corrected version of [HIHO] where
  we can escape out of, we can cancel out, and also the steady hands along with the lock feet". Asked there whether
  the HIHO dev session should start the Escape/cancel fix now: **"Yes, start it now"** (forwarded to this session at
  10:08; he has not yet said it in this session).

## 2. What was measured (build 1.5.14, the TANTRUM take: 60 seconds, 3,600 frames, 63 bones; background Blender 5.3.0)

| Button | How long it holds Blender | Can it be stopped today |
|---|---|---|
| Spawn Rig | 2.6 s | no |
| Steady Hands | 3.4 s | no; Unsteady Hands puts it back |
| Lock Feet | not timed alone; any Cleanup press with both tools on took at most 3.6 s | no; Unlock Feet puts it back |
| **Bake Animation** | **184 s (three minutes)** | **no** |
| **Save Out, FBX** | **133 s (over two minutes)** | **no** |
| Save Out, GLB | 6 s | no |
| Save Out, .blend | under 1 s | no |
| Record | runs with Escape already (`operators/record.py`) | yes |
| Process, Calibrate, the camera steps | run outside Blender with a stop button (per the 08:17 handoff; not re-measured today) | yes |
| Load Take, Send to Character | not measured today | |

## 3. The finding: Bake is not slow, the way it writes keys is

Bake does two things. It **reads** the pose on every frame (0.7 s for the whole take), then it **writes** a key for
every bone on every frame. 1.5.14 writes them one at a time, about 2.3 million calls, and each call makes Blender
re-solve the whole curve so far. That writing is the whole three minutes.

Writing each curve's keys in one batch (the way `core/output_rig.py` already writes the tracking empties) brings the
whole Bake to **about 2 seconds** (read 0.7, split 0.3, write 0.2, the quaternion pass 0.6; the same on 5.3.0 and
5.2.0 LTS).

**It is the same Bake.** A scratch prototype of the batch write was compared with 1.5.14's real Bake, curve by curve
(all 630): key values, both handles, key kind and handle kinds, curve order, the bone groups in the Dope Sheet, the
action's name and slot, the constraints left, the frame the timeline returns to, and the pose the rig shows. **Every
difference is 0.0**, in each of these cases:

- the whole 60 s take (3,600 frames), Blender 5.3.0;
- 300 frames, Blender 5.3.0 and 5.2.0 LTS;
- a rig baked twice;
- two overlapping bakes (frames 1 to 200, then 101 to 300), on 5.3.0 and 5.2.0 LTS;
- the same again with the keyframe Preferences changed (Linear, Vector handles, no curve smoothing).

Two things learned on the way that the build honors:

- Python's `keyframe_insert` ignores the "new keyframe" Preferences (it always makes Bezier keys with Auto Clamped
  handles), and so does a batch `add`. So the batch needs no Preferences handling. The curve-smoothing Preference is
  followed by both.
- A curve that already holds keys (a second bake, a rig keyed by hand) must not be wiped. For those the batch uses
  Blender's own replace-or-insert call without the per-key re-solve, which gave the same curves as 1.5.14.

## 4. The plan, in stages (one change at a time)

**Stage 1 = build 1.5.15: Bake writes its keys in one batch.** One file, `operators/bake_animation.py`. The student
sees the same button, the same result, the same messages; it takes about 2 seconds instead of minutes. Work order:
`BAKE_BATCH_WORK_ORDER_2026-12-02.md`. A new permanent test keeps 1.5.14's own Bake inside the test as the ruler and
demands equal curves from the new one.

**Stage 2, David's call: Escape inside Bake.** How it would work: the button reads the motion in short chunks with
the progress showing; Escape during the reading says "Bake cancelled. Nothing changed." and the rig, constraints,
empties and timeline are exactly as before; only when the reading is done does it write. A script that calls Bake
(the tests do) keeps the direct path. The honest size of the gain after stage 1: on a 60 s take there is about one
second in which Escape could be pressed. It starts to matter on very long takes (a ten-minute take would bake in
about 20 seconds). Command-Z already undoes a finished Bake.

**Stage 3, David's call: Save Out as FBX.** It is the other real freeze (133 s), and it is Blender's own FBX exporter
running as one call, so nothing inside the add-on can interrupt it. Two things can be done, each needing a look
first: tell the student before it starts ("an FBX of a 60 second take takes about two minutes; GLB takes seconds"),
and test the exporter's settings (today it is called with its defaults; whether its "all actions" default is what
costs the time has NOT been measured, and changing it changes what is in the file).

**Left alone:** the 2 to 4 second buttons. Each already has its opposite button, and making them stoppable means
rebuilding them as chunked operators for a wait that short.

## 5. Questions for David

1. With Bake at about 2 seconds, do you still want Escape wired into Bake now (stage 2), or is the speed the fix?
2. Save Out as FBX takes over two minutes on a 60 second take. Look into it next?

## 6. Not checked

- Bake on a character (after Send to Character): the code path is the same operator; the prototype was run on the
  take rig only. The new test covers what the existing tests cover; a character case is worth adding when the
  character tests are next touched.
- The times are from a background Blender. In a window they can differ a little.
- Load Take and Send to Character were not timed.

## 7. Added 10:32 PST: David's answer, and stage 2 proven in a window

**David, about 10:25 PST, in the HIHO dev session, to "is the speed fix enough for today?": "Add Escape too".** Stage 2 is
on, as build 1.5.16, after 1.5.15 is verified. Work order: `BAKE_ESCAPE_WORK_ORDER_2026-12-02.md`.

A scratch prototype of the stage 2 operator (`MEDIA/BAKE_BATCH_2026-12-02/scripts/bake_modal_proto.py`) was run in a
real Blender 5.3.0 window on the whole TANTRUM take, with the key presses sent by Blender's own event simulation
(`bake_modal_drive.py`, results in `results/modal/`):

- **Escape in the middle of the reading** (1,045 and 1,056 of 3,600 frames read in two runs; the timeline was on
  that frame when Escape arrived): afterwards the rig still has its 77 HIHO constraints and no action, no tracking
  empty is hidden, no new action is in the file, the timeline is back on the frame it was on (50), and the panel's
  status line reads "Bake cancelled. Nothing changed."
- **A key pressed while it reads does nothing** (an "A" was sent and never reached the 3D view).
- **Left alone, the bake finishes in about 2.1 seconds** in the window (14 or 15 short chunks), and its curves equal
  1.5.14's Bake exactly, as in section 3.
- **Command-Z after a finished bake** brings the constraints back, removes the baked action and shows the empties.

One thing the test taught: right after Spawn Rig the window's first redraw of the new rig takes a few tenths of a
second, and the first reading chunks wait behind it. It does not affect the result.

**What David will see in 1.5.16:** the same button. While it reads, the bar at the bottom of the window says
"Baking: reading the motion, 40 in 100. Esc cancels." and clicks and keys do nothing (about a second on a 60 second
take). Esc: "Bake cancelled. Nothing changed." in that bar and in the panel's status line. The tooltip gains one
sentence: "Esc cancels while it reads the motion". Once the reading is done the writing takes about a second and
cannot be stopped; Command-Z undoes it.

**After 1.5.16, by David's rule ("whenever we start a process, if we press escape, it cancels"):** Record and Bake
answer to Escape. Process, Calibrate and the camera steps have their stop button but no Escape key yet. Save Out as
FBX cannot be stopped at all (stage 3). Each is its own small design.
