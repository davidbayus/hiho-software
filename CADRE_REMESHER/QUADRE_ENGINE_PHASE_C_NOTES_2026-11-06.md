# The Quadre engine, Phase C notes: adaptive sizing (2026-11-06 evening, iMac, Fable, "Do it here")

David's order (17:06): Phase C (sizing) before Phase B (features), with A2's two proposals as C's first commits.
Design doc: section 1 (facts 1, 5, 8: Exoside's measured sizing rule, noise at the quad scale, the count semantics),
section 2.2 (S3, S5, S6, S7, S9), section 5 (Gate C). Previous records: A0, A1, A2 notes in this folder.

## 1. Design note (half a page, written before the code)

**What goes in.** metriko's integer-grid map takes the per-face field vectors `ext` WITH their lengths: its
integration divides the whole field by one number, the mean vector length (`avg_norm`), and otherwise uses each
face's vector as that face's target gradient (`parameterization_integ.ipp`, lines 42 to 67). The vectors are unit
only because `compute_extrinsic_field` normalises them. So a per-face quad size h_f enters by building `ext`
ourselves with length 1 / h_f: the map, the quantization (arc lengths are read in the map) and the extraction all
follow, with nothing changed inside the submodule. This needs our own copy of metriko's 90-line pipeline driver
(`compute_quadrangulation_impl` in `lib.h`), which A2 already asked for: `src/quadre_base.h`, MPL-2.0 as that licence
requires for a file carrying its code, metriko's headers included unchanged. The same copy is where the field hooks
go (A2's proposals): the curvature guess smoothed at the quad scale and blended by confidence (S5), and the zero-pole
rule.

**The sizing field h (S3, version 1, isotropic).** On the working mesh after metriko's scaling (a quad edge = 1):
per face, the bend b in degrees over one quad edge along the most bent direction, read from the dihedral angles of
the face's own three edges (a curvature tensor per face, its larger eigenvalue) and then diffused over a radius of
0.35 quad (the measure A0 validated: a sphere reads 3.1 against 2.9 expected), so sculpt stroke noise at the triangle
scale is not read as curvature. Exoside's measured rule: l(b) = min(1, sqrt(10 / b)); with the panel's adaptivity a
(0 to 100 percent, default 50): h = (1 - a) + a * l(b). Then a gradation limit (no face smaller than 1 / 1.3 of its
neighbour, by min-propagation until stable; Exoside's measured p90 ratio is 1.27) and one smoothing pass. Flat areas
never grow: h <= 1 everywhere.

**The two count semantics (one scalar each).** With `ext` lengths 1 / h_f, the map's own normalisation makes the
MEAN face land at the nominal quad; the semantics are set by rescaling the grid scale once. Adapt Quad Count ON (the
default, Exoside's Blender default, David's armor run): flat faces get exactly the nominal quad and curves add quads,
so the grid scale is divided by mean(1 / h). OFF (respect the count): the quad count is kept by multiplying the grid
scale by sqrt(area-weighted mean of 1 / h^2). The A2 pre-scale (0.95) and the second-pass correction stay on top.

**Steps, one commit each, the engine suite before and after each:** C1 the driver copy, no behaviour change
(regression: identical suite numbers); C2 the zero-pole rule (a field with no singular vertex cannot seed metriko's
T-mesh: use the smoothest field for that pass and say so); C3 the curvature guidance smoothed at two radii and
blended per face by confidence (A2 4f, 2a + 2b); C4 the sizing field and the two count semantics (`--adaptive A`,
`--adapt-count on|off`, h written next to the result for the eye); C5 the gradation limit tuned on the bench.

**Gate C (design doc):** the armor's narrow wall comes out as a row of thin quads; detail lost at or under 0.6 on
the armor and at or under 0.45 mean on the bench; the count within 10 percent with Adapt Quad Count OFF; blind
sheets for David. Checks along the way: a sphere stays uniform (h = 1 everywhere), the Chibi's neck, eyes and hands
get smaller quads, the Chibi's detail lost drops from 0.69 toward Exoside's 0.27.

**Risks named in the design (section 6) and the answer here:** sizing may break the injectivity barrier or the
quantization's guarantees; the map is still one seamless parametrization with a smooth target, so the barrier
applies unchanged, and the gradation limit keeps the target smooth; if a shape fails only with sizing on, the pass
is retried with sizing off (the child-process retry already exists) and the report says so.

## 2. What was built (six commits in `SOFTWARE/QUADRE_ENGINE`, 17:06 to 17:55, the engine suite before and after each)

| step | commit | what | suite outcome |
|---|---|---|---|
| C1 | 54f4b33 | `src/quadre_base.h`: our copy of metriko's pipeline driver (MPL-2.0 file), the CLI's base pass runs it | identical numbers to A2 (regression clean) |
| C2 | 1e51e85 | the zero-pole rule: no poles with the curvature field = the smoothest field for that pass, said in plain English; none on either = a message, not a crash | the torus: no crash, no wasted pass; suite unchanged |
| C3 | d9b6b70 | the curvature guidance diffused at two radii (4 and 36 mean face areas), the sharp one kept where the guess is above the 0.6 quantile, the wide one where it is weak, smooth blend; metriko's private principal matching copied for a field built outside its constructor | A2's dense armor working mesh passes (16 s; metriko's single radius still throws); poles unchanged 52 / 32 / 145 / 40; loops 10.3 / 17.8 / 11.8 / 9.6 (were 10.4 / 18.3 / 11.4 / 9.7); the armor 10 s faster |
| C4 | 8b96de6 | the sizing field h (section 1) entering as the field vectors' length 1 / h; Adapt Quad Count ON and OFF as one rescale each; `--adaptive`, `--adapt-count`, `--size-smooth`, `--gradation`; the count correction aims at ask x factor when ON | sphere: no face refined; Chibi detail lost 0.68 -> 0.55 at equal count |
| C5 | 0d98a50 | the gradation limit per quad length (gradation^d between neighbouring triangles, d their centroid distance in quad units) | faithful to Exoside's 1.27-between-quads, and it widens the refinement: the eagerness is in the bend rule |
| C6 | 5c4527e | the bend threshold b0 = 20 degrees (was 10), calibrated to Exoside's own counts; a layout that fails with sizing on is retried with one size everywhere | counts land on Exoside's; the armor with the count kept delivers through the fallback |

Also built, not shipped: `bench/`'s sweep lines are in the commands of this session's handoff; the C4 and C5 pictures in
`ab_harness/work/engine_c/renders/`.

## 3. The calibration sweep (5,000 asked, curvature field, one pass, no count fix; "adds" = the quads the curves add with Adapt Quad Count ON)

| shape | b0 10, smooth 4 | b0 10, smooth 16 | **b0 20, smooth 4** | b0 20, smooth 16 | b0 40, smooth 4 | b0 40, smooth 16 | Exoside at adaptive 50 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Chibi adds | 64 % | 52 % | **19 %** | 13 % | 3 % | 1 % | 19 % (5,956 for 5,000) |
| armor adds | 489 % | 364 % | **200 %** | 140 % | 63 % | 37 % | 237 % (16,838 for 5,000) |

So the rule as measured in October ("sqrt(10 / b)") refines twice as eagerly as Exoside when b is read the way S3 reads
it (the tensor of a face's three dihedral angles, diffused over about one quad); b0 = 20 with smoothing 4 lands both
shapes on Exoside's counts within a few percent. The sphere stays uniform at every setting.

## 4. The suite, before and after (reference = the 150K surfaces; ON = Adapt Quad Count on, the default)

| shape | version | faces | poles | flow° | ang° | angBad% | fidS‰ (detail lost) | fidMax‰ | time |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Chibi | C3, one size (= before sizing) | 4,892 | 52 | 10.3 | 2.6 | 0.02 | 0.68 | 16.0 | 12.9 s |
| | C4 ON (b0 10) | 7,882 | 52 | 9.1 | 3.2 | 0.03 | 0.38 | 9.7 | 45.8 s |
| | **C6 ON (b0 20)** | **5,818** | **52** | **9.8** | **2.7** | 0.01 | **0.51** | 11.1 | 13.4 s |
| | C6 OFF (count kept) | 5,073 | 52 | 9.9 | 2.8 | 0.02 | 0.59 | 12.0 | 14.0 s |
| | Exoside 1.4 | 5,956 | 79 | 7.0 | 7.2 | 0.40 | 0.27 | 3.7 | |
| bucket | C3 | 5,051 | 32 | 17.8 | 3.4 | 0.00 | 0.33 | 4.6 | 10.6 s |
| | **C6 ON** | 4,874 | 32 | 18.3 | 3.6 | 0.00 | 0.32 | 3.7 | 11.7 s |
| | C6 OFF | 4,984 | 32 | 18.5 | 3.6 | 0.00 | 0.32 | 3.1 | 12.1 s |
| | Exoside 1.4 | 4,657 | 68 | 12.2 | 9.6 | 0.14 | 0.31 | 2.4 | |
| Goblin Armor | C3 | 4,927 | 145 | 11.8 | 5.9 | 0.28 | 2.84 | 22.5 | 18.6 s |
| | C4 ON (b0 10) | 19,875 | 145 | 10.6 | 3.9 | 0.07 | 1.54 | 19.7 | 29.6 s |
| | **C6 ON** | **14,042** | **145** | **10.9** | **4.3** | 0.06 | **1.85** | 26.4 | 25.4 s |
| | C6 OFF | sizing failed in the T-mesh collapse, one-size fallback: 4,927 | 145 | 11.8 | 5.9 | 0.28 | 2.84 | 22.5 | 23.5 s |
| | Exoside 1.4 | 16,838 | 209 | 7.6 | 6.3 | 0.40 | 0.54 | 8.5 | |
| bracket | C3 | 5,224 | 40 | 9.6 | 2.1 | 0.00 | 4.86 | 15.6 | 25.3 s |
| | **C6 ON** | 8,122 | 40 | 11.7 | 2.2 | 0.00 | 4.86 | 13.9 | 26.9 s |
| | C6 OFF | 5,070 | 40 | 10.7 | 2.3 | 0.00 | 5.29 | 17.7 | 26.8 s |

Reading it: sizing does what it is for on the sculpt (the Chibi's detail lost drops by a quarter at the same count
and by a third at Exoside's count, its loops improve, its corners stay at 3 degrees against Exoside's 7); it does
little on the bucket (a lumpy blob with no real rims); on the armor it buys a third of the detail gap at Exoside's
count (2.84 -> 1.85) but Exoside's 0.54 stays far ahead; on the bracket it adds quads without buying detail (its
bevels are hard edges, which need Phase B's curves, not smaller quads) and costs two degrees of loop alignment.
Poles never move: sizing changes quad size, not the layout's singularities. Time: one pass in most cases now.

## 5. The eye (one mesh per image, 1,400 px, `work/engine_c/renders/`, the C4 (b0 = 10) results, described before judged)

- **Chibi, sizing ON, front and head:** the loops ring each eye socket with three or four concentric rings, a 3-5 pair
  at each socket's lower outer corner and a 5-pole at its upper corner; the quads shrink smoothly from the top of the
  head (big) to the socket rims and the neck (small), the neck a tight band of small quads, the fingertips small; the
  body a big regular grid; no pole cluster anywhere on the face. **Exoside, same views:** the same socket rings and
  the same size gradient, plus its pole cluster at the chin centre (a 6-pole with three 3-poles) and a 3-5 pair at
  each top corner of the head. The two pictures are close enough that the difference is the chin cluster, which the
  engine does not have, and slightly bigger quads on the engine's head top.
- **Armor, sizing ON, front:** the dish is ringed by concentric loops down its wall and across its floor, the shoulder
  discs likewise with radial lines to their centres, the plate's rounded-square rim carries a band of small quads
  following it, the narrow walls between plate and frame are rows of small quads, the hem a band; 145 poles, no
  knots, no seam; at b0 = 10 it is dense everywhere near a rim (19,875 quads), at b0 = 20 (not rendered) the same
  with Exoside's count. **Exoside:** the same rings, fewer and bigger quads in the dish floor, quads smaller still at
  the rims, 209 poles. The visible gap left is the rims as crisp feature loops with one pole per corner: Phase B.

## 6. Gate C, as it stands (David's eye decides)

- The armor's narrow wall as a row of thin quads: yes in the pictures (section 5).
- Detail lost at or under 0.6 on the armor: **no** (1.85 at Exoside's count; 0.54 is Exoside's). The quads are the
  right size but not placed on the rims as feature loops; that is Phase B's work, as the design said.
- At or under 0.45 mean on the bench: the two sculpts average 0.42 (Chibi 0.51, bucket 0.32); the hard-surface
  shapes do not (armor 1.85, bracket 4.86, both feature shapes).
- The count within 10 % with Adapt Quad Count OFF: yes on all four (5,073 / 4,984 / 4,927 / 5,070).
- Blind sheets: `CADRE_REMESHER/AB_2026-11-06/ENGINE_C_BLIND/BLIND_C_{chibi,bucket,goblin}.png` (A/B/C shuffled: the
  engine with sizing on, Exoside, the shipped Quadre; poles hidden; key in `BLIND_C_KEY.json`, not opened). The
  bracket sheet was skipped (its saved Exoside result carries a different file name).

## 7. Next steps (for David's decision, not taken)

1. **Phase B, features:** user marks and hard edges by angle as integer isolines of the map (S4 + S6 in the design),
   so the armor's dish, plate rim and shoulder discs and the bracket's bevels become rings with one pole per corner.
   The sizing field is now there for the feature finder to read. This is where the armor's detail gap and the
   bracket's regression are.
2. **Sizing's own refinements, later:** anisotropic sizing (two lengths per face along the principal directions,
   section 2.2 of the design), a denoised normal field (S2) instead of the raw dihedral angles, the smoothing radius
   tied to the quad edge rather than fixed at 4.
3. **The armor with the count kept** fails in the T-mesh collapse with sizing on (the plates' quads become 1.7x the
   nominal); the fallback delivers one size everywhere. A gentler OFF rescale (cap the plate quads at 1.3x nominal
   and accept a count over the ask) would keep sizing in that mode.
4. His eye on the three blind sheets before Phase B starts. (Done, 20:20: section 8.)

## 8. David's ranking of the three blind sheets (20:20; the key opened only after he ranked)

His words: bucket "C looks the best. Then A, then B, but A and B are close"; Chibi "C is the best, then B, then A. B
would be better, but it's not symmetrical, so I can kind of tell that's probably our quadre one"; armor "C is the
worst, then A, and then B is the best."

| sheet | 1st | 2nd | 3rd | what the ruler said |
|---|---|---|---|---|
| Chibi | Exoside (C) | **engine C6 (B)** | Quadre 0.4.7 (A) | engine ahead on poles 52 / 79 and corners 2.7 / 7.2, behind on loops 9.8 / 7.0 and detail 0.51 / 0.27 |
| bucket | Exoside (C) | Quadre 0.4.7 (A) | engine C6 (B), "close" | 0.4.7's loops 10.2 off against the engine's 18.3; corners and detail the engine's |
| armor | Exoside (B) | **engine C6 (A)** | Quadre 0.4.11 (C) | detail lost 0.54 / 1.85 / 2.30, the same order |

Reading it:
- Exoside first on all three. The engine second on two of three (the Chibi, the armor) and third on the bucket by a
  hair. The shipped Quadre beat the engine once (the bucket) and lost twice. At 14:45 (A1) he could not rank the
  armor at all ("all horrible"); on 10-03 Exoside took 9 of 10 against 0.4.7.
- **The Chibi was the engine's to win, and symmetry is what it lost on.** Exoside and 0.4.7 ran with X symmetry on
  (Phase A notes, section 5); the engine has no symmetry at all. He read the asymmetric one as ours (right this time)
  and said it would otherwise have been his first pick. That is the second sheet in a row where his eye went to
  symmetry on the Chibi (A1 notes, 9b). Symmetry sat in Phase D (January) in the design; this moves it up.
- The armor: his order is the ruler's order (detail lost). What is left is what section 5 saw: the rims as crisp
  feature loops with one pole per corner. Phase B.
- The bucket: a lumpy sculpt with no rims and no clear direction for the field to follow; 0.4.7's finishing pass
  aligns its loops better there (10 against 18 degrees off) and his eye saw the difference as small. Not where the
  next work is.
- This round the ruler and his eye agree on every sheet. On 10-03 they did not; closing that gap was the point of
  the harness work since.

What it changes in the order (a recommendation for his OK; the design doc's section 5 gets the change when Phase B's
design note is written):
1. **Phase B, features**, as planned: hard edges and marks as integer isolines of the map (the armor's rims, the
   bracket's bevels).
2. **Symmetry right after B, not in January.** Proposed route, which needs B's machinery and so comes after it: cut
   the shape at the mirror plane, cap the half with a flat disc so it is closed again (the engine is closed shapes
   only), run the closed half with the cap's rim as a feature loop so a row of quad edges lands exactly on the
   plane, drop the cap's quads, mirror, merge the plane vertices. Exoside keeps symmetry inside its engine; the
   capped half gets the same result from outside without touching metriko. Count: the half gets half the ask less
   the cap's share (the 0.3.8 notes measured the cut-edge strip at 10 to 30 % heavy; with a cap that becomes a
   known number to subtract).
3. Then sizing's own refinements (anisotropic, the S2 denoised normals) and the OFF-mode armor fallback, as section
   7 had them.

Nothing was built after the ranking tonight. The engine repo is clean at the README commit (3520383).
