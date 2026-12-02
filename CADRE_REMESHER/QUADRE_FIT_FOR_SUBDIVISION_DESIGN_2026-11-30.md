# Quadre 0.4.13: "Fit for Subdivision" (design, 2026-11-30)

Written Mon 2026-11-30, 11:10 PST, iMac, David's main session (Fable 5.2). Design only: no add-on code yet.
Builds on Friday's bench (section 29 of `QUADRE_ENGINE_THIN_QUADS_DESIGN_2026-11-10.md`, work folder
`ab_harness/work/fit_2026-11-27/`) and on this morning's trials (`ab_harness/work/fitaddon_2026-11-30/`).
David's goal for the day, his words: "Let's get to something that we can give as a parting gift to our students."

**AS BUILT (13:05 the same day; the record is `QUADRE_v0.4.13_NOTES_2026-11-30.md`).** David's answers: A "Go"
(11:39); B the name stood; C **"Let's go not ticked"** (12:46), after pictures from the real build showed that the
low-poly shape without Subdivision looks rougher with the box on. So the box is OFF by default and its tooltip
reads "For sculpts: places the clean shape so it sits on your sculpt once you add a Subdivision Surface or Multires.
Leave it off to use the low-poly shape as it is". Everything under "The design" below was built as written. All the
gates held. Added after this note: a run on 60 unseen shapes (no failure, no more folded quads, but hard edges the
engine did not keep as lines get moved), and a rule to hold every very sharp edge that was tried and NOT built (it
freezes a sculpt's eye-socket rims too). The text below is the design as it was written at 11:10.

## David, the short version

1. **What it is.** One new checkbox in the Quadre panel, working name **"Fit for Subdivision"**. After Quadre has
   drawn and squared up the quads, it nudges each point so that the shape sits on your sculpt AFTER a Subdivision
   Surface or Multires is added. Today the points sit on the sculpt, and Subdivision Surface then pulls the surface
   off it: bumps go soft, pits fill in, rims melt.
2. **Why this and not the new engine.** It is plain Python inside the add-on students already have. It works on
   Windows and on both kinds of Mac. The new engine cannot reach a mixed class this week.
3. **What it gains** (Friday's and this morning's bench, five sculpts, Quadre's own results): after Subdivision
   Surface the shape lies about a fifth to two fifths as far from the sculpt as it does now, on every sculpt. Eye
   socket rims, pits and knobs visibly come back.
4. **This morning's fix for Friday's problem.** Friday the step crumpled a thin ear drawn with too few quads. The
   cause: points slid sideways toward different places on the sculpt. The new rule: **a point only moves straight
   in or out, never sideways**, and no quad may turn more than 30 degrees. With it the ear stays smooth, gets its
   hollow back, and every shape measures BETTER than with Friday's version. No new folded quads anywhere.
5. **What it does not do.** It cannot draw a feature the quads missed. An ear that came out as a stub stays a stub
   (a smoother, fuller one). That is the new engine's job, later.
6. **One honest trade.** The low-poly shape itself, seen WITHOUT Subdivision, gets a little pointier at tight
   features (its points sit slightly outside the sculpt so that the subdivided surface lands on it). That is why
   it is a checkbox.
7. **What is left alone on purpose:** open borders, hard edges and the quads touching them, the mirror line (it
   stays exactly on the centre plane).
8. **With the box off, the result is exactly Quadre 0.4.12**, file for file. That is tested before anything else.

**Your decisions** (the first two now, the third after you see pictures from the real build):
- **A. Go on the build?**
- **B. The name on the panel.** "Fit for Subdivision" is a working name.
- **C. Box ticked by default, or not.** My recommendation is ticked, because the class workflow subdivides. Your
  call with the pictures.

## What was measured this morning (stand-in, nothing built)

Friday's guarded step (border points held, no new fold) against the new rule (the same, plus "along the normal
only" and "no quad turns more than 30 degrees"), on Quadre 0.4.12's own results from Friday's bench. David's
measure: after Subdivision Surface level 2, how far the original lies from the result, in hundredths of one quad
edge, mean / worst hundredth. Smaller is better. `fitaddon_2026-11-30/out/`, table by `tools/fa_table.py`.

| shape | 0.4.12 as it is | Friday's guarded step | the new rule | folded quads: as it is, then new rule |
|---|---|---|---|---|
| Chibi | 7.18 / 43.5 | 1.81 / 33.3 | **1.49 / 26.9** | 0, 0 |
| bucket | 4.45 / 18.7 | 0.73 / 10.2 | **0.69 / 9.0** | 0, 0 |
| first sculpt | 8.38 / 51.3 | 3.50 / 37.3 | **3.16 / 32.6** | 3, 2 |
| alien tree | 7.53 / 36.7 | 1.85 / 23.7 | **1.66 / 19.4** | 2, 2 |
| student C | 7.60 / 32.9 | 1.60 / 21.0 | **1.37 / 16.3** | 4, 4 |
| Suzanne (open) | 6.68 / 33.7 | 1.98 / 21.0 | **1.74 / 17.6** | not read |
| lumpy ball | 2.43 / 8.0 | 0.58 / 3.1 | **0.58 / 3.0** | not read |
| first sculpt, 0.4.7's result | 8.08 / 49.2 | 3.36 / 38.9 | **3.06 / 34.9** | 5, 5 |

- At the features David judges (mean): Chibi sockets 11.5 to 1.7, first sculpt 18.7 to 10.8, alien tree knob and
  pit 12.5 to 3.6.
- Quads turned more than 30 degrees by the step: Friday's 0 to 28 a shape, the new rule none.
- Other rules tried and not chosen: a 20 degree turn limit (a little fit lost, no visible gain), an edge-stretch
  limit of 30 percent (fit lost), refusing places that face more than 60 degrees away (changes almost nothing).
- **Pictures, Fable's read with labels on** (`fitaddon_2026-11-30/pics/`): `TRY_earC_subd_1` and `_2` (Friday's
  worst case, 0.4.7's ear C: Friday's step gives a pinched ridge and a spike; the new rule gives a smooth, fuller
  stub with a round hollow behind it, no ridge); `TRY_ears_q0412` (0.4.12's three ears keep their height, gain
  deeper hollows, the pits on the body come back; one faint stripe inside the left ear); `TRY_eye_q0412` (rim and
  inner edge crisper, a small kink at the rim's left side); `TRY_knob_q0412` (knob and pit more defined, a small
  bump reappears). In none is the result worse than 0.4.12 as it is.
- Not in the stand-in: symmetry, the add-on's own nearest-point search with its reach and facing tests, hard
  edges, thin shells, a student's dense sculpt. Those are the build's gates below.

## The design

**Where.** At the end of `relax.finish_quads` (after its 60 rounds, before the points are written back), so it
runs on the half shape before the mirror step, exactly where the pass already knows which points are borders,
which sit on kept lines and which sit on a mirror plane. New code in `quadre/relax.py` only, plus one property, one
panel line and the plumbing in `operator.py`.

**Each of 5 rounds:**
1. For every point, where Subdivision Surface will finally put it: the Catmull-Clark limit rule for a point with
   n edges, `(n*n*p + 4*sum(edge neighbours) + sum(far corners of its quads)) / (n*(n+5))`.
2. The nearest place on the original to that, through the pass's own `snap` (so its reach of half a quad edge,
   its "wrong side of a thin wall" test and its "wrong piece" test all apply). A refused place = no move.
3. The move is the difference, **reduced to its part along the point's own normal** on the quad mesh.
4. Guards: any quad that the round's moves would fold (and that was not folded before the step), or turn more
   than 30 degrees from where it faced before the step, gets its four points' moves halved, up to four times,
   then those points do not move this round.
5. Mirror-plane points are put back exactly on their plane.

**Symmetry.** The limit rule and the normals are worked out on the WHOLE shape, not the half: the half's points
and quads are mirrored in memory (plane points shared, both planes when X and Y are on), so a point on the centre
line sees its neighbours on both sides. Only the half's own points are moved.

**Held, never moved by the step:**
- every point the pass already holds or slides (open borders, kept lines, corners), and any point not in a quad
  or touching a face that is not a quad;
- **around hard edges:** every point that shares a quad with a point on a kept line that is not an open border.
  So hard edges and the quads touching them stay exactly as 0.4.12 leaves them. (Friday: on a hard-edged part the
  step only chases the rounding of the edges, which a student holds with a crease or a bevel.)

**When it does not run at all:** the box is off; the finishing pass itself was skipped; the kept lines could not
be read (then hard edges cannot be told apart, so it stays off for that run). If the step raises an error, the
pass's own result is kept and a line is printed to the console.

**What the student sees.** One checkbox under Symmetry. Tooltip: "Places the clean shape so it sits on your
sculpt once you add a Subdivision Surface or Multires. Turn it off to use the low-poly shape as it is." No new
message, no new step in the status line (it adds about a second).

**Version.** 0.4.13 = 0.4.12 + this one change.

## Gates (the build is not offered to David until all pass)

- **A. Box off = 0.4.12, file for file.** The six-case suite and the five bench sculpts, results compared by
  checksum against the 0.4.12 zip's. `ab_harness/test_child.py` passes.
- **B. Box on, the five sculpts at Friday's counts:** David's measure falls on every shape to about what the
  stand-in gave; no more folded quads than with the box off; seconds recorded.
- **C. Symmetry (the class case):** the full Chibi sculpt with X: the result is exactly mirrored, the centre line
  is on the plane, the measure falls as without symmetry. And the math: the limit positions worked out on the
  half with its mirror in memory equal those of the real whole shape.
- **D. Open shape (Suzanne):** border points identical to the box-off run.
- **E. Hard-edged part (the bracket):** points on hard edges and in the quads touching them identical to box off.
- **F. Thin shell (the Goblin Armor):** comes through whole, no more folded quads, the measure not worse.
- **G. As a student would:** fresh install and upgrade over 0.4.7 from the zip in clean Blender 5.2 LTS and 5.3
  folders; the checkbox shows in the panel (screen grab).
- **H. Pictures for David:** per sculpt, after Subdivision Surface: his original, what students have now (0.4.7),
  0.4.13 with the box on. Close-ups at the features he judges. Also the low-poly shape itself, box off against on.

## What to hold

- The numbers above are from a stand-in on the bench's 150,000-triangle originals, one run a shape.
- "Along the normal only" was chosen on eight results and three sets of pictures, today. It is new.
- Nothing has run on the corpus of 60. A corpus run through the add-on with the box on (does anything break,
  does any shape get more folded quads) is worth making before students get it, if the day allows.
- Not built on the Windows side: the step is numpy and Blender's own nearest-point search, both already used by
  the pass on Windows. No Windows machine has run 0.4.11, 0.4.12 or this.
- Commits are the laptop's (the iMac's `SOFTWARE/.git` is broken).
