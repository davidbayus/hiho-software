# The HIHO stance: Auto-Rig Pro's articulation on HIHO's own bones (design)

**Status 2026-11-27 11:58 PST: BUILT 1.5.12 (iMac, table B), see the work order `REST_STANCE_WORK_ORDER_2026-11-27.md`. Installed on the iMac (Blender 5.2 + 5.3) 12:05 PST on David's go; laptop still 1.5.11; not committed.**

*2026-11-27, iMac. Design only; no code changed, no build made. Proposed build: **1.5.12**, one change. Follows the
pattern of `APOSE_REST_DESIGN_2026-10-15.md` (read it first: it is how 1.5.8 added the A-pose, and its checks are
reused here).*

**Planner review added 2026-11-27 (section 10): PASS WITH FIXES.** The stance holds on David's latest recording. The
roll numbers, the hip-height rule and the heel need correcting before the build. David approved the corrected table
(2026-11-27 11:48 PST: "Yes, table B", section 10.4). Where section 10 and the sections above disagree, section 10 and the work order
(`REST_STANCE_WORK_ORDER_2026-11-27.md`) are the current word.

**Read first:**
- `REST_POSE_STANDARDS_RESEARCH_2026-11-27.md` (what standard rigs do at rest).
- `SOFTWARE/MEDIA/RIG_COMPARE_2026-11-27/` (real Blender screenshots and measurements of five rigs side by side).
- The comparison scene itself: `~/Desktop/HIHO_ALL/HIHO_RIG_REST_COMPARE_2026-11-27.blend`.

**David's words (2026-11-27):**
- After seeing the rigs in Blender: "AutoRig Pro is the stance that we want. Note that there's a slight bend and
  angle to the arms and legs. Now, there's a different bone count setup, so that's a conversation for another day. So
  we want the bone count and orientation will remain the same, but the articulation of it we want to be this similar
  to AutoRig Pro's."
- His standing rule behind it: limbs should not be perfectly straight at rest, "because it helps better for rigging if
  there's slight bends, kind of a natural gait."
- On the mockup: "this looks great. Let's go ahead with this as the next REST pose for Hi-Ho, both experimental and
  experimental for my studio and for students. So continuing on the same dev track as normal Hi-Ho ... let's write the
  design note to make ... the rigs real REST pose."

## 0. The short version

**The HIHO stance replaces the A-pose** (David's answer to question 1, 2026-11-27: "Replace the A-pose"), and the menu
still calls it **"A-pose"** (question 2: "Call it A-pose"). The "Rig rest pose" preference keeps two choices: A-pose
(the new stance, default) and upstream's T-pose. Upstream's 45-degree A-pose is no longer offered.

The stance is Auto-Rig Pro's articulation on HIHO's own 63 bones:
- arms about 21 degrees below horizontal, elbows bent about 12 degrees
- legs angled slightly outward, knees bent about 7 degrees
- hands flat, palms to the floor
- fingers gently curled, thumb out and forward

Bone names, count, parents, lengths, constraints and each bone's own axes do not change. Only the rest directions of 56
bones do. The hip height is worked out from the legs' actual rest angles so the feet stay on the floor. The table is
already derived and proven (section 3). The build is three edits in two files.

Same table for the student build and the studio track: one dev track, as David said.

## 1. Why

- Today's rest is upstream's A-pose: arms 45 degrees down, straight elbows and knees, fingers parallel past the
  knuckles, the hand tilted with the arm.
- David measured it against what he sees in standard rigs and his own practice. Side by side in real Blender, Auto-Rig
  Pro's reference stance read right: soft bends, lower arms, flat hands, spread and curled fingers.
- Students bind their characters to this rig (directly today, through the Studio doors after the winter builds), so
  the rig's rest pose is the pose they model in.
- The research agrees on the parts that have a standard:
  - Palms to the floor (VRM requires it; Auto-Rig Pro needs it to detect the hand).
  - Spread fingers so auto-riggers can tell them apart.
  - Never straight limb chains: Rigify asks for "a slight bend angle", and Auto-Rig Pro says IK chains "MUST NEVER
    be straight".

## 2. The stance in numbers (measured, hips matched in height)

| | Auto-Rig Pro | HIHO stance (proven build) | HIHO today (A-pose) |
|---|---|---|---|
| Upper arm below horizontal | 21.1 deg | 21.1 | 45.0 |
| Elbow bend | 11.8 | 11.8 | 0.7 |
| Knee bend | 7.1 | 7.1 | 2.0 |
| Palm faces the floor (1 = flat) | 0.98 | 0.98 | 0.69 |
| Finger curl, first to last joint | 10 to 17 | same | 0 |

More of the shape, right side:
- Thighs 79 degrees below horizontal (they angle outward about 10 degrees).
- Shins 81 degrees below horizontal.
- Feet point forward and slightly out, 16 degrees down.
- The hand is level, so the wrist bends up from the forearm the way Auto-Rig Pro's does.

Where the numbers come from:
- Auto-Rig Pro 3.78.63's "Human" reference bones, added in a Blender window on 2026-11-27.
- Only directions were measured. No Auto-Rig Pro code or files are used or shipped, and the measuring scripts are ours
  (`SOFTWARE/MEDIA/RIG_COMPARE_2026-11-27/gui_compare.py`, `stance_table.py`).
- This matches David's call to build our own tools from study.

## 3. How the table is made (done; proof included)

**The method, for each of the 56 bones with an Auto-Rig Pro counterpart:**
1. Take Auto-Rig Pro's rest direction for that bone.
2. Find the smallest turn that carries today's A-pose direction onto it.
3. Apply that turn to the A-pose rotation, so the bone keeps its own axes (David's "orientation will remain the
   same").
4. Store the result as Euler XYZ in the same form as `_APOSE`.
5. Keep the A-pose roll.

**Which Auto-Rig Pro bone each HIHO bone follows:**
- **Direct matches:** shoulder, upper arm, forearm, hand, thigh, shin, the three joints of each finger, thumb.01 to .03.
- **Ankle to toe tip:** foot.
- **Ankle to heel:** heel.02.
- **The knuckle bones (palm.01 to .04) and thumb.carpal start at HIHO's wrist,** so each aims at Auto-Rig Pro's
  matching knuckle. HIHO's one-point knuckle structure stays; changing it is the bone-structure conversation.

**The 7 that keep the A-pose entry:** pelvis, pelvis.R, pelvis.L, spine, spine.001, neck, face. The head bone is its
own question (section 6).

**The table** is `REST_STANCE_TABLE_2026-11-27.json` beside this note: 56 bones, both sides, degrees, ready to paste
as a `_STANCE` dict over `_APOSE`.

**Proof (`stance_table.py`):**
- The rig was built from the table with the add-on's own `build_freemocap_armature` on take `2026-11-25_15-19-23`.
- Every bone points within 0.0 degrees of its target.
- Left is the exact mirror of right.
- Arms 21.1, elbow 11.8, knee 7.1, palm 0.98.

## 4. What changes in the add-on (1.5.12, one change, three edits)

1. **`core/build_rig.py`: the table.**
   - Today's `_APOSE` is renamed `_APOSE_UPSTREAM` and kept only as the base for the new table and for the twist check
     (section 7).
   - `_STANCE = {**_APOSE_UPSTREAM, <56 entries from the JSON, converted to radians>}`.
   - `_REST_POSES = {"APOSE": _STANCE, "TPOSE": _TPOSE}`, and `rest_pose_table()` falls back to `_STANCE`.
   - The stored identifier stays `"APOSE"` on purpose. Every machine that saved "A-pose" (the laptop, the iMac,
     classroom machines) picks up the stance automatically, with no manual switch and no reset warning.
2. **`core/build_rig.py`: the hip height.**
   - Today: `pelvis_z = sin(23 deg) * foot + shin + thigh`, which assumes straight vertical legs.
   - With bent knees, that leaves the feet 1.6 cm above the floor on the 11-25 take.
   - New: `pelvis_z = reach(foot) * foot + reach(shin) * shin + reach(thigh) * thigh`, where `reach` is how far down
     that bone points in the active table.
   - For the A-pose and T-pose this equals today's number to about 0.1 mm (their thighs and shins are 1 degree off
     vertical and their foot is the same 23 degrees), so those two choices are unchanged.
3. **`properties.py`: the preference.**
   - The A-pose item keeps its name and becomes `('APOSE', "A-pose", "Arms a little down with soft elbows and knees,
     hands flat, fingers curled: the standard rigging stance (HIHO default)")`. The menu name stays "A-pose" (David's
     answer to question 2); "HIHO stance" is only this document's working name.
   - The T-pose item stays.
   - The tooltip's "A-pose (arms 45 degrees down)" sentence is rewritten to describe the stance.

**Unchanged:**
- The Studio marker fit (`core/marker_fit.py`) already reads `rest_pose_table()` (since 1.5.8), so auto-rigged
  characters take their roll references from the stance with no edit.
- Bone names, parents, lengths, the constraint table, Load Take, Bake, Lock Feet, Save Out and Send to Character are
  untouched.

## 5. What it affects

- **Playback.** The constraints aim every bone at its landmarks, so the rest pose moves only the "zero".
  - In October the A-pose and T-pose played identically in direction on every sampled frame except the wrist, and the
    wrist limit has been off (influence 0) since 1.5.9.
  - Expected: identical directions again. What can differ is twist on bones held by a single Damped Track (arms,
    fingers), because rest orientation sets where their twist starts. Check 3 measures it.
- **Baked clips are rest-pose specific.**
  - A clip baked on an A-pose rig will not play correctly on a stance rig.
  - Existing files keep their own rig and are untouched (the library takes, Inside Friends files). Spawn Rig rebuilds
    in whatever the preference says.
  - The shared clip library is parked until summer, so now is the cheap moment to settle the rest pose for good.
- **Students binding directly to the capture rig** (today's practice) get a rig at the stance they model in.
- **FBX out:** saved-out rigs carry the stance as their rest, which is closer to what other tools' retargeters
  expect.
- **Upstream:** this is a deliberate departure from 1:1 with FreeMoCap's rest tables (the 2026-10-15 rule). Their
  T-pose stays selectable, so a take can still be reported in a pose they ship; their A-pose is no longer offered. Their A-pose also narrows the finger fan
  (it turns the fan about the world's vertical axis), which is worth telling them; sending anything is David's call.
- **The shipped student rig (Studio build H)** uses this stance with the public-data proportions. The capture rig keeps
  measuring each performer.

## 6. Not in this change (each its own conversation or design)

- **The head bone.** Auto-Rig Pro's head bone points straight up through the skull. That is David's July 1.4.6 design,
  reverted for schedule. HIHO's `face` bone still points to the nose.
- **Bone count and structure.** Auto-Rig Pro's knuckle bones start spread across the wrist; HIHO's start at one point.
  "a conversation for another day".
- **The proportions table** for the shipped rig: copy from Winter, check against ANSUR II (`BODY_PROPORTIONS_...`).

## 7. Checks (headless on Blender 5.2 LTS and 5.3 with `--factory-startup`, then live)

1. **Stance on real takes.** Spawn Rig on `2026-09-19_16-06-36` and `2026-11-25_15-19-23` with the default:
   - arms 21.1 plus or minus 0.5, elbow 11.8, knee 7.1, palms 0.98
   - lowest foot point within 5 mm of the floor
   - 63 of 63 bones bound, and it plays
2. **Regression.** With T-pose selected, every bone's head and tail matches 1.5.11 to 0.1 mm, including the hip
   height. A preferences file saved with "A-pose" by 1.5.11 opens in 1.5.12 still showing "A-pose", now building the
   stance, with no warning.
3. **Playback against the A-pose,** same take, sampled frames:
   - every constrained bone points the same way (0.5 degrees or less)
   - report twist difference per bone, and flag any bone over 15 degrees for David's eye before install
4. **Studio chain on the chibi:** markers, auto-rig, bind, load take, put the motion on it, bake, save out. Roll
   references come from the stance table.
5. **Round trip:** Save Out, re-import the FBX in a fresh Blender; the rest pose is the stance.
6. **Live, David's eye:**
   - Confirm the preference reads "A-pose" on both Macs and builds the new stance (it should, with no switching).
   - The new rig next to Auto-Rig Pro in the comparison scene.
   - A real take played.
   - A character bound to it.

## 8. Build notes

- **One change, 1.5.12.** Built from `SOFTWARE/` with `build_zip.py`, installed into both Blenders on the Mac that
  builds it.
- HIHO dev now runs on both Macs, but **commits stay on the laptop until the iMac's git is moved out of iCloud**
  (`GIT_TWO_MACS_PROPOSAL_2026-11-27.md`).
- It can be built on the iMac and committed by the laptop, as Quadre was. Log it in that day's handoff.

## 9. Questions for David

1. ~~A third choice or replace the A-pose?~~ **ANSWERED 2026-11-27: "Replace the A-pose."** Sections 0, 4, 5 and 7
   updated: the stance takes the A-pose's place in the menu (same stored identifier), T-pose stays.
2. ~~The menu name?~~ **ANSWERED 2026-11-27: "Call it A-pose."** The menu keeps the word students already know.
3. ~~Old baked clips?~~ **ANSWERED 2026-11-27: fine.** His words: "anything that I have currently, none of that is
   going to be in the library. The library is a far off project that's going to come from at least a year of student
   testing ... as long as I can still open it, use it in my ... film, etc., that's fine." Old files open and play
   as they are (each carries its own rig), and any old raw take can be spawned again in the new stance and baked
   fresh with the same motion. The one thing that won't work is copying a clip baked on an old rig onto a new rig. On NLA mixing he added: "if for some reason it was [a problem], I'm sure we could patch together a solution, but I
   don't see that being an issue." The patch already exists in principle: Send to Character copies world rotations
   rig to rig, so an old clip could be carried onto a new-stance rig and baked there (untested).
4. ~~Upstream?~~ **ANSWERED 2026-11-27: "Yes, later."** After 1.5.12 has been used on real takes, draft a note for
   FreeMoCap (the finger-fan narrowing in their A-pose, and the stance as an offer) in the style of
   `UPSTREAM_FINDING_WRIST_LIMIT_2026-10-15.md`. Nothing is sent without his OK on the words.

**All four questions are answered. The design is ready to build as 1.5.12.**

## 10. Planner review (2026-11-27 11:26 PST, iMac, Fable 5.2; no add-on code changed, nothing built)

**Verdict: PASS WITH FIXES.** The stance David approved (what the rig looks like) is sound and plays his takes exactly
as today's build does. Three things in how it is written down need correcting before it is built. One of them changes
the approved table, so it needs David's yes (question at the end). Work order:
`REST_STANCE_WORK_ORDER_2026-11-27.md`. Scripts, numbers, pictures: `SOFTWARE/MEDIA/REST_STANCE_TEST_2026-11-27/`.

### 10.1 What holds (checked, not assumed)

- **Directions.** All 56 table entries point where Auto-Rig Pro's bones point (0.0 degrees off), left is the exact
  mirror of right, also after the JSON's rounding. On two takes: arms 21.14, elbow 11.83, knee 7.05, palm 0.985.
  Blender 5.2 LTS and 5.3 give identical numbers.
- **Keeping the stored identifier "APOSE" is safe.** Only three places know it: the `_REST_POSES` dict and
  `rest_pose_table()` in `core/build_rig.py`, and the enum in `properties.py`. `core/marker_fit.py` goes through
  `rest_pose_table()`. `diagnostics/wrist_limit_check_2026-10-15.py` sets "APOSE"/"TPOSE" by name and keeps working.
  The choice lives in Blender's preferences, never in a .blend. Tested with the real preference and the real Spawn Rig
  button on a scratch copy of the patched add-on: "A-pose" builds the stance with no switching, "T-pose" builds
  exactly what 1.5.11 builds (largest difference 0.0).
- **Nothing else reads `_APOSE`** inside the add-on. Five one-off research scripts in `SOFTWARE/MEDIA/` do
  (`RIG_COMPARE_2026-11-27/stance_table.py` and `gui_compare.py`, `REST_HAND_2026-11-27/*.py`,
  `STANDARD_REST_2026-11-27/standard_rest.py`); after the rename to `_APOSE_UPSTREAM` they stop running. They are
  records of work already done and are left as they are.

### 10.2 David's test: his latest recording on the new stance

Take `2026-11-25_15-19-23` (38 of its 43 files were iCloud placeholders; all pulled down with `brctl download`, the take
is 1.0 GB on the iMac now). Also run on `2026-09-19_16-06-36`. The add-on was not changed: the work order's edits were
applied to `build_rig.py` in memory, and the rig was built and bound with the same functions, in the same order, as
the Spawn Rig button. All 3,600 frames of each take, compared with today's 1.5.11 build of the same take.

| Check | Result |
|---|---|
| Bones bound | 63 of 63, 0 skipped, 77 constraints (same as today) |
| Every bone points where today's build points | worst difference 0.04 degrees on any bone, any frame; joints within 0.001 mm |
| Every bone hits its tracking dot | 0.0 degrees off, all frames |
| Hand's orientation in space | identical to today's (it is held by two constraints) |
| Sudden axis jumps (noisy-finger frames, present in every build) | 4,061 against today's 4,470 on 11-25; 635 against 702 on 09-19. None new |
| Rest angles | arms 21.14, elbow 11.83, knee 7.05, palm 0.985 |
| T-pose still exactly 1.5.11's | yes, largest difference 0.0 |
| Blender 5.2 LTS vs 5.3 | identical |

Twist against today's A-pose build (table B below): legs and arms stay within a few degrees in the middle of the
range (thigh 1, shin 2, upper arm 5, forearm 0; foot 9, heel 4); the palm, finger and thumb bones differ by 68 to 99
degrees. That is not the stance. It is finding F1: today's A-pose build has those bones rolled wrong, and table B puts
them back where the T-pose has them (against a T-pose build of the same take, no bone's typical twist differs by more
than 13 degrees).

Pictures (real Blender 5.2 viewport): `STANCE_TEST_1_PLAYING.jpg`, `STANCE_TEST_2_REST.jpg`,
`STANCE_TEST_3_HAND_ROLL.jpg`. Scene for David: `~/Desktop/HIHO_ALL/HIHO_MOCAP_2026-11-25_v1.5.12-PREVIEW_TANTRUM_RAW.blend`
(the new rig alone, constraints live, 60 fps, built from table B; the name waits for his word for the motion, the take
has no take-log row yet).

### 10.3 Findings

**F1. The roll numbers (needs David's yes).** Section 3 says "keep the A-pose roll" so each bone "keeps its own axes".
In Blender it does not: a bone's roll is measured from a reference that moves when the bone's direction moves, so the
same number on a new direction is a different twist. Measured against axes that really are carried over: upper arm 25
degrees off, forearm 23, hand 90, fingers 4 to 25, thumb up to 34, thigh 10, shin 8.

- For most bones this only changes which way the bone's side axes face (it matters to anyone keying a finger curl by
  hand).
- **For the hand it changes what a character does.** The hand bone is held by two tracking constraints, so when the
  motion plays it snaps to where the constraints want it, whatever its rest roll says. Test: put the tracking dots
  exactly where the rest pose has its joints and see whether any bone turns. T-pose: no bone turns. The table as
  written: the hand turns 90 degrees about its own length and the fingers go with it. **Installed 1.5.11 A-pose: 151
  degrees.** On the real 11-25 take the wrist sits 91 degrees (table as written) and 133 degrees (installed build)
  away from where the T-pose build has it, on every frame. A character bound to the rig, or sent the motion with Send
  to Character, has its hands turned by that much. Picture 3 shows it with a flat test glove.
- Where it comes from: upstream's own A-pose table carries the arm axes over from the T-pose correctly, but sets the
  hand's roll to 0 and leaves the fingers at 0. So this has been in every A-pose rig since 1.5.8, and it is why the
  wrist limit misbehaved more in A than in T on 10-15 (`APOSE_REST_DESIGN_2026-10-15.md` section 8: its 4b read the
  roll as cosmetic because "the hand's live orientation is fixed by two tracking constraints anyway"; true for where
  the bone ends up, not for a mesh that follows the turn from rest).
- **Fix, table B:** `REST_STANCE_TABLE_PLANNER_2026-11-27.json`. Same directions. Each roll is recomputed so the bone
  really keeps its own axes (the upstream T-pose axes carried onto the new direction by the smallest turn); the hand's
  roll is the one its constraints hold it at. Result: standing in the rest pose turns no bone (0.0 on all 63), every
  bone's axes are within 0.4 degrees of the carried ones, and what the rig looks like does not change at all.

**F2. The feet and the floor.** Section 4's hip formula rests the toe tips on the floor. With the stance's flatter foot
the heel bone then pokes 1.1 to 1.6 cm through the floor on the 11-25 take and 1.9 to 3.1 cm on 09-19, so check 1
("lowest foot point within 5 mm") fails on the design's own formula. Two parts to the fix:
- The hip height rests the **lowest point** of each foot (toe tip or heel tip) on the floor, the two legs averaged as
  upstream does.
- The heel bone's direction comes from David's takes, not from Auto-Rig Pro, which has no heel bone. In five takes
  (two performers) the planted heel sits 34 to 52 degrees back from straight down, typically 38; the table said 20,
  upstream 15. Table B uses 40. Result on 11-25: toes -0.9 / +4.0 mm, heels -2.2 / +2.2 mm. On 09-19: toes +4.7 /
  +15.6, heels -5.5 / +5.5 (that take measures the two legs 1 cm different, and today's build has its right heel
  10.8 mm under the floor). The foot's own angle (16 degrees down) is kept: the same takes show 16 to 23.

**F3. The T-pose must not move.** Section 4 applies the new hip formula to every pose and expects the T-pose to stay
"to about 0.1 mm". Measured: it would sink 0.12 mm, just over check 2's own limit. Fix: the T-pose keeps upstream's
three lines untouched (it exists to be 1:1 with FreeMoCap), and only other poses use the new rule. T-pose difference
from 1.5.11: exactly 0.

**F4. The shoulders stay straight.** HIHO's neck point is the midpoint of the two shoulders, so the two shoulder bones
always form one straight line in a take. Auto-Rig Pro's point 1.6 degrees forward, which can never occur, and the
chest's tracking constraint would read it as a 1.6 degree chest twist at rest. Table B leaves both shoulders at
upstream's entry (54 bones change instead of 56; the shoulder tip moves about 5 mm).

**F5. Small corrections to this note.**
- Section 2: the feet point straight forward, not "slightly out". The legs angle out about 10 degrees.
- Section 4 is no longer "three edits in two files": see the work order (six small edits in `build_rig.py`, two in
  `properties.py`, the version, one new test).
- `STUDIO_FOR_STUDENTS_DESIGN_2026-10-15.md` build H checks "upper arm 45 degrees below horizontal". After 1.5.12
  that line must read 21 (a doc follow-up, not part of this build).
- For the FreeMoCap note David said "Yes, later" to (section 9, question 4): F1 is a second item for it. Their A-pose
  option leaves the hand 135 to 151 degrees and the fingers 45 degrees away from their own T-pose axes.

**F6. For David to know, nothing to do now.** Any character bound to, or sent motion from, an A-pose rig made by
1.5.8 to 1.5.11 has this hand turn in it. T-pose rigs do not. Old files keep their own rigs and play as they always
did. If he has seen hands sitting wrong on a character since mid-October, this is the cause.

### 10.4 Open, David's call

1. ~~Table B (planner-corrected: rolls, straight shoulders, heel from his takes) instead of the table in section 3?~~
   **ANSWERED 2026-11-27 11:48 PST: "Yes, table B."** The work order's answer line is filled in. The build still waits for his go
   and his choice of Mac.
2. **What does he call the 11-25 motion?** For the preview file's name and the take-log row.
