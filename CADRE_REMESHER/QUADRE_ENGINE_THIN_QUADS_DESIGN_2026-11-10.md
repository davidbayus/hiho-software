# Quadre engine: thin quads across a sharp bend (design note, before any code)

2026-11-10, 14:26 PST, iMac, Fable 5.2. David's pick this afternoon, over symmetry: "Thin quads at bends".
Engine at ecb3375. Nothing is built. This note is the plan and the controls; the work order for Opus comes after
David has read section 1 and the corpus result is in.

Reads with: `QUADRE_ENGINE_STAGE1_NOTES_2026-11-10.md` section 10 (his blind picks and the measurement that
matched his eye) and `QUADRE_ENGINE_STAGE1_FORM_DESIGN_2026-11-10.md` (the form term this step leans on).

---

## 1. Plain English

**What you saw.** On the Chibi you picked Exoside by "the way the ring density around the eyes gives it away".
Exoside fits about five rings across the rim of an eye socket. The engine fits two, with the same number of quads.

**Why.** When the engine meets a sharp bend it makes its quads smaller, but it shrinks them in both directions at
once, so they stay square. A small square quad costs a lot: to get one more ring across the rim it also has to
add more quads all the way around the rim. Exoside does not do that. Across the bend its quads are short, along
the rim they stay long. Measured on the Chibi: one in six of Exoside's quads is thinner than two to one. In the
engine it is one in a thousand.

**The change.** Each quad has two directions. Today both get the same size, set by the sharpest bend at that
spot. The change is that each direction gets its own size, set by how much the surface bends along that
direction. Walking across an eye rim the surface turns hard, so that side of the quad gets short. Walking along
the rim the surface barely turns, so that side stays long. The quads saved along the rim are spent on more rings
across it.

**What should not change.** A ball bends the same in every direction, so its quads stay square and it should
come out as it does today. Flat and gently curved areas stay as they are. The switch is off unless asked for,
so today's results stay exactly the same until you have looked at pictures and said yes.

**What it leans on.** This only works where the quads already line up with the rim, which is what this
morning's "follow the form" setting does. So it is tested with that setting on.

**What could go wrong, said up front.**
- The last cleanup pass of the engine likes square quads. It may quietly square them up again. That is checked
  before anything else is judged.
- Very thin quads are bad for sculpting and animation. There is a limit on how thin (section 4.4), and the
  number is yours to set once you have seen pictures.
- The layout step fails on some shapes already. More uneven sizes could make it fail more. If it fails with
  the switch on, it tries again with the switch off, the same safety net the form setting has.

**How we will know.** Three shapes with a known right answer first (section 5). Then the same blind sheets you
ranked this morning, remade. The number to move is the one that matched your eye: quads thinner than two to
one on the Chibi, 0.1 percent now, Exoside 16.7 percent. And the rings across the eye rim, counted.

---

## 2. What the engine does today (read in the source, ecb3375)

- `sizing_field` (`src/quadre_base.h`, line 107) returns ONE number per triangle of the working mesh: `h`, the
  quad size there as a fraction of the normal quad.
- It gets there in four moves: (a) per triangle, a bend tensor from its three edges (fold angle times edge length
  times edge direction); (b) it keeps only the LARGER of the two bends, as a plain number, and throws the direction
  away; (c) that number is smoothed over the mesh (`--size-smooth`, default 4); (d) Exoside's measured rule: no
  shrink under 20 degrees of bend per quad edge (`size_b0`), above that `sqrt(20 / bend)`, raised to
  `2 * adaptivity`; then the gradation limit (a quad may grow at most 1.3 times per quad length).
- Where it enters the layout (`quadre_base.h`, line 2358 on): each triangle carries four field vectors (the two
  quad directions and their opposites, three numbers each, twelve in a row of `extf`). All twelve are divided by
  the same `h`. A longer vector means more grid lines per distance in that direction, so a smaller quad that way.
- The layout step (`metriko/igm/parameterization.h`) takes the vectors as they are and only normalises their
  mean length (`avg_norm`). Nothing in it requires the two directions of a triangle to have the same length.
  **This is read from the source, not yet run.** Step 0 below is the run that proves it.

So the square quads are not a law of the layout. They come from move (b), which drops the direction, and from
dividing all four vectors by one number.

---

## 3. The change

### 3.1 Keep the direction of the bend

Build the bend tensor in 3D instead of in each triangle's own flat frame: per triangle, the sum over its three
edges of `w * e e'` where `e` is the edge's unit direction in space and `w` is the same weight as today (half
the fold angle times the edge length, over the triangle's area). Six numbers per triangle (a symmetric 3 by 3).

Why 3D: the smoothing in move (c) averages neighbours. A plain number can be averaged as is. A tensor written
in each triangle's private frame cannot, the frames differ. In 3D all triangles share one frame, so the six
numbers are smoothed with the same solve as today, six right-hand sides instead of one, one factorisation.

### 3.2 One size per direction

For a triangle with smoothed tensor `T` and field directions `u` and `v` (unit vectors in space, at right
angles, already in `extf`):

    bend_u = | u' T u |        how much the surface turns walking along u, per quad edge
    bend_v = | v' T v |
    h_u = rule(bend_u)         the same Exoside rule as today, same b0, same adaptivity
    h_v = rule(bend_v)

`h_u` is the quad's length along `u`. The vectors `u` and `-u` are divided by `h_u`, `v` and `-v` by `h_v`.

Properties that fall out, no extra rules needed:
- A ball: `T` is the same in every direction, so `bend_u = bend_v`, square quads, as today.
- A rim with the field lined up: across the rim the bend is large, along it near zero. Short across, long along.
- A rim with the field at 45 degrees to it: both directions see the same half-strength bend. Square quads, a
  little larger than today's. So where the form term has not lined the field up, the change does little, and
  it does it safely. It cannot make thin quads lying diagonally over a rim.
- A saddle (bends up one way, down the other): the absolute value treats both as bends. Same as today.

### 3.3 The blend knob

`--aniso A`, 0 to 1. With `h_iso` = today's single size at that triangle:

    h_u(A) = h_iso^(1 - A) * h_u^A        and the same for v

`A = 0` is today's engine and takes today's code path untouched (byte-identical, checked). `A = 1` is the full
change. The sweep runs 0.5 and 1.

### 3.4 The limit on thinness

`--aniso-max R` (default 3): after the rule, the longer side is cut back so that long over short is at most `R`.
Exoside's own thin tenth on the Chibi sits at 2.4 to 1. The sweep runs 2 and 3. David sets the shipped number.

### 3.5 The pieces that have to follow

- **Gradation.** Today one number per triangle is limited to grow 1.3 times per quad length. Now each direction's
  size is limited separately, same loop, run on `h_u` then on `h_v`. Open point: `u` on one triangle may be `v`
  on its neighbour (the field's labels turn at seams). The loop must compare each direction with the neighbour's
  direction that is nearest to it in space, not the one with the same label. This is the one fiddly part.
- **The count.** Today: quads added = area average of `1 / h^2`. Now: area average of `1 / (h_u * h_v)`. The grid
  scale uses the mean of the vector lengths as today (it is what `avg_norm` divides out).
- **The count fix.** `--count-requantize` is unchanged and stays on in every test here.
- **The safety net.** A layout that fails with `--aniso` on is run once more with it off, and the log says so
  (a line starting `aniso:`), the same pattern as `form:` and `sizing:`.
- **The log.** One line: the share of triangles where the two sizes differ by more than 1.5 and by more than 2,
  and the count the curves add.

### 3.6 What is NOT in this step

No change to the field solve, the form term, the feature finder, symmetry, the finishing pass, or the default.
No thin quads at hard creases as a goal (hard-edged parts are on hold; if they get them for free, note it).

---

## 4. Risks, each with its check

1. **The layout step does not really accept two lengths.** Step 0: on the ball, divide `u` by 0.5 everywhere and
   leave `v` alone, a throwaway test switch. Expect two-to-one quads everywhere and the same 8 poles. If not,
   STOP: the note is wrong and comes back to Fable.
2. **The finishing pass squares the quads again.** Measure the thin-quad table on the engine's raw output and
   again after the finishing pass (`--no-refine` against the default, then the scratch operator's finish). If the
   share of thin quads drops by more than a third, STOP and report both tables. The cure would be a design
   question (a relaxation that keeps a target shape), not something to patch in passing.
3. **More failed layouts.** Count, on the bench and then on the corpus sample, shapes that finish with the switch
   off and fall back with it on. Any at all is reported by name.
4. **Uneven sizes the layout cannot follow.** Sizes per direction are a harder ask than one size (the layout
   solves a best fit, and thin next to square has to blend). Seen as: quads thin where no bend is, or wavy rings.
   Checked in pictures, by the image protocol, at the Chibi's socket and the bucket's rim.
5. **Poles go up.** Poles before and after on every shape. More than a tenth more on any sculpt is reported.

---

## 5. Controls first (known right answers; Exoside's result on the same shape is the reference)

| shape | the right answer | passes when |
|---|---|---|
| ball | nothing changes | 8 poles; thin-quad share within 1 point of the switch-off run |
| capsule | body rings stay evenly spaced, caps square | 8 poles; no quad thinner than 2 to 1 unless Exoside's has them |
| bent limb | as the capsule, plus tighter rings on the inside of the bend only if Exoside does it | 8 poles |
| NEW: a coin with a rounded edge (a short cylinder, its two rims filleted) | more rings across each rounded rim than with the switch off, long quads around it, flat faces untouched | rings across the fillet counted: more than switch-off, within one of Exoside's |
| Chibi socket rim (the target) | rings across the eye rim | counted on a matched close-up: switch-off 2, Exoside 5; pass at 4 or more |

The coin is new and needs making (Blender, headless, a cylinder with a bevel modifier applied, then a subdivide
so it is dense; saved beside the other controls). Exoside is run on it once, by hand in David's Blender or from
the existing harness, whichever the harness already does for controls. If that needs his Blender, ask him.

---

## 6. What is measured on the bench

Same shapes and same run path as stage 1 (the scratch operator, finishing pass on, no symmetry,
`--form 1 --count-requantize` on both sides of every comparison):

- The thin-quad table (median long over short, the thin tenth, percent thinner than 2 to 1): Chibi, bucket,
  first sculpt, alien tree, armor. Exoside's row beside each.
- The ruler's four columns as in stage 1 (loops, corners, detail, count), same script.
- Poles, seconds, and whether anything fell back.

---

## 7. Steps, in order, one change at a time

After every step: with `--aniso` absent, the four suite shapes are byte-identical to ecb3375.

0. The throwaway two-lengths test on the ball (risk 1). No commit.
1. The 3D tensor and its smoothing, used ONLY when `--aniso` > 0. A debug line prints, on the ball and the
   capsule, the old larger bend against the new tensor's larger bend; they should agree within a few percent.
2. Sizes per direction into `extf`, the count, the log line, the flag `--aniso A`. Controls.
3. Gradation per direction (3.5). Controls again.
4. The limit `--aniso-max R`. Controls again.
5. The fall-back and its log line.
6. Risk 2: raw against finished, on the Chibi and the coin.
7. The bench (section 6), A = 0.5 and 1, R = 2 and 3. Four runs a shape, one at a time.
8. Blind sheets for David: Chibi, bucket, armor, the same views as this morning; Exoside, the engine today
   (`--form 1 --count-requantize`), the engine with the best `--aniso` setting. Keys closed.

Commits are the engine's own repository only (`git -C SOFTWARE/QUADRE_ENGINE`), one per step from 1 to 5.

---

## 8. The gate, and the stop rule

**Passes the bench when all hold:** every control in section 5; Chibi quads thinner than 2 to 1 at 8 percent or
more (from 0.1; Exoside 16.7); rings across the Chibi's eye rim 4 or more; the ruler's detail column better on
at least three of the four sculpts and worse on none by more than 0.05; loops and corners no worse than 0.5 on
any shape; no shape falls back that finished before.

**Then his eye decides.** The bench passing only earns the blind sheets. It becomes part of the default only on
his word, after the corpus sample has been run with it.

**Stop and report, do not push on, when:** step 0 fails; the finishing pass undoes it (risk 2); the controls
fail after step 3 or 4 and one honest retry of that step; or the sweep in step 7 shows no setting that moves
the thin-quad share past 4 percent. Each of those is a finding worth a page, not a reason to try a fifth idea.

---

## 9. David's answers (2026-11-10, 14:49)

His words: "I would look to Exoside's own limits for this." "I don't want to cater to the extreme ... we want to
speak to a generality of objects, not the extremes. We want to focus our efforts on the corpus, not the one-offs.
But I do say that the goblin armor does represent an extreme. And it's always good to have an extreme in the
repository as well as something to work towards." "That one-to-one parity is what we want."

What that settles for this step:

1. **The limit on thin quads comes from Exoside, measured, not from a number picked by eye.** Before step 4, measure
   Exoside's thinnest quads (the thin tenth and the thinnest hundredth, long over short) on its results for the
   bench sculpts and for the corpus shapes it has results for. `--aniso-max` starts at that measured value. The
   sweep at 2 and 3 in step 7 is replaced by: the measured value, and one step either side.
2. **The Goblin Armor is on the bench and NOT in the gate.** It is the kept extreme: run every time, its numbers
   and a picture reported, never the reason a step passes or fails. Section 8's gate is the controls, the sculpts
   and the corpus sample.
3. **The gate leans on the corpus.** After the bench, the same fixed corpus sample as stage 1 is run with the
   switch on, and "no shape falls back that finished before" is judged there as well as on the bench.

A separate question he raised, NOT part of this step (see the handoff, 14:49 block): how thin a WALL can be before
a shape is outside what any remesher should be asked to do, with Exoside's own breaking point as the line.

---

## 10. Step 0, rewritten before it is run (2026-11-24, iMac, Fable 5.2; engine 7deb273)

Picked up two weeks later. The surface-rebuild work that came first is at 55 whole of 60 on the corpus. Step 0 of
section 7 has not been run. Reading the source again today changed it in two ways.

**10.1 The test in section 7 asked for something impossible.** "Divide `u` by 0.5 everywhere and leave `v` alone"
treats `u` and `v` as two fixed directions. They are labels. Across a seam of the field the labels swap: the lines
called `u` on one side carry on as the lines called `v` on the other. Asking for twice as many `u` lines everywhere
asks for twice as many lines to arrive at every seam as leave it. On a ball that request contradicts itself, and
whatever came out would have told us nothing about the real change. The real change (section 3.2) never works from
labels: each direction's size comes from a tensor in space, so the same line gets the same answer on both sides of
a seam. The test has to be built the same way.

**The new test: a direction fixed in space.** Every field vector `d` (unit, in space) is lengthened by

    1 + k * cos^2(angle between d and the world's Z axis)

A vector along Z is lengthened by `1 + k`, a vector across Z is left alone, anything between changes smoothly. A
longer vector means more grid lines per distance that way, so a shorter quad that way. On the capsule (its barrel
runs along Z) the right answer is known in advance: on the barrel, quads `1 + k` times shorter along the barrel than
around it; on the cap tops, where both directions lie across Z, square quads; 8 poles as today. This is section
3.2's own code path with a made-up tensor (`T = k z z'`), so nothing learned here is thrown away.

**10.2 What the engine's last map does (read in the source today, not known on 11-10).** After the whole-number
layout, the engine relaxes the map once more (`seamless_slim` in metriko's `tutte/tutte_slim.h`). That step holds
only the poles (and hard-edge points) and pulls every triangle toward its true size and shape on the surface. In
plain words: it wants even, square quads everywhere, and the only things that stop it are where the poles sit and
how many whole quads the layout put between them. Sizes survive it today because those whole numbers survive it.
Whether a per-direction size survives it is exactly what step 0 measures. Section 4's risk 1 named the first map;
this last map is the likelier place to lose thin quads.

**10.3 The number that answers it.** For every quad of the result, from its own edges: `L1`, `L2` (the mean lengths
of its two pairs of opposite sides) and the two side directions `d1`, `d2`. What was asked of that quad is the ratio
`r_asked = (1 + k (d2.z)^2) / (1 + k (d1.z)^2)`; what came out is `r_got = L1 / L2`. Over all quads, the slope of
`ln r_got` against `ln r_asked` (least squares through zero). Slope 1: the engine delivers the quad shapes it is
asked for. Slope 0: it ignores the request. The number needs no labels and works on any shape.

**10.4 Three outcomes, decided before the run (capsule, k = 1, raw output):**
- **Slope 0.8 or more: the mechanism works.** Go on to steps 1 to 5 of section 7 as written.
- **Between 0.3 and 0.8: the last map takes part of it back.** Stop. The cure is known in outline (give the last map
  a target shape per triangle, stretched by the same per-direction sizes, in place of "true size and shape") and
  gets its own design section before any code, because it changes a step every result passes through.
- **Under 0.3: the request is ignored.** Stop. Same cure, now the first job.

In every case also reported: poles (8 expected), the quad count against the switch-off run, and the same slope after
the engine's own relaxation (the default, without `--no-refine`), which is section 4's risk 2 one stage early.

**10.5 How it is built.** One block in `src/quadre_base.h`, read from the environment (`QUADRE_ANISO_PROBE=k`),
placed after the sizing block and before the first map. Absent, the code path is today's and the output
byte-identical (checked on the capsule and the ball before and after). It is NEVER committed: the diff is saved as a
patch beside the results and the file put back. Run with the sizing rule off (`--adaptive 0`) so the probe is the
only thing shaping sizes, and with the count correction off (`--no-count-fix`) so nothing rescales the answer.
Work order: `QUADRE_ENGINE_THINQUADS_STEP0_WORK_ORDER_2026-11-24.md`.

---

## 11. Step 0 run: the mechanism works, and one thing the pass mark could not see (2026-11-24, 17:10; Opus ran it, Fable measured and read it; engine c15ae15, nothing committed)

Work folder `ab_harness/work/thinquads_2026-11-24/` (`STEP0_REPORT.md`, `step0_probe.patch`, `aspect_probe.py`,
Fable's `fable_bins.py`, pictures in `look/`). The probe was added, used and taken out again; the engine is back at
c15ae15, clean, rebuilt, and the capsule byte-identical to before.

Two of my checks in the work order were wrong, and Opus stopped at the first, correctly. (a) "The probe's line must
be in the log": the engine deletes a child's log when its pass succeeds, so the line cannot survive a good run. That
the probe ran is shown by the counts instead: without the variable every result is byte-identical to before; with it
the capsule's count goes to 1.41, 1.82 and 2.72 times for k = 0.5, 1, 2. (b) "Today's capsule barrel is square":
it is 1.24 to 1 (48 quads around where about 59 would be square; the layout's whole numbers round down). So the
numbers below are read against today's result, not against "square".

**11.1 The pass mark of 10.4: passed.** Capsule, raw output:

| asked along the barrel | side along the barrel | side around | long over short | poles | slope |
|---|---|---|---|---|---|
| nothing (today) | 0.0527 | 0.0654 | 1.24 | 8 | - |
| 1.5 to 1 | 0.0386 | 0.0654 | 1.70 | 8 | 1.32 |
| 2 to 1 | 0.0303 | 0.0654 | 2.16 | 8 | 1.16 |
| 3 to 1 | 0.0207 | 0.0641 | 3.09 | 8 | 1.08 |

The side around the barrel does not move; the side along it shrinks as asked; the rings stay straight and even
(matched close-up `look/fable_capsule_top_crop.png`). After the engine's own relaxation (the default): 2.16 again
(slope 1.05). So neither the first map nor the last map nor the relaxation takes the thin quads back **when the same
thing is asked all along a patch**. Risk 1 of section 4 is retired, and the last map (10.2) is not the obstacle I
expected there.

**11.2 What the pass mark could not see: a request that changes along one patch is evened out.** The slope of 10.3
is dominated by the average. Sorting the quads by what was asked at each one (`fable_bins.py`):

- Bent limb (asked 2 to 1 in the middle, falling to about 1.2 to 1 toward the ends): every stretch of the limb comes
  out at about 1.7 times today's ratio, whatever was asked there. The average arrives; the variation along the limb
  does not.
- Ball (asked 2 to 1 where a quad side points along Z, nothing at the top and bottom): the strongest-asked quads get
  about 1.3 of the 1.84 asked. Under half of the local request arrives.
- Capsule shoulders: the thin rings spill from the barrel onto the caps (asked 1.23, changed 1.70) and the barrel
  gets a little less than asked (asked 2.00, changed 1.74).

This is section 10.2 showing itself: the last map holds only the poles, and between two poles it spreads the rows
evenly. The whole numbers survive; where the rows sit between the poles does not follow the request.

**11.3 What it means for the target.** An eye socket's rim is bracketed by poles (five-way outside its corners,
three-way on the floor), and the rows across rim and wall are a short run between them. There the count of rows is
what matters and the count arrives: that is the capsule's case. A fold in the middle of a long smooth stretch with
no pole near it is the bent limb's case: it would get its extra rows spread thin along the whole stretch. Exoside's
own picture on the Chibi (rebuild note 24.3) is the first case.

**11.4 Decision: go on to steps 1 to 5 of section 7 as written**, with two additions. (a) Step 6 (raw against
finished) and step 7 (the bench) also report `fable_bins.py`-style numbers on the Chibi's rim, so the first real
shape shows which case it is. (b) The cure for 11.2, a target shape per triangle in the last map, stays in reserve
with today's numbers as its baseline; it is only designed if the bench shows rims falling into the bent limb's case.
The quad count rises as designed (1.82 times at 2 to 1 on the capsule), which is section 3.5's count rule doing its
job once it is wired in.

**11.5 Lesson for the next work orders (mine).** Four checks in today's five orders assumed something about the
engine that I had not looked up on today's build (a log line that is not kept, a line that only appears on success,
a shape I took to be square, a fallback I took to land on today's result). Every time Opus stopped exactly where it
was told to. A "must hold" belongs only on things verified on the current build; an expectation goes in as "record
this".

---

## 12. Before the build: two corrections and Exoside's rule by direction (2026-11-24, 20:35 to 20:47, iMac, Fable 5.2; engine df1e9bc, nothing built)

Reading the sizing code line by line before writing the work order for steps 1 and 2 turned up two mistakes in
sections 3.1 and 3.2, and one gap that the old Phase C records close. All three are settled here, with numbers,
before any code. Scripts and outputs: `ab_harness/work/thinquads_2026-11-24/s12/`.

**12.1 Section 3.2 read the bend the wrong way round.** The tensor of section 3.1 is built from the directions of
the FOLD EDGES. On a cylinder the folds run along the axis, but the surface turns when you walk AROUND it. So the
tensor read along a direction gives the turn you meet walking ACROSS that direction. Checked on the capsule control
(`s12/swap_check.py`, barrel radius 0.5, true turn 2.000 per unit length walking around and 0 walking along): the
tensor read along the axis is 2.003, read around the barrel 0.003. As written, `bend_u = |u' T u|` would have made
the quads short ALONG a rim and long across it, the opposite of the goal. The ball could not have shown it (the
same in every direction) and the capsule at these counts would not have either (under the threshold); the coin would
have. **Corrected rule: the turn walking along `u` on a triangle with normal `n` is `w' T w` with `w = n x u`.**
The tensor itself stays as in 3.1 (edge directions in space): at a sharp fold both neighbouring triangles agree on
the edge's direction, which they would not on a direction lying across it.

**12.2 The absolute value moves in front of the smoothing.** Today's one number per triangle is the larger
eigenvalue in absolute value, taken per triangle, and THEN smoothed: a ridge with a valley right beside it counts
twice, it does not cancel. Section 3.2 smoothed the signed tensor and took the absolute value at the end, which
would let them cancel and would change the sizes even where nothing has a direction. To keep "one change at a
time": per triangle the 2 by 2 tensor's eigenvalues are made positive, then it is written in space and smoothed.
Where a bend has no direction the new sizes then mean what today's mean. (The signed version stays on record as
an alternative if sculpt noise turns out to draw too many quads.)

**12.3 Exoside's rule by direction, measured.** Phase C's own records (`ab_harness/work/size_rule/*.npz`, made by
`size_rule.py` on 2026-11-06: for every quad of Exoside's bench results its length along each of its two directions,
and the degrees the sculpt turns walking along each) had never been read by direction. Ten shapes, 75,788 quads
(`s12/exoside_dir_rule.py`, `exoside_dir_rule2.py`, outputs beside them). The side of a quad along a direction, in
nominal quads, by the bend walking along it (rows) and the bend walking along the quad's other direction (columns),
degrees per nominal quad:

| own bend \ other bend | 0-10 | 10-20 | 20-40 | 40-80 | 80-160 | 160+ |
|---|---|---|---|---|---|---|
| 0-10 | 1.01 | 0.95 | 0.93 | 0.86 | 0.74 | 0.62 |
| 10-20 | 0.87 | 0.85 | 0.80 | 0.79 | 0.68 | 0.52 |
| 20-40 | 0.62 | 0.64 | 0.63 | 0.64 | 0.59 | 0.47 |
| 40-80 | 0.41 | 0.41 | 0.41 | 0.45 | 0.47 | 0.40 |
| 80-160 | 0.28 | 0.29 | 0.29 | 0.31 | 0.29 | 0.12 |
| 160+ | 0.22 | 0.23 | 0.22 | 0.17 | 0.06 | 0.08 |

What it says:

1. **Each side is set by the bend along its OWN direction.** Read any row left to right: the side hardly moves
   while the other direction's bend goes from nothing to 160 degrees. Exoside does per direction exactly what this
   note proposes.
2. **The rule is `side = sqrt(10 / bend)`, to two decimals, from 10 to 270 degrees** (other bend under 10: bend
   24 gives 0.66 against 0.64 by the formula; 48 gives 0.44 against 0.45; 96 gives 0.30 against 0.32; 186 gives
   0.25 against 0.23; 269 gives 0.19 against 0.19). Least squares over 17,066 sides: **b0 = 9.3 degrees.** This is
   the "Exoside's measured rule" of the design doc, `min(1, sqrt(10 / bend))`.
3. **So the engine's 20 was a patch for square quads.** Step C6 raised b0 from 10 to 20 "calibrated against
   Exoside's own counts": applying a per-direction rule to both sides at once makes too many quads, and 20 bought
   the count back by making every quad at a bend bigger. With one size per direction the per-direction threshold
   goes back to what was measured: **a new number `--aniso-b0`, default 10.** `--size-b0` (20) keeps its meaning
   for the one-size part.
4. **This closes a gap in section 1.** "The quads saved along the rim are spent on more rings across it" had no
   mechanism: with the same threshold of 20 on each direction, a direction's bend can only be smaller than the
   larger bend, so every side could only get LONGER than today's. Rings across a rim would have stayed at two and
   the count would have dropped. With 10 per direction the side across a bend is 0.71 of today's (1.4 times the
   rings) and the side along it is free to stay long.
5. **How thin Exoside goes** (all ten shapes): long over short, median 1.38, thin tenth 2.61, thinnest hundredth
   4.00, thinnest thousandth 5.82; 21.7 percent thinner than 2 to 1, 5.7 percent thinner than 3 to 1, 1.0 percent
   thinner than 4 to 1. Of the thin quads whose two bends differ clearly, 86 percent have their short side along
   the larger bend. The long side gives way as the bend across grows (row "0-10" of the table: 1.01 down to 0.62):
   with the rule alone a bend of 96 degrees would give 3.1 to 1, Exoside's median there is 2.5; at 186 degrees 4.3
   against 2.6. That is step 3 (gradation) and step 4 (the limit) showing in its results. **For step 4:
   `--aniso-max` starts at 4** (Exoside's thinnest hundredth; a hard limit sits at the thin end of a spread, not at
   its tenth), with 3 and 5 either side, and the long side is the one cut back, as section 3.4 says and as the
   table shows (the short side holds its value down every column).

**12.4 The corrected step 2, in one place.** For a triangle with normal `n`, smoothed tensor `S`, one-size value
`h_iso` (today's `sizing_field`, untouched) and unit field direction `d`:

    turn_d = max(0, w' S w),  w = n x d               degrees per quad edge
    l_d    = min(1, sqrt(aniso_b0 / turn_d)) ^ (2 * adaptivity)
    h_d    = h_iso ^ (1 - A)  *  l_d ^ A

The two vectors along `d` are divided by `h_d`. Count: area average of `1 / (h_u * h_v)`. Grid scale: the mean of
`1 / h_d` over all vectors. `A = 0` takes today's code path, untouched.

**12.5 What the controls can and cannot show.** At 5,000 quads the ball, the capsule and the bent limb turn 4 to 6
degrees per quad, under both thresholds: with the switch on they should come out as today (recorded, not required).
The shapes that show the change are the new coin (radius 1, height 0.5, rims rounded at radius 0.07: about 34
degrees per quad across the rounding, 3 along it), the lumpy ball, and the Chibi's socket rim. The coin is run at
5,000 so Exoside's own result on it is the reference, as for the other controls on 11-10.

**12.6 The steps, restated.** Step 1 is now "the tensor, the two new switches carried through to the pass, and a
log line that compares the tensor with today's one number": with `--aniso 1` the RESULT is still byte for byte
today's, which makes the plumbing checkable on its own. Step 2 puts the sizes in. Step 3 (gradation per direction)
and step 4 (the limit, starting at 4) as before. **Step 5's order is open and gets its own section before it is
built:** the 11-24 lesson (stage 1 notes, 13) is that a new term must not be blamed for failures the hard edges
cause. First thought: the hard-edge retry runs with the switch on; if both fail the switch is dropped and today's
whole chain starts over, so that a run that ends with the switch dropped equals the run without it, byte for byte.
That costs up to two failing attempts on shapes that are slow to fail (76901), so it wants the open "budget for
attempts that are going to fail" item looked at with it.

---

## 13. Steps 1 and 2 built; the request is right and the result does not follow it; why, and the cure (2026-11-24, 20:47 to 21:10, iMac; Opus built from `QUADRE_ENGINE_THINQUADS_STEP12_WORK_ORDER_2026-11-24.md`, Fable read the diff, measured and looked; engine 339bc02)

Work folder `ab_harness/work/thinquads_2026-11-24/steps12/` (`STEPS12_REPORT.md`, `aspect_table.txt`, `look/`,
`fable_check/`, `fable_crops/`). Commits 9976817 (step 1) and 339bc02 (step 2). Every gate held: with no switch the
seven bench shapes are byte-identical to df1e9bc (Opus's runs, and Fable's own on the Chibi and the bracket); after
step 1 the results with `--aniso 1` were still byte-identical to the default, so the plumbing was checked on its own.

**13.1 The request is formed, and it points the right way.** With `--aniso 1` the Chibi's two sides differ by more
than 1.5 on 12.7 percent of faces and by more than 2 on 2.7 percent, shortest side 0.32; the count stays where it
was (curves add 18 percent against 19), which is section 12.3's point 3 confirmed: Exoside's 10 per direction and
our 20 for both sides ask for the same number of quads. Direction, checked where the answer is known (capsule at 400
quads, 17.6 degrees per quad around the barrel): the side around the barrel shrinks to 0.82, the side along it to
0.86. The reversed rule would have shrunk the side along it most. (Why the side along it moves at all is 13.3.)

**13.2 It does not arrive.**

| | quads thinner than 2 to 1 | thin tenth |
|---|---|---|
| Chibi, engine today | 0.0 % | 1.13 |
| Chibi, `--aniso 1` | 0.2 % | 1.18 |
| Chibi, Exoside | 18.1 % | 2.41 |

The coin, read by region (`s12/coin_probe.py`, `coin_regions.py`): rows across one rounded rim, engine today 2.4,
`--aniso 1` 2.4, Exoside 3.9. Exoside's rim quads are 0.028 across by 0.099 around (3.5 to 1); ours 0.046 by 0.067
with the switch off or on. Matched close-ups (`fable_crops/coin_*_threeq_right.png`): Exoside packs four thin rings
onto each rounding and leaves tall rows on the wall between; the engine's rings are evenly spaced down the rim and
the wall, switch off or on, and the rounding reads as two flat bands.

**13.3 Why: the last map spaces the rows by the surface, not by the sizes.** The whole numbers between poles do
carry the request (that is why the count is right, and why step 0's capsule worked: there the whole barrel asked for
the same thing). But where the rows SIT between two poles is decided by the last map, `seamless_slim`, and its
target is "every triangle keeps its own shape and size": one nominal square quad everywhere. So a narrow band that
asks for more rows gets its extra rows shared out along the whole run from pole to pole. The capsule at 400 shows it
exactly: the caps ask for 0.75, the barrel for 1.0 along its length; the rows from pole to pole are spread evenly,
which predicts 0.87 on the barrel; measured 0.86.

**13.4 This is not only about thin quads. It holds for today's one size.** On the coin today the sizing asks for
quads of 0.77 on the rounded rim and 1.0 on the flat face. The result: rim quads 0.064 by 0.046, flat-face quads
(outer ring) 0.048 by 0.036. The rim's quads are 1.7 times LARGER in area than the flat's, where the request was 0.6
times. Adaptive sizing has only ever reached the result through the count and through where the poles happen to
sit. That is very likely a large part of "Exoside keeps more fine detail" (stage 1 notes) and of "five rings across
the eye rim where the engine fits two" (section 1), and it was there before thin quads were thought of.

**13.5 The cure: the last map takes the sizes as its target.** `seamless_slim` measures, per triangle, how far the
map is from keeping the triangle's own shape (the map's stretch `J` against a pure rotation). The sized target asks
instead that a walk of one unit along field direction `u` advances the grid by `1 / h_u`, and along `v` by
`1 / h_v`. With `M = h_u u u' + h_v v v'` (2 by 2, in the triangle's frame; positive, symmetric), that is "`J M` is a
rotation". In the code every use of `J` goes through the triangle's three gradient rows, so the whole change is:
multiply each triangle's gradient rows by its `M` once, before the iterations, and weigh the triangle by its area in
quads (`area / (h_u h_v)`) instead of its area. Nothing else in the solver changes. Properties: `M` comes from
directions in space, not from labels, so it is the same on both sides of a seam (section 10.1's trap does not
apply); with all sizes 1 it is the identity; the start (the Tutte map) is free of flips for `J` and therefore for
`J M`; a single overall mismatch between the counts and the sizes (the count fix, the pre-scale) is spread evenly
and is harmless. With one size (`h_u = h_v = h`) it makes today's sizing arrive too.

`seamless_slim` lives in metriko, which stays untouched: the engine gets its own copy (`src/quadre_slim.h`, MPL-2.0
kept, as `quadre_remeshing.cpp` is the engine's own copy of PMP's class), first as a plain copy, byte-identical,
then with the target. The sizes are known per triangle of the working mesh; the last map runs on that mesh cut along
the layout, so each cut triangle takes the sizes of the working triangle its centre lies in (nearest-face search).

Switch: **`--size-map`**, off by default, independent of `--aniso`: with it the last map follows whatever sizes the
pass used (one size, or one per direction). So there are three things to look at beside today: `--size-map` alone,
`--aniso 1` alone (tonight: nothing arrives), and both.

**13.6 Known risks, each with its check.** (1) The relaxation after the quads are cut out
(`conformalize_on_surface`, the "refine" step) pulls quads toward square on the surface and may take part of it
back: every result is measured raw (`--no-refine`) and refined. If it does, that relaxation needs the same target,
its own section. (2) Sizes that jump from one triangle to the next cannot be followed exactly; with one size the
gradation limit is already there, per direction it is step 3, which now comes AFTER this. (3) More iterations of the
last map: its time is recorded with the switch off and on. (4) A map that follows sizes harder may fold where the
old one did not: any shape that finishes with the switch off and fails with it on is reported by name.

**13.7 Order from here.** 2b: the last map follows the sizes (this section). Then look: coin, Chibi socket, bucket,
raw and refined. Then step 3 (gradation per direction), step 4 (the limit, starting at 4), step 5 (fallback order,
own section first), the bench, the corpus, blind sheets. If `--size-map` alone improves today's results it becomes
its own question for David (a default), separate from thin quads.

---

## 14. Step 2b built: the last map now delivers the sizes; the relaxation after it takes them back (2026-11-24, 21:11 to 21:30, iMac; Opus built from `QUADRE_ENGINE_THINQUADS_STEP2B_WORK_ORDER_2026-11-24.md`, Fable read the diff, measured and looked; engine 3daa371)

Work folder `ab_harness/work/thinquads_2026-11-24/step2b/` (`STEP2B_REPORT.md`, `coin_table.txt`,
`aspect_table.txt`, `b3_lines.txt`, `look/`, `fable_crops/`). Commits 4aa2819 (the engine's own copy of the last map,
byte-identical) and 3daa371 (`--size-map`). Every gate held: with no switch the seven bench shapes are byte-identical
to 339bc02 (Opus's runs and Fable's own on the Chibi); `--aniso 1` alone is byte-identical to before. 22 of 22 runs
with the switch finished, the Goblin Armor and the bracket included. The switch never changes the count or the
layout (same quads, same poles, same patches): only where the rows sit. The last map's time does not move.

**14.1 The cure works in the raw result** (`--no-refine`, the quads as the last map lays them):

| the coin, rows across one rounded rim | raw | after the engine's relaxation (the default) |
|---|---|---|
| today | 3.0 | 2.4 |
| `--size-map` | 3.5 | 2.5 |
| `--aniso 1 --size-map` | **5.0** | 2.6 |
| Exoside | 3.9 | |

With both switches the rim's quads are 0.022 across by 0.067 around, 3 to 1 (Exoside 0.028 by 0.099, 3.5 to 1), and
the side across is 0.54 of the nominal quad where Exoside's rule gives 0.54 and its own result 0.58. Close-ups
(`fable_crops/coin_am_raw_threeq_right.png` against `steps12/fable_crops/coin_exoside_threeq_right.png`): thin rings
packed on both roundings, the rounding reads round, the wall's rows left tall. Exoside's picture, with narrower
columns.

Chibi, both switches, raw: 2.6 percent of quads thinner than 2 to 1 (today 0.0), thin tenth 1.60 (today 1.13,
Exoside 2.41). **2.6 percent is exactly what the request asks for** (2.7 percent of faces ask for more than 2 to
1): the last map now delivers what it is given. Left eye socket, matched close-ups
(`fable_crops/chibi_*_left_socket.png`): today two rings around the rim; both switches raw three to four on the
left wall and closer rings along the top; Exoside five. Same poles in the same places as today. The raw grid is a
little wavy on the forehead and at the chin.

**14.2 The relaxation after the quads are cut takes it all back.** Coin 5.0 rows to 2.6; Chibi 2.6 percent to 0.1.
Read in the source (`conformalize_on_surface`, metriko `patching.h`; the engine's `conformalize_on_surface_held` for
shapes with hard edges): every quad is pulled to its closest SQUARE, size free, 200 rounds. That is the opposite of
a thin quad by construction, and it re-spreads sizes as well: it has been taking a fifth of today's own sizing back
(3.0 rows to 2.4 with no switch at all). Section 13.6's first risk, confirmed.

**14.3 Two more things the runs showed.**
- **The request on sculpts is weaker than Exoside's result.** The Chibi asks for 2.7 percent thinner than 2 to 1;
  Exoside's result has 18. The engine's bend is smoothed over about one quad, so a rim narrower than a quad reads
  low (shortest side asked 0.32; Exoside's sides go to 0.2). To be measured next to Exoside's own probe on the same
  shape before any number is turned.
- **The Goblin Armor's count halves with `--aniso 1`** (9,732 against 14,982 with one size; Exoside 16,838): on a
  shape that is nearly all one-way bends the per-direction rule adds 98 percent where one size adds 199. On the
  Chibi the two agree (18 against 19). Kept extreme, not the gate; recorded.

**14.4 Next, in order (a fresh session).**
1. **The relaxation.** Three candidates, cheapest first, each measured on the coin and the Chibi socket and by the
   ruler (loops, corners, detail): (c) none, when `--size-map` is on (already measurable: it is the raw result);
   (b) a short one (a few rounds, not 200); (a) the same relaxation with each quad pulled to a RECTANGLE of its
   target sides in place of a square (the sizes read at the quad's centre, the same nearest-face reading as the
   last map). Design section first; (a) is the principled one, (c) tells how much the relaxation is worth at all.
2. **Quadre's own finishing pass** (the add-on's `relax.py`, which runs after the engine in the finished result
   David judges): section 4's risk 2, still unmeasured. Raw against finished through the scratch operator.
3. The request's strength on sculpts (14.3).
4. Then step 3 (gradation per direction), step 4 (the limit, starting at 4), step 5 (fallback order), the bench,
   the corpus, blind sheets.

---

## 15. The relaxation after the quads are cut: three candidates and a fourth, measured before any code (2026-11-25, 08:53 to 09:08, iMac, Fable 5.2; engine 3daa371, nothing built)

Work folder `ab_harness/work/relax_2026-11-25/` (`lib.sh`, `batch_a.sh`, `batch_a2.sh`, `a/` the engine's raw results
with each shape's working mesh kept beside it, `proto/` the stand-in's results, `ruler_coin/`, `ruler_proto/`,
`look/`, `fable_crops/`, `tools/`). The setting under test is `--aniso 1 --size-map` at `--count 5000 --calign`.

**15.1 What the relaxation is, read again and measured.** After the last map the quads are cut out of the grid and
their points lie on the working mesh. Then, 200 times: every quad is fitted with its closest SQUARE (any size, any
turn), every point moves to the mean of the corners its quads ask for, and is put back on the working mesh; a quad
that was not folded keeps its corners if the move would fold it. Shapes with hard edges run the engine's own copy
with the points on the hard edges held (`conformalize_on_surface_held`); all others run metriko's
(`conformalize_on_surface`). Three things measured today that were not on record:

- **It moves the points a long way.** From where they were cut, by half a quad edge to a whole one on average and
  two to three and a half at most (Chibi 0.46 / 2.2, bucket 0.74 / 2.8, first sculpt 0.72 / 3.5, alien tree 0.65 / 2.1,
  coin 1.05 / 2.5 quad edges). It is a second layout pass in its own right, not a touch-up.
- **It is not finished at 200 rounds.** In round 200 the points still move by 0.006 to 0.02 of a quad edge per
  round. Today's result is a slow spreading stopped part of the way; more rounds would square more and take more
  back, fewer would keep more. There is no natural place where it stops.
- **The raw result has folded quads, and the relaxation is what removes them.** By the relaxation's own test: coin
  5, Chibi 1, bucket 8, first sculpt 17, alien tree 12, student B 0, Goblin Armor 16 (all with both switches). After
  today's relaxation: 0 on every one.

**15.2 The candidates.** Named as in the task, cheapest first; (d) was added while writing this.

- **(a) No relaxation when `--size-map` is on.** Cost: none, it is `--no-refine`. What can go wrong: the folded
  quads above stay in the result; corners are as the last map left them; the grid is a little wavy (seen last night
  on the Chibi's forehead and chin). On shapes with hard edges the raw result is what the bracket had before step
  B4 (detail lost 1.82 raw against 3.11 with metriko's relaxation then), so hard edges are the one place where raw
  is known to be good.
- **(b) The same relaxation, fewer rounds.** Cost: one number. What can go wrong: by 15.1 the relaxation is a slow
  spreading with no place to stop, so fewer rounds can only trade thin quads against square corners, never give
  both (the coin's curve in 15.4).
- **(c) The same relaxation, each quad pulled to a rectangle with the sides the sizing ASKS for** (read at the
  quad's centre from the sizes the last map already carries per face). Cost: a nearest-face reading per quad, which
  of the quad's sides is which, and one overall scale so the request and the result agree on average. What can go
  wrong: **the request and the layout do not agree, and the last map has already settled that.** On the coin's rim
  the request is 0.54 across by 1.0 around; the result is 0.54 by 1.65, because the number of columns around the
  coin is fixed by the layout. A relaxation that holds the asked sides pushes that argument open again with a
  cruder tool (it shares a mismatch out by equal amounts per row, where the last map shares it out in proportion,
  so thin rows take the larger share), and one that holds only the asked proportions makes the rim's rows taller
  to fit the long columns.
- **(d) The same relaxation, each quad pulled to a rectangle with the proportions the quad HAS as extracted, any
  size.** The last map is the authority on where the rows sit; the relaxation is then only asked to square the
  corners and take out folds and waviness. Cost: less than (c): no reading of sizes at all, two lengths per quad
  taken once before the first round. It needs neither `--size-map` nor `--aniso`: with no switch it would keep
  today's one-size result where the last map put it. What can go wrong: the raw result's own unevenness is carried
  into the targets; a quad that is folded or needle-thin as extracted has proportions that mean nothing. Two rules
  for that: a quad folded as extracted is pulled to a square, and no rectangle is thinner than 8 to 1 (a safety
  net, above Exoside's thinnest thousandth of 5.8; the style limit stays step 4's `--aniso-max`).

**15.3 How it was measured before building anything.** (a) is the engine's own raw result. For (b), (c) and (d) a
stand-in of the relaxation was written in Python (`tools/relax_proto.py`, runs in Blender 5.2 LTS): the same fit
(Umeyama, as Eigen does it), the same mean, the same put-back onto the working mesh (the engine's own, kept with
`--work`), the same guard. **Checked against the engine first:** from the same raw coin, 200 rounds of squares, the
stand-in's points lie within 0.0006 of a quad edge of the engine's on average and 0.017 at most, where the
relaxation itself moved them by 1.05; the rim reads 2.6 rows from both. On the five sculpts the stand-in's ruler
rows equal the engine's to the first decimal except the two fidelity columns, because the stand-in lacks the
engine's last snap to the original sculpt; those columns are compared stand-in to stand-in. Not in the stand-in:
held points, so no bracket. For (c) the stand-in needs the request, which the engine does not write out; on the
coin it is known (0.546 across the rounding by Exoside's rule, 1 elsewhere, the band's ends softened over one quad),
so (c) was measured on the coin only. Both variants of (c) and (d) were run: size held, and size free.

**15.4 The coin** (`--aniso 1 --size-map`; rows across one rounded rim, Exoside 3.9; ruler columns from
`metrics.py`):

| relaxation | rows across the rim | corner error | folded quads | wall rows |
|---|---|---|---|---|
| (a) none (the raw result) | **5.0** | 2.5 | 5 | 9.5 |
| (b) squares, 1 round | 5.0 | | 0 | 9.5 |
| (b) squares, 2 rounds | 4.8 | | 0 | 9.5 |
| (b) squares, 5 rounds | 4.6 | 2.3 | 0 | 9.5 |
| (b) squares, 10 rounds | 4.2 | 2.2 | 0 | 9.6 |
| (b) squares, 20 rounds | 3.8 | 2.1 | 0 | 9.9 |
| (b) squares, 50 rounds | 3.2 | 1.9 | 0 | 10.1 |
| squares, 200 rounds (the engine today) | 2.6 | 1.7 | 0 | 9.0 |
| (c) the asked sides, size held | 4.7 | 2.5 | 0 | 8.5 |
| (c) the asked proportions, size free | 4.1 | 1.7 | 0 | 8.0 |
| (d) its own sides as extracted, size held | 5.0 | 1.7 | 0 | 9.5 |
| **(d) its own proportions as extracted, size free** | **5.0** | **1.5** | 0 | 9.5 |
| Exoside | 3.9 | 16.5 | | 8.6 |

**15.5 The five sculpts** (both switches; stand-in rows except the first three; "thin" = share of quads thinner than
2 to 1; the engine's raw and today's rows are the engine's own files):

| shape | relaxation | thin % | corner error | bent corners % | loops off form | detail lost | folded |
|---|---|---|---|---|---|---|---|
| Chibi | today, no switch | 0.0 | 2.1 | 0.00 | 8.3 | 0.41 | 0 |
| | both switches, today's relaxation | 0.1 | 2.7 | 0.00 | 9.2 | 0.42 (stand-in 0.47) | 0 |
| | (a) none | 2.6 | 5.2 | 0.27 | 9.1 | 0.29 | 1 |
| | (b) 5 rounds | 1.5 | 4.6 | 0.01 | 8.8 | 0.36 | 0 |
| | (b) 20 rounds | 0.1 | 4.0 | 0.00 | 8.8 | 0.39 | 0 |
| | (d) own sides, held | 3.2 | 2.9 | 0.01 | 8.4 | 0.36 | 0 |
| | **(d) own proportions, free** | **2.8** | **2.3** | 0.00 | **8.4** | 0.37 | 0 |
| | Exoside | 18.0 | 7.2 | 0.40 | 7.0 | 0.27 | |
| bucket | today, no switch | 0.0 | 4.9 | 0.00 | 11.1 | 0.26 | 0 |
| | both switches, today's relaxation | 0.0 | 5.0 | 0.00 | 10.8 | 0.26 (stand-in 0.29) | 0 |
| | (a) none | 2.7 | 9.3 | 0.41 | 10.2 | 0.23 | 8 |
| | (b) 5 rounds | 0.9 | 8.5 | 0.01 | 10.2 | 0.27 | 0 |
| | (b) 20 rounds | 0.1 | 7.8 | 0.00 | 10.3 | 0.28 | 0 |
| | (d) own sides, held | 2.9 | 5.6 | 0.04 | 10.0 | 0.26 | 0 |
| | **(d) own proportions, free** | **3.0** | **4.6** | 0.00 | **10.0** | 0.27 | 0 |
| | Exoside | 7.2 | 9.6 | 0.14 | 12.2 | 0.31 | |
| first sculpt | today, no switch | 0.2 | 5.2 | 0.03 | 16.2 | 0.48 | 0 |
| | both switches, today's relaxation | 0.8 | 5.3 | 0.02 | 16.1 | 0.47 (stand-in 0.50) | 0 |
| | (a) none | 5.2 | 10.3 | 0.74 | 15.9 | 0.35 | 17 |
| | (b) 5 rounds | 3.0 | 8.9 | 0.13 | 16.0 | 0.42 | 0 |
| | (b) 20 rounds | 1.5 | 7.6 | 0.03 | 15.9 | 0.45 | 0 |
| | (d) own sides, held | 6.2 | 5.9 | 0.04 | 15.6 | 0.42 | 0 |
| | **(d) own proportions, free** | **5.9** | **4.8** | 0.01 | **15.5** | 0.43 | 0 |
| | Exoside | 17.9 | 9.1 | 0.56 | 12.9 | 0.38 | |
| alien tree | today, no switch | 0.0 | 4.8 | 0.00 | 14.5 | 0.47 | 0 |
| | both switches, today's relaxation | 0.1 | 4.9 | 0.00 | 14.0 | 0.42 (stand-in 0.47) | 0 |
| | (a) none | 3.7 | 9.1 | 0.41 | 13.7 | 0.32 | 12 |
| | (b) 5 rounds | 2.0 | 7.7 | 0.01 | 13.6 | 0.39 | 0 |
| | (b) 20 rounds | 1.4 | 6.6 | 0.00 | 13.6 | 0.42 | 0 |
| | (d) own sides, held | 4.7 | 5.3 | 0.03 | 12.9 | 0.39 | 0 |
| | **(d) own proportions, free** | **4.2** | **4.4** | 0.00 | **12.8** | 0.40 | 0 |
| | Exoside | 17.4 | 8.4 | 0.36 | 11.7 | 0.40 | |
| student B | today, no switch | 0.0 | 0.2 | 0.00 | 1.9 | 0.52 | 0 |
| | both switches, today's relaxation | 0.0 | 0.3 | 0.00 | 2.0 | 0.47 (stand-in 0.52) | 0 |
| | (a) none | 0.0 | 0.7 | 0.00 | 1.9 | 0.25 | 0 |
| | (d) own proportions, free | 0.0 | 0.3 | 0.00 | 1.7 | 0.31 | 0 |

**The Chibi's left eye socket, matched close-ups** (`fable_crops/chibi_proto_own_left_socket.png` beside last
night's `step2b/fable_crops/chibi_*_left_socket.png`; same camera, same window). Rings on the rim's left wall: today
two; (a) raw three to four; (d) three to four; Exoside five. Same poles in the same places in all three of ours.
(a) and (d) differ in the lines, not the rings: raw has kinks on the left wall and outside the socket and uneven
rows across the socket's floor; with (d) the lines run smooth and the corners are square. The coin's close-up
(`fable_crops/coin_proto_own_threeq_right.png`) is last night's raw picture again: thin rings packed on both
roundings, the wall's rows left tall.

**15.6 Reading.**

1. **(a) is worth less than it looked.** It keeps everything the last map delivered and loses the least detail,
   but it doubles the corner error on every sculpt (Chibi 5.2 against 2.7, bucket 9.3 against 5.0), leaves bent
   corners and leaves folded quads in the result (up to 17). A folded quad is a defect a student sees. Not a
   result to hand on.
2. **(b) is ruled out by its own curve.** On the coin the rim goes 5.0, 4.6, 3.8, 3.2, 2.6 at 1, 5, 20, 50, 200
   rounds while the corner error goes 2.5, 2.3, 2.1, 1.9, 1.7: every round gives up rim for corners at the same
   slow rate. On the Chibi 5 rounds have lost 40 percent of the thin quads with the corner error still at 4.6,
   and 20 rounds have lost all of them with it at 4.0. No round count is good at both. Its one real use: 1 to 5
   rounds already remove every folded quad.
3. **(c) does what 15.2 feared, on the one shape where it could be measured.** Size held: 4.7 rows, corner error
   no better than raw (2.5), and the wall re-spaced from 9.5 rows to 8.5. Size free: 4.1 rows. This is from a
   request written by hand for the coin, so it is an indication, not a verdict; the engine's own sizes may do
   better on sculpts. It is built in the same order as a mode to be measured, not as the choice.
4. **(d) with the size free is the best row on every shape and every column but one.** It keeps the thin quads
   (coin 5.0 of 5.0 rows; Chibi 2.8 percent against 2.6 raw, and likewise a little more than raw on the other
   three), has no folded quad left, and its corner error is lower than today's relaxation gives with the same
   switches on four of five and equal on the fifth (2.3 / 4.6 / 4.8 / 4.4 / 0.3 against 2.7 / 5.0 / 5.3 / 4.9 /
   0.3). Loops are closer to the form than today's relaxation with the same switches on all five, and than
   today's default on four (the Chibi is a tenth of a degree behind). Detail lost is lower than the stand-in's
   squares on all five.
   The one column where it is not best is detail lost against raw (0.37 against 0.29 on the Chibi): any relaxation
   pays something there. Size free beats size held on corners everywhere (holding each quad's raw size holds the
   raw result's unevenness too).
5. **Why it works, in one sentence:** today's relaxation asks every quad to be a square, and a square is a size
   request in disguise (equal sides everywhere means even spacing everywhere); asking each quad to be the rectangle
   it already is asks only for right angles and smooth lines, and leaves the spacing to the last map, which is the
   step that knows the sizes.
6. On the Goblin Armor (stand-in, no ruler): today's squares fight the fold guard (29,994 corner moves taken back
   over 200 rounds), (d) hardly does (620). Recorded.

**15.7 What is built** (work order `QUADRE_ENGINE_RELAX_WORK_ORDER_2026-11-25.md`). Two switches, both leaving
today's result byte for byte when absent:

- `--relax-rounds N` (default 200): the number of rounds. This is (b), and a knob for the modes below.
- `--relax-shape square | own | request` (default `square`): what each quad is pulled to. `own` = (d), size free,
  with the two rules of 15.2. `request` = (c), the asked sides at the quad's centre, size held, the request scaled
  once so that its mean matches the result's; it needs `--size-map`.

With neither switch the engine takes exactly today's two code paths, untouched (metriko's function on shapes
without hard edges, the held copy on shapes with). With either, one new function of the engine's own
(`relax_quads_on_surface`, beside `conformalize_on_surface_held` in `src/quadre_base.h`) does the work on both
kinds of shape, the points on hard edges held as today. It reports one line (`relax:`): rounds run, what the quads
were pulled to, quads folded as extracted and at the end, corner moves the guard took back, the last move, how far
the points went. Three parts, one change each: A the rounds, B `own`, C `request`.

**Must hold** (verified on the current build): with no new switch the seven bench shapes are byte-identical to
`defaults_2026-11-24/after/<shape>_default.obj`; with `--aniso 1 --size-map` and no new switch the coin and the
Chibi are byte-identical to last night's `step2b/on/coin_am.obj` and `chibi_am.obj`; `--relax-rounds 200` and
`--relax-shape square`, given explicitly, give that same result.

**Record this** (expected from the stand-in, not required): coin rim 4.6 rows at `--relax-rounds 5` and 3.8 at 20;
coin rim 5.0 rows and 0 folded quads with `--relax-shape own`; Chibi about 2.8 percent thinner than 2 to 1 with a
corner error near 2.3; every shape finishes with 0 folded quads; the bracket's and the Goblin Armor's numbers,
which the stand-in could not give; `own` with no other switch, and with `--size-map` alone, on the coin and the
Chibi (does today's one size now stay where the last map put it: 3.0 and 3.5 rows raw).

**Not in this step:** any default; whether `--size-map` should turn `own` on by itself (a defaults question, David's);
the add-on's own finishing pass (`relax.py`), still unmeasured for this; steps 3 to 5; more rounds of the last map
(50 at most today, a possible cause of the raw result's waviness, recorded for later).

---

## 16. The relaxation built: `--relax-shape own` keeps what the last map delivers, in the finished result (2026-11-25, 09:12 to 09:44, iMac; Opus built from `QUADRE_ENGINE_RELAX_WORK_ORDER_2026-11-25.md`, Fable read the diff, re-ran, measured and looked; engine 413594b)

Work folder `ab_harness/work/relax_2026-11-25/order/` (`RELAX_REPORT.md`, `coin_table.txt`, `aspect_table.txt`,
`ruler_table.txt`, `relax_lines.txt`, `relax.patch`, `look/`), Fable's own re-runs in `../fable_check/` and
`../fable_verify.txt`, close-ups in `../fable_crops/`, the picture for David
`../COIN_RIM_today_vs_new_relaxation_vs_exoside.png`. Commits 44b862e (part A: the rounds and the engine's own
function), dacd738 (part B: `own`), 413594b (part C: `request`). The code went in as the order wrote it, no slips.

**16.1 Every gate held.** With no new switch the seven bench shapes are byte-identical to
`defaults_2026-11-24/after/` after each part (Opus's runs) and on the final build (Fable's own runs, all seven);
`--aniso 1 --size-map` without a relax switch is byte-identical to last night on the coin and the Chibi. All 75
runs of the order finished. Three checks that say more than a gate:

- **`--relax-rounds 200` gives the default's result byte for byte on all nine runs tried** (the seven bench shapes,
  and the coin and the Chibi with both switches). So the engine's new function equals BOTH old ones, metriko's and
  the held copy for hard edges, when asked for what they do. It could replace them later with no change in results.
- `--relax-rounds 0` equals `--no-refine` byte for byte (coin).
- The default's log has no new line; the new `relax:` line appears only with a relax switch. Its unit is the quad
  edge (the coin's 1.06 on average is the stand-in's 1.05).

**16.2 The coin, the engine's own results** (rows across one rounded rim; section 15.4 predicted the middle rows):

| | rows across the rim | corner error | folded quads | detail lost |
|---|---|---|---|---|
| today, no switch | 2.4 | 1.6 | 0 | 0.26 |
| both switches, today's relaxation | 2.6 | 1.7 | 0 | 0.24 |
| both switches, none (raw) | 5.0 | 2.5 | 5 | 0.10 |
| both switches, squares 5 / 20 / 50 rounds | 4.5 / 3.8 / 3.2 (predicted 4.6 / 3.8 / 3.2) | | 0 | |
| **both switches, `--relax-shape own`** | **5.0** (predicted 5.0) | **1.4** | **0** | **0.10** |
| the same at 50 and at 500 rounds | 5.0 and 5.0 | | 0 | |
| both switches, `--relax-shape request` | 4.7 (predicted 4.7) | 2.6 | 0 | 0.14 |
| `--size-map` alone with `own` | 3.5 (raw 3.5; with squares 2.5) | | 0 | |
| `own` with no other switch | 3.0 (raw 3.0; today 2.4) | 1.4 | 0 | 0.19 |
| Exoside | 3.9 | 16.5 | | 0.20 |

The rim's quads with both switches and `own`: 0.022 across by 0.067 around, 3.0 to 1, as extracted. **This is the
first finished result of the engine in which the sizes arrive.**

**16.3 The bench, both switches, by the ruler** (`ruler_table.txt`; "today" = no switch; thin = share thinner than
2 to 1):

| shape | result | quads | thin % | corner error | loops off form | detail lost | worst spot |
|---|---|---|---|---|---|---|---|
| Chibi | today | 6121 | 0.0 | 2.1 | 8.3 | 0.41 | 11.3 |
| | both, today's relaxation | 5930 | 0.1 | 2.7 | 9.2 | 0.42 | 9.2 |
| | **both, own** | 5930 | 2.8 | 2.3 | 8.4 | **0.31** | 10.1 |
| | both, request | 5930 | 5.2 | 4.5 | 9.5 | 0.32 | 8.8 |
| | Exoside | 5956 | 18.0 | 7.2 | 7.0 | 0.27 | 3.7 |
| bucket | today | 5781 | 0.0 | 4.9 | 11.1 | 0.26 | 3.4 |
| | both, today's relaxation | 5540 | 0.0 | 5.0 | 10.8 | 0.26 | 5.7 |
| | **both, own** | 5540 | 2.9 | 4.6 | 10.0 | 0.24 | 3.8 |
| | both, request | 5540 | 2.4 | 8.3 | 10.6 | 0.23 | 3.8 |
| | Exoside | 4657 | 7.2 | 9.6 | 12.2 | 0.31 | 2.4 |
| first sculpt | today | 7311 | 0.2 | 5.2 | 16.2 | 0.48 | 8.5 |
| | both, today's relaxation | 7230 | 0.8 | 5.3 | 16.1 | 0.47 | 9.9 |
| | **both, own** | 7230 | 5.8 | 4.8 | 15.4 | **0.39** | 8.3 |
| | both, request | 7230 | 4.2 | 8.2 | 15.5 | 0.38 | 8.6 |
| | Exoside | 7175 | 17.9 | 9.1 | 12.9 | 0.38 | 9.4 |
| alien tree | today | 6543 | 0.0 | 4.8 | 14.5 | 0.47 | 10.8 |
| | both, today's relaxation | 7205 | 0.1 | 4.9 | 14.0 | 0.42 | 12.0 |
| | **both, own** | 7205 | 4.2 | 4.4 | 12.8 | **0.35** | 8.5 |
| | both, request | 7205 | 5.0 | 7.7 | 13.4 | 0.34 | 7.1 |
| | Exoside | 6807 | 17.4 | 8.4 | 11.7 | 0.40 | 6.9 |
| student B | today | 5510 | 0.0 | 0.2 | 1.9 | 0.52 | 3.6 |
| | both, today's relaxation | 5626 | 0.0 | 0.3 | 2.0 | 0.47 | 3.6 |
| | **both, own** | 5626 | 0.0 | 0.3 | 1.6 | **0.25** | 1.7 |
| | both, request | 5626 | 0.3 | 0.7 | 1.7 | 0.25 | 1.6 |
| bracket (hard edges) | today | 9413 | 0.0 | 2.7 | 11.8 | 1.01 | 9.7 |
| | both, today's relaxation | 6673 | 0.8 | 3.4 | 10.2 | 0.84 | 11.8 |
| | **both, own** | 6673 | 13.1 | 3.6 | 10.7 | **0.23** | 4.4 |
| | both, request | 6673 | 14.3 | 5.1 | 11.0 | 0.39 | 7.3 |
| | Exoside | 10298 | 28.4 | 6.7 | 12.9 | 0.90 | 6.6 |
| Goblin Armor | today | 14982 | 0.1 | 3.5 | 9.7 | 1.60 | 20.6 |
| | both, today's relaxation | 9732 | 3.8 | 6.2 | 10.2 | 1.50 | 16.0 |
| | **both, own** | 9732 | 39.9 | 4.7 | 9.1 | **1.06** | 14.6 |
| | both, request | 9732 | 39.1 | 8.7 | 10.7 | 1.28 | 16.9 |

What it says:

1. **`own` against today's relaxation, same switches:** the thin quads are there (0.1 percent to 2.8 on the Chibi;
   0.8 to 13.1 on the bracket; 3.8 to 39.9 on the armor), the corners are as square or squarer on six of seven
   (the bracket 3.6 against 3.4), the loops are closer to the form on six of seven (the bracket 10.7 against 10.2),
   and detail lost is lower on every shape: by 8 to 26 percent on the four sculpts, by about half on student B and
   by nearly three quarters on the bracket. 0 folded quads at the end on all eight; the fold guard had nothing to
   take back except on the armor (780 corner moves, against about 30,000 for squares in the stand-in).
2. **Against today's default:** detail lost falls on all seven (Chibi 0.41 to 0.31, alien tree 0.47 to 0.35,
   bracket 1.01 to 0.23 with 2,700 FEWER quads); loops are closer on six and a tenth of a degree behind on the
   Chibi; the corner error is lower on three sculpts and higher on the Chibi (2.3 against 2.1), student B (0.3 against
   0.2), the bracket (3.6 against 2.7) and the armor (4.7 against 3.5). Where the extra comes from on the last two
   has not been looked into.
3. **Detail lost, the column where Exoside was clearly ahead** (stage 1 notes): now within 0.04 of Exoside on the
   Chibi and the first sculpt and ahead of it on the bucket, the alien tree, the bracket and the coin. By the
   ruler. The ruler has been wrong about David's eye before; this is what the blind sheets are for.
4. **`request`, measured in the engine as section 15 promised: not the choice.** Its corner error stays near the
   raw result's on every shape (Chibi 4.5, raw 5.2, `own` 2.3; bucket 8.3, raw 9.3, `own` 4.6), its loops are
   further from the form than `own`'s on all seven, bent corners are back on the Chibi, the bracket and the armor,
   and the fold guard works hard (Chibi 1,340 corner moves
   taken back, armor 10,239). One thing it shows that is worth keeping: it lands MORE thin quads than `own` on the
   Chibi (5.2 percent against 2.8) and the alien tree. The request is asking for more than the last map delivers
   there. That belongs to item 3 of 14.4 (the request's strength), not to the relaxation.
5. **`own` has a place where it stops; squares do not.** Coin: 5.0 rows at 50, 200 and 500 rounds, last move down
   to 0.0001 of a quad edge. Chibi: thin share 3.0, 2.8, 2.6 percent at 50, 200, 500 rounds, a slow drift worth
   knowing (a tenth of the thin quads over 450 more rounds), last move 0.0005 at 500.
6. **Time:** the same. The quads step takes 1.2 s on the Chibi with squares and 1.3 with `own`; armor 2.3 and 2.2.

**16.4 `own` with no other switch: today's default, with the rows left where the last map put them.** Not asked
for, measured because it was cheap (`b_alone/`):

| shape | corner error, today / own | loops off form | detail lost | worst spot |
|---|---|---|---|---|
| Chibi | 2.1 / 2.0 | 8.3 / 8.3 | 0.41 / 0.41 | 11.3 / 11.2 |
| bucket | 4.9 / 4.6 | 11.1 / 11.0 | 0.26 / 0.25 | 3.4 / 3.5 |
| first sculpt | 5.2 / 4.6 | 16.2 / 16.0 | 0.48 / 0.46 | 8.5 / 8.0 |
| alien tree | 4.8 / 4.3 | 14.5 / 14.4 | 0.47 / 0.45 | 10.8 / 9.7 |
| student B | 0.2 / 0.2 | 1.9 / 1.8 | 0.52 / 0.52 | 3.6 / 3.7 |
| bracket | 2.7 / 2.2 | 11.8 / 11.5 | 1.01 / 0.67 | 9.7 / 7.1 |
| Goblin Armor | 3.5 / 2.9 | 9.7 / 9.2 | 1.60 / 1.35 | 20.6 / 15.9 |

Equal or better in 26 of 28 cells, never worse by more than a tenth. On the coin the rim keeps the raw result's
3.0 rows where today's relaxation leaves 2.4. Same count, same poles, same patches: it only moves points. **That
makes `--relax-shape own` a candidate default by itself, apart from thin quads: David's question, with pictures and
a blind sheet, not decided here.**

**16.5 Looked at** (one subject per picture, same camera and window as on 11-24):

- Coin, both switches with `own` (`fable_crops/coin_am_own_threeq_right.png`): thin rings packed on both
  roundings, the wall's rows left tall, columns straight. Last night's raw picture, now the finished result.
- Chibi's left socket, both switches with `own` (`fable_crops/chibi_am_own_left_socket.png`): three to four close
  rings on the rim's left wall (today two, Exoside five), closer rings along the top, same poles in the same
  places as today, lines smooth where the raw result had kinks. Labelled Chibi close-ups are held back from David.
- Bracket (`order/look/bracket_am_own_threeq.png`, `bracket_own_threeq.png`, today's beside them in
  `look/bracket_default_threeq.png`): the hard edges are held and straight in all three. Today's result has large
  flat facets cutting the rims of the two holes; with `own` alone they are smaller, with both switches the rims
  read round. **One thing to carry to step 3:** with both switches the rows on the block's flat faces bow toward
  the corners (the sizing asks for short sides near every hard edge and both ways near a corner). That is the
  sizing's request, kept faithfully; gradation per direction is where it is dealt with.

**16.6 Open, recorded.**
- The safety net: the 8 to 1 limit acted on one quad in all `own` runs (the armor); "folded as extracted, pulled to
  a square" on 0 to 16 quads a shape.
- The bracket's and the armor's count drops with `--aniso 1` (6,673 against 9,413; 9,732 against 14,982): the
  one-way-bend effect of 14.3, now seen on the bracket too.
- The ruler's "self-cross" column is the same for every result of one layout and reads 7 to 90 percent on healthy
  shapes; it measures something about the loops, not folds. Not used here; to be read before anyone trusts it.
- The two old relaxation functions stay in the code for the default path. 16.1 shows the new one could do their
  work byte for byte; folding them into one is a clean-up for a quiet day.
- The README items for the five switches of 11-24 and 11-25 are still owed.

**16.7 Next, in order.** 14.4 stands, its item 1 done: (2) Quadre's own finishing pass in the add-on (`relax.py`),
raw against finished through the scratch operator; it pulls quads toward square too and has never been measured
for this. (3) The request's strength on sculpts (the Chibi lands 2.8 percent thinner than 2 to 1, Exoside 18).
(4) Steps 3 to 5, the bench, the corpus, blind sheets. Two default questions wait for David and for pictures:
`--relax-shape own` alone (16.4), and `--size-map` alone (the handoff of 11-24).

---

## 17. The add-on's own finishing pass, measured: it keeps the thin quads (2026-11-25, 09:52 to 09:58, iMac, Fable 5.2; engine 413594b; measuring only, nothing in the add-on changed)

David, relayed 09:50: "go ahead and measure the add-on's finishing pass, and then let's move on to next steps." This
is item 2 of 14.4 and section 4's risk 2. Work folder `ab_harness/work/relax_2026-11-25/finish/` (`finish_runs.sh`
one folder up, `_log_*.txt`, `_quadre_work_*/` each run's own files, `ruler/`, `look/`), close-ups in
`../fable_crops/*_finished_*`.

**17.1 How.** The scratch operator of 11-10 (`ab_harness/work/stage1_2026-11-10/engine_op/quadre`: Quadre 0.4.11's
operator with the engine behind it, never installed anywhere), run headless in Blender 5.2 LTS by
`QUADRE_ENGINE/bench/run_op.py`, 5,000 quads, no symmetry. Today's engine binary was given through
`QUADRE_ENGINE_BIN` (the scratch copy's own is the 11-10 one) and the switches through `QUADRE_ENGINE_FLAGS`; no
file of the scratch operator or of the add-on was touched. Its `relax.py` is 0.4.11's; the built 0.4.12's differs
only in the mirror-plane tolerance (checked by `diff`). Each run keeps what the engine handed over
(`<shape>_engine.obj`) beside what the operator gives back, so "raw" and "finished" below are the same run.
Check first: the engine's result inside the operator, with the three switches, is byte-identical to the direct
engine run (`order/b_own/coin_am_own.obj`). Six runs: the coin and the Chibi, each with no switch, with
`--relax-shape own` alone, and with `--aniso 1 --size-map --relax-shape own` ("new").

**17.2 What the pass is, read in the source** (`relax.py`, `finish_quads`). 60 rounds. Each quad is pulled to a
RECTANGLE: its own two side lengths as they are in that round, set in the nearest right-angled frame, turned up to
30 percent of the way toward the flow map, its size (both sides together, so the proportions are kept) moved half
way toward the mean size of the quads around it. Each point goes 70 percent of the way to the mean of what its
quads ask, never further than one quad edge from where the engine put it, and is snapped onto the original shape.
So it was never a pull toward squares: it is the same idea as `--relax-shape own`, plus a turn toward the flow and
a mild evening-out of sizes. The evening-out is the one part that can cost a thin row something.

**17.3 Measured.**

| | handed over by the engine | given back by the add-on |
|---|---|---|
| coin, new: rows across the rounded rim | 5.0 | **4.8** (rim quads 0.0218 across to 0.0228) |
| coin, `own` alone: rows across the rim | 3.0 | 3.0 |
| coin, no switch: rows across the rim | 2.4 | 2.4 |
| Chibi, new: quads thinner than 2 to 1 | 2.82 % | **2.83 %** |
| Chibi, new: thin tenth | 1.62 | 1.60 |
| Chibi, new: loops off form | 8.4 | **6.8** |
| Chibi, new: corner error | 2.3 | 2.5 |
| Chibi, new: size jump | 1.43 | 1.33 |
| Chibi, new: detail lost | 0.31 | 0.32 |
| points moved, coin / Chibi (quad edges, mean; max) | | 0.02 / 0.07; 0.16 / 0.53 |

The Chibi, finished results side by side (the table the audit says to judge by):

| finished through the add-on | thin % | loops off form | corner error | detail lost | worst spot |
|---|---|---|---|---|---|
| no switch (today) | 0.0 | 6.6 | 2.4 | 0.42 | 10.6 |
| `--relax-shape own` alone | 0.1 | 6.8 | 2.3 | 0.43 | 10.9 |
| new (`--aniso 1 --size-map --relax-shape own`) | 2.8 | 6.8 | 2.5 | **0.32** | 9.6 |
| Exoside | 18.0 | 7.0 | 7.2 | 0.27 | 3.7 |

**17.4 Looked at.** The Chibi's left socket, new, finished (`fable_crops/chibi_new_finished_left_socket.png`,
same camera and window): the three to four close rings on the rim's left wall are all still there, same poles in
the same places, the lines a touch more flowing than in the engine's own result. Held back from David with the
other labelled Chibi close-ups.

**17.5 Reading.**

1. **Section 4's risk 2 does not happen.** The add-on's finishing pass keeps the thin quads: none lost on the
   Chibi, one twentieth of the rim's rows on the coin (the evening-out of sizes), and it still does its own job (the
   loops come 1.6 degrees closer to the form; on 11-10 it was two to three). No change to the add-on is needed for thin quads.
2. **The whole chain now carries the sizes to the result David would judge:** sizing, the sized last map, the
   engine's relaxation with `own`, the add-on's finishing pass.
3. **In the finished Chibi the new setting gains the detail and gives up very little for it:** detail lost 0.42
   to 0.32 (Exoside 0.27); loops 6.6 to 6.8, two tenths of a degree further off (Exoside 7.0); corner error 2.4 to
   2.5.
4. `--relax-shape own` alone, finished, is level with today's on the Chibi (16.4's gain on the raw ruler was small
   there too; the larger gains were on the bracket and the armor, not run through the add-on here).

**17.6 Not measured.** With symmetry on (the scratch operator has none). Shapes with hard edges through the add-on
(the scratch operator hands no crease lines to the finishing pass). The other sculpts. All belong to the bench
and blind-sheet round, not to this question.

**17.7 Next.** 14.4's item 3, the request's strength on sculpts: the Chibi lands 2.8 percent thinner than 2 to 1
where Exoside's result has 18, and 16.3's point 4 shows the request itself asks for more than the last map
delivers (5.2 percent with `request`). To be measured beside Exoside's own probe (`ab_harness/size_rule.py`, the
11-06 records in `ab_harness/work/size_rule/`) on the same shape, design section first. Then steps 3, 4, 5.

---

## 18. The request's strength on sculpts: where the gap to Exoside's 18 percent comes from (2026-11-25, from 10:00, iMac, Fable 5.2; engine 413594b)

David's word, relayed 09:50: "then let's move on to next steps". This is item 3 of 14.4 and the question of 17.7.
Work folder `ab_harness/work/request_2026-11-25/` (`lib.sh`, `tools/`, the `.txt` outputs named below).

**18.1 The question.** On the Chibi the setting under test (`--aniso 1 --size-map --relax-shape own`) lands 2.8
percent of quads thinner than 2 to 1; Exoside's result has 18.1. Where do the other 15 points go? Three suspects
from the handoff, none checked: (1) the engine's bend is smoothed over about a quad, so a narrow rim reads low;
(2) the engine's long side can never exceed the nominal quad; (3) the last map delivers less than the request.
Each gets a measurement before it is blamed, and Exoside's own 18 is read apart first: how much of it does its
own sizing rule ask for at all?

**18.2 One ruler for both tools, no code** (`a_exoside_chibi.txt`, `a_engine_chibi.txt`, `b_summary_e1.txt`).
Exoside's probe of 2026-11-06 (`size_rule.py`: for every quad of a result, its two sides in nominal quads, and the
degrees the SCULPT turns walking along each, read over half a nominal quad) was run again on Exoside's Chibi and on
four of the engine's results of this morning. Same sculpt, same probe, same unit. The rule of 12.3
(`side = min(1, sqrt(10 / bend))`, each side by its own bend) can then be applied to the probe's bends at every
quad: "what the rule alone asks for, delivered perfectly".

| the Chibi, by Exoside's probe | Exoside | engine today | engine, setting under test |
|---|---|---|---|
| quads | 5,948 | 6,121 | 5,930 |
| thinner than 2 to 1 | 18.1 % | 0.0 % | 2.8 % |
| the rule alone would give, on the same quads | 10.3 % | 4.8 % | 6.7 % |
| thin and the rule asks for it, the right way round | 12.3 % | 0.0 % | 2.4 % |
| thin where both bends are under 10 degrees (nothing asks) | 1.9 % | 0.0 % | 0.3 % |
| quads on flat ground (both bends under 10): sides | 0.99 by 1.19 | 0.96 by 0.98 | 0.95 by 1.04 |
| the count the rule asks for on this probe | x1.19 | x1.20 | x1.20 |

The side of a quad by the bend walking along it (median, nominal quads):

| bend, degrees per quad | 0-10 | 10-20 | 20-30 | 30-40 | 40-60 | 60-80 | 80-120 | over 120 |
|---|---|---|---|---|---|---|---|---|
| the rule | 1.00 | 0.82 | 0.63 | 0.54 | 0.45 | 0.38 | 0.32 | 0.25 |
| Exoside | 1.03 | 0.81 | 0.63 | 0.53 | 0.37 | 0.32 | 0.27 | 0.21 |
| engine, setting under test | 0.98 | 0.84 | 0.74 | 0.66 | 0.48 | 0.43 | 0.41 | 0.40 |
| engine today (one size, no switch) | 0.96 | 0.81 | 0.79 | 0.77 | 0.67 | 0.67 | 0.71 | 0.64 |

What this says, before any suspect:

1. **Exoside's 18 is not all its rule.** Its own rule, delivered perfectly on its own quads, gives 10.3 percent.
   The rest is spread: its quads on flat ground are 0.99 by 1.19 (a fifth longer one way, where nothing asks for
   it), 3.5 percent of those flat quads are thinner than 2 to 1, and its thin quads are shorter across than its own
   rule says (0.33 where the rule gives 0.44 on the same bend). That part is how its layout stretches, not a
   request. **So the fair aim for the engine's request is about 7 to 10 percent, not 18.**
2. **The rule and the probe agree with the count:** the rule on the probe asks for 1.19 times the quads, Exoside
   made 1.19 times, the engine aims at 1.18. The rule is the right one.
3. **The engine's sides are too long at every bend above 20 degrees,** by about a sixth at 20 to 40 degrees and by
   a half above 80, and they stop at 0.40: nothing shorter arrives, where Exoside goes to 0.21. That is the
   shortfall to explain: 6.7 percent asked by the rule on the engine's own quads, 2.8 landed.
4. Today's default hardly shrinks at bends at all (0.64 to 0.79 where the rule says 0.25 to 0.63): section 13.4
   again, the sizes do not arrive without `--size-map`.

**18.3 Suspect 2, the long side: cleared.** If every long side of Exoside's quads were cut back to the nominal
quad, 15.9 percent of them would still be thinner than 2 to 1 (18.1 as they are; 16.8 with a limit of 1.1). Its
thin quads are short across (median 0.33), not long along (median 0.91; 29 percent of them over 1.0). Worth 2
points of the 15 at most (`a_suspect2_longside.txt`).

**18.4 Suspect 1, the smoothing radius: a small part.** `--size-smooth` already exists and with `--aniso 1` it
only touches the tensor, so this needed no code. The Chibi with the setting under test at five radii (`e1/`; the
run at 4 is byte-identical to this morning's):

| `--size-smooth` | 4 (today) | 2 | 1.5 | 1 | 0.5 |
|---|---|---|---|---|---|
| quads | 5,930 | 5,821 | 5,778 | 5,792 | 5,810 |
| thinner than 2 to 1 | 2.8 % | 3.5 % | 4.4 % | 4.4 % | 4.2 % |
| shortest side asked | 0.32 | 0.28 | 0.27 | 0.25 | 0.23 |
| side at a bend over 120 | 0.40 | 0.37 | 0.36 | 0.36 | 0.33 |
| side at a bend of 40 to 60 | 0.48 | 0.47 | 0.45 | 0.45 | 0.47 |
| quads folded as extracted (0 at the end in all) | 1 | 3 | 4 | 7 | 2 |

A narrower reading asks for shorter sides (0.32 down to 0.23) and lands a point and a half more thin quads, then
stops gaining at 1.5. The sides that arrive barely move. Worth 1.6 points. Not the main cause, and not a number to
turn yet.

**18.5 What is left: the request against what arrives (suspect 3), and the engine does not write its sizes out.**
The log's "2.7 percent of faces ask for more than 2 to 1" counts triangles of the working mesh, not quads: a
triangle that asks for a small quad makes several, so the request counted in quads is larger than 2.7 and is not
known. It is needed three ways: (a) in quads, beside the 2.8 that land; (b) at the places of Exoside's thin quads,
along Exoside's own two directions (the handoff's question: what bend does the engine's tensor report there, and
what sides would it ask for); (c) at each quad of the engine's own result, beside the sides that quad really has.
And one stage further back: the FIRST map (the one the whole numbers between poles are read from) is a
least-squares fit to the asked sizes; if the request cannot be followed by any map with these poles (a rim that
fades out along its length asks for rows that have nowhere to end), the loss is already there, before the last
map. So the first map's own sizes are wanted too.

**The dump (diagnostic only, the one piece of code in this section).** With the environment variable
`QUADRE_SIZE_DUMP=<path>` set, and only then, a base pass with `--aniso` above 0 writes: `<path>` (the working
mesh's points in the input's own coordinates; per triangle its three points, area, normal, the two field
directions, the bend along each, the one-size bend, today's one size, the two asked sides, the smoothed tensor and
the tensor before smoothing) and `<path>.uv` (the first map's coordinates at each triangle's three corners). It
reads values the pass already has; it changes nothing the pass computes. Unset: no file, no new log line, output
byte-identical. Order: `QUADRE_ENGINE_SIZEDUMP_WORK_ORDER_2026-11-25.md`. Checked first on the coin, where the
answer is known (the rounded rim turns about 34 degrees per quad across and 3 along; asked side 0.54).

**18.6 The dump built and checked (engine e0460bc).** Opus built it from the order in one pass; Fable read the
diff (additions only, nothing the pass computes is touched) and re-ran the comparisons file against file: with the
variable unset the seven bench shapes are byte-identical to `defaults_2026-11-24/after/`; the setting under test on
the Chibi and the coin is byte-identical with the variable unset AND set; the default with the variable set writes
nothing. One pass wrote per run. **The coin, where the answer is known:** the rounded rim turns 33.1 degrees per
quad across; the tensor reads 31.8 in the middle of the rounding (33.1 before smoothing) and 2.2 along it; asked
side 0.56 where the rule on the true turn gives 0.55; the first map makes 0.56 of it and the finished result 0.57
(`c_coin_known_answer.txt`, `c_coin_request.txt`). So the dump's units are right, and on the coin every stage
delivers. Readers: `tools/dump.py`, `c_request.py` (request, first map, result), `d_exoside_vs_tensor.py`.

**18.7 The handoff's question, answered: the request is not weak** (`d_chibi_exoside_vs_tensor.txt`). At each of
Exoside's 5,948 quads on the Chibi the engine's tensor was read along that quad's own two directions and set
beside the probe's reading at the same place:

| at Exoside's 1,076 thin quads | bend along the short side | bend along the long side | the rule asks |
|---|---|---|---|
| Exoside's probe | 51 | 5 | 0.44 by 1.00 |
| the engine's tensor, same directions | 49 | 8 | 0.45 by 1.00 |
| the engine's own request there (its field's directions) | | | 0.46 by 1.00 |
| what Exoside's quads are | | | 0.33 by 0.91 |

The engine's field lies within 15 degrees of Exoside's quad directions on 87 percent of all quads (89 on the thin
ones). Over all of Exoside's quads the rule gives 10.3 percent thinner than 2 to 1 on the probe and **10.2 on the
engine's tensor.** The tensor against the probe, same place and direction: equal up to 40 degrees (ratio 1.00 to
1.06), then low: 0.90 at 40 to 60, 0.79 at 60 to 80, 0.73 at 80 to 120, 0.61 at 120 to 160. Before smoothing it
agrees at every bend (52, 69, 92, 141 where the probe reads 49, 69, 87, 133). So the smoothing costs only the
sharpest bends, which is why 18.4 found it worth little.

**18.8 The request counted in quads, and where it goes** (`c_chibi_request.txt`, `e_delivery_breakdown.txt`,
`e_long_side_profile.txt`, `e_long_side_asked_profile.txt`):

| the Chibi, thinner than 2 to 1 | `--size-smooth` 4 | 1.5 |
|---|---|---|
| asked, by triangle (the log's number) | 2.7 % | 2.7 % |
| asked, counted in quads | 5.9 % | 6.4 % |
| the first map | 3.7 % | 4.7 % |
| the finished result | 2.8 % | 4.4 % |

(10.3 on Exoside's quads and 5.9 on the engine's own triangles are the same rule: Exoside's quads sit thicker at
the bends, so they sample the bends more often. 18.2's "fair aim of 7 to 10" is, counted evenly, about 6 to 7.)

**Half the request is lost, and all of the loss is on the LONG side.** Where the request asks for 2 to 2.5 to 1
(0.43 across by 1.00 along) the result has 0.46 by 0.85; where it asks for more than 2.5 (0.37 by 1.00) the result
has 0.40 by 0.69. The short side arrives within 5 to 9 percent. If only the long sides arrived as asked the result
would hold 6.6 percent thin quads; if only the short sides did, 3.0. The loss is already in the first map (long
side 0.87 and 0.80), before the last map and the relaxation. Walking away from a band across it, the lines that
cross the band stay too close for six quads on either side (0.84 to 0.89 of the nominal quad) although the
request there asks for 1.00 along (median; 14 to 22 percent of those quads ask for under 0.9). Reading: a line
that crosses a bend keeps nearly one spacing along its whole run, the first map is a least-squares fit of
grid lines per distance, and wherever part of a run asks for closer lines the whole run gets closer lines. That
is how the first map weighs its errors, not the sizing. Not a small change: recorded for its own design section
(18.11 item 3). It costs quads (more columns across a bend than needed), it does not cost rings.

**18.9 What Exoside does beyond its rule: small quads carried a long way from the bend**
(`f_gradation_walk.txt`). Walking ACROSS a strong one-way bend (over 60 degrees one way, under 10 the other), ring
by ring, the side across:

| rings away from the bend | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|---|
| the rule on the probe there (Exoside's walk) | 0.35 | 0.38 | 0.47 | 0.63 | 0.94 | 1.00 | 1.00 |
| Exoside | 0.29 | 0.30 | 0.34 | 0.38 | 0.42 | 0.51 | 0.68 |
| engine, setting under test | 0.41 | 0.46 | 0.57 | 0.75 | 0.90 | 0.93 | 0.94 |
| engine, the same with `--size-smooth 1.5` | 0.38 | 0.44 | 0.58 | 0.76 | 0.95 | 0.94 | 0.95 |

**This is the "five rings where the engine fits three to four".** The engine follows the rule: it is back at the
nominal quad four rings out. Exoside starts shorter than its own rule at the bend (0.29 where the rule on the
probe says 0.35) and then lets the side grow slowly, about 1.1 times from one ring to the next for the first four
rings: six rings fit in the 2.4 nominal quads beside the bend where the engine has four. By distance both grow
at about 1.4 times per nominal quad; the difference is where they start (0.29 against 0.41) and that Exoside holds
its start for the first half quad. At 1.4 nominal quads from the bend Exoside's side is 0.42 and the engine's 0.69,
where the rule on the narrow probe says about 0.9. Those are the 5.8 percent of Exoside's quads that are thin
"where nothing asks" (18.2): the bend beside them asks. **Exoside's 18.1 percent in three parts: about 9 where its
rule asks for 2 to 1 or more, about 3 where the rule asks for less and it goes thinner, 5.8 beside bends.**

**18.10 The measured answer, in one place.** Why 2.8 percent against 18.1:

| | worth, in points of thin quads on the Chibi |
|---|---|
| Exoside's own rule, counted evenly over the shape, asks for about 6: the other 12 are not a request | about 12 |
| ... of those, small quads carried beside bends (gradation per direction, and a start below its rule) | 5.8 |
| the engine's request, in quads | 5.9 (equal to the rule's) |
| lost on the long side, in the first map | 3.1 (5.9 to 2.8) |
| suspect 1, the smoothing radius (reads bends over 60 degrees low) | 1.6 (2.8 to 4.4 at 1.5) |
| suspect 2, the long side's limit at the nominal quad | 2 at most, cleared |
| suspect 3, "the last map delivers less than the request" | true, but one stage earlier and only on the long side |

So: the request reads the shape as Exoside's probe does and asks for what Exoside's rule asks. What differs is
(a) Exoside keeps its quads small for about two nominal quads on either side of a bend, which the engine's
per-direction sizes do not do at all yet (they have no gradation: the tensor's smoothing is the only spread, and
it is an average, so it also blunts the bend itself), and (b) the first map shortens the long sides.

**18.11 What follows.**

1. **`--size-smooth 1.5` with `--aniso 1`, no code:** 2.8 to 4.4 percent thin on the Chibi, shortest side asked
   0.27, same poles, count 5,778. With `--aniso 1` the number only touches the tensor. It reads sharp bends right
   (18.7). Not adopted here: it belongs with item 2, which changes what the smoothing is for.
2. **Step 3, gradation per direction, now has its measurement** (section 19): the rule read sharply, then each
   side allowed to grow only slowly away from where it is short, which carries the short side beside the bend
   as Exoside does. A stand-in on the dump first.
3. **The first map's long sides** (18.8): its own design section, later. The first map is metriko's
   (`igm/parameterization.h`); the engine would need its own copy, as for the last map.
4. Not turned: the rule's strength (`--aniso-b0` 10). On the Chibi Exoside's sides above 40 degrees run a fifth
   under the ten-shape rule (0.37, 0.32, 0.27 where the rule gives 0.45, 0.38, 0.33); over the ten shapes they sit
   on it. One shape is not a reason to turn a number that ten shapes set.

**18.12 The rule's strength differs from shape to shape in Exoside** (`h_exoside_rule_per_shape.txt`): the
threshold fitted on bends of 40 to 80 degrees is 6.0 on the Chibi, 18.4 on the bucket, 6.2 on the film head, 12.2
on the hand, 8.5 to 10.8 on the other five sculpts; median 9.3. So 10 stays, and the Chibi is at the strong end of
Exoside's own spread: its quads at bends will stay a fifth to a quarter shorter than ours on this shape whatever
step 3 does. Worth knowing before anyone reads a Chibi close-up as the whole story.

---

## 19. Step 3, gradation per direction: design, with a stand-in run before any code (2026-11-25, 10:23 to 10:30, iMac, Fable 5.2; engine e0460bc, nothing built)

**19.1 What and why.** Section 18.9: beside a strong bend Exoside's side across grows slowly, ring by ring (0.29,
0.30, 0.34, 0.38, 0.42, 0.51, 0.68); the engine's is back at the nominal quad four rings out, because its
per-direction sizes have no gradation at all (today's one size has: `--gradation` 1.3, a min-propagation). Step 3
gives each direction the same limit: **a side may be at most G times longer per quad edge of distance than the
side in the nearest direction on a neighbouring triangle.** Short sides are carried outward and released slowly;
nothing is made longer. This is section 3.5's "gradation" item, unchanged in idea.

**19.2 The one fiddly part, settled: which of the neighbour's two sides.** Field labels turn at seams, so slot 0
on one triangle may be slot 1 on the next. For neighbours A and B with unit directions a0, a1 and b0, b1 (in
space): the pairing is straight (a0 with b0, a1 with b1) when `|a0.b0| + |a1.b1| >= |a0.b1| + |a1.b0|`, crossed
otherwise. Using both directions keeps it right across a hard crease, where the direction along the crease is
common to both faces and the other two are a right angle apart.

**19.3 The law.** As `sizing_field`'s own: allowed ratio between two neighbouring triangles = `G ^ d`, d the
distance between their centres in quad edges (floor 0.001); sweeps over all pairs until nothing changes (500 at
most). The fixed point does not depend on the order of the sweeps, which is what lets a stand-in check the build
number for number.

**19.4 The stand-in** (`tools/g_gradation_proto.py`, numpy, on the engine's own dumped sides; the Chibi). The
side asked ACROSS a strong one-way bend, read at Exoside's own rings so the rows compare place for place
(`g_gradation_proto_chibi.txt`; with `--size-smooth 1.5`):

| rings away from the bend | 0 | 1 | 2 | 3 | 4 | 5 | 6 | count asked |
|---|---|---|---|---|---|---|---|---|
| Exoside's quads | 0.29 | 0.30 | 0.34 | 0.38 | 0.42 | 0.51 | 0.68 | (made x1.19) |
| asked today (smoothing 4, no gradation) | 0.40 | 0.41 | 0.47 | 0.54 | 0.66 | 0.88 | 1.00 | x1.185 |
| asked, smoothing 1.5, no gradation | 0.38 | 0.39 | 0.46 | 0.57 | 0.72 | 0.99 | 1.00 | x1.193 |
| smoothing 1.5, G 1.5 | 0.38 | 0.39 | 0.44 | 0.48 | 0.55 | 0.66 | 0.79 | x1.249 |
| smoothing 1.5, G 1.4 | 0.38 | 0.38 | 0.42 | 0.47 | 0.52 | 0.61 | 0.72 | x1.280 |
| smoothing 1.5, G 1.3 | 0.38 | 0.38 | 0.41 | 0.44 | 0.49 | 0.54 | 0.64 | x1.345 |

Exoside's row, each ring over ring 0: 1, 1.03, 1.17, 1.31, 1.45, 1.76, 2.34. G 1.5: 1, 1.03, 1.16, 1.26, 1.45,
1.74, 2.08. **The shape of Exoside's profile is a growth limit of about 1.5 per quad edge;** the level stays a
quarter above Exoside's on this shape (18.12). With G of 1.3 or less the limit also starts to shorten the LONG
side (asked along 0.97 at 1.3, 0.81 at 1.2), which eats thin quads: 1.4 and 1.5 leave it at 1.00. The count asked
rises (x1.19 to x1.25 at 1.5, x1.28 at 1.4): quads the curves add. Exoside's own flat quads are 0.99 by 1.19, so
measured against its flat quads Exoside adds about x1.4 too; compared at equal counts the engine's flat quads will
come out larger, as Exoside's are. Thin share asked, counted in quads: 6.4 to 7.4 percent (the gain is in rings
beside the bend, which are mostly 1.5 to 2 to 1, not over 2).

**19.5 The build.** One switch, absent by default: **`--aniso-grade G`** (0 or absent = off; needs `--aniso`).
In the aniso branch of `run_base` the per-face loop is split in two with nothing reordered inside either half:
first every face's two sides are computed and kept; then, with the switch on, the min-propagation of 19.2 and
19.3; then the rest of today's loop (dividing the field vectors, the sizes for the last map, the count, the log's
numbers) reads the kept sides. With the switch off the second half sees exactly today's numbers in today's
order: `--aniso 1` stays byte-identical. The dump writes the sides after gradation. The `aniso:` log line gets
a tail when the switch is on (the limit, how many sides were shortened, the count asked before and after).

**19.6 Checks, and what is only recorded.** Must hold: the default on the seven bench shapes byte-identical; the
setting under test (`--aniso 1 --size-map --relax-shape own`) on the Chibi and the coin byte-identical; with the
switch on, the dumped sides equal the stand-in's (`dump/chibi_s1.5_g1.4.npy` and its two siblings) to rounding,
and the count asked equals the stand-in's (x1.249, x1.280, x1.345). Recorded, no pass mark: whether all seven
bench shapes still finish with the switch on; the Chibi's thin share, rings across a bend and ruler numbers beside
Exoside's; the coin's rim; the bracket's flat faces (16.5's bowing rows: more short sides are carried onto them).
The setting to read is `--aniso 1 --size-map --relax-shape own --size-smooth 1.5 --aniso-grade G`, G of 1.3, 1.4
and 1.5.

**19.7 Built: `--aniso-grade G` (engine 8d33bdd; 10:30 to 10:40, Opus from
`QUADRE_ENGINE_THINQUADS_STEP3_WORK_ORDER_2026-11-25.md`, Fable read the diff, checked it against the stand-in,
measured and looked).** Work folder `ab_harness/work/request_2026-11-25/order3/` (`STEP3_REPORT.md`, `step3.patch`,
`g/` the runs, `dump/`), Fable's measurements in `../m3/` (5,000 asked) and `../m3eq/` (Exoside's count),
equal-count runs in `../eq/`. The code went in as ordered. Two things beside the letter: the JSON gains the key
`aniso_grade`; Opus applied the CLI edits with a helper script left at `/tmp/q3edit.py`.

Every gate held, Opus's runs and Fable's own `cmp`: the default on the seven bench shapes byte-identical; the
setting under test on the Chibi and the coin byte-identical, also with `--size-smooth 1.5`, with
`--aniso-grade 0`, and the dump with the switch absent. **The build equals the stand-in:** on the Chibi's 146,348
sides the largest difference is 7e-9 at G 1.3, 1.4 and 1.5, and the count asked agrees to four decimals (x1.3445,
x1.2802, x1.2489). All eight shapes finish with the switch on; 0 folded quads at the end in every run.

**19.8 The Chibi, finished results, beside Exoside** (probe and ruler as in 18; "rings" = how many rings fit in
the first 2 nominal quads beside a strong one-way bend, `tools/w_ring_walk.py`):

| | quads | rings beside a bend | thin % | detail lost | loops off form | corner error |
|---|---|---|---|---|---|---|
| engine today, no switch | 6,121 | 2.3 | 0.0 | 0.41 | 8.3 | 2.1 |
| this morning's setting (`--aniso 1 --size-map --relax-shape own`) | 5,930 | 3.1 | 2.8 | 0.31 | 8.4 | 2.3 |
| the same with `--size-smooth 1.5` | 5,778 | 3.2 | 4.4 | 0.32 | 8.2 | 2.3 |
| ... and `--aniso-grade 1.5`, 5,000 asked | 6,350 | 3.5 | 3.9 | 0.29 | 7.8 | 2.3 |
| ... and `--aniso-grade 1.4`, 5,000 asked | 6,565 | 3.6 | 4.6 | 0.28 | 7.6 | 2.6 |
| ... and `--aniso-grade 1.3`, 5,000 asked | 6,939 | 3.8 | 3.8 | 0.27 | 7.7 | 2.6 |
| **at Exoside's count:** `--aniso-grade 1.5`, 4,650 asked | 5,989 | **3.5** | 5.9 | 0.31 | 8.2 | 2.5 |
| `--aniso-grade 1.4`, 4,500 asked | 5,834 | 3.4 | 4.4 | 0.30 | 8.1 | 2.6 |
| `--aniso-grade 1.3`, 4,250 asked | 5,988 | 3.5 | 4.7 | 0.32 | 7.9 | 2.4 |
| Exoside | 5,948 | **4.8** | 18.1 | 0.27 | 7.0 | 7.2 |

The side across, ring by ring from a strong bend: Exoside 0.29, 0.30, 0.34, 0.38, 0.42, 0.51; without gradation
0.38, 0.44, 0.58, 0.76, 0.95; G 1.4 at 5,000 asked 0.38, 0.40, 0.47, 0.52, 0.63, 0.79 (the stand-in's request at
Exoside's rings: 0.38, 0.38, 0.42, 0.47, 0.52, 0.61); G 1.4 at Exoside's count 0.40, 0.43, 0.49, 0.56, 0.73, 0.90.

What it says, plainly:

1. **The switch does what the design says:** the sides beside a bend now grow slowly, in the shape of Exoside's
   profile, and the result follows the request.
2. **At the same typed count it buys rings, detail and flow with more quads** (3.2 to 3.6 rings, detail lost
   0.32 to 0.28, loops 8.2 to 7.6, with 14 percent more quads at G 1.4).
3. **At Exoside's count the gain is small: 3.2 to about 3.5 rings, the ruler's other columns level.** The quads
   the gradation spends beside bends are taken from everywhere else, bends included (fewer asked, so a larger
   nominal quad, so a start of 0.40 in place of 0.38). Exoside stays at 4.8 rings because it STARTS shorter
   (0.29): on this shape its threshold is 6 where the ten-shape median is 9.3 (18.12), which makes its sides at
   strong bends a fifth shorter, and its flat quads are a fifth longer one way to pay for it.
4. So after sections 18 and 19 what separates the two on the Chibi's rims is no longer the smoothing, the
   relaxation, the last map or the gradation. It is **how short a side the rule asks for at a strong bend, for a
   given count**, and Exoside's answer to that differs by a factor of three from shape to shape. One shape
   cannot settle it: that is the bench's question (the same ring walk on all ten shapes).

**19.9 The other shapes** (`--size-smooth 1.5`, without and with `--aniso-grade 1.4`, 5,000 asked; counts only,
no ruler here):

| shape | without | with | today's default | Exoside |
|---|---|---|---|---|
| bucket | 5,167 | 5,733 | 5,781 | 4,657 |
| first sculpt | 7,656 | 8,200 | 7,311 | 7,175 |
| alien tree | 7,417 | 8,077 | 6,543 | 6,807 |
| student B | 5,626 | 6,000 | 5,510 | |
| bracket (hard edges) | 6,673 | 10,610 | 9,413 | 10,298 |
| Goblin Armor | 10,084 | 14,537 | 14,982 | 16,838 |
| coin | 5,760 | 5,856 | | |

- **The halved counts of 14.3 and 16.6 come back.** On shapes that are nearly all one-way bends `--aniso 1` alone
  asked for half the quads of one size (armor 9,732, bracket 6,673); with the gradation the armor is at 14,537 and
  the bracket at 10,610, where today's default and Exoside are.
- The coin's rim is untouched (0.0209 across by 0.0640 around with the switch, 0.0210 by 0.0639 without): its rim
  is wider than the limit reaches.
- Folded quads as extracted fall with the switch (bucket 14 to 6, first sculpt 24 to 12, armor 24 to 11): a
  smoother request is easier for the last map. On the armor the relaxation's guard took back 1,796 corner moves
  (0 everywhere else): recorded.
- **The bracket's flat faces still bow, and now cost more** (`m3/look/bracket_g1.4_threeq.png`): hard edges held
  and straight, but the rows on every flat face crowd toward its four edges and curve into the corners. Cause,
  read from the sizing, not yet measured: a kept hard edge reads as a very strong bend, so the sizing asks for
  short sides beside it, and the gradation now carries that request well into the flat face (37 percent of the
  bracket's sides are shortened, one by a factor of 5.9). A hard edge the layout already holds needs no rings
  beside it. **16.5's carry-over is NOT dealt with by step 3; it needs its own section** (leave kept feature
  edges out of the bend tensor, or cap the bend they contribute). Hard-edged parts stay on hold (3.6).

**19.10 Looked at** (one subject per picture, same camera and window as 11-24; labelled Chibi close-ups, held back
from David): the Chibi's left socket with `--size-smooth 1.5 --aniso-grade 1.4` at 5,000 asked
(`m3/crops/chibi_g1.4_left_socket.png`): four to five close rings on the rim's left wall, widening gradually onto
the cheek over two more, concentric and smooth, and the pole pair at the socket's top right corner of this
morning's result is gone. The same at Exoside's count (`m3eq/crops/chibi_g1.4_eq_left_socket.png`): about four
close rings, then two widening ones; this morning's result had three and then a jump; Exoside five.

**19.11 Where this leaves the setting under test, and what is next.**
- To read from here: `--aniso 1 --size-map --relax-shape own --size-smooth 1.5 --aniso-grade 1.5` (1.5 is the
  growth that matches Exoside's profile and leaves the long side alone; 1.4 beside it on the bench). Nothing is a
  default; the count rises with the switch, so results are compared at equal counts.
- Next, each with its own design section: (1) the rule's strength at strong bends for a given count (19.8 point
  4), read on all ten shapes with the ring walk before any number is turned; (2) kept hard edges in the sizing
  (19.9); (3) the first map's long sides (18.8); then step 4 (the limit, 4), step 5 (fallback order), the bench
  with Exoside, the corpus, blind sheets. Two default questions still wait for David and for pictures:
  `--relax-shape own` alone and `--size-map` alone.

---

## 20. The rule's strength at strong bends, on all ten shapes: the design, then the measurement (2026-11-25, 10:43 to 11:12, iMac, Fable 5.2; engine 8d33bdd; measuring only, no engine code)

Item 1 of 19.11. David's word covers the order ("then let's move on to next steps", 09:50). A third side session.
Work folder `ab_harness/work/strength_2026-11-25/` (`run.sh`, `tools/`, `runs/`, `probe/`, the `.txt` outputs named
below). 20.1 to 20.4 were written before any run.

**20.1 The question.** After sections 18 and 19 one thing separates the two tools on the Chibi's rims: at a strong
bend Exoside's quads start at 0.29 of a nominal quad across, the engine's at 0.40, both at the same quad count.
The engine's number for this is `--aniso-b0` (10: the bend, in degrees over one quad edge, above which a side
starts to shrink). But the Chibi is one shape, and Exoside's own strength there is at the strong end of its spread
(its fitted threshold is 6 on the Chibi, 18 on the bucket, 9.3 at the ten-shape median, 18.12). So: **at Exoside's
own quad count, is the engine's side at a strong bend longer than Exoside's on most of the ten shapes, or only on
some?** Only the first would be a reason to turn the number.

**20.2 The method.** The ten shapes are the ten of the bench that have an Exoside result: the Chibi, the bucket,
Suzanne, the film head, the hand, the first sculpt, the alien tree, the bracket (hard edges), student A and
student C. (Student B has no Exoside result.)

1. **The engine at Exoside's count.** The setting to read (`--aniso 1 --size-map --relax-shape own --size-smooth
   1.5 --aniso-grade 1.5`, with `--calign`), at a typed count chosen so the result lands within about 3 percent of
   Exoside's quad count on that shape. Two tries at most per shape: the first from what is known (the count made
   grows about as the typed count to the power 0.8; the Chibi: 5,000 typed makes 6,350, 4,650 makes 5,989), the
   second corrected from the first. One run at a time, 300 seconds each. A shape that does not finish is named.
   Exoside's results on five of the shapes were made with symmetry on; the engine runs without, as in 18 and 19.
2. **One ruler.** Exoside's probe (`size_rule.py`) run fresh on both results of each shape, with 5,000 as the
   asked count for BOTH, so both are read in one unit: the even quad at 5,000 ("nominal quad" below), and bends in
   degrees per nominal quad.
3. **Read from each record, for both tools** (`tools/t20_table.py`, the walk copied unchanged from
   `w_ring_walk.py`):
   - the ring walk: from every quad at a strong one-way bend (over 60 degrees along one side, under 10 along the
     other) across the bend, the side across at ring 0 to 5 and how many rings fit in the first 2 nominal quads;
   - the side by the bend walking along it (other bend under 10), and the **threshold fitted** from it (the
     median of side squared times bend) at bends of 40 to 80 and of 80 to 200 degrees: a tool's strength on that
     shape as one number, in the probe's unit. A side is the square root of threshold over bend, so a threshold
     half as large means sides 0.7 times as long at the same bend;
   - the share of quads thinner than 2 to 1, and the side on flat ground.
4. **A check the unit cannot fool.** The engine's rule is stated in its own nominal quad, and at a typed count N
   that quad is sqrt(5,000 / N) of the probe's. So a rule of 10 that arrives perfectly shows on the probe as a
   threshold of 10 x sqrt(5,000 / N): 10.4 on the Chibi at 4,650 typed. That number stands beside the engine's
   fitted threshold. A gap between those two is delivery (the smoothing at the sharpest bends, the maps), not the
   rule, and no value of `--aniso-b0` is the cure for it.

**20.3 What will count, written before the runs.** Three comparisons per shape, engine over Exoside, equal count:
the start (side across at ring 0), the strength (fitted threshold at 40 to 80 degrees), the rings. A shape "can
be read" by the walk when both tools have at least 40 walk starts on it; the threshold is read on every shape
that has at least 20 sides in the bend range. The bracket is in the table but read apart: its strong bends are
kept hard edges, which is item 2's subject (19.9).

- **"Turn the number"** needs all three: (1) the engine's start is longer than Exoside's by more than a tenth on
  at least seven in ten of the shapes that can be read; (2) the engine's threshold over Exoside's, median over
  the shapes, is above 1.25 (sides more than a tenth longer at the same bend); (3) the engine's fitted threshold
  is within 15 percent of its own rule on the probe (20.2 point 4), so the gap is the rule and a different number
  would arrive. Then the proposal is `--aniso-b0` = 10 x (median of Exoside's thresholds / median of the engine's),
  for David, with the table beside it, and the bench before and after before anything becomes a default.
- **"Leave it"**: the median of the threshold ratio is between 0.8 and 1.25 (sides within about a tenth), or the
  shapes split (the engine's start longer by more than a tenth on at least two shapes AND shorter by more than a
  tenth on at least two). Then 10 is the middle of Exoside's spread, no single number moves the engine nearer on
  most shapes, and the Chibi's gap is Exoside's shape-to-shape spread, not a wrong number.
- **"Not this number"**: the start is longer on most shapes but (3) fails, the sides at strong bends arrive
  longer than the engine's own rule asks. Then the cure is in delivery and the number stays.

If the shapes split, the table is also read for what goes with Exoside's strength from shape to shape (its count
made over typed, the share of the shape that is bent). Read only: no new mechanism in this section.

**20.4 Not in this section.** No engine code, no default, no change of `--aniso-b0` or any other number (a
change that looks right is recorded as a proposal with the table). Not the bracket's hard-edge sizing, not the
first map, not the corpus, not blind sheets, not the add-on.

**20.5 The runs (10:46 to 11:01), and the first finding: the engine can run only six of the ten.**
(`run.sh`, `run_pieces.sh`, `progress.txt`, `runs/`.)

| shape | typed | engine made | Exoside | off | note |
|---|---|---|---|---|---|
| Chibi | 4,650 | 5,989 | 5,948 | +0.7 % | file for file the 10:41 run |
| bucket | 4,020 | 4,704 | 4,657 | +1.0 % | |
| first sculpt | 4,040 | 7,087 | 7,175 | -1.2 % | second try (4,400 made 7,676) |
| alien tree | 4,200 | 6,839 | 6,807 | +0.5 % | |
| student C, one copy | 2,200 | 4,737 | 4,540 | +4.3 % | outside 3 percent after two tries (2,500 made 5,030) |
| bracket (hard edges) | 5,500 | 9,887 | 10,296 | -4.0 % | outside 3 percent after two tries (5,000 made 9,537); read apart |
| **Suzanne** | | refused | 6,210 | | an open shape (336 open edges, 3 pieces) |
| **film head** | | refused | 8,126 | | an open shape (691 open edges) |
| **hand** | | refused | 5,325 | | an open shape (220 open edges) |
| **student A** | | does not finish | 12,228 | | see below |

- **Three shapes are refused because they are open** (the engine takes closed shapes only; open shapes are a
  later item of the strategy audit). **Student A does not finish:** as given it is 63 pieces, one holding 99.99
  percent of the area and 62 specks of 6 to 10 triangles. Its main piece alone (`pieces/`, `tools/t20_pieces.py`)
  fails in the layout step at every fallback at 6,100 typed ("no loop through thalf"), runs out the 300 second
  clock at 7,000, and fails the same way with today's default and no new switch. So it is not this setting: a
  shape the engine does not finish, the corpus's kind of loss.
- **Student C is two exact copies of one shape on top of each other** (every point of one lies on a point of the
  other). The engine ran one copy; Exoside's result holds both copies as two pieces and one of them is the
  reference (4,540 quads). The probe's asked count is 2,500 on the one copy, which is the same nominal quad as
  5,000 on both.
- The stage 1 notes of 11-10 already said these five are refused (section 4.2 there); 19.11 said "all ten shapes"
  without checking. **So the engine's side of the table stands on five smooth shapes and the bracket.** Exoside's
  side exists for all ten.
- Correction to 20.2 point 4: the engine's own unit is 0.95 x sqrt(5,000 / N) of the probe's, not sqrt(5,000 /
  N): its first pass scales the quad edge by 0.95 (`--count-prescale`). The rule of 10 shows on the probe as 9.9
  to 10.6 on the five shapes (read from each run's dump).
- The counts made equal the counts the request asks for (first sculpt: the pass aims at 7,088, makes 7,087).

**20.6 The table** (`t20_table.txt`, `tools/t20_table.py`; unit: the nominal quad at 5,000, the same for both
tools; X = Exoside, E = the engine at Exoside's count).

The ring walk beside a strong one-way bend:

| shape | walk starts X / E | side across at ring 0 to 5, Exoside | the engine | start, E over X | rings in the first 2 nominal quads, X / E | thin %, X / E |
|---|---|---|---|---|---|---|
| Chibi | 305 / 220 | 0.29 0.30 0.34 0.38 0.42 0.51 | 0.39 0.40 0.48 0.59 0.75 0.88 | 1.32 | 4.8 / 3.5 | 18.1 / 5.9 |
| bucket | 65 / 45 | 0.51 0.52 0.64 0.82 0.97 1.05 | 0.43 0.49 0.64 0.88 1.02 1.07 | **0.84** | 2.7 / 2.7 | 7.3 / 6.1 |
| first sculpt | 293 / 197 | 0.30 0.33 0.37 0.40 0.43 0.45 | 0.43 0.46 0.54 0.60 0.61 0.60 | 1.41 | 4.8 / 3.4 | 18.3 / 6.5 |
| alien tree | 220 / 153 | 0.34 0.37 0.43 0.50 0.57 0.64 | 0.50 0.54 0.62 0.65 0.71 0.72 | 1.44 | 4.4 / 3.0 | 17.6 / 4.6 |
| student C | 232 / 212 | 0.37 0.38 0.40 0.41 0.43 0.47 | 0.41 0.43 0.46 0.49 0.51 0.53 | 1.13 | 4.3 / 3.7 | 24.9 / 9.5 |
| bracket (hard edges) | 548 / 989 | 0.30 0.35 0.38 0.40 0.44 0.49 | 0.32 0.33 0.38 0.45 0.59 0.78 | 1.05 | 4.5 / 4.1 | 28.5 / 30.8 |

The strength: the threshold fitted on the probe, by bend range (a side is the square root of threshold over bend,
so a larger threshold means longer sides at the same bend):

| shape | at 20 to 40 degrees, X / E | at 40 to 80, X / E | at 80 to 200, X / E | the engine's own rule on the probe | E arrived over its rule, at 40 to 80 / 80 to 200 |
|---|---|---|---|---|---|
| Chibi | 10.5 / 13.0 | 6.4 / 10.4 | 7.6 / 14.1 | 9.9 | 1.05 / 1.42 |
| bucket | 15.2 / 12.5 | 19.7 / 16.6 | 21.0 / 17.7 | 10.6 | 1.57 / 1.67 |
| first sculpt | 11.2 / 11.9 | 9.3 / 15.3 | 8.6 / 17.7 | 10.5 | 1.46 / 1.69 |
| alien tree | 13.0 / 11.5 | 10.2 / 15.0 | 9.4 / 21.6 | 10.4 | 1.44 / 2.08 |
| student C | 11.1 / 12.0 | 10.2 / 12.3 | 10.0 / 13.5 | 10.1 | 1.22 / 1.34 |
| bracket (hard edges) | 3.1 / 7.6 | 5.4 / 12.0 | 15.9 / 12.5 | 9.1 | 1.32 / 1.37 |

Read plainly, the five smooth shapes:

1. **The engine has fewer rings beside a strong bend on every shape but the bucket** (median 3.4 against 4.4),
   and its start is longer by more than a tenth on four of five (1.13 to 1.44), shorter on the bucket (0.84).
   So the Chibi was not a special case in what David sees.
2. **But the engine's own rule is not what makes them long.** The last column: on four of five shapes the sides
   arrive well above the engine's own rule (thresholds 1.2 to 1.6 times the rule at 40 to 80 degrees, 1.3 to 2.1
   times at 80 to 200). Only the Chibi delivers its rule at 40 to 80.
3. **The rule of 10 itself sits on Exoside's middle.** The rule on the probe (9.9 to 10.6) against Exoside's
   threshold at 40 to 80 degrees: Chibi 1.55, first sculpt 1.13, alien tree 1.02, student C 0.99, bucket 0.54.
   Median 1.02. Delivered as written, the engine's sides at those bends would equal Exoside's within 6 percent on
   three of five, be a quarter longer on the Chibi and a quarter shorter on the bucket.
4. **The gap grows with the bend, which a threshold cannot do.** Engine over Exoside, median of the five: 1.06 at
   20 to 40 degrees (already level), 1.47 at 40 to 80, 1.86 at 80 to 200. A lower `--aniso-b0` shortens every
   side above the threshold by the same factor: it would make the mild bends too dense to pay for the sharp ones.

Exoside's own strength on all ten, by this section's fit (its 11-06 records, which give today's numbers on the
shapes probed again today), with the engine's rule on the probe where the engine ran and an estimate where it
could not (typed count estimated from the five that ran; the rule moves only between 9 and 11, so the estimate
hardly matters):

| shape | Exoside's threshold at 40 to 80 | the engine's rule on the probe | rule over Exoside | sides, rule over Exoside |
|---|---|---|---|---|
| film head | 5.3 | about 9.1 (estimate) | 1.7 | 1.31 |
| Chibi | 6.4 | 9.9 | 1.55 | 1.24 |
| student A | 8.6 | about 9.0 (estimate) | 1.05 | 1.02 |
| Suzanne | 8.9 | about 9.9 (estimate) | 1.1 | 1.06 |
| first sculpt | 9.3 | 10.5 | 1.13 | 1.06 |
| alien tree | 10.2 | 10.4 | 1.02 | 1.01 |
| student C | 10.2 | 10.1 | 0.99 | 1.00 |
| hand | 12.3 | about 10.7 (estimate) | 0.9 | 0.93 |
| bucket | 19.7 | 10.6 | 0.54 | 0.73 |
| bracket (hard edges, 34 sides only) | 5.4 | 9.1 | 1.7 | 1.3 |

**Over the nine smooth shapes the median is 1.05: the rule of 10, delivered, is within 7 percent of Exoside's
sides on six of nine, a quarter to a third long on two (the Chibi and the film head, Exoside's strong end) and a
quarter short on one (the bucket).** Five of these rows are measured and four are estimates.

**20.7 Stage by stage: where the engine's sides at bends get long** (`t20_delivery.txt`, `t20_rows.txt`; the
dump of each run, which is identical to the run without it). The threshold at 40 to 80 degrees at each stage, on
the engine's own quads:

| shape | the rule, on the probe's bend | the rule, on the bend the engine reads | what the engine asks | what arrives | the engine's reading over the probe, at 40 to 60 / 60 to 80 | rows asked across a bend that arrive |
|---|---|---|---|---|---|---|
| Chibi | 9.9 | 10.5 | 10.0 | 10.4 | 0.96 / 0.91 | 95 % |
| bucket | 10.6 | 14.3 | 13.6 | 16.6 | 0.76 / 0.67 | 94 % |
| first sculpt | 10.5 | 12.4 | 11.9 | 15.3 | 0.87 / 0.77 | 86 % |
| alien tree | 10.4 | 12.2 | 11.9 | 15.0 | 0.88 / 0.81 | 90 % |
| student C | 10.1 | 10.2 | 10.1 | 12.3 | 1.00 / 0.98 | 90 % |

And at the walk's starts (bends over 60 degrees one way), the side across: the rule gives 0.35 to 0.37 on every
shape; the engine asks 0.36, 0.43, 0.37, 0.42, 0.37 and delivers 0.39, 0.43, 0.43, 0.50, 0.41 (Chibi, bucket,
first sculpt, alien tree, student C); Exoside's quads there are 0.29, 0.51, 0.30, 0.34, 0.37.

Two losses, both real, about the same size:

1. **The reading.** With `--size-smooth 1.5` the engine's bend tensor reads bends of 40 to 80 degrees a tenth to
   a third low on the bucket, the first sculpt and the alien tree, and right on the Chibi and student C. Before
   smoothing it reads right everywhere (0.95 to 1.04 of the probe). The Chibi's bends are wide; the other
   shapes' are narrower than the smoothing. 18.4 measured this on the Chibi and found it small: the Chibi was
   the wrong shape to judge it on.
2. **The arrival.** Of the rows the engine asks for across a bend of 40 to 80 degrees, 86 to 95 percent arrive
   (`t20_rows.py`: the request integrated along each quad's side, which should be exactly one quad). The sides
   that arrive are 5 to 16 percent longer than asked, more at sharper bends. Which stage loses them (first map,
   last map, relaxation) is not split here. 18.8's "the short side arrives within 5 to 9 percent" holds for the
   Chibi only.
3. What is left after both, at the strongest bends only: Exoside's quads at the walk's starts are shorter than
   the engine's RULE on three shapes (0.29, 0.30, 0.34 against 0.35 to 0.37), equal on student C, far longer on
   the bucket. About a tenth, on the shapes at Exoside's strong end.

**Which stage loses the rows: the first map** (`t20_request_maps.txt`, 18's `c_request.py` on the first sculpt
and the alien tree). Asked side against the side in the first map and in the finished result:

| asked side | 0.36 | 0.46 | 0.55 | 0.65 | 0.75 | 0.85 | 0.95 | 1.00 |
|---|---|---|---|---|---|---|---|---|
| first sculpt, first map | 0.41 | 0.52 | 0.60 | 0.68 | 0.75 | 0.81 | 0.88 | 0.97 |
| first sculpt, finished | 0.42 | 0.55 | 0.63 | 0.68 | 0.73 | 0.79 | 0.86 | 0.95 |
| alien tree, first map | 0.42 | 0.50 | 0.59 | 0.68 | 0.77 | 0.85 | 0.94 | 1.00 |
| alien tree, finished | 0.43 | 0.53 | 0.59 | 0.66 | 0.73 | 0.82 | 0.89 | 1.00 |

The first map evens the request out: short sides come out about a tenth long, long sides a few percent short,
and the later stages add little. 18.8 saw one half of this on the Chibi (the long sides); on shapes with narrower
bends the short sides lose too. This is 19.11's item 3 (the first map), wider than it was written: not "the long
sides" but "the first map pulls every side toward the average".

**20.8 A second reading, designed after 20.5 to 20.7 were in and before its own runs (11:04): the smoothing radius
on the bench.** 20.6 finds that part of the gap is the READING: with `--size-smooth 1.5` the engine's bend tensor
reads bends of 40 to 80 degrees a tenth to a quarter low on the bucket, the first sculpt and the alien tree, and
reads them right before smoothing. 18.4 tried smaller radii on the Chibi alone and without the gradation (no gain
under 1.5, more folded quads as extracted). The Chibi is the one shape whose bends are wide enough not to care,
and the gradation now does the spreading the smoothing used to do. So: the same five smooth shapes, the same
typed counts as 20.5, the setting to read with `--size-smooth` 1.0 and 0.5 in place of 1.5. No code, one run at a
time, the dump on (it changes nothing in the output). Read per run: the count (it must stay within 3 percent of
Exoside's, or the row is marked), the threshold at 40 to 80 degrees as asked and as arrived beside the rule's, the
rows that arrive across a bend, the walk's start and rings, thin share, quads folded as extracted, and whether
every shape still finishes. **What it is for:** whether the reading can be put right with a switch that exists.
It turns no number: a radius that reads better here is a candidate for the setting to read, to be judged on the
bench ruler and with pictures like any other, and it is recorded as such.

**The sweep's result (11:04 to 11:10; `sweep.sh`, `t20_sweep.txt`, `sweep/`): the radius alone is not the cure.**
All fifteen runs finished, no folded quad at the end, folded as extracted about level (2 to 17). `--size-smooth`
1.5 / 1.0 / 0.5:

| shape | quads | threshold asked at 40 to 80 (the rule: 9.9 to 10.6) | threshold arrived | walk's start | rings |
|---|---|---|---|---|---|
| Chibi | 5,989 / 6,005 / 6,349 | 10.0 / 9.6 / 9.3 | 10.4 / 10.2 / 11.3 | 0.39 / 0.37 / 0.39 | 3.5 / 3.6 / 3.6 |
| bucket | 4,704 / 4,605 / 5,046 | 13.6 / 14.2 / 11.9 | 16.6 / 19.4 / 13.7 | 0.43 / 0.48 / 0.39 | 2.7 / 2.5 / 3.0 |
| first sculpt | 7,087 / 7,058 / 7,998 | 11.9 / 11.5 / 10.8 | 15.3 / 15.3 / 13.4 | 0.43 / 0.43 / 0.42 | 3.4 / 3.5 / 3.6 |
| alien tree | 6,839 / 7,071 / 7,414 | 11.9 / 11.1 / 10.5 | 15.0 / 14.6 / 13.5 | 0.50 / 0.47 / 0.47 | 3.0 / 3.2 / 3.3 |
| student C | 4,737 / 4,991 / 4,939 | 10.1 / 9.9 / 9.9 | 12.3 / 12.0 / 13.6 | 0.41 / 0.41 / 0.43 | 3.7 / 3.8 / 3.7 |

At 0.5 the request comes down to the rule on four of five shapes (the reading is put right), but **the count
rises 4 to 13 percent at the same typed count** (the unsmoothed reading also sees small bends on flat ground),
the sides that arrive move less than the request, and the walk's start hardly moves (0.39 to 0.47 against 0.39 to
0.50) with more quads spent. At equal counts the gain would be smaller still. 1.0 is inside the noise of 1.5.
**So 1.5 stays in the setting to read.** The reading is a real loss, but while the first map evens the request
out, a sharper request does not arrive. Order of cures: the first map, then the reading (and then not by the
radius: by a reading that keeps the peak of a narrow bend without reading flat ground as bent, its own section).

**20.9 What goes with Exoside's strength from shape to shape: not its symmetry switch** (`exoside_sym.sh`,
`t20_exoside_sym.txt`; 20.3's read-only question). Exoside's three strongest shapes were all runs with symmetry
on and its two weakest with symmetry off, so that was the first thing to rule in or out, from results already on
disk (the same sculpts, 5,000 asked, symmetry on and off; no new Exoside run):

| Exoside's own result | quads | threshold at 40 to 80 | walk's start | rings |
|---|---|---|---|---|
| Chibi, symmetry on (the bench's) | 5,948 | 6.4 | 0.29 | 4.8 |
| Chibi, symmetry on (a second run, the suite's) | 5,910 | 6.3 | 0.29 | 4.8 |
| Chibi, symmetry off | 6,052 | 6.1 | 0.28 | 4.8 |
| Suzanne, symmetry on | 6,210 | 8.9 | 0.34 | 4.0 |
| Suzanne, symmetry off | 6,124 | 9.3 | 0.36 | 3.9 |

**Symmetry changes nothing; and two separate Exoside runs of one shape give the same numbers, so its strength on
a shape belongs to the shape.** Also not it, from 20.6's table: the count it makes over the count typed, and the
share of the shape that is bent (the bucket has the fewest bent quads and the weakest rule, the Chibi fewer than
the first sculpt and a stronger one). What does set it is not known. One thing the table does show: on four of
five shapes Exoside's threshold FALLS as the bend rises (Chibi 10.5, 6.4, 7.6 at 20 to 40, 40 to 80, 80 to 200;
first sculpt 11.2, 9.3, 8.6; alien tree 13.0, 10.2, 9.4; student C 11.1, 10.2, 10.0), so its sides shrink a
little faster with the bend than a square root does. That is the rule's curve, not its threshold, and it is worth
about a tenth at the sharpest bends (20.7 point 3). Recorded, not acted on.

**20.10 The answer, by 20.3.**

- (1) holds: the engine's start is longer than Exoside's by more than a tenth on four of the five smooth shapes
  that could be run (1.32, 1.41, 1.44, 1.13; the bucket 0.84).
- (2) holds: the engine's threshold over Exoside's at 40 to 80 degrees, median of the five, is 1.47.
- (3) fails: the engine's threshold is within 15 percent of its own rule on one shape of five (1.05, 1.57, 1.46,
  1.44, 1.22).

**So the verdict is 20.3's third: "not this number". `--aniso-b0` stays at 10, and no change to it is
proposed.** In plain words:

1. David's rings are a real, general gap, not a Chibi quirk: fewer rings beside a strong bend on five of six
   shapes (median 3.4 against Exoside's 4.4).
2. The rule of 10 is not the reason. It sits on the middle of Exoside's own spread (median 1.02 over the five
   measured, 1.05 over the nine smooth shapes with four estimated); Exoside's spread from shape to shape is far
   wider than any gap between the two rules (5.3 to 19.7).
3. The gap is that the engine's sides at bends arrive longer than its own rule asks, by two losses of about equal
   size: the smoothed reading of narrow bends, and the first map evening the request out.
4. Turning the number would be the wrong cure twice over: it would shorten the mild bends, where the two tools
   already agree, and its sharper request would not arrive anyway (20.8 shows a sharper request not arriving).
5. On the Chibi and the film head Exoside will stay ahead at the rims even with perfect delivery, by about a
   quarter in side length, and on the bucket the engine would be ahead: that is Exoside's shape-to-shape spread.
   Matching it shape by shape would need to know what sets it (20.9: unknown).

**20.11 What follows: a proposed order for David, nothing started.**

1. **The first map next** (19.11's item 3, now the larger and the general loss: every smooth shape but the Chibi
   loses a tenth on the short side there, and 18.8's long-side loss is the same evening-out seen from the other
   end). Its own design section; the first map is metriko's (`igm/parameterization.h`), the engine would need
   its own copy, as it has for the last map. The measure is ready: `t20_rows.py` (rows asked against rows that
   arrive) and the stage table of 20.7.
2. **Then the reading** (a design section: keep the peak of a narrow bend, do not read flat ground as bent;
   not the radius, 20.8), judged with the first map's cure in.
3. **Kept hard edges in the sizing** (19.11's item 2, the bracket) is untouched by this section and can go
   before or after; it only concerns hard-edged shapes, which are on hold.
4. **The bench is six shapes for the engine, not ten.** Any "bench with Exoside" claim until open shapes run
   (three shapes; the strategy audit's later item) and student A's failure is looked at (one shape) rests on
   five smooth shapes and the bracket. Worth David knowing before a gate is set on it. The corpus (60 shapes, 55
   whole) is wider but has no Exoside results.
5. Not proposed: the curve of the rule (20.9), a per-shape strength. Both need more than five shapes.

**20.12 Not measured, and what to hold.** The three open shapes and student A have no engine numbers (their
"rule over Exoside" rows in 20.6 are estimates). Student C and the bracket are 4 percent off Exoside's count
after two tries (student C over, which favours the engine by about 2 percent of a side; the bracket under). The
bracket is in the tables but in no verdict. No picture was made or judged in this section: it is rings and sides
by the probe only, so a setting that reads better here still owes pictures. The stage that loses the rows was
read on two shapes (first sculpt, alien tree). The dumps (177 MB) are in the session's scratch folder, not kept:
each comes back with one run (`QUADRE_SIZE_DUMP=<path>` on the command in `run.sh`).

---

## 21. The first map: what it solves, where the rows go, and why no cure inside it is worth a build (2026-11-26, 07:17 to 08:05, iMac, Fable 5.2; engine 8d33bdd; measuring only, no engine code)

Item 1 of 20.11. A fourth side session, one job: the first map "evens out" the sizes asked for (20.7); find out
why, and fix it behind a switch if the cause is clear. Work folder `ab_harness/work/firstmap_2026-11-26/`
(`dumps.sh`, `proto.sh`, `variants.sh`, `raw.sh`, `tools/`, `runs/`, `out/`). **The short answer: the cause is
clear and measured, the first map's share of the loss is smaller than 20.7 said, and nothing inside the first map
wins back more than 1 to 4 points of rows. No build was ordered.**

**21.1 What the first map solves** (read in metriko: `igm/parameterization_integ.ipp`,
`iterative_rounding/iter_rounding.h`, `iter_rounding_init.h`, `hmesh/utilities.h`; called from `run_base` at
`rp.integ()`). The engine hands it, per triangle, the field's two directions, each made 1 / (asked side) long.
The map has two coordinates, u and v (rows and columns are their level lines). It is one linear least-squares
fit: per triangle and per coordinate, the residual is (one nominal quad) x (the coordinate's gradient) minus
(direction / asked side), and the fit minimises the sum of the squared residuals over all triangles, each
triangle times a **pole weight** (8 grid cells over the triangle's distance to the nearest pole, never under 1;
metriko's guard against a map that winds round a pole the wrong way). Three things follow from the source:

- the error is counted in rows per distance, **per triangle, with no area factor**;
- **a row too few and a row turned off the field's direction are the same kind of error to it** (both are parts of
  one residual vector, counted alike);
- with the engine's settings (`localInjectivity` on, `seamless` off) the answer is this plain fit whenever it has
  no folded triangle; only if it has one does metriko run a second, slow stage (a barrier against folds), and
  that stage drops the pole weight.

**Proven on the dumps, not only read** (`tools/fm_check.py`, numpy on the `QUADRE_SIZE_DUMP` of each run; the
five runs are byte-identical to yesterday's): a least-squares fit leaves the weighted residuals round every
vertex in balance. Relative imbalance at the vertices that have one value (no seam through them), median:

| shape | with metriko's pole weight | with no weight | folded triangles in the map |
|---|---|---|---|
| first sculpt | 0.00000004 | 0.028 | 0 |
| alien tree | 0.00000004 | 0.034 | 0 |
| student C (one copy) | 0.00000007 | 0.024 | 0 |
| Chibi | 0.00000013 | 0.017 | 0 |
| bucket | 0.00000006 | 0.029 | 0 |

So on all five the engine's first map IS the plain pole-weighted fit: the barrier stage never ran. The pole
weight is not small: on the first sculpt (110 poles) its median is 2.5, a tenth of the triangles count more than
7.5 times a far one, the largest 85 times, and 63 percent count more than twice.

**21.2 A stand-in that is the first map** (`tools/fm_proto.py` builds the fit from a dump: the cut and the
quarter turns across it are read from the dumped map itself; `tools/lsq_eq.cpp`, a 100-line solver on the
engine's own copy of Eigen, a measuring tool and not engine code, solves it exactly). With today's weight it
gives the engine's own first map back: the largest difference of a gradient on any triangle is 0.0000015 rows
per nominal quad (first sculpt), 0.0000003 (alien tree), 0.0000002 (student C), 0.0000019 (Chibi), 0.0000008
(bucket). Every "what if" below is this stand-in with one thing changed; a solve takes half a second.

**21.3 The stage, read again at one count and at the same places: a correction to 20.7**
(`tools/fm_stage.py`, `out/stage_all.txt`, `out/stage_raw.txt`). 20.7 read "which stage" two ways that both
flatter the first map's part: by binning triangles by the side asked (this mixes in the places that bend both
ways, where no map can lay the sizes without a pole there), and in the pass's own unit. **The pass's unit is
0.95 of the quad the finished count gives** (`--count-prescale`: the first pass asks for 5 percent shorter
sides everywhere and the count fix then brings the result to the count aimed at), so "95 percent of the rows
arrive" in that unit is a perfect delivery. Read again: along each side of each quad of the FINISHED result, the
rows the request asks for across that stretch, the rows the first map lays across the same stretch, and the one
row the result has, all three brought to one quad count; classed by the probe's bend as in 20.

Of the rows asked across a strong one-way bend (the walk's starts: over 60 degrees one way, under 10 the other):

| shape | the first map lays | as the last map lays the quads (`--no-refine`) | the finished result has | lost in the first map / after it |
|---|---|---|---|---|
| first sculpt | 92 % | 88 % | 88 % | 8 points / 4 |
| student C (one copy) | 93 % | | 93 % | 7 / 0 |
| alien tree | 97 % | 88 % | 89 % | 3 / 8 |
| Chibi | 100 % | | 99 % | 0 / 1 |
| bucket | 105 % | | 100 % | none / 5 |

(At bends of 40 to 80 degrees: first sculpt 94 then 91, student C 92 then 94, alien tree 100 then 96, Chibi 99
then 99, bucket 106 then 99. On flat ground the result has 101 to 112 percent of the rows asked on four shapes,
95 on the bucket: the rows the bends lose come back as slightly smaller quads everywhere else, because the count
is restored evenly.)

What this corrects and what it confirms:

1. **20.7's last column, in the right unit:** of the rows asked across a bend of 40 to 80 degrees the finished
   result has 99, 99, 91, 96 and 94 percent (Chibi, bucket, first sculpt, alien tree, student C), not 95, 94,
   86, 90 and 90. Five points of every number there were the unit.
2. **The task's check, "confirm the stage on a third shape": half confirmed.** The first map is the stage that
   loses the rows on the first sculpt (8 of 12 points) and on the third shape, student C (7 of 7). It is NOT on
   the alien tree: 3 points in the first map, 8 after it, and those 8 are lost between the first map and the
   quads as the last map lays them (the whole numbers and the last map), not in the relaxation. The Chibi and
   the bucket lose nothing in the first map.
3. **The relaxation loses nothing** on the two shapes read raw (88 to 88, 88 to 89): `--relax-shape own` holds.
4. **The rule as it lands is a little weaker than written.** The rule's bend is read over the pass's quad, so at
   the finished count the rule of 10 shows on the probe as a threshold of 11.0 to 11.7, not the 9.9 to 10.6 of
   20.6. Against Exoside's threshold at 40 to 80 degrees that is 1.72, 0.59, 1.25, 1.13 and 1.10 (Chibi, bucket,
   first sculpt, alien tree, student C), median 1.13: delivered perfectly the engine's sides at those bends
   would be 6 percent longer than Exoside's at the median, where 20.6 said 1 percent. Not a reason to turn
   `--aniso-b0` here (an `--aniso-b0` of 9 would undo exactly this; that is the bench's question and David's
   call); recorded so the next reading starts from the right number.

So the whole delivery, request to finished result, at one count: nothing lost on the Chibi and the bucket, 7 to
12 percent of the rows at strong bends on the other three; the first map's part is 0 to 8 points.

**21.4 Why the first map loses rows where it does: a made-to-order control, and a law** (`tools/fm_plate.py`,
`out/plate_law.txt`, picture `out/FIRST_MAP_CONTROL_ROWS_CANNOT_END.png`). Suspects cleared first, on the
stand-in (first sculpt): it is not how the fit weighs short sides against long ones (weighting each triangle by
the rows it asks for, to the power 1, 2, 3 or 4, moves the side that arrives where 0.36 is asked from 0.404 to
0.397, 0.393, 0.394, 0.395 at equal count and folds 18, 104, 312, 599 triangles); it is not the field's own
directions (asked for 1 everywhere, the map lays 0.92 to 0.97 where the real request asks for less: the field
alone does not thin the rows at bends); and it is not a blur at the scale of the triangles (the error of a
triangle is the same as the error averaged over 8 triangle rings round it, correlation 0.99).

The control: a flat plate, a straight field, no poles, no seams, so nothing but the fit. Rows are asked 1 apart
everywhere except in one oval patch, where they are asked 0.4 apart: 5 rows across a band 2 wide in place of 2.
**A row cannot end.** Beyond the two ends of the patch the extra rows must either run on (a spacing error
there) or turn aside (a direction error there), and a fit that counts both alike does some of each and drops the
rest. For a patch `a` wide to each side across the rows and `b` long to each side along them, the share of the
extra rows that arrives at its centre should be b / (a + b); and if a spacing error counted P times a direction
error, b x sqrt(P) / (a + b x sqrt(P)). Measured on the plate:

| the band's length over its width | today's fit lays | the law | spacing counted 4 times direction | the law | counted 10 times | the law |
|---|---|---|---|---|---|---|
| 1 | 50.0 % | 50.0 | 65.9 % | 66.7 | 75.1 % | 76.0 |
| 2.5 | 71.1 % | 71.4 | 83.5 % | 83.3 | 89.3 % | 88.8 |
| 5 | 83.8 % | 83.3 | 91.7 % | 90.9 | 95.0 % | 94.1 |
| 10 | 92.1 % | 90.9 | 96.3 % | 95.2 | 98.1 % | 96.9 |

The law holds to the decimal. Three things it says about sculpts: a bend loses rows in proportion to how short
it is for its width (a round bump that asks for small quads both ways gets half; a long rim nearly all); the
loss has no scale, so no smoothing radius or mesh density changes it; and the only exchange on offer inside the
fit is rows against direction, at a poor rate (the square root). On the first sculpt the stand-in's numbers sit
on the law for a patch about 5 times as long as wide (83, 90, 94, 98 percent of the extra rows at a weight of
1, 4, 10, 30). The second cause, read from the stand-in, is the pole weight: the fit follows the request most
closely near poles and lets the bends far from a pole pay; with no pole weight at all the first sculpt's
sharpest bends get all their rows (91 to 100 percent by the engine's own classes), at the price of 19 folded
triangles.

**21.5 The candidate cures, each measured on the stand-in** (`variants.sh`, `out/variants_pole.txt`,
`out/stage_variants.txt`; read at the finished result's own strong bends as in 21.3; "folded" = triangles of
the plain fit that fold, which is what sends metriko into its barrier stage). Rows asked at the walk's starts
that the first map would lay:

| what is changed in the fit | first sculpt | student C | alien tree | folded triangles (the three shapes) | what it costs |
|---|---|---|---|---|---|
| nothing (today) | 92 % | 93 % | 97 % | 0, 0, 0 | |
| pole weight to the power one half | 93 | 95 | 98 | 0, 0, 0 (1 on the Chibi) | nothing measured: lines follow the field better |
| pole weight capped at 16 | 93 | 95 | 98 | 0, 0, 0 | nothing measured |
| pole weight capped at 8 | 94 | 96 | 98 | 3, 0, 2 | folds |
| pole weight capped at 4 | 95 | 97 | 98 | 12, 2, 9 | folds |
| no pole weight | 95 | 97 | 98 | 19, 2, 20 | folds; the guard it exists for is gone |
| a spacing error counted 2 times a direction error | 93 | 94 | 98 | 0, 0, 0 | lines off the field: median 5.5 to 6.9 degrees on the first sculpt, worst hundredth 30 to 36; rows more than 20 degrees off square to the columns on 27 percent of the triangles (18 today) |
| counted 4 times | 94 | 95 | 99 | 8, 1, 0 | median 8.6, worst hundredth 41, off square on 36 percent; folds |
| counted 10 times | 96 | 96 | 99 | 72, 5, 1 | median 11.7, worst hundredth 49, off square on 47 percent; folds |
| capped at 4 and counted 4 times | 96 | 98 | 99 | 13, 8, 3 | both |

(The Chibi stays at 99 to 101 percent and the bucket at 102 to 105 under every row tried on them, which is all
but "counted 2 times", "counted 10 times" and the last: nothing to win there. The
pole weight's reach, 8 cells cut to 4 or 2, changes nothing: 92, 93, 97.) Also tried and no better: letting the
lines turn only on flat ground (direction counted a tenth where nothing bends: 0.36 asked arrives 0.397 for
0.406 today, 135 folded triangles; the turning that helps is right at the bend's ends, where direction matters
most).

Cost and risk of building any of them: the weight is fixed inside metriko's `integ()`, so the engine would
need its own copy of that step first (about 80 lines, a new `src/quadre_firstmap.h`, part A byte-identical as
`quadre_slim.h` was), then the switch (part B): one short order, about 20 minutes of Opus and 15 of checks.
The rows that fold triangles would need more: with a fold the result is no longer this fit but metriko's
barrier stage, which drops every weight, works on some 550,000 unknowns and was never exercised on the bench
(21.1), so its copy could not be proven byte-identical on these shapes and its time is unknown.

**21.6 The verdict: the cause is clear, the cure is not worth the build. Stop at the numbers.**

- What can be won without folds or loss of flow is 1 to 2 points of the rows asked at strong bends, on two
  shapes of five (pole weight to the power one half, or capped at 16). In side length at the bend that is 1 to 2
  percent. The gap to Exoside on those shapes is 13 to 41 percent in side length (the walk's start, 20.6) and one
  ring in 4.4 (3.4 against 4.4 at the median).
- What wins 3 to 5 points folds triangles or turns the rows a further 3 to 6 degrees off the form at the
  median, and still closes only a tenth of the gap on the first sculpt (a third on student C, whose gap is the
  smallest of the four shapes that have one).
- The first map is exactly what its source says, it is the stage that loses the rows on two shapes of five
  only, and its loss there is 7 to 8 points, half of which is the law of 21.4 that no weight inside the fit
  removes at a fair price.
- So `QUADRE_ENGINE` gets no own copy of the first map now. If a later step needs one (a pole weight to the
  power one half as a general improvement of the first map, to be judged on the bench ruler and the corpus, not
  on rings), 21.5 has the size of the order and this folder has the stand-in to design it on.

**21.7 Where the rings are, from here** (a proposed order for David, nothing started; each with its own design
section first):

1. **The alien tree's 8 points after the first map** (and the first sculpt's 4): the whole numbers between
   poles and the last map. The measure is ready (`tools/fm_stage.py`, with `--no-refine` it separates the
   relaxation). It is the one stage loss of that size not yet explained.
2. **The reading of narrow bends** (20.11 item 2, unchanged): still a tenth to a third low on three shapes.
3. **The rule itself at the strongest bends:** 21.3 point 4 (the rule lands at 11 to 11.7 on the probe, 6
   percent long against Exoside at the median) and 20.9 (Exoside's sides shrink faster with the bend than a
   square root). With David's question of 11:54 on 11-25 (what sets Exoside's strength per shape), this is now
   the largest single part of the gap on the first sculpt: the rule as it lands 12 percent, the reading 7, the
   delivery 8 (first map 6, after it 2 to 3), in side length at bends of 40 to 80 degrees.
4. **What would really cure "a row cannot end": poles that answer to the sizes.** A row can end at a pair of
   poles (a three and a five). Today the poles come from the field alone, before any size is known. A field
   solved in the sizing's own metric would put such pairs where a band of extra rows stops. That is a change to
   the field stage, large, its own design note; recorded here because 21.4 is the measurement that argues for
   it. It is also the likely answer to the places that bend both ways.
5. Kept hard edges in the sizing (the bracket), steps 4 and 5, the bench, the corpus, blind sheets: as in 20.11.

**21.8 Not measured, and what to hold.** The stand-in predicts the first map exactly; what the whole numbers
and the last map would make of a changed first map was not run (no build), so "points of rows in the first map"
is an upper reading of what would reach the result. The raw (`--no-refine`) split was read on two shapes. The
bracket was not read (kept hard edges, on hold). The law of 21.4 is exact on the plate; on sculpts it is a
reading (the first sculpt's numbers fit a patch 5 times as long as wide), not a fit per bend. The Chibi's first
map folds 1 triangle with the pole weight to the power one half: any such switch would meet the barrier stage
on some shapes. No picture of a result was made or judged (there is no new result); the one picture is the
control's. The dumps (150 MB) and the stand-in's solve files are in the session's scratch folder, not kept:
`dumps.sh <folder>` brings the dumps back in 75 seconds, `proto.sh` and `variants.sh` the rest;
`tools/lsq_eq.cpp` builds with `clang++ -std=c++17 -O2 -DNDEBUG -I <engine>/build/_deps/eigen-src`.

---

## 22. The reading of narrow bends: why it reads low, why a smaller radius is no cure, and two readings for two jobs (2026-11-26, 08:12 to 08:52, iMac; Fable 5.2 measured, designed and checked, Opus 5.5 built from `QUADRE_ENGINE_READING_WORK_ORDER_2026-11-26.md`; engine 8d33bdd, then cae237d)

Item 2 of 21.7. A fifth side session, one job: the engine's own bend reading (the smoothed tensor that drives the
sizing) reads bends of 40 to 80 degrees a tenth to a third lower than the probe on the bucket, the first sculpt
and the alien tree (20.7). Why, and is there a small cure? Work folder `ab_harness/work/reading_2026-11-26/`
(`variants.sh`, `grade.sh`, `width.sh`, `bench.sh`, `after.sh`, `tools/`, `out/`, a `README.md`). 22.1 to 22.7 are
measuring and design, on this morning's dumps, with no engine run and no engine code; 22.8 is the build, 22.9 to
22.12 what it does at equal count. **The short answer: the cause is clear (the smoothing's window is wider than
the bends, and it cannot be shrunk because the gradation carries scatter); a small cure for half of it is built,
opt-in (`--aniso-sharp 0`): the quads on narrow bends arrive about a tenth shorter on three shapes of five, the
rings beside a bend do not move.**

**22.1 The three suspects, and what the two readings are.** The task named three: (1) the smoothing blurs a bend
narrower than its reach; (2) the working mesh is too coarse across a narrow bend to see it; (3) the two measures
differ in what they call a bend.

- **The probe** (`size_rule.py`): on the SCULPT itself, the turn of the surface between two points half a nominal
  quad apart along the walk (each normal averaged over a tenth of a quad). A net turn through a window half a
  quad wide.
- **The engine** (`bend_tensor_field`, `quadre_base.h`): on the WORKING mesh, per triangle a tensor from the fold
  angles of its three edges (both bends made positive), then one implicit diffusion step over the triangles,
  `(M + t x mean area x L) S = M S_raw`, t = `--size-smooth`. Read from the source: across a long bend that step
  is a two-sided exponential window, `exp(-|x| / sigma) / (2 sigma)` with `sigma^2 = t x mean triangle area /
  sqrt 3`, which spreads as far as a box `sqrt(24) x sigma` wide.

**22.2 A stand-in that is the engine's smoothing** (`tools/rd_lib.py`, numpy, conjugate gradients;
`tools/rd_check.py`, `out/check_standin.txt`). The dump holds the tensor before and after smoothing, so the
stand-in can be checked number for number: on the five smooth shapes its smoothed tensor differs from the engine's
by 0.00000004 degrees at most (of up to 158); with the stand-in of the gradation (19.4) on top, its sides equal
the dump's to 0.000000009 and the count asked equals the dump's header to four decimals (`tools/rd_grade.py`).
Every "what if" below is this stand-in with one thing changed.

Two facts fall out at once. The working mesh has about 61,000 triangles whatever count is typed, so it has 13.2
to 13.8 triangles per quad of the pass on four shapes (triangle edge about 0.41 of a quad) and 24.7 on student C
(typed 2,200; edge 0.31). **And the smoothing's reach is fixed in triangles, not in quads: at `--size-smooth 1.5`
the window is 1.24 quads wide on four shapes and 0.92 on student C.** It grows with the typed count.

**22.3 Suspect 1 is the cause; 2 and 3 are cleared** (`variants.sh`, `out/variants_radius.txt`; `width.sh`,
`out/width.txt`). The reading over the probe's reading at the same place and along the same direction, at the
engine's own quads, bends of 40 to 60 / 60 to 80 / 80 to 120 degrees (other bend under 10):

| `--size-smooth` | first sculpt | alien tree | bucket | Chibi | student C |
|---|---|---|---|---|---|
| none | 0.97 / 0.95 / 1.06 | 0.99 / 0.97 / 0.95 | 1.04 / 1.02 / 0.92 | 1.00 / 0.98 / 1.01 | 0.98 / 0.98 / 1.02 |
| 0.5 | 0.92 / 0.86 / 0.93 | 0.93 / 0.89 / 0.82 | 0.87 / 0.82 / 0.77 | 0.98 / 0.96 / 0.95 | 1.00 / 1.00 / 0.98 |
| 1.5 (the setting to read) | 0.87 / 0.77 / 0.83 | 0.88 / 0.81 / 0.68 | 0.76 / 0.67 / 0.64 | 0.96 / 0.91 / 0.88 | 1.00 / 0.98 / 0.90 |
| 4 (the engine's default) | 0.79 / 0.71 / 0.71 | 0.81 / 0.69 / 0.57 | 0.62 / 0.53 / 0.52 | 0.97 / 0.84 / 0.78 | 0.99 / 0.94 / 0.79 |

(The same at Exoside's quads, a second sampling: within 0.05 of these on every row.) **Without smoothing the
working mesh reads what the probe reads, at every bend and on every shape:** so the mesh is not too coarse to see
a narrow bend at the median (suspect 2), and the two measures mean the same thing by a bend (suspect 3). The loss
grows steadily with the radius: it is the smoothing.

And it is the size of loss a window of that width must give. Walking across each strong one-way bend (the walk's
starts) on the working mesh, the unsmoothed reading's profile (median over the walks, centred on its peak):

| shape | the bend's width at half height (quads of the pass) | the window (quads) | the smoothed peak over the unsmoothed | the window's own kernel on that profile predicts |
|---|---|---|---|---|
| first sculpt | 0.49 | 1.24 | 0.73 | 0.69 |
| alien tree | 0.73 | 1.26 | 0.73 | 0.75 |
| bucket | 0.50 | 1.23 | 0.67 | 0.60 |
| Chibi | 0.90 | 1.26 | 0.82 | 0.78 |
| student C | 0.45, on ground already bent 47 degrees | 0.92 | 0.83 | 0.80 |

**The strong bends are 0.45 to 0.9 of a quad wide and the window is 1.4 to 2.5 times wider than they are.** The
kernel alone gives the loss measured within 2 to 7 points on all five. The Chibi and student C read right at
their quads (20.7) because the Chibi's rims are the widest and student C's bends rise from ground that is itself
bent (and its window is the smallest).

One guess of 20.8 is corrected: "the unsmoothed reading also sees small bends on flat ground" is not so. Of the
flat ground (probe under 5 degrees both ways) the reading puts over the rule's threshold of 10: first sculpt 9.3
percent unsmoothed, 11.9 at 1.5, 15.6 at 4; alien tree 5.0, 7.8, 10.0; bucket 0.9, 3.5, 5.3; student C 4.7, 11.2,
19.0. **The smoothing reads MORE flat ground as bent, not less: it spills each bend onto the flat ground beside
it.**

**22.4 Then what is the smoothing for, today? It shields the gradation from scatter** (`tools/rd_scatter.py`,
`out/scatter.txt`; `grade.sh`, `out/grade_radius.txt`). A working triangle is 0.41 of a quad across and a strong
bend 0.5: **the working mesh has about one triangle across a narrow bend.** One triangle's reading comes from
three fold angles; it is right at the median and scattered one by one:

| | first sculpt | alien tree | bucket | Chibi | student C |
|---|---|---|---|---|---|
| two neighbouring triangles differ by a factor of (median / worst tenth), unsmoothed | 1.22 / 1.92 | 1.19 / 1.73 | 1.15 / 1.60 | 1.18 / 1.74 | 1.18 / 1.61 |
| the same at 1.5 | 1.08 / 1.34 | 1.06 / 1.27 | 1.04 / 1.31 | 1.05 / 1.30 | 1.05 / 1.21 |
| count asked, unsmoothed over today's, BEFORE the gradation | +2.9 % | +2.6 % | +1.6 % | +0.8 % | +1.7 % |
| the same AFTER the gradation (`--aniso-grade 1.5`) | +35 % | +26 % | +12 % | +14 % | +32 % |
| sides the gradation shortens, unsmoothed / today | 49 / 25 % | 43 / 19 % | 22 / 9 % | 16 / 8 % | 51 / 28 % |

The rule alone hardly cares about the scatter (the count moves 1 to 3 percent). The gradation does: it is a
min-propagation, every side is held to the SHORTEST side near it, so one triangle that reads high by chance drags
every side within a quad or two down with it. On the unsmoothed reading it shortens half of all sides on the
sculpts and asks for a quarter to a third more quads. That is the whole of 20.8's "the count rises 4 to 13
percent at 0.5": not flat ground, the gradation carrying scatter.

**22.5 So a smaller radius is no cure, and neither is a smarter smoothing: read at EQUAL count**
(`tools/rd_grade.py`: the rule on the reading, the gradation, then every side brought to today's count, since a
request that asks for more quads everywhere is compared at equal counts and gets a larger quad back;
`out/grade_radius.txt`, `out/grade_metric.txt`, `out/grade_rim.txt`, `out/grade_rim_hard.txt`). The side asked at
the walk's starts over today's, and what it costs:

| the reading | first sculpt | alien tree | bucket | Chibi | student C | count asked over today's | quads on flat ground |
|---|---|---|---|---|---|---|---|
| the aim: the rule on the probe's bend | 0.94 | 0.90 | 0.85 | 0.97 | 1.00 | | |
| no smoothing | 0.97 | 0.96 | 0.84 | 0.97 | 1.05 | +12 to +35 % | 6 to 16 % longer on four |
| `--size-smooth 0.5` | 0.98 | 0.97 | 0.92 | 0.98 | 1.02 | +3 to +10 % | 2 to 5 % longer on four |
| smoothing in the metric of the quads asked (a window one finished quad wide) | 0.96 | 0.97 | 0.92 | 0.98 | 1.04 | +3 to +15 % | 2 to 6 % longer on four |
| smoothing along a one-way bend only, never across it | 0.99 | 0.97 | 0.95 | 0.98 | 1.01 | +2 to +4 % | 1 to 2 % longer |

Every one of them gives back most of what it reads: the sharper it reads, the more scatter the gradation
carries, the more quads are asked everywhere, and at equal count the side at the bend is 1 to 4 percent shorter
on the sculpts where 6 to 10 is on offer (the bucket, whose ground is clean, gets 5 to 16 of its 15). This is
20.8's sweep explained: the request came down, the count went up, the walk's start hardly moved.

**22.6 The cure that follows from the cause: two readings for two jobs** (`tools/rd_two.py`,
`out/two_readings.txt`). The smoothing does two jobs with one number: it reads the bend for the rule, which
wants a sharp reading, and it feeds the gradation, which needs a calm one. Give each its own:

1. the calm reading (`--size-smooth`, as today) gives the sides the gradation carries, exactly as today;
2. then each triangle's own two sides are also held to what a SHARP reading of the bend asks there:
   `side = min(the side after the gradation, the rule on the sharp reading)`.

The sharp reading's scatter then acts only on the triangle it sits on. It is not carried. On the stand-in, at
equal count, the side asked at the walk's starts (probe quads, in the pass's own scale):

| | first sculpt | alien tree | bucket | Chibi | student C |
|---|---|---|---|---|---|
| today | 0.371 | 0.415 | 0.428 | 0.364 | 0.374 |
| **two readings, the sharp one unsmoothed** | **0.345** | **0.380** | **0.371** | **0.352** | **0.373** |
| the aim: the rule on the probe's bend | 0.348 | 0.373 | 0.363 | 0.352 | 0.374 |
| over today's, sharp unsmoothed / at 0.25 / at 0.5 | 0.93 / 0.96 / 0.98 | 0.92 / 0.95 / 0.96 | 0.87 / 0.91 / 0.93 | 0.97 / 0.98 / 0.98 | 1.00 / 0.99 / 0.99 |
| count asked over today's, unsmoothed / 0.25 / 0.5 | +8.3 / +4.6 / +3.0 % | +7.1 / +4.0 / +2.7 % | +3.2 / +1.7 / +1.1 % | +2.7 / +1.5 / +1.0 % | +4.6 / +2.5 / +1.6 % |
| quads on flat ground, at equal count (unsmoothed) | 4.0 % longer | 3.5 % | 1.6 % | 1.3 % | 2.3 % |
| neighbouring triangles' short sides differ by (median / worst tenth), today, then unsmoothed | 1.03 / 1.10, 1.06 / 1.19 | 1.02 / 1.10, 1.05 / 1.17 | 1.00 / 1.09, 1.00 / 1.11 | 1.00 / 1.07, 1.00 / 1.10 | 1.01 / 1.07, 1.03 / 1.12 |

**With the sharp reading unsmoothed the request lands on the rule by the probe on all five shapes, within 2
percent:** 7, 8 and 13 percent shorter sides at strong one-way bends on the three shapes that read low, 3 on the
Chibi, nothing on student C, at equal count. The price is a rougher request (the last row: neighbouring sides
differ by up to a fifth in the worst tenth, where the gradation's own limit allows about a tenth) and flat quads
1 to 4 percent longer. Whether the two maps follow a rougher request cleanly (folded quads as extracted, rows
that wobble) is what only a build can say; the sharp reading's own smoothing (none, 0.25, 0.5) is the knob for
it.

**22.7 The build.** One switch, absent by default: **`--aniso-sharp T`** (needs `--aniso`; T = the smoothing of
the second, sharp reading, 0 = none; absent = off, kept as -1 inside like `--relax-rounds`). In the aniso branch
of `run_base`, right after the gradation block and before the second half of the loop: a second
`bend_tensor_field(*hm, T)`, and per face and per direction the same rule as the first half's, kept only where
it is shorter than the side already there. Nothing else moves: the gradation, the count, the dump, the last map
and the relaxation read `side` as before, so the dump writes the final sides and the log's numbers follow. With
the switch absent no line of today's path changes: default and `--aniso` results stay byte-identical. The
`aniso:` log line gets a tail when the switch is on; the JSON gains `aniso_sharp`. Must hold: the default on the
seven bench shapes and the setting to read on the five smooth shapes at Exoside's counts byte-identical; the dump
with the switch absent the same file; `--aniso-sharp 1.5` beside `--size-smooth 1.5` the same result as absent
(the sharp reading is then the calm one and shortens nothing); with the switch on, the dumped sides equal the
stand-in's. Recorded, no pass mark: all six runnable bench shapes at Exoside's counts with T of 0 and 0.25
(finish, folded quads as extracted and at the end), then by the probe: the request against the rule at bends of
40 to 80 degrees, the sides there against Exoside's, the rings beside a strong bend. Order:
`QUADRE_ENGINE_READING_WORK_ORDER_2026-11-26.md`. Size: about 20 lines in `quadre_base.h`, 8 in the CLI, one
build, about 20 engine runs.

**22.8 Built: `--aniso-sharp T` (engine cae237d; 08:30 to 08:41, Opus from
`QUADRE_ENGINE_READING_WORK_ORDER_2026-11-26.md`, Fable read the diff, compared the files, checked the build
against the stand-in and committed).** Work folder `ab_harness/work/reading_2026-11-26/order/`
(`READING_REPORT.md`, `reading.patch`, `set/`, `def/`, `sharp/` the runs). The code went in as ordered, to the
letter: the option in `BaseOptions`, one block of 17 lines after the gradation, the log's tail, and the CLI's
seven places (the child's `argv[29]`). Beside the letter: Opus made the CLI edits with a one-off Python
replacement run from `/tmp` and kept a small `lib.sh` in the order's folder.

Every gate held, Opus's runs and Fable's own `cmp` of the files: the setting to read with the switch absent on
all six runnable bench shapes at Exoside's counts byte-identical to yesterday's results, `aniso:` lines included;
the default on the seven bench shapes byte-identical; the size dump with the switch absent the same file as this
morning's; `--aniso-sharp 1.5` beside `--size-smooth 1.5` the same result ("0 of 135592 sides shortened");
`--aniso-sharp 0` without `--aniso` equal to the default. **The build equals the stand-in:** on the Chibi's
135,592 sides and the first sculpt's 121,448, at T 0 and at 0.25, the largest difference is 0.000000007, and the
count asked agrees to four decimals (x1.2998 and x1.2847 on the Chibi, x1.8994 and x1.8359 on the first sculpt;
`out/check_build.txt`). The engine's own log counts the sides the sharp reading shortens as the stand-in does
(first sculpt 26.3 percent, alien tree 30.1, bucket 16.2, Chibi 8.5).

At yesterday's TYPED counts (so with more quads: not the comparison, only whether it runs) all six shapes finish
at T 0, no folded quad at the end, and folded quads as extracted are level with today's on the smooth shapes
(today / with the switch: Chibi 2 / 2, bucket 9 / 4, first sculpt 9 / 12, alien tree 17 / 16, student C 12 / 3).
So the rougher request does not break the maps. **The bracket is the exception, as expected for hard edges:** its
kept edges read as enormous bends on an unsmoothed reading (sides shortened by a factor of up to 32 on their own
triangles), folded quads as extracted go from 5 to 14 and the pass takes 47 seconds for 19. Hard-edged parts stay
on hold (3.6, 19.9); the switch is not for them until kept edges are left out of the sizing.

**22.9 The bench at EQUAL count: the request lands on the rule, the quads at narrow bends arrive a tenth shorter,
the rings beside them do not move** (08:41 to 08:49; `bench.sh`, `bench/progress.txt`, `out/rows_sharp.txt`,
`out/table_sharp_t0.txt`, `out/table_sharp_t0.25.txt`; tools `tools/rd_row.py`, yesterday's `t20_table.py`). The
six runnable bench shapes, the setting to read plus `--aniso-sharp` 0 and 0.25, each brought back to the count
yesterday's run without the switch made on that shape (four tries at most; landed within 1.7 percent at T 0, and
within 1.5 at 0.25 but for student C, 3.1 under). Typed counts that land there: at T 0 Chibi 4,440, bucket 4,010,
first sculpt 3,500, alien tree 3,370, student C 2,200, bracket 4,860; at 0.25 4,650, 4,020, 3,840, 3,880, 2,200,
4,840. Every run finished; no folded quad at the end in any. Read by the probe, every stage brought to the
finished count.

At bends of 40 to 80 degrees (other bend under 10), the side over the rule's side on the probe's bend, today /
`--aniso-sharp 0` / `--aniso-sharp 0.25`:

| shape | the side ASKED over the rule | the side that ARRIVED over the rule | at the walk's starts, asked | at the walk's starts, arrived |
|---|---|---|---|---|
| first sculpt | 1.06 / **0.96** / 1.00 | 1.14 / **1.03** / 1.08 | 1.13 / 0.99 / 1.04 | 1.27 / 1.17 / 1.18 |
| alien tree | 1.07 / **0.99** / 1.01 | 1.13 / **1.02** / 1.10 | 1.14 / 1.00 / 1.04 | 1.23 / 1.18 / 1.31 |
| bucket | 1.13 / **1.02** / 1.03 | 1.19 / **1.08** / 1.13 | 1.22 / 1.06 / 1.09 | 1.26 / 1.13 / 1.16 |
| Chibi | 1.01 / 0.96 / 0.98 | 0.99 / 0.98 / 1.00 | 1.05 / 0.99 / 1.00 | 1.07 / 1.05 / 1.08 |
| student C | 1.00 / 0.98 / 0.98 | 1.06 / 1.04 / 1.06 | 1.02 / 0.99 / 1.00 | 1.09 / 1.08 / 1.08 |

Against Exoside's result of the same shape, today then with `--aniso-sharp 0`:

| shape | sides at 40 to 80 degrees, engine over Exoside | the walk's start, engine over Exoside | rings beside a strong bend, Exoside / engine | thinner than 2 to 1, Exoside / engine | folded as extracted |
|---|---|---|---|---|---|
| first sculpt | 1.28, then **1.18** | 1.41, then 1.36 | 4.8 / 3.42, then 3.55 | 18.3 / 6.5, then 9.4 | 9, then 8 |
| alien tree | 1.21, then **1.13** | 1.44, then 1.35 | 4.4 / 2.99, then 3.19 | 17.6 / 4.6, then 7.0 | 17, then 14 |
| bucket | 0.92, then 0.84 | 0.84, then 0.83 | 2.7 / 2.67, then 2.63 | 7.3 / 6.1, then 6.3 | 9, then 7 |
| Chibi | 1.28, then 1.28 | 1.32, then 1.29 | 4.8 / 3.54, then 3.55 | 18.1 / 5.9, then 5.5 | 2, then 2 |
| student C | 1.10, then 1.10 | 1.13, then 1.14 | 4.3 / 3.72, then 3.56 | 24.9 / 9.5, then 9.0 | 12, then 3 |
| bracket (hard edges, read apart) | 1.49, then 1.32 | 1.05, then 0.91 | 4.5 / 4.09, then 4.24 | 28.5 / 30.8, then 32.6 | 5, then 11 |

Read plainly:

1. **The reading's loss is closed in the request.** With `--aniso-sharp 0` the engine asks, at bends of 40 to 80
   degrees, 0.96 to 1.02 of what the rule gives on the probe's bend on all five shapes (it was up to 1.13), and
   0.99 to 1.06 at the walk's starts (up to 1.22). The built engine does what the stand-in said.
2. **What arrives follows: about a tenth shorter sides at bends of 40 to 80 degrees on the three shapes that read
   low,** at equal count (first sculpt 1.14 to 1.03 of the rule, alien tree 1.13 to 1.02, bucket 1.19 to 1.08), and
   no change on the Chibi and student C, which read right before. Against Exoside the first sculpt goes from 1.28
   to 1.18 in side length and the alien tree from 1.21 to 1.13; the median of the five smooth shapes from 1.21 to
   1.13. (21.7's split of the first sculpt's 1.28 gave the reading 7 percent: 1.28 over 1.07 is 1.20.)
3. **The rings beside a strong bend do not move:** median of the six 3.48 today, 3.55 with the switch, Exoside
   4.44 (first sculpt +0.13, alien tree +0.20, student C -0.16, the others level). That follows from the design:
   the sharp reading is not carried, so it shortens the quads ON a narrow bend, not the rings beside it. Rings
   need a short side that is also carried, and that needs a reading that is sharp and calm at once, which the
   working mesh cannot give with one triangle across a bend (22.4).
4. **More thin quads where the bends are narrow** (first sculpt 6.5 to 9.4 percent, alien tree 4.6 to 7.0), none
   lost elsewhere; the quads on flat ground are 1 to 3 percent longer (9 on the alien tree, whose count had to be
   typed a fifth lower to hold: the count made answers the count typed in jumps).
5. **The rougher request breaks nothing measured:** quads folded as extracted are level or fewer on every smooth
   shape, 0 at the end everywhere.
6. **What is left at strong bends is delivery, not reading:** at the walk's starts the request is on the rule
   (0.99 to 1.06) and what arrives is 1.05 to 1.18 of it. At bends over 80 degrees the sides hardly move
   (thresholds 14.1, 17.7, 17.7, 21.6, 13.5 today; 13.1, 14.6, 19.1, 20.6, 13.7 with the switch).
7. **`--aniso-sharp 0.25` gets about half** (arrived at 40 to 80: 1.08, 1.10, 1.13 on the three shapes). The
   value to read is 0.
8. **Not for hard edges.** On the bracket the unsmoothed reading asks 0.79 of the rule at the walk's starts (its
   kept edges read as enormous bends) and folds more quads as extracted. On hold with the rest of 19.9.

**22.10 The ruler, one look, and where this leaves the reading** (08:49 to 08:52; `after.sh`,
`out/ruler_table.txt`, `look/`, `crops/`). The bench ruler on the four smooth shapes it has inputs for, today's
result then `--aniso-sharp 0` at the same count (Exoside's beside them):

| shape | detail lost | loops off form | corner error | size jump | thinner than 2 to 1 % |
|---|---|---|---|---|---|
| Chibi | 0.31, then 0.29 (Exoside 0.27) | 8.2, then 8.2 (7.0) | 2.5, then 2.8 (7.2) | 1.40, then 1.44 (1.48) | 5.8, then 5.3 (18.0) |
| bucket | 0.27, then 0.26 (0.31) | 11.0, then 10.8 (12.2) | 3.8, then 3.8 (9.6) | 1.39, then 1.43 (1.36) | 6.1, then 6.3 (7.2) |
| first sculpt | 0.40, then 0.40 (0.38) | 15.1, then 15.3 (12.9) | 4.7, then 5.2 (9.1) | 1.40, then 1.44 (1.57) | 6.3, then 9.3 (17.9) |
| alien tree | 0.37, then 0.37 (0.40) | 13.0, then 13.4 (11.7) | 4.5, then 4.6 (8.4) | 1.42, then 1.44 (1.55) | 4.6, then 6.9 (17.4) |

**By the whole-shape ruler the switch is level:** detail lost does not move, loops and corners are within their
noise (corner error a little up on two), neighbouring quads differ a little more in size (1.40 to 1.44, under
Exoside's on the sculpts). The gain of 22.9 is local to narrow bends and too small a share of the shape to move
a whole-shape number.

Looked at, one subject per picture, same camera and window, full size (`crops/firstsculpt_today_mid_lobe.png`,
`crops/firstsculpt_sharp0_mid_lobe.png`: the first sculpt's middle lobe, its neck above and the fold it curls
into below; labelled, so hold them if a blind sheet of this shape is wanted): the poles sit in the same places in
both. With the switch the neck above the lobe carries five to six close rings where today's has four, and the
rim that curls under the lobe has three close rows where today's has two; the quads on the flank below are a
little larger. On the lobe's own face the rows are a little less evenly spaced than today's. No row wobbles or
breaks in either. The alien tree's two pictures were rendered (`look/`) and not studied. So the picture agrees
with the numbers and shows no damage; whether it is the better picture is David's eye, not this section's.

**22.11 The verdict, and what follows** (a proposed order for David, nothing started).

- **The question is answered.** The narrow-bend reading is low because the smoothing's window (1.24 quads) is
  1.4 to 2.5 times wider than the bends; the window cannot be shrunk because the gradation carries scatter; and
  the working mesh, with one triangle across a narrow bend, cannot give a reading that is sharp and calm at once.
- **A small cure for half of it is built and opt-in:** `--aniso-sharp 0` puts the request on the rule and the
  quads on narrow bends arrive about a tenth shorter on three shapes of five at equal count, with nothing
  measured lost. It does NOT add rings beside a bend (the sharp reading is not carried). It is a candidate for
  the setting to read on smooth shapes; **the setting to read is unchanged until David says so** (pictures, his
  eye). Not for hard-edged parts.
- **What the rings still need, in order of what is measured:**
  1. **Delivery at strong bends:** with the request on the rule, what arrives at the walk's starts is still 5 to
     18 percent long (first sculpt and alien tree 18, student C 9, bucket 7, Chibi 6). That is 21.7's item 1
     (the rows lost after the first map on the alien tree, the first map's own on the first sculpt), now the
     largest measured loss at strong bends.
  2. **The rule itself** (21.7 item 3, David's call): against Exoside the first sculpt is still 1.18 and the
     alien tree 1.13 in side length at 40 to 80 degrees with reading and request right.
  3. **A short side that is carried** (what would turn this section's gain into rings): a reading that is sharp
     and calm at once. Two ways, neither designed: a working mesh that is finer where the shape bends (today it
     is about 61,000 triangles whatever is typed; the bench sculpts themselves have 150,000, only 1.6 times
     finer along an edge, so reading the sculpt instead would not be enough alone), or a gradation that carries
     a short side only when its neighbours confirm it. Its own design section.
- **Two smaller things found on the way, recorded, not built:**
  - **`--size-smooth` is a reach in working triangles, not in quads** (22.2): 0.92 quads wide at 2,200 typed,
    1.26 at 4,650, more at higher counts. A count-independent reach (stated in quads) would be a small change
    with its own check; it moves every result that uses the sizing, so it is David's call.
  - **The count made answers the count typed in jumps** (alien tree: 3,910 typed makes 7,313, 3,600 makes 7,207,
    3,370 makes 6,776; student C: 2,290 typed makes fewer than 2,200). "Equal count" within 1.5 percent took up
    to four tries per shape; a comparison that lands 3 percent apart is inside this noise.

**22.12 Not measured, and what to hold.** One matched pair of pictures on one shape was studied; no blind sheet.
The switch was not run on student B, the Goblin Armor, the coin or the corpus (the corpus's 55 whole of 60 is
without it), and nothing went through the add-on. Only T of 0 and 0.25 were run at equal count. The equal-count
runs landed within 1.7 percent of today's counts at T 0 (student C at 0.25 is 3.1 under). The walk's starts are
a different set of quads in each result (45 to 66 on the bucket), so its columns carry more noise than the 40 to
80 columns. The stand-in's "at equal count" numbers of 22.5 and 22.6 are the REQUEST; only 22.9 is what arrived.
The dumps of the bench runs were written to one scratch path in turn and are not kept: `bench.sh <scratch>`
makes every number again (it needs this morning's dumps under `<scratch>/dump`).

---

## 23. What sets Exoside's strength at a bend: a controlled experiment on made-to-order shapes (2026-11-26, from 08:59, iMac, Fable 5.2 alone; engine cae237d; measuring only, no engine code, no number turned)

Item 7 of the 11-25 11:12 NEXT list, David's question ("what is required to understand" the spread). Work folder
`ab_harness/work/exoside_rule_2026-11-26/` (a `README.md` there makes every number again). 23.1 to 23.6 were
written before any run.

**23.1 The questions.** On the bench Exoside's strength at bends of 40 to 80 degrees, read as the threshold of
the engine's own rule (side squared times bend, both in nominal quads), runs from 5.3 (film head) to 19.7
(bucket). (a) What sets it on a given shape? (b) What is the law's shape: how does the side at a bend fall as
the bend grows, and where does it stop? (c) What would the engine's rule have to be to land on Exoside on the
made-to-order shapes AND on the bench? (c) is a proposal in words and numbers, not a change.

**23.2 The words used here.** The nominal quad is the even quad at the typed count (the square root of the
shape's area over the count typed). A side is in nominal quads, a bend in degrees per nominal quad. **Strength**
= side squared times bend at a one-way bend (the probe's "threshold": smaller = shorter sides = stronger). A bend
that turns the surface through an angle A at a bend of B degrees per quad is A / B quads wide: a 90 degree rim at
33 degrees per quad is 2.7 quads wide, at 90 it is one quad wide. So "how wide the bend is against the quad" and
"how far the surface turns in all" are one knob once the bend is fixed.

**23.3 The baseline, and what is already on disk.** The rounded coin of 12.5 (radius 1, height 0.5, both rims
rounded at radius 0.07, 256 steps around, 16 across each rounding; 62,000 triangles), 5,000 typed, Adaptive Size
50, adaptive count on, symmetry off, hard edges auto, as every bench run. On it the truth is known without a
probe: 33 degrees per quad across the rim, under 2 along it, flat ground on both sides. Exoside's result of
11-24 is on disk: 3,691 quads (FEWER than typed), 3.9 rows across the rounding, side across 0.70, **strength 16**,
the quads on the flat faces 1.13 nominal quads, the rim's quads 2.4 long around. So the coin already sits at the
weak end of the spread, with the bucket. One Exoside run of it takes about a second.

**23.4 The families. In each, ONE thing changes from the baseline** (everything else as 23.3):

| family | the one thing that changes | values | new runs | the candidate it tests |
|---|---|---|---|---|
| N, noise | nothing that should matter | the baseline again; the coin turned 23 degrees in space; 250 steps around instead of 256 | 3 | how far two readings of "the same" shape differ: the floor for every other family |
| A | Exoside's Adaptive Size | 0, 25, 75, 100 | 4 | what its own knob does to the strength and to the law |
| B | the rim's rounding radius (the bend itself, in fine steps) | 0.20, 0.14, 0.10, 0.05, 0.035, 0.025, 0.0175, 0.0125 (bends 12 to 185 degrees per quad, rims 7.8 to 0.5 quads wide) | 8 | question (b): the law and where it stops |
| C | the count typed, on the baseline shape | 1,250, 2,500, 10,000, 20,000 (the same rim reads 66, 47, 23, 16.5 degrees per quad) | 4 | is the rule stated in nominal quads (C agrees with B at equal bend) or tied to the shape itself (a rule relative to the shape's own bends: the rim's side in nominal quads would not move with the count) |
| E | a second feature far away, at the centre of the top face (a round boss, radius 0.25, height 0.15, 17 quads from the rim) | its roundings as mild as the rim's (0.07); eight times sharper (0.0175: 132 degrees per quad) | 2 | a rule relative to the sharpest bend on the shape: the sharp boss would loosen the rim, the mild boss would not |
| G1 | the wall between the two rims (how far apart two bends are; at 0 the two 90 degree rims are one half-round of 180) | 0.18, 0.08, 0.04, 0 (baseline 0.36 = 8.9 quads) | 4 | neighbouring bends, and the turn in all |
| G2 | no flat ground at all: a ring of tube (torus, large radius 1), every point bent the same one way, turn in all 360 | tube radius for 16, 33 and 66 degrees per quad | 3 | an absolute rule (sides shrink though nothing is flat; the count rises) against a relative one (even quads, count as typed); and the turn in all |
| D | how dense the input mesh is | a quarter, half and twice the steps each way (1/16, 1/4 and 4 times the triangles); the baseline's triangles made irregular (twice the steps, then collapsed back to 62,000) | 4 | the reading comes from the input mesh's own triangles |
| F | size and bounding box | the coin 10 times larger; 10 times smaller; the coin with a small ball (radius 0.07) 8 units away | 3 | absolute sizes, or sizes relative to the bounding box |

34 runs in all (the task's limit is about 40; the rest is held back for a second look at whichever family moves).
One run at a time, in the foreground. **Order, most telling first:** N, A, B, C, E, G1, G2, D, F. If Exoside
refuses to run or asks for a licence: stop and say so.

**23.5 What is read from each run** (the existing runner `run_exoside.py` in Blender 5.2 LTS, then the existing
probe `size_rule.py` with the typed count as the asked count, then one reader, `tools/x_read.py`, numpy only):

- the quads made over typed; the side of the quads on flat ground;
- **on the bend, by where a quad's centre lies on the known shape:** the side across the bend (median over the
  quads on the rounding), the side along it, the rows across the rounding, the true bend there (known from the
  radius), and the strength = side across squared times the true bend;
- the same from the probe's own record (the bend the probe reads at those quads, and the strength with it), so
  the made-to-order shapes and the bench are on one ruler; the probe's window is half a nominal quad, so on a rim
  narrower than that it must read low, and both numbers are given;
- the side across, ring by ring, walking away from the bend onto the flat face and onto the wall (the rings
  beside a bend).

**23.6 What each outcome would mean, written before the runs.** A family "moves the strength" only when the
change is more than twice the spread of family N (and at least a tenth in side length).

- **A clean law in nominal quads:** B and C agree at equal bend, and D, E and F do not move the strength. Then
  the per-shape spread on the bench is not a per-shape setting at all: it comes from what kind of bends a shape
  has (how wide, how near each other: G1, G2, and the far end of B). The law read off B, C and G is then tried
  on the nine bench records (23.7).
- **A rule relative to the shape's own bends:** C's rim side does not move with the count, or the sharp boss of E
  loosens the rim by more than the floor while the mild boss does not, or the torus of G2 comes out as even quads
  at the typed count. Then the engine cannot copy the rule from a local reading, and what statistic of the shape
  it is relative to is the second round's question.
- **The input mesh:** D moves the strength. Then part of the bench's spread is how each sculpt happens to be
  meshed, and C is read again with D's correction (C changes the triangles per quad sixteen-fold).
- **Size or bounding box:** F moves it. A unit or a tolerance inside Exoside; the bench sculpts' sizes are then
  the first thing to tabulate.
- **Where the law stops:** in B the rows across the rounding stop growing below some width (the strength, read
  with the true bend, rises steeply with the bend). That is "how wide the bend is against the quad".
- **The law's power:** in B and C, the slope of side against bend on a log-log plot where the rim is at least two
  quads wide: one half is the engine's square root, one is "a fixed number of degrees per quad".
- **Nothing clean:** families disagree with no pattern, or the sides follow the layout (where the poles fall, a
  whole number of rows) more than any knob. Then that is the result: the sizes fall out of Exoside's own solve,
  and the engine sets its strength from David's blind picks.

**23.7 The check against the bench, also fixed before the runs.** Whatever rule comes out is applied to the nine
smooth bench records in `ab_harness/work/size_rule/` (and to whatever second reading the rule needs, taken on
the same quads of Exoside's own results with the probe's own machinery, in a tool of the work folder). **Pass:**
the rule's predicted strength at bends of 40 to 80 degrees is within a fifth of the measured one (a tenth in
side length) on at least seven of the nine, the film head (5.3) and the bucket (19.7) among them, and it puts
the nine in nearly the right order (rank agreement 0.8 or better). Anything less is reported as "explains part"
with the misses named, not as the rule.

**23.8 Not in this section.** No engine code, no commit, no default, `--aniso-b0` not turned. No other item of
the NEXT list. Exoside's activation and settings files are not touched (the runner writes only the job file in
the bridge's own exchange folder, as on every bench run).

**23.9 The second round, designed at 09:17 after the first 29 runs were read and before its own runs** (the first
round's tables are in 23.10 on). The first round says: the strength knob is Exoside's own Adaptive Size; the rule
is stated in nominal quads and does not look at the rest of the shape (B and C agree, the far boss changes
nothing, the tube's count triples); and the law is not a square root: on every wide bend one quad turns about 22
degrees, whatever the bend, and on a rim narrower than about two quads the side stops following and settles near
a fifth of a nominal quad. A coin with one very sharp narrow rim reads, by the bench's own ruler, as a "strong"
shape at 40 to 80 degrees (3.7), a coin with a mild rim as a "weak" one (15 to 20): the same law. So the second
round asks what the first left open, eleven runs, 40 in all:

| family | the one thing that changes | values | runs | what it settles |
|---|---|---|---|---|
| D, F | as designed in 23.4 | | 7 | whether the floor of a fifth of a quad, or anything else, belongs to the input mesh, the size or the bounding box |
| T | how far the surface turns at the bend, at ONE bend strength (a new shape: two cones base to base, flat top and bottom; the shoulders turn 45 or 30 degrees, the waist 90 or 120, all rounded at the same radius) | shoulders of 45 and of 30 degrees at the baseline's radius (35 degrees per quad: 1.3 and 0.9 quads wide); shoulders of 45 at half the radius | 3 | is the narrow-bend floor about the bend's WIDTH in quads (then a 30 degree shoulder is weaker than a 90 degree rim of the same radius) or a plain smallest quad (then they are alike) |
| A2 | Adaptive Size 100 on the sharp rim (radius 0.0175) | | 1 | does the floor scale with the knob as the rest does |

**The check against the bench, sharpened (23.7 stands):** the first round shows the probe's half-quad window reads
a narrow bend low (137 for a true 198), and that quads BESIDE a sharp bend are small too (carried). So the rule
is tried on the bench in two steps: the local law on a finer reading of the same quads (the probe's own code with
a window a fifth of a quad wide, checked first on the made-to-order shapes where the truth is known), then the
carrying along the result's own rows, with the growth per ring read off the made-to-order shapes.

**23.10 The runs (09:08 to 09:20).** 40 Exoside calls, one at a time, about a second each (`families.sh`,
`runs.log`): 38 results and 2 that Exoside itself refused with "Remeshing Failed" (the coin at four times the
triangles, 250,000; the two-cone shape with 30 degree shoulders). No licence message at any point. The 11-24 coin
run again gives the 11-24 result file byte for byte (Exoside is deterministic on one input file). The limit of
about 40 is reached: no further Exoside run was made. Every table below is in `out/tables_families.txt`
(`tables.sh` makes them again from the records, without Exoside).

**23.11 Family by family** (side = the quad's side ACROSS the bend in nominal quads; bend = the true bend from the
radius, degrees per nominal quad; strength = side squared times bend; the baseline is row one of N).

| family | what changed | side across the rim | strength | read |
|---|---|---|---|---|
| N | the 11-24 coin / rebuilt / turned 23 degrees / 250 steps around | 0.682 / 0.675 / 0.678 / 0.675 | 16.2 / 15.8 / 16.0 / 15.9 | **the floor: 1 percent in side.** (The count made runs from 3,382 to 4,174 and the side ALONG the rim from 2.0 to 2.55: that part is layout and does follow the input file.) |
| A | Adaptive Size 0 / 25 / 50 / 75 / 100 | 0.988 / 0.988 / 0.675 / 0.447 / 0.336 | 34 / 34 / 15.8 / 6.9 / 3.9 | **the side goes as 1 over Adaptive Size** (0.675 x 50/75 = 0.450, x 50/100 = 0.338); 0 and 25 give one and the same file: no quad shrinks |
| B | rounding radius 0.20 / 0.14 / 0.10 / 0.07 / 0.05 / 0.035 / 0.025 / 0.0175 / 0.0125 (bend 11.7 / 17.0 / 24.1 / 34.8 / 49.0 / 70.3 / 98.8 / 141 / 198) | 1.000 / 1.004 / 0.926 / 0.675 / 0.512 / 0.407 / 0.311 / 0.242 / 0.230 | 11.7 / 17.2 / 20.7 / 15.8 / 12.9 / 11.7 / 9.6 / 8.3 / 10.5 | nothing shrinks under about 22 degrees per quad; above it the side falls much faster than a square root; rows across the 90 degree rim 4.0, 3.8, 3.5, 3.1, 2.9, 2.6, 1.9 |
| C | typed 20,000 / 10,000 / 5,000 / 2,500 / 1,250 (bend 17.4 / 24.6 / 34.8 / 49.2 / 69.6) | 1.001 / 0.930 / 0.675 / 0.523 / 0.363 | 17.4 / 21.3 / 15.8 / 13.5 / 9.2 | **agrees with B at equal bend** (0.930 against 0.926, 0.523 against 0.512, 0.363 against 0.407): the rule is stated in nominal quads |
| E | a mild boss / a boss eight times sharper, 17 quads away | 0.667 / 0.661 (baseline 0.675) | 15.6 / 15.4 | **the rim does not loosen.** The sharp boss's own roundings (141 degrees per quad): 0.240 convex, 0.231 concave, as B's rim of that radius (0.242): a bend gets the same quads wherever it sits, hollow or raised |
| G1 | wall between the rims 0.36 / 0.18 / 0.08 / 0.04 / none (bend 34.8 / 32.6 / 31.2 / 30.7 / 30.1, the area shrinks) | 0.675 / 0.727 / 0.760 / 0.773 / 0.770 | 15.8 / 17.2 / 18.0 / 18.3 / 17.9 | one quad turns 23.7, 23.7, 23.7 and 23.2 degrees, as on the baseline (23.5): **two bends do not feel each other**, and a half-round of 180 degrees is two 90 degree rims |
| G2 | a ring of tube at 16.5 / 33.1 / 66.1 degrees per quad | 0.981 / 0.675 / 0.317 (22, 16.1 and 17.2 quads round the tube) | 15.9 / 15.1 / 6.7 | **the count made is 1.01 / 1.47 / 3.13 times the typed one:** an absolute rule, not a relative one. A tube gets 16 to 17 quads round it however thin it is |
| D | 1/16 / 1/4 / 1 / irregular triangles | 0.694 / 0.678 / 0.675 / 0.676 | 16.7 / 16.0 / 15.8 / 15.9 | not the input mesh (four times denser: Exoside failed) |
| F | 10 times larger / 10 times smaller / a ball 8 units away | 0.696 / 0.682 / 0.676 | 16.9 / 16.2 / 15.9 | not size, not the bounding box |
| T | 45 degree shoulders at 33.7 and at 66.9 degrees per quad (1.34 and 0.67 quads wide); the same shapes' 90 degree waists | shoulders 0.866 / 0.585; waists 0.711 / 0.434 | 25.3 / 22.9; 17.0 / 12.6 | **a narrower bend of the same sharpness gets longer quads:** 1.5 and 1.2 rows across a 45 degree shoulder |
| A2 | Adaptive Size 100 on the sharp rim (141) | 0.111 (0.242 at 50) | 1.8 | the narrow-bend limit scales with the knob too |

By 23.6: E, D and F do not move the side (all within 3 percent); C agrees with B within 2 percent at two bends
and 11 at the third (1,250 typed); the tube's count triples. **So it is the first outcome, "a clean law in
nominal quads", and none of the candidates for a per-shape setting exists.**

**23.12 The law** (`tools/x_walk.py`, `tools/x_law.py calib`, `out/law_calib_window.txt`, the picture
`out/EXOSIDE_RULE_SIDE_AGAINST_BEND.png`). On every bend wider than about two and a half quads one quad turns the
same number of degrees: side times true bend is 22.4, 23.5, 23.2 (rims), 22.3, 21.0 (tubes), 23.9 (waist). So
**side = T / bend with T about 21.5 to 23.5 degrees, a slope of one where the engine's rule has one half, and
nothing shrinks while the bend is under T.** On narrower bends the quad turns more: 25.1 at 1.8 quads wide, 28.7
at 1.3, 30.7 at 0.9, 34.2 at 0.64, 45.7 at 0.45 (90 degree rims); 29.2 at 1.3 and 39.1 at 0.67 (45 degree
shoulders). It follows the bend's WIDTH in quads, not the angle it turns in all.

That is what a reading through a window gives. `x_walk.py` walks on the input shape from every quad of a result
along its two directions and keeps the turn over every tenth of a quad, so any window can be tried afterwards
(checked first: with the probe's own half-quad box it gives the probe's own numbers back within 6 percent on all
but one tube). Side times the bend READ, over the 20 made-to-order bends that shrink at Adaptive 50, should be one
number:

| the window | median | largest over smallest |
|---|---|---|
| the probe's own (a box half a quad wide) | 23.4 | 2.57 |
| soft, weights falling by e every 0.2 quads | 22.6 | 1.50 |
| **soft, 0.3 quads** (it reaches as far as a box 1.5 quads wide) | **21.4** | **1.35** |
| soft, 0.4 | 20.4 | 1.33 |
| soft, 0.5 | 19.3 | 1.48 |
| a box 1.0 / 1.5 / 2.0 quads wide | 21.5 / 20.1 / 18.5 | 1.37 / 1.84 / 2.13 |

With the soft window of 0.3, 18 of the 20 bends give 19.2 to 22.5 and the two bends of the sharper two-cone shape
give 24.7 and 25.9. **So Exoside's rule, as far as made-to-order shapes can show it, is three numbers:**

1. **read the bend along each of the quad's two directions through a soft window about a quad and a half wide**
   (weights exp(-distance / 0.3 nominal quads)). The engine's own reading at `--size-smooth 1.5` is the same kind
   of window, 1.24 quads wide (22.2). So Exoside, too, reads a narrow bend low, and gives a rim half a quad wide
   two rows where a wide one gets four;
2. **side = min(1, 21.5 / bend) x (50 / Adaptive Size):** one quad turns 21.5 degrees at Adaptive 50 (16 to 17
   quads round a full circle), 14.3 at 75, 10.75 at 100 (measured 14.3, 10.8), 43 at 25;
3. **a short side is carried:** beside the rim the side grows by about 0.15 to 0.22 nominal quads per nominal
   quad of distance (beside the rim of 198 degrees: 0.23 on it, then 0.27, 0.49, 0.72 at half, one and a half,
   two and a half quads away; slower close in, faster further out).

The stand-in built from those three (`x_law.py made`, `out/law_on_made.txt`; carrying 0.2) gives Exoside's side on
the bend within 5 percent on 12 of 13 made-to-order shapes (the 45 degree shoulder at 67 degrees per quad: 0.487
against 0.585) and the sides beside the rim within 0.1 over the first two quads (up to 0.16 further out).

**The answer to (b):** not a square root. A fixed turn per quad, 21.5 degrees at the setting every bench run
used, starting only at 21.5 degrees per quad. Where it stops: at bends narrower than about two quads, where the
window lets the quad turn more (three rows across a 90 degree rim one quad wide, two across one half a quad
wide). The shortest side on any made-to-order shape at Adaptive 50 is 0.23.

Against the engine's rule, `sqrt(10 / bend)`: the two cross at 46 degrees per quad. Below it the engine shrinks
quads Exoside leaves alone (at 22 degrees per quad the engine's side is 0.67, Exoside's 1.0; the known five rows
on the coin's rim against Exoside's four). Above it the engine's side is longer and the gap grows with the bend
(60: 0.41 against 0.36; 80: 0.35 against 0.27; 120: 0.29 against 0.18), which is 20.6's point 4, "the gap grows
with the bend, which a threshold cannot do".

**23.13 The answer to (a): nothing sets Exoside's strength per shape. The "strength" was the wrong ruler for a
law of this shape.** The threshold of section 20 is side squared times bend. Under a square-root law that is one
number per tool. Under Exoside's law it is 21.5 squared over the bend: 11.6 at 40 degrees per quad, 5.8 at 80. It
falls as the bend rises, so a shape reads "strong" when its bends are sharp and "weak" when they are mild. Two
things push the same way: the probe's half-quad window reads a narrow sharp bend low (137 for a true 198), and
the small quads carried beside a sharp bend sit where the probe reads 40 to 80. The same coins, ONE law, read by
the bench's own ruler (`tools/x_ruler.py`):

| the coin's rim (true degrees per quad) | 24 | 35 | 49 | 70 | 99 | 141 | 198 | 35 plus the sharp boss |
|---|---|---|---|---|---|---|---|---|
| threshold at 20 to 40 | 20.0 | 15.0 | 12.0 | 5.6 | 3.7 | 2.5 | 1.9 | 15.1 |
| threshold at 40 to 80 | | | 12.4 | 10.8 | 6.7 | 4.5 | 3.7 | 6.1 |
| rings in the first 2 quads beside a strong bend | | | | 3.7 | 4.6 | 5.5 | 6.2 | 6.0 |

**The bench's whole spread, 5.3 to 19.7, is inside what ONE law gives on made-to-order shapes:** 3.7 to 12.4 in
this table, and 22 on the 45 degree shoulder of 23.11 (a narrow bend that turns little; the probe reads it at
64). A shape reads weak, like the bucket, when its bends are mild or turn little; strong, like the Chibi and the
film head, when they are sharp. Adding one sharp boss to the baseline coin takes its reading at 40 to 80 to 6.1,
a "Chibi", while its rim has not moved.

**23.14 The check against the bench, by 23.7** (`walk.sh bench`, `x_law.py bench`, `out/law_on_bench.txt`). The
stand-in with the three numbers of 23.12, set on the made-to-order shapes only, applied to Exoside's own quads on
each bench shape: the predicted strength at 40 to 80 beside the measured one.

| shape | measured | the stand-in | off | without the carrying |
|---|---|---|---|---|
| film head | 5.3 | 7.0 | 1.32 | 10.4 |
| Chibi | 6.4 | 7.5 | 1.18 | 8.4 |
| student A | 8.6 | 9.0 | 1.05 | 15.2 |
| Suzanne | 8.9 | 9.5 | 1.07 | 10.7 |
| first sculpt | 9.3 | 12.0 | 1.29 | 13.4 |
| alien tree | 10.2 | 10.8 | 1.06 | 12.1 |
| student C | 10.2 | 9.2 | 0.90 | 9.5 |
| hand | 12.3 | 11.6 | 0.94 | 11.6 |
| bucket | 19.7 | 16.2 | 0.82 | 16.2 |

**Within a fifth on 7 of 9, rank agreement 0.83, the stand-in's spread 7.0 to 16.2 against 5.3 to 19.7. The pass
of 23.7 is NOT met:** it needed the film head among the seven, and the film head (1.32) and the first sculpt
(1.29) are the two misses. So, by the words fixed beforehand: **it explains most, it is not yet "the rule".**
What it gets right: the order of the shapes, both ends of the spread, the sides overall (the stand-in's side over
Exoside's, median of all sides, 0.93 to 1.01 on the nine), and student A's small "flat" quads (0.65 measured,
0.64: on that shape everything is within reach of a bend). Where it is off, the stand-in's side over Exoside's
on the same quads, median of the nine: flat ground 0.97, bends of 10 to 20 degrees 1.04, **20 to 40: 1.11**, 40
to 80: 1.00, **80 to 200: 0.88**. On sculpts Exoside's quads at mild bends are a tenth shorter than its
made-to-order law says, and at the sharpest bends a tenth longer.

Three variants, run once each to see how far the result leans on the numbers (NOT the calibrated stand-in, and
not a re-fit: `out/law_on_bench_variants.txt`): a slower carrying of 0.12 gives 8 of 9 within a fifth, rank 0.93,
spread 5.6 to 15.7, the bucket the one miss (the bench wants a longer reach than the flat ground beside a coin's
rim shows); the shorter of the engine's square root and Exoside's law gives 6 of 9; a wider window (0.5) gives 3
of 9, so the window's width is not free.

**23.15 The answer to (c): what the engine's rule would have to be. A proposal, nothing built, no number
turned.** In plain words: **across a bend, a quad may turn 21.5 degrees at most.** Two forms, both tried on the
engine's own request at EQUAL count with this morning's stand-in of the engine's reading and gradation
(`engine_rule.sh`, `tools/x_engine_rule.py`, `out/engine_rule_at_equal_count.txt`; section 22's `rd_lib.py` on the
dumps of the setting to read; no engine run). The engine's reading (`--size-smooth 1.5`) and its gradation
(`--aniso-grade 1.5`) stay as they are; only the rule changes. The side the engine ASKS for over the side of
Exoside's own quads at the same bend, by the probe, at bends of 10 to 20 / 20 to 40 / 40 to 80 / 80 to 200 / at
the walk's starts:

| shape | today, `sqrt(10 / bend)` | Exoside's law alone, `21.5 / bend` | **the shorter of the two** | only turning the number, `sqrt(7 / bend)` |
|---|---|---|---|---|
| Chibi | 0.95 / 0.99 / 1.23 / 1.35 / 1.25 | 1.18 / 1.26 / 1.06 / 1.02 / 1.01 | **1.00 / 1.04 / 1.08 / 1.05 / 1.03** | 0.85 / 0.88 / 1.10 / 1.21 / 1.12 |
| first sculpt | 0.97 / 0.97 / 1.10 / 1.21 / 1.22 | 1.28 / 1.17 / 1.04 / 0.85 / 0.89 | **1.06 / 1.05 / 1.09 / 0.89 / 0.93** | 0.93 / 0.94 / 1.06 / 1.17 / 1.18 |
| alien tree | 0.90 / 0.90 / 1.09 / 1.28 / 1.20 | 1.11 / 1.08 / 0.98 / 1.02 / 1.02 | **0.95 / 0.95 / 1.04 / 1.08 / 1.09** | 0.87 / 0.87 / 1.06 / 1.24 / 1.16 |
| student C | 0.91 / 0.94 / 0.99 / 1.03 / 1.02 | 1.22 / 1.28 / 1.09 / 0.88 / 0.97 | **1.08 / 1.15 / 1.11 / 0.90 / 0.99** | 0.88 / 0.91 / 0.96 / 0.99 / 0.98 |
| bucket | 0.90 / 0.85 / 0.88 / 0.88 / 0.84 | 1.03 / 1.05 / 0.82 / 0.68 / 0.70 | **0.91 / 0.86 / 0.86 / 0.71 / 0.73** | 0.82 / 0.78 / 0.80 / 0.80 / 0.77 |

- **Exoside's law alone** puts the request on Exoside at strong bends on the Chibi and the alien tree (1.25 and
  1.20 at the walk's starts become 1.01 and 1.02) but leaves the mild bends 10 to 28 percent longer than
  Exoside's on sculpts (that is 23.14's tenth at mild bends, seen from the engine's side).
- **The shorter of the two** (today's square root kept, Exoside's turn limit added on top; they cross at 46
  degrees per quad, so only the sharper bends change) is the form that lands on the bench: **on the Chibi every
  class within 8 percent of Exoside's quads, where today the strong bends are 23 to 35 percent long.** On the
  first sculpt the sharpest bends go from 21 percent long to 11 percent SHORT, on the alien tree from 28 long to
  8 long; student C within 15. The bucket moves further from Exoside (the engine is already shorter there, 0.84
  to 0.73): Exoside is weaker on the bucket than even its own law says (23.14).
- **Turning the number alone** (7 in place of 10) is shown to close the question of 20.10 again: it makes the
  mild bends 6 to 15 percent too dense on the three sculpts and leaves their sharp ones 12 to 24 percent long.
- **What the change would cost and bring, as a REQUEST at equal count** (the shorter of the two): the count asked
  at one typed count rises 13 percent on the Chibi and 23 on the first sculpt (so the typed counts for equal
  counts come down); thin quads asked go from 3.5 to 5.6 percent of the Chibi's area and 2.9 to 5.8 of the first
  sculpt's; the quads on flat ground grow 6 and 11 percent to pay for it. With T at 25 in place of 21.5 the first
  sculpt lands level (0.97, 1.02) and the Chibi stays 16 to 18 percent long: **T is the engine's new strength
  number, and somewhere from 21.5 to 25 is where David's blind picks would set it.**
- **Not known without a build: what arrives.** Today the strongest bends arrive 5 to 18 percent longer than asked
  (22.9), and a sharper request has arrived less than in full before (20.8). So the table is the ceiling of the
  change, not its result.

As a switch it would be one line of the rule and one option, absent by default, e.g. `--aniso-turn T` ("a side
is also held to T over the bend"), default output byte-identical. It is item 2 of the 08:53 NEXT list ("the rule
itself"), which waits for David's word.

**One thing this says about section 22.** Exoside reads through a window of about the engine's own width and
accepts fewer rows on narrow bends. `--aniso-sharp 0` reads sharper than Exoside does. With a turn limit in the
rule the sharp reading may ask for more than Exoside ever lays on a narrow bend: to be read together, not
assumed to add up.

**23.16 Not measured, and what to hold.**
- **No engine code and no engine run:** 23.15 is the request on the stand-in, each variant brought to today's
  count by scaling every side (section 22's method), not a finished result. Nothing was judged by eye on a
  sculpt; the two pictures are of made-to-order shapes.
- **The pass of 23.7 is not met** (film head, first sculpt). The law is exact on made-to-order shapes and
  explains most of the bench, not all: a tenth at mild bends and a tenth at the sharpest ones on sculpts are not
  explained. Candidates not tried: bends that curve both ways (every made-to-order bend here is one-way), and a
  carrying that is not a straight line (the bench wants 0.12, the coins 0.15 to 0.22).
- Two shapes could not be read (Exoside failed): four times the input triangles, and 30 degree shoulders. So
  "not the input mesh" holds from 1/16 to 1 times the baseline's triangles and for irregular ones, and the
  narrow-turn family is two shoulders of 45 degrees.
- Adaptive Size was read on one rim at five values and one sharp rim at two. Every bench run used 50.
- Hard edges were left out on purpose (no made-to-order fold over 22.5 degrees; the bracket is in no verdict).
- The count Exoside makes and the side along a bend follow the layout, not this rule (family N: the same coin
  gives 3,382 to 4,174 quads): the law is about the side across a bend only.
- The stand-in's window was set on bends of 24 to 198 degrees per quad at 5,000 typed (and one shape at four
  other counts); the tube at 33 reads 17 percent low on the walk's own check and was kept in.

**23.17 What follows: a proposed order for David, nothing started.**
1. **His word on the rule** (item 2 of the 08:53 list is now answerable): build the turn limit as an opt-in
   switch, the shorter of today's rule and T over the bend, T 21.5. A design section first (where in `run_base`,
   what must stay byte-identical, the six bench shapes at equal counts with T of 21.5 and 25, with and without
   `--aniso-sharp 0`), one short work order for Opus, then pictures for a blind sheet that includes the Chibi.
2. Then delivery at strong bends (item 1 of the 08:53 list) with the new request in: it decides how much of
   23.15's table arrives.
3. Smaller, recorded: the carrying's shape (Exoside's grows by a fixed step per distance, about 0.2, the
   engine's by a factor of 1.5 per quad; near a very sharp bend Exoside's short sides reach further); and the
   mild bends, where the engine's square root already sits on Exoside's sculpt results and Exoside's own law
   does not.

---

## 24. The turn limit: one opt-in switch, the bench at equal counts, a blind sheet (2026-11-26, from 09:35, iMac; Fable 5.2 designs, checks and judges, Opus 5.5 builds from `QUADRE_ENGINE_TURN_WORK_ORDER_2026-11-26.md`; engine cae237d)

Item 1 of 23.17. A seventh side session, one job in three parts: build the turn limit as a switch that is off
unless typed, measure it on the bench at equal counts with Exoside, and make a blind picture sheet for David.
Work folder `ab_harness/work/turn_2026-11-26/` (a `README.md` there makes every number again). 24.1 to 24.6 were
written before the build and before any engine run; 24.3 is the check on the stand-in.

**24.1 The switch, in one sentence.** `--aniso-turn T` (T in degrees, absent = off): with `--aniso` on, the side
of a quad across a bend is the SHORTER of today's square-root side and T over the bend, so one quad never turns
more than T degrees.

    today:            l = min(1, sqrt(b0 / bend))                 b0 = --aniso-b0, 10
    with the switch:  l = min(1, sqrt(b0 / bend), T / bend)

`bend` is what the rule reads today: degrees over one quad edge of the pass, along one of the field's two
directions, from the calm reading (`bend_tensor_field` at `--size-smooth`, read with `bend_along`). `l` is in
quads of the pass. **The side times the bend is the angle one quad turns, and that has no unit:** so T means the
same thing at every typed count, on every shape, and in the probe's unit as in the pass's (the 0.95 pre-scale of
21.3 does not touch it). The two rules meet where the bend is T squared over b0: 46 degrees per quad at T 21.5, 62
at T 25. Below that nothing changes. Above it a bend twice as sharp gets a side half as long (today: 0.7 times).

**24.2 Where it goes: into the first rule only, before the gradation.** `run_base`'s aniso branch has three
stages: (1) the rule on the calm reading gives every triangle its two sides; (2) the gradation (`--aniso-grade`)
carries short sides outward; (3) with `--aniso-sharp`, each triangle's own two sides are also held to the rule on
a second, sharper reading, which is not carried. The limit enters stage 1: one line after today's `l`. Stage 3
keeps the square root alone (24.4 says why, from a measurement).

**24.3 Checked on the stand-in before any build** (`standin.sh`, `tools/t_rule.py`,
`out/standin_request_at_equal_count.txt`; section 22's numpy stand-in on this morning's dumps of the setting to
read; no engine run). The tool first asserts that its own "today" equals the dumped sides (within 0.0000001), then
gives 23.15's table back to the last digit for the limit alone (Chibi x1.132 and 0.98 / 1.00 / 1.04 / 1.08 / 1.05
/ 1.03; first sculpt x1.227 and 0.89 at the sharpest). The side the engine ASKS for over Exoside's quads at the
same bend (by the probe), at equal count, at bends of 20 to 40 / 40 to 80 / 80 to 200 / at the walk's starts:

| the request | Chibi | first sculpt | alien tree | student C | bucket |
|---|---|---|---|---|---|
| today | 0.99 / 1.23 / 1.35 / 1.25 | 0.97 / 1.10 / 1.21 / 1.22 | 0.90 / 1.09 / 1.28 / 1.20 | 0.94 / 0.99 / 1.03 / 1.02 | 0.85 / 0.88 / 0.88 / 0.84 |
| limit 21.5 | 1.04 / 1.08 / 1.05 / 1.03 | 1.05 / 1.09 / 0.89 / 0.93 | 0.95 / 1.04 / 1.08 / 1.09 | 1.15 / 1.11 / 0.90 / 0.99 | 0.86 / 0.86 / 0.71 / 0.73 |
| limit 25 | 1.01 / 1.22 / 1.18 / 1.16 | 1.01 / 1.13 / 0.97 / 1.02 | 0.92 / 1.11 / 1.21 / 1.22 | 1.06 / 1.12 / 0.94 / 1.04 | 0.86 / 0.88 / 0.82 / 0.84 |
| today with `--aniso-sharp 0` | 0.98 / 1.19 / 1.27 / 1.21 | 0.96 / 1.04 / 1.09 / 1.13 | 0.89 / 1.05 / 1.14 / 1.10 | 0.95 / 0.99 / 0.98 / 1.01 | 0.82 / 0.76 / 0.74 / 0.73 |
| limit 21.5 with `--aniso-sharp 0`, the sharp reading keeping the square root (the design) | 1.03 / 1.08 / 1.06 / 1.04 | 1.02 / 1.04 / 0.90 / 0.95 | 0.93 / 1.05 / 1.08 / 1.08 | 1.14 / 1.12 / 0.90 / 0.99 | 0.83 / 0.73 / 0.69 / 0.68 |
| the same with the limit ALSO on the sharp reading (tried, not the design) | 1.04 / 1.02 / 0.94 / 0.94 | 1.06 / 0.97 / 0.75 / 0.85 | 0.95 / 1.00 / 0.83 / 0.90 | 1.17 / 1.11 / 0.81 / 0.97 | 0.84 / 0.64 / 0.52 / 0.54 |
| limit 25 with `--aniso-sharp 0` (the design) | 1.00 / 1.18 / 1.19 / 1.16 | 0.99 / 1.04 / 0.98 / 1.03 | 0.91 / 1.06 / 1.08 / 1.11 | 1.05 / 1.11 / 0.95 / 1.04 | 0.83 / 0.75 / 0.74 / 0.70 |

And what each asks for:

| | Chibi | first sculpt | alien tree | student C | bucket |
|---|---|---|---|---|---|
| count asked over today's at one typed count, limit 21.5 / 25 | +13 / +6 % | +23 / +10 % | +13 / +5 % | +60 / +30 % | +2 / +1 % |
| the same with `--aniso-sharp 0` (the design), 21.5 / 25 | +15 / +8 % | +28 / +17 % | +19 / +11 % | +61 / +33 % | +5 / +4 % |
| sides on which the limit is the shorter, 21.5 / 25 | 1.8 / 0.8 % | 4.4 / 2.0 % | 3.2 / 1.0 % | 8.4 / 3.4 % | 0.5 / 0.2 % |
| the shortest side asked, in quads of the pass: today / 21.5 / 25 | 0.27 / 0.16 / 0.18 | 0.25 / 0.13 / 0.16 | 0.26 / 0.15 / 0.17 | 0.25 / 0.13 / 0.16 | 0.31 / 0.21 / 0.24 |
| the same with the limit also on the sharp reading, 21.5 | 0.065 | 0.077 | 0.082 | 0.067 | 0.117 |
| quads asked thinner than 2 to 1, percent of the area: today / 21.5 / 25 | 3.5 / 5.6 / 4.4 | 2.9 / 5.8 / 4.3 | 2.4 / 4.2 / 2.9 | 7.5 / 8.7 / 7.9 | 1.9 / 3.2 / 2.4 |
| neighbouring triangles' short sides differ by, worst tenth: today / 21.5 | 1.07 / 1.09 | 1.10 / 1.10 | 1.10 / 1.10 | 1.07 / 1.08 | 1.09 / 1.09 |

So the design does what 23.15 said, and three things are new:

1. **The limit on the calm reading does not make the request rougher** (the last row): it acts before the
   gradation, which smooths it like every other side.
2. **Student C's count asked rises by 60 percent** at 21.5 (it has the most sharply bent ground of the five: the
   limit is the shorter rule on one side in twelve). Its typed count for an equal count comes down by more than a
   third, and with a lower typed count the smoothing's window shrinks in quads (22.2), so its bench row is the one
   to watch.
3. **The limit must NOT go on the sharp reading.** The unsmoothed reading peaks at 184 to 333 degrees per quad on
   single triangles (the calm one at 103 to 162). T over that asks for sides of a fifteenth of a quad, and at
   equal count it lands 15 to 25 percent SHORTER than Exoside at the sharpest bends on the first sculpt, the alien
   tree and student C and nearly half on the bucket. That is 23.15's warning, measured: Exoside's 21.5 was read
   through a window as wide as the engine's calm reading, and it means nothing on a reading without one.

**24.4 How it sits with the other switches.**

- **`--aniso-grade`:** the limit acts before it, so the shorter sides it asks for are carried outward exactly like
  the square root's (growth at most 1.5 times per quad). Nothing in the gradation changes. This is the one place
  where the limit could add rings beside a bend: a shorter side on the bend starts the carrying lower.
- **`--aniso-sharp`:** unchanged, and its rule stays the square root (24.3, point 3). With both typed, a side is
  the shortest of: the graded side from the calm reading with the limit, and the square root on the sharp reading.
  Where a bend is narrow and strong the two overlap (at a calm reading of 70 and a sharp one of 100 degrees per
  quad they ask 0.31 and 0.32), so they do not add up at strong bends; the sharp reading still adds at medium
  bends, where the limit does nothing. The bench reads both together.
- **`--size-map`, `--relax-shape own`, `--size-smooth`:** untouched. The last map and the relaxation read the
  sides as before. The limit reads the bend at whatever `--size-smooth` is typed.
- **The floor on quad size: there is none today, and none is added.** The aniso branch has no smallest side (the
  thinness limit of 3.4, step 4, was never built). Today the shortest side on the bench is 0.25 to 0.31 of a quad
  because the calm reading peaks at 103 to 162 degrees per quad; with the limit at 21.5 it becomes 0.13 to 0.21,
  on 0.1 to 0.7 percent of the sides (under a fifth of a quad). Exoside's own shortest side on any made-to-order
  shape was 0.23. A floor is recorded as a possible later step, not built here (one switch).
- **The count asked:** rises with the limit (table above), so for an equal count the typed count comes down:
  found per shape and setting by tries, as in 22.9. The count's own machinery (`count_factor`, the requantize)
  is untouched; it reads the sides.
- **`--aniso` below 1, and no `--aniso`:** the limit lives inside `l`, so the blend with the one size treats it
  like the rest; without `--aniso` the switch does nothing (the one-size path is a different function, untouched).
- **`--aniso-b0`:** not turned. With T at or under b0 the limit would be the whole rule (pure "21.5 over the
  bend"); not a setting under test.
- **Hard-edged parts:** a kept edge reads as an enormous bend (22.8), and the limit asks far more of an enormous
  bend than the square root does, carried by the gradation. The switch is not for them; the bracket is run and
  read apart, in no verdict, and may not finish.

**24.5 The build.** One option in `BaseOptions` (`double aniso_turn = 0.0;`, above 0 = on), one line in stage 1
after today's `l` (`if (opt.aniso_turn > 0.0 && b_deg > opt.aniso_turn) l = std::min(l, opt.aniso_turn / b_deg);`),
a tail on the `aniso:` log line only when on, and the CLI's seven places after `--aniso-sharp` (the child's
`argv[30]`, default 0; the JSON gains `aniso_turn`). `l` is declared `const` today, so that one word goes. Nothing
else: stage 3's own `l`, the gradation, `sizing_field`, `bend_tensor_field`, `bend_along`, the dump and its header,
the last map, the relaxation and every default stay as they are. About 10 lines in `quadre_base.h`, 8 in the CLI,
one build, about 30 engine runs of a quarter minute each.

**Must hold** (each verified on today's build, cae237d): with the switch absent, byte for byte: the default on
the seven bench shapes (`defaults_2026-11-24/after/`), the setting to read on the six runnable shapes at
Exoside's typed counts (`strength_2026-11-25/runs/`, the `aniso:` log line too), the setting to read with
`--aniso-sharp 0` on the same six (`reading_2026-11-26/order/sharp/`), and the size dump of the Chibi (this
morning's file). `--aniso-turn 21.5` without `--aniso` equals the default. A limit too high to bind anywhere
(`--aniso-turn 100000`) gives the same result file as absent. And with the switch on, the dumped sides equal the
stand-in's (`tools/t_check_build.py`, Fable's check): Chibi and first sculpt at 21.5 and 25, and at 21.5 with
`--aniso-sharp 0`, largest difference under 0.0000001, count asked equal to four decimals.

**24.6 The bench and the sheet, fixed before any run.**

- **Shapes and settings.** The six runnable bench shapes (Chibi, bucket, first sculpt, alien tree, student C's
  one copy, bracket read apart). Six settings, all on top of the setting to read: today; `--aniso-sharp 0`;
  `--aniso-turn 21.5`; `--aniso-turn 25`; 21.5 with `--aniso-sharp 0`; 25 with `--aniso-sharp 0`.
- **Equal count means Exoside's own count, within 2 percent** (Chibi 5,948, bucket 4,657, first sculpt 7,175,
  alien tree 6,807, student C 4,540, bracket 10,296). Four tries per shape and setting at most, the first typed
  count guessed from the stand-in's count factor; a run that cannot land within 2 percent (the count answers the
  typed count in jumps, 22.11) is kept at its closest and marked. Today's own runs of 11-25 land within 1.2
  percent on four shapes; student C (4.3 over) and the bracket (4.0 under) get new tries.
- **Read from every chosen run** (the probe `size_rule.py` in Blender 5.2 LTS on each; one row tool,
  `tools/t_row.py`, everything at the finished count): the side that ARRIVED at mild (20 to 40 degrees), medium
  (40 to 80) and strong (80 to 200) one-way bends and at the walk's starts, over Exoside's side in the same class
  of the same shape; the side ASKED there over Exoside's; arrived over asked ("how much of what was asked
  arrived"); the rings in the first 2 nominal quads beside a strong bend (Exoside's read by the same code); quads
  thinner than 2 to 1; the side on flat ground over Exoside's and over today's; quads folded as extracted and at
  the end, and the result's own counts of degenerate quads and open or non-manifold edges; then the whole-shape
  ruler (`metrics.py`) on the four shapes it has inputs for.
- **"Closest to Exoside", fixed now:** per shape, the mean over the three bend classes (mild, medium, strong) of
  how far the arrived side is from Exoside's, in percent, either way; then the median of the five smooth shapes.
  The lowest wins. The rings are reported beside it, not folded into it. The bracket is in no verdict.
- **The sheet.** After the bench: the Chibi (the eye region, and one other strong bend chosen from the probe's
  record) and the first sculpt (the middle lobe of 22.10); each close-up showing Exoside, the engine today, and
  the best one or two limit settings by the measure above; one subject per image, same camera, same window, same
  quad count within 2 percent; shuffled, letters only, the key in a closed file. Fable judges the pictures first
  by the image inspection rule (edge flow described before any verdict) and writes it in the handoff without the
  letters' meaning.

**24.7 Built: `--aniso-turn T` (engine 402c1fb; 09:44 to 09:57, Opus from
`QUADRE_ENGINE_TURN_WORK_ORDER_2026-11-26.md`, Fable read the diff, compared the files, checked the build against
the stand-in and committed).** Work folder `ab_harness/work/turn_2026-11-26/order/` (`TURN_REPORT.md`,
`turn.patch`, `set/`, `sharp/`, `def/`, `turn/` the runs). The code went in as ordered, to the letter: the option
in `BaseOptions`, the one line in the first rule (and `const` off `l`), the counter, the log's tail, and the
CLI's seven places (the child's `argv[30]`). 21 lines added, 4 changed, two files.

Every gate held, Opus's runs and Fable's own `cmp` of every file: with the switch absent the setting to read on
all six runnable bench shapes at Exoside's typed counts is byte-identical to yesterday's results, `aniso:` lines
included; the same six with `--aniso-sharp 0` are byte-identical to this morning's; the default on the seven bench
shapes is byte-identical; the Chibi's size dump is the same file as this morning's; `--aniso-turn 100000` gives
the same result as absent ("the shorter rule on 0 of 135592 sides"); `--aniso-turn 21.5` without `--aniso` equals
the default. **The build equals the stand-in** (`tools/t_check_build.py`, `out/check_build.txt`): on the Chibi's
135,592 sides and the first sculpt's 121,448, at 21.5, at 25 and at 21.5 with `--aniso-sharp 0`, the largest
difference is 0.00000001; the count asked agrees to four decimals (Chibi x1.4330, x1.3422, x1.4548; first sculpt
x2.1527, x1.9262, x2.2474); the shortest side is the stand-in's (0.156 and 0.133 at 21.5); and the engine's own
log counts the sides on which the limit is the shorter rule as the stand-in does (Chibi 2,379 = 1.8 percent, first
sculpt 5,307 = 4.4), the same with and without the sharp reading, as designed.

At yesterday's TYPED counts (so with more quads: not the comparison, only whether it runs) every run finished.
Quads made at 21.5 against the switch absent: Chibi 6,547 against 5,989, bucket 4,993 against 4,704, first sculpt
8,793 against 7,087, alien tree 8,094 against 6,839, student C 7,478 against 4,737 (the 60 percent of 24.3).
No folded quad at the end on any smooth shape. **The bracket is the exception, as 24.4 expected of a hard-edged
part:** 20,653 quads against 9,887, 203 seconds against 18, and 16 quads still folded at the end (32 as
extracted, 342 proportions capped at 8 to 1, the guard took back 14,159 corner moves). It finishes and is closed
(no open or non-manifold edge, the same Euler number), but it is a worse result than today's: the switch is not
for hard-edged parts until kept edges are left out of the sizing (19.9, 22.8).


**24.8 The bench at equal count: the Chibi only; paused at David's word (usage limit), 10:05** (`bench.sh`,
`bench/progress.txt`, `out/rows.jsonl`, `out/tables_partial_chibi.txt`). The Chibi's six settings all landed
within 1.4 percent of Exoside's 5,948 quads (typed 4,610 today, 4,470 sharp 0, 3,710 limit 21.5, 4,310 limit 25,
3,930 and 4,090 with sharp 0). The side that arrived over Exoside's (plain medians, by the probe's bend), mild /
medium / strong / the walk's starts: today 1.17 / 1.37 / 1.46 / 1.35; sharp 0 1.18 / 1.25 / 1.39 / 1.29; **limit
21.5: 1.12 / 1.19 / 1.21 / 1.19**; limit 25: 1.22 / 1.25 / 1.37 / 1.24; 21.5 with sharp 0: 1.07 / 1.21 / 1.25 /
1.20; 25 with sharp 0: 1.14 / 1.23 / 1.30 / 1.26. The side ASKED over Exoside's at medium / strong / starts with
21.5: 1.06 / 0.99 / 1.02 (today 1.30 / 1.37 / 1.30): the request is on Exoside. Arrived over asked at 21.5: 1.13 /
1.19 / 1.17 (today 1.05 / 1.08 / 1.07): delivery loses more of a sharper request and is now the larger half of
what is left. **Rings in the first 2 nominal quads beside a strong bend: today 3.38, sharp 0 3.50, limit 21.5
4.17, limit 25 3.83, with sharp 0 4.12 and 3.90; Exoside 4.77. The rings move with the limit** (the gradation
carries the shorter side). Thin quads 4.1 to 12.8 percent (Exoside 18.1). Flat ground 8 percent longer than
today's at 21.5 (3 at 25). No folded quad at the end in any. The distance of 24.6 on the Chibi: today 33.0, sharp
0 27.2, limit 21.5 17.4, limit 25 28.0, 21.5 with sharp 0 17.7, 25 with sharp 0 22.5.

**The first sculpt showed that the count search of 22.9 no longer fits.** With the limit at 21.5 the count made
does not fall with the typed count: 3,240 typed 8,570 quads, 2,590 typed 8,432, 2,120 typed 9,293, 1,530 typed
10,481 (Exoside 7,175). That is 24.1's own property turned against the search: where the limit is the shorter
rule the side is T over the bend in absolute length, whatever is typed, and the gradation and the smoothing are
stated in quads of the pass, which grow as the typed count falls. On this shape at 21.5 the engine cannot reach
Exoside's count; its lowest is about 17 percent over. Not run: the first sculpt at 25 and with sharp 0, the alien
tree, student C, the bucket, the bracket at equal count, the ruler, any picture. **Next:** a search that tries a
few typed counts and keeps the closest, and where the engine cannot come down, Exoside brought UP to the
engine's count (one Exoside run takes a second); then the blind sheet (`sheet.sh`, written, not yet run).

**24.9 The count search, redesigned before the rest of the bench (12:35, after the pause).** 24.8 showed that
with the limit the count has a FLOOR on a strongly bent shape: below some typed count it no longer falls, and
then rises (the gradation carries small quads a fixed number of quads of the pass, and those quads grow as the
typed count falls). So `bench2.sh` replaces `bench.sh` for the remaining shapes:

1. **The search** steps by the slope it has just seen (how the count answered the last change of the typed
   count), never by more than 0.72 to 1.4 times at once, five tries at most, and it stops with "floor" when the
   count is still over the target and a step down of 8 percent or more in the typed count no longer brings it
   down. Every run made is kept and reused (the engine gives the same file for the same input).
2. **One count per shape for all six settings.** First the most demanding setting (the limit at 21.5 with
   `--aniso-sharp 0`) is searched toward Exoside's own count. If it lands within 2 percent, that is the shape's
   count, as designed in 24.6. If it meets its floor first, **the floor's count becomes the shape's count**, the
   other five settings are brought UP to it, **and Exoside is brought up to it too**: a new Exoside run at a
   higher typed count (Adaptive Size 50, symmetry as on the bench), found in four tries at most, one run of about
   a second each, one at a time.
3. **A proxy, said plainly:** the bench's own Exoside results were made from the original sculpt files, which are
   not on this Mac. The new Exoside runs read the 150,000-triangle reference meshes the engine itself reads. 23.11
   (family D) found the side across a bend does not depend on the input mesh's density within 3 percent, while
   the count and the layout do follow the input file; so for each shape brought up, Exoside is also run once on
   the reference mesh at the bench's own typed count, and that count is reported beside the bench's.
4. Everything else as 24.6: the probe on every chosen result with one unit per shape, one record per run, the
   tables, the measure of "closest". The Chibi's rows of 24.8 stand (all six landed on Exoside's own count).
   At most about 20 Exoside runs in all; if Exoside fails or asks for a licence: stop and say so, and compare
   that shape at unequal counts, marked.

**24.10 The bench at one count per shape, five smooth shapes, six settings** (12:34 to 13:20; `bench2.sh`,
`bench/progress.txt` every try, `bench/chosen.txt`, `out/rows.jsonl`, `out/tables.txt`; the Chibi's rows are
24.8's). Every chosen run finished, closed, with no folded quad at the end and no degenerate quad.

**The counts, and a property of the switch.** With the limit at 21.5 and `--aniso-sharp 0` the engine's LOWEST
count is above Exoside's own on three shapes of five: first sculpt 8,835 against 7,175 (23 percent over), alien
tree 7,557 against 6,807 (11), student C 7,161 against 4,540 (58). On the Chibi and the bucket every setting
comes down to Exoside's count. So those three shapes are compared at a higher count, with Exoside brought up to
it (first sculpt 6,470 typed gives 8,751; alien tree 5,730 gives 7,470; student C 5,060 gives 7,140). The proxy
check of 24.9: Exoside on the reference mesh at the bench's own typed count makes 7,193 where the bench has 7,175,
6,777 where it has 6,807, and 4,327 where it has 4,540 (student C's bench result is one copy cut from a run on
both). All thirty runs sit within 2 percent of their shape's Exoside count but one (first sculpt, 21.5 with sharp
0: 2.1 over, at its floor). Twelve Exoside runs in all, no failure, no licence message. Two lessons for the
search, both in `tools/t_next.py` now: the count answers the typed count in jumps of up to 8 percent (the alien
tree needed four settings started again from a first guess by hand, listed in `progress.txt`), and a floor can
lie at a HIGHER typed count than the first guess (student C: the first pass took 9,726 for its floor from a
guess that was far too low; the true lowest is 7,161 at 3,290 typed).

**Why the engine wants more quads than Exoside with Exoside's own limit:** it keeps the square root below the
limit, which shrinks quads at bends of 10 to 46 degrees per quad where Exoside shrinks nothing under 21.5, and
its gradation multiplies (1.5 times per quad) where Exoside adds. The first row below shows it: at mild bends
the engine's quads are already shorter than Exoside's on four shapes of five.

**The side that arrived, engine over Exoside** (1.00 = equal; mild 20 to 40 degrees per quad / medium 40 to 80 /
strong 80 to 200):

| shape | today | `--aniso-sharp 0` | **limit 21.5** | limit 25 | **21.5 with sharp 0** | 25 with sharp 0 |
|---|---|---|---|---|---|---|
| Chibi | 1.17 / 1.37 / 1.46 | 1.18 / 1.25 / 1.39 | 1.12 / 1.19 / 1.21 | 1.22 / 1.25 / 1.37 | 1.07 / 1.21 / 1.25 | 1.14 / 1.23 / 1.30 |
| first sculpt | 0.98 / 1.25 / 1.34 | 0.97 / 1.14 / 1.27 | 0.89 / 1.04 / 1.05 | 0.95 / 1.13 / 1.20 | 0.88 / 1.00 / 1.03 | 0.94 / 1.15 / 1.23 |
| alien tree | 0.97 / 1.13 / 1.39 | 0.95 / 1.13 / 1.34 | 0.92 / 1.04 / 1.22 | 0.94 / 1.10 / 1.27 | 0.91 / 1.07 / 1.05 | 0.94 / 1.12 / 1.34 |
| student C | 0.94 / 1.05 / 1.27 | 0.94 / 1.06 / 1.25 | 0.91 / 1.05 / 1.14 | 0.93 / 1.04 / 1.22 | 0.91 / 1.02 / 1.14 | 0.91 / 1.00 / 1.22 |
| bucket | 0.91 / 1.00 / 0.86 | 0.85 / 0.94 / 0.79 | 0.89 / 1.06 / 0.75 | 0.93 / 1.04 / 0.83 | 0.89 / 0.96 / 0.76 | 0.87 / 0.94 / 0.77 |
| **the distance of 24.6, median of the five** (lower = closer) | 18.6 | 14.9 | 11.4 | 12.5 | **8.4** | 14.7 |
| the same with its sign (above 0 = the engine's quads longer) | +16.4 | +12.7 | +3.4 | +9.2 | +1.2 | +11.0 |

**The rings in the first 2 nominal quads beside a strong one-way bend:**

| shape | today | sharp 0 | **limit 21.5** | limit 25 | **21.5 with sharp 0** | 25 with sharp 0 | Exoside |
|---|---|---|---|---|---|---|---|
| Chibi | 3.38 | 3.50 | 4.17 | 3.83 | 4.12 | 3.90 | 4.77 |
| first sculpt | 3.82 | 3.87 | 5.10 | 4.31 | 5.24 | 4.10 | 4.86 |
| alien tree | 3.19 | 3.23 | 3.95 | 3.65 | 4.29 | 3.59 | 4.41 |
| student C | 4.47 | 4.43 | 4.66 | 4.55 | 5.05 | 4.73 | 5.02 |
| bucket | 2.67 | 2.70 | 3.32 | 3.02 | 3.42 | 2.96 | 2.74 |
| median | 3.38 | 3.50 | **4.17** | 3.83 | **4.29** | 3.90 | 4.77 |

**How much of what was asked arrived** (arrived over asked, quad by quad, at strong bends; 1.00 = all), today
then with the limit at 21.5: Chibi 1.08, then 1.19; first sculpt 1.10, then 1.24; alien tree 1.12, then 1.31;
student C 1.06, then 1.21; bucket 0.94, then 1.06. The side ASKED at strong bends with 21.5 is 0.87 to 1.02 of
Exoside's on the four sculpts (today 1.21 to 1.37).

**The price:** the side on flat ground against today's, with the limit at 21.5: Chibi 8 percent longer, first
sculpt 12, alien tree 22, bucket 1, student C 10 percent SHORTER (it has almost no flat ground). With 25: 3, 3,
10, 0, 1. Quads thinner than 2 to 1: today 4 to 8 percent of the quads, with 21.5 8 to 15, Exoside 7 to 18. The
thinnest single quad goes from about 4 to 8 to 1 today to 4 to 10 to 1.

Read plainly:

1. **The closest setting to Exoside is the limit at 21.5 with `--aniso-sharp 0`** (8.4 by the measure fixed in
   24.6; today 18.6), then 21.5 alone (11.4), then 25 (12.5). 21.5 is closer than 25 on four shapes of five;
   the bucket, where the engine was already shorter than Exoside at strong bends, is the exception and moves
   further away (0.86 to 0.75).
2. **The rings beside a bend moved, on every shape:** median 3.4 to 4.2 with 21.5 and 4.3 with sharp 0 added,
   against Exoside's 4.8. Three quarters of a ring of the 1.4 missing. On the first sculpt and the bucket the
   engine now lays MORE rings than Exoside there.
3. **The two switches do add at the sharpest bends after all, on the shapes that read low** (24.4 expected
   overlap): alien tree 1.22 to 1.05 at strong bends, first sculpt 1.05 to 1.03. On the Chibi, which reads
   right, sharp 0 adds nothing.
4. **Delivery is now the larger loss at strong bends:** with the request on Exoside or under it, a fifth to a
   third of the side asked does not arrive (it was a tenth). That is the next step's subject.
5. **The mild bends are now too dense, not too loose:** 8 to 12 percent shorter than Exoside's on four shapes
   with the limit on. With the limit doing the work at sharp bends, the square root's own number (`--aniso-b0`,
   10) is what makes the engine denser than Exoside at mild bends and what sets the count's floor. A looser
   square root beside the limit is the natural thing to try on the stand-in first. `--aniso-b0` was NOT turned.
6. **The count no longer answers freely.** With the limit on, a shape has a lowest count; on a strongly bent
   shape it is well above Exoside's own count at the same settings. For a user that is "I typed 3,000 and got
   8,800". Exoside has the same trait (23.11, the tube) but less of it.

**24.11 The whole-shape ruler** (`after.sh`, `out/ruler_table.txt`, `ruler/`; the bench ruler `metrics.py` on the
chosen results of the four smooth shapes it has inputs for, Exoside's result at the shape's count beside them).
Today's result, then the limit at 21.5, then 21.5 with sharp 0 (Exoside's in brackets):

| shape | detail lost | loops off form | corner error | size jump | poles |
|---|---|---|---|---|---|
| Chibi | 0.31, 0.32, 0.30 (0.27) | 8.0, 9.0, 9.2 (7.0) | 2.3, 3.4, 3.3 (7.2) | 1.41, 1.42, 1.42 (1.48) | 56, 54, 54 (79) |
| first sculpt | 0.33, 0.36, 0.35 (0.33) | 15.5, 15.5, 15.6 (13.3) | 4.6, 5.7, 5.3 (8.5) | 1.38, 1.40, 1.40 (1.51) | 120, 110, 106 (317) |
| alien tree | 0.35, 0.36, 0.37 (0.37) | 13.2, 13.5, 14.0 (11.4) | 4.4, 5.1, 5.1 (8.3) | 1.42, 1.41, 1.41 (1.50) | 130, 120, 116 (228) |
| bucket | 0.27, 0.27, 0.28 (0.31) | 11.0, 10.9, 11.0 (12.2) | 3.8, 4.1, 4.4 (9.6) | 1.39, 1.39, 1.42 (1.36) | 60, 56, 56 (68) |

**By the whole-shape ruler the limit is level to slightly worse, not better:** detail lost is level or up by 0.01
to 0.03 (the first sculpt most: its flat ground pays for the bends), loops are up to a degree further off the
form on the Chibi, and the corner error rises by about a degree everywhere (thinner quads; still well under
Exoside's). The limit at 25 costs less than 21.5 on nearly every column (corner error up half a degree). So the gain of 24.10 is where David's
eye looks, at the bends and beside them, and the ruler that averages the whole shape does not see it and charges
a little for it. This is 22.10's reading again, a size larger.

**24.12 The blind sheet** (`sheet.sh`, `tools/t_closeup.py`, `tools/t_frame.py`, `tools/t_sheet.py`;
`BLIND/`). Three subjects, five pictures each: Exoside at the shape's count, today, the limit at 21.5, the limit at
25, and 21.5 with `--aniso-sharp 0` (the closest by 24.10; 25 is there so David's pick can set the strength).
One picture per result through one fixed camera per subject, the camera set from the sculpt's own box, never
from a result's (front view; window centre and width in units of the sculpt's height: Chibi eye socket -0.17,
0.10, 0.30; Chibi neck and the underside of the head 0, -0.04, 0.24; first sculpt's middle lobe -0.029, 0.045,
0.373, the window of 22.10), 1,200 pixels, wire on a grey surface, no pole dots, one line weight for all. Counts:
the Chibi's five within 1.4 percent of 5,948; the first sculpt's within 2.1 percent of 8,751. Shuffled per
subject with the system's random source, lettered A to E; the sheets are `BLIND/BLIND_TURN_<subject>.png`, each
letter also alone at full size as `BLIND/<subject>_<letter>.png`. **The key is `BLIND/BLIND_TURN_KEY.json` and the
labelled pictures and Fable's reading with the key are in `BLIND/_closed_do_not_open/`: closed until David has
picked.** Fable looked at all fifteen pictures one at a time, letters only, before opening the key: no picture
shows a broken or wobbling row or a folded quad; on the Chibi the pictures differ visibly in how tightly rows
crowd the bends; on the first sculpt's lobe four of the five are hard to tell apart at this count (the window is
too wide to count the rings in the neck and the fold). The rest is in the closed file.

**24.13 The verdict, what is not measured, and what follows.**

- **The switch does what it was built for.** At one count per shape the limit at 21.5 brings the quads at strong
  bends from 27 to 46 percent longer than Exoside's to 5 to 22 on the four sculpts, and the rings beside a strong
  bend from 3.4 to 4.2 (4.3 with sharp 0; Exoside 4.8). It is the first switch of this note that moves the rings.
  21.5 with `--aniso-sharp 0` is the closest setting to Exoside by the measure fixed beforehand.
- **What it costs:** flat ground 8 to 22 percent longer on three shapes; a small charge on the whole-shape ruler;
  and the count stops answering freely (a lowest count per shape, 11 to 58 percent above Exoside's own on three
  shapes). Nothing folded, nothing open, on any smooth shape.
- **The setting to read is unchanged until David says so.** `--aniso-turn 21.5` (and with it `--aniso-sharp 0`) is
  the candidate; his blind picks decide, and decide the number between 21.5 and 25.
- **Not measured, and what to hold.** The proxy: Exoside's brought-up results come from the reference meshes, not
  the original sculpt files (24.9). "One count per shape" is within 2 percent but for one run at 2.1. The classes
  are read by the probe at each tool's own quads, and the strong class is thin on the bucket (23 to 46 sides).
  The first sculpt, the alien tree and student C are compared at counts 11 to 58 percent above the bench's, where
  every bend is milder per quad than on the bench. The switch was not run on student B, the Goblin Armor, the
  coin or the corpus, and nothing went through the add-on. The pictures are three windows on two shapes.
- **What follows, proposed (David's call; a design section first for each):**
  1. His blind picks (the sheet), which set whether the limit joins the setting to read and at what number.
  2. **Delivery at strong bends**, now the larger loss: a fifth to a third of the side asked does not arrive.
  3. **The square root beside the limit:** with the limit on, the engine is denser than Exoside at mild bends and
     that is what lifts its lowest count. Try a looser `--aniso-b0` beside the limit on the stand-in first
     (`standin.sh` takes `both:<b0>:<T>`); no number turned without his word.
  4. Recorded: a floor on quad size (shortest side asked 0.12 to 0.16 of a quad with the limit); how small quads
     are carried (Exoside adds, the engine multiplies); kept hard edges in the sizing (the bracket).

**24.14 The bracket (hard edges), read apart, in no verdict** (13:22 to 13:38; `bench2.sh` with
`TARGET=10296 SETTINGS="today turn21.5 turn25"`, 280 seconds per run). Today's setting lands at 10,563 (2.6
percent over Exoside's 10,296) in 20 seconds. **With the limit at 21.5 the bracket cannot be brought to
Exoside's count:** 13,590 quads at 2,480 typed (55 seconds), 20,081 at 1,790, and no result within the clock at
3,470. With the limit at 25 it lands at 10,066 at 3,370 typed, in 228 seconds, and runs out the clock at 3,470.
So two of five runs with the limit did not finish. Where it finishes at these counts no quad is folded at the
end (the run of 24.7 at 5,500 typed, 20,653 quads, had 16). Read by the probe (kept in `out/tables.txt`, in no
median): its kept edges read as enormous bends, the limit asks 5.5 times the typed count at 21.5, and thin quads
rise from 30 to 40 percent of the quads. As 24.4 expected: the switch is not for hard-edged parts until kept edges
are left out of the sizing (19.9, 22.8). On a hard-edged shape it can also cost a result within the time limit;
that is the one place where the switch makes a shape that finishes today fail, and it is why the switch stays
opt-in and off for such parts.

---

## 25. The square root beside the turn limit: how loose at mild bends (2026-11-26, from 14:13, iMac, Fable 5.2 alone; engine 402c1fb; measuring only, no engine code, no default changed)

Item 3 of 24.13, moved to the front by David's blind picks (the 14:10 block of the handoff: Exoside won the eye
socket, the limit at 25 was his worst, 21.5 was picked neither way, and on two windows of three he could not tell
any engine setting from Exoside). One job in three parts: the stand-in, real runs at equal counts, and a blind page
whose windows can tell settings apart. Work folder `ab_harness/work/mild_2026-11-26/` (a `README.md` there makes
every number again). 25.1 to 25.6 were written before any run of this section.

**25.1 The question.** With `--aniso-turn 21.5` typed the first rule is

    l = min(1, sqrt(b0 / bend), 21.5 / bend)            b0 = --aniso-b0, 10 by default

and the two meet where the bend is 21.5 squared over b0. At b0 10 that is 46 degrees per quad: from 10 to 46 the
square root still shrinks quads, and Exoside's made-to-order law shrinks nothing under 21.5. That band is what
makes the engine denser than Exoside at mild bends with the limit on (24.10: 8 to 12 percent shorter on four
shapes), takes quads from open ground at equal count (8 to 22 percent longer there) and lifts the lowest count a
shape can reach. **How loose must the square root be for the request to sit on Exoside at mild bends AND on open
ground, without losing the strong bends?** A looser square root is a larger number TYPED after `--aniso-b0` beside
`--aniso-turn 21.5`. Typing it is measuring. The default (10) is not touched.

**25.2 The values.** b0 = 10 (the limit as benched in 24), 12, 14, 16, 18 and 21.5. The band in which the square
root is the shorter rule runs from b0 to 21.5 squared over b0:

| b0 typed | 10 | 12 | 14 | 16 | 18 | 21.5 |
|---|---|---|---|---|---|---|
| the square root shrinks quads at bends of (degrees per quad) | 10 to 46 | 12 to 39 | 14 to 33 | 16 to 29 | 18 to 26 | nowhere |

At 21.5 (and any larger number) the square root is never the shorter rule: only the limit is left, which is
Exoside's made-to-order law alone. Above the meeting point nothing in the first rule changes, so the strong bends
keep the side they are asked today; they can only move through the count (fewer quads asked at mild bends means
every quad is a little smaller at one count) and through the gradation, which starts from the same short sides.
So the stand-in should show the strong bends level or slightly shorter, the mild bends longer, open ground
shorter. Two things it must put numbers on: how much, and 23.14's warning that on sculpts Exoside's own quads at
mild bends are about a tenth SHORTER than its made-to-order law, so "only the limit" should come out too long at
mild bends on sculpts.

**The sharp reading uses the same number.** Stage 3 (`--aniso-sharp 0`) holds each triangle's own sides to
`sqrt(b0 / bend)` on the unsmoothed reading, with the same `opt.aniso_b0` (read in the source, `quadre_base.h`
line 2688). So a larger b0 also weakens `--aniso-sharp 0`: at b0 21.5 it asks 0.46 of a quad at an unsmoothed bend
of 100, where the limit on a calm reading of 70 already asks 0.31. The stand-in says for each value on how many
sides the sharp reading is still the shorter rule and whether the sides asked move; real runs with
`--aniso-sharp 0` are made only if they do.

**25.3 The stand-in, and one thing added to it.** Section 22's numpy stand-in (`rd_lib.py`) on the size dumps of
TODAY's setting, as in 23.15 and 24.3, no engine run. Until now a variant was brought to today's count by scaling
every side. With the limit that is not what the engine does: the engine is TYPED a lower count, and then every
bend is larger per quad, the limit binds on more ground and the gradation reaches further (24.8). So the stand-in
gets a second way to reach a count, "typed again": the working mesh and the reading are fixed on the shape (the
smoothing reaches a fixed number of working triangles, 22.2), so at another typed count n' the bend per quad of
the pass is the dump's times the square root of n over n', and a distance in quads is the dump's times the square
root of n' over n. The rule and the gradation are then run again at n'. The count the engine would make is n'
times the count asked per typed quad, times one factor per shape (made over asked on today's own run).

**This must be checked before it is believed** (`tools/m_check.py`), on the runs section 24 kept:
1. the working mesh and the unsmoothed reading are the same in two dumps of one shape at two typed counts (else
   "typed again" has no ground);
2. from the ONE dump of today's setting, the count predicted for `--aniso-turn 21.5` at every typed count section
   24 tried (Chibi 3,710 and 4,000; first sculpt 4,080, 4,390, 3,240, 2,590, 2,120, 1,530; and the other shapes'
   tries in `turn_2026-11-26/bench/progress.txt`) against the count the engine made. **Pass:** within 5 percent
   on the chosen runs of the five shapes, and on the first sculpt the lowest count predicted within 5 percent of
   the lowest made (8,432) at a typed count within a third of 2,590.
If the check fails, the stand-in gives the sides at equal count the old way (scaled) and the lowest counts are
left to the real runs.

**25.4 What is read for each value** (`tools/m_standin.py`; everything at the shape's count of 24.10, where
Exoside's brought-up result and today's run already exist: Chibi 5,948, first sculpt 8,751, alien tree 7,470,
student C 7,140, bucket 4,657; classes by the probe's bend at today's own quads, Exoside's sides from its own
probe record, as `t_row.py`):

- the side ASKED over Exoside's side at mild (20 to 40 degrees per quad), medium (40 to 80) and strong (80 to
  200) one-way bends and at the walk's starts, and at 10 to 20, where a looser rule lets go first;
- the same times what 24.10 measured of delivery in that class on that shape with the limit on (arrived over
  asked), as a GUESS of what arrives, labelled as a guess;
- **open ground:** the side asked on flat ground (under 5 degrees both ways) over Exoside's and over today's;
- the count asked at one typed count over today's, and the typed count that lands on the shape's count;
- **the lowest count the shape can reach** (the minimum over typed counts from 300 up), beside the count Exoside
  makes at its own settings (5,948 / 7,175 / 6,807 / 4,540 / 4,657);
- the quads asked thinner than 2 to 1, the shortest side asked, the share of sides on which the limit is the
  shorter rule, and with `+sharp` the share the sharp reading shortens.

**25.5 What chooses the values for real runs, fixed now.** A value is a candidate when, on the stand-in:
1. **mild bends:** the guess of what arrives at 20 to 40 is within 5 percent of Exoside's on at least three of the
   four sculpts (Chibi, first sculpt, alien tree, student C), or it is the nearest value if none is;
2. **strong bends are not lost:** the side asked at strong bends and at the walk's starts is no more than 3 percent
   longer than at b0 10 on any shape;
3. **open ground and the floor move the right way:** flat ground nearer Exoside's than at b0 10, and a lower
   lowest count.
The smallest b0 that meets all three is the first value run (it keeps the most of today's rule, which David's eye
could not tell from Exoside on two windows). **The end of the range, 21.5 (the square root off), is run as the
second value whatever it scores,** because it is the simplest rule there is (one number, Exoside's law alone) and
shows the whole trade; unless the first value IS 21.5, then the second is the next nearest. The bucket is read
apart in this choice, as in 24 (the engine is already shorter than Exoside at its bends).

**25.6 The real runs and the page, fixed before any run.**

- **Shapes, counts, method:** the five smooth bench shapes at the ONE count per shape of 24.10 (so the runs of
  today's setting and of the limit at 21.5, their probe records and Exoside's brought-up results are reused as
  they are; the engine gives the same file for the same input). Each new setting is landed on that count within
  2 percent by `turn_2026-11-26/tools/t_next.py`'s search, five tries at most, the first typed count from the
  stand-in. Settings: today; `--aniso-turn 21.5` (b0 10); the chosen looser values with `--aniso-turn 21.5`; each
  with `--aniso-sharp 0` only if 25.2's check says it still matters (the 24 run of 21.5 with sharp 0 is kept in the
  tables for reference either way).
- **Tables:** the nine of 24 (`out/tables.txt`), the distance of 24.6 unchanged, plus two new lines: **the quad
  size on open ground over Exoside's** (in 24 it was table 5; here it also goes into the summary), and **the
  lowest count each setting can reach** beside the count Exoside makes at its own settings. The lowest count is
  searched for real: three to five engine runs per shape and setting around the typed count the stand-in names,
  until the lowest count made has a higher count on both sides (or the count is shown to follow the typed count
  all the way down to 300 typed: then "no lowest count").
- **The whole-shape ruler** (`metrics.py`) on the chosen runs of the four shapes it has inputs for, as 24.11.
- **The blind page.** Windows are chosen BY A MEASURE, since on two of the three windows of 24.12 David could tell
  nothing apart. The measure, per candidate window and per result at the shape's one count: the quads seen in
  the window (centre inside, facing the camera). A window "can tell settings apart" when the five results differ
  in that number: the score is the largest over the smallest. It is first read on the three old windows (the eye
  socket, where he could pick, should score above the neck and the lobe, where he could not; if it does not, the
  measure is not trusted and that is said). Then candidates: on the Chibi both eye sockets and every other
  hollow or crease the shape has (found on the sculpt itself, by the strong one-way bends of Exoside's probe
  record, front and back); on the first sculpt a crease tight enough that the rings beside it can be counted in
  the window (a window at most about 14 nominal quads wide); one window on the alien tree if it has a clear
  feature. The windows with the highest scores are kept, five or six in all.
- **For each window five results** through one fixed camera at one count: Exoside, today, the limit at 21.5
  (b0 10), and the two looser values run (the limit at 25 is out, by David's pick). Letters shuffled per window by
  the system's random source; the key and every labelled picture in `BLIND/_closed_do_not_open/`; ONE page made by
  `turn_2026-11-26/tools/t_pickpage.py` from the lettered pictures only. Fable reads the pictures by letter, one
  subject at a time, edge flow before any verdict, BEFORE opening the key, and writes that reading into the closed
  folder. Nothing that could steer David's eye goes into the open part of the handoff.

**25.7 Not in this section.** No engine code, no commit, no default changed (`--aniso-b0` is typed, never set).
Not started: delivery at strong bends, kept hard edges, a smallest quad, how small quads are carried. The bracket
is not run (hard edges; the limit is not for it, 24.14).

**25.8 Part 1, the stand-in (14:17 to 14:26; `base.sh`, `standin.sh`, `tools/m_lib.py`, `m_check.py`, `m_standin.py`,
`m_standin_tables.py`; `out/check_typed_again.txt`, `out/standin_tables.txt`; no engine run but the five base runs
of today's setting with the size dump on).**

*The check of 25.3 passed.* Two facts came out of it first. (1) The engine's working mesh is not the same at every
typed count: it has about 61,000 triangles up to about 4,160 typed and 14.6 triangles per typed quad above that
(read off the headers of the 160 dumps section 24 kept). So the base dumps were made on the smallest mesh (Chibi
4,000 typed, first sculpt 4,040, alien tree 4,100, student C 3,600, bucket 4,020), where "typed again" is exact
for every lower typed count, and a finer mesh is modelled as a narrower smoothing. (This corrects 22.11, which
said the mesh is about 61,000 triangles whatever is typed and the window grows without end with the count:
above about 4,160 typed the window stays at about 1.24 quads; it is BELOW that count that it shrinks.) (2) The count the engine makes
scatters 3 to 5 percent around the count its own pass aims at (made over aimed 0.95 to 1.04 on the first
sculpt's 46 runs), so a lowest count read from a handful of real runs carries that scatter.
"Typed again" against the count factor in each kept run's own dump header, every setting of section 24: worst miss
0.7 percent on the Chibi (8 runs), 0.0 on the bucket (15), 3.0 on the first sculpt (46), 1.8 on the alien tree
(43), 2.9 on student C (48); on the smallest mesh alone 0.4 percent or less. The first sculpt's lowest count with
the limit: 8,550 at 3,290 typed against the engine's lowest made, 8,432 at 2,590 typed (its pass aimed at 8,706
there, and at 8,581 to 8,742 for everything from 2,590 to 4,160 typed: the bottom is flat).

*The tables* (every number is the REQUEST, typed again until it asks for the shape's count of 24.10, read at the
quads of today's own result; Chibi / first sculpt / alien tree / student C / bucket):

| typed b0, with `--aniso-turn 21.5` | 10 | 12 | 14 | 16 | 21.5 (square root off) |
|---|---|---|---|---|---|
| side asked at MILD bends over Exoside's | 1.02 / 0.97 / 1.00 / 0.89 / 0.86 | 1.10 / 1.03 / 1.01 / 0.93 / 0.93 | 1.18 / 1.08 / 1.06 / 0.99 / 1.00 | 1.21 / 1.13 / 1.11 / 1.05 / 1.06 | 1.21 / 1.14 / 1.12 / 1.17 / 1.08 |
| the guess of what ARRIVES at mild bends (asked times 24's delivery) | 1.11 / 0.94 / 0.99 / 0.84 / 0.85 | 1.19 / 1.00 / 1.00 / 0.88 / 0.92 | 1.27 / 1.05 / 1.05 / 0.94 / 0.99 | 1.30 / 1.10 / 1.10 / 1.00 / 1.05 | 1.31 / 1.11 / 1.11 / 1.11 / 1.07 |
| side asked at MEDIUM bends over Exoside's | 1.04 / 1.11 / 0.99 / 0.99 / 0.85 | 1.05 / 1.10 / 1.02 / 1.02 / 0.85 | 1.05 / 1.09 / 1.01 / 1.02 / 0.85 | 1.05 / 1.09 / 1.00 / 1.02 / 0.85 | 1.05 / 1.08 / 1.00 / 1.02 / 0.85 |
| side asked at STRONG bends over Exoside's | 0.96 / 0.90 / 0.94 / 1.00 / 0.70 | 0.96 / 0.89 / 0.94 / 1.01 / 0.70 | 0.96 / 0.88 / 0.93 / 1.00 / 0.70 | 0.96 / 0.87 / 0.92 / 1.00 / 0.70 | 0.96 / 0.87 / 0.92 / 1.00 / 0.70 |
| OPEN GROUND: side asked on flat ground over Exoside's (today: 0.91 / 0.99 / 1.01 / 1.21 / 0.99) | 1.03 / 1.15 / 1.29 / 1.41 / 1.01 | 1.00 / 1.09 / 1.06 / 1.29 / 0.98 | 0.98 / 1.05 / 1.02 / 1.25 / 0.96 | 0.98 / 1.04 / 1.00 / 1.23 / 0.96 | 0.97 / 1.03 / 0.99 / 1.22 / 0.95 |
| the same over today's | 1.13 / 1.16 / 1.28 / 1.17 / 1.02 | 1.09 / 1.09 / 1.05 / 1.07 / 0.99 | 1.08 / 1.06 / 1.01 / 1.04 / 0.97 | 1.07 / 1.04 / 0.99 / 1.02 / 0.97 | 1.06 / 1.03 / 0.98 / 1.01 / 0.96 |
| count asked at one typed count over today's | 1.17 / 1.23 / 1.14 / 1.21 / 1.02 | 1.15 / 1.17 / 1.08 / 1.16 / 0.98 | 1.13 / 1.14 / 1.04 / 1.13 / 0.96 | 1.13 / 1.13 / 1.02 / 1.12 / 0.95 | 1.12 / 1.12 / 1.01 / 1.11 / 0.94 |
| THE LOWEST COUNT it can ask (Exoside's own: 5,948 / 7,175 / 6,807 / 4,540 / 4,657) | 5,589 / 8,550 / 7,502 / 7,047 / 2,804 | 5,495 / 8,210 / 7,147 / 6,820 / 2,639 | 5,449 / 8,037 / 6,957 / 6,689 / 2,549 | 5,430 / 7,957 / 6,857 / 6,616 / 2,503 | 5,416 / 7,911 / 6,793 / 6,566 / 2,470 |
| the same over Exoside's own count | 0.94 / 1.19 / 1.10 / 1.55 / 0.60 | 0.92 / 1.14 / 1.05 / 1.50 / 0.57 | 0.92 / 1.12 / 1.02 / 1.47 / 0.55 | 0.91 / 1.11 / 1.01 / 1.46 / 0.54 | 0.91 / 1.10 / 1.00 / 1.45 / 0.53 |
| sides the sharp reading still shortens, with `--aniso-sharp 0`, percent | 7 / 22 / 26 / 15 / 17 | 5 / 17 / 21 / 13 / 11 | 4 / 13 / 16 / 10 / 8 | 3 / 9 / 12 / 8 / 6 | 0.5 / 3 / 3 / 2 / 2 |

(18 is in `out/standin_tables.txt`: it equals 21.5 within a hundredth everywhere but student C's mild bends.)

Read plainly:

1. **The strong and medium bends are not lost.** The side asked there does not move by more than 0.03 with any
   value, and where it moves it gets shorter (first sculpt 0.90 to 0.87), as 25.2 expected.
2. **Open ground comes back, and most of it at once.** At one count the quads asked on flat ground are 13 to 28
   percent larger than today's on the four sculpts with b0 10, 5 to 9 with 12, 1 to 8 with 14, and 0 to 6 with the
   square root off. Against Exoside's: from 3 to 41 percent larger (median of the four sculpts 22) to 0 to 29
   (median 7) at 12 and 4 at 14. Student C stays a fifth larger at every value, as it is with today's setting: it
   has almost no flat ground.
3. **No one value puts the mild bends on Exoside on every shape.** At b0 10 the guess of what arrives is 11
   percent LONG on the Chibi and 16 percent SHORT on student C; each step of b0 lengthens all of them together by
   4 to 8 percent. 12 puts the first sculpt and the alien tree level (1.00) and the Chibi 19 percent long; 14 puts
   them 5 percent long, the bucket level and the Chibi 27 long; 16 puts student C level and the Chibi 30 long; with
   the square root off every shape is 7 to 31 percent long. That last number is 23.14's warning, measured on the
   engine's side: Exoside's own quads at mild bends on sculpts are about a tenth shorter than its made-to-order
   law. So today's square root is doing something at mild bends that Exoside also does and its law does not say.
4. **The lowest count comes down only a little.** First sculpt 8,550 to 7,911 with the square root off (Exoside's
   own count 7,175: from 19 percent over to 10), alien tree 7,502 to 6,793 (level with Exoside's 6,807), student C
   7,047 to 6,566 (still 45 percent over). So the square root is NOT what makes the lowest count: 25.9.
5. **The sharp reading fades with b0** (it uses the same number): it shortens 7 to 26 percent of the sides at b0
   10, 5 to 21 at 12, half a percent to 3 with the square root off. On the stand-in it moves the mild bends by 2 to
   5 percent at 12 and by nothing at 21.5.

*The choice, by 25.5.* No value has the guess at mild bends within 5 percent of Exoside's on three of the four
sculpts (b0 10: one of four; 12: two; 14: none, three of them just outside at 5 to 6 percent; 16: one). So the
nearest is taken, by the summed miss over the four sculpts: **12** (0.31; then 10 with 0.33, 14 with 0.44, 16 with
0.51, 21.5 with 0.64). It passes the other two tests (strong bends within 1 percent of b0 10; open ground nearer
Exoside's, a lower lowest count). **Real runs: `--aniso-b0 12 --aniso-turn 21.5`; the same with `--aniso-sharp 0`
(at 12 the sharp reading still matters); and `--aniso-b0 21.5 --aniso-turn 21.5`, the square root off, without the
sharp reading (it does nothing there).** Why these and not 14 or 16: 12 already gives back two thirds of the open
ground for the smallest loss at mild bends, the end of the range shows the whole trade, and the rule fixed
beforehand names them. 14 is the value to try next if David's eye prefers the looser end.

**25.9 What makes the lowest count: one look beyond the brief, on the stand-in only (`floor_why.sh`,
`tools/m_floor_why.py`, `out/floor_why.txt`; no engine run, nothing built).** 25.8 says the square root is not it.
The check of 25.8 points at the reading instead: the engine's smoothing reaches a fixed number of working
triangles, and below about 4,160 typed the working mesh stops getting coarser, so at LOW typed counts the window
is narrower in quads (1.24 quads at 4,160 typed, 0.86 at 2,000, 0.61 at 1,000) and every bend reads sharper per
quad, exactly where the limit turns a reading into absolute quad sizes. Exoside's window is about a quad and a half
at every count (23.12). What-if on the stand-in: the same rule and gradation with the window held at the same
number of quads at every typed count. The lowest count asked over all typed counts from 300 up, with
`--aniso-turn 21.5` at b0 10:

| | Chibi | first sculpt | alien tree | student C | bucket |
|---|---|---|---|---|---|
| the engine's window today (fixed on the mesh) | 5,589, a floor at 2,580 typed | 8,550 at 3,260 | 7,502 at 2,840 | 7,047 at 2,930 | 2,804 at 1,120 |
| the window stated in quads | no floor: 3,492 at 300 typed, still falling | no floor: 6,184 | no floor: 4,855 | no floor: 4,643 | no floor: 1,386 |
| Exoside's own count | 5,948 | 7,175 | 6,807 | 4,540 | 4,657 |

b0 changes the second row by under one percent. **With the window stated in quads the floor is gone on all five
shapes and the count comes down under Exoside's own on four** (student C level with it, 4,643 against 4,540). It
is a what-if on a stand-in, not a result: at 300 typed the window is fourteen times today's smoothing on the same
mesh, and what such a request does to the picture is not known. But it names the cause: **the lowest count comes
from the reading not growing with the quad, not from the rule.** `--size-smooth` stated in quads is already on the
recorded list (22.11); this gives it a reason and a number. Not built, not ordered: it needs a design section and
David's word. One side fact from the same table: today's setting, without any limit, also asks 2,200 to 3,300
quads when 300 are typed (its count never stops falling, but it falls slowly).

**25.10 Part 2, the real runs at equal counts (14:26 to 14:34; `bench.sh`, `bench/progress.txt`, `bench/chosen.txt`,
`probe/`, `out/rows.jsonl`, `out/tables.txt` made by `tools/m_tables.py`).** Three new settings on the five smooth
shapes, on top of the setting to read: `--aniso-b0 12 --aniso-turn 21.5`; the same with `--aniso-sharp 0`; and
`--aniso-b0 21.5 --aniso-turn 21.5` (the square root off). Today's run, the limit's run at b0 10 and Exoside's
result at the shape's count are section 24's own. All fifteen new runs landed within 1.5 percent of the shape's
count, twelve of them at the FIRST typed count, the one the stand-in named (the other three at the second). Every
run finished closed, with no folded quad at the end and no degenerate quad. Typed counts that land on the shape's
count (Chibi / first sculpt / alien tree / student C / bucket): today 4,610 / 5,660 / 4,760 / 4,920 / 4,020; limit
at b0 10: 3,710 / 4,080 / 3,250 / 3,010 / 3,900; at b0 12: 3,930 / 4,710 / 4,210 / 4,180 / 4,050; square root off:
4,170 / 5,030 / 4,860 / 4,690 / 4,250. (The run times in table 7 are not clean: stand-in and picture work ran
beside some of them.)

**First, how far the measure can be trusted: its scatter.** Section 24 kept 22 pairs of runs of ONE setting on one
shape at typed counts a few percent apart, each read against the same Exoside result. Between the two runs of a
pair a class ratio (arrived over Exoside's) differs by 0.025 at the median and by up to 0.17 (the strong class),
and the per-shape distance of 24.6 by 2.1 points at the median and up to 7.2. So a difference of three or four
points in the distance, or of a few hundredths in one class on one shape, is scatter. Trends that hold on every
shape are not.

**The side that arrived, engine over Exoside** (1.00 = equal; Chibi / first sculpt / alien tree / student C /
bucket):

| | today | limit, b0 10 (24) | **limit, b0 12** | **limit, square root off** | limit, b0 12, sharp 0 |
|---|---|---|---|---|---|
| mild bends (20 to 40 degrees per quad) | 1.17 / 0.98 / 0.97 / 0.94 / 0.91 | 1.12 / 0.89 / 0.92 / 0.91 / 0.89 | 1.16 / 0.94 / 0.96 / 0.99 / 0.97 | 1.23 / 1.02 / 1.00 / 1.13 / 0.99 | 1.18 / 0.94 / 0.95 / 0.97 / 0.90 |
| medium bends (40 to 80) | 1.37 / 1.25 / 1.13 / 1.05 / 1.00 | 1.19 / 1.04 / 1.04 / 1.05 / 1.06 | 1.14 / 1.12 / 1.03 / 1.06 / 0.95 | 1.14 / 1.05 / 1.02 / 1.11 / 0.94 | 1.15 / 1.05 / 1.09 / 1.10 / 0.93 |
| strong bends (80 to 200) | 1.46 / 1.34 / 1.39 / 1.27 / 0.86 | 1.21 / 1.05 / 1.22 / 1.14 / 0.75 | 1.26 / 1.04 / 1.14 / 1.12 / 0.66 | 1.22 / 1.04 / 1.02 / 1.14 / 0.75 | 1.23 / 1.17 / 1.19 / 1.15 / 0.75 |
| the distance of 24.6, per shape | 33.0 / 20.6 / 18.6 / 12.7 / 7.8 | 17.4 / 6.7 / 11.4 / 9.5 / 14.2 | 18.8 / 7.3 / 6.9 / 6.4 / 13.9 | 19.7 / 3.7 / 1.4 / 12.4 / 10.7 | 18.7 / 9.4 / 10.9 / 9.1 / 13.8 |
| **the distance, median of the five** (24's closest, the limit at b0 10 with sharp 0: 8.4) | 18.6 | 11.4 | **7.3** | 10.7 | 10.9 |
| rings beside a strong bend, median of the five (Exoside 4.77) | 3.38 | 4.17 | 4.20 | 4.34 | 4.33 |
| **OPEN GROUND, new line: the quad size on flat ground over Exoside's** | 0.96 / 1.01 / 0.93 / 1.17 / 1.04 | 1.04 / 1.13 / 1.13 / 1.05 / 1.05 | 1.00 / 1.07 / 1.03 / 1.08 / 1.05 | 0.99 / 1.04 / 1.04 / 1.09 / 1.04 | 1.02 / 1.08 / 1.09 / 1.15 / 1.05 |
| the same over today's | 1.00 | 1.08 / 1.12 / 1.22 / 0.90 / 1.01 | 1.05 / 1.07 / 1.11 / 0.93 / 1.01 | 1.03 / 1.03 / 1.12 / 0.93 / 1.00 | 1.06 / 1.07 / 1.18 / 0.98 / 1.00 |
| count asked per typed quad | 1.27 / 1.59 / 1.60 / 1.49 / 1.17 | 1.60 / 2.14 / 2.32 / 2.35 / 1.21 | 1.51 / 1.93 / 1.77 / 1.70 / 1.15 | 1.42 / 1.77 / 1.58 / 1.54 / 1.10 | 1.58 / 2.02 / 1.99 / 1.82 / 1.18 |
| quads thinner than 2 to 1, percent (Exoside 18 / 16 / 17 / 17 / 7) | 4 / 6 / 8 / 6 / 6 | 13 / 12 / 11 / 15 / 8 | 13 / 11 / 10 / 12 / 9 | 14 / 12 / 13 / 13 / 9 | 14 / 14 / 10 / 12 / 9 |

**THE LOWEST COUNT, the second new line** (`floor.sh`, `out/floors.txt`, 14:34 to 14:52: three real runs per shape
and setting, at the typed count where the stand-in puts the lowest count and at 0.75 and 1.33 times it; today's
setting at 300 and 1,000 typed). The lowest count MADE of the three, then that count over the count Exoside makes
at its own settings:

| | Chibi | first sculpt | alien tree | student C | bucket |
|---|---|---|---|---|---|
| Exoside's own count | 5,948 | 7,175 | 6,807 | 4,540 | 4,657 |
| today (no limit) | no lowest count: 2,182 at 300 typed | 3,159 at 300 | 2,961 at 300 | 2,868 at 300 | 1,406 at 300 |
| limit, b0 10 | 5,559 = 0.93 | 8,607 = 1.20 | 7,470 = 1.10 | 6,825 = 1.50 | 2,567 = 0.55 |
| limit, b0 12 | 5,584 = 0.94 | 8,031 = 1.12 | 6,885 = 1.01 | 6,866 = 1.51 | 2,481 = 0.53 |
| limit, square root off | 5,462 = 0.92 | 7,727 = 1.08 | 6,420 = 0.94 | 6,744 = 1.49 | 2,290 = 0.49 |
| the stand-in's lowest count asked, b0 10 / 12 / off | 5,589 / 5,495 / 5,416 | 8,550 / 8,210 / 7,911 | 7,502 / 7,147 / 6,793 | 7,047 / 6,820 / 6,566 | 2,804 / 2,639 / 2,470 |

The real runs agree with the stand-in inside the scatter of 25.8 (made over aimed 0.95 to 1.04). With three runs
the lowest is not always bracketed (on the Chibi at b0 12, student C at b0 12 and the bucket with the square root
off it lies at the lowest typed count tried), which the same scatter explains: the counts the passes AIMED at have
their lowest in the middle. On the Chibi at about 2,000 typed, with the limit, one or two quads stay folded at
the end (the only folds in this section, at a count nobody would type on purpose).

**The whole-shape ruler** (`after.sh`, `out/ruler_table.txt`; today, limit at b0 10, b0 12, square root off, b0 12
with sharp 0, Exoside in brackets):

| shape | detail lost | loops off form | corner error | poles |
|---|---|---|---|---|
| Chibi | 0.31, 0.32, 0.31, 0.33, 0.32 (0.27) | 8.0, 9.0, 9.2, 9.4, 9.1 (7.0) | 2.3, 3.4, 3.1, 3.1, 3.4 (7.2) | 56, 54, 54, 54, 54 (79) |
| first sculpt | 0.33, 0.36, 0.36, 0.35, 0.36 (0.33) | 15.5, 15.5, 16.0, 16.2, 16.2 (13.3) | 4.6, 5.7, 6.0, 5.4, 6.3 (8.5) | 120, 110, 118, 124, 108 (317) |
| alien tree | 0.35, 0.36, 0.37, 0.37, 0.37 (0.37) | 13.2, 13.5, 13.3, 13.4, 13.5 (11.4) | 4.4, 5.1, 4.8, 4.6, 5.0 (8.3) | 130, 120, 130, 136, 126 (228) |
| bucket | 0.27, 0.27, 0.27, 0.29, 0.28 (0.31) | 11.0, 10.9, 11.2, 11.9, 11.9 (12.2) | 3.8, 4.1, 4.3, 4.8, 4.6 (9.6) | 60, 56, 60, 64, 56 (68) |

**Read plainly:**

1. **Does the looser rule give back the open ground? Yes, about half of it at b0 12 and most of it with the square
   root off.** On the three shapes that paid for the limit (Chibi, first sculpt, alien tree) the quads on flat
   ground were 8, 12 and 22 percent larger than today's; they are 5, 7 and 11 at b0 12 and 3, 3 and 12 with the
   square root off. Against Exoside's own open ground: 4, 13 and 13 percent larger at b0 10; 0, 7 and 3 at b0 12;
   1 smaller, 4 and 4 larger with the square root off.
2. **Does it lower the lowest count? A little, and it does not remove it.** First sculpt 8,607 to 8,031 to 7,727
   (Exoside's own 7,175: from 20 percent over to 12 to 8); alien tree 7,470 to 6,885 to 6,420 (level with
   Exoside's 6,807, then under it); student C and the Chibi do not move (student C stays half as many again as
   Exoside's own); the bucket was never the problem. What makes the lowest count is the reading, 25.9, not this
   number.
3. **What does it cost at the bends? At strong and medium bends, nothing that can be measured.** The quads at
   strong bends on the four sculpts are 4 to 26 percent longer than Exoside's at b0 12 and 2 to 22 with the
   square root off, as with b0 10 (5 to 22) and against 27 to 46 today; the rings beside a strong bend are 4.20
   and 4.34 against 4.17 (Exoside 4.77). **At mild bends the quads get longer, as they were meant to:** from 8 to
   11 percent SHORTER than Exoside's on four shapes to 1 to 6 percent shorter at b0 12, and level (within 2
   percent) on three shapes with the square root off. The price is on the two shapes at the ends: the Chibi's mild
   bends, already 12 percent longer than Exoside's, go to 16 and then 23 percent longer; student C's go to 1
   percent short and then 13 percent long.
4. **Which setting is now closest to Exoside? `--aniso-b0 12 --aniso-turn 21.5`, without the sharp reading, by the
   measure fixed in 24.6 (7.3; today 18.6), with its open ground within 0 to 8 percent of Exoside's.** Said with
   its limits: the limit settings (7.3, 8.4, 10.7, 10.9, 11.4) all lie inside one scatter of each other, so "b0 12
   is closest" is a lean, not a finding; what IS outside the scatter is every limit setting against today's, and
   the open ground and mild bends moving the same way on every shape. With the square root off the first sculpt
   and the alien tree are the closest any setting has been (3.7 and 1.4), and the Chibi and student C are not.
5. **The sharp reading stops paying at b0 12** (10.9 with it, 7.3 without; open ground worse with it on four
   shapes). At b0 10 it helped (8.4 against 11.4). Both differences are inside the scatter; nothing here argues
   for carrying `--aniso-sharp 0` along with a looser square root.
6. **The whole-shape ruler does not see the looser rule:** detail lost is level (within 0.01 to 0.02), corner error
   level, loops up to a degree further off the form with the square root off on three shapes. As in 22.10 and
   24.11 it averages the whole shape.
7. **Two things to hold.** On the first sculpt at b0 12 one single quad is 48 to 1 (20 to 1 with the square root
   off, 16 to 1 with the sharp reading; nothing folded, nothing degenerate): there is still no smallest side in
   this branch (24.4). And the stand-in's GUESS of what arrives at mild bends was off: 3 to 11 points either way at
   b0 12, and 8 to 11 points too long on four shapes with the square root off (there the mild quads arrive 2 to 7
   percent SHORTER than asked on four shapes, where at b0 10 they arrived within 5 percent of asked): the stand-in
   is right about the request and the count, not about delivery.

**25.11 Part 3, the windows, chosen by a measure (`windows.sh`, `tools/m_windows.py`, `look.sh`, `cand.sh`;
`out/windows_old.txt`, `out/windows_chibi.txt`, `out/windows_firstsculpt.txt`, `out/windows_alientree.txt`,
`out/windows_chosen.txt`; `windows.conf`).**

*The measure of 25.6 failed its own test, and that is said.* Quads seen in the window, largest over smallest over
the five results of 24.12: the eye socket, where David could pick, 1.08; the neck 1.23 and the lobe 1.09, where he
could not. So that number does not say what his eye can tell, and it was not used to choose.

*A second measure, set on those same three windows (one he could pick on, two he could not: three data points, a
guess, not a result).* From the probe's record of each result, over the quads seen in a window: the sides seen at a
strong one-way bend ("rim": a hollow's rim or a crease), the quads seen that are flat both ways ("open"), and the
window's width in quads. What sets the eye window apart is not how much the results differ in it but what it
shows: **a rim with open ground round it, most of it in view.** Exoside's result in the eye window: 93 rim sides,
a quarter of the quads open, 19 quads wide. The neck: 35 rim sides, a sixth open. The lobe: 28 rim sides in 1,163
quads, 6 percent open, 31 quads wide. The rule taken from that: at least 60 rim sides, at least a fifth open, the
window filled and at most 26 quads wide. A scan (windows on a grid, four views) then ranks what passes by how far
the five results differ in the side at the rim and on open ground.

*What the scan says.* On the Chibi, windows 19 and 14 quads wide: the ONLY places that pass are the two eye sockets,
from the front and from the side of the head (the socket wraps round the head's corner). The mouth dimple (35 rim
sides), the neck (35) and the arch between the legs (1) do not: the Chibi has no other hollow with open ground
round it. On the first sculpt and the alien tree NO window passes at any setting of the two numbers: they are
lumps all over, with almost no flat ground (the first sculpt's lobe: 6 percent). For them the windows with the
most rim seen at 14 quads wide were listed, and Exoside's result ALONE was looked at through each to see that the
window is readable (the first sculpt's crown seen end-on is not; its side view is).

*The six windows kept* (yaw, then the window's centre and width in units of the sculpt's height; quads wide; rim
sides seen in Exoside's result; how far the five results of the page differ in the side at the rim, and on open
ground, largest over smallest):

| window | camera | quads wide | rim sides | rows | ground |
|---|---|---|---|---|---|
| Chibi, the eye socket on the left, from the front (24.12's window, the one he could pick on) | 0, -0.17, 0.10, 0.30 | 19 | 93 | 1.35 | 1.11 |
| Chibi, the eye socket on the right, from the front | 0, 0.17, 0.10, 0.30 | 19 | 96 | 1.27 | 1.10 |
| Chibi, an eye socket seen from the side of the head | 90, -0.073, 0.090, 0.30 | 19 | 72 | 1.43 | 1.10 |
| first sculpt, the spikes at the top, from the side | 90, 0.068, 0.391, 0.168 | 14 | 48 | 1.36 | 1.54 |
| first sculpt, a pit and the fold under the middle lobe | 0, -0.009, 0.111, 0.168 | 14 | 26 | 1.80 | 1.17 |
| alien tree, a knob and a pit on the trunk | 90, 0.100, 0.204, 0.213 | 14 | 46 | 1.47 | 1.12 |

The spikes are also the window in which the five results differ most in plain quads seen (1.96 times). The last
three windows do not "show a rim on open ground" by the rule: they are the best the two sculpts have, and whether
David can pick on them is part of what the page will tell.

**25.12 The blind page (`sheet.sh render`, `letter`, `page`; `tools/m_letters.py`; section 24's `t_closeup.py` and
`t_pickpage.py`).** Six windows, five results each at the shape's one count through one fixed camera per window
(set from the sculpt's own box): Exoside, today, the limit at 21.5 with b0 10, with b0 12, and with the square
root off (b0 12 with the sharp reading was left out: 25.10 point 5). Thirty pictures of 1,200 pixels, wire on a
grey surface, one line weight. Shuffled per window by the system's random source and lettered A to E:
`BLIND/<window>_<letter>.png`. **David's page is `BLIND/BLIND_MILD_VIEW.html`** (one self-contained page, big
letters, best and worst buttons, a "why" box, "Copy my picks"; made from the lettered pictures only; checked in a
browser: six sections, thirty pictures loaded, and no name of any result anywhere in its text). **Closed until
he has picked: `BLIND/_closed_do_not_open/`**, which holds the key (`BLIND_MILD_KEY.json`), the thirty labelled
pictures, the wide looks and candidate looks of Exoside's results, and Fable's own reading
(`FABLE_READING_CLOSED.md`: part 1 written by letter from the thirty pictures one at a time BEFORE the key was
opened, part 2 with the key). That reading is not repeated in this note or in the handoff, so that nothing David
may read before picking can steer his eye. Only this much here: no picture shows a folded quad or a broken row.

**25.13 The verdict, what is not measured, and what follows.**

- **The question of 25.1, answered.** No single looseness puts the engine on Exoside at mild bends on every shape:
  Exoside's own spread between shapes there is wider than the band the number moves. A little loosening (b0 12)
  gives back about half the open ground and puts the mild bends within 6 percent of Exoside's on four shapes of
  five, the Chibi apart; switching the square root off gives back nearly all the open ground and lands three
  shapes level, with the Chibi and student C 23 and 13 percent too long. In neither case are the strong bends
  or the rings lost. The lowest count comes down by 0 to 14 percent and stays.
- **The setting to read is unchanged.** The candidate to add, David's call with his picks, is now
  `--aniso-turn 21.5 --aniso-b0 12` (in place of 24's `--aniso-turn 21.5 --aniso-sharp 0`); the square root off
  (`--aniso-b0 21.5`) is the alternative if his eye prefers it. Both are typed values. No default was changed.
- **Not measured, and what to hold.** Everything of 24.13 still holds (Exoside brought up on the reference meshes;
  three shapes compared at counts 11 to 58 percent above the bench's). The order among the limit settings is
  inside the measure's scatter. b0 14 and 16 were on the stand-in only. The lowest counts are three runs each.
  25.9 is a what-if on a stand-in. The windows' rule rests on three data points. Nothing was run on student B, the
  Goblin Armor, the coin, the bracket or the corpus, and nothing went through the add-on.
- **What follows, proposed (David's call; a design section first for each; nothing started):**
  1. **His picks on the page:** best and worst letter in each of the six windows, and why.
  2. **`--size-smooth` stated in quads** (25.9): the one thing found here that would let the count come down again
     with the limit on. A design section, then a small opt-in build with its own check; it moves every result that
     uses the sizing, so it is his call.
  3. **Delivery at strong bends**, still the larger loss there (arrived over asked 1.07 to 1.26 at b0 12).
  4. Recorded: a smallest side (the 48 to 1 quad); b0 14 if his eye leans to the looser end; what Fable's closed
     reading proposes, to be read with his picks.

---

## 26. Loops round small round features: at which stage the engine loses them (2026-11-27, from 09:06, iMac, Fable 5.2; engine 402c1fb; measuring and diagnosis only, no cure built)

A side session started from David's main session, one job. David's picks on the second blind page (handoff
2026-11-27, 09:10): he names Exoside at once, in five windows of six, by "circular loops around the ocular cavity"
and "a clear looping of edges and faces around these circular deviations", and he cannot tell the four engine
settings apart. So the gap an eye sees is the DIRECTION of the rows at small round features, not their size.
Sizing is parked. This section asks why the engine's rows do not close round such features and what would make
them. Work folder `ab_harness/work/loops_2026-11-27/` (its `README.md` makes every number again). 26.1 to 26.8 are
the design, written before any shape was built or any run made; the findings follow from 26.9.

**26.1 What I saw in the three real windows before designing** (the labelled pictures of 25.12, one at a time,
full size; the edge flow described before any judging).
- Chibi, left eye socket (about 7 quads wide and 14 tall). Exoside: three to four rows run all the way round the
  rim, a five-way pole outside each top corner where the rings meet the straight grid of the face, a plain grid on
  the floor. Engine: close rows run down the left wall and round the bottom, one pole at the top left corner; over
  the top the forehead's rows run on to the right into the face, and on the right the face's columns pass the
  socket straight. The rows turn part of the way round and do not close.
- First sculpt, the pit (about 2 to 2.5 engine quads wide). Exoside: one ring of quads round the rim, a fan of
  small quads inside, poles where the ring meets the grid. Engine: one even slanted grid straight over it, no pole
  near it; the pit shows as four to six quads shaded darker and lighter.
- Alien tree, the knob (about 5 to 6 quads wide). Exoside: three to four rings round it, a small grid on its top,
  poles outside. Engine: rows cross it at a slant, one pole on its upper left.
- So two things differ, and they may have two causes: the smallest feature is not caught at all, and features
  five to seven quads wide get part of a loop (one pole of the set) and never the whole.

**26.2 What a closed loop costs: a set of eight poles.** Rows that close in rings round a feature on plain ground
need, inside the innermost ring, corners that add up to one whole turn (four three-way poles, as on the top of a
cube), and outside the outermost ring, where the rings meet the straight grid, four five-way poles that take the
turn back. Four and four, net nothing: the feature borrows no pole from the rest of the shape. A grid that runs
straight past needs none. The engine's flow field is a "smoothest field with a pull": every pole costs it
smoothness, so its natural answer is no pole unless something pulls hard enough. A tall or deep feature helps the
pull, because its own roundness (a cap) pays for the three-way poles and its foot for the five-way ones; a shallow
one does not. This is the reading the experiment tests; it is not yet a finding.

**26.3 The stages a row's direction passes through in the engine** (read in `src/quadre_base.h` and metriko;
names as the tables use them).
- S0, the working mesh: the engine's own even triangle mesh of the shape, about 14.6 triangles per asked quad (a
  quad edge is about 2.6 triangle edges), so a feature two quads wide is five triangle edges wide.
- S1, the guide: per triangle the direction the surface bends most (`principalCurvatureDir`), turned into a
  four-way direction and smoothed at two reaches (`--guidance-lo` 4 and `--guidance-hi` 36 mean face areas, about
  0.4 and 1.3 quad edges), the sharp one kept where the bend is clear. Suspect: round a small rim the bend
  direction turns through a full circle, and a four-way direction that turns four times round a ring averages to
  NOTHING once the smoothing reaches across the ring.
- S2, the pull: how strongly the field is held to the guide (`--form 1`), times a confidence that falls where the
  directions inside the smoothing's reach disagree, times a discount for gentle bends (under 20 degrees a quad).
- S3, the solve: one smooth field for the whole shape (`build_guided_field`), then the annealing (eight re-solves
  each at four reaches, the widest 64 face areas, about 1.7 quad edges, "so close pole pairs can meet and
  annihilate"; default on, `--no-anneal`). Suspect: a ring's pole set IS close pole pairs.
- S4, the poles: wherever the solved field has a singular point; nothing places them, nothing counts them.
- S5, the first map (section 21): cannot add or remove a pole.
- S6, the whole numbers (motorcycle graph, quantization, collapse): poles less than about one quad apart can be
  merged when the length between them rounds to zero.
- S7, the last map, extraction, relaxation: no change of layout.

**26.4 The shapes** (`tools/lp_shapes.py`, built in Blender 5.2 LTS by `tools/lp_make.py`): one closed body, a
slab 2 by 2 by 0.7 with its edges rounded at radius 0.2 and its top gently domed (0.06 high, about one degree of
bend per quad), so the ground round the feature is a plain straight grid with the body's own eight poles far
away. ONE feature in the middle of the top. One typed count for every run, 4,200 (just above where the working
mesh stops being finer than 14.6 triangles per quad), so one quad edge q is the same length on every shape and a
feature's width is typed in quads:
- **pit**: round, soft rim, depth 0.4 of its width (walls up to about 50 degrees);
- **knob**: the same pit turned inside out (so pit against knob is the sign alone);
- **socket**: a rounded rectangle like the Chibi's eye, 1.6 times as long as wide, flat floor, depth a quarter of
  its width, walls about 55 degrees; width = its short side;
- **spike**: a cone, 1.5 times as tall as its foot is wide, tip rounded, foot blended; width = the foot.
Each at four widths: **2, 3, 5 and 8 quads** (16 shapes), plus a plain body with no feature (the control, engine
only). Held back for a second round if the first leaves a threshold open: 12 quads wide (pit, socket), and the
socket turned 30 degrees against the body's grid (5 and 8).

**26.5 The runs.** Exoside (`run_exoside.py`, Blender 5.2 LTS, one at a time, Adaptive Size 50, typed 4,200): 16,
and at most 6 more for the held-back shapes: 22 of the 40 allowed. Engine, one at a time: the default
(`--count 4200 --calign`) and the setting to read (`--aniso 1 --size-map --relax-shape own --size-smooth 1.5
--aniso-grade 1.5`, with `QUADRE_SIZE_DUMP`) on all 16 and the control: 34. "The same quad count" is checked, not
searched: every result's quad edge on the open top is measured and each feature's width is restated in THAT
result's own quads; a result more than a tenth off Exoside's in quad edge is run again at a corrected count.

**26.6 What is read, on one ruler for every stage and both tools** (`tools/lp_read.py`, numpy; the feature's
centre, axis and rim are known exactly because the shape was made to order):
- **degrees off the rim**: in a band round the rim, the angle between a direction and the nearer of "along the
  rim" and "across it", 0 to 45. A grid that follows the rim reads near 0; a straight grid past a round rim reads
  22.5. Read for the working mesh's own bend direction (S0), the solved field (after S3), the first map's rows
  (S5) and the result's edges (S7).
- **turns at the rim**: how many quarter turns the field's cross makes against a fixed direction on one walk round
  the rim. 4 = the field closes round the feature; 0 = it runs straight past; in between = partly.
- **poles near the feature**, by kind and place (inside the rim, in the band outside it up to three half-widths):
  the field's (read from the first map's corner angles, an independent check of the turns) and the result's.
- **rings**: rows of the result that close round the feature's axis, counted; and for rows that do not close, the
  largest part of the way round any one row goes.
- **caught**: how much of the feature's depth or height is in the working mesh and in the result.
The first stage at which "turns at the rim" is not 4, or the pole set is gone, is where the loop is lost.

**26.7 The cures on trial, with switches that exist** (three shapes chosen after the first round: the smallest the
engine catches, one in the middle, one large; engine only; no build):
- the guide smoothed too wide: `--guidance-lo 1 --guidance-hi 4` (and 0.25 with 1);
- the pull too weak where the bend is strong: `--form 4`, `--form 16`, `--form 64`, and the gentle-bend discount
  off (`QUADRE_FORM_BEND=0`, an experiment knob in the source);
- poles removed without regard to the feature: `--no-anneal`;
- the working mesh too coarse at the feature: a higher typed count on the same shape with the feature's width in
  quads kept, if S0 reads coarse (no direct switch exists; noted as not testable otherwise);
- all of the above together, as the upper reading of what the field stage can give with no new code.
About 20 engine runs.

**26.8 What each outcome would mean, fixed beforehand.**
- S0 fails (the feature is not in the working mesh, or its bend directions there are far off the rim): lost before
  the field; the cure is a working mesh finer at features, a stage 1 change.
- S0 holds, the solved field does not turn (turns near 0, degrees off the rim near 22), and a switch of 26.7 brings
  the turns: lost in that part of the field stage, and the cure is that part with the right number (guide reach,
  pull strength, annealing), an opt-in number change with a bench of its own.
- No switch brings the turns: the field stage as built cannot buy the pole set; the cure is a field stage that
  places the set on purpose (poles that answer to features: 21.7 item 4, and the prescribed-cone solve of F2b that
  exists for hard edges). Large.
- The field turns and has the set, the result has not: lost in the whole numbers; the cure is a whole-number stage
  that keeps a quad between a feature's poles.
- The result has the set and the rings: then the gap is the count and spacing of the rings, which is sizing again.
- A diagnostic dump of the guide (S1 and S2 per triangle) is ordered from Opus 5.5 only if the switches leave the
  stage ambiguous; it is the only engine code this section may add.
What would count as "Exoside's rule looks like one the engine could follow": the same pole set at the same places
(in half-widths) for every kind and size above one threshold width, and a ring count that goes with the width.

**26.9 What was built and run** (09:13 to 09:50 PST; every number below is made again by the folder's `README.md`).
The shapes as designed, 152,000 to 221,000 triangles each, closed, no fold between two triangles over 20 degrees
(the cells at the feature are cut finer for that, so neither tool's hard-edge detector sees anything; the engine's
logs say "features: 0 edges" on every run). First round: the plain body and 16 shapes. Second round: the pit moved
6 quads off the middle, the socket turned 30 degrees (5 and 8), the pit and the socket at 12, a knob at 7.
**Exoside: 34 calls of the 40 allowed, 20 results.** It refused the knob at 8 and the spike at 2 at every count
tried (4,100 to 4,600, and on a second lattice), and the turned socket at 5, with its own "Remeshing Failed"; the
plain body and the socket at 2 came at 4,250 and 4,100 typed. **Engine: 104 runs** on the made shapes (two settings
on 23 shapes, 58 cure trials) and 12 on three real shapes, all finished, none folded. Quad edge on the open top:
Exoside 0.99 to 1.09 of the nominal quad, the engine 0.98 to 1.04, so no run was typed again; every width, read in
the result's own quads, lands within 0.5 of the nominal one (Exoside's turned socket: 7.4 for 8). One correction to 26.5: the setting to read
makes 4,400 to 4,770 quads for 4,200 typed, the default 4,090 to 4,380, Exoside 3,550 to 4,470.

**26.10 The first thing seen: Exoside's loops are often ONE row that winds round, not closed rings.** On the pit
5 quads wide one row starts at a five-way pole on the rim, goes round the pit four times, stepping inward, and
ends at a three-way pole inside (picture `pics/LOOPS_1_THE_DIFFERENCE.png`). So "rings" are counted as **wraps:
whole turns that rows make round the feature, closed rings and spiral turns alike**, beside the pole set.

**26.11 The results** (`out/tables.txt`, table 1; "set" = how many of the four three-way poles a loop needs are
enclosed by rows, 4 = the full set; "wraps" as above; "missed" = the share of the feature's volume that is not in
the result; the engine's two settings give the same set everywhere, the setting to read is shown):

| feature | width in quads | Exoside: set / wraps / missed | engine today: set / wraps / missed |
|---|---|---|---|
| pit | 2 | 4 / 0 / 23 % | 0 / 0 / 58 % |
| pit | 3 | 4 / 2 / 6 % | 1 / 0 / 26 % |
| pit | 5 | 4 / 10 / 2 % | 2 / 0 / 7 % |
| pit | 8 | 4 / 10 / 3 % | 4 / 4 / 2 % |
| pit | 12 | 4 / 10 / 2 % | 4 / 5 / 1 % |
| knob | 2 | 4 / 0 / 18 % | 0 / 0 / 56 % |
| knob | 3 | 4 / 2 / 7 % | 1 / 0 / 20 % |
| knob | 5 | 4 / 10 / 2 % | 2 / 0 / 7 % |
| knob | 7 | 4 / 10 / 2 % | 4 / 3 / 3 % |
| knob | 8 | refused | 4 / 3 / 2 % |
| socket | 2 | 2 / 0 / 30 % | 0 / 0 / 29 % |
| socket | 3 | 4 / 3 / 9 % | 0 / 0 / 20 % |
| socket | 5 | 4 / 7 / 3 % | 0 / 0 / 9 % |
| socket | 8 | 4 / 13 / 1 % | 4 / 2 / 1 % |
| socket | 12 | 4 / 9 / 1 % | 4 / 4 / 1 % |
| socket turned 30 degrees | 5 | refused | 0 / 0 / 8 % |
| socket turned 30 degrees | 8 | 4 / 9 / 1 % | 4 / 2 / 1 % |
| spike | 2 | refused | 3 / 2 / 16 % |
| spike | 3 | 4 / 10 / 3 % | 4 / 4 / 7 % |
| spike | 5 | 4 / 14 / 1 % | 4 / 7 / 3 % |
| spike | 8 | 4 / 18 / 1 % | 4 / 12 / 3 % |

(With the default in place of the setting to read the engine misses more of a small feature: pit 66, 28, 10 and
4 percent at 2, 3, 5 and 8; socket 40, 39, 16 and 3.)

**26.12 Question (b), how it depends on size.**
- **Exoside loops round everything from 2 to 3 quads wide.** The full set of four is there at 2 quads on the pit
  and the knob (crowded: nine or ten poles inside a pit two quads wide, and a fifth of the feature missed), at 3
  on the socket and the spike. From 5 quads up its rows go round about ten times.
- **The engine: nothing at 2 quads, a quarter of the set at 3, half at 5, the full set from about 7 to 8.** The
  socket is worse: nothing at all up to 5 quads, the full set at 8. The spike is better: three of four at 2, the
  full set from 3 (a tall feature pays for its own poles, as 26.2 expected).
- **Where the engine "does not catch the feature at all": 2 quads wide** (more than half of a pit or knob is not in
  the result; Exoside loses a fifth). At 3 quads it loses a quarter where Exoside loses 6 percent. The cause is the
  layout, not the working mesh: the working mesh holds 89 percent of the 2-quad pit (table 2, "S0 miss"), and a
  straight grid of quads one wide cannot hold a pit two wide.
- **Half a set is what the real windows showed:** two three-way and two five-way poles turn the rows half way
  round, the picture of the Chibi's socket and of the alien tree's knob in 26.1.

**26.13 Question (a), the stage: the flow field, and nothing after it.** Table 2, the pit (the knob reads the
same within a degree or two; the socket's straight sides make "degrees off the rim" blunt, see 26.19):

| | 2 quads | 3 | 5 | 8 |
|---|---|---|---|---|
| S0, the feature missing from the working mesh | 11 % | 6 % | 2 % | 1 % |
| S0, the working mesh's own bend direction, degrees off the rim (22.5 = no relation) | 8 | 7 | 6 | 5 |
| the solved flow field, degrees off the rim | 22 | 20 | 15 | 6 |
| the first map's rows | 21 | 20 | 17 | 8 |
| the result's edges (the setting to read) | 16 | 20 | 18 | 10 |
| quarter turns the field makes on a walk round the wall (4 = it closes round the pit) | 0 | 1 | 2 | 4 |

- **The working mesh offers the right directions at every size, 2 quads included** (5 triangle edges across, the
  bend direction 8 degrees off the rim). S0 holds. The candidate "a working mesh too coarse at the feature" is out.
- **The solved flow field does not follow them** below 8 quads: at 2 and 3 quads it is a straight grid past the
  feature. This is the first stage at which a loop is no longer possible.
- **Everything after the field keeps what it is handed.** In 78 of the 80 runs that have a dump the result has
  exactly the field's poles near the feature, three-way and five-way, and the same set (in the two others a pole sits a fraction of a quad to the other side of the outline or of the
  zone's edge; no pole is gained or lost). The first map's corner sums are whole quarter turns to a
  millionth, so it cannot have lost one. The whole numbers lost nothing. One exception of another kind: on the
  socket turned 30 degrees at 5 quads the field leans to the socket (8 degrees off) with no pole, and the first
  map does not follow a field that turns without poles (17 degrees, the result 27); one shape, recorded.
- **Inside the field stage, the engine's own log names the step.** Before its annealing the field has the body's 8
  poles plus the feature's full set of 8 on 11 of the 16 first-round shapes; after it on 6. Poles before the
  annealing and after, 16 = the full set: pit 12 / 8, 14 / 10, 16 / 12, 16 / 16 (at 2, 3, 5, 8 quads); knob 10 / 8,
  16 / 10, 16 / 12, 16 / 16; socket 8 / 8, 8 / 8, 16 / 8, 16 / 16; spike 16 / 14, 16 / 16, 16 / 16, 16 / 16. Picture:
  `pics/LOOPS_2_THE_STAGE.png`. So two things, in this order of size: at 3 to 5 quads the linear solve HAS the set
  and the annealing cancels it; at 2 quads (and the socket at 3) the linear solve never had it.

**26.14 Question (d), the cures on trial, with switches that exist** (`cures.sh`; table 4; the setting to read plus
ONE change; the set in the RESULT, 4 = the loop is back; annealing left on unless said):

| | pit 2 | pit 3 | pit 5 | socket 3 | socket 5 | knob 2 | knob 3 | knob 5 | socket 2 | spike 2 |
|---|---|---|---|---|---|---|---|---|---|---|
| today (pull 1) | 0 | 1 | 2 | 0 | 0 | 0 | 1 | 2 | 0 | 3 |
| the pull off (`--form 0`) | 0 | 0 | 0 | 0 | 0 | | | | | |
| the guide smoothed over a quarter of the reach | 0 | 1 | 2 | 0 | 0 | | | | | |
| the discount for gentle bends off | 1 | 1 | 4 | 0 | 0 | | | | | |
| a shorter annealing (1 re-solve in place of 8) | 0 | 1 | 4 | 0 | 0 | | | | | |
| no annealing (`--no-anneal`) | 2 | 3 | 4 | 0 | 4 (no room for a ring) | 1 | 4 | 4 | 0 | 4 |
| the pull 4 times as stiff (`--form 4`) | 1 | 3 | 4 | 0 | 4 | | | | | |
| the pull 16 times as stiff (`--form 16`) | 3 | 4 | 4 | 2 | 4 | 2 | 4 | 4 | 2 | 4 |
| the pull 64 times as stiff | 4 | 4 | 4 | 4 | 4 | | | | | |
| reach, pull 16, discount off, no annealing, together | 4 | 4 | 4 | 4 | 4 | | | | | |

- **The pull to the form is what buys the set** (off: none anywhere), **and it is too weak for small features.**
  Each time it is made four times as stiff, a pit about a third narrower gets its loop: the full set from 8 quads
  at pull 1, from 5 at pull 4, from 3 at pull 16, from 2 at pull 64. The socket lags one step (from 5 quads at
  pull 4 and at 16, from 3 at 64). With the pull at 16 the annealing can stay on.
- **The annealing is the second lever:** without it the set is back at 5 quads and mostly at 3. It is weaker than
  the pull, and it leaves stray poles (below).
- **The guide's smoothing is NOT the cause** (a quarter of the reach changes nothing), against what 26.3 suspected.
- The pull at 16 does no harm to what already loops: the pit at 8 goes from 4 wraps to 6 and its edges from 10
  degrees off the rim to 7, the socket at 8 from 2 wraps to 5 and from 5 degrees to 3. On the spike at 5 the
  closed rings become one spiral.
- "All together" gives the set everywhere, and its rings run far out as Exoside's do (20 and 14 wraps on the pit
  and the socket at 5), but with 4 to 8 stray poles elsewhere on three shapes of five. Not a candidate as it is.

**26.15 Question (c), what Exoside does.**
- **Inside: four three-way poles, always**, from 2 to 3 quads wide: on the lower wall of a pit or a knob (0.6 to
  0.9 of the half-width in from the outline), at the corners of a socket's floor, just under a spike's tip.
- **Outside: its five-way poles are NOT at the rim. They sit 5 to 9 quads out on the open ground** (pit 5.3 to 9.3
  quads beyond the outline at 3, 5, 8 and 12 quads wide, knob 6.7 to 8.7, socket 6.2 to 8.6 at 3 to 8 quads, spike
  6.4 to 9.6), and the same for the socket turned 30 degrees (6.9), whose rings stay turned with it. So about ten
  rows fit round a feature. **The distance answers to the surroundings, it is not one number:** on this body the
  poles land at the same place whatever the feature's width (10 to 12.6 quads from the middle of a top that is 15
  quads to each side, so the wider the pit the nearer its rim); the socket at 12, which leaves little open top,
  has them 2.5 to 4.4 quads out; with the pit moved 6 quads off the middle they spread from 0.6 to 6 quads out.
  The plain body has no pole on its open top at all, so these poles are the feature's.
- **At 3 to 5 quads wide one five-way pole sits on the rim and a row spirals** (pit, knob, spike), the other three
  far out.
- **The engine, where it loops, puts all four five-way poles ON the rim** (within about one quad of the outline;
  at the spike's foot), so only 2 to 5 rows fit round a pit, a knob or a socket (the setting to read; the default 0 to 4) where Exoside has about 10, and
  they sit on the wall: the ground outside is a straight grid up to the rim (`pics/LOOPS_1_THE_DIFFERENCE.png`,
  the socket).
- **A rule the engine could follow?** The inside half, yes: it is what the engine's own field does once the pull is
  stiff enough. The outside half is a second, separate gap: a field that keeps turning round a feature over flat
  ground where nothing bends. The engine does this only with the gentle-bend discount off (then its rings run out
  too), which is the switch that guards against noise poles on lumpy shapes. Not solved here.

**26.16 The finding checked on real shapes** (`real.sh`; the setting to read plus one change, at yesterday's typed
counts; four of yesterday's windows through yesterday's cameras; picture `pics/LOOPS_4_REAL_SHAPES.png`).
Poles in the result at one quad count per shape:

| | Exoside | engine today | pull 4 | pull 16 | no annealing | pull 16, no annealing |
|---|---|---|---|---|---|---|
| Chibi (5,600 to 6,000 quads) | 79 | 56 | 62 | 62 | 60 | 66 |
| first sculpt (8,700 to 9,400) | 317 | 120 | 249 | 337 | 232 | 365 |
| alien tree (7,500 to 7,800) | 228 | 130 | 190 | 270 | 182 | 304 |

(The engine's field before its annealing, today: 60, 232 and 182 poles.) Exoside spends two to three times the
poles the engine does on a sculpt with many small features; the pull at 16 brings the engine to Exoside's number,
and a pull between 4 and 16 would land on it. What I see in the windows with the pull at 16, one picture at a
time, the edge flow first:
- Chibi, left eye socket: rows now run down the left wall, over the top, down the right wall and round the bottom,
  three close rows on every side, a pole outside each top corner; the face's grid to the right stays straight.
  This is Exoside's layout; today's has no rows on the right wall.
- First sculpt, the pit: a ring of eight quads round the pit and a small cap of quads at its bottom, poles where
  the ring meets the grid. The pit is caught, as in Exoside's picture. With no annealing alone it is NOT: a
  slanted grid with one bent row.
- First sculpt, the spikes: rows go round each spike up to its tip, ring fans in the pits at their feet; the dome
  between has larger and less even quads. Exoside's kind of layout, and its kind of cost.
- Alien tree: the rows into the pit close in four to five thin rings; the knob still has rows crossing it at a
  slant with one pole on its upper left, hardly changed; the ground between has larger, less even quads.
One run each, no ruler, nothing blind: this says the stage found on the made shapes is the stage on real ones, and
that the cure moves real pictures. It does not say the result is better.

**26.17 The verdict.**
- **(a) The loops are lost in the flow field's stage, between the surface's own bend directions (which the
  working mesh has, at every size) and the solved field. Nothing after the field loses a pole.** Sure of this: read
  on 22 shapes, and confirmed by intervention (changing only the field's stage brings the loops back in the
  result). Inside the stage: the pull to the form is too weak for features under about 8 quads, and the annealing
  cancels the sets the pull did win at 3 to 5 quads.
- **(b)** Exoside loops from 2 to 3 quads wide; the engine from about 8, half way at 5, a quarter at 3, nothing at
  2, where it also loses more than half of the feature.
- **(c)** Exoside: four three-way poles inside, the five-way poles 5 to 9 quads out, so about ten rows go round,
  often as a spiral. The engine from 8 quads: the same four inside, the five-way poles on the rim, 2 to 5 rows (the default 0 to 4).
- **(d) What brings the loops back is a number on a switch that exists: `--form` above 1.** No build is needed to
  try it. A second lever, also existing, is `--no-anneal`; a better annealing (one that leaves alone what the pull
  asked for) would be a small build and is not needed first.
- Outcome by 26.8: the second case, "a switch brings the turns: the cure is that part with the right number".

**26.18 Proposed, nothing started (David's word for each; a design section first).**
1. **A bench of the pull, with pictures for David's eye.** `--form` at 4, 8 and 16 beside today's 1, with and
   without the annealing, on the five smooth bench shapes at equal counts, the whole-shape ruler, the corpus of 60,
   and the two controls that guard the other side: the gently lumpy ball (the reason the pull is 1 and has a
   discount: stage 1 notes) and the hard-edged parts, with the Subdivision Surface measure of 26.20 as a column. Then a blind page: the windows he has already judged, today
   against the stiffer pull, Exoside among them. No engine code. About one session. What it would change if it
   became the setting: two to three times the poles on sculpts, loops round features from 3 quads up, larger and
   less even quads on open ground at the same count, and a risk of stray poles on lumpy shapes, which the bench is
   there to measure.
2. **If the bench says the annealing costs loops that the pull alone does not win back: an annealing that respects
   the pull** (it smooths only where the surface has no clear direction, or starts from a shorter reach). A small
   opt-in build in `build_guided_field`, about 30 lines, its own design section, results byte-identical without the
   switch.
3. **Recorded, not next: the outside half of Exoside's layout** (rings that run 5 to 9 quads out over open ground).
   It needs a rule for how far a feature owns the ground round it; the discount-off trial shows the engine's field
   can do it and what it costs.
The sizing work of sections 22 to 25 stays parked as it was.

**26.19 Not measured, and what to hold.**
- The made shapes have a straight grid for ground and, but for three, a feature square to it. The turned socket at
  5 quads is the one shape where a later stage (the first map) lost direction too.
- "Degrees off the rim" and "turns" are blunt on the socket: its straight sides lie along a straight grid anyway,
  and the turn count jumps at its tight inner corners. The pole set is the reading to trust there.
- Exoside refused three shapes; its spike at 2 quads and knob at 8 are not known.
- The poles before the annealing are counted on the whole shape from the engine's log, and seen per feature only
  in the runs made with the annealing off (the same linear solve).
- Nothing of 26.16 was put on the ruler or judged blind, and the stiffer pull was not run on the bucket, student
  C, the bracket, the Goblin Armor, the lumpy ball or the corpus. Hard edges were kept out on purpose.
- No engine code was added: the diagnostic dump of the guide that 26.8 allowed was not needed, because the
  switches left no ambiguity. Engine HEAD 402c1fb, tree clean, no default changed, the add-on not touched.
- The size dumps and working meshes (about 2.2 GB) are in the session's scratch folder; `round1.sh`, `round2.sh`
  and `cures.sh` make them again in about 20 minutes.

**26.20 David's own test, added at the end: the shape held under Subdivision Surface** (`subd.sh`, `tools/lp_subd.py`,
`out/subd.txt`). His reason for the loops, recorded by the main session at 09:15 on 11-27 while this session ran:
"those loops better support the original shapes better under subdivision um, than the ones that we're currently
building." So each result was put through Blender's own Subdivision Surface modifier at level 2 and read again.
The share of a made feature that is NOT in the surface, as extracted and then after level 2 (percent):

| feature, width | Exoside | engine today | engine, pull 16 | engine, no annealing |
|---|---|---|---|---|
| pit, 2 quads | 23 then 34 | 58 then 66 | 20 then 33 | 25 then 41 |
| pit, 3 | 6 then 10 | 26 then 36 | 8 then 14 | 12 then 21 |
| pit, 5 | 2 then 4 | 7 then 13 | 4 then 8 | 5 then 10 |
| pit, 8 | 3 then 4 | 2 then 5 | 2 then 5 | |
| knob, 2 | 18 then 28 | 56 then 64 | 24 then 36 | 44 then 54 |
| knob, 3 | 7 then 11 | 20 then 33 | 6 then 11 | 8 then 14 |
| knob, 5 | 2 then 3 | 7 then 13 | 6 then 10 | 6 then 10 |
| socket, 2 | 30 then 39 | 29 then 41 | 29 then 38 | 27 then 40 |
| socket, 3 | 9 then 12 | 20 then 28 | 13 then 20 | 19 then 28 |
| socket, 5 | 3 then 4 | 9 then 14 | 3 then 5 | 5 then 9 |
| socket, 8 | 1 then 2 | 1 then 3 | 1 then 2 | |
| spike, 2 | refused | 16 then 24 | 11 then 19 | 11 then 18 |
| spike, 5 | 1 then 2 | 3 then 6 | 6 then 10 | |

On the three real shapes: the distance from the ORIGINAL's points to the result's surface after level 2, in percent
of one quad edge of that result (the worst hundredth of the points, which is where small features are; the means
are level at 4 to 6 percent for every result):

| | Exoside | engine today | pull 4 | pull 16 | no annealing | pull 16, no annealing |
|---|---|---|---|---|---|---|
| Chibi | 13.8 | 23.7 | 19.6 | 17.0 | 17.8 | 41.2 |
| first sculpt | 21.6 | 27.5 | 24.4 | 23.0 | 24.6 | 23.5 |
| alien tree | 21.2 | 20.9 | 19.1 | 19.0 | 19.3 | 18.9 |

- **His reason holds, by number.** Under subdivision today's engine loses two to three times as much of a small
  feature as Exoside does (a pit 3 quads wide: 36 percent against 10; 5 quads: 13 against 4).
- **The stiffer pull closes most of that gap** on the made shapes (pit at 3: 14, knob at 3: 11 for Exoside's 11,
  socket at 5: 5 for Exoside's 4) and moves all three real shapes the right way (the Chibi from 23.7 to 17.0,
  the first sculpt from 27.5 to 23.0, toward Exoside's 13.8 and 21.6; the alien tree was level already).
- **Two warnings in the same tables.** The spike at 5 quads gets WORSE with the pull at 16 (6 to 10 percent: its
  closed rings became a spiral), and the pull at 16 together with no annealing is much worse on the Chibi (41.2).
  And the engine's single worst point is two to three times farther off than Exoside's on every real shape in
  every setting (77 to 97 percent of a quad edge against 30 to 56): a separate fault the pull does not touch.
- One run each; the scatter between two runs of one setting is not known for this measure. It belongs in the bench
  of 26.18 as a column of its own.

**26.21 The same test stated as a distance, at the feature and on the ground beside it, and a picture** (added
10:04, after the main session's message with David's words reached this session; `subd.sh`, `out/subd.txt`, picture
`pics/LOOPS_5_UNDER_SUBDIVISION.png`). How far the surface lies from the original after Subdivision Surface level 2,
in percent of one quad edge, mean and then the worst point (level 1 agrees with level 2 to within half a percent
everywhere; both, and the surface as extracted, are in `out/subd.txt`):

| at the feature | Exoside | engine today | engine, pull 16 |
|---|---|---|---|
| pit, 2 quads | 5.4, worst 12.8 | 10.9, worst 45.4 | 6.5, worst 18.0 |
| pit, 3 | 2.6, worst 6.6 | 9.4, worst 27.1 | 3.9, worst 9.0 |
| pit, 5 | 1.8, worst 5.0 | 5.6, worst 15.6 | 3.4, worst 6.1 |
| pit, 8 | 2.6, worst 8.5 | 3.1, worst 7.0 | 3.2, worst 7.2 |
| knob, 2 | 4.5, worst 10.8 | 10.4, worst 46.9 | 6.1, worst 22.7 |
| knob, 3 | 2.6, worst 9.0 | 8.6, worst 29.4 | 2.9, worst 8.8 |
| knob, 5 | 1.3, worst 4.5 | 5.4, worst 23.0 | 4.4, worst 8.9 |
| socket, 2 | 9.1, worst 26.3 | 9.5, worst 29.2 | 8.5, worst 27.2 |
| socket, 3 | 4.3, worst 16.2 | 9.6, worst 30.2 | 7.1, worst 23.0 |
| socket, 5 | 2.6, worst 13.3 | 7.9, worst 30.5 | 3.2, worst 12.0 |
| socket, 8 | 1.9, worst 8.7 | 2.8, worst 12.9 | 2.4, worst 8.9 |
| spike, 5 | 1.9, worst 7.9 | 4.8, worst 24.4 | 7.2, worst 18.1 |

- **At the feature, under subdivision, today's engine lies three to four times as far from the original as
  Exoside** on a pit or a knob 3 to 5 quads wide (a pit at 3: 9.4 percent of a quad on average against 2.6, the
  worst point 27 against 7). The picture's cut through the middle shows what that is: the rim is dented outward
  and the bottom is rounded off and shallow (0.93 of a quad deep where the pit is 1.2), lopsided, because a
  straight grid has no row on the rim to hold it.
- **The stiffer pull brings it to within one and a half times Exoside's** (3.9 against 2.6; the knob at 3: 2.9
  against 2.6; the socket at 5: 3.2 against 2.6), and its cut lies on Exoside's.
- **On the plain ground beside the feature nothing is lost by anyone:** about 1 percent of a quad on average for
  Exoside (0.8 to 1.6), about half a percent for the engine in both settings (0.3 to 0.6), worst points 1 to 6
  percent. The engine's ground is the slightly closer one, its quads there being more even. So the criterion a
  cure must move is the feature itself, and the ground must not get worse; with the pull at 16 it does not.
- Where no setting loops (the socket at 2 quads) all three are level and all poor (9 percent, worst 26 to 29).

## 27. The stiffer pull on the bench: does `--form` above 1 bring the loops at a cost worth paying (2026-11-27, from 10:12, iMac, Fable 5.2 alone; engine 402c1fb; measuring only, no engine code, no default changed)

A side session started from David's main session at his word ("Let's keep this going. This is definitely ... the
right direction"). Section 26 found that the loops round small round features are lost in the flow field and that
`--form` typed above 1 brings them back; it measured nothing of what that costs. This section is the bench, the
check where it could do harm, and a blind page. Every value is TYPED in a run; nothing is built and no default is
touched. Work folder `ab_harness/work/form_2026-11-27/` (its `README.md` makes every number again). 27.1 to 27.9 are
the design, written before any run; the findings follow from 27.10.

**27.1 The questions, in the order they are answered.**
1. Which value of the pull brings a full loop to the features David has judged, with the annealing on and off?
2. What does it cost: poles against Exoside's, quads on open ground, folded or bad quads, time?
3. Does it hold the shape better under Subdivision Surface (his criterion), at the features and over the whole shape?
4. Does it get along with the setting to read?
5. Where does it do harm: gently lumpy shapes, hard-edged parts, the corpus?
6. Is one value safe everywhere, or would the pull have to depend on the shape?
7. Does David's eye, blind, prefer it?

**27.2 The shapes and the one count per shape.** The five smooth bench shapes, each at the count of 24.10, where an
Exoside result already exists and where the windows David judged were made (no new Exoside run is needed):
Chibi 5,948, bucket 4,657, first sculpt 8,751, alien tree 7,470, student C's one copy 7,140. Every engine run is
landed within 2 percent of that count (the count search of 24.9, `turn_2026-11-26/tools/t_next.py`, four tries);
a run that cannot be landed is reported as such and not hidden.

**27.3 The settings.** The engine's DEFAULT (`--count N --calign`, nothing else: what a student gets) with the pull
at 1 (today), 4, 8 and 16, each with the annealing on and with `--no-anneal`: eight results per shape, named f1,
f4, f8, f16 and f1na, f4na, f8na, f16na. Then the best one or two values on top of the setting to read
(`--aniso 1 --size-map --relax-shape own --size-smooth 1.5 --aniso-grade 1.5`; its own run with the pull at 1 at
these counts is section 24's and is reused). One engine run at a time, nothing else heavy beside it, so that the
seconds are clean.

**27.4 The features, defined once on the ORIGINAL and never on a result** (`tools/f_features.py`). The ones David
judged: the Chibi's two eye sockets, the first sculpt's pit and each spike in the spikes window, the alien tree's
knob and its pit. Each is a pick point in the judged window's picture and a rim radius read off that picture; the
point is carried onto the original's surface along the camera's ray, the centre is the middle of the original's
surface inside the rim, and the axis is the original's mean normal there. A feature's zone is everything within
the rim radius plus two quad edges of its centre. Read in every result, both tools, with 26's two measures carried
over from the made shapes (`tools/f_read.py`):
- **set**: the poles in the zone, taken from the centre outward: the most quarter turns they enclose (4 = four
  three-way poles inside: rows can close);
- **turns**: whole turns that rows make round the feature's axis inside the zone, closed rings and spirals alike.
**A full loop = at least one row that goes the whole way round.** The measure is checked against pictures of two
results before any table is trusted (26's lesson: closed rings read zero on Exoside's spirals).

**27.5 The costs.**
- **Poles**: every point of the result where other than four rows meet, three-way and five-way apart, against
  Exoside's at the same count; and the engine's own log line (poles before the annealing, and after).
- **Open ground**: the quads whose two directions both see under 5 degrees of the original's bend per nominal quad
  (the probe of `size_rule.py`, the class "flat" of 24.6, one ruler for both tools): their median side in nominal
  quads, and their evenness as the 90th over the 10th percentile of their sides (1 = all alike).
- **Bad quads**: the engine's own count of folded quads (as extracted, at the end); and from the ruler the share of
  bent corners, self-crossing quads and quads thinner than 2 to 1.
- **The whole-shape ruler** (`ab_harness/metrics.py`, as 24.8 and 25): rows off the form, corner error, detail
  lost, worst spot, size jump.
- **Time**: the engine's own total seconds.

**27.6 David's measure** (`tools/f_subd.py`, Blender's own Subdivision Surface modifier at levels 1 and 2, the
surface as extracted beside them): the distance from the ORIGINAL's points to the subdivided surface, in percent of
one quad edge of that result, the mean and the worst hundredth (the 99th percentile; the single worst point is
recorded and not judged, 26.20 found it is a separate fault). Over the whole shape, and at the features: the
original's points within 1.3 rim radii of a feature's centre, each feature apart and all of a shape's together.

**27.7 Where it could do harm** (the same four values, annealing on, ONE typed count per shape, the default):
- **Gently lumpy shapes**: the lumpy ball of the stage 1 controls (the reason the pull is 1 and has a discount
  under 20 degrees: Exoside 12 poles, today 20, the first build 86), with the plain ball and the capsule, whose
  right answer is 8 poles at any pull; and the bucket, the bench's own gently lumpy sculpt, from 27.2. Poles are
  counted, and the lumpy ball gets one picture.
- **Hard-edged parts**: the bracket, the coin, the Goblin Armor if the engine runs it at all, and student B. Read:
  does it finish, does the engine's log say the pull was dropped or fell back, are the kept hard edges still kept,
  folded quads, the ruler.
- **The corpus of 60** (the sample of 11-10 and 11-24; `stage1_2026-11-10/sweep.sh`, two shapes side by side, 240
  seconds a shape, as every corpus run before; results on THIS Mac, nothing written to the drive): the best value
  from 27.10 on, and a second one only if the bench cannot separate two. Today's default is run again the same hour
  (after three shapes are checked against the 11-24 table), so that the times are a fair pair. Read: how many
  finish whole, poles, rows off the form, seconds, shape by shape and at the median. About half an hour a pass.

**27.8 What would count, fixed before any run.**
- **It works** if the features that have no full loop today get one, and the distance at those features after
  level 2 falls toward Exoside's.
- **It does harm** on a shape if any of these holds: the plain ball or the capsule gets more than 8 poles; the
  lumpy ball gets more than 30 (today 20, Exoside 12); a hard-edged part stops finishing, loses kept edges, or
  gets folded quads it has not today; the whole-shape mean distance after level 2 rises by more than a tenth; the
  ruler's corner error or detail lost rises by more than a tenth; the corpus loses more than one shape or its
  median time rises by more than a quarter.
- **One value is "safe everywhere"** only if it does no harm on any shape by that list. If the value that brings
  the loops does harm somewhere, the honest answer is that the pull has to depend on the shape (or on the place),
  and that is a design question for a later section, not a number to turn here.
- A new default is PROPOSED only for a value that works and is safe everywhere, and only proposed: the change is
  David's word, after his blind picks.
- The scatter between two runs of one setting is not known for the subdivision measure. One pair is made (one
  setting run at two typed counts that both land) so that differences smaller than that pair's are not read.

**27.9 The blind page** (`BLIND/`; built with `turn_2026-11-26/tools/t_pickpage.py` as it is). Windows David has
judged, through the same cameras: the Chibi's eye socket from the front and from the side, the first sculpt's pit
and its spikes, the alien tree's knob and pit; and one window on open ground between features, chosen by the
measure of 25.11 (`mild_2026-11-26/tools/m_windows.py`), not by eye. Five results per window at the shape's one
count: Exoside, the engine today (the default, the pull at 1), and the best three settings of 27.10 on. Letters
shuffled per window with the system's random source; the key and every labelled picture in
`BLIND/_closed_do_not_open/`. A second group: the same windows after Subdivision Surface level 2, shaded smooth
with no wireframe, shuffled again, with the original sculpt through the same camera as a labelled reference
beside the five letters (his criterion is the shape held under subdivision, and that is not visible in a
wireframe). Fable reads the lettered pictures by the image inspection rule, one subject per image and the edge
flow described first, BEFORE opening its own key, and that reading goes into the closed folder.

**27.12 A trial added while the bench ran, designed before it was run: the pull that depends on the PLACE** (11:20;
the findings of 27.10 and 27.11 are written below it, after all runs). The harm check's first result came in early:
on the gently lumpy ball every value above 1 adds stray poles (Exoside 12, the pull at 1, 4, 8, 16: 22, 40, 70,
146). By 27.8 that already says no single value is safe everywhere. The source shows why, and it offers a typed
experiment with no build. The pull on a triangle is `--form` times a discount for gentle form, min(1, (bend /
bend0) squared), bend0 = 20 degrees a quad (`QUADRE_FORM_BEND`, an experiment knob of the source, read from the
environment). So a pull K times as stiff is K times as stiff on the gentle lumps too. Typed together, `--form K` and
`QUADRE_FORM_BEND` = 20 times the square root of K give the pull min(K, (bend / 20) squared): **exactly today's pull
wherever the surface bends less than 20 degrees a quad more one way than the other, and above that it keeps growing
with the square of the bend up to K instead of stopping at 1.** K = 16 with bend0 = 80, and K = 64 with bend0 = 160
(names d16 and d64). What would count: the lumpy ball back near today's 22 poles (under 30), the ball and the
capsule at 8, and on the sculpts the gains of 27.10 kept (the whole-shape distance under subdivision, the turns at
the features). If both hold, the answer to "one value or by the shape" is "by the place, with a rule the engine
already has", and making it a real switch is a small build to propose. If the lumpy ball is safe and the gains are
gone, the features David judged are themselves gentler than the rule can tell from lumps, and the pull cannot be
the whole cure.

**27.10 What was run** (10:17 to 11:37 PST; every number is made again by `form_2026-11-27/README.md`). The bench
as designed: 108 engine runs on the five smooth shapes, 40 chosen, 32 landed within 2 percent of the shape's
count and 8 "closest" (2.1 to 3.1 percent off: the default answers the typed count in jumps of 2 to 4 percent).
In two chosen runs the engine itself DROPPED the pull after a failed layout (`form_fell_back` in the report: the
alien tree at 16 without annealing, student C at 1 without annealing); those two cells are marked and left out of
every average. Then, added while the bench ran: the pull by the place (27.12; `d16`, `d64`) on all five shapes, and
the pull at 16 on top of the setting to read (`r_f16`) on the three shapes of the blind page (its Chibi and alien
tree runs are "closest", 3 percent under the count). The harm runs: 7 shapes at 4 pulls and 2 trials, 42 runs,
all finished. One correction to the design, made before any table was read: **a loop is counted along ROWS OF
QUADS, not along edge lines.** An edge line ends at a pole, and on a pit two to three quads wide the ring of quads
round the rim has poles on it, so Exoside's own ring read as zero turns; a row of quads (in through one side of a
quad, out through the opposite one) does not end at a pole. Checked on pictures of Exoside's pit and of two Chibi
results (`tools/f_draw.py`) before the tables were trusted. The turns are counted within the rim plus 4 quad
edges, the set within the rim plus 2.

**27.11 The first thing the bench showed: at ONE small feature the layout is not stable from run to run.** One
setting at two typed counts that land 2 percent apart (three pairs): the first sculpt at pull 16 catches the pit
in one run and not in the other and rings two spikes in one and none in the other; the alien tree at pull 8 lies
8.5 percent of a quad from the original at its features in one run and 10.8 in the other. Over the WHOLE shape
the same pairs agree to 0.2 in the mean and 1 in the worst hundredth. So every feature number below is an average
over ALL the runs the count search kept within 5 percent of the count (one to four per cell; `pool.sh`,
`out/pooled.txt`), and no single window of a single run proves a setting. Differences at the features under about
1 in the mean are not read; whole-shape differences over 0.2 in the mean and 2 in the worst hundredth are.

Loops at the features David judged, the engine's DEFAULT: mean whole turns of rows of quads round the feature, and
in how many of the runs a row goes the whole way round.

| feature (width in quads) | Exoside | pull 1 (today) | pull 4 | pull 8 | pull 16 | 16, no annealing |
|---|---|---|---|---|---|---|
| Chibi socket, left (7 by 14) | 8 | 3.0, in 2 of 2 | 6.0, 2 of 2 | 4.0, 3 of 3 | 5.0, 1 of 1 | 3.5, 2 of 2 |
| Chibi socket, right | 8 | 4.0, 2 of 2 | 4.5, 2 of 2 | 5.0, 3 of 3 | 3.0, 1 of 1 | 3.5, 2 of 2 |
| first sculpt, pit (2.6) | 1 | 0, in 0 of 1 | 0, 0 of 2 | 0, 0 of 2 | 0.7, 2 of 3 | 1.7, 3 of 3 |
| first sculpt, spike a | 1 | 2.0, 1 of 1 | 1.5, 2 of 2 | 1.5, 2 of 2 | 1.0, 2 of 3 | 2.7, 3 of 3 |
| first sculpt, spike b | 2 | 1.0, 1 of 1 | 0.5, 1 of 2 | 2.0, 2 of 2 | 1.0, 2 of 3 | 1.0, 3 of 3 |
| first sculpt, spike c | 3 | 1.0, 1 of 1 | 2.5, 2 of 2 | 4.0, 2 of 2 | 4.0, 3 of 3 | 3.3, 3 of 3 |
| alien tree, knob (3.5 at its rim) | 2 | 0, 0 of 1 | 0, 0 of 2 | 0, 0 of 3 | 0.3, 1 of 3 | (pull dropped) |
| alien tree, pit | 6 | 1.0, 1 of 1 | 1.5, 2 of 2 | 2.0, 3 of 3 | 4.3, 3 of 3 | (pull dropped) |
| **features with a full loop, of 8, on average** | **8** | **6.0** | **5.5** | **6.0** | **6.3** | 6.0 of 6 |

- **On the default the stiffer pull does not win new loops at 4 or 8: it adds turns where a loop already is**
  (the Chibi's sockets from 3 to 4 turns to 4 to 6, the alien tree's pit from 1 to 2 and, at 16, to 4).
- **The smallest feature needs 16, and gets its loop in two runs of three.** That is section 26's law on a real
  shape: a pit 2.6 quads wide, a full loop "from 3 quads at 16".
- **The knob is not won at any pull** (one run of three at 16). 26.16 saw the same.
- Today's default already has a full loop at six of the eight: the sockets and the spikes are ringed, on the wall
  only (26.15). What David sees missing on the Chibi is the rows OUTSIDE the rim, and those the pull does add (the
  turns), without reaching Exoside's 8.

Poles, averaged over the runs: Chibi Exoside 79, pull 1 / 4 / 8 / 16 = 54 / 62 / 61 / 66; bucket 68, 64 / 80 / 82
/ 80; first sculpt 317, 132 / 280 / 321 / 348; alien tree 228, 138 / 207 / 253 / 297; student C 135, 108 / 116 /
124 / 139. **Pull 4 lands just under Exoside's count on the two feature-rich sculpts, 8 on it, 16 above it; the
bucket, the gently lumpy sculpt, goes a fifth OVER Exoside at every value.** The annealing cancels half of the
field's poles at pull 1 (first sculpt 248 before, 132 after) and a tenth at 16 (373, 333).

David's measure on the default, after Subdivision Surface level 2: distance from the original, percent of one
quad edge, mean / worst hundredth, averaged over the runs (level 1 reads 0.3 to 0.5 higher throughout and orders
the settings the same way; `out/tables.txt` has both and the surface as extracted).

| over the whole shape | Exoside | pull 1 (today) | pull 4 | pull 8 | pull 16 |
|---|---|---|---|---|---|
| Chibi | 4.1 / 13.7 | 5.8 / 36.4 | 5.2 / 28.4 | 5.2 / 23.6 | 5.4 / 25.3 |
| bucket | 4.1 / 11.3 | 4.2 / 18.8 | 4.1 / 17.9 | 4.3 / 20.7 | 4.5 / 18.5 |
| first sculpt | 5.6 / 21.6 | 7.1 / 40.4 | 6.6 / 35.4 | 6.5 / 34.9 | 6.5 / 34.3 |
| alien tree | 6.0 / 21.2 | 6.8 / 29.8 | 6.7 / 27.4 | 6.7 / 27.1 | 6.6 / 24.3 |
| student C | 5.5 / 16.5 | 7.1 / 29.4 | 6.8 / 25.4 | 6.8 / 26.2 | 6.5 / 21.2 |

| at the judged features | Exoside | pull 1 (today) | pull 4 | pull 8 | pull 16 |
|---|---|---|---|---|---|
| Chibi (the two sockets) | 3.9 / 11.1 | 7.6 / 17.3 | 7.3 / 17.6 | 7.3 / 18.1 | 7.4 / 18.9 |
| first sculpt (pit and three spikes) | 8.0 / 22.8 | 14.2 / 65.0 | 13.3 / 54.9 | 12.1 / 57.4 | 14.0 / 65.7 |
| alien tree (knob and pit) | 5.2 / 14.1 | 10.0 / 21.3 | 8.7 / 19.3 | 9.6 / 23.1 | 8.2 / 19.2 |

- **Over the whole shape every stiffer value is better than today on four shapes of five**: the mean by a tenth
  on the Chibi and the first sculpt, the worst hundredth by a fifth to a third (the Chibi 36 to 24 to 28, student C
  29 to 21 at 16). It closes a third to a half of the gap to Exoside. The bucket is level (and a twentieth worse
  in the mean at 16). Among 4, 8 and 16 the differences are inside the scatter, except student C, where 16 is best.
- **At the features David judged the default stays about twice as far from the original as Exoside whatever the
  pull**: the Chibi's sockets 7.6 to 7.3 against 3.9, the alien tree 10.0 to 8.2 to 9.6 against 5.2, the first
  sculpt 14.2 to 12.1 to 14.0 against 8.0. Section 26's made shapes had promised more (a pit at 3 quads: 36 percent
  missing to 14, Exoside 10). The difference is the quads themselves: at the same count the default has no thin
  quads at the bends (0 percent thinner than 2 to 1 where Exoside has 15 to 18), so a ring of the default's quads
  on a rim is still too coarse to hold it. 27.14 is the proof.

What it costs on the default (the chosen runs; the ruler and the probe as 27.5):

| | pull 1 (today) | pull 4 | pull 8 | pull 16 | Exoside |
|---|---|---|---|---|---|
| corner error, degrees: Chibi / first sculpt / alien tree | 1.9 / 5.0 / 4.9 | 3.5 / 5.4 / 5.6 | 3.1 / 6.2 / 5.8 | 3.5 / 6.6 / 6.2 | 7.2 / 8.5 / 8.3 |
| size jump between neighbours (95th percentile): the same three | 1.23 / 1.32 / 1.35 | 1.30 / 1.51 / 1.48 | 1.31 / 1.61 / 1.53 | 1.33 / 1.64 / 1.59 | 1.48 / 1.51 / 1.50 |
| open ground, evenness (90th over 10th percentile of the sides): Chibi / bucket / first sculpt | 1.25 / 1.54 / 1.51 | 1.45 / 1.61 / 1.53 | 1.53 / 1.70 / 1.63 | 1.62 / 1.71 / 1.87 | 1.74 / 1.70 / 1.64 |
| open ground, median side, Exoside = 100: Chibi / first sculpt / alien tree | 93 / 94 / 88 | 95 / 94 / 88 | 97 / 99 / 90 | 95 / 98 / 90 | 100 |
| folded quads, summed over the kept runs of the first sculpt | 0 in 1 run | 3 in 2 | 3 in 2 | 9 in 3 | 0 |
| seconds: Chibi / bucket / first sculpt / alien tree / student C | 14 / 22 / 21 / 17 / 19 | 16 / 20 / 32 / 27 / 19 | 15 / 36 / 37 / 26 / 21 | 17 / 36 / 45 / 41 / 22 | |

- The corner error rises by more than a tenth on three shapes at every stiffer value (by 27.8 that is harm), and
  stays well under Exoside's own. The size jump reaches Exoside's at pull 4 and passes it at 8 and 16.
- Open ground gets less even, toward Exoside's own unevenness, and passes it at 16 on the first sculpt; the quads
  there grow by 0 to 5 percent. The ruler's rows off the form move by under a degree either way, and detail lost
  falls by a tenth (the Chibi 0.42 to 0.36). The ruler's self-crossing column reads between 1 and 96 percent for
  both tools with no pattern and is not used.
- **Folded quads appear on the first sculpt with every stiffer value** (one to three in a run of 8,800, none
  today, none in Exoside's), and one on the Chibi in three runs at 8.
- **Time: up to twice as long at 16 on a sculpt with many small features** (the first sculpt 21 to 45 seconds,
  the alien tree 17 to 41), a half longer at 4. The seconds were taken with light other work on the machine.

**The annealing switched off does not earn its place.** Without it the count of looped features is the same (5.3
to 6.3 of 8), the whole-shape distance the same within the scatter, there are more poles (first sculpt 387 at 16
against 348), more time (67 seconds against 45), and in two runs the layout failed and the engine dropped the
pull. Its one gain: the first sculpt's pit is caught in three runs of three at 16 without it against two of
three with. So the bench does NOT ask for the annealing rewrite of 26.18 item 2.

**27.13 The pull by the place (27.12), measured.** With `--form 16` and `QUADRE_FORM_BEND=80` (and 64 with 160),
on the controls: **the lumpy ball, the plain ball, the capsule and student B come out as the SAME FILE as today's,
byte for byte**, as the rule says they must. On the five sculpts at their counts (chosen runs):

| | pull 1 (today) | by the place, up to 16 | up to 64 | pull 4 | pull 16 |
|---|---|---|---|---|---|
| poles: Chibi / bucket / first sculpt / alien tree / student C | 54 / 66 / 132 / 138 / 112 | 54 / 74 / 238 / 183 / 128 | 54 / 74 / 234 / 183 / 124 | 62 / 80 / 282 / 214 / 116 | 66 / 80 / 333 / 294 / 142 |
| whole shape after level 2, worst hundredth: the same five | 36.3 / 20.0 / 40.4 / 29.8 / 28.6 | 32.3 / 15.9 / 36.3 / 26.1 / 25.5 | 32.9 / 17.3 / 36.2 / 28.0 / 23.2 | 28.0 / 19.6 / 34.3 / 26.1 / 27.7 | 25.3 / 17.3 / 34.3 / 25.1 / 21.1 |
| corner error: Chibi / first sculpt / alien tree | 1.9 / 5.0 / 4.9 | 2.3 / 5.3 / 5.5 | 2.3 / 5.1 / 5.2 | 3.5 / 5.4 / 5.6 | 3.5 / 6.6 / 6.2 |
| open ground, evenness: Chibi / bucket / first sculpt | 1.25 / 1.54 / 1.51 | 1.27 / 1.52 / 1.72 | 1.30 / 1.55 / 1.46 | 1.45 / 1.61 / 1.53 | 1.62 / 1.71 / 1.87 |
| seconds: Chibi / bucket / first sculpt / alien tree / student C | 14 / 22 / 21 / 17 / 19 | 17 / 20 / 28 / 21 / 21 | 17 / 22 / 27 / 19 / 21 | 16 / 20 / 32 / 27 / 19 | 17 / 36 / 45 / 41 / 22 |

- **It keeps about half of the plain pull's gain over the whole shape at about a quarter of its cost**: the worst
  hundredth falls on all five shapes (by a tenth to a fifth), the corner error and the open ground stay near
  today's, the time rises by a tenth to a third, no stray pole on a gentle lump by construction.
- **The cap hardly matters**: up to 64 gives the same poles as up to 16 on four shapes of five. Bends over 80
  degrees a quad are rare, so this family is in effect ONE setting, "today's discount without its ceiling".
- **It does not win the smallest features**: turns at the first sculpt's pit 0 (the set 2), the alien tree's pit
  3 and 2, the knob 0. The features David judged bend 25 to 60 degrees a quad, which this rule answers with a pull
  of about 1.5 to 9, and the pit needed 16.
- So the outcome of 27.12 is its middle case: safe by construction, a real part of the gain kept, the smallest
  loops not. A rule that is steeper above 20 degrees (the pull rising faster than the square) is the obvious next
  trial, and it needs a switch, which is a build.

**27.14 The pull at 16 on top of the setting to read: the two add up, and together they reach Exoside by David's
measure.** Three shapes, the chosen runs (`r_f1` is section 24's own run of the setting to read at these counts):

| after Subdivision Surface level 2, mean / worst hundredth | Exoside | default, pull 1 | default, pull 16 | to read, pull 1 | to read, pull 16 |
|---|---|---|---|---|---|
| Chibi, whole shape | 4.1 / 13.7 | 5.9 / 36.3 | 5.4 / 25.3 | 4.3 / 23.7 | **4.1 / 16.9** |
| Chibi, the two sockets | 3.9 / 11.1 | 8.0 / 18.2 | 7.4 / 18.9 | 4.2 / 10.6 | **4.0 / 11.3** |
| first sculpt, whole shape | 5.6 / 21.6 | 7.1 / 40.4 | 6.6 / 34.3 | 5.9 / 27.5 | **5.4 / 23.0** |
| first sculpt, pit and spikes | 8.0 / 22.8 | 14.2 / 65.0 | 14.7 / 69.8 | 11.8 / 72.4 | 12.8 / 75.1 |
| alien tree, whole shape | 6.0 / 21.2 | 6.8 / 29.8 | 6.6 / 25.1 | 5.9 / 20.9 | **5.9 / 18.4** |
| alien tree, knob and pit | 5.2 / 14.1 | 10.0 / 21.3 | 9.2 / 20.3 | 8.7 / 20.2 | **6.2 / 13.3** |

- **Over the whole shape the setting to read with the pull at 16 is level with Exoside in the mean on all three
  shapes and within a tenth to a quarter of it in the worst hundredth** (16.9 against 13.7, 23.0 against 21.6,
  18.4 against 21.2). Neither part does that alone: the sizing alone leaves the worst hundredth at 23.7, 27.5 and
  20.9, the pull alone on the default at 25.3, 34.3 and 25.1.
- **At the features: the Chibi's sockets are at Exoside's level with the sizing alone (4.2 against 3.9; the pull
  adds nothing there), the alien tree's knob and pit need both (8.7 to 6.2, Exoside 5.2), and the first sculpt's
  spikes are won by neither** (11.8 and 12.8 against 8.0; the worst hundredth 72 and 75 against 23: the spikes'
  tips, which every engine result cuts short).
- Loops with both: the Chibi's sockets 8 and 4 turns (Exoside 8 and 8), the first sculpt's pit caught (1 turn, the
  set 3, as Exoside's), the alien tree's pit 5 turns (Exoside 6), the knob still 0. Seven judged features of eight
  with a full loop in this one run.
- The ruler agrees: rows off the form 7.4 / 12.5 / 11.4 degrees on the three shapes against Exoside's 7.0 / 13.3 /
  11.4 (the default today: 8.4 / 15.7 / 13.8), detail lost 0.29 / 0.31 / 0.36 against 0.27 / 0.33 / 0.37. **It is
  the first engine setting level with Exoside on those two columns on these shapes.** Its cost is the plain
  pull's: poles at Exoside's count (60 / 337 / 268 against 79 / 317 / 228), corner error 3.2 / 6.0 / 5.5, one
  folded quad on the first sculpt, 16 / 39 / 32 seconds.
- One run each, on three shapes, two of them 3 percent under the count. It was not run on the bucket or student C
  before the page was built (they follow, 27.16), and never on a lumpy control: the sizing does not change what
  the pull does to a gentle lump.

**27.15 Where the plain pull does harm** (`out/harm.txt`; one typed count, 5,000; picture
`pics/FORM_1_STRAY_POLES_ON_THE_LUMPY_BALL.png`).

| shape | Exoside | pull 1 (today) | pull 4 | pull 8 | pull 16 | by the place, up to 16 |
|---|---|---|---|---|---|---|
| gently lumpy ball, poles | 12 | 22 | **40** | **70** | **146** | 22 (the same file as today's) |
| plain ball, capsule, coin, student B: poles | 8 | 8 | 8 | 8 | 8 | 8 |
| bucket (27.11), poles | 68 | 64 | 80 | 82 | 80 | 74 |
| bracket: poles / folded quads / kept hard edges | 42 / 2 | 39 / 0 / 1024 | 38 / 3 / 1024 | 38 / 1 / 1024 | 40 / 2 / 1024, **the engine dropped the pull** | 38 / 1 / 1024 |
| Goblin Armor: poles / folded quads / corner error | | 138 / 2 / 3.5 | 150 / 1 / 3.4 | 146 / **15** / 5.1 | 154 / 0 / 4.3 | 138 / 8 / 4.7 |

- **The gently lumpy ball fails at every value above 1** by the mark fixed in 27.8 (over 30 poles): 40, 70, 146,
  where Exoside draws 12 and today 22. This is exactly why the pull was set to 1 on 11-10, and the discount under
  20 degrees does not protect a lump once the pull is several times as stiff.
- The shapes with a known answer of 8 poles keep it at every pull. Student B's result does not change at all.
- **Hard-edged parts: they finish and keep their hard edges, with marks.** The bracket gets one to three folded
  quads where today has none, and at 16 its first layout fails and the engine's own fallback drops the pull. The
  Goblin Armor runs at every pull; at 8 it has 15 folded quads (today 2).
- The ruler was not run on the hard-edged parts.

**27.16 Two trials added at 11:50, designed before they are run** (the main session's two questions after David's
picks: how steady is each setting at one small feature, and what is each candidate's worst case).
- **Steadiness at the first sculpt's pit: is it the annealing or the count?** 27.11 has the pit caught in two runs
  of three at pull 16 with the annealing and in three of three without, but the six runs are at six different
  typed counts, so the two causes are mixed. Unmixed: the six typed counts (6,340, 6,380, 6,460, 6,470, 6,560,
  6,580), each run with the annealing on AND off (six new runs), today's pull at three of them (is "never caught"
  solid), and the setting to read with the pull at 16 at four more counts round its one run (5,550, 5,600, 5,720,
  5,770). One run is made twice at one typed count and the two files compared, to know that the engine itself is
  not the source of the change. What would count: if the annealing loses the pit at counts where the run without
  it catches it, the annealing is the cause and 26.18's item 2 (an annealing that leaves alone what the pull asked
  for) is the cure to propose; if both lose it at the same counts, it is the count (the working mesh changes with
  it), and the cure is a pull stiff enough to win at every count, or a finer working mesh at the feature.
- **The worst case of the setting to read with the pull**: the lumpy ball, the plain ball, the coin, the bracket,
  the Goblin Armor and student B with the setting to read at pull 1 and 16 and with the pull by the place (typed
  5,000, `harm/<shape>_r_f1`, `_r_f16`, `_r_d16`). The sizing does not touch the field, so the lumpy ball should
  get the plain pull's stray poles; this checks it instead of assuming it.

**27.17 The corpus of 60** (`corpus/`, `out/corpus.txt`, `out/corpus_more.txt` from `tools/f_corpus2.py`; three
passes one after the other, 11:39 to 13:05, nothing else heavy beside them; the drive stayed mounted and nothing was
written to it). Today's default (the pull at 1), the pull by the place up to 16 (d16) and the plain pull at 16.
Check of today's pass against the 11-24 table: every shape whole in both has the same quad count and the same
poles (0 rows differ). One shape, 129906, needed 229 of its 240 seconds on 11-24 and ran out of the clock in all
three passes today, so today is 54 whole of 60 against 55 then: a clock loss, not a change of the engine.

| | today (pull 1) | by the place, up to 16 | pull 16 |
|---|---|---|---|
| finish whole, of 60 | 54 | 55 (none lost; 501151 gained) | 54 (none lost, none gained) |
| poles, median of the 54 whole in both | 46 | 54 | 62 |
| shapes with more / fewer / the same poles | | 15 / 7 / 31 | 22 / 7 / 24 |
| the largest rise on one shape | | 16 to 121 (136639) | 16 to 141 (136639); 27 to 151 (76143) |
| rows off the form, degrees, median | 1.8 | 0.7 | 0.5 |
| shapes better / worse by more than 0.2 degrees | | 34 / 11 | 31 / 5 |
| seconds, the 54 together | 2,118 | 1,873 | 2,011 |
| **folded quads, the 54 together** | **143, on 25 shapes** | **263, on 29 shapes** | **535, on 32 shapes** |
| shapes with folded quads where today has none | | 8 | 10 |
| the engine dropped the pull (its own fallback) | on 24 | on 20 | on 17 |

- **By the two marks fixed for the corpus in 27.8 both settings pass**: no shape is lost and the time does not
  rise (it falls a little: a layout that works the first time is quicker than one that falls back).
- **The rows follow the form far better** (1.8 degrees off at the median to 0.7 and 0.5).
- **The cost is folded quads: nearly twice today's with the pull by the place, nearly four times with the plain
  pull at 16**, and by the mark fixed for hard-edged parts ("gets folded quads it has not today") that is harm on
  8 and on 10 shapes. It sits in few shapes. Plain pull at 16: 113 on 37272 (today 1), 88 on 1158268 (today 2), 55
  on 69883 (7), 53 on 400238 (0), 36 on 129922 (0), 17 on 235725 (0), 13 on 87659 (2), 11 on 101619 (0). By the
  place: 39 on 129922, 29 on 136639, 22 on 400238, 19 on 462522 (1), 15 on 69883, 14 on 87659.
- **Found on the way, about today's default: on 24 of the 54 shapes the engine drops the pull at 1** (the fallback
  order of c15ae15: after a failed layout the hard-edge retry runs, then the pull is dropped), so on those the
  result is the one with no pull at all. With the stiffer pull it holds on 12 of those 24 (plain 16; 9 by the
  place), and that is exactly where the folds come from: on those 12 shapes the rows go from 3.8 to 0.5 degrees
  off the form at the median and the folded quads from 9 to 220. On 5 other shapes the pull holds today and is
  dropped at 16. Where it is dropped in both passes the result has today's poles (12 shapes; 15 by the place).
- **The pull by the place is NOT today's result on hard-edged parts** (it changes the poles on 22 shapes of 54): a
  hard edge is a bend far over 20 degrees a quad, so the rule lets the pull grow there. "The same file as
  today's" (27.13) holds on gentle lumps only.
- Not looked at: no picture of any corpus result was read, and the folded quads were counted, not located
  (whether they sit on the hard edges or on the faces is not known). The count is `tools/f_read.py`'s (a corner
  that turns against the quad's own normal), the same on all three passes.

**27.18 The setting to read with the pull, on all five shapes** (`queue3.sh`, 13:05 to 13:12, after David's picks;
`out/tables.txt`, the last three columns). The pull at 16 (r_f16) now has the bucket and student C, and the pull by
the place up to 16 (r_d16) was run on all five. One run a shape; three of the ten are 2 to 3 percent under the
count (marked "closest" in table 1).

| after Subdivision Surface level 2, whole shape: mean / worst hundredth | Chibi | bucket | first sculpt | alien tree | student C |
|---|---|---|---|---|---|
| Exoside | 4.1 / 13.7 | 4.1 / 11.3 | 5.6 / 21.6 | 6.0 / 21.2 | 5.5 / 16.5 |
| the engine today | 5.9 / 36.3 | 4.3 / 20.0 | 7.1 / 40.4 | 6.8 / 29.8 | 7.1 / 28.6 |
| the setting to read, pull 1 | 4.3 / 23.7 | 3.7 / 10.2 | 5.9 / 27.5 | 5.9 / 20.9 | 5.1 / 16.5 |
| the setting to read, pull 16 | **4.1 / 16.9** | **3.8 / 10.7** | **5.4 / 23.0** | **5.9 / 18.4** | **5.1 / 15.7** |
| the setting to read, by the place up to 16 | 4.3 / 19.5 | 3.7 / 10.0 | 5.6 / 24.4 | 5.8 / 19.8 | 5.1 / 17.4 |

| the same at the judged features | Chibi sockets | first sculpt (pit and spikes) | alien tree (knob and pit) |
|---|---|---|---|
| Exoside | 3.9 / 11.1 | 8.0 / 22.8 | 5.2 / 14.1 |
| the engine today | 8.0 / 18.2 | 14.2 / 65.0 | 10.0 / 21.3 |
| the setting to read, pull 1 | 4.2 / 10.6 | 11.8 / 72.4 | 8.7 / 20.2 |
| the setting to read, pull 16 | 4.0 / 11.3 | 12.8 / 75.1 | 6.2 / 13.3 |
| the setting to read, by the place up to 16 | 3.8 / 10.2 | 11.7 / 62.4 | 7.6 / 17.7 |

- **By David's measure over the whole shape, the setting to read with the pull at 16 is level with Exoside in the
  mean on all five shapes** (at or under Exoside's on each), and in the worst hundredth it is ahead on three
  (bucket, alien tree, student C) and behind on two (Chibi 16.9 against 13.7, first sculpt 23.0 against 21.6).
- **Most of that is the sizing, not the pull.** The setting to read alone (pull 1) already has the mean within
  0.3 of Exoside's on every shape; the pull adds the worst places (Chibi 23.7 to 16.9, first sculpt 27.5 to 23.0,
  alien tree 20.9 to 18.4). The pull by the place gives about half of that.
- **At the features:** the Chibi's sockets are level with Exoside at all three (the sizing does it). The alien
  tree's knob and pit need the pull (8.7 / 20.2 to 6.2 / 13.3, Exoside 5.2 / 14.1). **The first sculpt's pit and
  spikes stay half again to three times Exoside's at every engine setting**: the spike tips (spike c: 14.6 to 17.0
  in the mean and 70 to 83 in the worst hundredth against Exoside's 8.0 / 22.1) and the pit (14.7 against 11.5).
  No setting of this section touches the tips.
- **Loops** (one run, so one small feature may flip, 27.11): 7 of the 8 judged features have a full loop with both
  (the pull at 16 misses the alien tree's knob; by the place misses the first sculpt's pit and has the knob).
- **The ruler:** rows off the form 7.4 / 8.7 / 12.5 / 11.4 / 7.7 degrees with the pull at 16 against Exoside's
  7.0 / 12.2 / 13.3 / 11.4 / 7.6 (the default today: 8.4 / 12.2 / 15.7 / 13.8 / 9.2): level with Exoside or ahead
  on four of five, the first engine setting that is. By the place: 7.9 / 10.1 / 14.6 / 13.1 / 7.8. Detail lost is
  level with Exoside at all three (the sizing).
- **Costs with the pull at 16 on the setting to read:** poles at Exoside's count (60 / 82 / 337 / 268 / 138
  against 79 / 68 / 317 / 228 / 135); corner error up by a fifth to a third against the setting to read alone
  (3.2 / 5.1 / 6.0 / 5.5 / 4.0 against 2.3 / 3.8 / 4.6 / 4.4 / 3.3; Exoside 6.8 to 9.6); open ground less even
  (1.66 / 1.92 / 1.66 / 1.62 / 1.92 against 1.27 / 1.60 / 1.71 / 1.48 / 1.68, Exoside 1.70 to 2.08); one folded
  quad on the first sculpt; 16 to 39 seconds. **By the place costs less on every one of these:** poles 54 / 74 /
  220 / 164 / 120, corner error 2.4 / 4.9 / 4.6 / 5.1 / 3.4, open ground 1.30 / 1.69 / 1.71 / 1.46 / 1.87, no
  folded quad, 12 to 23 seconds.

**27.19 David's picks, Fable's own read and the numbers, side by side.** David picked on both pages at 11:42 and
11:46; his words, complete, and the main session's table against the key are in the 11:45 and 11:48 blocks of
`SESSION_HANDOFF_2026-11-27_QUADRE.md` and are not repeated here. Fable's read of the same lettered pictures was on
disk at 11:43, before the key was opened (`BLIND/_closed_do_not_open/FABLE_READING_CLOSED.md`; four Exoside
wireframes and one of today's pictures were recognised, said there). The page showed ONE run of each setting.

| window | his pick | Fable's read | the measure (27.18, 27.11) | agree? |
|---|---|---|---|---|
| Chibi socket, front, wireframe | Exoside, then read+16, then pull 16 | the same order | turns 8 / 8 / 5, today 2 | all three agree |
| Chibi socket, front, subdivided | Exoside, "but ... I cannot tell" | Exoside, then read+16; the other three alike | 3.9 / 11.1 against 3.9 to 4.1 / 11.0 to 11.7 with the setting to read | agree: level |
| Chibi socket, side, wireframe | Exoside, then read+16 | could not tell three apart; marked read+16 down for its uneven ground | the same socket: level | he and Fable differ on what counts (see below) |
| first sculpt pit, wireframe | Exoside, then read+16; today worst | the same | set 3 / 3, today 0 | all three agree |
| first sculpt pit, subdivided | Exoside; worst pull 16 "or maybe" by place | Exoside; pull 16 last (the pit all but gone) | 11.5 / 24.7 Exoside, 14.7 / 32.1 read+16, 19.1 / 40.0 pull 16 | all three agree: Exoside clearly ahead |
| first sculpt spikes, wireframe | Exoside, then by place | Exoside "by far" | rings to the tip only in Exoside | agree |
| first sculpt spikes, subdivided | **read+16**, "or maybe" Exoside, "it's close" | Exoside "by far" (the tips) | 5.5 to 8.0 mean against 7.8 to 17.0; worst hundredth 22 against 83 at the right spike | **DISAGREE** (see below) |
| alien tree, wireframe | pull 16 and Exoside level | Exoside, then pull 16 | the pit: turns 6 / 4 to 5; the knob ringed only by Exoside | close |
| alien tree, subdivided | Exoside, read+16, today, pull 16, by place | Exoside, read+16, today, by place, pull 16 | 5.2 / 14.1, 6.2 / 13.3, 10.0 / 21.3, 9.2 / 20.3, 10.2 / 22.4 | all three agree |
| Chibi open ground, both pages | Exoside then read+16 (wireframe); "maybe" read+16, the rest cannot tell (subdivided) | by place first for its even ground; low weight | evenness 1.74 Exoside, 1.66 read+16, 1.27 by place | he does not mark an uneven ground down |

- **Where all three agree, and it is most windows:** the engine today is last or among the last; the setting to
  read with the pull at 16 is the best engine result; the plain pull at 16 on the default is unreliable (worst on
  two subdivided windows).
- **The disagreement, the subdivided spikes.** Read again with the labels on (`pics/FORM_2_LABELLED_first_sculpt_
  spikes.png`): the original's three spikes are EARS, a raised rim round a deep hollow. Exoside keeps all three
  tips long and sharp and turns each ear into a solid cone with a small dimple at its foot. The engine's result
  (read+16) cuts the tips short (the right one to about two thirds) and keeps the ear's cup: a wide hollow inside
  a rim. Fable's first read weighed the tips; the measure does too (the points of the cut tip are the worst
  hundredth); David's eye weighed the cup. **Both things are in the pictures: Exoside holds the tip, the engine
  holds the hollow. His pick stands as his; the measure at the features is a measure of the tips on this shape and
  is not the whole of what he sees.**
- **Evenness of open ground is not something he marks down** (the side view, the open ground): Exoside's own ground
  is the least even of all (27.10), and he puts it first. The cost column "open ground less even" of 27.10 and
  27.18 is therefore a number to keep, not a mark against a setting.
- **Windows that still show a clear difference between the best engine setting and Exoside** (his words again at
  12:00: "how it's handling circular extrusions and deviations into the surface"):
  1. **The spikes' tips** (circular extrusions): the engine cuts them short and rings no spike to its tip. Clear in
     the wireframe and after subdivision.
  2. **The alien tree's knob** (a circular extrusion): ringed only by Exoside in the wireframe; after subdivision
     the engine's best is close (6.4 / 12.6 against 5.3 / 11.2).
  3. **The first sculpt's pit after subdivision** (a deviation into the surface, 2.6 quads wide): Exoside's rim is
     crisp all round, the engine's best is a soft hollow (14.7 against 11.5).
  The Chibi's sockets (large deviations into the surface) and the alien tree's pit no longer show one: he "cannot
  tell", and the measure is level.

**27.20 One more trial, added at 13:32 and designed before it is run: the best setting with the annealing off.**
The steadiness runs of 27.16 came back (results in 27.21): at six equal typed counts the plain pull at 16 catches
the first sculpt's pit in 3 runs of 6 with the annealing and in 5 of 6 without it. The best setting of this
section, the setting to read with the pull at 16, was only ever run WITH the annealing (3 of 5). So: the setting
to read with `--form 16 --no-anneal` (name `r_f16na`) on the first sculpt at the same five typed counts as
`r_f16` (5,550, 5,600, 5,660, 5,720, 5,770), and one run each on the Chibi, the bucket, the alien tree and student
C at `r_f16`'s typed count (section 26 warned that the pull at 16 with no annealing was much worse on the Chibi,
and in 27.10 the engine dropped the pull on the alien tree with it). Read by `pool.sh` (loops, David's measure,
poles, folded quads; not the ruler). **What would count:** the pit with a full loop in at least 4 runs of 5, the
whole-shape distance after level 2 not more than a tenth above `r_f16`'s on any shape, the pull not dropped, no
more folded quads than `r_f16`. Then the annealing is the part to change on the best setting too, and typing
`--no-anneal` is a fair stand-in for that change until it is designed. If the Chibi or another shape gets worse,
switching the annealing off is not the cure and only an annealing that spares what the pull asked for is.

**27.21 The steadiness runs and the worst cases of 27.16, measured** (`queue4.sh`, 13:12 to 13:31; `out/pooled.txt`,
`out/harm.txt`, `bench/progress.txt` lines STEADY).
- **The engine itself is steady.** The pull at 16 at typed 6,470, run twice: the same file, byte for byte. So "from
  run to run" in this section always means "from one typed count to the next" (2 percent apart is enough: the
  working mesh changes with the typed count, and the field with it).
- **At the first sculpt's pit (2.6 quads wide), six equal typed counts, the pull at 16:**

| typed count | annealing ON: inside poles (4 = full set) / whole turns / distance after level 2 | annealing OFF |
|---|---|---|
| 6,340 | 3 / 1 / 14.7 | 4 / 2 / 11.3 |
| 6,380 | 4 / 1 / 14.0 | 4 / 3 / 11.0 |
| 6,460 | 2 / 0 / 14.0 | 4 / 2 / 11.7 |
| 6,470 | 1 / 0 / 19.1 | 4 / 1 / 10.9 |
| 6,560 | 3 / 1 / 15.8 | 3 / 0 / 17.5 |
| 6,580 | 2 / 0 / 12.9 | 3 / 1 / 8.1 |
| **a full loop** | **3 of 6** | **5 of 6** |
| the full set of four inside poles | 1 of 6 | 4 of 6 |
| distance at the pit, mean of the six (Exoside 11.5, today 21.0) | 15.1 | **11.8** |

- **So it is both, and the annealing is the larger part.** At the same count the annealing loses the pit three
  times where the run without it has it, and once it is the other way round. Without the annealing the count alone
  still costs one loop in six. With the annealing off and the pull at 16 the pit is held as well as Exoside holds
  it (11.8 against 11.5).
- **The other settings at the same pit** (runs within 5 percent of the count): today 0 loops in 4 runs (never, now
  solid); the pull at 4, 0 in 2; at 8, 0 in 2; by the place, 0 in 3. **The setting to read with the pull at 16
  (annealing on): 3 in 5** (one of the five lands 7 percent over the count; of the four within 5 percent, 2),
  never the full set of four, distance at the pit 12.2, 10.4, 14.7, 8.1, 10.6 at the five
  typed counts: 11.2 in the mean, at Exoside's level. **The run that was on David's page (typed 5,660, 14.7) is
  the worst of the five**, so the page showed this setting's pit at its worst.
- **What would make it steady.** First, an annealing that spares the pole sets the pull asked for (26.18, item 2):
  it would recover most of the loss, and until it is designed `--no-anneal` is the typed stand-in (27.20 tries it
  on the best setting). Second, for the part that is the count: a field that sees a small feature the same way at
  every count, which means a working mesh that is finer at small features or a pull stiffer there. That part was
  not measured here.
- **The spikes' tips are steady in the bad sense.** In all 48 kept runs of the first sculpt, at every setting, the
  right spike's distance is 12 to 24 in the mean and 48 to 103 in the worst hundredth against Exoside's 8.0 and
  22.1. No setting of this section holds a tip. It is not the pull.
- **Folded quads on the first sculpt, every kept run:** today 0 in 5 runs; the pull at 4, 3 in 3; at 8, 3 in 2;
  at 16, 17 in 6; at 16 with no annealing, 11 in 6; by the place, 1 in 3; **the setting to read with the pull at
  16, 1 in 5**, with the pull by the place 0 in 2. The setting to read's own relaxation (`--relax-shape own`)
  removes nearly all the folds the plain pull adds on this shape.
- **The worst cases on the setting to read** (typed 5,000, one run each): the lumpy ball has 22 poles at the pull
  1, **146 at 16** and 22 by the place, exactly the default's numbers: the sizing does not touch the field, as
  predicted. The plain ball, the coin and student B keep 8 poles at all three. **The bracket: with the pull at 16
  and with the pull by the place the engine drops the pull** (both give the same result, 8 folded quads, against 1
  at the pull 1 on the setting to read and none on today's default). The Goblin Armor: 4 folded quads at the pull
  1, 7 at 16, none by the place (today's default 2).

**27.22 The trial of 27.20, measured: the best setting with the annealing off** (`queue5.sh`, 13:32 to 13:41; nine
runs; three of the first sculpt's five land 6 to 7 percent over the count, so they are read run by run and not
through `out/pooled.txt`, which keeps runs within 5 percent only).

| first sculpt's pit, typed count | annealing ON: inside poles / whole turns / distance after level 2 | annealing OFF |
|---|---|---|
| 5,550 | 2 / 0 / 12.2 | 3 / 2 / 10.4 |
| 5,600 | 2 / 0 / 10.4 | 4 / 2 / 7.6 |
| 5,660 | 3 / 1 / 14.7 | 4 / 2 / 7.2 |
| 5,720 | 3 / 1 / 8.1 | 3 / 1 / 10.0 |
| 5,770 | 3 / 1 / 10.6 | 3 / 1 / 11.6 |
| **a full loop** | **3 of 5** | **5 of 5** |
| distance at the pit, mean of the five (Exoside 11.5) | 11.2 | 9.4 |

| whole shape after level 2, mean / worst hundredth | annealing ON | annealing OFF | Exoside |
|---|---|---|---|
| Chibi | 4.1 / 16.9 | 4.1 / 16.6 | 4.1 / 13.7 |
| **bucket** | 3.8 / 10.7 | **4.3 / 13.5** | 4.1 / 11.3 |
| first sculpt (mean of five) | 5.5 / 23.4 | 5.4 / 23.3 | 5.6 / 21.6 |
| alien tree | 5.9 / 18.4 | 6.2 / 20.3 | 6.0 / 21.2 |
| student C | 5.1 / 15.7 | 5.4 / 17.5 | 5.5 / 16.5 |

- **The pit: 5 of 5 with the annealing off against 3 of 5 with it**, and a distance at the pit under Exoside's. On
  the best setting too, the annealing is what takes the small loop away. The alien tree's knob and pit also come
  closer to Exoside without it (5.7 / 13.4 at the two features against 6.2 / 13.3 with it; Exoside 5.2 / 14.1); the
  knob still has no ring.
- **But switching the annealing off whole is not the cure, by the marks fixed in 27.20:** the bucket, the gently
  lumpy sculpt, gets worse by an eighth in the mean and a quarter in the worst hundredth (and takes 36 seconds
  against 23); the alien tree and student C get about a twentieth worse in the mean and a tenth in the worst
  hundredth; the first sculpt has 5 folded quads in five runs against 1. The Chibi does not change (the warning of
  section 26 does not hold on the setting to read). The engine did not drop the pull in any of the nine.
- **So the annealing does two jobs: it removes pole pairs that a small feature needs, and it removes pole pairs
  that a calm shape is better without.** The cure is an annealing that tells them apart (it spares the pole sets
  the pull asked for, 26.18 item 2), not a switch that is on or off.

**27.23 The verdict, by the marks fixed in 27.8.**
- **Does a stiffer pull work?** Partly. "The features that have no full loop today get one": the first sculpt's
  pit only at 16 and only in 3 runs of 6 (5 of 6 with no annealing); the alien tree's knob in 1 run of 3 at 16 and
  never otherwise; the loops that exist get wider at every value (the Chibi's sockets, the alien tree's pit).
  "The distance at those features after level 2 falls toward Exoside's": on the default it falls a little and
  stays near twice Exoside's (Chibi 7.6 to 7.4 against 3.9; alien tree 10.0 to 8.2 against 5.2; first sculpt 14.5
  to 13.9 against 8.0). It reaches Exoside only on the setting to read (Chibi 3.9, alien tree 6.6, the pit 12.0
  against 11.5), and there the sizing does the larger part.
- **Does it do harm?** Yes, by four marks of the list: the lumpy ball has over 30 poles at every value above 1
  (40, 70, 146); hard-edged parts get folded quads they have not today (the bracket, the Goblin Armor at 8, and 10
  shapes of the corpus at 16, the corpus's folded quads 143 to 535); the ruler's corner error rises by more than a
  tenth on three shapes; the first sculpt gets folded quads. Not by the others: the plain ball and the capsule
  keep 8 poles, no part stops finishing or loses kept edges, the whole-shape distance after level 2 FALLS on every
  shape, the corpus loses no shape and no time.
- **One value or by the shape?** No single value is safe everywhere. The pull has to depend on the PLACE. The one
  such rule that can be typed today (27.12) is safe on gentle lumps and not on hard edges (the corpus's folded
  quads 143 to 263), wins half the gain and no small loop.
- **A new default?** None is proposed. By 27.8 a default is proposed only for a value that works and is safe
  everywhere, and none is. The two candidates and their worst cases:
  - **The setting to read with the pull at 16** (the best by David's picks and by his measure): 146 poles on the
    lumpy ball; on the bracket the engine drops the pull and the result has 8 folded quads; the small pit comes
    and goes with the typed count (3 of 5); the spikes' tips are cut short; up to twice the time; the typed count
    is not delivered (a property of the setting to read); the setting to read has never been run on the corpus and
    is known not to suit hard-edged parts (section 19: the bracket's flat faces).
  - **The pull by the place on the default:** the corpus's folded quads nearly double (39 on one shape); 8 folded
    quads on the Goblin Armor against 2; no small loop; to David's eye about level with today (his picks); it is
    an environment knob of the source, so it cannot be used without a build.
- **What stands as the setting to read on smooth sculpts from now on, typed and opt-in:** the setting to read with
  `--form 16` (`--aniso 1 --size-map --relax-shape own --size-smooth 1.5 --aniso-grade 1.5 --form 16`). It is the
  first engine setting level with Exoside by David's measure over the whole shape on all five smooth bench shapes,
  and the one he put second behind Exoside in four windows. Not for lumpy or hard-edged shapes.

**27.24 Proposed next, nothing started; each is David's word, a design section first, Opus builds from a written
work order.**
1. **Measure where the spikes' tips are lost, stage by stage (no code).** The tips are cut short in all 48 runs of
   the first sculpt at every setting; it is the plainest remaining difference to Exoside (27.19) and it is not the
   pull. The method of section 26: the original, the working mesh, the first map, the cut quads, the finished
   result, at the tip. About an hour.
2. **An annealing that spares the pole sets the pull asked for** (design, then a small opt-in build). The evidence
   is 27.21 and 27.22: the annealing takes the small loop in 3 runs of 6 and in 2 of 5, and switching it off whole
   costs the bucket an eighth of its distance. What it has to tell apart: pole pairs at a feature that bends (keep)
   from pole pairs on calm ground (remove as today).
3. **A pull by the place as a real switch** (design, then a small build): today's pull under 20 degrees a quad, the
   full stiff pull above it with a steeper rise than the square (27.13: at the square, a feature must bend 80
   degrees a quad before it gets the full 16, and no small loop is won), and held at today's value along kept hard
   edges (27.17: that is where the folds come from). Then the lumpy ball, the hard-edged parts and the corpus
   again, with the setting to read as well as the default. Only after that is a default worth discussing.
4. Recorded: the setting to read's own loose ends carry more weight now that the sizing is most of the gain by
   David's measure (the typed count is not delivered: `--size-smooth` stated in quads, 25.9; kept hard edges in
   the sizing, 19); the outside half of Exoside's loops (26: its five-way poles sit 5 to 9 quads out), the likely
   reason the knob has no ring at any pull; the engine dropping the pull on 24 of 54 corpus shapes at today's
   default (27.17), which belongs with item 3.

**How pictures are judged from now on** (David, 12:00: Fable is the first visual verifier; memory
`feedback_fable_first_visual_verifier.md`): the numbers first (loops, his subdivision measure, poles, folded
quads); then Fable's written read of every window, one picture at a time at full size, before any key is opened,
saying where the read and the numbers agree; David sees only the windows with a clear difference or a
disagreement, as LABELLED pictures of his original, Exoside and the engine after Subdivision Surface; no more
five-way rankings of near-identical wireframes; "cannot tell" is a result. Added from today: where a small feature
is the subject, a picture set shows more than one run of a setting or says which run it is.

**27.25 What to hold, and what was not measured.**
- Verified on engine 402c1fb today: every number of 27.10 to 27.22. One run a setting on the controls and the
  hard-edged parts; one to six kept runs a cell on the five smooth shapes; the setting to read with the pull is one
  run a shape except the first sculpt (five).
- The setting to read, with or without the pull, was not run on the corpus. No corpus picture was read; the
  corpus's folded quads were counted, not located. The ruler was not run on the controls or the hard-edged parts.
- The pull above 16 was not run on the bench (64 only by the place). Student A does not finish and the three open
  shapes are refused, as before: four of the ten bench shapes are not in any table.
- The Quadre add-on was not touched and its finishing pass was not run on any of these results.
- David's picks rest on one run a setting; the best setting's pit on his page was its worst of five runs (27.21).
  He has not seen the controls, the hard-edged parts or the corpus.
- Fable's read of the two pages was not fully blind (four Exoside wireframes and one of today's pictures were
  recognised), and on the subdivided spikes it followed the measure and missed what David saw (27.19).
- `QUADRE_FORM_BEND` is an experiment knob of the source read from the environment. Nothing may be built on it
  staying there.

## 28. The ears' tips on the first sculpt: at which stage the engine loses them (2026-11-27, from 14:05, iMac, Fable 5.2 alone; engine 402c1fb; measuring only, no engine code, no build, no default changed)

A side session started from David's main session (step 1 of 27.24, at his word). The fact to explain: on
`B06_firstsculpt` the three "spikes" are EARS (a thin raised rim from the tip down both sides round a hollow), and in
all 48 kept runs of section 27, at every setting, the engine's result after Subdivision Surface level 2 has a blunt,
slightly short tip (27.21), where Exoside keeps all three tips long and sharp and fills the ear's hollow instead.
This section walks one tip through the engine stage by stage, as section 26 walked a loop, and names the stage.
Work folder `ab_harness/work/tips_2026-11-27/` (its `README.md` makes every number again). 28.1 to 28.7 are the
design, written before any run of this section; the findings follow from 28.8. Three trials were added while it
ran, each designed before its own run (28.7b, 28.7c, 28.7d). The paragraphs stand in the order they were written,
so 28.13 and 28.7d stand before 28.11. The verdict is 28.16, the proposals 28.17, what to hold 28.18.

**28.1 What the kept numbers already say, before any new run** (`form_2026-11-27/out/subd_B06_firstsculpt.json`,
the right spike, the feature zone of 27.4, mean / worst hundredth, in hundredths of a quad edge): Exoside as
extracted 6.1 / 20, after level 1 8.2 / 23, after level 2 8.0 / 22. The engine today (f1) 12.3 / 62, 16.4 / 75,
15.9 / 74; the best setting (r_f16) 13.0 / 75, 17.5 / 84, 17.0 / 83. **So most of the gap is in the finished result
BEFORE any subdivision** (62 to 75 of the 74 to 83), and Subdivision Surface adds about a tenth. That zone is a ball
round a point picked on the ear's upper body, not the tip itself, so the tip gets its own measure below.

**28.2 The ears, defined once on the ORIGINAL and never on a result** (`tools/tip_ears.py`, numpy). For each ear:
the **apex** is the original's vertex farthest from the middle of the head among those near the ear; the ear's
**axis** runs from the area-weighted middle of the original's surface within 3 nominal quad edges of the apex to the
apex. Read on the original (150,000 triangles, median edge 0.36 of a nominal quad edge at the count 8,751): the
apexes are at (0.312, -0.530, 7.749), (0.040, -0.177, 8.126) and (0.205, 0.638, 8.180), named ear A (lower left in
the judged window), ear B (middle) and ear C (right, 27's "spike c"). **Each ear is under one quad wide over its last
quad length**: 0.75 to 0.89 of a quad edge wide a quarter of a quad below the apex, 0.86 to 1.09 at half a quad,
1.3 to 1.4 at one quad, 2.1 to 2.4 at two. So the last one to two quad lengths of an ear are narrower than the
quads that have to carry them.

**28.3 The measure** (`tools/tip_measure.py`, in Blender 5.2 LTS for its nearest-point search and its own
Subdivision Surface modifier; one ruler for every stage and both tools; the unit is one quad edge of that run's
FINISHED result, sqrt(area / quads), also for the stages before it, and everything is stated in hundredths of it):
- **short**: how far the surface's own highest point along the ear's axis (within 1.5 quad edges of the axis) lies
  below the original's apex. This is the tip's length lost.
- **gap**: the distance from the original's apex to the nearest point of the surface (at least as large as the part
  of "short" that is not a sideways lean).
- **blunt**: the surface's larger width half a quad edge below ITS OWN highest point (36 rays to the axis), beside
  the original's (0.86 to 1.09 quad edges).
- **cap**: the mean distance from the original's points within 2 quad edges of the apex to the surface (the measure
  of 27.6 on the tip alone).
- for a quad result, **what sits at the apex**: the distance from the apex to the nearest vertex and how many rows
  meet there; where the surface's nearest point falls inside its quad (0 = on an edge, 0.5 = the dead middle); the
  poles within 1, 2 and 3 quad edges of the apex by kind; the whole turns rows of quads make round the ear's axis
  within 4 quad edges of the apex and the pole set within 2 (27.4's two measures, `f_read.py` as it is, the
  feature being the apex with a rim of zero); and the **quads round the ear** one and two quad edges below the
  apex (the quads a plane across the axis cuts there).

**28.4 The stages, each a surface that can be measured.**
1. **W, the working mesh** (the isotropic rebuild; `--work FILE`). If "short" is already large here, the tip is lost
   before any quad exists.
2. **The field at the tip**: its poles are the result's poles (26.13), so they are read off the cut quads: which
   poles sit within 1 to 3 quad edges of the apex, and whether rows ring the ear to its tip. Exoside's result is
   read the same way.
3. **The maps and the whole numbers**: the quads round the ear below the apex, and where the working mesh's own
   tip falls inside a quad of the cut result.
4. **X, the quads as cut, still on the working mesh** (`--no-refine --no-snap`), and **Xs, as cut and snapped onto
   the original** (`--no-refine`). X against W is the extraction's own loss: a tip that falls in the middle of a
   quad is cut off by the quad's flat face.
5. **R, the finished result** (the relaxation and the finishing). R against Xs is the relaxation's loss. Tried with
   switches that exist: `--relax-rounds` 0, 50 and 800 beside the default 200, `--relax-shape` square and own.
6. **Subdivision Surface**: R as it is, at level 1 and at level 2, for the engine and for Exoside. A tip that is
   fine before subdivision and short after it is a layout question, not a position question.
Before trusting that `--no-refine` and `--no-snap` show the same layout: the faces of the three results of one run
must be the same list (checked, 28.8). One intervention on stage 1 with a switch that exists: `--no-s1` hands the
original itself to the layout as the working mesh, so W's loss is zero by construction.

**28.5 The runs.** The first sculpt at the count of 24.10 (8,751, where Exoside's result exists): today's default
at the typed counts 6,350, 6,470 and 6,580, and the best setting (`--aniso 1 --size-map --relax-shape own
--size-smooth 1.5 --aniso-grade 1.5 --form 16`) at 5,550, 5,660 and 5,770, all six kept in 27 within 3 percent of
the count. Each is run again three times (finished with `--work`, `--no-refine`, `--no-refine --no-snap`); the
finished one must equal 27's kept file. The relaxation trials and `--no-s1` at one typed count a setting. Exoside:
its kept result at 8,751 quads, and its kept result at the typed 5,000 as a second sample at its own count. ONE
engine run at a time. Then, only if the sculpt does not separate the stages: section 26's made-to-order cone
spikes (`loops_2026-11-27/`), where the apex is known exactly.

**28.6 The measure checked on known answers before any table is trusted.** (a) The original against itself must read
0 everywhere. (b) The original with every point above a plane half a nominal quad edge below each apex pushed down
onto that plane (a tip cut flat by a known amount) must read short = 50 and gap = 50. (c) One picture: the three
ears in profile, the original's outline with the outlines of two results over it, the numbers beside what the eye
sees.

**28.7 The cup, recorded and not solved** (`tools/tip_cup.py`). In each ear's own frame (along the ear from the
apex to its foot, across it, and out of its open face) the surface is read as a height seen from the open side, in
slices across the ear. In a slice the **lid** is the straight line from the higher rim on one side of the hollow to
the higher rim on the other; the hollow is what lies under the lid. Read on the original and on each result after
level 2: the hollow's volume as a share of the original's, its greatest depth in quad edges, and the share of the
ear's length over which it is deeper than a tenth of a quad edge. A filled ear reads 0. Checked on the original
against itself (100 percent) and against the picture David was shown (Exoside a dimple at the base, the engine's
best about half the length).

**What each outcome would mean, fixed beforehand.** W short: the rebuild is the stage, and the cure is a working
mesh that keeps a sharp tip (finer there, or its nearest point put back on the tip). X much shorter than W: the
extraction is the stage (no vertex on the apex), and the cure is a layout matter (a pole or a ring at the tip, or
quads that shrink toward it), which is the field and the sizing, or a snap of the nearest vertex onto the tip. R
shorter than Xs: the relaxation is the stage. Level 2 much shorter than R with R level with Exoside's: subdivision
itself, a layout question (what sits at the apex and how small the quads there are).

**28.7b One trial added at 14:19, designed before it is run: the working mesh made by hand, finer.** The first
tables (the default's three runs; results in 28.8) say the cut quads sit exactly on the working mesh's own tip and
that the working mesh itself is 63 to 77 hundredths short at ear C, 7 to 31 at ears A and B. The engine's log names
the rebuild's size: 12 triangles per typed quad, an edge of 0.053 here, which is 0.51 of a quad edge and 1.4 times
the original's own median edge (0.037). Half a quad below its apex ear C is 0.69 by 0.52 quad edges across on the
original: one rebuild triangle thick. The density is a constant of the source (`quadre_engine_cli.cpp`, "12 * count"),
not a switch, but the rebuild is a program of its own, so it can be run by hand exactly as the engine runs it
(`isotropic_remesh <original> <out> --edge E --iters 10 --feature 30 --feature-min-len <4 quad edges> --features-out
<file> --inside-guard --snap-side --short-slides --fast-search`) and its result handed to the engine with `--no-s1`.
**Check first:** at the engine's own edge the hand-made mesh must be the engine's working mesh, the same file.
**Then:** the same rebuild at 0.75, 0.5 and 0.35 of that edge (about 1.8, 4 and 8 times the triangles), each
measured as a working mesh (W's "short" against the edge: the dose and the response), and the engine run on the
0.5 one with `--no-s1` at the default and the best setting (one typed count each; the count is typed, so the layout
has the same quad size). In such a run the quads are snapped onto the hand-made mesh, not onto the original: a
stand-in, said in the table. **What would count:** if W's loss at ear C falls with the edge and the finished result
made on the finer mesh keeps that gain, the rebuild is the stage for the thin tip, and what it needs is triangles
at the tip, not everywhere. If the finished result does not follow, a later stage takes it back.

**28.7c A second trial, added at 14:30 and designed before it is run: the tip put back by hand.** The hand-made
rebuilds are in (results in 28.11): at the engine's own edge the hand-made mesh IS the engine's working mesh, the
same file, and at half the edge every tip is whole. A finer rebuild everywhere costs four times the triangles, and
the engine's smoothing reaches are counted in triangles (22.11), so it is not a clean stand-in for a cure. The
smallest thing a cure could be: leave the rebuild as it is and put ONE point per tip back, the working mesh's own
highest point moved onto the original's apex (`tools/tip_back.py`: the same triangles, three coordinates changed).
The cut quads have a point on the working mesh's own tip in 18 cases of 18 (28.9), so the quads should follow.
Run with `--no-s1` at the default (typed 6,470) and at the best setting (typed 5,660), `tipback.sh`; the controls
are the same two meshes untouched, also with `--no-s1` (`workmesh.sh engine`), which must give the engine's own
results up to the snap (onto the working mesh, not the original). **What would count:** the finished tips within
Exoside's 15 to 22 hundredths before subdivision, the same poles and quad count as the control, no folded quad at
the tips, and the hollow not smaller than the control's. Then "the rebuild puts its nearest point back on a sharp
tip" is a cure worth a design section. If the quads do not follow, or the stretched triangles at the tip break the
layout, the cure has to be triangles at the tip (a rebuild finer where the shape is thin).

**28.8 What was run, and the checks** (14:11 to 14:30 PST; every number is made again by `tips_2026-11-27/README.md`).
- `runs.sh`: 18 stage runs and 8 relaxation trials, all finished. **All six finished results EQUAL section 27's
  kept files, byte for byte**, so the stages read here are the stages of the runs David's page and section 27's
  tables were made from. The three results of one run (finished, as cut and snapped, as cut on the working mesh)
  have the same list of quads: one layout seen at three stages. `--relax-rounds 0` gives the same file as
  `--no-refine`. Over the whole result the relaxation moves a point by half a quad edge on average (at most 4.2),
  the snap onto the original by 0.006.
- `--no-s1` on the original itself: the layout failed three times on the sculpt's own uneven triangles ("collapse
  thalf error", then "the region does not unfold into one plane", twice) and the run was stopped by its 300-second
  limit. **The original cannot serve as the working mesh; the rebuild is needed.** The same run at the best setting
  was not made. The intervention on stage 1 became the hand-made rebuilds of 28.7b.
- **The measure on its known answers (28.6):** the original against itself reads gap 0, cap 0 and short -1 (its own
  highest point along the axis lies one hundredth above the apex as defined); the tips cut flat half a quad edge
  below the apex read short 50.0 and gap 50.0 at all three ears, a quarter below 25.0 and 25.0. "Blunt" reads
  0.86, 0.86 and 0.69 quad edges on the original and 1.19, 1.23 and 1.00 on the tips cut by a half.
  Check (c) was made with matched panels in place of an outline drawing (`pics/TIPS_2C...`, 28.15): the picture is
  about five quad edges wide, and the engine's tip of ear C sits about a fifth of the picture below the
  original's where the measure says 80 to 96, Exoside's a twentieth below where it says 26.
- The working mesh, from the engine's own report: the rebuild asks for 12 triangles per TYPED quad and makes about
  14.6. With today's default that is an edge of 0.053 = 0.51 of the finished quad edge (10.4 to 11.1 triangles per
  finished quad). **With the best setting it is coarser, 0.057 = 0.55 of a quad edge (9.3 triangles per finished
  quad)**, because the best setting makes about half again as many quads as are typed and the rebuild goes by the
  typed count. The original's own median edge is 0.037 = 0.36 of a quad edge: the rebuild is 1.4 to 1.5 times
  coarser than the sculpt it rebuilds.

**28.9 The stage walk.** "Short": how far the surface's own tip lies below the original's apex, in hundredths of one
quad edge of that run's finished result. W the working mesh, X the quads as cut on it, Xs as cut and snapped onto
the original, R finished, L1 and L2 after Subdivision Surface (`out/tables.txt`).

| run (typed count) | ear A: W / X / Xs / R / L1 / L2 | ear B | ear C |
|---|---|---|---|
| today's default, 6,350 | 15 / 15 / 15 / 17 / 25 / 25 | 19 / 19 / 19 / 15 / 18 / 18 | 63 / 63 / 63 / 66 / 84 / 84 |
| today's default, 6,470 | 31 / 31 / 31 / 25 / 28 / 28 | 7 / 7 / 7 / 33 / 50 / 50 | 77 / 77 / 77 / 80 / 98 / 98 |
| today's default, 6,580 | 22 / 22 / 22 / 18 / 32 / 31 | 13 / 13 / 13 / 51 / 65 / 65 | 66 / 66 / 66 / 65 / 79 / 78 |
| the best setting, 5,550 | 34 / 34 / 21 / 36 / 49 / 49 | 21 / 21 / 21 / 37 / 41 / 41 | 81 / 81 / 81 / 89 / 96 / 96 |
| the best setting, 5,660 (the run on David's page) | 22 / 22 / 22 / 16 / 27 / 26 | 35 / 35 / 20 / 35 / 43 / 43 | 81 / 81 / 81 / 87 / 95 / 95 |
| the best setting, 5,770 | 19 / 19 / 19 / 19 / 33 / 33 | 29 / 29 / 29 / 30 / 37 / 37 | 74 / 74 / 74 / 73 / 81 / 80 |
| Exoside at 8,751 quads: finished / L1 / L2 | 15 / 17 / 17 | 19 / 20 / 20 | 22 / 26 / 26 |
| Exoside at 7,175 quads | 15 / 18 / 18 | 17 / 20 / 20 | 20 / 25 / 25 |

The means of the three runs of a setting:

| | working mesh | as cut, on it | as cut, snapped | finished | level 1 | level 2 |
|---|---|---|---|---|---|---|
| today's default, all three ears | 35 | 35 | 35 | 41 | 53 | 53 |
| today's default, ears A and B | 18 | 18 | 18 | 27 | 36 | 36 |
| today's default, ear C | 69 | 69 | 69 | 70 | 87 | 87 |
| the best setting, all three ears | 44 | 44 | 41 | 47 | 56 | 56 |
| the best setting, ears A and B | 27 | 27 | 22 | 29 | 38 | 38 |
| the best setting, ear C | 79 | 79 | 79 | 83 | 91 | 91 |
| Exoside (two counts), all three ears | | | | 18 | 21 | 21 |
| Exoside, ears A and B / ear C | | | | 17 / 21 | 19 / 26 | 19 / 25 |

"Gap" (the distance from the apex to the surface) says the same within 5 at every stage, and "cap" (the mean
distance of the tip's last two quad lengths) too: 11 / 14 / 19 for today's working mesh, finished result and level 2,
14 / 14 / 18 for the best setting, against Exoside's 6.5 finished and 8.3 at level 2. More runs of the finished
result, from section 27's kept files: the best setting in five runs is short by 35, 39 and 89 at the three ears at
level 2 (24 to 49, 24 to 48, 80 to 96), today's default in four runs by 27, 39 and 89; the best setting with the
annealing off by 32, 34 and 90. Today's default at the typed 8,751 (11,304 quads, a finer working mesh) by 26, 24
and 66 of its own, shorter, quad edge.

- **The cut quads sit exactly on the working mesh's own tip: X equals W to the hundredth in 18 cells of 18.** The
  working mesh's highest point on each ear IS a point of the cut quads (distance 0 in 18 of 18), and in 16 of the
  18 three rows meet there (in the other two, two: 28.10): the field puts a three-way pole on the tip, the whole
  numbers keep it, and the extraction puts its point on it. **Stages 2, 3 and 4 lose nothing.**
- **About two thirds of the lost length is already missing in the working mesh**: 35 of 53 hundredths with today's
  default, 44 of 56 with the best setting. **On ear C it is four fifths (69 of 87, 79 of 91): the rebuild cuts
  about three quarters of a quad edge off its tip, before any quad exists.** On ears A and B the working mesh is
  short by 7 to 35, which at today's default is Exoside's own level (18 against 17).
- **The snap onto the original** changes nothing in 16 cells and helps in 2 (34 to 21, 35 to 20: the tip's point is
  pulled up the tip).
- **The relaxation costs 6 on average and is erratic**: it moves one ear's tip down by 26 to 38 in two runs of the
  default (ear B: 7 to 33, 13 to 51), by 15 to 16 in three cells of the best setting, and leaves the other 13
  cells within 8 either way (ear A gets a little better in three runs of six).
- **Subdivision Surface costs the engine 12 with today's default and 9 with the best setting, Exoside 3.** Level 1
  already does all of it.
- **Bluntness** (the larger width half a quad edge below the surface's own tip, at level 2; the original 0.86,
  0.86, 0.69): Exoside 0.84, 0.83, 0.69, as sharp as the original; today's default 0.92, 0.91, 1.03; the best
  setting 0.98, 0.98, 1.13. Ear C's tip is half again as wide as the original's.

**28.10 What sits on the tip, and why Subdivision Surface costs the engine more** (`out/tables.txt`, the last two
tables; `tools/tip_apex.py`, `out/apex.txt`).

| the quads as they are, before subdivision | Exoside (two counts) | today's default (three runs) | the best setting (three runs) |
|---|---|---|---|
| three-way poles within one quad edge of the apex, ears A and B | 3 to 4 | 2 to 4 | 3 to 4 (two cells: 1, with a two-edged point) |
| the same, ear C | 4 | 0 to 3 | 0 to 2 |
| whole turns rows of quads make round the ear within 4 quad edges of the apex: ear A / B / C | 4 to 5 / 4 / 3 to 4 | 4 to 6 / 1 to 5 / 1 to 3 | 4 to 5 / 5 to 6 / 1 to 4 |
| quads round the ear one quad edge below the apex: ear A / B / C | 15 to 18 / 12 to 16 / 10 | 9 to 12 / 7 to 9 / 4 to 9 | 10 to 11 / 9 to 11 / 6 to 11 |
| length of the edges that meet at the tip's own point, in quad edges | 0.11 to 0.18 | 0.25 to 0.63 | 0.27 to 0.56 |
| how far the first ring of points lies below the tip, hundredths | 2 to 7 | 5 to 29 | 11 to 22 |
| how far Subdivision Surface's own rule pulls that point down, hundredths | 1 to 5 | 4 to 20 | 8 to 15 |

- **Both tools put the same thing on a tip: a small cap with three or four three-way poles, and rows that go round
  the ear below it.** The engine rings ears A and B to the tip as Exoside does (4 to 6 turns in the last four quad
  lengths in 10 cells of 12). Ear C it rings to the tip in 3 runs of 6; in the other three, one turn only. So "the
  engine rings no spike to its tip" (27.19) holds for ear C in half the runs and not for the other two ears.
- **The difference is the size of the quads at the tip.** Exoside's cap is made of quads a seventh of a quad edge
  long, with half again to twice as many quads round the ear one quad edge down; the engine's cap is made of quads
  a quarter to two thirds of a quad edge long. Subdivision Surface moves a point toward the middle of its
  neighbours, so it pulls the engine's tip down by 4 to 20 hundredths and Exoside's by 1 to 5. The rule's own
  prediction (the last row: 13 and 11 on average for the engine's two settings, 4 for Exoside) matches what was
  measured (12 and 9, against 3). **So stage 6 is a layout matter, as the
  brief expected, and it is the small part: about a fifth of the loss.**
- **Found on the way, a fault of the best setting:** a point where only TWO edges meet sits within one quad edge of
  the apex in 2 runs of 3 (ear B at the typed 5,660, ear A at 5,770; none in today's default). After subdivision it
  shows as a small pinched nipple on the tip (`pics/TIPS_2A...`, run 3). Not counted anywhere before.

**28.13 The cup, recorded and not solved** (`tools/tip_cup_rays.py`, `tools/tip_cup.py`, `out/cup.txt`; the check
picture `pics/TIPS_5_CHECK_the_hollow_as_measured.png`). The measure as it was built, after two tries that the
check picture showed to be wrong (following the hollow's middle up the ear lost it at the ear's inner fold): each
ear is read as a height seen from its open side, in slices across the ear from one quad edge below the apex to one
quad edge beyond the middle of the pit at its foot. On the original, once, the ear's two outer rims in a slice are
the highest point on each side of the line from apex to foot, no farther out than the ear is wide there. Those rims
are the window for every surface, and **the lid is a string pulled tight over the surface inside that window; the
hollow is what lies under the string.** A filled ear reads 0. On the original the hollow holds 1.5, 1.2 and 1.0
quad edges at its deepest (ears A, B, C) and is deeper than a tenth of a quad edge over 4.5, 3.5 and 2.9 quad
edges, about three quarters of each ear's length.

| share of the original's hollow kept, by volume: ear A / B / C, and all three | before subdivision | after Subdivision Surface level 2 |
|---|---|---|
| the engine's working mesh (two runs) | 89 / 88 / 65, all 81 | |
| Exoside (8,751 quads; at level 2 also 7,175) | 74 / 71 / 37, all 61 | 60 / 49 / 26, **all 45** |
| the engine today (one run before; three runs after) | 76 / 76 / 47, all 66 | 50 / 55 / 24, **all 43** |
| the engine's best setting (one run before; FIVE runs after) | 86 / 80 / 58, all 75 | 67 / 60 / 44, **all 57** |
| the best setting with the annealing off (five runs) | | 68 / 64 / 43, all 58 |

The best setting's five runs, one by one, after level 2: ear A 59 to 71 percent, ear B 54 to 67, ear C 31 to 52
(the run on David's page, typed 5,660: 71 / 57 / 31, its ear C the lowest of the five). Greatest depth after
level 2, in quad edges, ears A / B / C: the original 1.51 / 1.20 / 0.98, Exoside 1.00 / 0.64 / 0.34, today 0.77 /
0.71 / 0.24, the best setting 1.05 / 0.77 / 0.44. The length over which the hollow is deeper than a tenth of a quad
edge is about half of the original's for all three (Exoside 50 percent, today 49, the best setting 51).

- **By volume the engine's best setting keeps 57 percent of the hollow, Exoside 45, the engine today 43.** The best
  setting is ahead of Exoside on every ear, by 7 and 11 points on ears A and B and by nearly double on ear C (44
  against 26), and it is deeper on every ear. By this measure Exoside does not fill the ear: its hollow is as
  long as the engine's (about half the original's) and it is shallower and narrower.
- **Subdivision Surface itself takes about a quarter of the hollow from both tools** (Exoside 61 to 45; the best
  setting's one run read both ways, 75 to 53), and the working mesh has already lost a fifth of it (a third on
  ear C).
- **What this number is and is not.** It is one ruler for both tools through one window fixed on the original, so
  the shares can be compared. The volume itself depends on that window (the string reaches from the ear's rim to
  the head where the head stands higher than the rim, near the foot), and it weighs the deep pit at the foot far
  more than the shallow upper hollow David's eye reads as "the cup". It is a record, not a ruler to steer by.

**28.7d A third trial, added at 14:34 and designed before it is run: the finished points placed for the SUBDIVIDED
surface.** The first tip-put-back result is in (28.12): with the working mesh's point on ear B's apex the finished
tip is on the apex to the hundredth, and Subdivision Surface then pulls it down by 23, more than Exoside loses in
all. So a tip in the right place before subdivision is not enough while the quads at the tip are large (28.10).
The engine snaps its points ONTO the original; David's criterion is where the surface lies AFTER Subdivision
Surface. A stand-in, on finished results as they are, no engine run (`tools/tip_fit.py`, in Blender for its
nearest-point search): five rounds of "work out where Subdivision Surface will finally put each point (the
Catmull-Clark rule of 28.10), find the nearest place on the original to that, and move the point by the
difference". The layout does not change, only the positions. Read on the first sculpt's kept results of today's
default and of the best setting: the ears' tips (28.3's measure), the hollow (28.7), David's measure over the whole
shape (27.6: mean and worst hundredth after level 2), and folded quads (`f_read.py`). **What would count:** the
tips' loss after level 2 down to about what the finished result has before subdivision; the whole-shape distance
after level 2 lower and no folded quad more. Then "snap for the subdivided surface" is a finishing step worth a
design section of its own, for every feature and not only tips. A stand-in says nothing about hard edges.

**28.11 The working mesh made by hand (28.7b), measured** (`workmesh.sh hand`, `queue2.sh`, `queue3.sh`;
`work/progress.txt`).
- **The check holds: at the engine's own edge the hand-made rebuild IS the engine's working mesh, the same file,
  byte for byte, at both settings** (`d100` = `f1_c6470_W`, `r100` = `r_f16_c5660_W`).
- **The dose and the response, the rebuild alone** (how far the working mesh's own tip lies below the apex,
  hundredths of a quad edge, ears A / B / C):

| the rebuild's edge | triangles | in quad edges | ear A | ear B | ear C |
|---|---|---|---|---|---|
| the engine's, today's default (typed 6,470) | 94,330 | 0.51 | 31 | 7 | **77** |
| three quarters of it | 166,762 | 0.38 | 15 | 9 | 16 |
| half of it | 373,380 | 0.26 | 1 | 1 | 1 |
| a third of it | 753,822 | 0.18 | 1 | -1 | 0 |
| the engine's, the best setting (typed 5,660) | 82,652 | 0.55 | 22 | 35 | **81** |
| three quarters of it | 145,758 | 0.41 | 12 | 8 | 30 |
| half of it | 327,572 | 0.27 | 1 | 2 | 6 |

  Half a quad edge below its apex the original's ear C is 0.69 by 0.52 quad edges across and ears A and B 0.86 by
  0.76. In rebuild triangles: **a tip two triangles thick is kept (within 15), one and a half triangles thick loses
  7 to 35, one triangle thick loses about three quarters of a quad edge.** Picture, labelled:
  `pics/TIPS_4_WORKING_MESH_tip_of_ear_C.png`.
- **The engine run on the finer rebuild, with `--no-s1`** (one typed count a setting; finished A / B / C, then after
  level 2; in such a run the quads are snapped onto the hand-made mesh):

| | working mesh | finished | after level 2 | quads | seconds |
|---|---|---|---|---|---|
| today's default, the normal run (typed 6,470) | 31 / 7 / 77 | 25 / 33 / 80 | 28 / 50 / 98 | 8,654 | 24 |
| the same working mesh handed over with `--no-s1` (the control) | 31 / 7 / 76 | 35 / 49 / 123 | 40 / 61 / 132 | 8,536 | 24 |
| three quarters of the edge | 15 / 9 / 17 | **16 / 14 / 31** | **21 / 15 / 47** | 9,116 | 55 |
| half of the edge | 1 / 1 / 1 | did not finish: the layout ran out of its 150-second cap on four times the triangles | | | |
| the best setting, the normal run (typed 5,660) | 22 / 35 / 81 | 16 / 35 / 87 | 26 / 43 / 95 | 8,760 | 35 |
| the control | 22 / 35 / 81 | 30 / 35 / 88 | 36 / 45 / 95 | 8,790 | 32 |
| three quarters of the edge | 13 / 9 / 32 | **20 / 16 / 39** | **26 / 22 / 43** | 10,073 | 77 |
| Exoside | | 15 / 19 / 22 | 17 / 20 / 26 | 8,751 | |

- **The finished result follows the working mesh.** With the rebuild at three quarters of its edge ears A and B
  come out at Exoside's level after subdivision (21 / 15 and 26 / 22 against 17 / 20) and ear C at about half of
  what it loses today (47 and 43 against 98 and 95; Exoside 26). In every one of these runs too, the cut quads
  have their point on the working mesh's own tip (30 cells of 30 with the six runs of 28.9 and the trials of
  28.12), with three rows meeting there on the finer rebuild that was read (the default's). **Stage 1 is confirmed by intervention as the stage that loses the thin
  tip.**
- **What a finer rebuild everywhere costs:** 1.8 times the triangles, twice the seconds, and with the best setting
  15 percent MORE QUADS at one typed count (10,073 against 8,790), because the sizing's smoothing reaches are
  counted in triangles (22.11, 25.9); so that run is not at an equal count and its "whole shape" gain (5.4 / 21.9
  after level 2 against the control's 5.9 / 24.7) is partly the count. At half the edge the layout does not
  finish. A rebuild finer everywhere is the stand-in, not the cure.
- **The control tells something of its own.** The engine's own working mesh handed over with `--no-s1` rounds its
  whole numbers a little differently (8,536 quads for 8,654; the surface it measures is the working mesh's, half
  a percent smaller) and is a seventh layout of the default. In it the as-cut tips are again exactly the
  working mesh's (31 / 7 / 76), and **the relaxation then pulls ear B's tip down by 42 and ear C's by 47** (to 49
  and 123). So the relaxation's loss at a tip (28.9: 6 on average, 26 to 38 at one ear in two runs of six) can be
  half a quad edge.

**28.12 The tip put back by hand (28.7c), measured** (`tipback.sh`, `queue3.sh`). The working mesh's own highest
point moved onto the apex at each ear (by 20 to 86 hundredths), nothing else changed.

| | as cut (the best setting's control: its working mesh; its as-cut quads were not run) | finished | after level 2 | quads | hollow kept, percent (A / B / C) | whole shape after level 2 |
|---|---|---|---|---|---|---|
| today's default, the control | 31 / 7 / 76 | 35 / 49 / 123 | 40 / 61 / 132 | 8,536 | 48 / 49 / 10 | 7.5 / 40.8 |
| today's default, the tips put back | 0 / 0 / 0 | 17 / 0 / 46 | 37 / 22 / 79 | 8,345 | 33 / 40 / 17 | 8.0 / 46.1 |
| the best setting, the control | 22 / 35 / 81 | 30 / 35 / 88 | 36 / 45 / 95 | 8,790 | 63 / 53 / 29 | 5.9 / 24.7 |
| the best setting, the tips put back | 0 / 0 / 0 | **6 / 16 / 35** | **14 / 28 / 49** | 8,973 | 65 / 38 / 40 | 6.1 / 25.9 |

- **The quads follow: the cut quads have a point exactly on each apex (0 / 0 / 0 at both settings).** With the
  best setting the finished tips come out at 6, 16 and 35 and, after subdivision, at 14, 28 and 49: ear A ahead of
  Exoside, ear B near it, ear C at half of today's loss. Same poles (333 against 337), no folded quad, the hollow
  the same on average (48 percent against 48) and not ear by ear (ear B loses 15 points, ear C gains 11).
- **But a single point pulled out is not a tip a layout likes.** At ALL SIX tips the point on the apex has only two
  edges (a doublet on a needle of stretched triangles), not the three-way pole of a real tip. The relaxation then
  pulls the tips back by up to 46 (6, 16 and 35 with the best setting; 17, 0 and 46 with the default). And with today's default the layout with the pull failed on that mesh ("no loop
  through thalf"), so the engine dropped the pull by its own fallback (91 poles for 130), and the whole shape got
  worse (8.0 / 46.1 against 7.5 / 40.8).
- **By the marks fixed in 28.7c: the quads do follow, and the stretched triangles do trouble the layout.** So
  "put one point back" is not the cure as it stands. What a tip needs in the working mesh is its shape, a few
  triangles round it, which is what the finer rebuild gives (three-way poles on every tip, the relaxation costing
  1 to 14).

**28.14 The points placed for the SUBDIVIDED surface (28.7d), measured** (`tools/tip_fit.py`, five rounds, on kept
finished results; `fit/`, `out/subd_fit.json`, `out/subd_fit_exo.json`, `out/subd_fit_trials.json`,
`out/cup_trials.txt`). The same step was run on Exoside's own result, so that what belongs to the step is not
booked as the engine's.

| the first sculpt, after Subdivision Surface level 2 | whole shape: mean / worst hundredth (27.6) | tips short: A / B / C | hollow kept, percent: A / B / C | folded quads |
|---|---|---|---|---|
| Exoside as it is (8,751 quads) | 5.6 / 21.6 | 17 / 20 / 26 | 58 / 50 / 24 | 0 |
| Exoside, placed | 1.6 / 16.8 | 0 / 2 / 15 | 88 / 86 / 51 | 10 |
| today's default as it is (three runs) | 7.1 / 40.4, 7.1 / 39.6, 7.0 / 39.2 | 28 / 44 / 87 | 51 / 53 / 27 (one run) | 0, 0, 0 |
| today's default, placed | 2.7 / 29.7, 2.6 / 28.0, 2.5 / 26.3 | 17 / 35 / 78 | 80 / 82 / 53 (one run) | 3, 2, 3 |
| the best setting as it is (three runs) | 6.0 / 26.3, 5.4 / 23.0, 5.3 / 23.1 | 36 / 40 / 90 | 67 / 60 / 43 | 0, 1, 0 |
| the best setting, placed | 1.7 / 19.8, 1.6 / 17.5, 1.6 / 19.1 | 27 / 32 / 81 | 88 / 86 / 70 | 8, 6, 8 |
| the best setting on the engine's own working mesh (`--no-s1`), placed | 1.7 / 18.0 | 16 / 31 / 84 | 91 / 85 / 52 | 6 |
| the best setting, the tips put back (28.12), placed | 1.7 / 18.3 | **0 / 17 / 44** | 91 / 66 / 74 | 7 |
| the best setting on the rebuild at three quarters (28.11; 10,073 quads), placed | 1.4 / 15.7 | **9 / 8 / 37** | **92 / 89 / 80** | 2 |

- **The whole-shape distance after level 2 falls to under a third**, for every result it was tried on: 5.4 to 1.6
  in the mean with the best setting, 7.1 to 2.6 with today's default, and Exoside's own 5.6 to 1.6. The worst
  hundredth falls by a fifth to a third (the best setting from 23 to 26 down to 18 to 20; Exoside 21.6 to 16.8).
- **The hollow kept rises from 57 to 81 percent** (the best setting's three runs; Exoside 44 to 75): placing the
  points for the subdivided surface gives back most of what Subdivision Surface takes (28.13).
- **At the tips it gives back what Subdivision Surface takes and no more**: about 10 hundredths (56 to 47 with the
  best setting, 53 to 43 with the default). It cannot bring back what the working mesh has cut: ear C stays 70 to
  91 short. On Exoside's result, whose tips are nearly whole, it brings them to 0, 2 and 15.
- **It is a step either tool's result can be given, so it is no advantage of the layout.** With it the best
  setting and Exoside are level in the mean (1.6 against 1.6) and Exoside is a little ahead in the worst
  hundredth (16.8 against 17.5 to 19.8) and far ahead at the tips. Whether Exoside does anything of the kind
  itself is not known; its result as shipped reads 5.6.
- **The stand-in does harm by the mark fixed in 28.7d**: 2 to 8 folded quads a run where there were 0 or 1 (10 on
  Exoside's), and in the pictures the ears' flanks are lumpy (`pics/TIPS_6...`, `TIPS_7...`). It moves every point
  freely with no regard for the quads' shape. A real step has to hold the quads' shape while it fits (inside the
  relaxation, which already knows how), and has to be shown not to fold.
- **The two cures add up, on a stand-in.** The best setting on the rebuild at three quarters, then placed: tips 9,
  8 and 37 (Exoside as it is 17, 20, 26), the hollow 92, 89 and 80 percent (Exoside 58, 50, 24), the whole shape
  1.4 / 15.7 (Exoside 5.6 / 21.6), 2 folded quads, and 15 percent more quads than Exoside, which is not a fair
  count. At a fair count (8,973 quads; the tips put back, then placed): tips 0, 17 and 44, the hollow 91, 66 and
  74, the whole shape 1.7 / 18.3, 7 folded quads. **Both say the same about David's "split the difference": the
  tip and the cup are not a trade in the engine. The tip is lost before any quad is drawn and the cup is kept by
  the layout and the placing, so a cure for one costs the other nothing.** One caution, from 28.12: with the tips put
  back by hand ear B's hollow came out at 38 percent against the control's 53 and below all five kept runs of the
  best setting (54 to 67), in the one trial that also put a two-edged point on each tip. The mean over the three
  ears did not fall in any trial (48 against 48; 65 with the finer rebuild). "Not a trade" is the mechanism and
  the average; ear by ear it is not yet proven.

**28.15 The pictures, and Fable's read of each** (labelled, so not blind; one picture at a time; the form described
before judging; numbers were read first).
- `pics/TIPS_1_LABELLED_the_three_ears.png` (the three ears whole, all tips inside the picture; the judged window
  cut two tips off at its edge). The original: three thin pointed tips, a raised rim down both sides, a hollow
  with an inner fold. Exoside: three long pointed tips, each ear a smooth cone with a round dimple at its foot,
  ear C's dimple faint. The best setting (the run on David's page): the ears keep a rim and a wide cup; ears A and
  B end in rounded tips a little short of Exoside's; **ear C ends in a blunt knob about three quarters of the way
  up.** Today's default: the same tips, shallower cups. Agrees with the numbers (C 95 against 26).
- `pics/TIPS_2C_LABELLED_tip_of_ear_C.png` (six panels: the original, Exoside, three runs of the best setting,
  today). The original's tip is a thin blade; Exoside's a slightly thicker point nearly as high; **all four engine
  panels end in a thick rounded stump, a fifth of the picture lower**, flat-topped in run 1, with a sloping
  shoulder in run 2, tallest in run 3. A clear case, the same in every run.
- `pics/TIPS_2A...` and `TIPS_2B...` (ears A and B). Exoside's tip is the original's, a touch lower and rounder.
  The engine's are a little lower and rounder again. On ear A run 1 of the best setting is plainly cut (a slanted
  flat top; 49 by the measure) and run 3 has a small pinched nipple (the two-edged point of 28.10); on ear B the
  four engine panels differ from Exoside's by little. **A small difference: I would not call ears A and B from
  the pictures without the numbers (35 and 39 against 17 and 20).**
- `pics/TIPS_3C_STAGES_tip_of_ear_C_r_f16_c5660.png` (one run, six panels). The original's blade; **the working
  mesh already ends in a blunt, flat-topped stump three triangles wide, a fifth of the picture lower**; the quads
  as cut sit on that stump with a pole on its top; the finished quads are the same; after subdivision the stump
  is rounded. Exoside's quads, last: a fan of long thin quads running up to a small cap at the full height. The
  picture shows the stage as plainly as the table. `TIPS_3B...` shows the same for ear B with a far smaller loss.
- `pics/TIPS_4_WORKING_MESH_tip_of_ear_C.png` (the rebuild at four triangle sizes). At today's size a flat-topped
  stump; at three quarters a point nearly at full height; at a half and a third the original's blade, and at a
  third the ear's inner fold as well.
- `pics/TIPS_6_LABELLED_TRIAL_the_three_ears_with_both_cures.png` and `TIPS_7_LABELLED_TRIAL_tip_of_ear_C_with_
  both_cures.png` (the trials of 28.14, marked TRIAL). With either pair of cures ear C's tip is a point again,
  near Exoside's height, and all three ears show the original's rim, inner fold and deep hollow, which neither
  Exoside nor today's best setting shows. **And the ears' flanks are lumpy, with a dent on ear B and a small
  facet on ear C's tip**: the stand-in's cost, as the folded quads say. A picture of where the cures point, not
  of a result to hand to anyone.
- `pics/TIPS_5_CHECK_the_hollow_as_measured.png`: the check of the cup measure, not for judging.
**For David, the clear cases:** `TIPS_1`, `TIPS_2C`, `TIPS_3C`, `TIPS_4`, and the two TRIAL pictures. Ears A and
B (`TIPS_2A`, `TIPS_2B`) are "cannot tell at a glance", said so.

**28.16 The verdict.**
- **The stage: the working mesh.** The tips are lost in the engine's own rebuild of the sculpt in even triangles,
  before the flow field, the maps or any quad. About two thirds of the lost length is already missing there (35 of
  53 hundredths of a quad edge with today's default, 44 of 56 with the best setting), and four fifths on the
  thinnest ear (69 of 87, 79 of 91), the one section 27 called "the right spike". Sure of this: read on six runs
  at three ears, the cut quads on the working mesh's own tip in 30 cells of 30, and confirmed by intervention
  (the rebuild at three quarters of its edge, or three points put back, each brings ear C from about 95 to under
  50 after subdivision with the best setting, and ears A and B to Exoside's level or near it).
- **Why:** the rebuild's triangle is half a quad edge long (and with the best setting 0.55, because its size goes
  by the typed count while that setting makes half again as many quads as are typed). That is 1.4 to 1.5 times
  coarser than the sculpt it rebuilds. A tip one triangle thick loses three quarters of a quad edge; two triangles
  thick, it is kept.
- **Not the stage:** the flow field (a pole on the tip), the maps and the whole numbers (the pole stays), the
  extraction (a point on the working mesh's tip, every time), the snap. This is why no setting of sections 22 to
  27 moved the tips: they all act after the rebuild.
- **Two smaller parts, both real:** Subdivision Surface (12 with the default, 9 with the best setting, Exoside 3),
  a layout matter, the quads at the engine's tip being two to four times as long as Exoside's; and the relaxation
  (6 on average, up to 47 at one ear in one run), which lets a tip's point slide down the ear. No value of
  `--relax-rounds` or `--relax-shape` moves the tips by more than 4, nor does `--no-anneal`.
- **Exoside is not perfect either:** it loses a fifth of a quad edge at every tip (15 to 22 finished, 17 to 26
  after subdivision), and it loses more of the hollow than the engine's best setting (45 percent kept against 57).
- **The cup:** recorded in 28.13. The best setting 57 percent of the original's hollow by volume after level 2,
  Exoside 45, today's default 43.
- **A switch that exists and moves the tips: none.** A higher typed count gives a finer rebuild and shorter
  losses (the default at the typed 8,751: 26, 24 and 66 of its own shorter quad edge), which is the same finding
  from the other side and not a setting.

**28.17 What a cure would be. Proposed, nothing built; each is David's word, a design section first, Opus builds
from a written work order.**
1. **A rebuild that keeps thin tips: triangles where the shape is thin, not everywhere** (stage 1; the large
   part). The stand-in says what it has to deliver: a tip at least two triangles thick half a quad edge below its
   apex. Finer everywhere is not it (twice the time, the count rises, the layout stops finishing at half the
   edge), and one point pulled back is not it (a two-edged point on a needle, 28.12). The design question is how
   the rebuild knows where it is thin (the sculpt's own points that end up far from the rebuilt surface are
   already counted in the rebuild's log line, "far="), and what a locally finer working mesh does to the
   smoothing reaches that are counted in triangles. Opt-in, results byte-identical without the switch. With it:
   the first sculpt again, then the made spikes of section 26, then the bench.
2. **A one-line matter inside the same design: the rebuild's size by the count the pass aims at, not by the typed
   count.** Today the best setting works on a mesh a tenth coarser than the default's at the same finished count.
3. **Points placed for the subdivided surface, inside the relaxation** (stage 6, and far more than tips: the
   whole-shape distance under David's test to under a third on the stand-in, the hollow kept from 57 to 81
   percent). It needs a design that holds the quads' shape while it fits and a proof that it does not fold; its
   own bench on the five smooth shapes; and the question of what it does at kept hard edges. It is the one item
   here that could move every shape, and it is the least proven: one sculpt, one stand-in, folds and lumps.
4. **The relaxation holds a tip's point** (stage 5): a point at a sharp tip stays there while its neighbours
   move, as corners stay put in the add-on's own finishing pass. Small, and it removes the erratic part.
5. **Recorded, not next:** quads that shrink toward a tip as Exoside's do (it is the sizing again, and it can
   only be read once the working mesh has triangles at the tip); the two-edged points of the best setting (2 runs
   of 3 here); ear C ringed to its tip in only half the runs.
Items 2 and 3 of 27.24 (the annealing that spares what the pull asked for; the pull by the place) stand as they
were. In what order these go is David's call; by size of what he can see, item 3 here and item 1 here come first.

**28.18 What to hold, and what was not measured.**
- One sculpt, three ears. No other shape was read. The law "two triangles thick" rests on these three tips at
  seven triangle sizes; the made-to-order cone spikes of section 26 were NOT run again (the sculpt separated the
  stages by itself), so the law is not checked on a shape with a known answer.
- Six stage runs (three typed counts a setting); the finished results of five runs of the best setting and four of
  the default; the trials of 28.11, 28.12 and 28.14 are ONE run each.
- Exoside: its two kept results (8,751 and 7,175 quads), no new run, so its own scatter at a tip is two samples.
- The `--no-s1` trials snap the quads onto the hand-made working mesh, not onto the original, and their controls
  are a different layout from the normal run (a different rounding). They are compared with their controls.
- The run on the rebuild at three quarters with the best setting has 15 percent more quads than its control.
- The stand-in of 28.14 has no guard on the quads' shape; its folded quads were counted, not located; it was run
  on the first sculpt only, never on a hard-edged part, a lumpy shape or the bench. Its numbers say what the step
  is worth trying for, not what a built step would give.
- The cup's number depends on a window fixed on the original and weighs the pit at the foot most (28.13).
- Seconds were taken with measuring going on beside some runs and are rough.
- No engine code, no build, no commit, no default changed; the Quadre add-on not touched; nothing written to the
  external drive. Engine HEAD 402c1fb, tree clean.

## 29. One bench, two questions: the engine's best beside what students have, and the placing step beyond one sculpt (2026-11-27, from 21:38, iMac, Fable 5.2 alone; engine 402c1fb; measuring only, no engine code, no add-on code, no build, no default changed)

A side session started from David's main session at his word of 21:37 ("go ahead with the measuring job"). Work
folder `ab_harness/work/fit_2026-11-27/` (its `README.md` makes every number again). 29.1 to 29.5 are the design,
written before any measure of this section was run (the Quadre runs of 29.2 were started while they were being
written: they are specified by section 7C of `QUADRE_SCULPT_MODE_DESIGN_2026-11-27.md`, not here). Findings from 29.6.

**29.1 The two questions.**
1. **Is the engine's best setting better than what students have (Quadre 0.4.7)?** Owed since 14:12. The
   specification is section 7C of the Sculpt mode note, followed as written, with what counts as "better" fixed
   there beforehand: on a shape the engine is better when its mean after Subdivision Surface level 2 is lower than
   0.4.7's by more than the measure's own scatter (0.2 in the mean, 2 in the worst hundredth, 27.11), it has no
   more folded quads, and David's eye does not put 0.4.7 ahead; the claim stands if that holds on at least four of
   the five shapes and no shape is clearly worse.
2. **Does the placing step of 28.14 hold beyond one sculpt?** It was ONE sculpt and one trial each, with lumpy
   flanks seen only in pictures and folded quads counted, not located. Here: the same step, unchanged, on four
   tools' results on five sculpts and on controls, each read before and after.

**29.2 The results that are compared** (five smooth bench shapes at the ONE count per shape of 24.10: Chibi 5,948,
bucket 4,657, first sculpt 8,751, alien tree 7,470, student C's one copy 7,140; inputs: the five lines of
`form_2026-11-27/bench.sh`).
- **What students have: Quadre 0.4.7**, from `quadre-v0.4.7.zip` unzipped to a scratch folder, the real operator
  run headless in Blender 5.2 LTS by `QUADRE_ENGINE/bench/run_op.py` as it is, no symmetry, landed within 2 percent
  of the count in up to four tries (`t_next.py`), otherwise marked "closest" (`q1_runs.sh`). The kept 0.4.7 results
  in `ab_harness/work/bench/` are at the typed 5,000 (and the Chibi and student C with symmetry), so they are not
  at these counts and new runs are needed.
- **What students would get next: Quadre 0.4.12**, the same way from `quadre-v0.4.12.zip`.
- **The engine's best**: the kept files `form_2026-11-27/bench/<shape>_r_f16_c<typed>.obj` (Chibi c4660, bucket
  c4020, first sculpt c5660, alien tree c4620, student C c4760). No engine run.
- **Exoside**: its kept results named in the same `bench.sh` lines. No Exoside run.
- **Controls, for question 2**: the gently lumpy ball, the plain ball, the coin (a rounded rim on flat faces), the
  bracket (hard edges) and Suzanne (open borders, several pieces). Quadre 0.4.7 and 0.4.12 one run each at the
  typed 5,000, no symmetry; the engine's kept results of 27.7 (`form_2026-11-27/harm/<shape>_r_f16.obj`, and for
  the bracket also `_f1`, since at the pull 16 the engine drops the pull there); Exoside's kept results where one
  exists (the bracket and Suzanne in `bench/`, with symmetry on X; the coin in `thinquads_2026-11-24`).

**29.3 The placing step, as run.** `tips_2026-11-27/tools/tip_fit.py` has the first sculpt's file written into it,
so as it stands it can only place points against the first sculpt. It stays as it is. `tools/fit_place.py` is that
file with ONE change, the original is an argument, and one more printed line (the seconds of its rounds; `diff`
shows nothing else). **Check before any table:** on the first sculpt's kept results `fit_place.py` must write the
same files as `tips_2026-11-27/fit/`, byte for byte. Five rounds, as in 28.14. What the step is, in one line: where
Subdivision Surface will finally put each point (the Catmull-Clark limit rule for a point inside a mesh of quads),
the nearest place on the original to that, and the point moved by the difference. Known beforehand from reading
the code, to be measured and not assumed: (a) the limit rule it uses is the one for a point INSIDE the mesh; at an
open border Blender's own rule is a different one (a border behaves as a curve of its own), so border points are
placed for a surface Blender does not make; (b) the same holds for a point on a face that is not a quad; (c) it
knows nothing of hard edges: under a plain Subdivision Surface a hard edge rounds off, and the step will push the
points beside it outward to make up for that; (d) nothing holds the quads' shape or stops a fold.

**29.4 The measures, before and after the step** (each on one ruler for every tool).
1. **David's subdivision test**, unchanged: `form_2026-11-27/tools/f_subd.py` (the distance from the original's
   points to the result after Subdivision Surface, hundredths of a quad edge: the mean and the worst hundredth,
   whole shape and at the judged features of `form_2026-11-27/out/features.json`), level 2, with level 1 and the
   result as it is (level 0) recorded beside it. **Level 0 matters here**: the step buys its gain under
   Subdivision Surface by moving the points OFF the original, so the mesh as it is must get worse; by how much is
   what a student sees who does not turn Subdivision Surface on.
2. **Poles, quads, corners, folded quads**: `form_2026-11-27/tools/f_read.py`, unchanged.
3. **Folded quads, LOCATED** (`tools/fit_measure.py`, new, in Blender for its nearest-point search). The fold rule
   is `f_read.py`'s own (a corner that turns against the quad's own diagonal normal), and its count must equal
   `f_read.py`'s on every result. For each folded quad: its face number (the step keeps the face list, so a fold
   after the step is matched to the same quad before it), where it is, the nearest judged feature and the distance
   in rim radii, the original's bend there, how thin the quad is (shortest side over longest), and how far it lies
   off the original. Beside it, **what a fold looks like once Subdivision Surface is on: "flipped" faces**, the
   faces of the level 2 surface that face AWAY from the original (more than 90 degrees), counted and as an area in
   quads. A picture of the worst one.
4. **Lumps** (new; section 28 only saw them in pictures). A lump shows in a shaded picture because the surface
   faces a little the wrong way, not because it lies far off: a surface can pass through every point of the
   original's and still wobble between them. So the measure is **the angle between the subdivided surface's own
   smooth normal and the original's smooth normal at the nearest place**, in degrees, weighted by area over the
   level 2 surface: the mean and the worst hundredth. Read three ways: over the whole shape; at each judged
   feature; and over **calm ground**, the part of the original where no normal within one nominal quad edge is more
   than 20 degrees off. On calm ground the original has no detail a quad could miss, so every degree there is a
   lump or a slope the quads put in. Beside it the share of calm ground more than 10 degrees off. **What would count
   as lumps from the step:** the calm-ground mean or worst hundredth higher after the step than before it by more
   than the difference between two runs of one setting (read off the first sculpt's five kept runs of the best
   setting).
5. **The mesh as it is, off the original** ("cage"): how far the result's own points lie from the original, mean
   and worst. Before the step this is about 0 (the tools snap their points onto the original).
6. **Open borders** (Suzanne): how far the result's border points, and the level 2 surface's border points, lie
   from the original's own border line.
7. **Hard edges** (the bracket, the coin): how far the original's hard edges (two faces meeting at 30 degrees or
   more) lie from the result as it is and from the level 2 surface. Under a plain Subdivision Surface a hard edge
   is rounded whatever the tool; the question is what the step does to it.
8. **The seconds** of the step's five rounds (the printed line of `fit_place.py`), and of each Quadre run (the
   operator's own time as `run_op.py` prints it).

**29.5 The new measures checked on known answers before any table is trusted** (`tools/fit_check.py` makes the
shapes, `check/`).
- A flat square in fine triangles as the original, and over it a grid of quads with a wave 20 quads long and a
  fiftieth of a unit high: its steepest slope is 3.60 degrees and its mean slope 2.29. The lump measure, read on
  the grid as it is, must give those two numbers, and 0 on the same grid left flat.
- The flat grid pulled in by 2 percent about its middle: the border measure must read one quad edge of the
  original grid (102 hundredths of its own shrunk quad edge) at every border point.
- The flat grid with one point moved one and a half quad edges sideways: exactly 2 folded quads, both beside the
  moved point, and the same count from `f_read.py`.
- The first sculpt's kept trial of 28.14 (`tips_2026-11-27/fit/`), whose picture `TIPS_6` shows lumpy flanks on
  the ears: the lump measure at the three ears is read before and after, and what it says is put beside that
  picture. If the measure does not see what the picture shows, that is said, and the picture stays the judge.

**29.7 A guarded placing step, designed at 21:52 before it is run** (a stand-in of this section's own,
`tools/fit_guard.py`; `tip_fit.py` and `fit_place.py` stay as they are; no engine code, no add-on code). The first
tables are in (results in 29.8 to 29.11) and say where the plain step goes wrong: (1) at an open border it throws
the border points more than a quad edge off the border (Suzanne), as 29.3 (a) expected; (2) on a hard-edged part it
moves the points of the kept edges off the original; (3) its new folded quads sit almost only where the original
bends very hard inside one quad edge (a thin rim, a tip, a crease) and at quads that were thin or folded already;
(4) on calm ground the lump measure finds nothing. So the guard is three holds and nothing else:
- **Border points are not moved.** A tool puts them on the original's border; the points beside them are inside
  the mesh, where the limit rule used is the right one.
- **Points on a kept hard line are not moved** (a switch, `hard`). The add-on knows its kept lines; the stand-in
  takes them from the original: a point with a hard edge of the original (30 degrees or more) within a twentieth
  of a quad edge. The switch is for hard-edged parts only: a dense sculpt has such edges in its surface noise
  (745 on the Chibi, 2,743 on the first sculpt), which are not kept lines.
- **No new fold, by construction** (`fold`). After a round's moves are worked out, every quad that is folded with
  them and was NOT folded before the step began gets the moves of its four points halved; this is repeated, and
  after four halvings those points are not moved at all in that round. A quad that was folded before the step is
  left to the tool that made it.
- One more, tried separately because it costs fit (`cap`): no point ends farther from where it started than half
  the length of its own shortest edge, so two ends of a short edge cannot pass each other.
**The runs:** the plain step, then `border`, `border fold`, `border fold cap` on the five sculpts' four tools'
results, Suzanne and the lumpy ball; `border hard fold` on the bracket. **What would count:** on the closed
sculpts the folded quads after the step no more than before it, with the whole-shape mean after level 2 within a
tenth of the plain step's and the worst hundredth no worse; on Suzanne the border where the tool put it and the
worst hundredth no worse than before the step; on the bracket the kept edges where the tool put them. If the fold
guard costs the worst hundredth (the folds sit at the features where the step gains most), that is the finding.

**29.6 What was run, and the checks** (21:40 to 21:56 PST; every number is made again by `fit_2026-11-27/README.md`).
- `q1_runs.sh`: Quadre 0.4.7 and 0.4.12, each from its zip unzipped to the session's scratch folder (nothing
  installed, David's Blender and add-ons not touched), 22 runs on the five sculpts and 10 on the controls, 7 to 18
  seconds each. **All ten sculpt runs LANDED within 2 percent of the shape's count** in one to three tries
  (`q/chosen.txt`). On student C, the lumpy ball, the plain ball, the coin and Suzanne, 0.4.12 gives the SAME FILE
  as 0.4.7, byte for byte; on the other four sculpts and the bracket the two differ.
- **`fit_place.py` equals `tip_fit.py`:** on the first sculpt's best-setting result and on Exoside's it writes the
  same files, byte for byte, as `tips_2026-11-27/fit/` (`out/check_same_as_tip_fit.txt`).
- **The new measures on their known answers (29.5):** the flat grid reads 0 lumps; the wave reads a mean slope of
  2.23 degrees and a steepest of 3.54 where the known answers are 2.29 and 3.60 (2 to 3 percent low, which is the
  grid's own smooth normal averaging the slope over neighbouring quads at 20 quads a wave); the grid pulled in by
  2 percent reads its border 102.0 hundredths off at every border point; the grid with one point moved reads
  exactly 2 folded quads, both beside the moved point, and `f_read.py` counts the same 2. The fold count of
  `fit_measure.py` equals `f_read.py`'s on all 92 results.
- The placing step on 46 results (`fit.sh place`), then `f_subd.py`, `f_read.py` and `fit_measure.py` on each
  result and its placed twin. The step's five rounds take **0.04 to 0.18 seconds** a result (the search tree on
  the original is built once on top of that); every limit point ends within a few thousandths of a unit of the
  original.
- No Exoside run, no engine run. The engine's seconds are those of section 27's bench (another hour of the same
  day); the Quadre seconds are the operator's own. Another session ran short Blender tests on this Mac at 21:38 to
  21:40, before the queue started; the queue waited for a free machine.

**29.8 Question 1: the engine's best beside what students have** (`out/tables.txt`, table 1; after Subdivision
Surface level 2; David's measure, hundredths of a quad edge, mean / worst hundredth; smaller is better).

| | Quadre 0.4.7 (students now) | Quadre 0.4.12 (next) | the engine's best | Exoside |
|---|---|---|---|---|
| Chibi | 7.4 / 49 | 7.2 / 44 | **4.1 / 17** | 4.1 / 14 |
| bucket | 4.6 / 18 | 4.5 / 19 | **3.8 / 11** | 4.1 / 11 |
| first sculpt | 8.1 / 49 | 8.4 / 51 | **5.4 / 23** | 5.6 / 22 |
| alien tree | 8.0 / 46 | 7.5 / 37 | **5.9 / 18** | 6.0 / 21 |
| student C | 7.6 / 33 | 7.6 / 33 (the same file) | **5.1 / 16** | 5.5 / 17 |
| at the judged features, mean: Chibi sockets / first sculpt (8 features) / alien tree knob and pit | 14.9 / 23.3 / 19.0 | 11.5 / 18.7 / 12.5 | 4.0 / 12.8 / 6.2 | 3.9 / 8.0 / 5.2 |
| folded quads, the five shapes | 5 / 0 / 5 / 1 / 4 | 0 / 0 / 3 / 2 / 4 | 0 / 0 / 1 / 0 / 0 | 0 / 0 / 0 / 0 / 0 |
| poles | 46 / 80 / 160 / 136 / 131 | 54 / 78 / 78 / 260 / 131 | 60 / 82 / 337 / 268 / 138 | 79 / 68 / 317 / 228 / 135 |
| quads made against the count, percent | +1.0 / +0.9 / +0.7 / +1.0 / +1.6 | +1.4 / +0.4 / -2.0 / -1.1 / +1.6 | -3.0 / +1.4 / +0.1 / -3.1 / +1.1 | 0 |
| typed to get there | 5,860 / 4,740 / 8,590 / 7,370 / 7,090 | 6,230 / 4,640 / 8,540 / 6,930 / 7,090 | 4,660 / 4,020 / 5,660 / 4,620 / 4,760 | |
| seconds | 9 / 9 / 14 / 14 / 15 | 11 / 10 / 17 / 17 / 15 | 16 / 24 / 39 / 32 / 18 | not timed |

- **By the marks fixed beforehand (7C), the engine's best is better than Quadre 0.4.7 on five shapes of five.**
  Its mean is lower by 0.7 to 3.3 (the scatter is 0.2): a sixth lower on the bucket, a quarter to nearly a half
  lower on the other four. Its worst hundredth is a third to three fifths of 0.4.7's (the scatter is 2). It has
  fewer folded quads on four shapes and the same on the fifth (none). On the Chibi and the alien tree it does
  this with 4 percent FEWER quads than 0.4.7 (its count landed 3 percent low, 0.4.7's 1 percent high).
- The third mark, David's eye: he has not looked yet. Fable's own read (29.13) puts 0.4.7 ahead in no picture.
- **At the features David judges the gap is larger than over the whole shape**: 0.4.7 lies three to four times as
  far off as the engine's best at the Chibi's sockets and the alien tree's knob and pit, and nearly twice at the
  first sculpt's features. Its ears on the first sculpt are short stumps and its small pit is nearly gone (29.13).
- **Quadre 0.4.12 is not a different result in kind**: level with 0.4.7 over the whole shape (within 0.5 either
  way), closer at the features on the Chibi and the alien tree, one run each, and on student C the same file.
- **What 0.4.7 has that the engine's best has not** (from this table alone): it lands on the count that is typed
  (the engine's best is typed two thirds to five sixths of the count it makes), and it is quicker: the engine
  takes a fifth longer to nearly three times as long. Everything else it has (open shapes, hard edges, symmetry, pieces) is section 1 of the Sculpt
  mode note and was not measured here.
- The engine's best is level with Exoside over the whole shape, as in 27 (the same files).

**29.9 Question 2: the placing step on the five sculpts** (`out/tables.txt`, table 2; before -> after the step;
after Subdivision Surface level 2; mean / worst hundredth).

| | Quadre 0.4.7 | Quadre 0.4.12 | the engine's best | Exoside |
|---|---|---|---|---|
| Chibi | 7.4 / 49 -> **2.2 / 36** | 7.2 / 44 -> 1.8 / 33 | 4.1 / 17 -> 0.6 / 12 | 4.1 / 14 -> 0.6 / 7 |
| bucket | 4.6 / 18 -> **0.7 / 8** | 4.5 / 19 -> 0.7 / 10 | 3.8 / 11 -> 0.4 / 3 | 4.1 / 11 -> 0.5 / 4 |
| first sculpt | 8.1 / 49 -> **3.3 / 39** | 8.4 / 51 -> 3.5 / 37 | 5.4 / 23 -> 1.6 / 18 | 5.6 / 22 -> 1.6 / 17 |
| alien tree | 8.0 / 46 -> **2.2 / 31** | 7.5 / 37 -> 1.9 / 24 | 5.9 / 18 -> 0.9 / 8 | 6.0 / 21 -> 1.0 / 9 |
| student C | 7.6 / 33 -> **1.6 / 21** | (the same file) | 5.1 / 16 -> 0.7 / 5 | 5.5 / 17 -> 0.7 / 6 |
| folded quads, before -> after, the five shapes | 5>8 / 0>0 / 5>21 / 1>7 / 4>11 | 0>2 / 0>0 / 3>5 / 2>3 / 4>11 | 0>0 / 0>0 / 1>6 / 0>0 / 0>0 | 0>10 / 0>0 / 0>10 / 0>0 / 0>0 |
| at the judged features, mean: Chibi / first sculpt / alien tree | 14.9>4.1 / 23.3>16.8 / 19.0>9.0 | 11.5>2.0 / 18.7>13.1 / 12.5>4.0 | 4.0>0.4 / 12.8>7.3 / 6.2>1.5 | 3.9>0.4 / 8.0>3.3 / 5.2>0.9 |

- **The step holds beyond one sculpt.** On every one of the 20 results the mean after level 2 falls to between a
  tenth and two fifths of what it was (0.4.7: to 30, 15, 41, 28 and 21 percent). The first sculpt, the shape of
  28.14, is the one where it gains LEAST. The worst hundredth falls by a fifth to seven tenths. The five kept runs of
  the best setting on the first sculpt agree with each other (1.55 to 1.72 in the mean after the step).
- **Quadre 0.4.7 with the step lies closer to the original, on average, than the engine's best or Exoside as they
  are, on all five shapes** (2.2 / 0.7 / 3.3 / 2.2 / 1.6 against the engine's 4.1 / 3.8 / 5.4 / 5.9 / 5.1).
- **In the worst places it does not get there.** Its worst hundredth after the step (36 / 8 / 39 / 31 / 21) is
  still one and a third to twice the engine's best as it is (17 / 11 / 23 / 18 / 16) on four shapes of five; only
  on the bucket is it ahead. And at the first sculpt's judged features it stays behind (16.8 against 12.8), at
  the alien tree's too (9.0 against 6.2). **The step moves points; it cannot make a feature the layout did not
  draw**: 0.4.7's ear stumps stay stumps, its lost pit comes back as a slot (29.13).
- **The two add up.** The engine's best with the step: 0.4 to 1.6 in the mean and 3 to 18 in the worst hundredth,
  level with Exoside with the same step (0.5 to 1.6 and 4 to 17).
- Level 1 says the same as level 2 (0.4.7 after the step 2.6 / 1.0 / 3.8 / 2.7 / 2.1).

**29.10 What the step costs on the sculpts: folds, lumps, the mesh as it is** (`out/tables.txt`, tables 2, 4, 5).
- **Folded quads, located.** Over the 20 sculpt results the step makes 75 NEW folded quads, on 11 results; nine
  results get none (the bucket with every tool; the engine's best on four shapes of five). **66 of the 75 sit
  where the original bends by 60 degrees or more inside one quad edge** (the middle one: 118 degrees), which on
  these sculpts means a thin ear, a tip or a crease, and 73 of the 75 are thin quads (shortest side under half
  the longest). Three sit on calm ground, two of them beside a quad that was folded already. Where they are: on the first
  sculpt at the three ears and at a fourth thin tip on the far side (0.4.7: 9 new on ear C, 5 on ear B, 3 on ear A;
  the engine's best: 5, at ears B and C and that fourth tip; Exoside: 7 at the fourth tip, 2 at ear C, 1 at ear
  B); on the Chibi at two mirrored places below the head where the original bends by 110 to 176 degrees inside a
  quad edge (Exoside's 10, 0.4.12's 2; not looked at in a picture) and beside 0.4.7's own folded quads; on the
  alien tree and student C at strong bends away from the judged features (not looked at in a picture). **Quadre's results fold most (36 new on 0.4.7,
  14 on 0.4.12, 5 on the engine's best, 20 on Exoside)** because they carry thin features on fewer and thinner
  quads. Picture of the worst, 0.4.7 at ear C: `pics/FIT_WORST_1...` and `FIT_WORST_1b...`.
- **"Flipped" faces after subdivision** (the level 2 faces that face away from the original) turned out a poor
  measure: it reads up to 107 BEFORE the step (11 to 107 on the first sculpt), because the nearest place on the original
  to a thin ear's face is often on the ear's far side. Its change is under half a quad of area either way on 19
  of the 20 sculpt results; the one it flags is Exoside's Chibi (26 to 176 faces, 4.5 quads of area, where one
  point moves three quad edges), and among the controls Suzanne (29.11).
- **Lumps: the measure finds none.** The angle between the subdivided surface's normal and the original's FALLS
  with the step on every one of the 20 results, over the whole shape (0.4.7: 1.6 to 1.1 degrees on the Chibi, 3.6
  to 2.3 on the first sculpt) and on calm ground (the mean about halves: the first sculpt 1.39 to 0.65; the worst
  hundredth 6.3 to 4.2), far outside the difference between runs (the five runs of the best setting: calm mean 1.27
  to 1.46 before, 0.60 to 0.68 after). The lumpy ball, the control made for this, agrees (1.55 to 0.66). **So the
  step does not make lumps on calm ground; it removes the slopes Subdivision Surface put there.** The lumps of
  28.15 are real and they are somewhere else: on the ears, on the thin places where the folds sit. There the
  measure does not separate them from the gain (the kept trials of 28.14 read 11.6 / 17.8 / 19.2 degrees at the
  three ears before the step and 8.0 / 15.8 / 16.3 after it, better on average, where the picture `TIPS_6` shows
  lumpy flanks). By 29.5's own rule the picture stays the judge there (29.13).
- **The mesh as it is, with no Subdivision Surface, does not get worse on average.** The step moves each point 3
  to 6 hundredths of a quad edge off the original on average (the worst point: 0.2 to 0.9 of a quad edge, at the
  thin places; 1.6 on Exoside's Chibi). The distance of the original to the mesh as it is stays level or falls a little (0.4.7: 4.4 to
  3.8, 2.6 to 2.6, 5.5 to 5.3, 4.9 to 4.6, 4.4 to 3.8), because a flat quad drawn on a round surface lies inside
  it and the step lifts it out. This was expected to be a cost (29.4, item 1) and is not one, on smooth sculpts.
- The quads keep their shape on average (corner error up by 0 to 0.3 degrees; the points move 3 to 6 hundredths
  of a quad edge on average).

**29.11 The controls** (`out/tables.txt`, tables 3 and 4).
- **The lumpy ball, the plain ball, the coin: no harm, the same gain.** No folded quad made, by any tool's
  result. After level 2 the lumpy ball goes from 2.4 / 8 to 0.6 / 3 (0.4.7's result; the engine's and Exoside's
  alike), the plain ball from 2.0 / 3 to 0.1 / 0.2, the coin from 3.2 / 14 to 0.3 / 2. A ball is the textbook
  case: Subdivision Surface shrinks it, and the step puts the points a little outside so the surface lands on it.
- **The bracket (hard edges): wrong as it stands.** On a hard-edged part nearly everything David's measure reads
  after a plain Subdivision Surface is the rounding of the hard edges (0.4.7: 18.6 / 49, the original's hard
  edges 17.9 hundredths off the subdivided surface). The step chases that: it pushes the points beside every edge
  outward (the worst point half a quad edge off the part, 48 hundredths, where the tool had it within 8), moves
  the kept edges themselves off the original (their worst hundredth from 5 to 11), and adds folded quads to a
  result that already has many (0.4.7: 35 to 38, 10 of them new; 0.4.12: 29 to 37). A student holds a hard edge
  under Subdivision Surface with a crease or a bevel, not by moving points, so the "gain" here (18.6 to 12.0) is
  not a gain anyone wants.
- **Suzanne (open borders): broken as it stands. This is the step's worst case.** The border points are thrown a
  whole quad edge off the border on average (2 hundredths before, 110 after; the worst 275) and the subdivided
  surface with them, a point moves nearly three quad edges, 382 faces of the subdivided surface turn inside out
  (32 quads of area), the worst hundredth gets WORSE (34 to 43) though the mean still falls (6.7 to 3.1), and the
  folded quads go from 5 to 11. Exoside's Suzanne breaks the same way. The cause is the one 29.3 (a) named: the
  step works out where Subdivision Surface will put a border point with the rule for a point inside the mesh.
  Picture: `pics/FIT_WORST_2...` (torn rims round both eyes).

**29.12 The guarded step (29.7), measured** (`guard.sh`, `out/guard_tables.txt`; "plain" gives the placing step's
own file on all 31 results it was checked on).

| after level 2: mean / worst hundredth, folded quads | before the step | the step as it is | with the fold guard | with the fold guard and the cap |
|---|---|---|---|---|
| Chibi, 0.4.7 | 7.43 / 49.0, 5 | 2.22 / 35.9, 8 | 2.23 / 37.0, 4 | 2.33 / 38.8, 5 |
| first sculpt, 0.4.7 | 8.08 / 49.2, 5 | 3.34 / 38.5, 21 | 3.36 / 38.9, 4 | 3.44 / 39.4, 5 |
| alien tree, 0.4.7 | 7.97 / 46.3, 1 | 2.23 / 31.4, 7 | 2.24 / 31.6, 1 | 2.31 / 34.2, 1 |
| student C, 0.4.7 | 7.60 / 32.9, 4 | 1.58 / 20.9, 11 | 1.60 / 21.0, 4 | 1.63 / 21.7, 4 |
| first sculpt, the engine's best | 5.42 / 23.0, 1 | 1.60 / 17.5, 6 | 1.60 / 17.5, 1 | 1.62 / 18.0, 1 |
| first sculpt, Exoside | 5.58 / 21.6, 0 | 1.61 / 16.8, 10 | 1.61 / 16.9, 0 | 1.67 / 17.7, 0 |
| Chibi, Exoside | 4.10 / 13.7, 0 | 0.58 / 7.3, 10 | 0.50 / 6.2, 0 | 0.40 / 3.8, 0 |
| Suzanne, 0.4.7 (border points held in the last two columns) | 6.68 / 33.7, 5 | 3.11 / 42.8, 11 | 1.98 / 21.0, 2 | 2.01 / 21.7, 3 |
| Suzanne, Exoside (the same) | 5.00 / 23.6, 0 | 2.34 / 38.0, 6 | 1.08 / 13.6, 0 | 1.10 / 14.3, 0 |
| bracket, 0.4.7 (border and hard-edge points held) | 18.64 / 49.3, 35 | 12.04 / 33.2, 38 | 18.72 / 49.2, 35 | not run |

- **The fold guard does what it was designed to do, at no cost in fit.** On all 20 sculpt results the folded
  quads after the step are no more than before it (on three of Quadre's results one fewer: the step undoes one of the tool's own
  folds), the mean is within 0.02 of the plain step's and the worst hundredth within 0.4, except 0.4.7's Chibi
  (plus 1.1, inside the measure's scatter of 2) and Exoside's Chibi (better: 0.58 / 7.3 to 0.50 / 6.2). The bucket and the lumpy
  ball give the plain step's numbers. By the marks of 29.7 it passes.
- **Holding the border points cures the open shape.** Suzanne's border stays where the tool put it (2 hundredths
  off, the worst 6, as before the step), the inside-out faces go from 382 to 6, the worst lump on calm ground
  from 68 degrees to 3.7 (3.9 before the step), and the step then helps Suzanne as it helps a closed shape: 6.7 /
  34 to 2.0 / 21 with 2 folded quads where there were 5.
- **The cap is not worth its cost.** It takes a little fit everywhere (the mean up by up to 0.10, the worst
  hundredth by up to 2.6) and prevents nothing the fold guard has not already prevented. The one place it helps
  is Exoside's Chibi (3.8 in the worst hundredth), the result with a point that moves three quad edges.
- **On the bracket the holds leave nothing to gain and are still not clean.** With the kept edges held (279 to
  779 points) the edges stay where the tool put them and the number returns to what it was before the step (18.7
  / 49): all of the "gain" was the rounding of the edges. The points BESIDE the edges are still pushed off the
  flat faces (the worst 41 hundredths of a quad edge). **The rule for a part with kept hard lines is to leave it
  alone**, which the add-on can tell (it keeps those lines itself).
- **What the guard does not cure: the look of a thin feature drawn with too few quads.** `pics/FIT_WORST_1...`:
  0.4.7's ear C is a stub of a dozen quads; with the step its quads turn into a crumple of thin spikes, and with
  the guarded step the folded count is back to the tool's own and the crumple is nearly the same. After
  subdivision the stub is a wrinkled stub either way, where 0.4.7 as it is gives a smooth blunt thumb. The count
  of folded quads is met and the picture is not better. A real step needs more than "no fold" at a place like
  this: a limit on how far the points of a thin feature may leave each other, or no move at all where the mesh
  is too coarse for what the original does there. Not designed here.

**29.13 The pictures, and Fable's read of each** (labelled, so not blind; numbers were read first; one panel at a
time at full size for the close-ups, the whole-shape sheets at half size; `pics/`, panels in `pics/panels/`). One
run of each tool; the engine's is the run of David's earlier pages (for the first sculpt's pit that run is the worst
of the best setting's five, 27.11).
- **The first sculpt's three ears** (`FIT_CLOSE_firstsculpt_ears_AS_THEY_ARE.png`). The original: three tall thin
  pointed ears with a raised rim and a deep hollow, two round pits on the body. Quadre 0.4.7: three short stumps
  about half as tall, ear A a rounded thumb with no hollow, ear C a lump with a loose flap beside it; the pits on
  the body are faint dents. The engine's best: three tall cones with a wide cup, tips rounded, ear C short.
  Exoside: three long sharp cones with a small dimple. **A clear case: 0.4.7 is far behind both.** With the step
  (`..._TRIAL...`): 0.4.7's stumps stay stumps and get creases and wrinkles, while the pits on the body come back
  crisp; the engine's best keeps its ears, deepens the cups, and gets a pinched notch on ear B's tip, a cut flat
  top with a wavy flank on ear A and wrinkles on ear C (the lumps of 28.15, on the plain best result too);
  Exoside's ears keep their sharp tips and gain the rim and hollow nearly to the tip. **With the step Exoside's
  result is the closest of all seven panels to the original; the engine's best is close with faulty tips;
  0.4.7's ears are not helped.**
- **The Chibi's eye socket, from the front** (`FIT_CLOSE_chibi_eye_left...`). The original: a raised rim all
  round a flat-bottomed socket with a crisp inner edge. 0.4.7: the rim is gone at the top and the sides and left
  as a soft lip below; the inner edge is rounded off. The engine's best: an even raised rim all round, a little
  softer than the original. **Clear: the engine ahead.** 0.4.7 with the step: the rim is back on three sides and
  the inner edge is crisper, with an uneven rim at the upper left. Closer than 0.4.7 as it is; less even than the
  engine's best as it is.
- **The alien tree's knob and pit** (`FIT_CLOSE_alientree_knob_pit...`). The original: a round knob standing
  clear, a deep pit with a raised rim, small bumps round them. 0.4.7: soft swellings; the knob a faint highlight,
  the pit a shallow swirl with no bottom, the small bumps gone. The engine's best: a clear round knob (smaller
  than the original's) and a clean round pit with its rim. **Clear: the engine ahead.** 0.4.7 with the step: the
  knob is back as a soft bump and the pit has a rim and a hollow again, but a diagonal crease runs across the
  pit's bottom (the rows cross the pit instead of going round it) and fine stripes show on the knob's flank.
  Much closer than 0.4.7 as it is; behind the engine's best as it is.
- **The first sculpt's pit** (`FIT_CLOSE_firstsculpt_pit...`). The original: a round pit with a crisp rim. 0.4.7:
  nearly gone, a faint dent. 0.4.7 with the step: a hollow again, as a narrow upright slot, the wrong shape. The
  engine's best (its worst run for this pit): a soft oval hollow. **Clear: 0.4.7 behind, with or without the step.**
- **The whole shapes** (`FIT_SHEET_...`). Chibi: 0.4.7 has wrinkles round the neck, softer sockets and no mouth;
  the engine and Exoside are clean with the mouth. First sculpt: 0.4.7's ears are stubs and its pits fainter.
  Alien tree: 0.4.7 loses most of the small pits and bumps on the head and the arm; the engine and Exoside keep
  them. Student C: 0.4.7's brow marks and cheek dots are softer, a small difference. **Bucket: cannot tell at
  this size** (the numbers: 4.6 against 3.8). In no picture is 0.4.7 ahead of the engine's best.
- **The worst cases** (`FIT_WORST_1`, `1b`, `2`): read in 29.12 and 29.11. Suzanne's torn eye rims are a clear
  case, and so is their cure. The ear's crumple is clear, and the guard does not cure it.
- Not looked at: the Chibi's socket from the side beyond a glance at the sheet, 0.4.12's pictures (none were
  made), the engine's best and Exoside with the GUARDED step, the bracket, the coin, the balls.
**For David, the clear cases, labelled:** `FIT_CLOSE_firstsculpt_ears_AS_THEY_ARE`, `FIT_CLOSE_alientree_knob_pit_
AS_THEY_ARE` and its `TRIAL`, `FIT_CLOSE_chibi_eye_left_AS_THEY_ARE` and its `TRIAL`, `FIT_CLOSE_firstsculpt_ears_
TRIAL`, `FIT_WORST_2` (Suzanne). "Cannot tell": the bucket.

**29.14 The verdict.**
- **Question 1: yes.** On smooth, closed sculpts the engine's best setting is better than what students have, on
  five shapes of five by the marks fixed beforehand, and in every picture Fable read; most at small features
  (ears, pits, a knob), least on the gently lumpy bucket. David's eye is the mark still open. It costs one and a
  quarter to nearly three times the wait and a count that does not land where it is typed, and it covers none of
  what only today's Quadre does.
- **Question 2: the step holds on smooth closed shapes, and not as it stands anywhere else.** It held on all five
  sculpts, for all four tools, and on the lumpy ball, the plain ball and the coin: the average distance under
  David's test falls to a tenth to two fifths on the sculpts, the worst places by a fifth to seven tenths, the surface faces the
  original better everywhere it was measured, and the mesh as it is does not get worse. It takes a fifth of a
  second. As it stands it tears open borders (its worst case), it moves kept hard edges and bulges the faces
  beside them, and it folds thin quads at thin features (75 new folds on 11 of 20 sculpt results, most on
  Quadre's own). Three holds cure the first, make the second harmless, and bring the third's count to zero; what
  is left is the crumpled look of a thin feature drawn with too few quads.
- **Does the step on the add-on's own result give students most of the gain without the new engine? On average
  yes, and more: where it matters most to the eye, no.** Quadre 0.4.7 with the step lies closer to the original
  on average than the engine's best or Exoside as they are, on all five sculpts, and the calm parts and the
  medium features (a socket's rim, the pits on a body) visibly come back. But its worst places stay about as far
  off as before (a quarter to a half better, against the engine's half to two thirds), and a small feature its
  layout missed stays missed: the ears stay stumps, the lost pit becomes a slot, the pit on the alien tree gets a
  crease across it. The engine's gain is in the layout (rows round a feature, quads where the shape is small);
  the step's gain is in where the points sit. They are different gains and they add up.
- **Its worst case, said once:** an open shape with the step as it stands (borders thrown a quad edge off, 30 to
  40 quads of surface inside out). With border points held: a thin feature on too few quads (wrinkles; on 0.4.7's
  results at every thin ear and limb).
- **Where it would live.** It needs numpy and Blender's nearest-point search, both of which the add-on's own
  finishing pass (`quadre/relax.py`) already uses, and that pass already knows its border points, its kept hard
  lines and its mirror planes, which are exactly the three things the holds need. So it could be part of the
  add-on on every platform students use, with no new program. That is a design to write, not a result: the
  holds were tried in a stand-in that finds borders and hard lines by itself, never inside the add-on, never with
  symmetry, never on a shape in several pieces other than Suzanne.
- No default is proposed, for the engine or for the add-on.

**29.15 What to hold, and what was not measured.**
- ONE run of each tool a shape (five runs of the engine's best on the first sculpt only). How far two runs of
  Quadre 0.4.7 at neighbouring counts differ was not measured, so the differences between 0.4.7 and 0.4.12 are
  not read.
- The inputs are the bench's 150,000-triangle files. The one extra 0.4.7 run on a denser file that section 7C
  calls worth adding was NOT made.
- The engine's seconds come from section 27's bench at another hour; Exoside was not timed.
- The engine's count is 3 percent low on the Chibi and the alien tree (its kept "closest" runs).
- David has not seen any picture of this section. Fable's reads were made with the labels on.
- The lump measure does not see the lumps on thin features; there the pictures judge, one run each.
- "Flipped faces" is a poor measure on thin features (29.10) and is kept only as a flag for the two gross cases.
- Hard edges: one part (the bracket); the stand-in takes kept lines from the original's own 30-degree edges, which
  is not how the add-on knows them. Open borders: one shape (Suzanne, with symmetry on X for Exoside's result).
- The guarded step: the pictures of its results were made for 0.4.7's ear C and for Suzanne only.
- Nothing was run on the corpus, on thin shells, with symmetry, or through the add-on. The step was never run
  inside `relax.py`. Whether the step should come before or after the add-on's mirror and weld was not looked at.
- Not tried: more or fewer than five rounds; the step with a crease-aware rule for hard edges; a fit that reads
  the subdivided surface at more places than one a point.
- No engine code, no add-on code, no build, no commit, no default changed; no Exoside run; David's Blender and
  his installed add-ons not touched; nothing written to the external drive. Engine HEAD 402c1fb.
