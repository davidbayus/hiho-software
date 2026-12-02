# Quadre: audit of the engine work, and a new strategy (2026-11-09 night, iMac Davids-iMac, Fable 5.2)

**Why this exists (David, 2026-11-09 evening):** "now that were on Fable 5.2- audit our dev and look at our current
plan. Our goal is parity with exoside. assess wether our current dev trajectory is still what you would recommend. And
if not, design a new strategy."

**Status:** an assessment and a proposed plan. Nothing here is decided: section 7 lists the decisions that are his. No
engine code was committed, the engine repository is untouched (14f1617, clean), nothing was installed in any Blender,
nothing was deleted, nothing was posted. The measurements below were made with the existing binaries plus one scratch
build kept outside the repository.

---

## 1. Read this first (plain English)

**The verdict: no, I would not continue on the banked plan.** The plan on record waits for a new-year choice between two
heavy pieces of work (a patch layout, or a mixed-integer solver). Both are aimed at one hard-surface test part, the
bracket. Neither is the next best step. I would also not stop the engine: it is the only thing that has moved your eye
toward us, and tonight's tests say its two biggest losses on sculpts have cheap answers.

**Three things the audit found that change the plan:**

1. **The symmetry tests were run on the wrong plane.** The Chibi's mirror plane is on the X axis. The engine's symmetry
   tests cut it on the Y axis, front from back, and mirrored one half onto the other. The broken result that followed
   was read as "the engine cannot hold a mirror line", and that reading sent three sessions into the bracket. On the
   correct plane, a simpler method lays the centre line down cleanly on the first try, in about ten seconds.
2. **The engine was told to follow the form only faintly.** Your eye has said since October that Exoside's loops ring
   the forms and ours wander. The cause is one missing term in how the engine draws its flow map. With that term added
   in a scratch build, the eye sockets come out ringed, the neck stacks thin rings, the chest rows run square, and on
   the bucket our loops go from far behind Exoside to level with it by the ruler.
3. **Nobody had measured how often the engine finishes.** It refuses five of the twelve bench shapes, including two of
   the three student sculpts. On a first random sample of thirty shapes from the corpus it gave a whole result
   on 18. The engine inside the Quadre students have today finishes nearly all of that corpus, by its authors' own count, and all
   twelve bench shapes.

**The new order I recommend: sculpts first, your eye on finished results, coverage before perfection.**

1. Your eyes first, no code: three sheets are waiting for you (the bracket sheet from 11-07, and two new ones from
   tonight).
2. Make the engine follow the form (the missing term, built properly). One session.
3. Symmetry by a marked centre line on the whole shape, in place of the cut-and-cap method. One or two sessions.
4. Every shape gets a result: pieces one at a time, open shapes and failures handed to the engine students have now.
5. A private beta inside Quadre for you to use on your own files, before any student sees it.
6. Armor-style rims, then hard-edged parts, only after the above, and only as far as your eye asks.

**What I am dropping from the plan:** the mixed-integer field solver and the patch layout. They are weeks of work for
the kind of shape your students make least, and no free program anywhere has solved that problem cleanly.

**What is honest to say about "parity":** on symmetric character sculpts and lumpy organic shapes it looks reachable
in a handful of sessions. On thin shells with rounded rims and on hard-edged parts it is a long road, and I would not
promise it this year.

---

## 2. What the audit did

- Read every plan, design note and gate result from 2026-08-20 to 2026-11-09 (the parity plan, Phase 0 and Phase 1,
  the thin-shell day, the engine design, Phase A to C notes, B and B2, the field plan, F1, F2, F2b, the corpus
  research, the 0.4.12 notes), the engine's README and the parts of its source that decide the field, the features
  and symmetry.
- Two independent reviews, each given the documents and not my conclusions: one read the same record cold and judged
  the trajectory; one searched the outside world for what exists today (sources at the end).
- Four measurements, all scratch work under `ab_harness/work/audit_2026-11-09/` (section 9): the engine on a random
  corpus sample; symmetry on the whole shape; the shapes' real mirror planes; the form-following term.
- Pictures looked at one mesh per image, described before judged, by the image inspection protocol.

---

## 3. Findings, with the evidence

### 3.1 The symmetry tests ran on the wrong plane

How far each bench shape is from its own mirror image, across each candidate plane (smaller is more symmetric; one
quad edge at 5,000 quads on the Chibi is about 0.058):

| shape | plane the engine tests used | typical gap there | the real mirror plane | typical gap there |
|---|---|---|---|---|
| Chibi | y = 0 | 0.017, and 0.086 for the worst tenth | **x = -2.692** | 0.005, and 0.010 for the worst tenth |
| Goblin Armor | x = 0 | 0.001 | x = 0 | correct |
| bracket | x = 0 | 0.000 | x = 0 | correct |

Exoside's symmetric Chibi and shipped Quadre's symmetric Chibi are both exactly mirrored about x = -2.692 (checked
vertex by vertex). The engine's symmetric runs in the B2 notes (section 6), the F1 notes (section 3) and the F2B notes
(section 3) all used `--symmetry y`. The B2 notes recorded the 0.018 gap and took it for a sculpt's natural wobble.

What that explains in the record: "detail lost 4.08 against 0.51", the "chevrons across the chest", the "868 open
edges" when near-plane points were snapped, the rim with "four turns", and the sentence the field plan was built on:
"the failure is the bracket's base ring again". The Chibi was the only shape symmetry was ever run on.

### 3.2 On the right plane: the cap is the wrong method, and a simpler one works

Same engine binary (14f1617), Chibi, 5,000 asked:

| method | first layout | centre line | result |
|---|---|---|---|
| cut and cap, plane y = 0 (the notes' test) | fails | not a grid line | 8,430 quads, falls back |
| cut and cap, the true plane | fails at 2 places | not a grid line | 7,256 quads, falls back |
| **whole shape, the true plane marked as a line** | **passes, no retry, 10 s** | **one clean closed row of 142 edges, nothing straddles it** | 6,153 quads; keep one half and mirror: closed, all quads, exactly symmetric |
| Exoside, X symmetry | | one clean closed row of 140 edges | 5,910 quads |

Why the cap fails even on the right plane: a flat cap turns a smooth mirror line into a right-angle crease all the way
round, and a flat disc needs corners of its own, so the engine is asked to solve the bracket's hardest case on every
character. On the whole shape the mirror line is the straightest possible line on the surface and asks for nothing.
The independent review reached the same conclusion from the notes alone.

Two things are not solved:
- **The cross rows meet the centre row at a slant on the chest and belly** (a herringbone down the torso). The centre
  row is right; the rows either side of it are not square to it. Visible in
  `ab_harness/work/audit_2026-11-09/screen_probe/renders/chibi_symX_s0.2_mirN_front.png`.
- **An exactly mirrored working mesh** (the obvious fix for the slant) trips two cases the layout does not handle yet
  ("zero-length segment at node", "a curve passes too close to a vertex"). So that fix needs engine work, not a script.

The ruler, symmetric results only (Chibi, lower is better except quads):

| result | quads | poles | loops off the form | corners off square | detail lost |
|---|---|---|---|---|---|
| Exoside | 5,910 | 75 | 6.8 | 7.0 | 0.27 |
| Quadre 0.4.7 | 5,074 | 64 | 9.4 | 5.2 | 0.57 |
| engine, centre line, as it is today | 6,098 | 44 | 11.6 | 2.2 | 0.50 |
| engine, centre line + form-following (3.3) | 5,680 | 64 | 8.7 | 5.1 | 0.39 |

### 3.3 The engine follows the form too weakly, and one term changes that

In `build_guided_field` the surface's own directions enter the solve as a faint source, with nothing that holds the
field to them locally. That is the smoothest possible reading, and F1's annealing (on by default since 11-08) smooths
further. The signs were in the tables all along: far fewer poles than Exoside and loops further off the form.

Scratch build (`engine_scratch/`, the one change behind `QUADRE_SCREEN`; with it off the output is byte-identical to
the repository's): a stiffness that holds each face to its own direction, in proportion to how clearly the shape has
one there.

| shape | setting | quads | poles | loops off the form | corners off square | detail lost |
|---|---|---|---|---|---|---|
| Chibi | today | 6,128 | 48 | 9.8 | 2.0 | 0.50 |
| Chibi | stiffness 0.05 | 5,520 | 60 | 8.5 | 3.2 | 0.42 |
| Chibi | stiffness 0.2 | 5,871 | 66 | 8.4 | 3.8 | 0.38 |
| Chibi | stiffness 1 | 6,112 | 72 | 8.7 | 4.4 | 0.37 |
| Chibi | Exoside | 5,956 | 79 | 7.0 | 7.2 | 0.27 |
| bucket | today | 5,651 | 14 | 19.1 | 2.8 | 0.29 |
| bucket | stiffness 0.05 | 5,006 | 74 | 11.0 | 5.7 | 0.33 |
| bucket | stiffness 0.2 | 5,305 | 80 | 10.3 | 6.1 | 0.32 |
| bucket | stiffness 1 | 5,843 | 80 | 11.5 | 6.8 | 0.30 |
| bucket | Exoside | 4,657 | 68 | 12.2 | 9.6 | 0.31 |
| bucket | Quadre 0.4.7 | 4,909 | 91 | 10.2 | 6.8 | 0.33 |

The pictures (one mesh each, described before judged):
- **Chibi, stiffness 0.2:** three to four rings round each eye socket with a pole at each socket corner, quads
  shrinking into the sockets, the neck a stack of thin rings, the chest rows level with pole pairs at the shoulders.
  That is Exoside's picture in every part I can name, without its pole cluster at the chin. Today's engine draws rows
  straight across the sockets.
- **Bucket, stiffness 0.2:** rings round the central nub and the dish, loops along the valleys, loops wrapping each
  lobe. Today's engine drapes one grid over it. The nub's tip gathers several poles in a tight knot, which wants a look.

What it costs, measured: more poles make the layout slower (the bucket went from 13 seconds to about two minutes, cause
not yet found) and the count's first pass lands low, so a second pass runs. Two shapes only. This is a probe, not a
result.

### 3.4 Coverage and reliability

- **The bench:** the engine refuses 5 of 12 shapes (Suzanne, the film head and the hand are open; student A and
  student C are in pieces). Shipped Quadre finishes all of them.
- **The corpus, first measurement ever** (30 shapes drawn at random, seed 20261109, from the closed, solid, one-piece
  Thingi10K set; mostly hard-edged printable parts; 5,000 asked; four-minute limit each):

  | outcome, 30 shapes | shapes |
  |---|---|
  | **a whole result** | **18** |
  | of those: the first layout failed and a retry or a fallback finished it | 11 |
  | no result: working mesh timed out | 7 |
  | no result: hung, stopped at the four-minute limit | 2 |
  | no result: layout failed after every fallback | 3 |

  Time for the ones that finished: 22 s at the median, 143 s at the longest. Quads delivered for 5,000 asked: 7,802
  at the median, 16,130 at the most.

  QuadWild's authors report 99.5 percent on the full set this sample is drawn from.
- The design's last two phases before students (robustness, then shipping) have not started, and the fallback to the
  old engine (stage S10 in the design) was never built.

### 3.5 What your eye was shown

- The Phase C sheets you ranked on 11-06 used the engine's raw output (`ab_harness/work/engine_c/blind/cmds.txt`):
  no finishing pass and no symmetry, beside Exoside and shipped Quadre with both. The finishing pass alone moved the
  Chibi's loops from 10.6 to 8.2 in Phase A1.
- The bracket sheet made after the crease you pointed at was fixed (`AB_2026-11-07/ENGINE_B2_BLIND/`) is still
  unranked. Three more sessions went into the bracket without your verdict on the fixed one.
- F1's annealing has been the default for two days and you have never seen a picture of it.

### 3.6 Where the effort went

Forty commits in three days. Phases A, C and B moved your eye: on 10-03 you picked Exoside nine times in ten over
shipped Quadre; on 11-06 and 11-07 you put the engine second on the Chibi, the armor and the bracket, with "much
closer than what they used to be" and "a very, very close call". Then the last twelve commits (symmetry by the cap,
F1, F2, F2b) moved the sculpts only slightly, and toward smoother, not toward the form. Their gate was "the bracket's
base ring lays out without a retry", a layout test on a part whose visible crease was already sharp and which you had called "not a end of the
world". The two things your eye had actually marked down on sculpts, asymmetry and loops that do not ring the forms,
were not worked on in a way that could succeed.

### 3.7 The outside world

Checked 2026-11-09 by the research review. I verified the libigl point in our own build's copy; the rest rests on the
sources listed at the end.

- No free program today gives all three of: open borders, feature lines held as grid lines, and a guarantee that it
  finishes. The closest research code (NYU's feature-aligned parametrization, 2025) says in its own paper that it has
  no such guarantee, and it stops before the step that makes quads.
- The standard published answer to "a pole sits right beside a feature line" (Campen, Bommes, Kobbelt 2015, section 9)
  is to keep them apart with at least one small quad between them. It is not to move the pole onto the line, which is
  what F2 and F2b tried.
- libigl no longer ships its mixed-integer field solver (confirmed in the copy our own build fetches: the module's
  files are gone). A mixed-integer solve means building or reviving one ourselves.
- metriko, the engine's base, still takes closed shapes only (open ones are "planned"); its author has been reworking
  the back half of its pipeline this autumn, the half our driver is copied from.
- Every shipping free tool does symmetry by cutting, remeshing a half with an open border, and mirroring. The mirror
  trick for open borders (glue a shape to its own mirror image) is established in the research.
- Exoside is at 1.4 and has published nothing about its method. Blender has no new quad remesher on any roadmap.

### 3.8 What was right, and stays

The choice of family (a whole-surface map, not patches) is what moved your eye, and stays. Adaptive sizing works.
Hard edges as layout lines work on real corners. The harness, the ruler, the blind sheets and the habit of writing
"gate not passed" in plain words are why this audit could be done in an evening. Pausing after F2b was the right call.
Quadre 0.4.12 is the right thing for students now.

---

## 4. Verdict on the current trajectory

**Do not resume it.** The banked plan's next step is a choice between a patch layout and a mixed-integer solve. Both
rest on a diagnosis ("the field must place its poles on feature loops") that joined two cases. The Chibi's mirror line was
one, and it came from a test on the wrong plane. The bracket's base ring was the other; it is real, and for it the engine's
own F2b notes found the fix "necessary, not sufficient". Both routes serve hard-edged parts first. Both are weeks.

**Do not stop the engine either.** By your eye it is ahead of the shipped engine on most shapes it can take, and the
two losses you named on sculpts gave way tonight to an hour of testing each.

**Change what the work is aimed at:** the shapes students make, judged finished, with every claim tested against a
control before it becomes a plan.

---

## 5. The new strategy: sculpts first, your eye on finished results, coverage before perfection

### Rules of the road (added to the house rules, not replacing them)
1. **A diagnosis needs a control.** Before a failure becomes a plan, run the simplest shape that should pass (a
   capsule, a sphere, a known-symmetric part) and one that should fail. The wrong plane would have been caught by one
   line: measure the shape against its own mirror image before trusting a plane.
2. **Your eye sees finished results only.** Every sheet is made through the same path a student would use: symmetry
   where the shape has it, finishing pass on, for every tool on the sheet.
3. **Measure wide at every gate:** the twelve bench shapes through the operator, plus a fixed corpus sample.
4. **Class by class.** Parity is claimed for a kind of shape, in this order: symmetric characters, lumpy organics,
   thin shells, hard-edged parts. The old engine keeps serving whatever the new one cannot.
5. **Stop rule:** two failed gates in a row on the same idea ends that idea until you say otherwise.

### Stage 0. Your eyes, no code (15 minutes of yours)
Three sheets, keys closed:
- `AB_2026-11-07/ENGINE_B2_BLIND/BLIND_B2_bracket.png`: the bracket after its crease was fixed (waiting since 11-07).
- `AB_2026-11-09/AUDIT_BLIND/BLIND_AUDIT_chibi.png`: Exoside, shipped Quadre, and tonight's probe (centre line plus
  form-following), all symmetric.
- `AB_2026-11-09/AUDIT_BLIND/BLIND_AUDIT_bucket.png`: Exoside, shipped Quadre, and tonight's probe.
These decide whether stages 1 and 2 are aimed right. If the probe loses badly on both, the order below is wrong and I
would say so.

### Stage 1. The engine follows the form (1 session)
**Done 2026-11-10, opt-in** (David's go that morning: "keep pushing the dev, especially on Quadre"). Design
`QUADRE_ENGINE_STAGE1_FORM_DESIGN_2026-11-10.md`, results `QUADRE_ENGINE_STAGE1_NOTES_2026-11-10.md`. Finished results:
the engine goes from 1.6 degrees behind Exoside on loops (mean of four sculpts) to 0.6 ahead; the probe of 3.3 failed
a plain ball and was replaced by a confidence measured against the surface itself. Blind sheets
`AB_2026-11-10/STAGE1_BLIND/` await his eye; no default changed.
Design note first. The stiffness term as a real option, its default chosen by a sweep over the twelve bench shapes;
whether annealing stays on with it; the count's first pass corrected for more poles; why the bucket slowed down.
**Gate:** on the bench's sculpts, loops off the form within a degree and a half of Exoside on average, detail lost
lower than today, corners still squarer than Exoside's, no shape slower than a minute; a blind sheet for you.

### Stage 2. Symmetry by a marked centre line (1 to 2 sessions)
Design note first, with its controls (a capsule, then the Chibi). The mirror plane comes from the object's own axis,
the way Exoside and Quadre 0.4.12 read it, and is checked against the shape before use. The plane is put into the
whole shape as a marked line, the layout holds it, one half is kept and mirrored, the result is snapped to the sculpt.
The cap code is retired. The slanted rows are the real work here: first try, the field held square to the line for a
few rows either side; second, the mirrored working mesh once the layout's two edge cases are handled.
**Gate:** the Chibi, student B and the armor come back exactly symmetric with a clean centre row and rows that cross
it square; your eye on the Chibi beside Exoside.

### Stage 3. Every shape gets a result (1 to 2 sessions)
- Shapes in pieces: each piece on its own. That alone brings back student A and student C.
- Open shapes and any failure: handed to the shipped engine, with a plain sentence saying so. That is the design's
  S10, never built.
- The working-mesh step's time-outs on coarse parts (most of the corpus failures).
- Later, as an experiment only: open shapes through the engine by the mirror trick, which reuses stage 2's machinery.
**Gate:** all twelve bench shapes return a whole result through the operator; the corpus sample at nine in ten or
better counting the hand-off; nothing hangs.

### Stage 4. A private beta for you (1 session)
The engine inside Quadre behind one switch, finishing pass on, the old engine as the safety net, for your Blender
only. You use it on your own demo files. **Gate:** a ten-shape blind round of sculpt-class shapes, finished results.
Parity for that class means you pick ours, or cannot tell, on five of the ten.

### Stage 5. Thin shells and rounded rims (the armor), after stage 4
Rim lines read at the quad scale (the parked crest finder), with the published keep-them-apart rule between a pole and
a line. You parked this as too specific on 11-07, and that stands: it comes back only with several shell shapes on
the table, not the armor alone.

### Stage 6. Hard-edged parts: hold
They stay as they are today (retry, then the crease snap), and the ones the engine cannot lay out go to the shipped
engine, which keeps hard edges by construction. The mixed-integer solver and the patch layout leave the plan. They
come back only if your students' work demands them.

### Students
Unchanged: Quadre 0.4.12 now; the new engine reaches students only after the design's robustness and shipping phases,
a winter-break job, and it needs one Windows volunteer.

### Against the calendar
Stages 0 to 3 fit November if each gate passes. Stage 4 is early December. That respects the December lock-in: no new
experiments after it, winter break for finishing and Windows.

---

## 6. Risks, stated plainly

- **The form-following result is two shapes.** It may not hold across the bench, and more poles can make layouts fail
  where today's pass. Stage 1's sweep is where that shows.
- **The slanted rows at the centre line may be deeper than the field.** If they come from the map's rounding, stage 2
  takes longer than two sessions.
- **Speed.** Stiffness made the Chibi two to three times slower and the bucket about eight times slower. A minute per shape is the budget; it is not
  met on the bucket today.
- **Thin shells and hard-edged parts may stay behind Exoside for a long time.** Exoside is about a decade of one
  specialist's work, and no free code does what it does there. The plan routes those shapes to the old engine and
  says so, rather than promising.
- **Everything measured tonight is scratch work.** One evening, one machine, nothing committed, no blind picks yet.

---

## 7. Decisions for David

1. Rank the three sheets in stage 0.
2. The new order (stages 1 to 4, sculpts first) in place of the banked "patch layout or mixed-integer solve" choice:
   go, change, or hold.
3. Whether hard-edged parts belong in this year's parity target at all. My recommendation: no; the old engine keeps
   them.
4. Whether annealing (F1) stays the default, after you have seen a picture with it and one without.
5. What "parity" will mean when we claim it: I propose five of ten on a fixed set of sculpt-class shapes, finished
   results, per kind of shape.

---

## 8. Corrections owed to the record

- B2 notes sections 5 and 6, F1 notes section 3, F2B notes section 3: the symmetric Chibi runs used y = 0; the mirror
  plane is x = -2.692. A dated correction line was added to each tonight.
- The engine README's item 10 and the "Not yet" paragraph carry the same reading. They are left as they are (the
  repository is banked and clean); correct them with the next engine commit.
- The field plan's section 1 ("one root under the two failures") rests on the same test. Marked at its top tonight.

---

## 9. Where the evidence is, and how to rerun it

All under `SOFTWARE/CADRE_REMESHER/ab_harness/work/audit_2026-11-09/` (scratch, outside git):
- `corpus_sample/`: `sample.txt` (the thirty ids), `run_sample.sh`, `ledger.tsv`, one log per shape.
- `sym_probe/`: `midline_cut.py` (puts a plane into a whole shape as marked edges), `sym_post.py` (checks the centre
  row, writes the two keep-a-half-and-mirror results), `sym_workmesh.py` (the mirrored working mesh), the runs
  (`chibi_capX` = the cap on the true plane; `chibi_wholeX` = the whole shape, true plane; `chibi_whole_m0`, `_m1`,
  `_pc`, `_halo` = the same on the wrong plane, kept as the record of how the error was found), `renders/`.
- `engine_scratch/`: a copy of the engine's `src/` with the one probe change in `build_guided_field`
  (`QUADRE_SCREEN`), its own build folder. Never commit this copy; stage 1 builds the term properly from a design note.
- `screen_probe/`: the stiffness sweep on the Chibi and the bucket, the symmetric combinations, `renders/`.
- `blind_audit.sh` and `SOFTWARE/CADRE_REMESHER/AB_2026-11-09/AUDIT_BLIND/` (two sheets, `BLIND_AUDIT_KEY.json`: do
  not open before he ranks).

The whole-shape symmetry run, as typed:

    blender -b --factory-startup --python sym_probe/midline_cut.py -- <ref.obj> chibi_midX.obj chibi_midX_marks.txt x -2.6921
    quadre_engine chibi_midX.obj out.obj --count 5000 --calign --feature-angle 0 --marks chibi_midX_marks.txt
    python3 sym_probe/sym_post.py out.obj x out 0.02 -2.6921

---

## Sources (outside the project, opened 2026-11-09 by the research review)

- metriko: [README](https://raw.githubusercontent.com/komietty/metriko/main/README.md),
  [commits](https://github.com/komietty/metriko/commits/main)
- Campen, Bommes, Kobbelt, "Quantized Global Parametrization", 2015, section 9:
  [paper](https://www.graphics.rwth-aachen.de/media/papers/campen_sa2015_qgp_medium.pdf)
- Heistermann et al., Bi-MDF quantization, 2023:
  [paper](https://www.algohex.eu/publications/bimdf-quantization/bimdf-quantization-lowres.pdf)
- Capouellez, Singh, Heistermann, Bommes, Zorin, "Feature-Aligned Parametrization in Penner Coordinates", 2025:
  [paper](https://cims.nyu.edu/gcl/papers/2025-Penner.pdf), [code](https://github.com/rjc8237/feature-aligned-penner)
- Campen et al. 2021, boundaries by a double cover: [arXiv](https://arxiv.org/abs/2104.04614)
- Panozzo et al., "Fields on Symmetric Surfaces", 2012: [paper](https://cs.nyu.edu/~dzorin/papers/panozzo2012fss.pdf)
- libigl 2.6.0 release notes (the CoMISo module removed): [release](https://github.com/libigl/libigl/releases/tag/v2.6.0)
- quadwild-bimdf: [commits](https://github.com/cgg-bern/quadwild-bimdf/commits/main);
  QRemeshify: [repository](https://github.com/ksami/QRemeshify);
  AutoRemesher: [releases](https://api.github.com/repos/huxingyi/autoremesher/releases?per_page=3)
- Exoside Quad Remesher 1.4: [what's new](https://exoside.com/quadremesherdata/QuadRemesher_WhatsNew.pdf)
- Blender 5.3 release notes: [notes](https://developer.blender.org/docs/release_notes/5.3/)
