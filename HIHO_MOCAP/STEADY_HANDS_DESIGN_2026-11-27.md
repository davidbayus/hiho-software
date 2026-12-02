# Steady Hands: Design Note (2026-11-27)

**Status (2026-12-02 09:09 PST): BUILT in `1.5.14`, see `STEADY_HANDS_WORK_ORDER_2026-11-27.md` (sections 9 and 10 of this note are what was built). Installed on the laptop, both Blenders. Not committed.**

*iMac, Opus 5.5 session, 14:05 PST. Status: **DESIGN + WORKING PROTOTYPE, no add-on code changed.** The prototype is a
scratch script run on the four FreeMoCap 2.0 takes through the add-on's own loader and rig; it is evidence for this
note, not the build. Next: Fable reviews this note as planner and writes the work order (coding split), then a build,
Fable's check, and David's eye. Research behind it: `HAND_NOISE_FALLBACK_RESEARCH_2026-11-27.md`. Pictures, clips,
numbers and scripts: `SOFTWARE/MEDIA/HAND_NOISE_2026-11-27/STEADY_HANDS_PROTOTYPE/`.*

***Reviewed by Fable 5.2 as planner, 2026-11-27 14:44 PST: PASS WITH FIXES. Read section 9 before building: where it
disagrees with sections 2 to 7, section 9 and `STEADY_HANDS_WORK_ORDER_2026-11-27.md` win. Lines changed by the review
inside sections 3, 5 and 7 are marked "(review)".***

## 1. What David asked for (his words)

At frame 1276 of the TANTRUM take: fingers "like you stuck your hand in a blender". He wants "at the very least ...
keep the fingers straight. Let's keep the shape of the hand together." Decided the same afternoon: "definitely steady
hands, and student track ... let's put this as top priority, and also ... for studio work as well. This is important."
Also: "Our overall spatial accuracy of the animations is great. It's just the feet on the floor and the angles of the
fingers." (Feet: the Lock Feet review runs in its own session.)

## 2. What a student sees (proposal)

One button in the panel's **Cleanup** slot, beside Lock Feet, after Spawn Rig and before Bake: **Steady Hands**. Like
Lock Feet it works on the tracking points (the empties), so the live rig shows the result at once and Bake writes it
onto the bones. Once pressed, the slot offers **Unsteady Hands** to flip back for comparison (the A/B toggle Lock Feet
already uses). It takes a few seconds on a 60-second take. Nothing on disk changes; Load Take always brings the raw take
back. Whether it should run by itself at Spawn Rig is question 1 below.

## 3. How it works, in plain words

1. **The palm is a rigid plate.** Wrist, thumb base and the four knuckles keep the take's own palm shape every frame;
   only the plate's turn changes. The knuckles may still shift up to 1 cm from the plate (a real palm cups a little).
2. **Each finger is reduced to a few numbers:** how far it bends at the knuckle, how far it curls at the middle joint
   (never backward), and which way it points (its bending plane, kept within 35 degrees of the knuckle line). The
   fingertip joint always bends two-thirds as much as the middle joint (the classic finger rule). A finger built from
   those numbers can never zigzag, bend sideways at a middle joint, or fold backward. (review) It can still cross a
   neighbour: measured after steadying on up to 2.4 frames in 100, against up to 14.5 before (section 9.3).
3. **The thumb** keeps its base bone inside a 40-degree cone around its usual direction, and bends its two outer
   joints in its own plane, kept within 35 degrees of its usual plane.
4. **Each frame, each finger is fitted to what the cameras gave.** When the fit is close (the finger looks like a
   finger), the fitted finger is used: on clean frames it lands within about 1.5 mm of the raw points. When the fit is
   far off (more than 10 mm), or the raw finger bends backward past 60 degrees, or the palm itself is off by more than
   20 mm, that finger's frame is **untrusted**; three or more untrusted fingers make the whole hand untrusted (a
   blurred hand). Untrusted stretches are widened by 2 frames each side (blur starts before it shows).
5. **Untrusted stretches are bridged.** The take is finished, so the good hand before and the good hand after are both
   known. Up to half a second: the hand blends smoothly from one to the other. Longer: it eases (0.2 s) into a hand
   whose closing follows the take's **open/closed reading** (how far the raw fingertips sit from the wrist, smoothed),
   which survives the noise: from relaxed (reading 1.6 or more) to a fist (1.0 or less), then eases back out. This is
   why the TANTRUM fists stay fists. The relaxed hand is the 1.5.12 standard hand's idea (slight curl).
6. **Light smoothing** (a sixtieth of a second) on those numbers, then the hand is rebuilt with **the same bone lengths**, so the
   rig, its rest pose and Bake are untouched. The body's three hand points and the hand's middle point (which aim the
   hand bone) are rewritten to match.

## 4. What the prototype showed

Four FreeMoCap 2.0 takes, both hands, numbers from `proto_results.json` (final version):

| Take | Fingers bent back past 60 deg, before -> after | Frames where any finger was bridged | Clean frames moved (median) | Fingertip shake, mm per frame, before -> after |
|---|---|---|---|---|
| 11-16 ring test | 8 / 6 % -> 0 / 0 % | 33 / 31 % | 1.4 / 1.7 mm | 3.9 -> 2.8 / 4.2 -> 3.1 |
| 11-18 15-46 | 6.5 / 6.6 % -> 0 / 0 % | 21 / 45 % | 1.3 / 1.6 mm | 2.8 -> 2.2 / 4.0 -> 2.9 |
| 11-18 16-02 (cleanest) | 0.1 / 0.2 % -> 0 / 0 % | **1 / 14 %** | 1.2 / 1.4 mm | 1.7 -> 1.5 / 2.5 -> 2.3 |
| **TANTRUM** | **25 / 25 % -> 0 / 0 %** | 70 / 68 % | 2.4 / 2.0 mm | **9.5 -> 3.1 / 9.0 -> 2.9** |

(right / left hand.) "Bridged" counts a frame if any one finger was bridged, widened by 2 frames each side, so it
reads high; per finger it is 0 to 29 % on the calm takes and about 50 % on TANTRUM (a deliberately violent take).

**Worst fingertip jump between two frames (relative to the palm), TANTRUM:** before up to 18 to 20 cm (a fingertip
teleporting); after at most 3 to 4 cm anywhere in the take, 1.6 cm in the clip's two seconds.

**Pictures** (`STEADY_HANDS_RIGHT_BEFORE_AFTER.png`, `..._LEFT_...`; real Blender viewport, the add-on's own Spawn Rig
steps, rig 1.5.12, same view per column): the clean frame 126 is unchanged; at 1266 the tangle becomes a hand closing
evenly; at 1276 the right hand's knot becomes a **closed fist with the thumb across, matching all three cameras that
show it**. The left hand at 1276 becomes a half-closed hand; no camera shows the real left hand there.

**Clip** (`STEADY_HANDS_CLIP_RIGHT_realspeed.mp4` and `_quarterspeed.mp4`): the right hand, frames 1216 to 1335, the
camera riding on the hand, before and after side by side.

Getting there took four versions; the first was too eager (it held a relaxed open hand through most of TANTRUM, open
during a punch). What fixed it: the open/closed reading for long stretches; counting only backward bends as broken
(small sideways kinks are everyday wobble that the finger model removes anyway); each finger's own bending plane and a
little knuckle slack (with those, the two-thirds rule fits every finger to 1 to 2 mm on clean frames, `diag_index.py`).

## 5. Settings (prototype values, for Fable to check)

| Setting | Value | Why |
|---|---|---|
| Palm untrusted | plate off by more than 20 mm | calm takes: 90 % of frames under 13 mm |
| Finger untrusted | fit off by more than 10 mm, or a joint bent back past 60 deg | (review) a typical frame fits to 1 to 2 mm on every take; on the cleanest hand 99 frames in 100 fit under 9 mm, so 10 mm leaves a clean hand alone, and 8 mm already starts bridging clean frames (section 9.1). The noisier calm takes have a long tail (worst tenth of index frames above 12 to 22 mm): that tail is what gets bridged. No real finger folds back 60 deg |
| Whole hand untrusted | 3 or more fingers untrusted | a blurred hand |
| Widening | (review) a thirtieth of a second each side (2 frames at 60 fps, 1 at 30) | blur begins before the shape breaks |
| Bridge | up to 0.5 s | most broken stretches are an eighth of a second |
| Longer stretch | ease 0.2 s to open/closed-driven curl | relaxed at reading 1.6+, fist at 1.0- |
| Knuckle slack | 10 mm | knuckles sit 1 to 8 mm (median) off the plate on real takes, most for index and pinky |
| Finger plane limit | 35 deg from the knuckle line | (review) kept as built. It is loose on one side and tight on the other (each finger's usual plane sits 3 to 23 deg off the knuckle line); re-centring it was measured and NOT adopted (section 9.4) |
| Thumb base cone | 40 deg | |
| Fingertip joint | 2/3 of the middle joint | Lin et al. via Neff and Seidel 2006 |
| Smoothing | Gaussian, (review) a sixtieth of a second | removes the fit's stair-steps only |
| (review) Palm vs forearm | a palm bent more than 100 deg from the forearm is untrusted | no wrist bends past about a right angle; found on 0.2 to 3.8 frames in 100 as recorded (section 9.2, F5) |
| (review) Untracked hand | hand wrist more than 1 mm off the body wrist = not tracked on that frame | the loader puts them on the same spot on every tracked frame (measured 0.0 mm on all four takes) |

All of these are in seconds or millimetres, never frame counts. (review) The smoothing and the widening were frame
counts in the prototype; the reference states them in seconds and was checked on a 30 fps copy of two takes
(section 9.2, F2).

## 6. Known limits

- **Fingers lose independence they rarely had at this resolution:** the fingertip joint always follows the middle
  joint, and the palm does not cup beyond the 1 cm slack. Real gestures that break the two-thirds rule (a hooked
  fingertip, a "claw") will be softened. Needs a finger-gesture take to measure (question 2).
- **Long blurred stretches are invented**, from the open/closed reading. Plausible, not true. In the studio track the
  invented hand could come from David's own hand shapes instead (research note, level C).
- **The thumb fits worse than the fingers** (1.2 to 3.7 mm typical, long tail on TANTRUM).
- **It cannot know where the hand is**, only its shape: wrist and palm direction still come from the body tracker.

## 7. Must be designed before code (for Fable)

- **(review: DECIDED, one shared store, section 9.6.)** **Lock Feet's undo store holds every tracking point.** Re-pressing Lock Feet, or Unlock Feet, puts back all points
  from its store, so it would silently undo Steady Hands (and the reverse). The two tools need separate stores (each
  holding only the points it changes) or one shared A/B system. The Lock Feet review session should hear this.
- Where the module lives (proposed: `core/steady_hands.py`, pure numpy like `core/foot_locking.py`, plus
  `operators/steady_hands.py`); the headless tests (the four takes above with must-hold numbers that are verified on
  the build: backward bends 0, clean-take movement under 2 mm median, worst jump under 5 cm); and the student-path test.
- Version number: next free after 1.5.12 (the iMac has 1.5.12 installed, the laptop 1.5.11, neither committed).

## 8. Questions for David

1. **Button or automatic?** A Steady Hands button in Cleanup (like Lock Feet), or run it by itself at Spawn Rig with
   Unsteady Hands to compare? Finger noise is on every take, which argues for automatic.
2. **A finger test take**, when convenient: hands in view of several cameras, slowly then fast: count one to five,
   point, fist, spread, thumbs up, claw, hands near the face. It shows what real finger detail Steady Hands keeps.
3. Long broken stretches **follow open/closed** (relaxed to fist): OK as the fallback? (Section 3, step 5.)
4. The sharper tracker test (RTMW 384x288): park until Steady Hands is built?

## Sources

See `HAND_NOISE_FALLBACK_RESEARCH_2026-11-27.md` (finger coupling: Neff and Seidel 2006; hand synergies: Santello et
al. 1998).


---

## 9. Fable review (2026-11-27 14:44 PST, iMac, Fable 5.2 as planner)

**Verdict: PASS WITH FIXES.** The idea is sound, the prototype's table is real, and the pictures show what the note
says they show. Eight things must change before it is add-on code (9.2), five statements in this note were wrong and
are corrected (9.3), and the Cleanup slot gets one shared store (9.6). No add-on code was changed by the review,
nothing was installed or committed, and David's open Blender file was not touched. Every fix was first switched on in
a scratch **reference** copy of the prototype and measured on the four takes, one fix at a time. The build ports that
reference; it does not re-derive it.

Evidence, all in `SOFTWARE/MEDIA/HAND_NOISE_2026-11-27/STEADY_HANDS_REVIEW/`: `scripts/steady_ref.py` (the reference,
378 lines, pure numpy; it imports its unchanged helpers from `steady_proto.py` beside it), `scripts/ref_run.py` and
`ref_results.json` (the reference's numbers and edge cases), `scripts/compare.py` and `compare_results.json` (each fix
switched on in turn), `scripts/probe1.py` to `probe5.py` (the checks below), `scripts/cleanup_baseline.py` and
`baseline_53.json` (what Lock Feet and Unlock Feet do today, as fingerprints), `pictures/` (before, prototype and
reference side by side at David's three frames).

### 9.1 What was checked and holds

- **The table in section 4 is exact.** `proto_run.py` was re-run in Blender 5.3 background; its output equals the
  saved `proto_results.json` value for value. The jump numbers hold too: on TANTRUM the worst fingertip jump between
  two frames is 19.5 and 18.2 cm before, 4.0 and 2.9 cm after, 1.6 cm inside the clip's two seconds.
- **The palm fit is right.** Wrist pinned, a true turn (never a mirror image), fitted to the take's own palm shape.
  The loader's own turn is a true turn as well, so left and right hands are never flipped by the pipeline.
- **Left and right signs are right.** "Toward the palm" comes out as the same side on all eight hands as anatomy says
  (right hand: one side of the plate, left hand: the other), with 93 to 100 fingertip readings in 100 agreeing.
- **Each finger's plane, the 2/3 fingertip rule, the thumb's cone and plane, and the rebuild** do what section 3 says.
  Finger bone lengths after steadying are exact (0.0 mm off on every finger bone of every take).
- **The two trust limits are well placed.** Finger limit tried at 6, 8, 10, 12 and 15 mm, palm limit at 15, 20 and
  25 mm: the result changes slowly everywhere, and 10 mm is the lowest value that leaves the cleanest hand alone
  (bridged index frames there: 8 in 100 at 6 mm, 3 at 8 mm, under half a frame at 10 mm).
- **Lock Feet and Steady Hands do not care about order.** Lock Feet only lifts or lowers a whole hand; steadying a
  lifted hand and lifting a steadied hand give the same points (difference 0.0 mm). This is what makes one shared
  store simple (9.6).
- **Running it twice is harmless** (second pass bridges nothing; fingertips move 0.4 mm on the cleanest hand).
- The empties hold exactly what the loader returns (0.0 mm apart), so numbers taken from the loader are numbers for
  the button.

### 9.2 Fixes the build must make (all measured on the reference)

| # | What was wrong in the prototype | Evidence | The fix (in the reference) |
|---|---|---|---|
| F1 | **Which side is the palm was decided by a vote** of the take's own fingertips. Right on these eight hands, but a hand held flat all take would be a coin toss, and a wrong answer makes every fallback fist curl backward. | `probe1.py`, block C | The side comes from the hand's name (right or left). The vote stays only as a warning line: if it disagrees, the hand may be labelled the wrong way round. Called with the wrong name on purpose, the reference reports it. |
| F2 | **Two settings were frame counts** (widening 2 frames, smoothing 1 frame). On a 30 fps copy of two takes that bridged 16.5 and 59 frames in 100 where the 60 fps original bridged 14 and 50.5. | `probe3.py`, fps test | Everything in seconds. Same test on the reference: 21.1 against 21.5, and 69.0 against 69.6. At 60 fps nothing changes. |
| F3 | **Frames where the hand was not tracked.** The four takes have none (0 untracked frames, body and hands), so the prototype never met one: a not-a-number frame crashes it, and a frozen hand (what the tracking points hold when tracking drops: the hand stays behind in the room while the arm moves on) passes as a perfect hand. | `probe3.py` edge cases; `ref_run.py` | The hand is anchored on the body's wrist point. A frame is "not tracked" when the hand's own wrist point sits more than 1 mm off the body's wrist (0.0 mm on every tracked frame of all four takes). Untracked stretches are bridged like any other and ride with the arm. Test with a hand frozen for half a second: fingertips left up to 31 cm behind as recorded, bridged back onto the arm after. Non-finite input never reaches the fit. A hand that was never tracked is skipped with a plain message. |
| F4 | **A hand or finger that is bad for the whole take** was left as its raw frame-by-frame fit: on a hand of pure noise the fingertips still jumped 22 cm. | `probe3.py` edge cases | A finger with no trusted frame takes the open/closed fallback for the whole take (worst jump then 0.9 cm). A hand whose palm is never trusted is left exactly as recorded and the button says so. |
| F5 | **A lost palm was blended in the room, not on the arm**, and nothing checked the palm against the forearm. Steadied hands still bent back along the forearm (up to 143 to 168 deg), and on the 11-16 right hand the share of frames with the wrist bent past a right angle went UP, from 0.7 to 1.3 in 100. | `probe2.py`, block H; `compare.py` A, B, C | (a) Through a lost stretch the palm rides with the forearm: each trusted end is carried along by the forearm's own swing and the two are cross-faded. (b) A palm bent more than 100 deg from the forearm is untrusted. Wrist past a right angle, before and after, per 100 frames: 0.7 to 0.1, 0.4 to 0, 1.2 to 0, 0.2 to 0.1, 0 and 0 on the cleanest take, 1.3 to 0, 3.8 to 0.2. No finger number moved. |
| F6 | The returned palm turn belonged to the plate of one round earlier (up to 0.26 deg apart), and the palm's five spokes came out up to 1.2 mm short of the rig's bones. | `probe1.py`, blocks D and E | One last fit after the plate is final; spokes held at their exact length. Every bone length after steadying is now exact, palm included. |
| F7 | The note says the body's three hand points and the hand's middle point "are rewritten to match"; only the picture scripts did it, at the knuckles' own distance. | `steady_gui.py` | `aim_points()` in the reference: index, pinky and thumb go to the steadied knuckles; the hand's middle point keeps the hand bone's own length and takes the steadied direction. On a typical frame the hand bone turns 0.5 to 2.4 deg from where the raw point aimed it. |
| F8 | Lock Feet's store would silently undo Steady Hands, and the reverse (section 7, Lock Feet review 4.9). | `cleanup_baseline.py`: Lock Feet rewrites all 81 points, 44 of them hand points | One shared store, section 9.6. |

### 9.3 Statements in this note that were wrong (corrected in place where marked)

1. **"Can never cross a neighbour."** It can. Neighbouring fingers pass each other by more than 8 mm on up to 2.4
   frames in 100 after steadying (up to 14.5 before). On frames where every finger is fitted it is at most 0.6.
2. **"Calm takes fit ... worst 10 % under 7 mm."** True for the cleanest hand only. On the other calm takes the worst
   tenth of index-finger frames sits above 12 to 22 mm.
3. **"Same bone lengths."** Exact for the finger bones; the palm was up to 1.2 mm off (F6).
4. **The research note's gate, "calm takes must come through nearly untouched", is not met, and the note did not say
   so.** One finger or more is bridged on 21 to 45 frames in 100 of the two ordinary calm takes (1 and 14 on the
   cleanest take). Most of that is short bridges between two good neighbours; the invented part (the open/closed
   fallback) is 7 to 17 frames in 100 on those takes, 0 on the cleanest, 32 to 41 on TANTRUM. What stays true: frames
   that are kept move 1.2 to 1.7 mm.
5. **What the clip shows.** In the clip's two seconds nearly every frame of the right hand is a bridge or the
   fallback (`probe4.py`). David is judging the invented hand there, which is the right thing to judge for question
   3, but it is not a cleaned-up recording.

Also: the 35 deg plane limit had no reason given. Measured, it is the main cause of "fit only" flags on calm takes
(36 to 76 in 100 of them), because each finger's usual bending plane sits 3 to 23 deg off the knuckle line (index 13
to 23, pinky 6 to 17), so the limit is tight on one side and loose on the other. See 9.4 for why it stays.

### 9.4 Measured and NOT adopted (kept out of this build on purpose)

- **Centring each finger's plane limit on that finger's own usual plane** (`compare.py` D, E, F; `probe5.py`). It does
  what it should on clean hands (bridged frames on the cleanest left hand 14 to 8 in 100; clean index frames hitting
  the limit 8 to 0), and the fallback hand stops fanning its fingers apart. But neighbouring fingers then cross more
  on the noisy takes (TANTRUM right 0.8 to 4.6 frames in 100 at 35 deg, 4.7 at 30, 2.5 at 25), mostly on frames where
  one finger is on the fallback and its neighbour is not. One change at a time: not in this build. It is the first
  thing to revisit after David's finger test take.
- **A calibrated open/closed mapping.** The fallback hand reads a little more closed than the reading that drives it
  (at frame 1276: reading 1.04, the steadied fist 0.80). That offset is what makes the blurred fist come out as a
  fist, and it was set by eye against the cameras at one frame. Left alone; the finger test take should check it.
- **Smoother bridges** (ease instead of a straight blend) and **a palm turn-speed test** (a trusted palm can still
  snap up to 48 to 83 deg in one frame on the noisy takes): candidates, not built.

### 9.5 The pictures and the clip (image protocol: one hand per image, described before judged)

Six pairs in `STEADY_HANDS_PROTOTYPE/shots/`, each viewed alone at full size, before then after, same view.

- **Frame 126, both hands (clean).** Before: an open hand, palm fan regular, fingers slightly curled. After: the same
  hand; the thumb's first joint sits 3 to 5 mm away. Unchanged for the eye.
- **Frame 1266, right.** Before: the palm fan pulled wide to the pinky side; two fingers folded back on themselves,
  one crossed into an X, one pointing down from its knuckle. After: a regular fan; all four fingers rise from the
  knuckle and curl back the same way; thumb as before. A hand closing. Clear gain.
- **Frame 1276, right (David's frame).** Before: a knot (one finger looped into a tall triangle, two crossed, the
  thumb bent across at a right angle). After: four fingers folded evenly over the palm, tips lying back toward the
  wrist, thumb up along the index side with its tip turned across: a closed fist. Clear gain, and it is what the
  cameras show.
- **Frame 1266, left.** Before: three broken fingers (two fingertips hooked sideways at a right angle, one finger
  folded into a V). After: every finger curls the right way, **but the index and middle fingers lean about 30 deg
  toward the pinky side and the index fingertip lands on the middle knuckle.** Better, not clean: this is the plane
  limit letting fingers sweep sideways (9.4).
- **Frame 1276, left.** Before: three knuckles bunched together, fingers swept sideways, tips every which way. After:
  a regular half-closed hand on the fallback. **Its fingers fan apart along the palm's rays** (the pinky leans about
  30 deg from the middle finger), wider than a relaxed hand. It keeps the shape of the hand together; it reads a
  little like a claw. No camera shows the real left hand there.
- **Clip (right hand, 120 frames, stills of the "after" half in sets of four, plus the frame-by-frame states).** No
  tangle, no backward fold and no pop over 1.6 cm in any sampled frame; the hand reads as one hand throughout. Two
  things David may see: the fingers sweep sideways together for a moment around frames 1300 to 1306 (fitted frames at
  the plane limit), and the palm widens and narrows slightly (the knuckle slack).

The reference changes these frames by at most 1 mm on the left hand and 0.4, 15.6 and 3.5 mm on the right hand at
126, 1266 and 1276 (`pictures/stick_*.png`), so what David is looking at stays a fair picture of what gets built.
His eye is the final word on the look; the two weaknesses above are for him to accept or not.

### 9.6 Cleanup slot: one shared store (decision)

**Decided: one shared store for the slot, not two.** Reason, measured: Lock Feet with its defaults rewrites all 81
tracking points on all four takes, 44 of them hand points, so two stores can never be safe. Design (details and the
exact build steps are in the work order):

- The slot keeps ONE copy of the take as it stood when the first Cleanup tool ran (in memory, per take, as today).
- Each tool is a step that is either on (with its settings) or off. Every press starts again from the copy, runs the
  steps that are on in a fixed order (**feet, then hands**) and writes the result once. Turning one off is "run again
  without it". Both off gives the take back exactly.
- Before any press acts, the store checks what is really on the tracking points, by fingerprint, against every result
  it has written this session. That is how it stays right after Undo, Redo, the redo panel and a fresh Spawn Rig.
  Points it does not recognise (edited by hand, or a new Blender session) become a new copy with everything off,
  which is what Lock Feet does today.
- Spawn Rig forgets the store for its take, so the slot never offers "Unlock" on a freshly spawned take.
- **Lock Feet's behaviour does not change.** Proof asked of the build: the fingerprints in `baseline_53.json`
  (lock, unlock, a second unlock refused, lock with another dial, lock again) must come out the same after the change.
  Two corners do change, both today's small errors: after Spawn Rig the slot shows Lock Feet instead of a stale
  Unlock Feet, and a lock that finds no plants leaves the slot on Lock Feet.

### 9.7 The reference's numbers (what the build must reproduce)

Reference = prototype + F1 to F7, default settings, 60 fps, right / left hand, from `ref_results.json`.

| Take | Fingers bent back past 60 deg, before -> after | Frames with any finger bridged | of which on the fallback | Kept frames moved (median) | Fingertip shake, mm per frame | Worst fingertip jump after | Wrist past a right angle, before -> after |
|---|---|---|---|---|---|---|---|
| 11-16 | 8.3 / 5.8 % -> 0 / 0 | 32.8 / 31.2 % | 17.4 / 7.1 % | 1.38 / 1.67 mm | 3.85 -> 2.78 / 4.17 -> 3.05 | 22.4 / 25.0 mm | 0.72 -> 0.11 / 0.42 -> 0 % |
| 11-18 15-46 | 6.5 / 6.6 % -> 0 / 0 | 21.5 / 44.6 % | 8.5 / 11.0 % | 1.28 / 1.65 mm | 2.80 -> 2.16 / 4.01 -> 2.91 | 33.3 / 19.8 mm | 1.22 -> 0 / 0.22 -> 0.08 % |
| 11-18 16-02 | 0.1 / 0.2 % -> 0 / 0 | 0.9 / 14.1 % | 0 / 0 % | 1.22 / 1.36 mm | 1.71 -> 1.54 / 2.53 -> 2.26 | 9.5 / 16.2 mm | 0 -> 0 / 0 -> 0 % |
| TANTRUM | 24.6 / 25.4 % -> 0 / 0 | 69.6 / 67.6 % | 32.1 / 40.8 % | 2.38 / 1.98 mm | 9.54 -> 3.10 / 9.00 -> 2.89 | 40.1 / 28.5 mm | 1.33 -> 0 / 3.83 -> 0.19 % |

On every hand: bone lengths exact (0.0 mm), the wrist does not move (0.0 mm), no untracked frame, the palm-side vote
agrees. The same run on Blender 5.2.0 LTS gives the same file, fingerprints included.

### 9.8 What David needs to answer (plain version in the handoff)

The build cannot start until he has (1) looked at the clip and said the fallback hand is acceptable (his question 3),
and (2) said whether Steady Hands is a button or runs by itself at Spawn Rig, and, if a button, whether students see
it without ticking a box (the Cleanup slot is hidden behind the "Lock Feet (cleanup)" checkbox today). The finger
test take (question 2) and the sharper tracker test (question 4) do not block the build.


## 10. David's answers (2026-11-27 21:36 PST, on the question card)

- Fallback in long blurry stretches (section 9.8 (1)): **"Yes, build it"**, as in the clip and the preview. (Earlier, 14:25: "The hands, like, that fix is really great.")
- Button or automatic: **"Button in Cleanup"** (Fable's recommendation), with Unsteady Hands to compare.
- Who sees it: **"Both always shown"**: Lock Feet and Steady Hands visible to everyone without ticking the "Lock Feet (cleanup)" checkbox.
- Order: the Lock Feet ankle fix builds first as 1.5.13; **Steady Hands takes 1.5.14**.
- Not blocking (from section 8): the finger test take and the sharper tracker test.
