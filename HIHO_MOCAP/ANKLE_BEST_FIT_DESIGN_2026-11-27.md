# Lock Feet: the ankle keeps its best-fit height (design, 2026-11-27)

**Status (2026-11-27 21:41 PST, iMac): BUILT `1.5.13`, see the work order (`ANKLE_BEST_FIT_WORK_ORDER_2026-11-27.md`). Not installed, not committed.**

Written by Fable 5.2 (planner) on the iMac, 2026-11-27 14:25 PST, on David's go ("Yes, plan the fix"). This is rank 1
of `LOCK_FEET_REVIEW_2026-11-27.md`. **Design only: no add-on file was edited, no zip built, nothing installed, nothing
committed.** Work order for the build: `ANKLE_BEST_FIT_WORK_ORDER_2026-11-27.md`.

## For David (the short version)

- **The bug is real.** I checked it myself, two different ways, through the real Lock Feet button. On the crouch take
  and TANTRUM, about 1 in 8 of the frames Lock Feet touches puts the ankle flat on the floor by mistake, and the leg
  and body drop with it for a frame and pop back.
- **The fix is one small change in one function.** No dial, no button, no message changes. Unlock Feet works as before.
- **What you will see:** the sudden body pops are gone (big ones: from 119 on the crouch take and 82 on TANTRUM to none
  on all four takes). Knee jumps drop to about half on the crouch take and the TA's, and to under a third on TANTRUM.
- **What it does not fix:** the body still rides up and down with the feet, and now a little higher than before (on a
  typical frame about three quarters of a centimetre more on the crouch take, a quarter on TANTRUM, almost nothing on
  the TA's). That is the next fix on the list (the body stays put, the leg bends).
- **My recommendation:** ship this one alone, for students and the studio, and change no default. Two questions for you
  are at the bottom.

---

## 1. What is wrong

After Lock Feet puts a heel and toe on the floor, it works out a new ankle height so the foot keeps its length
(`core/foot_locking.py`, `_solve_ankle_z`). The sum it solves has up to three answers. One of them is the best fit.
When heel and toe are both flat on the floor, another answer is "ankle flat on the floor too", and that one is the
**worst** fit, not a good one. The code keeps "the answer at or above the foot that is nearest to where the ankle was
recorded" and never asks which kind of answer it is. When the recorded ankle is low, the worst fit is nearer, and it
wins. Because Lock Feet then moves the knee, the hip and the whole upper body by the same amount as the ankle, the leg
and body drop with it.

This is HIHO's own code (deviation g of `FOOT_LOCKING_DESIGN_2026-08-11.md`), not FreeMoCap's.

## 2. My own check (not taken from the review)

Two methods that have to agree: the exact test for "best fit or worst fit" (the sign of the curve's second
derivative), and a brute-force search of every height from the foot up to 30 cm above it. They agreed on every one of
the 18,204 ankle frames Lock Feet re-solves on the four takes. Script: `MEDIA/LOCK_FEET_REVIEW_2026-11-27/ankle_fix/verify_roots.py`.

| Take | Worst fit kept, left foot | Worst fit kept, right foot | How far from the best fit (typical) |
|---|---|---|---|
| 11-16 crouch | 353 of 2,787 frames (13 in 100) | 540 of 3,144 (17 in 100) | 5.5 and 5.2 cm |
| 11-18 the TA | 44 of 2,925 (1.5 in 100) | 58 of 2,975 (2 in 100) | 8.1 and 7.8 cm |
| 11-18 treadmill (level load) | 183 of 860 (21 in 100) | 0 of 259 | 6.7 cm |
| 11-25 TANTRUM | 238 of 2,535 (9 in 100) | 373 of 2,719 (14 in 100) | 5.0 and 6.2 cm |

These match the review's numbers. Every one of those frames has heel and toe level on the floor, as the claim says.

Then the same thing through the **real Lock Feet button** (a background Blender of my own, the add-on from the 1.5.12
zip in a throwaway settings folder, Blender 5.2 LTS and 5.3, same numbers on both):

| Take | Worst-fit ankle frames, today | With the fix | Knee jumps (over 1 cm in one frame), today | With the fix | Body jumps over 2 cm in one frame, today | With the fix |
|---|---|---|---|---|---|---|
| 11-16 crouch | 890 | 0 | 237 | 116 | 119 | 0 |
| 11-18 the TA | 103 | 0 | 71 | 41 | 31 | 0 |
| 11-18 treadmill (as Load Take loads it) | 260 | 0 | 17 | 7 | 10 | 0 |
| 11-25 TANTRUM | 611 | 0 | 135 | 38 | 80 | 0 |

(The review's knee counts, 234 / 73 / 134 falling to 116 / 41 / 38, are confirmed. The small differences on the
"today" side, 237 against 234, are the bug itself: a rounding difference flips a handful of frames between the two
answers.)

**One thing I did not re-measure:** the review's foot-angle numbers (the foot turning 3 to 21 degrees on flat plants,
2 to 4 with the fix). I have no reason to doubt them, but they are the review's, not mine.

**One thing I found wrong in the review's tools:** its stand-in for the fix (`solve_best` in
`scripts/standin_variants.py`) tests "is this a best fit" with a wrong factor (6 where the sum has 3). On these four
takes it gives the right answer anyway (identical to my rule to the last digit), so the review's numbers stand. The
build must not copy it.

## 3. The rule

**Keep the highest answer.** Nothing else.

Why this and not "keep best fits only, nearest to where the ankle was":

1. **The highest answer is always a best fit.** For this particular sum that is a mathematical fact, not a
   measurement (the last place the curve turns is always a valley), so no "which kind is it" test is needed, and
   there is no factor to get wrong. Checked anyway: true on all 18,204 take frames and on 2,000 made-up feet.
2. **It no longer looks at where the ankle was recorded,** so one noisy ankle frame cannot tip the choice. The answer
   depends only on where the heel and toe are and how long the foot is.
3. **It changes exactly the broken frames and nothing else.** On the four takes the frames that get a different ankle
   are exactly the worst-fit frames (353 and 540, 44 and 58, 183 and 0, 238 and 373). Every other re-solved frame comes
   out the same to the last digit.

### The open questions, settled by counting

- **Can two best fits both sit above the foot, so the choice could still flip?** No: **0 frames of 18,204.** With heel
  and toe level it cannot happen at all (the two best fits mirror each other above and below the foot). And the rule
  no longer has a "nearest" step that could flip. "Best fit nearest the recorded height" gives the identical result
  on all four takes (measured, 0.0 mm apart), and "nearest the previous frame's answer" would too, because there is
  never a second best fit to choose from. So there was nothing to choose between on knee jumps, and the simplest rule
  wins.
- **What if no best fit exists above the foot?** This happens on 377 frames of 18,204 (38 and 188 on the crouch take,
  53 and 90 on the TA's, 6 and 2 on TANTRUM, none on the treadmill take). In every one of them the heel and toe are 6 to
  24 cm apart in height (one point is held on the floor while the other is up in the air) and the sum has a single
  answer, which sits between the two points. Today's code keeps that single answer. The new rule keeps the same one, so
  these frames do not change. I measured the two alternatives and both are worse: pushing the ankle up to the higher
  point gives 111 / 46 / 0 / 38 knee jumps and makes the biggest body move on the TA's take 7.9 cm instead of 5.8;
  leaving the ankle where it was recorded gives 121 / 46 / 0 / 40. (With the rule: 116 / 41 / 0 / 38.)
- **Does any dial, button, message or the Unlock store change?** No. The function keeps its name and its inputs. Lock
  Feet's report line, its four dials, Unlock Feet and the undo store are untouched. Checked through the real buttons:
  Unlock Feet gives the take back exactly (all 81 points), a second press of Lock Feet gives the same result as the
  first, frame numbers are untouched, heights only (nothing moves sideways), no bad numbers.

## 4. What still jumps after the fix, and whose job it is

Knee jumps left (over 1 cm in one frame, both legs): crouch 116, the TA 41, treadmill 0 (level load), TANTRUM 38. Sorted
by cause (`ankle_fix/remaining.py`):

| Take | The recorded ankle itself jumped (the best fit stayed calm) | The best-fit height jumped | The change switches on or off at the edge of a plant |
|---|---|---|---|
| 11-16 crouch | 95 | 13 (+2 mixed) | 6 |
| 11-18 the TA | 11 | 19 (+5 mixed) | 6 |
| 11-25 TANTRUM | 28 | 7 | 3 |

The biggest group is not the ankle solve at all. Lock Feet hands the leg "new ankle height minus recorded ankle
height". When the recorded ankle jitters and the new height is steady, the whole leg and the body receive that jitter
upside down. That is how "Knees absorb" works today (the leg slides as one stiff piece), and it is fix 2 of the
review, not this one. The plant-edge jumps (3 to 6 per take) are the same family. The best-fit height itself jumps on
7 to 19 frames per take. Some of that is where the foot's points are recorded further apart than the foot is long, so
the best fit is honestly close to the floor and sensitive to small changes (the best-fit ankle is under 3 cm above the
foot on about 4 to 12 in 100 re-solved frames, 1 in 100 on TANTRUM's right foot). Those frames are the same today.

**None of this is in scope here.** One change at a time: this build changes which answer the ankle keeps, and nothing
about how the leg and body follow it.

## 5. The side effect, and what I recommend

The review saw it and it is real: with the fix, the body rides a little higher, more steadily.

| Take | Body lift on a typical frame, today / with the fix | Body lift, 1 frame in 20 is at least, today / fix | Biggest, today / fix | Body jumps over 5 mm in one frame, today / fix | Over 2 cm, today / fix |
|---|---|---|---|---|---|
| 11-16 crouch | 0.5 / 1.2 cm | 3.2 / 3.8 cm | 6.5 / 7.5 cm | 273 / 159 | 119 / 0 |
| 11-18 the TA | 0.6 / 0.65 cm | 2.4 / 2.7 cm | 4.7 / 5.8 cm | 98 / 64 | 33 / 0 |
| 11-18 treadmill (level load) | 0 / 0 cm | 0.1 / 2.6 cm | 4.1 / 4.1 cm | 6 / 0 | 6 / 0 |
| 11-25 TANTRUM | 0.2 / 0.5 cm | 2.0 / 4.0 cm | 6.2 / 6.5 cm | 224 / 137 | 82 / 0 |

Why: the recorded feet sit a little under Blender's floor (review 4.4). Lock Feet lifts them onto it, the ankle
follows, and by today's design the whole leg and body follow the ankle. That part was always there. Today's lower
numbers are partly the bug pushing the body **down** on the broken frames, which pulled the averages down. So the fix
does not add a new fault; it stops hiding an old one behind a worse one. The pelvis tip does not change (1 frame in 20
is at least 11 / 12 / 7 degrees after, against 11 / 12 / 8 before), and the feet reach the floor exactly as well as
before (planted points more than 1 cm off the floor: 7 / 21 / 9 in 100, same as today).

What I measured as possible companions, and why I do not recommend them:

- **"Knees absorb" default from 1 to 0.5, with the fix.** Knee jumps almost vanish (10 / 7 / 0 / 0) and the body lift
  halves. But the feet stop reaching the floor: planted points more than 1 cm off go from 7 to 11 in 100 on the crouch
  take and from 9 to 25 in 100 on TANTRUM. That gives back what Lock Feet is for. Not a default for students. (The dial
  is already there for anyone who wants to try it on a take.)
- **"Steady the body" default off.** The head and hands stop moving, but the hips still move, so the trunk gets
  squashed and stretched by up to the same 6 to 7 cm. Worse than today.
- **Building fix 2 into this build.** Fix 2 (the body stays where the cameras saw it, the leg bends) is the real cure
  for everything in this section and in section 4. It is a design of its own (how a nearly straight knee takes the
  change is the hard part, review section 6), and it should be measured against a Lock Feet whose ankle is already
  right.

**Recommendation: ship fix 1 alone, for the student build and the studio track, with no default changed.** It removes
every big pop on all four takes, changes nothing a student can click, and costs a quarter to three quarters of a
centimetre of extra body lift on a typical frame. Then design fix 2 as the next Lock Feet change.

## 6. What changes, what does not

Changes: one function in `core/foot_locking.py` (three lines of logic, its comment, one line of the file's header
comment); an addendum under deviation g in `FOOT_LOCKING_DESIGN_2026-08-11.md`; a new headless test; the version
number.

Does not change: how plants are found, the ease in and out, the floor and contact dials, "Knees absorb", "Steady the
body", the report line, Unlock Feet and its store, Load Take, Bake, anything about hands. The undo-store question
(review 4.9 and section 7, the clash with Steady Hands) is not touched and is still open.

## 7. Version number

The tree and the iMac's two Blenders are at 1.5.12 (not committed; the laptop is on 1.5.11). **This build takes the
next free number at build time.** Steady Hands also wants "the next free number after 1.5.12". Whichever is built
first takes 1.5.13 and the other moves up one. The work order makes the executor check before it writes a number, and
stop if it is not clear. Because this fix is tiny and touches no file Steady Hands plans to touch (Steady Hands plans
a new `core/steady_hands.py`; this touches `core/foot_locking.py` only), I suggest it goes first.

## 8. Questions for David

1. **Ship it alone?** My recommendation is yes: the ankle fix by itself, no default changed, with the body riding
   up to three quarters of a centimetre higher on a typical frame until fix 2. Or would you rather it waits and ships together with
   fix 2?
2. **Which goes first, this or Steady Hands?** They do not touch the same files, so either order works. I suggest this
   one first because it is small; it would be 1.5.13 and Steady Hands the number after.

After the build, the place to look: TANTRUM, frames 941 to 983, Lock Feet against Unlock Feet. Today the right leg and
the hips drop and pop at 982 to 983. With the fix they should not.

## 9. Evidence

All in `SOFTWARE/MEDIA/LOCK_FEET_REVIEW_2026-11-27/ankle_fix/` (README there): `verify_roots.py`, `rules.py`,
`rules2.py`, `remaining.py` and their `results_*.json`; the edit script and the expected file for the build; the test.
The test was run by the planner against a throwaway copy of the 1.5.12 zip with the one file replaced: it fails on
1.5.12 as built and passes with the fix, on Blender 5.2.0 LTS and 5.3.0.


## 9. David's answers (2026-11-27 21:36 PST)

1. Ship it alone? **Yes**: "Ankle fix now, alone (Recommended)".
2. This or Steady Hands first? **This one first**, as 1.5.13; Steady Hands next (1.5.14).
Install is still on his separate go (work order step 9).
