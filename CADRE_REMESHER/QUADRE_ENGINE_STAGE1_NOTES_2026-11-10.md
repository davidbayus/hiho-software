# Quadre engine, stage 1 notes: the engine follows the form (2026-11-10, iMac Davids-iMac, Fable 5.2)

Design note: `QUADRE_ENGINE_STAGE1_FORM_DESIGN_2026-11-10.md`. Order of work it belongs to:
`QUADRE_STRATEGY_AUDIT_2026-11-09.md`, section 5. Engine commits (local, `SOFTWARE/QUADRE_ENGINE`, nothing pushed):
04fec68 (the form term and the timers), 14ab38a (the quad count fixed inside the pass), 42607eb (never worse than
today), then the README commit. **Everything is behind switches. With them off the engine's output is byte for byte
what it was at 14f1617** (four suite shapes, checked after every step).

---

## 1. Plain English

**What was built.** Two switches. `--form 1`: each patch of surface pulls the grid toward its own direction, hard
where the surface has a clear one and bends sharply at the quad's scale, not at all where it has none.
`--count-requantize`: the quad count is corrected inside the pass, so the engine no longer runs everything twice
when the first count lands off.

**What it does, finished results beside Exoside** (section 4): on the four sculpts with an Exoside result the engine
was behind Exoside on "loops follow the form" by about a degree and a half on average; with the new setting it is
ahead by about half a degree. It is ahead on the bucket, level on the Chibi and the alien tree, a little behind on
the first sculpt. Corners stay squarer than Exoside's on every shape.

**What the pictures show** (section 5): the Chibi's eye sockets now have a ring round the rim with poles in the same
places Exoside puts them; today's engine runs its rows straight across two sides of the socket. The bucket has loops
round its lobes and along its valleys where today's engine drapes one grid over it.

**Where Exoside is still ahead:** fine detail. It packs more small quads onto small features (the knobs of the alien
tree, the socket walls). By the ruler that is now the largest gap on sculpts.

**The gate:** passed on the measured points by finished results, with two notes (section 6). The ruler is not your
eye: three blind sheets are waiting, and nothing becomes a default without your word.

---

## 2. What changed along the way (the record of the two corrections)

1. **The quick version from the audit failed a plain ball** (8 poles became 114): it ranked each shape's faces
   against each other, so it promoted noise. The designed confidence measures clarity against the surface itself. The
   ball keeps 8 poles at every strength.
2. **Exoside on the control shapes set the second rule.** On a gently lumpy ball Exoside draws 12 poles (it ignores
   gentle lumps). The first build drew 86 at strength 1. Measured: those lumps bend 5 to 10 degrees more one way
   than the other across a quad; the Chibi's sockets 24 to 58, the bucket's valleys 13 to 32. A discount below 20
   degrees (the same bend at which the sizing rule starts shrinking quads) brings the lumpy ball to 20 poles and
   leaves the sculpts' gains in place.
3. **The first build dropped today's faint global hint,** and a gentle setting came out calmer than today's engine.
   The hint is kept on the right-hand side, so strength 0 is exactly today's solve and a ball gets exactly today's mesh.
4. **At strength 1 the bracket lost its hard edges** (a retry failed with the term on). Rule added: the first failure
   with the term on switches it off, so every fallback starts from today's field. The bracket comes back as today's
   result.

---

## 3. Controls (shapes with a known right answer; Exoside run on the same shapes as the reference)

Poles, and loops off the form in degrees. Engine rows are raw engine output at 5,000 quads.

| shape | Exoside | engine today | engine, form 1 | read |
|---|---|---|---|---|
| ball | 8 | 8 | 8 (the same mesh as today's) | right |
| lumpy ball | 12, 22.6 off | 8, 21.8 off | 20, 21.4 off | a few poles over Exoside; accepted |
| capsule | 8, 0.0 off | 8, 0.0 off | 8, 0.0 off | right |
| bent limb | 18, 12.5 off | 8, 0.3 off | 8, 0.3 off | right, and ahead of Exoside by the ruler |
| doughnut | 24, 4.2 off | 12, 22.7 off | 12, 22.7 off | **wrong, term on or off: an older limit** |

The doughnut: its right grid has no poles, the layout stage needs at least one, so the zero-pole rule swaps in the
smoothest field, which ignores the form. That is the "pole-free layout" the design doc lists as planned. It matters
for ring-like shapes only. Not part of this stage; written down as open.

---

## 4. The ruler

### 4.1 Finished results (through the operator, finishing pass on, no symmetry on any tool). This is the table that counts

Loops off the form / corners off square / detail lost. Lower is better in every column.

| shape | Exoside 1.4 | Quadre 0.4.7 (shipped) | engine today | engine, form 1 |
|---|---|---|---|---|
| Chibi | 6.7 / 6.3 / 0.26 | 8.7 / 5.6 / 0.50 | 7.8 / 2.2 / 0.48 | **6.5 / 2.2 / 0.43** |
| bucket | 12.2 / 9.6 / 0.31 | 10.2 / 6.8 / 0.33 | 14.8 / 3.9 / 0.29 | **9.4 / 4.9 / 0.29** |
| first sculpt | 12.9 / 9.1 / 0.38 | 14.4 / 7.6 / 0.62 | 14.4 / 5.4 / 0.55 | **13.6 / 5.8 / 0.51** |
| alien tree | 11.7 / 8.4 / 0.40 | 14.1 / 8.4 / 0.71 | 12.9 / 5.3 / 0.49 | **11.7 / 5.6 / 0.50** |
| armor | 7.6 / 6.3 / 0.54 | 13.9 / 11.3 / 2.30 (0.4.11) | 10.4 / 4.5 / 1.92 | 8.8 / 3.6 / 1.73 |

Loops, engine minus Exoside, on the four sculpts (Chibi, bucket, first sculpt, alien tree): today +1.1, +2.6, +1.5,
+1.2, a mean of +1.6 behind; with form 1: -0.2, -2.8, +0.7, 0.0, a mean of 0.6 ahead.

Quad counts are close across tools on these shapes (Chibi 6,052 / 5,082 / 6,128 / 5,886; bucket 4,657 / 4,909 /
5,651 / 5,055; alien tree 6,807 / 5,392 / 6,501 / 6,409), so the columns compare like with like. On the armor Exoside
spends 16,838 quads against the engine's 14,537.

### 4.2 Raw engine output, all twelve bench shapes (no finishing pass)

| shape | today: poles / loops / detail | form 1: poles / loops / detail | Exoside loops |
|---|---|---|---|
| Chibi | 48 / 9.8 / 0.50 | 54 / 8.2 / 0.45 | 7.0 |
| bucket | 14 / 19.1 / 0.29 | 66 / 11.2 / 0.29 | 12.2 |
| first sculpt | 90 / 17.5 / 0.53 | 116 / 16.4 / 0.50 | 12.9 |
| alien tree | 104 / 15.9 / 0.48 | 132 / 14.3 / 0.49 | 11.7 |
| student B | 8 / 2.0 / 0.50 | 8 / 1.9 / 0.52 | no Exoside result on disk |
| bracket | 40 / 12.1 / 1.27 | the same mesh (the term fell back) | 12.9 |
| armor | 122 / 12.1 / 1.91 | 148 / 10.0 / 1.73 | 7.6 |
| Suzanne, film head, hand, student A, student C | refused, as before (not closed, or in pieces) | the same | |

The finishing pass is worth two to three degrees of loops on every shape, for both settings. The audit's rule holds:
judge finished results.

### 4.3 Stronger settings do not buy alignment on detailed sculpts

First sculpt, raw: strength 1, 3, 10 gives loops 16.4, 15.9, 15.4 with 116, 210, 303 poles. Alien tree: 14.3, 13.8,
13.1 with 132, 176, 244 poles. The Chibi gets worse at 3 (8.2 to 8.9). So strength 1 stays. Whatever still separates
the raw engine from Exoside on detailed sculpts is not the field's local alignment (which is within 1 to 3 degrees of
the form where the form is clear): it is after the field (the map) or in the quad sizes. That is the next thing to
measure, not to guess.

### 4.4 Annealing with the term on

Raw, strength 1: Chibi with annealing 54 poles, loops 8.2, corners 2.1; without 58, 8.6, 2.8. Bucket with 66, 11.2,
5.1, 21 s; without 80, 11.9, 6.0, 33 s. Annealing stays on with the form term.

---

## 5. The pictures (one mesh per image, the same close-up from each, described before judged)

In `ab_harness/work/stage1_2026-11-10/look/`.

**Chibi, left eye socket, the same window from three results.**
- Exoside (`chibi_exoside_head_crop.png`): about five thin rings round the rim, turning all four corners; a five-way
  pole just outside each rim corner; a three-way pole on the floor at two inner corners; the floor a small even grid.
- Engine today (`chibi_today_head_crop.png`): no ring on the outer wall or the top. The face's rows run straight into
  the socket; the outer wall is one column of stretched quads from rim to floor; the top rim is cut on a slant.
- Engine, form 1 (`chibi_form_head_crop.png`): one to two rings round the rim on all four sides; five-way poles
  outside the top corners and the bottom right; three-way poles on the floor at the two left corners. The same
  layout as Exoside's, with two rings where Exoside has five and larger quads on the wall.

**Bucket, three-quarter view.**
- Exoside: loops round the dome lobe, tight rings round the central nub with four poles spaced round its base, loops
  along the valley, quads shrinking at the nubs.
- Engine today: one grid draped on a diagonal over everything; a single pole at each nub tip; the valley crossed at
  an angle.
- Engine, form 1: rows level across the dome and curving with it, rings round the central nub, loops along the
  valley, the lower lobe wrapped. Weak points: the central nub's tip is a tight knot of five or six poles where
  Exoside has four spaced ones, and the right-hand nub is not ringed and its tip reads flat.

**Alien tree, three-quarter view, finished result.**
- Exoside: rings round every tendril, small rings round the knobs, quads shrinking hard in the tangle and the
  crevices, many poles there.
- Engine, form 1: rings round the tendrils and a clean trunk and base; calmer; the small knobs in the tangle carry
  fewer and larger quads, and the crevice between the upper arms is coarser.

Read: on the large forms the engine's flow is now on a level with Exoside's. Exoside is ahead on small features.

---

## 6. The gate

From the design note, checked on finished results:

| point | result |
|---|---|
| loops within a degree and a half of Exoside on average, the bench's sculpts | **passed** (ahead by 0.6 on average; Chibi -0.2, bucket -2.8, first sculpt +0.7, alien tree 0.0) |
| detail lost lower than today | passed on the Chibi, first sculpt and armor; equal on the bucket; **a hair worse on the alien tree** (0.50 against 0.49) |
| corners still squarer than Exoside's | passed on every shape |
| no shape slower than a minute | passed (finished results 16 to 23 s; the armor 23 s where today's two passes took 37 s) |
| all five controls right | **four of five**: the doughnut is wrong with the term on or off (older limit, section 3) |
| a blind sheet for David | made: `AB_2026-11-10/STAGE1_BLIND/` (Chibi, bucket, alien tree; finished results, no symmetry, keys closed) |

By raw engine output the first point misses by a hair (mean 1.6 against 1.5). I am calling the stage's measured gate
passed on finished results, as the audit's rule says to judge, and the eye's verdict open.

---

## 7. Speed and count

- A pass's time on a calm layout is mostly the FINAL map (Tutte and SLIM: 6 to 9 s of a 13 s pass run alone), not
  the first map. The first map only dominates on a knotted field (the bucket at strength 3 without the discount).
- `--count-requantize`: the count predicted after rounding matches the extracted count exactly (armor 15,139,
  bucket 5,414). Armor: one pass at 101 percent of the aim in 26 s, where two passes took 58 s and ended at 91.
- Not done: the faster solver. A private copy of metriko with Apple's sparse Cholesky behind a build flag is set up in
  `ab_harness/work/stage1_2026-11-10/engine_accel/` and was not built or run. It is a shipping-phase question (it
  changes a submodule and needs a Windows answer).

---

## 8. Open, in the order I would take them

1. **Your eye on the three sheets.** If the engine is at or near Exoside there, the next engine commit makes
   `--form 1 --count-requantize` the default, on your word.
2. **Stage 2, symmetry by a marked centre line** (the audit's order). The Chibi's real test is with symmetry on.
3. **Stage 3, every shape gets a result:** five of the twelve bench shapes are still refused.
4. **Detail on small features** is now the largest ruler gap to Exoside on sculpts. Before any change: measure where
   the detail goes (quad sizes against Exoside's on the same shape, the sizing rule's floor and its smoothing), then a
   design note.
5. Smaller, written down: the doughnut (a pole-free layout); the bucket's nub knot; the armor's layout failing at
   some settings and falling back; the lumpy ball's 20 poles against Exoside's 12; the solver swap.

---

## 9. Where things are, and how to rerun

All under `SOFTWARE/CADRE_REMESHER/ab_harness/work/stage1_2026-11-10/` (gitignored):
- `controls/`: `make_controls.py`, the five shapes, `exoside/` (Exoside's results), `form/` and `probe/` (the engine's
  and the quick version's), `renders/`.
- `run_form.sh`, `sweep.sh`, `form_table.py`, `ruler_dirs.sh`, `look.sh` (the image protocol), `bench_sweep.sh`,
  `blind_stage1.sh`.
- `suite_before/`, `suite_identity*.txt` (the byte-identity checks), `sweep1/`, `bend*/`, `final_K1/`,
  `requant_K1/`, `bench_today/`, `bench_form/`, `bench_k3/`, `noanneal/`, `op_out/` (finished results),
  `bench_ruler.txt`, `finished_ruler_all.txt`.
- `engine_op/`: the scratch operator (Quadre 0.4.11 with the engine behind it), built by
  `QUADRE_ENGINE/blender/make_scratch_op.sh` with `SHIPPED` pointed at the unpacked 0.4.11 zip. Never run Python
  from inside `q0411/`: its `operator.py` shadows Python's own.

One engine run with the candidate setting:

    quadre_engine in.obj out.obj --count 5000 --calign --form 1 --count-requantize --json out.json

A finished result through the operator:

    QUADRE_ENGINE_FLAGS="--form 1 --count-requantize" blender -b --factory-startup \
        --python QUADRE_ENGINE/bench/run_op.py -- <ab_harness> <engine_op> in.obj <outdir> <tag> 5000:

Reports: `QUADRE_TIMING=1` puts the stage times on the "field:" line; `QUADRE_FORM_REPORT=1` adds the confidence, the
bend per quad and the field's distance from the form, with the term off too.

---

## 10. David's blind picks (2026-11-10, about 10:45; the key opened only after he ranked)

| sheet | his order | what the letters were |
|---|---|---|
| Chibi | B, A, C | Exoside, Quadre 0.4.7 (shipped), **the engine last** |
| bucket | A, C, B | Exoside, **the engine**, Quadre 0.4.7 |
| alien tree | B, A, C | **the engine first**, Quadre 0.4.7, Exoside |

His words: "this is the first time that I'm really nitpicking between A, B, and C. I mean, they all are getting damn
close to parity." On the Chibi: "the way the ring density around the eyes gives it away" (of Exoside), and "B and A are
incredibly close". On the bucket: "really, I am guessing ... in all of these, I would accept as quality remeshes". On
the alien tree: "I feel like I'm starting to guess." And: "Noticeable increase in quality."

Read plainly: Exoside first on two of three; the engine third, second and first. On the Chibi he took the SHIPPED
Quadre for the engine's ring fix and put the engine last, although the ruler has the engine ahead of 0.4.7 there on
every column. So the ruler again misses something his eye sees, and he named it: ring density at the eyes.

**The measurement that matches his eye** (same three Chibi results, each quad's long side over its short side):

| tool | median | a tenth of the quads are thinner than | quads thinner than 2 to 1 |
|---|---|---|---|
| Exoside | 1.36 | 2.4 to 1 | 16.7 % |
| Quadre 0.4.7 | 1.16 | 1.5 to 1 | 1.3 % |
| the engine | 1.03 | 1.2 to 1 | 0.1 % |

Exoside does not make square quads at a rim: it makes thin ones across the bend, which is how it fits five rings
where the engine fits two with the same count. The engine's quads are square almost everywhere (its sizing shrinks a
quad in both directions at once). His order on the Chibi is the order of this table. One shape; a lead, not a law.

**So the next engine step I recommend is quads that thin out across a sharp bend** (sizing by direction), design note
first, ahead of stage 2's symmetry. His call.

**The Goblin Armor sheet, ranked about 10:50 (key opened after): A, C, B = Exoside, the engine, Quadre 0.4.12.** His
words: "Dear God, I hope B is not ours, because B is absolutely awful ... definitely B is unusable." "C, I hope, is
the new [engine], because that's definitely vastly improved. Though I noticed we do lose detail in slight silhouette
fidelity at certain moments when compared with A." B is Quadre 0.4.12, the student build with the thin-shell handling
(it brings the armor back whole where 0.4.7 breaks it; that is all it does for it). C is the engine, which has no
thin-shell handling of its own. His note on C's silhouette is the ruler's detail column (1.73 against Exoside's 0.54).
And: "one thing I worry about is us getting too dependent on these specific shapes. So that's why we have the corpus
now." Stage 1 had been measured on the bench and the controls only, against the audit's own rule (a fixed corpus
sample at every gate); the corpus run was started at once: `ab_harness/work/stage1_2026-11-10/corpus/` (the audit's 30
shapes plus 30 new ones, seed 20261110; outputs on the drive under `QUADRE_CORPUS/_runs/stage1_2026-11-10/`).
**Status 14:10: that first try gave no usable answer.** It ran three at a time with a 150 s limit while the iMac was
busy, and the session ended during it: the default half finished 23 of 60 (37 killed at the limit; 16 whole of the
first thirty, 7 of the new thirty) and the candidate half got through 10 shapes. The rerun under calm conditions is
work order A in `SESSION_HANDOFF_2026-11-10_DESKTOP.md` (`corpus/run_corpus_rerun.sh`). Until it is read, stage 1 has
NOT been checked on shapes outside the bench.

How the sheet was made: a Goblin Armor sheet, `AB_2026-11-10/STAGE1_BLIND/BLIND_S1_goblin.png` (key
`BLIND_S1_GOBLIN_KEY.json`, closed): Exoside, Quadre 0.4.12 and the engine, all on the 150K armor, 5,000 asked, no
symmetry, finished. Ruler, in file order not sheet order: Exoside 16,856 quads, loops 7.5, corners 6.4, detail 0.54;
Quadre 0.4.12 9,136, 14.1, 12.9, 1.99; the engine 14,537, 8.8, 3.6, 1.73.

---

## 11. The corpus

Work order A, run Tue 11/10 14:43 to 16:49 on the iMac. The same 60 corpus shapes (the audit's thirty, then thirty
new ones), two at a time, a 240 s limit a shape, today's setting first (`--form 0`), then the candidate (`--form 1
--count-requantize`), 5,000 quads asked. Tables: `ab_harness/work/stage1_2026-11-10/corpus/rerun_today_table.txt` and
`rerun_form_table.txt`; outputs on the drive at `QUADRE_CORPUS/_runs/stage1_2026-11-10_rerun/`. The earlier tables
(`today_table.txt`, `form_table.txt`) are not used here.

### 11.1 How many came back

"Whole" = a finished mesh. "Timed out" = killed at the 240 s limit. "Failed" = the engine stopped with an error (most
of them: "the surface rebuild did not finish in 90 s"; two: "Orientation should be ccw order").

| | today: whole / timed out / failed | form: whole / timed out / failed |
|---|---|---|
| first thirty (the audit's) | 18 / 3 / 9 | 18 / 5 / 7 |
| second thirty (new) | 17 / 5 / 8 | 15 / 7 / 8 |
| all sixty | 35 / 8 / 17 | 33 / 12 / 15 |

No shape that came back whole under today's setting failed under the candidate. Four shapes changed category:

- t472053: whole under today (127.6 s), timed out under form (killed at 240 s).
- t271875: whole under today (132.4 s), timed out under form (killed at 240 s).
- t1158268 and t1514904: failed under today ("Orientation should be ccw order", at 227 s and 221 s), timed out under form.

### 11.2 Medians, on the 33 shapes whole under both

| | shapes | today: seconds / poles | form: seconds / poles |
|---|---|---|---|
| first thirty | 18 | 19.3 / 30 | 34.3 / 34 |
| second thirty | 15 | 47.3 / 34 | 76.5 / 34 |
| all | 33 | 23.3 / 32 | 44.7 / 34 |

A caveat on the seconds: a run killed at the time limit left its engine helper process running (five were still
running at 16:50, the oldest started about 15:23, load average 10 to 16 after the run). Later shapes, which includes
every candidate run, shared the machine with them. The pole and quad numbers do not depend on that; the seconds do.

### 11.3 The ruler, ten smallest shapes whole under both

Raw engine output (no finishing pass); each shape's own input mesh is the reference. Loops off the form (degrees) /
share of quads more than 20 degrees off (%) / corners off square (degrees) / detail lost. Lower is better.

| shape | today: quads, poles | today: loops / >20% / corners / detail | form: quads, poles | form: loops / >20% / corners / detail |
|---|---|---|---|---|
| t52137 (four triangles, a three-sided pyramid) | 6,575, 12 | 23.7 / 53.7 / 5.1 / 27.43 | 6,945, 12 | 23.4 / 52.9 / 5.0 / 26.75 |
| t472114 | 8,430, 12 | 11.2 / 38.3 / 0.3 / 0.00 | 8,430, 12 | the same |
| t1582416 | 8,852, 34 | 15.1 / 44.1 / 1.5 / 4.05 | 8,189, 34 | 15.6 / 43.9 / 1.4 / 4.32 |
| t369988 | 6,753, 16 | 9.8 / 19.2 / 2.6 / 0.40 | 7,421, 16 | 10.5 / 20.0 / 2.7 / 0.38 |
| t39579 | 7,163, 12 | 7.5 / 16.1 / 3.3 / 0.24 | 7,890, 12 | 7.4 / 15.1 / 4.1 / 0.33 |
| t225959 | 7,374, 28 | 11.7 / 25.7 / 4.4 / 1.20 | 8,121, 28 | 11.6 / 25.7 / 3.6 / 1.25 |
| t69883 | 10,202, 72 | 15.8 / 39.4 / 4.3 / 0.20 | 10,019, 72 | 15.0 / 36.7 / 4.0 / 0.11 |
| t89895 | 9,069, 32 | 14.6 / 33.1 / 4.4 / 0.90 | 9,218, 32 | 13.4 / 29.7 / 5.6 / 1.05 |
| t94492 | 11,539, 80 | 15.3 / 37.2 / 2.6 / 0.53 | 11,539, 80 | the same |
| t107067 | 12,789, 58 | 21.7 / 57.7 / 3.2 / 0.35 | 12,789, 58 | the same |

No shape was skipped; each took 2 to 5 s. Rows: `QUADRE_CORPUS/_runs/stage1_2026-11-10_rerun/ruler_rows.txt`.

### 11.4 What the numbers show

The new setting brought back 33 of the 60 shapes against 35 for today's setting, and the two it lost ran out of time
rather than breaking. On the 33 shapes both settings finished, the new setting took about twice as long and made about
the same number of poles (34 against 32 in the middle). On the ten small shapes the ruler measured, three came out
identical, and on the other seven the new setting was a little better on some columns and a little worse on others,
with no single direction.

---

## 12. Fable's reading of the corpus, and where the 25 no-result shapes stop (2026-11-10, 17:07)

### 12.1 The reading

- The must-hold rule held: nothing that works today breaks with `--form 1 --count-requantize`.
- On corpus shapes the setting is neither better nor worse on quality. Its gain is on sculpts (sections 4 and 10).
- The seconds in 11.2 cannot be used: stray helper jobs from timed-out runs were sharing the machine (11.2's caveat).
- **The default does not change on this result.** It waits for the four changed shapes rerun alone (12.3).
- The number that matters most belongs to neither setting: **25 of 60 shapes get no result at all.**

### 12.2 Where the 25 stop (today's setting; read from each shape's log, no new runs)

| where it stops | shapes | which |
|---|---|---|
| **The surface rebuild** (the first step, where the engine remakes the input as even triangles) does not finish in 90 s, twice | **15** | 635748, 55922, 331045, 1536356, 77917, 42501, 462522, 375245, 501151, 129906, 236142, 472130, 76143, 274379, 940414 |
| The quad layout fails with hard edges as grid lines, the retry runs out the 240 s | 5 | 73428, 90437, 1382593, 87659, 136635 |
| The quad layout fails with adaptive sizing, the retry runs out the 240 s | 2 | 267661, 42468 |
| The flow field fails ("Orientation should be ccw order"), the retry fails or runs out | 3 | 1514904, 1158268, 67857 |

Facts about the fifteen:
- They are not big. Nine of the fifteen have under 3,000 triangles; the smallest has 308. The largest has 1.2 million.
  So size is not the cause.
- The message the engine prints ("a paper-thin or folded part of this shape may be the cause") is a guess written
  into the engine, not something it measured.
- On the smallest (635748: 308 triangles, closed, one piece, no open or doubled edges) the rebuild's own log ends
  right after the crease finder (100 crease edges in 5 closed loops) and prints nothing more for 90 s. The input's
  mean edge is 6.93 and the target edge is 0.74, so every input triangle has to be cut into about ninety.
- Not yet known: whether the rebuild is stuck in a loop or only very slow on coarse inputs with creases. One probe
  answers it (12.4).

**So one cause accounts for 15 of the 25, and it sits in the first step, before any of the quad work.** If it is
one bug, fixing it could move the corpus from 35 of 60 toward 50 of 60. That is a lead, not a promise.

### 12.3 The harness bug, fixed

`ab_harness/tl.sh` killed only the command it started. The engine's helper processes (`--base-pass`, and the
rebuild) lived on after a timeout, for an hour in one case. Now the whole tree is killed, children first. Tested on a
stand-in: the old script leaves 2 processes behind, the new one 0, and a quick command still returns its own exit
code. Patch for the laptop's commit: `ab_harness/work/stage1_2026-11-10/corpus/tl_kill_tree_2026-11-10.patch`.
Every table made with `tl.sh` before today may carry the same fault where runs timed out (the 11-09 audit's 18 of
30 among them): counts of whole shapes stand, seconds near a timeout do not.

### 12.4 Next, in order

1. The four shapes that changed between the halves, rerun alone and one at a time (started 17:06; result in 12.5).
2. The probe on 635748: run the rebuild alone for 30 s with and without the crease finder, and look at where it is
   spending its time. Diagnosis only, no engine code.
3. David's calls: the default; and whether "every shape gets a result" goes ahead of thin quads.

### 12.5 The four changed shapes, rerun alone (17:06 to 17:30, one at a time, nothing else running)

| shape | today's setting | `--form 1 --count-requantize` |
|---|---|---|
| t271875 | whole, 114 s, 11,627 quads, 236 poles | whole, 117 s, the same quads and poles |
| t472053 | whole, 116 s, 8,474 quads, 52 poles | whole, 154 s, the same quads and poles |
| t1158268 | fails at 220 s ("Orientation should be ccw order") | fails at 242 s, the same error |
| t1514904 | fails at 202 s, the same error | fails at 208 s, the same error |

So the two "lost" shapes were lost to the crowded machine, not to the setting. Alone they finish, with the same
result as today's setting (on both the term's layout failed and the engine fell back to today's field, as designed);
the cost is the time of the failed try, 3 s on one and 38 s on the other. The other two fail the same way under
both. **Corrected count on these 60: the new setting brings back the same 35 shapes as today's.** A clean timing of
all 33 is still owed before any claim about speed.

### 12.6 The surface rebuild on the fifteen: found where it sticks (probe, 17:31 to 17:38, no engine code changed)

Shape 635748 (308 triangles). Outputs: `QUADRE_CORPUS/_runs/stage1_2026-11-10_probe_s1/` on the drive.

- The whole engine, alone on a quiet machine: fails the same way at 187 s. So this is not the crowded machine.
- The rebuild program by hand, the engine's exact options, 20 s limit each:

| target edge | crease finder | result |
|---|---|---|
| 0.496379472 (the engine's first try) | on | still running at 20 s, memory 576 MB and growing |
| 0.496379472 | off | still running at 20 s |
| 0.5 | on | still running at 20 s |
| 0.6 | on | done in 6 s, 83,620 triangles |
| 0.744569208 (the engine's second try) | on | still running at 20 s |
| 0.744569 (the same number, three digits shorter) | on | done in 4 s, 53,320 triangles |
| 0.9 | on | done in 2 s, 29,918 triangles |

- Caught in the act (a sample of the stuck process): all its time is in PMP's `split_long_edges` (the step that
  cuts every too-long edge in two), in the part that snaps each new point back onto the original surface, and the
  mesh's storage keeps growing. It is cutting without end, not merely slow.
- The crease finder is not the cause (it sticks with it off). Size is not the cause. A change in the ninth digit of
  the target edge decides between 4 s and never. That is the mark of a runaway, not of a hard shape.
- Not yet known: why the cutting does not end. The lead: 10.8 % of this input's corners are under 10 degrees
  (long thin triangles), and the snap-back onto such a triangle is the likely place for a bad number. One
  instrumented run settles it (print, per cutting pass, the edge count, the longest edge, and whether any point is
  not a number).
- Whether the other fourteen stick at the same place is not yet checked. Their logs end at the same line.

**What it means:** the largest single hole in the corpus (15 of 60) is very likely one fault in the first step,
on plain coarse shapes, and nothing to do with the quad work. This is the audit's stage 3 ("every shape gets a
result") with a concrete first target.

---

## 13. The fallback order switches the form term off on most hard-edged shapes (found 2026-11-24, iMac, Fable 5.2; engine 7deb273; design before code)

**How it was found.** The first corpus run with all four switches on was stopped three minutes in by its own early
check (my check was wrong: it expected `form: stiffness 1` in every log). Four of the first five shapes said instead
`form: the quad layout failed with the form term on this shape ...; trying today's field`, and one of them (107067)
came out with exactly the quad count of the run that never had the form term (12,545).

**What the logs of the 11-10 corpus run say** (`QUADRE_CORPUS/_runs/stage1_2026-11-10_rerun/form/`, 60 shapes,
`--form 1 --count-requantize`), counted today:
- 41 of the 60 shapes have hard edges.
- The form term was dropped on 34 shapes. **All 34 have hard edges.** Not one shape without hard edges lost it.
- On **29 of the 34** the very next attempt, form term off, failed again "with the hard edges as grid lines". The
  other 5 were killed by the clock before the next attempt reported.
- The form term was still on at the end of the run on **10 of 60** shapes.

**The cause, read in `quadre_engine_cli.cpp` (`run_base`, line 684).** When a layout fails, the engine tries its
fallbacks in a fixed order, and the first one is "switch the form term off" (commit 42607eb, 11-10, written for the
bracket). Only after that does it try the hard-edge fallback (drop the creases near the trouble spots and lay out
the rest). On a part with hard edges the first layout usually fails because of the hard edges, form term or not.
The engine blames the form term, switches it off for the rest of the run, fails again for the real reason, and only
then drops the creases. So on most corpus shapes "the stage 1 setting" was today's field plus one wasted attempt.

**What this changes in what was written before.** Section 11.4 said the new setting was "a little better on some
columns and a little worse on others, with no single direction" on the corpus and about twice as slow. Both are
this: the term was off on most of those shapes, and each paid for an extra failed attempt. Stage 1 has been
measured on sculpts (the bench, where there are no hard edges and the term stays on). It has not yet been measured
on the general run of shapes. My mistake of 11-10: the order was tested on one shape.

**The new order (only when `--form` is above 0; with `--form 0` nothing changes and the output stays
byte-identical):**

| attempt | today | new |
|---|---|---|
| 1 | all hard edges, form on | the same |
| 2 | all hard edges, **form off** | **creases near the trouble spots dropped, form on** |
| 3 | creases near the trouble spots dropped, form off | the same creases, form off (today's result) |
| 4 | no hard edges as grid lines, form off | the same |
| 5, 6 | one quad size; smoothest field | the same |

When the layout has no hard edges in it (every sculpt on the bench) the form term is still the first thing dropped,
as today, so those results do not change by a byte.

What to expect: on the common case (the full set of hard edges fails, the reduced set lays out) two attempts where
today takes three, and the form term kept. On the bracket (11-10: the reduced set fails with the term on and lays
out with it off) attempt 3 gives today's result in the same three attempts. The one way to do worse than today: a
shape where attempt 2 of TODAY (all hard edges, form off) would have succeeded now keeps fewer creases as grid
lines. The corpus has at most 5 such shapes of 34 and none confirmed; the test reports any by name.

Not in this change: turning the form term back on after all hard edges are dropped (attempt 4). Measure first how
many shapes end there.

**Tests.** Before and after, engine level, same flags: the five bench sculpts and the armor (no hard edges) must be
byte-identical with `--form 1`; the bucket and the bracket byte-identical with `--form 0`; the bracket with
`--form 1` reported (creases kept, form kept, quads, seconds); corpus shapes 107067 and 225959 must keep the form
term and take fewer attempts. Then the 60-shape corpus with all four switches on, where the form term's survival is
counted per shape. Work order: `QUADRE_ENGINE_FORMORDER_WORK_ORDER_2026-11-24.md`.

### 13.1 First build: four shapes better, one worse; the correction (2026-11-24, 16:10, Fable; nothing committed yet)

Opus built section 13's order as written (9 lines). Sculpts and every `--form 0` run byte-identical. On the six runs
that had the problem (`QUADRE_CORPUS/_runs/formorder_2026-11-24/FORMORDER_REPORT.md`):

| shape | attempts | form kept | hard edges kept | seconds |
|---|---|---|---|---|
| bracket | 3 to 2 | no to yes | 1,024 to 1,024 | 25.4 to 28.4 |
| 225959 | 3 to 2 | no to yes | 288 to 480 | 20.9 to 13.0 |
| 1382593 | 4 to 2 | no to yes | 0 to 221 | 34.0 to 18.6 |
| 635748 | 3 to 2 | no to yes | 528 to 528 | 20.6 to 16.8 |
| 76901 | 5 to 5 | no to no | 0 to 0 (byte-identical) | 203 to 198 |
| **107067** | 3 to 4 | no to no | **2,139 to 0** | 16.6 to 25.5 |

**What went wrong on 107067.** With the form term on, the first layout names 11 trouble spots; with it off, 20. So
the hard-edge retry drops 2 chains where today's drops 6, and fails again. The form term is then dropped, but the
layout is tried with that same too-large set of creases, the hard-edge retry may only run once, and everything is
thrown out. Section 13's table was wrong in its row 3: "the same creases, form off" is not today's result, because
today's crease set comes from the form-off failure, not the form-on one.

**The correction.** When the hard-edge retry ran with the form term on and failed, today's whole chain starts over
from its beginning: every hard edge back (the features file restored byte for byte), the form term off, and the
hard-edge retry free to run again. The order becomes:

| attempt | what is tried |
|---|---|
| 1 | all hard edges, form on |
| 2 | creases near attempt 1's trouble spots dropped, form on |
| 3 | all hard edges again, form off (this is attempt 1 of a `--form 0` run) |
| 4 | creases near attempt 3's trouble spots dropped, form off (today's result) |
| 5 on | no hard edges; one quad size; smoothest field, as today |

**The rule this buys, and its test: a run that ends with the form term dropped gives exactly the result of the same
run with `--form 0`, byte for byte.** So with the form setting on, a hard-edged shape either keeps the form term or
comes out as it does today, never worse. The price is up to two extra attempts on shapes where both form-on
attempts fail (107067: 4 attempts where today takes 3).

It also repairs a second slip in the first build: when the form-on failure names no trouble spots, the hard-edge
retry never got its turn after the form term was dropped. Now it does, as in today's code.

### 13.2 Second build: all five checks pass; committed as c15ae15 (2026-11-24, 16:17)

`formorder_2026-11-24/FORMORDER_REPORT_2.md`, the change read whole and the key results compared file against file by
Fable. Every `--form 0` run and every sculpt byte-identical to 7deb273; the four improved shapes keep the first
build's result; 107067 is byte-identical to the old order's result and to its own `--form 0` run (2,139 hard edges
back); the only two runs that still drop the term (107067, 76901) are byte-identical to their `--form 0` twins. The
rule of 13.1 holds on every test.

---

## 14. The corpus with all four switches on, engine c15ae15: the first measurement of stage 1 on the general run of shapes (2026-11-24, 16:19 to 16:57; Opus ran it, Fable read it)

Order `QUADRE_ENGINE_ALL4_CORPUS_WORK_ORDER_2026-11-24_v2.md`; outputs
`QUADRE_CORPUS/_runs/all4_v2_2026-11-24/` (`ALL4_REPORT.md`, `corpus_all4_table.txt`, `compare.txt`,
`form_table.txt`, `ruler_summary.txt`, `t76901/`, and Fable's `fable_vs_off/`). The same 60 shapes, two at a time,
240 s each, `--form 1 --count-requantize --s1-guard --s1-fast`, 5,000 asked.

### 14.1 How many came back

| setting | whole | timed out | failed |
|---|---|---|---|
| all switches off (11-10) | 35 | 8 | 17 |
| form and count fix only (11-10, old order) | 33 | 12 | 15 |
| guard and fast search only (11-12) | 55 | 3 | 2 |
| **all four, new order (today)** | **55** | **5** | **0** |

- Against all off: 21 gained, **one lost (76901)**. On the 34 whole under both: quad count ratio 1.025 in the
  middle, time ratio 0.84 (faster).
- Against guard and fast search only: 236142 gained (it failed there with "collapse thalf error"), **501151 lost**
  (whole there in 168 s). 42468 went from failed to timed out.
- Not whole: 267661, 42468, 501151, 76901, 940414. All five ran out of the 240 s; none broke.

### 14.2 The form term now reaches the shapes

| | 11-10 (old order) | today (new order) |
|---|---|---|
| whole shapes | 33 | 55 |
| form term kept to the end | 10 | **30** |
| form term dropped | 23 | 25 |

All 25 where it is still dropped have hard edges. (Three shapes keep the term although they keep no hard edge;
two drop it although they keep many: 107067, 1490844.)

### 14.3 The ruler (raw engine output, each shape's own input as the reference; lower is better)

**All four on against all switches off, the 34 shapes whole under both** (`fable_vs_off/ruler_summary_vs_off.txt`):

| column | better | worse | same | middle value, off | on |
|---|---|---|---|---|---|
| loops off the form (degrees) | 15 | 4 | 15 | 13.50 | 13.05 |
| quads more than 20 degrees off (%) | 16 | 3 | 15 | 31.85 | 28.45 |
| corners off square (degrees) | 7 | 11 | 16 | 3.40 | 3.80 |
| detail lost | 20 | 2 | 12 | 0.89 | 0.81 |

**The form term alone** (all four against guard and fast search only, 54 shapes whole under both), where the term
was kept (30 shapes): loops better on 19, worse on 1; quads far off the form better on 21, worse on 1; corners
better on 7, worse on 15 (3.30 to 3.65 in the middle); detail better on 12, worse on 5. Where it was dropped (24
shapes): the same within the margins on nearly every shape, as the rule of 13.1 says it should be.

Read: on the general run of shapes the form term does what it did on the sculpts. Loops line up with the form on
about two shapes in three where it gets to act, at the price of corners a third of a degree less square. With the
old order this was invisible.

### 14.4 The two shapes lost to the clock

- **76901** (a ring-shaped part). Alone it finishes in 201 s with all four on (45 s with all off), and with a
  plainer result: 4,938 quads through the last-resort field where all-off gives 6,890 with sizing. Timed
  (`t76901/all4.timed.log`): two 11 s attempts with the hard edges, then **two attempts of 84 and 81 s that both
  fail** ("Orientation should be ccw order"), then 12 s for the attempt that works. With the switches off the
  curvature field on this ring has no poles at all and the engine goes straight to the smoothest field. With the
  guarded rebuild the triangles differ a little, the field gets a few poles, and the layout grinds for 80 s before
  giving up. This is the pole-free-layout hole (the doughnut of section 3), reached by a real shape.
- **501151.** Six failed attempts in about a minute, then the last-resort attempt alone runs past three minutes. It
  squeaked through in 168 s on 11-12; the two extra form-on attempts (about 8 s) and a shared machine tipped it over.

Both are the same weakness: an attempt that is going to fail, or the last resort itself, can take one to three
minutes. That is a speed and time-budget job (a cap per attempt, and why a failing layout takes 80 s), not a quality
one. Listed as open.

### 14.5 Where this leaves the question of defaults (David's word, not taken)

For: 55 whole against 35; better loops and less detail lost on the shapes both finish; faster in the middle; the
bench unchanged by the guard and improved by the form term (sections 4 and 10; rebuild note section 24). Against:
76901 is lost under a 240 s clock and comes out plainer when it does finish; corners a little less square. The
engine is in no student build, so "default" here means what the engine does when no switch is given.

---

## 15. The four switches are the default (2026-11-24, 17:29; David's word at 17:14; engine d557af3, README df1e9bc)

Asked with section 14's table in front of him, David: "Yes, make it the default, and then set the handoff, and I'll
begin again in a new session."

`quadre_engine` with no switch now runs `--form 1 --count-requantize --s1-guard --s1-fast`. Each can be switched off:
`--form 0`, `--no-count-requantize`, `--no-s1-guard`, `--no-s1-fast`. The old spellings still work. Built by Opus from
`QUADRE_ENGINE_DEFAULTS_WORK_ORDER_2026-11-24.md`; the change is 11 lines; checked by Opus and again by Fable, file
against file (`ab_harness/work/defaults_2026-11-24/`, `DEFAULTS_REPORT.md`):

- the new build with no switch is byte-identical to c15ae15 with the four on, on all seven bench shapes;
- the new build with the four switched off is byte-identical to c15ae15 with none (bucket, bracket);
- each switch off alone matches c15ae15 with the other three on (bucket).

**Two things that follow, for whoever runs the bench next:**
1. **The reference for "unchanged" is now `ab_harness/work/defaults_2026-11-24/after/<shape>_default.obj`** (engine
   level, `--count 5000 --calign`, seven shapes). Every earlier "byte-identical to 14f1617 / ecb3375 / 7deb273 with the
   switches off" check now needs the four `off` switches spelled out to mean the same thing.
2. **The old harness scripts changed meaning.** `run_form.sh <...> 0` and `sweep.sh ... -- 0` pass `--form 0` only, so
   their "today" runs now have the guard, the fast search and the count fix ON. A true all-off run needs
   `--form 0 --no-count-requantize --no-s1-guard --no-s1-fast`. The scratch operator no longer needs
   `QUADRE_ENGINE_FLAGS` to get the candidate setting; it gets it by default.

Not changed: `isotropic_remesh`'s own defaults (the engine passes its switches explicitly); the shipped Quadre
(0.4.7 for students, 0.4.12 built) which does not contain this engine.
