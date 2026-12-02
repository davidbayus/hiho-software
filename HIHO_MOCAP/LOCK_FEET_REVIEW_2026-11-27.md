# Lock Feet: review and proposed improvements (2026-11-27, iMac)

**Status (2026-11-27 21:41 PST): Rank 1 built in `1.5.13`: `ANKLE_BEST_FIT_DESIGN_2026-11-27.md`. Not installed, not committed.**

**Status (2026-12-02 09:09 PST): The gate, one shared Cleanup store, built in `1.5.14` (`operators/cleanup.py`); Lock Feet's own behaviour unchanged (fingerprints equal before and after).**

**What this is.** A review of HIHO MOCAP's Lock Feet cleanup (the optional "Cleanup" slot, behind the "Lock Feet
(cleanup)" checkbox), measured on the four FreeMoCap 2.0 takes of November, plus a survey of how other foot-locking
setups work, and a ranked list of improvements. **Research and design input only: no add-on code was changed, nothing
was installed, nothing was committed** (this is the iMac; its `SOFTWARE/.git` is broken). Any code change goes to Fable
as planner first, then a work order, per the coding split.

David's ask (2026-11-27): "we should also look at the lock feet as well. It has been working, but as I get deeper
into the details, it does look like we could maybe make improvements on it ... Our overall spatial accuracy of the
animations is great. It's just the feet on the floor and the angles of the fingers."

Pictures, scripts and every number: `SOFTWARE/MEDIA/LOCK_FEET_REVIEW_2026-11-27/`. The survey with all its sources:
`SOFTWARE/MEDIA/LOCK_FEET_REVIEW_2026-11-27/LOCK_FEET_SURVEY_2026-11-27.md`.

---

## 1. The short version

1. **Lock Feet does its main job: it puts planted feet on the floor.** As recorded, a planted toe or heel is more than
   1 cm off Blender's floor most of the time (64 to 79 frames in every 100); after Lock Feet that drops to about 7 to
   21 in 100, and no foot goes through the floor any more.
2. **It has a real bug, and the bug is ours, not upstream's.** When it re-places the ankle after moving the heel and
   toe, it sometimes picks the *worst* fitting height instead of the best one (the ankle gets pushed down onto the
   floor). On the 11-16 crouch take and on TANTRUM this happens on about 1 frame in 8 of the frames it touches, and on
   the TA's take about 1 in 60. Because Lock Feet moves the knee, hip and whole body with the ankle, that one wrong
   answer makes **the leg and the body drop about 5 cm for a frame and pop back up**, and tips the foot by up to 20
   degrees. This is the "exact ankle solve" HIHO added on 2026-08-11 (design deviation g); it never checks that the
   answer it keeps is the best fit. Fixing that check alone removes most of the jumps and nearly all of the foot-angle
   damage.
3. **It moves the whole body to pay for the feet.** Its "Knees absorb" dial does not bend the knee: it slides the
   whole leg up or down, hip included, and "Steady the body" carries that to the head and hands. Result: the body bobs
   (1 frame in 20 moves 2 to 3 cm or more, up to 6.5 cm) and **the pelvis tips sideways by 8 to 12 degrees on 1 frame
   in 20** (up to 18 to 25 degrees), because only one hip is moved at a time.
4. **It does not stop sideways sliding at all.** It only changes height. A planted toe or heel on the rig still
   wanders about 0.6 to 0.7 cm in a typical plant and 1.2 to 1.8 cm in the worst tenth of plants. Every other
   foot-locking setup we found holds the position, not just the height (Kovar 2002, Cascadeur, Foot Flow, Foot Lock,
   UnderPressure). **This is the biggest gap against other setups, and probably the main thing David is seeing.**
5. **The floor itself is a little tilted and a little low** (0.7 to 3.5 degrees; the floor the feet show sits up to
   1.2 cm under Blender's floor on average). Load Take decides "where the floor is" from the four foot points of one
   single still frame. On TANTRUM, across the 65 cm of floor used most, the real floor runs from 2.5 cm under Blender's
   floor to 1.4 cm above it. A fixed 2 cm "touching" line can't be right everywhere on a tilted floor: it misses some
   real plants and holds some feet that are still moving.
6. **The ease in and out starts from the 2 cm line, not from where the foot is**, so the heel lands late (it floats
   typically 0.7 to 2.6 cm above where the cameras saw it during the first 1/6 second of a plant) and lifts early.
7. **TANTRUM (fast, violent) shows the same failures, not new ones.** Plants are shorter, the floor tilt is the
   largest of the four takes, and the ankle bug hits often. Speed itself did not add a new kind of failure.
8. **The treadmill take is a special case**: on the belt the feet walk about 9 to 10 cm above the floor (the deck), so
   Lock Feet does nothing there, which is right; sideways holding must never be used on a belt.
9. **Its undo store holds every tracking point, not just the feet.** Unlock Feet, or pressing Lock Feet a second time,
   puts all 81 points back as recorded, fingers included, so it would silently undo the planned Steady Hands cleanup
   (and the reverse). Recommendation: one shared store for the whole Cleanup slot that rebuilds from the take as
   recorded, running the switched-on tools in a fixed order (section 7).

**Proposed order** (section 6): fix the ankle answer first (small, safe, both tracks); then stop moving the body
(the leg bends instead); then hold the planted foot sideways; then find plants by "low AND still" with a correction
that starts from where the foot really is; level the floor from the take's own footsteps at Load Take. Toe roll later.

---

## 2. How it was measured

- **The add-on's own path.** A scratch Blender 5.2 LTS (`--background --factory-startup`, not David's open file,
  nothing saved) imported HIHO MOCAP from the tree (1.5.12 on disk), ran the real **Spawn Rig** operator (what Load
  Take calls), read the tracking dots exactly the way Lock Feet reads them, sampled the rig's leg bones on all 3,600
  frames, ran the real **Lock Feet** button with its default dials, and sampled everything again.
  Script: `scripts/run_lockfeet.py`.
- **The four takes** (all 60 s at 60 fps, RTMPose): `2026-11-16_16-01-48` (David, crouched the whole take: cameras too
  low), `2026-11-18_15-46-32` (the TA, walking about the ring), `2026-11-18_16-02-38` (treadmill; loaded the way David
  salvaged it on 11-19, stand-up frame 85, because the default load leans 18 degrees), `2026-11-25_15-19-23` (TANTRUM,
  deliberately violent). The treadmill take had been evicted to iCloud and was downloaded back first.
- **What a character would show.** Foot numbers are read on the rig's own toe and heel tips (bone ends), not on the
  tracking dots. A copy of the rig's leg chain in numpy (`chain()` in `scripts/standin_variants.py`) was checked
  against the real rig sampled in Blender: it matches within 1.4 to 2 mm on three takes and 8 mm on the TA's.
- **"Planted" for judging** (the ruler, not Lock Feet's own rule): a toe or heel moving slower than 15 cm per second,
  within 4 cm of the take's own floor, for at least 0.15 s. The same frames are judged for every version.
- **Correction (Fable, 11-27 14:25):** the stand-in's `solve_best` tests "is this a valley" with a factor of 6 where
  the true factor is 3. On these four takes it changes nothing: Fable's fix measured through the real button gives the
  same knee-jump counts (116 / 41 / 38). The script is kept as it was, as the record of how these numbers were made.
- **The stand-in.** To put numbers on the proposals, `scripts/standin_variants.py` is a numpy copy of each idea. It is
  NOT add-on code. Its "today" version gives back the real button's result on every heel and toe frame exactly (all four
  takes, both feet), and the ankle on all but 0 to 14 frames per foot (of 3,600), where a tiny rounding difference
  flips the ankle between its two answers 5 to 6 cm apart (the same bug, seen from outside).
- Numbers in short: "1 frame in 20 is at least X" means 95 of 100 frames are below X. "Worst tenth" means the
  biggest 10 of every 100. All distances in cm.
- The 1.5.12 rest stance does not touch any of this: Lock Feet edits the tracking dots, and a posed foot follows the
  dots; the new stance only changes the rest pose.

---

## 3. What works

- **Feet go to the floor.** Planted toes and heels on the rig more than 1 cm off the floor: as recorded 64 to 79 in
  100 frames; after Lock Feet 7 (crouch), 21 (the TA), 9 (TANTRUM). Planted rig toe tips end within 5 mm of the floor
  on 98 to 100 of 100 held frames.
- **Nothing goes through the floor after it** (0 frames below Blender's floor on all four takes; as recorded the toes
  were under it 34 to 61 frames in 100).
- **It finds plants on every take**: 92 (crouch), 129 (the TA), 137 (TANTRUM) plants; 7 on the treadmill take, only in
  the first seconds standing on the real floor.
- **Fast and safe**: the whole headless run, Spawn Rig included, took about 5 s per 60 s take; frame numbers untouched, Unlock gives back the take exactly
  (08-12 test, 13 of 13), the take on disk is never touched.
- **The knee bend itself never changes** (by design: the whole leg moves as one), so knees never fold wrong.

---

## 4. What fails, with numbers and pictures

### 4.1 The ankle answer flips (a bug in HIHO's own solve)

After the heel and toe are put on the floor, the ankle height is re-solved so the foot keeps its length. The equation
has two answers: a best fit (a valley) and a worst fit (a hilltop, where the ankle sits flat on the floor with the heel
and toe). Today's code keeps "the answer nearest the ankle's current height" without checking which kind it is
(`core/foot_locking.py`, `_solve_ankle_z`). When the recorded ankle is low (it often is, because the floor is low),
the hilltop is nearer, and it wins.

| Take | Frames where the worst fit was kept (of the frames Lock Feet re-solves) | How far from the best fit, typical |
|---|---|---|
| 11-16 crouch | 13 and 17 in 100 (left, right) | 5 cm |
| 11-18 the TA | 1.5 and 2 in 100 | 8 cm |
| 11-25 TANTRUM | 10 and 14 in 100 | 5 to 6 cm |
| 11-18 treadmill | 22 in 100 (left, first seconds on the floor) | 7 cm |

What it does on screen (TANTRUM, right leg, frames 982 and 983):

- `P2a_TANTRUM_ANKLE_BEFORE.png`: as recorded, the foot is sunk 3 to 4 cm under the floor, the ankle (black) above it.
- `P2b_TANTRUM_ANKLE_AFTER_TODAY_FRAME1.png`: Lock Feet today, same frame: foot on the floor but the ankle crushed down
  onto it, leg and hip lowered with it.
- `P2c_TANTRUM_ANKLE_AFTER_TODAY_FRAME2.png`: one frame later: ankle, knee and hip all jump back up about 5 cm.
- `C1a_tantrum_ankle_flips.png`: ankle height over 1.5 s: today (orange, dashed) sits on the floor, then jumps 6 cm in
  one frame, twice; the best-fit answer (aqua, dotted) stays smooth.
- `C1b_tantrum_body_bounces.png`: the hip over the same frames: the whole body drops and jumps with it.

Counted over the whole take (both legs): knee jumps of more than 1 cm in one frame: crouch 234, the TA 73, TANTRUM 134
(with the best-fit answer only: 116, 41, 38). The foot's angle on flat plants (worst tenth of frames) turns by
20 and 13 degrees (crouch), 3 (the TA), 15 and 21 (TANTRUM); with the best-fit answer only: 3 to 4, 3, 2 to 3 degrees.
Evidence: `results/ankle_solver_root_check.json`, `results/foot_angle_flat_plants.json`, `scripts/ankle_root_check.py`.

### 4.2 The body pays for the feet (bob and pelvis tip)

"Knees absorb" (default 1) adds the ankle's height change to the knee and the hip of that leg: the leg slides up or
down as one stiff piece. "Steady the body" then moves everything above the hips by the average of the two hips. So:

| Take | Frames where the body moved | Body moved, 1 frame in 20 is at least | Biggest | Body jumps of 5 mm or more in one frame | Pelvis tipped, 1 frame in 20 is at least | Biggest tip |
|---|---|---|---|---|---|---|
| 11-16 crouch | 94 in 100 | 3.2 cm | 6.5 cm | 273 | 11 degrees | 18 degrees |
| 11-18 the TA | 95 in 100 | 2.4 cm | 4.7 cm | 98 | 12 degrees | 25 degrees |
| 11-25 TANTRUM | 86 in 100 | 2.0 cm | 6.5 cm | 224 | 8 degrees | 18 degrees |

The head and hands move with the hips (up to 6.5 cm). Pictures: `P1a_TA_PELVIS_BEFORE.png` and
`P1b_TA_PELVIS_AFTER_TODAY.png` (the TA, frame 2980, from the front: to put one toe on the floor the whole left leg and
its hip are lifted about 4 cm, so the pelvis tips 12 degrees; the other leg stays).

One more thing found here: fixing the ankle answer alone (4.1) removes jumps but makes the body lift more steadily
(TANTRUM: 1 frame in 20 moves 4 cm instead of 2), because the best-fit ankle is usually higher than the recorded one
and the whole leg still follows it. **So 4.1's fix and this one belong together, or this one right after.**

### 4.3 Sideways slide is left as recorded

Lock Feet only changes height (by design; upstream's sideways switch was dead code, and the "XY pinning" decision was
parked on 08-12). On the rig, during true plants:

| Take | Typical plant | Worst tenth of plants (as recorded / after Lock Feet) |
|---|---|---|
| 11-16 crouch | 0.6 to 0.7 cm | 1.0 / 1.8 cm |
| 11-18 the TA | 0.7 cm | 1.35 / 1.36 cm |
| 11-25 TANTRUM | 0.6 to 0.7 cm | 1.0 / 1.2 cm |

On the crouch take Lock Feet even adds slide (1.0 to 1.8 cm), because the ankle flips of 4.1 swing the foot bone.
Pictures: `P3a_TA_SLIDE_TODAY.png` (the TA's right foot from above over half a second of a plant; 1 cm squares; the
black trails show heel and toe each wandering about 1 to 2 cm) and `P3b_TA_SLIDE_STANDIN_PROPOSAL.png` (the stand-in
holding the foot: after a short ease-in the foot stays put). On 08-12 David saw "no visible lock-vs-unlock
difference": with height changes of 1 to 2 cm and no sideways change at all, that is what these numbers predict.

### 4.4 The floor is tilted and a little low; one fixed line can't fit it

Load Take stands the skeleton up using the four foot points of the stillest frame it can find (1:1 with ajc27). That
single frame defines both the floor height and which way is up. Measured from where the feet actually stand still
over the whole take:

| Take | Floor tilt | Floor at the centre, against Blender's floor | Toes under Blender's floor, as recorded |
|---|---|---|---|
| 11-16 crouch | 1.4 degrees | 1.2 cm under | 55 and 61 in 100 frames |
| 11-18 the TA | 0.7 degrees | 0.2 cm under | 47 and 53 in 100 |
| 11-25 TANTRUM | 3.5 degrees | 1.1 cm under | 34 and 50 in 100 |

`C3_tantrum_floor_tilt.png` shows it: every still heel or toe as a dot, height against position across the floor.

Lock Feet's rule is "under 2 cm for a third of a second". With the floor tilted and noisy (still feet scatter about
2.5 cm up and down even after the tilt is taken out):
- **Missed plants**: of the frames where a heel or toe is still and low, 6 to 35 in 100 are not held.
- **Over-holding**: of the frames it holds, 4 to 20 in 100 are a foot moving faster than 25 cm per second (a slow
  shuffle), and 0 to 10 in 100 clearly travelling (over 50 cm per second). Height alone can't tell a planted foot from a
  low sliding one.

Levelling the floor alone (stand-in version 2) does not help Lock Feet as it is: with today's 2 cm line, it holds even
fewer real plants (planted points more than 1 cm off the floor go up, for example from 7 to 17 in 100 on the crouch
take). Levelling is worth it for the whole take (the rig stands on Blender's floor everywhere), and it pays off for
the feet only together with a better plant finder (5.4).

### 4.5 Landing late, lifting early (the ease)

At the start of a plant the held height always begins at 2 cm and eases to 0 over 1/6 s, whatever the real foot is
doing; at the end it rises from 0 to 2 cm the same way. A heel that comes down fast is held above where the cameras
saw it: typically 0.7 to 2.6 cm, worst tenth 2 to 5 cm, worst 6 to 10 cm. At 21 to 48 of 100 plant edges the
foot's jolt (sudden change of speed) at least doubles. Picture: `C2_tantrum_heel_lands_late.png` (a typical plant,
chosen as the median, not the worst).

### 4.6 Heel and toe locked on their own; the foot's own angle

Heel and toe are found and held separately, with no idea that they are one foot. When both are held the foot is made
exactly flat; as recorded it is within about 1 cm of flat when standing still, so this tilts it by 1.5 to 3.5 degrees
typically and 4.5 to 7.5 degrees in the worst tenth: small. Because the ankle re-solve is a compromise between the
heel's and toe's lengths, the rig's heel tip ends more than 5 mm off the floor on 6 to 39 in 100 heel-held frames
(the toe tip almost never). There is no toe roll (heel strike, flat foot, toe pivot, heel off).

### 4.7 Fast motion (TANTRUM)

Same failures, no new kind: plants are shorter (typically 0.5 to 0.75 s, against about 1 s on the walk), the floor
tilt is the largest (3.5 degrees), the ankle bug hits 10 to 14 in 100 re-solved frames. Feet held while clearly
travelling: 0 to 6 in 100 held frames, no worse than the calm takes. The violent hands are the Steady hands
session's subject, not this one.

### 4.8 Treadmill (special case)

On the belt the feet walk on the deck, about 9 to 10 cm above the floor, so they never go under the 2 cm line: Lock
Feet holds only the first seconds (standing on the real floor), and there it tips the pelvis up to 16 degrees and hits
the ankle bug on 22 in 100 frames. On a belt a planted foot really does slide backwards, so **any sideways hold must be
off for treadmill takes** (Rokoko has a treadmill mode that removes locks for this reason). The default load of this
take leans 18 degrees (the stand-up frame problem, known since 11-19); everything here used the level load.

### 4.9 The undo store holds every tracking point (a clash with Steady Hands)

Lock Feet's A/B store (`STATE["lock_feet_stash"]`, `operators/lock_feet.py`, design `UNLOCK_TOGGLE_DESIGN_2026-08-12.md`)
snapshots **every** `hiho_*` tracking point of the take before the first lock, and gives all of them back in two
cases: **Unlock Feet**, and **pressing Lock Feet again** (a re-lock first restores the store so locks never stack). On
all four takes Lock Feet itself also writes all 81 points (its "Steady the body" shifts everything above the hips,
hands included). Steady Hands (`STEADY_HANDS_DESIGN_2026-11-27.md`, section 7) will rewrite the finger points and the
body's hand points before Bake. So, with today's store:
- Steady Hands, then Unlock Feet (or a second press of Lock Feet): the raw, broken fingers come back, silently.
- Lock Feet, then Steady Hands, then Lock Feet again to try a dial: same.
- A Steady Hands store built the same way would do the same to the feet.
Nothing breaks today (Steady Hands is not built yet), but it has to be settled before the second tenant moves in.
Recommendation in section 7.

---

## 5. How other setups do it (survey summary)

Full survey with every source: `SOFTWARE/MEDIA/LOCK_FEET_REVIEW_2026-11-27/LOCK_FEET_SURVEY_2026-11-27.md`. Paid tools
are described only from their public pages (clean-room rule).

| Setup | How it decides "planted" | What it holds | How the leg pays | Source |
|---|---|---|---|---|
| Kovar, Schreiner, Gleicher 2002, "Footskate Cleanup" | given as input (detected, then checked by hand) | the 3D position: average of the first 1/3 s of the plant, put on the floor; heel and ball separately, foot kept rigid | pelvis moved smoothly, the rest by a small leg stretch (at most 2.6% in their tests), two-bone IK | [paper](http://graphics.cs.wisc.edu/Papers/2002/KSG02/cleanup.pdf) |
| Cascadeur (Fulcrum Motion Cleaning) | automatic, user can force on/off; sliding feet are not counted | average position over the contact | leg kept at 99.5% length so the knee never snaps straight; pelvis path kept | [help](https://cascadeur.com/help/category/206) |
| MotionBuilder Feet Stabilization / Floor Contact | still within a radius for N frames, plus near the floor | position and angle within a tolerance; a sole with a hinge at the ball, ankle or toe pivot | HumanIK, Reach / Pull | [Feet Stabilization](https://download.autodesk.com/global/docs/motionbuilder2013/en-us/files/GUID-18F90AA2-285C-448A-B1B1-16D3D6145F55.htm), [Floor Contact](https://help.autodesk.com/cloudhelp/2026/ENU/MotionBuilder-Character-Animation/files/Character-Animation/Character-setup/Floor-Contact/GUID-D0730CDE-1FC4-45EC-AA40-02C7631FA256.html) |
| Rokoko Studio | engine picks a lock model for standing, walking, running, jumping (not public) | "locked" feet, segments you can edit on the timeline; treadmill mode removes locks | not public | [locomotion engine](https://www.rokoko.com/insights/smartsuit-pro-locomotion-engine-upgrade) |
| DeepMotion Animate 3D | four modes: Auto, Always, Never, Grounding | not public | not public | [foot locking](https://deepmotion.com/article/foot-locking) |
| Unreal Engine Foot Placement | speed between two thresholds fades the lock in and out | ball pivot, ankle pivot or full lock | leg IK | [lock types](https://dev.epicgames.com/documentation/unreal-engine/API/Plugins/AnimationWarpingRuntime/EFootPlacementLockType) |
| Blender add-ons (Foot Flow, PowerPin, Foot Lock, Inverse Lock Bone) | height tolerance or manual | Foot Flow lets you pick which axes; Foot Lock holds position and rotation | IK controls, or recompute the hips | [Foot Flow](https://foot-flow.pages.dev/), [PowerPin](https://superhivemarket.com/products/powerpin/docs) |
| UnderPressure (Mourot et al. 2022) | learned from pressure insoles; beats height/speed rules | zero speed of floor points during contact | optimised joint turns and pelvis path | [paper](https://arxiv.org/abs/2208.04598) |
| Move.ai, Auto-Rig Pro, Plask, Radical, Wonder Studio | nothing published that we found | | | |

Patterns that recur (survey section 4): hold a position, not only a height; treat the foot as one rigid piece; find
plants by "low AND still", with separate on and off marks and a shortest plant; fade the correction in and out
smoothly, or let it follow a contact strength; move the pelvis smoothly and allow a tiny leg stretch so the knee never
snaps straight; know the plant phases (heel, flat, toe pivot); never below the floor, even between plants; offer a few
plain modes and a manual override.

Two caveats from the survey: several detection thresholds came from search summaries and are marked unverified there;
Move.ai and several others publish nothing about foot contact.

---

## 6. Proposed improvements, ranked

The stand-in (section 2) tried each idea on the same takes and the same ruler. Short version, ranges over the three
calm-floor takes (crouch, the TA, TANTRUM). Full tables per take: section 8.

| | Lock Feet today | Fix 1 only (best-fit ankle) | Stand-in: hold sideways, leg bends (IK) | Stand-in: hold sideways, knee shares the change |
|---|---|---|---|---|
| Knee jumps of more than 1 cm in one frame, per take | 73 to 234 | 38 to 116 | 108 to 194 | 0 |
| Body jumps of 5 mm or more in one frame, per take | 98 to 273 | 64 to 159 | 0 | 0 |
| Pelvis tipped, 1 frame in 20 is at least | 8 to 12 degrees | 7 to 12 degrees | 0 | 0 |
| Sideways slide on the rig, worst tenth of plants | 1.2 to 1.8 cm | 1.0 to 1.2 cm | 0.6 to 1.1 cm | 0.7 to 1.0 cm |
| Foot angle turned on flat plants, worst tenth | 3 to 21 degrees | 2 to 4 degrees | (not measured) | 6 to 15 degrees |
| Planted point on the rig more than 1 cm off the floor | 7 to 21 in 100 | 7 to 21 in 100 | 2 to 15 in 100 | 12 to 26 in 100 |

How to read it: the ankle fix is a clean win; the stand-ins show that holding the foot and leaving the body alone
removes the bob, the pelvis tip and most of the slide, **but how the leg absorbs the change is the hard part**: a
re-bent knee (IK) gets jumpy when the leg is almost straight, and simply sharing the change with the knee costs foot
angle and floor contact. This is exactly the part Kovar and Cascadeur spend their care on (a smooth pelvis share and a
tiny allowed stretch so the knee never snaps straight). The stand-in is a first sketch, not the design.

### Ranked list

| Rank | Improvement | What it fixes | Students (Spring 2027) | Studio films | Size and risk |
|---|---|---|---|---|---|
| 1 | **Best-fit ankle answer** (PLANNED 11-27 by Fable: keep the cubic's highest answer, always a valley; `ANKLE_BEST_FIT_DESIGN_2026-11-27.md` + `ANKLE_BEST_FIT_WORK_ORDER_2026-11-27.md`; build waits on David's go and the version number) | the 5 cm leg and body drops (4.1), the 13 to 21 degree foot turns | high: every take, no new dial | high | tiny (one check in one function); test = the numbers above |
| 2 | **Leave the body alone; the leg takes the change**: hip stays where the cameras saw it, the leg bends; the pelvis moves only slowly and only when a leg can't reach; a tiny allowed stretch near a straight knee | body bob, pelvis tip, hands and head moving (4.2); frees the Cleanup slot for Steady hands (section 7) | high | high | medium; the knee near straight needs care (Fable design) |
| 3 | **Hold the planted foot sideways too**, as one rigid piece, at the average of the first third of a second (Kovar), easing out over about 1/6 s | the slide (4.3), the most visible gap against other tools | high | high | medium; must be switchable (treadmill, slides, pivots) |
| 4 | **Find plants by "low AND still"**, with an on mark and an off mark and a shortest plant of about 0.1 s; the correction starts from where the foot really is and fades in and out | missed plants and held moving feet (4.4), late landing and early lift (4.5) | medium-high | high | medium; one plant finder replaces the 2 cm line |
| 5 | **Level the floor from the take's own footsteps at Load Take** (one turn and lift of the whole take; or trust the calibration's floor) | the 0.7 to 3.5 degree tilt, the 1 cm low floor, the 18 degree treadmill lean (4.4, 4.8) | high: every take stands on Blender's floor | medium | medium; touches Load Take, not Lock Feet; it is the 11-19 stand-up-step item already queued for a Fable design |
| 6 | **Toe roll**: heel strike, flat, toe pivot, heel off as phases, with the foot's turn blended between them | toe-offs and heel-offs that look nailed or yanked (4.6) | low-medium | high (close-ups of feet in the films) | larger; after 2 to 4 |
| 7 | **Plain modes instead of dials**: for example Auto / Height only / Off, and a Treadmill choice (DeepMotion and Rokoko do this) | student confusion; treadmill takes | medium | low | small UI, after the behaviour settles |
| gate | **One shared Cleanup store** (section 7) before Steady Hands ships | Unlock Feet or a re-lock silently undoing Steady Hands, and the reverse (4.9) | high (students would lose the hand fix without noticing) | high | small to medium; must land with or before Steady Hands, whatever happens to 1 to 7 |

**Suggested build order, one change at a time** (project rule): 1, then 2, then 3, then 4, each measured on these four
takes with the scripts in `SOFTWARE/MEDIA/LOCK_FEET_REVIEW_2026-11-27/scripts/` before David sees it; 5 runs on its
own design (it changes every take, not just Lock Feet); 6 and 7 later. 1 is small enough for the student build before
the Jan 27 lock; 2 to 4 are the "Lock Feet 2" design, which can start in the studio track and reach students only by
passing the student-track test.

---

## 7. The Cleanup slot's undo store: recommendation (not a Steady Hands design)

The problem is 4.9. The Steady Hands design names two ways out: separate stores (each tool holds only the points it
changes) or one shared A/B system for the slot. **Recommended: one shared store for the slot, rebuilt from the take as
recorded.**

How it would work, in plain words: the slot keeps ONE copy of the take as recorded (per take, in memory, as today).
Each tool in the slot is a switch with its own dials. Any press, or any dial change, starts again from that copy and
runs the switched-on tools in a fixed order, then writes the result once. Turning one tool off is just "run again
without it", so each tool keeps its own before/after flip; all off gives the take as recorded.

Why this one and not separate stores:
1. **Separate stores are only safe if the two tools never write the same point, and they do.** Lock Feet writes all 81
   points today. Even after improvement 2 (body left alone) it should still be allowed to lower the pelvis when a leg
   cannot reach (Kovar does this), and that moves the arms and hands. Steady Hands rewrites the body's hand points too
   (pinky, index, thumb and the hand's middle point). A restore from one store would then write over the other tool's
   result, again silently.
2. **The order becomes a rule instead of an accident.** Recommended order: feet first, then hands. Feet decide where the
   body is; Steady Hands rebuilds each hand around its own palm, so it lands on wherever the body was put. (Either
   order should give nearly the same hands, because Lock Feet only shifts a hand as a whole, but a fixed order means
   the same buttons always give the same take.)
3. **It costs little.** Both tools are already, or are planned as, plain number crunching on the points
   (`core/foot_locking.py`; `core/steady_hands.py` as proposed), so "run again from the copy" is about a second for the
   feet and a few seconds for the hands on a 60 s take. A third tenant later just joins the list.
4. **It keeps today's promises**: the take on disk is never touched, Load Take still brings the raw take back, frame
   numbers never move.

Fallback, only if the shared store can't make the student build before the Jan 27 lock: separate stores, each holding
and writing back only its own points, and Lock Feet limited to the leg points (improvement 2 with no pelvis move). That
is safe for these two tools but breaks again the moment either one needs to touch the other's points.

Fable decides the actual design (panel shape, where the copy lives, what Bake does to it); this is the recommendation.

---

## 8. Details: every stand-in version, per take

Versions: **As recorded**; **Lock Feet today** (the add-on's own core, checked equal to the button); **1** today plus
the best-fit ankle; **2** = 1 on a levelled floor; **3** levelled floor, plants by low AND still, height and sideways
held, foot moved as one piece, the leg re-bent by two-bone IK with a soft limit near straight, body untouched; **4** =
3 but the knee simply takes its share of the ankle's change (no re-bend). All numbers from
`results/standin_variants.json` (more columns there, including a version with a slow pelvis share, which made the body
move up to 9 cm and is not proposed).

**2026-11-16 crouch** (floor tilt 1.4 degrees)

| | As recorded | Lock Feet today | 1. Best-fit ankle | 2. + level floor | 3. Hold + leg bends (IK) | 4. Hold + knee shares |
|---|---|---|---|---|---|---|
| Knee jumps (more than 1 cm in one frame), both legs | 0 | 234 | 116 | 89 | 108 | 0 |
| Body jumps (more than 5 mm in one frame) | 0 | 273 | 159 | 131 | 0 | 0 |
| Body moved up or down, 1 frame in 20 is at least (cm) | 0 | 3.2 | 3.8 | 2.9 | 0 | 0 |
| Pelvis tipped, 1 frame in 20 is at least (degrees) | 0 | 10.7 | 11.3 | 9.7 | 0 | 0 |
| Sideways slide of a planted toe or heel on the rig, worst tenth (cm) | 0.97 | 1.84 | 1.04 | 1.02 | 0.61 | 0.71 |
| Planted toe or heel on the rig more than 1 cm off the floor (in 100 planted frames) | 78.5 | 6.6 | 6.7 | 17.4 | 1.9 | 12.4 |
| Knee bend changed, 1 frame in 20 is at least (degrees) | 0 | 0 | 0 | 0 | 14.4 | 2.7 |

**2026-11-18 15:46 the TA** (floor tilt 0.7 degrees)

| | As recorded | Lock Feet today | 1. Best-fit ankle | 2. + level floor | 3. Hold + leg bends (IK) | 4. Hold + knee shares |
|---|---|---|---|---|---|---|
| Knee jumps (more than 1 cm in one frame), both legs | 0 | 73 | 41 | 29 | 153 | 0 |
| Body jumps (more than 5 mm in one frame) | 0 | 98 | 64 | 56 | 0 | 0 |
| Body moved up or down, 1 frame in 20 is at least (cm) | 0 | 2.4 | 2.7 | 2.4 | 0 | 0 |
| Pelvis tipped, 1 frame in 20 is at least (degrees) | 0 | 12.4 | 12.3 | 10.8 | 0 | 0 |
| Sideways slide of a planted toe or heel on the rig, worst tenth (cm) | 1.35 | 1.36 | 1.23 | 1.29 | 1.07 | 1.0 |
| Planted toe or heel on the rig more than 1 cm off the floor (in 100 planted frames) | 64.0 | 21.3 | 21.3 | 23.7 | 13.7 | 22.4 |
| Knee bend changed, 1 frame in 20 is at least (degrees) | 0 | 0 | 0 | 0 | 12.2 | 1.6 |

**2026-11-25 TANTRUM** (floor tilt 3.5 degrees)

| | As recorded | Lock Feet today | 1. Best-fit ankle | 2. + level floor | 3. Hold + leg bends (IK) | 4. Hold + knee shares |
|---|---|---|---|---|---|---|
| Knee jumps (more than 1 cm in one frame), both legs | 0 | 134 | 38 | 19 | 194 | 0 |
| Body jumps (more than 5 mm in one frame) | 0 | 224 | 137 | 100 | 0 | 0 |
| Body moved up or down, 1 frame in 20 is at least (cm) | 0 | 2.0 | 4.0 | 2.9 | 0 | 0 |
| Pelvis tipped, 1 frame in 20 is at least (degrees) | 0 | 7.6 | 6.9 | 5.2 | 0 | 0 |
| Sideways slide of a planted toe or heel on the rig, worst tenth (cm) | 0.96 | 1.19 | 1.03 | 1.08 | 0.69 | 0.68 |
| Planted toe or heel on the rig more than 1 cm off the floor (in 100 planted frames) | 68.7 | 8.7 | 8.7 | 13.4 | 14.5 | 26.3 |
| Knee bend changed, 1 frame in 20 is at least (degrees) | 0 | 0 | 0 | 0 | 13.4 | 1.0 |

Today's Lock Feet per foot point (heel and toe, left and right), every number:
`results/before_after_today.json` (from `scripts/measure_lockfeet.py`).

---

## 9. Questions for David

1. **The ankle fix (rank 1)**: shall Fable write a short design and work order for it as its own small build, for
   both the student build and the studio track? It changes no dial and no button.
2. **When a foot is moved to the floor, who should take up the change**: the leg bending at the knee (the body stays
   exactly where the cameras saw it; the proposal), or the body moving as today?
3. **Sideways holding (rank 3)**: when a foot is planted, should it also be held still sideways, like Rokoko and
   Cascadeur do? It would come with an off choice for treadmill takes and for moves where the foot really slides
   (a slide step, a pivot).
4. **The floor (rank 5)**: should Load Take level every take on its own footsteps (or trust the calibration's floor)?
   This is the same item as the treadmill lean of 11-19.
5. **Student or studio first** for ranks 2 to 4 ("Lock Feet 2"): build it in the studio track first and bring it to
   students only after it passes the student test, or aim it straight at the Spring student build?
6. **Toe roll (rank 6)**: does it matter for the films soon (feet in close-up), or can it wait?
7. **The Cleanup slot with two tools** (section 7): OK for it to become one list of switches (Lock Feet, Steady Hands,
   each on or off, each with its own before/after), instead of each tool having its own Lock / Unlock button?
8. Would you like to look yourself before deciding? Good frames: TANTRUM frames 941 to 983 (Unlock Feet vs Lock
   Feet: watch the right leg and the hips drop and pop), the TA frame 2980 (the pelvis tips), the TA frames 246 to 275
   (the right foot creeping on the floor, top view).

---

## 10. Files

- This note: `SOFTWARE/HIHO_MOCAP/LOCK_FEET_REVIEW_2026-11-27.md`.
- Pictures (labelled, one subject each): `SOFTWARE/MEDIA/LOCK_FEET_REVIEW_2026-11-27/P1a`, `P1b` (pelvis), `P2a`,
  `P2b`, `P2c` (ankle), `P3a`, `P3b` (slide); charts `C1a`, `C1b` (ankle and body over time), `C2` (heel landing), `C3`
  (floor tilt). Renders are Blender Workbench (the viewport's look) built from the tracking dots sampled on the
  add-on's path; frames chosen by measure (`results/picture_frames.json`), typical rather than worst unless the
  picture is about the worst case.
- Scripts (`scripts/`): `run_lockfeet.py` (Blender, the add-on's own Spawn Rig and Lock Feet, saves the arrays),
  `measure_lockfeet.py` (today's before/after numbers), `ankle_root_check.py` (the worst-fit count),
  `standin_variants.py` (the proposals' stand-in and the one ruler), `make_jobs.py`, `render_pictures.py`,
  `label_pictures.py`, `charts.py` (the pictures). The raw arrays (about 30 MB) stayed in the session's scratch
  folder; `run_lockfeet.py` rebuilds them in about 5 s per take.
- Results (`results/`): `before_after_today.json`, `ankle_solver_root_check.json`, `foot_angle_flat_plants.json`,
  `standin_variants.json`, `picture_frames.json`.
- Survey: `LOCK_FEET_SURVEY_2026-11-27.md` (same folder).
