# Quadre engine, stage 1: the engine follows the form. Design note (2026-11-10, iMac Davids-iMac, Fable 5.2)

Stage 1 of the order proposed in `QUADRE_STRATEGY_AUDIT_2026-11-09.md` (section 5). David's go, 11-10 morning: "keep
pushing the dev, especially on Quadre, on what needs to happen next to get us again to our main goal, which is parity
with Exoside." Design first, then code, one change at a time, the suite before and after each. Everything here is built
behind a switch; with the switch off the engine's output stays byte for byte what it is at 14f1617.

**Status, 11-10 late morning: built and measured.** Results, the gate and the pictures:
`QUADRE_ENGINE_STAGE1_NOTES_2026-11-10.md`. The chosen setting is `--form 1 --count-requantize`, still opt-in.

Not yet seen by David's eye: the three blind sheets of stage 0 are still unranked. If his ranking says the probe was
aimed wrong, this stage is re-aimed before anything becomes a default.

---

## 1. Plain English

**What is wrong today.** The engine reads the shape's own directions (round a socket, along a limb) and then lets them
leak into the grid from far away, as a faint hint. Nothing holds a quad to the direction of the surface it sits on. So
the grid comes out very smooth and very calm: few poles, rows that run straight across an eye socket instead of round
it.

**The change.** One new term: each patch of surface pulls the grid toward its own direction, and pulls harder where
the surface has a clear direction (a limb, a socket rim, a groove) and not at all where it has none (a ball, a flat).
One number sets how strong the pull is. Off, the engine is exactly today's.

**What the first test showed, and what it got wrong.** Last night's quick version rang the eye sockets and levelled the
bucket with Exoside on the ruler. This morning I ran it on a plain ball, which has no direction anywhere and should
come back as a cube-like grid with eight poles. It came back with 114 poles: the quick version decided "clear
direction" by ranking each shape's faces against each other, so on a ball it promoted the noise. The design below
measures clarity against the surface itself, so a ball stays a ball. This is the control rule from the audit doing its
job on day one.

**What it costs.** More poles make the grid-flattening step slower, and the quad count's first try lands low. Both
have a cause now (section 6) and the count has a cheap fix that is part of this stage.

**How we will know.** Five plain control shapes with known right answers, then the bench sculpts against Exoside on
the ruler, then a blind sheet of finished results for David. The gate is in section 8.

---

## 2. What the field solve does today

`build_guided_field` (`QUADRE_ENGINE/src/quadre_base.h`) solves, for one complex number x per face of the working mesh
(the cross's direction to the fourth power):

    (L0 + w P) x = g + w P C

- `L0`: the connection Laplacian with unit weights. It asks neighbouring faces to agree.
- `g`: the guidance, the shape's own direction per face (metriko's per-face estimate, smoothed at two radii and
  blended, steps C3 and A2), scaled to unit total length. **It enters only on the right-hand side.**
- `w P C`: the hard-edge pull of Phase B, on the faces that touch a marked or detected edge.

Only the direction of x is kept. With the guidance as a source and no term that ties x to it locally, the answer is
the guidance spread across the whole surface by the inverse of `L0`: its lowest, smoothest modes dominate. In the
language of the screened solve below this is the limit of zero stiffness. F1's annealing (on by default since 11-08)
then smooths further. The tables said so all along: 14 poles on the bucket where Exoside has 68, loops 19 degrees off
the form where Exoside's are 12.

---

## 3. The change: a local pull with a stiffness, in quad units

### 3.1 The solve

Minimise "neighbours agree" plus "each face stays near its own direction":

    E(x) = x' L0 x  +  sum over faces of  s_i | x_i - d_i |^2   (+ the hard-edge pull, unchanged)

    (L0 + S + w P) x = g + S d + w P C,     S = diag(s_i),   d_i = the unit guidance direction of face i

- `d_i` is today's blended guidance, normalised per face. Nothing about how the direction is read changes.
- **Today's faint hint `g` stays on the right-hand side** (added after the first runs, 11-10): the first build dropped
  it, and a gentle setting then came out calmer than today's engine (Chibi, stiffness 0.1: 40 poles against today's
  48), and a shape with no clear direction anywhere would have had nothing to solve for. With `g` kept, stiffness 0
  is today's solve, a small stiffness is a small change, and a ball gets today's field exactly.
- The annealing loop runs the same proximal steps on the new energy: `(M + tau (L0 + S + wP)) x = M x_unit + tau (g / s +
  S d + wPC)`, then unit length, as F1 does.

### 3.2 The stiffness, in quads

Inside the base the working mesh is already measured in quad edges (`run_base` divides the positions by the quad edge),
so a length of 1 is one quad. For a mesh of near-equilateral triangles of area A, the unit-weight Laplacian is
`-(A / sqrt 3)` times the smooth one. A pull of `s` per face then lets the field drift from the local direction over a
length `sqrt(A / (sqrt 3 s))`. Turning that round:

    s_i = K * A_i / sqrt 3 * c_i          K = the form stiffness, c_i = the confidence of face i (3.3)

The field settles onto the shape's own direction within about `1 / sqrt K` quad edges where the confidence is full.
`K` is the one knob: `--form K` on the command line, 0 = off (today's solve, byte-identical). Because it is in quad
units it means the same thing at 1,500 quads and at 20,000, and on a coarse or a fine working mesh.

Where last night's probe sits on this scale (its number was per mesh face, not per quad): its 0.05, 0.2 and 1 are
K = 1.1, 4.5 and 23, drift lengths of about 0.9, 0.5 and 0.2 quads. So the probe only tested tight settings. The sweep
adds the gentler ones: K = 0.1 and 0.3 (drift over about 3 and 2 quads).

### 3.3 The confidence: how clearly the surface has a direction, measured against the surface itself

The probe used `min(1, size of the guidance / the 60th percentile of sizes on this shape)`. That ranks a shape's faces
against each other, so on a shape with no direction the top 40 percent of the noise gets full weight. Measured this
morning with the probe build (`controls/probe/`): the ball has 8 poles without the term, 114 with the probe at 0.05 and
172 at 0.2; the lumpy ball 8 without, 96 at 0.05.

The replacement is a ratio that needs no ranking. Per face, metriko's estimate is `D_i`, with `|D_i| = A_i (k1 - k2) /
2`: the face's area times half the difference of the two principal curvatures. The same three dihedral angles give
`S_i = A_i (k1 + k2) / 2`. So `|D_i|^2 + S_i^2 = A_i^2 (k1^2 + k2^2) / 2`: all the bending the face has, with or without a
direction. Both are smoothed over the same small radius as the sharp guidance (`guidance_lo`), and:

    rho_i = | smooth(D^2)_i |  /  ( smooth(|D|^2 + S^2)_i  +  eps * mean over the shape of (|D|^2 + S^2) )
    c_i   = min(1, rho_i / rho_0)

- A cylinder gives rho = 1/2, a saddle 1, a sphere 0. `rho_0 = 0.25`: half a cylinder's clarity is already full weight.
- The numerator is the smoothed complex value, so directions that disagree inside the radius cancel. Incoherent noise
  loses weight by itself.
- The `eps` term (0.05) is a floor: a face with far less bending than the shape's average (a flat, where the ratio would
  be noise over noise) gets no pull.
- Nothing depends on the quad count or on a percentile of the shape.

**The discount for gentle form (added 11-10, after Exoside ran on the controls).** The ratio alone passed the ball
but not the lumpy ball: Exoside draws 12 poles there (it ignores gentle lumps), the engine drew 34 at stiffness 0.3
and 86 at 1. Measured in the engine's own units, the lumps bend 5 to 10 degrees more one way than the other across
one quad edge; the Chibi's sockets 24 to 58, the bucket's valleys 13 to 32, the armor 30 to 130. So:

    c_i = min(1, rho_i / rho_0) * min(1, (dk_i / 20 degrees)^2)     dk = the bend difference across one quad edge

Twenty degrees is also where the sizing rule starts shrinking quads (`size_b0`, calibrated against Exoside on 11-06),
so "form the grid must follow" and "form that needs smaller quads" start at the same bend. Tested at 15, 20 and 30:
at 30 the bucket loses two degrees and the armor's layout fails; at 15 the lumpy ball gets more poles for nothing.

`rho_0`, `eps`, the radius and the 20 degrees are fixed numbers in this stage, not knobs.

### 3.4 What does not change

The direction estimate and its two-radius blend; the hard-edge pull and the corner and rim halos; the zero-pole rule;
adaptive sizing; the layout, the map and the extraction. `--no-anneal`, `--loop-cones`, `--prescribed-cones` keep their
meaning. With `--form 0` (the default) no line of the existing path is touched.

---

## 4. Controls: shapes whose right answer is known

Made by `ab_harness/work/stage1_2026-11-10/controls/make_controls.py` (Blender, headless):

| shape | what is right | what would be wrong |
|---|---|---|
| ball | 8 poles, a cube-like grid; the term changes nothing that matters | more poles (it chased noise) |
| lumpy ball (gentle sculpt-like lumps) | close to the ball; a few more poles at most | dozens of poles |
| capsule | rings round the barrel, a pole pattern on each cap | rows spiralling or running lengthwise |
| doughnut | a grid with no poles (the engine's zero-pole rule then says so) | poles |
| bent limb (a capsule bent into an arc) | rings square to the limb all the way round the bend | rings leaning, poles on the bend |

Each is run with the term off and at each K of the sweep, one picture per result, described before judged.

**Exoside is the reference on the controls too** (run 11-10 through the harness's own `run_exoside.py`, 5,000 quads,
its bench settings). Poles, and loops off the form in degrees:

| shape | Exoside | engine today | engine, form K = 1 |
|---|---|---|---|
| ball | 8 poles | 8 | 8 (the same mesh as today's) |
| lumpy ball | 12 poles, 22.6 off | 8, 21.8 off | 20, 21.4 off (the first build, no discount: 86) |
| capsule | 8, 0.0 off | 8, 0.0 off | 8 |
| bent limb | 18, 12.5 off | 8, 0.3 off | 8 |
| doughnut | 24, 4.2 off | 12, 22.7 off | 12, 22.7 off |

Read: the ball, capsule and bent limb are right and already were (on the limb the engine is ahead of Exoside by the
ruler). The lumpy ball is a few poles over Exoside, which I accept as passing. **The doughnut fails with the term on
or off, for an older reason:** a doughnut's right grid has no poles, the layout stage needs at least one, so the
engine's zero-pole rule swaps in the smoothest field, which ignores the form (22.7 degrees off). That is the pole-free
layout the design doc lists as planned; it matters for ring-like shapes only and is not part of this stage.

---

## 5. The quad count: fix it inside the pass

Today the first pass runs with the quad edge shrunk by 5 percent, because rounding the layout's arcs to whole quads
loses about a tenth of the count on a calm layout. With more poles there are more and shorter arcs and the loss is
larger (bucket with the probe: 65 percent of the aim). The engine then runs the whole pass again at a corrected size,
which doubles the time.

The rounding step itself is cheap, and it only reads each arc's real length `r`. So, behind `--count-requantize`:

1. After `compute_quantization`, count the quads the rounded layout will give (per region: the whole-number width
   times the whole-number height).
2. If that is more than 4 percent off the pass's aim, multiply every arc's `r` by `sqrt(aim / got)` and round again. At
   most three tries; the closest is kept.
3. The aim is the asked count times the sizing's own factor (Adapt Quad Count), passed to the pass by the caller.
4. Phase B's rule is kept: with hard edges in the layout a count over the aim is left alone.
5. The caller's second full pass stays as the fallback when the count is still more than 10 percent off.

What this skips on purpose: the second pass also recomputed the sizing at the new quad size. That is a small effect
(Chibi: curves add 19 percent at the first size, 16 at the second) and the fallback still exists.

This is its own change with its own before and after, separate from the form term.

---

## 6. Speed: where the time went

Profiled this morning (macOS `sample` on the bucket with the probe at 0.2): nine tenths of a pass is inside
`RosyParameterization::integ`, in the first flattening of the surface: a Levenberg-Marquardt loop that re-factorises
one large matrix every round with Eigen's plain sparse Cholesky, under the no-fold-over rule. More poles, more rounds.
The bucket went from one 11 second pass to two passes of about 55 seconds.

- **In this stage:** section 5 removes the second pass. A gentler K means fewer poles and fewer rounds. Stage timers
  go into the pass's log behind `QUADRE_TIMING` so every later run says where its time went.
- **Not in this stage, written down for later:** a faster factorisation. On the Mac, Apple's own sparse solver is
  reachable through Eigen (`AccelerateSupport` is in the Eigen the build already fetches); Windows needs its own
  answer. That is a change inside metriko's solver wrapper, a submodule, and belongs with the shipping work.

---

## 7. Steps, in order

Each step: the suite (`bench/suite_a1.sh`: Chibi, bucket, armor, bracket) before and after, default path byte-identical
unless the step says otherwise, one commit in `SOFTWARE/QUADRE_ENGINE`.

1. **Timers** (`QUADRE_TIMING`): field, first map, layout, final map, extraction, on the pass's log. No output change.
2. **The form term** (`--form K`, off by default), sections 3.1 to 3.3, with a line in the report: the stiffness, the
   share of faces pulled, the mean confidence, and how far the solved field sits from the local direction where the
   confidence is full.
3. **Controls** at K = 0, 0.1, 0.3, 1, 3. If the ball or the lumpy ball grows poles, the confidence is wrong and is
   fixed before anything else is measured.
4. **In-pass count** (`--count-requantize`, off by default), section 5.
5. **The sweep:** the bench shapes the engine finishes, K as above, annealing on and off, ruler and pictures.
6. **Pick K**, write the notes, make the blind sheet from finished results (finishing pass on, symmetry where the
   shape has it, for every tool on the sheet), and stop at David's eye. No default changes without his word.

---

## 8. The gate, and the stop rule

From the audit, unchanged: on the bench's sculpts, loops off the form within a degree and a half of Exoside on
average; detail lost lower than today; corners still squarer than Exoside's; no shape slower than a minute; a blind
sheet for David. Added by this note: all five controls right.

If the gate fails: say so, with the table. Two failed gates in a row on this idea ends it until David says otherwise
(the audit's stop rule).

---

## 9. Questions for David (none of them block the build)

1. Rank the three stage 0 sheets when you can: they aim this stage.
2. After the sweep: one setting for everyone, or a slider in the panel later ("Follow the form")? My lean: one setting,
   no slider, until a shape shows it needs one.
