# The Quadre engine, Phase A2 notes (two engineering fixes before Phase C), 2026-11-06, iMac (Fable side session)

Two fixes asked for after Phase A1 (its notes, section 12, points 2 and 3), done before any sizing or feature work:
**FIX 1**, the count correction made cheap (S9: a pre-scale on the first base pass, measured), and **FIX 2**, the
curvature-aligned field's two failures (a crash on a torus, a throw on the dense Goblin Armor copy) traced to their
cause inside metriko without changing metriko, with a proposal for the fix. House rules kept: design before code, one
change at a time, the engine suite before and after, nothing in `external/`, nothing installed in David's Blender
(0.4.11 stays), the shipped `quadre/` untouched, results under `ab_harness/work/engine_a2/` (outside git), commits in
`SOFTWARE/QUADRE_ENGINE/` only (its own repository; the iMac's `SOFTWARE/.git` is broken and is never touched).

Session 16:05 to the time in section 7. Repository state: section 7.

---

## 1. FIX 1, the design (half a page, written before the code)

**Fact (A1, section 4):** metriko's quantization rounds every arc of the T-mesh down to a whole number of quads, so
the first base pass lands under the ask: 84 % (Chibi), 88 % (bucket, first sculpt, alien tree), 89 to 91 % (armor),
92 % (bracket), and 101 % on the one hard-surface piece (student B). A1's correction pass (quad edge scaled by
sqrt(got / asked), run again) then lands within 2 to 4 % but costs a whole base pass, 10 to 25 s, on most shapes.

**Change:** the quad edge of the FIRST pass is scaled by a factor k (`--count-prescale`, default from the
measurement below; 1.0 reproduces A1), so the pass aims a little small and the rounding brings it to the ask. The
correction pass stays as the fallback, now **two-sided**: it runs when the first pass lands more than 10 % off the
ask in either direction (before the pre-scale an overshoot could not happen, so A1's one-sided check was enough;
with it, it can, on hard surfaces). The second pass scales from the pre-scaled edge. Both counts are reported as
before; the JSON gains `count_prescale` and `scale_first`. With `--scale` (metriko's own knob) nothing is
pre-scaled: that number is taken as given.

**Measurement plan:** `bench/prescale_sweep.sh`: for each of the four suite shapes plus B10 (the hard-surface
outlier), one engine run with the count fix off (gives the working mesh and the k = 1 count), then one base pass per
factor on the same working mesh, counting the quads and timing the pass. Pick the k that lands the most shapes inside
10 % (ideally inside 5 %) in one pass, overshoot included. Then the suite before (k = 1) and after (the chosen k) with
the same binary.

## 2. FIX 1, measured

### 2a. The sweep (5,000 asked, curvature-aligned field, one base pass per cell; `work/engine_a2/sweep/sweep.txt`)

| factor k | Chibi | bucket | Goblin Armor | bracket | student B (hard surface) | within 10 % | within 5 % |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1.00 (A1) | 4,194 (84 %) | 4,391 (88 %) | 4,530 (91 %) | 4,575 (92 %) | 5,040 (101 %) | 3 of 5 | 1 |
| 0.92 | 4,846 (97 %) | 5,150 (103 %) | 5,111 (102 %) | 5,512 (110 %) | 5,880 (118 %) | 3 | 3 |
| 0.93 | 4,750 (95 %) | 4,978 (100 %) | 5,171 (103 %) | 5,341 (107 %) | 5,760 (115 %) | 4 | 3 |
| 0.94 | 4,790 (96 %) | 4,874 (98 %) | 5,118 (102 %) | 5,096 (102 %) | 5,510 (110 %) | 4 | 4 |
| **0.95** | **4,716 (94 %)** | **4,765 (95 %)** | **4,867 (97 %)** | **5,026 (101 %)** | **5,394 (108 %)** | **5 of 5** | 4 |
| 0.96 | 4,551 (91 %) | 4,892 (98 %) | 5,039 (101 %) | 5,053 (101 %) | 5,394 (108 %) | 5 | 4 |

Reading it: the response is not smooth (the Chibi gives 97 % at 0.92 and 94 % at 0.95: rounding is discrete, every
arc flips at its own moment), so no factor can do better than about plus or minus 5 %. The mean first-pass landing at
k = 1 is 91 % over the five shapes, and sqrt(0.91) = 0.954 is the textbook factor; **0.95 is the one that lands all
five inside 10 % in one pass** (94 to 108 %). 0.94 is tighter on the four sculpt-and-bracket shapes (all inside 5 %)
but sends the hard-surface piece to 110 %, where the fallback pass would fire and cost it 10 s; 0.96 leaves the Chibi
at 91 %, one quantization flip away from the fallback. **Chosen: 0.95** (`kCountPrescale` in the CLI). Pass times in
the sweep (8 to 27 s) move with the T-mesh configuration of each scale, not with k.

### 2b. The suite before and after (same binary; before = `--count-prescale 1`; `work/engine_a2/suite_before`, `suite_after`)

| shape | before: quads (passes) | before: base s / total s | after: quads (passes) | after: base s / total s |
|---|---|---:|---|---:|
| Chibi 150K | 5,069 (2: 4,194 then corrected) | 20.7 / 22.5 | **4,716 (1)**, -5.7 % | **10.0 / 11.7** |
| bucket 150K | 5,088 (2: 4,391 then corrected) | 22.3 / 23.9 | **4,765 (1)**, -4.7 % | **10.6 / 12.2** |
| Goblin Armor 150K | 4,530 (1), -9.4 % | 20.2 / 22.4 | **4,867 (1)**, -2.7 % | 27.3 / 29.4 |
| bracket 2.6K | 4,575 (1), -8.5 % | 8.3 / 24.9 (S1 16.6) | **5,026 (1)**, +0.5 % | 9.3 / 25.8 (S1 16.5) |
| sum | | 71.5 / 93.7 | | 57.2 / 79.1 |

Every shape is one pass; every count is within 6 % of the ask (before: within 2 % where the correction ran, 8 to 9 %
under where it did not); the two shapes that paid for a second pass are twice as fast; the armor's single pass is 7 s
slower at this scale (the sweep shows the same: 27 s at 0.95, 17 s at 0.96, the SLIM relaxation's doing, not the
pre-scale's). Total engine time on the suite 93.7 -> 79.1 s.

The ruler (reference = each shape's 150K surface; unchanged columns are the proof that only the count moved):

| result | faces | poles | flow° | ang° | angBad% | fidV‰ | fidS‰ | fidMax‰ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Chibi before / after | 5,069 / 4,716 | 52 / 52 | 10.6 / 10.4 | 2.5 / 2.4 | 0.01 / 0.01 | 0.00 / 0.00 | 0.66 / 0.68 | 14.7 / 14.1 |
| bucket before / after | 5,088 / 4,765 | 32 / 32 | 18.6 / 18.3 | 3.7 / 3.7 | 0.00 / 0.00 | 0.00 / 0.00 | 0.33 / 0.35 | 4.6 / 3.4 |
| Goblin Armor before / after | 4,530 / 4,867 | 145 / 145 | 11.4 / 11.4 | 5.1 / 5.6 | 0.19 / 0.24 | 0.00 / 0.01 | 2.78 / 2.78 | 29.0 / 31.0 |
| bracket before / after | 4,575 / 5,026 | 40 / 40 | 9.7 / 9.7 | 2.0 / 1.9 | 0.00 / 0.00 | 0.00 / 0.00 | 4.59 / 4.61 | 16.7 / 15.3 |

Same poles on every shape, loops and corners within a tenth of a degree (the armor's corners 5.1 -> 5.6 is a
different quantization at a different scale, inside the run-to-run band), detail lost moves with the count as it
should (fewer quads on the Chibi, 0.66 -> 0.68; more on the bracket). FIX 1 is a count-and-time change only.

What it does NOT fix: the count on a coarse input without S1 (the raw 9K torus lands 432 of 1,500 asked with the
smoothest field, 29 %: at 6 triangles per quad the quantization rounds almost everything away; with S1 the same torus
lands 78 %); low counts (A1's 1,500-quad Chibi corrected only from 89 to 92 %, because with few quads per arc the
rounding is a bigger share). Both are inside the fallback's reach and are Phase C/D matters (the sizing field changes
the arc lengths anyway).

## 3. FIX 2 in one paragraph

Reproduced both with `--base-pass` (the torus: signal 11 in about a second, with or without S1; the dense armor
working mesh kept from A1: the throw in 3.95 s). Neither is the curvature estimate being undefined on flat or umbilic
faces (measured: zero faces with a zero estimate on either shape; the solved field is weak on 0 % of the torus and
4 % of the armor). **The torus fails because the curvature-aligned field is perfect on it: zero poles, and metriko's
T-mesh is seeded from the poles, so with none the Tutte stage reads an empty list and dies** (`tutte_params.h:241`).
**The armor fails because the curvature guess, read at the triangle scale on its bevels and rims, gives the field
128 poles of which 114 sit closer than one quad edge to another, the quantization then has 594 zero-length arcs to
collapse, and one chain of zero-width patches is a shape metriko's collapser rejects** ("the merged line ends on
different sides", `emesh_collapse_tq_execute.ipp:178`). Smoothing the curvature guess at the quad scale instead of
the triangle scale (a public constructor argument metriko's own driver never sets) takes the dense armor through
whole with fewer poles and better alignment; the torus needs a "no poles at all" rule instead. Both rules are ours to
build in S5 (section 4f), none of it is built today beyond the diagnostic tool.

## 4. FIX 2: why the curvature-aligned field fails (cause found, nothing in metriko changed)

### 4a. How the field is made (metriko, `include/metriko/nvec/face_rosy_field.h`, read, not modified)

Both fields are a complex number per triangle whose angle is the cross direction (times four, because a cross looks
the same after a quarter turn). The **smoothest** field is the lowest eigenvector of the connection Laplacian: the
smoothest cross field the surface allows, curvature ignored. The **curvature-aligned** field starts from a per-triangle
guess of the principal curvature direction: for each of the triangle's three edges, the edge direction squared, times
the dihedral angle across that edge, divided by the edge length, summed and quartered (`principalCurvatureDir()`). This
guess is a complex number whose angle is the direction and whose size is how strongly the surface bends more one way
than the other (zero on a flat plate and on a sphere-like spot, large on a bevel or a rim). It is squared (for the
4-rosy), **diffused over the surface** by a radius of about two triangle edges (`guidanceSmooth = 4` mean face areas, the
constructor's default; lib.h never passes anything else), normalised as a whole (one scalar for the entire mesh, not per
face), and used as the right-hand side of the Laplacian: the field is the smoothest field that leans toward this guess.
Only the angle of the solution is used; its size is thrown away. So, two things to check: (1) faces where the guess is
undefined (flat or umbilic: size near zero), and (2) faces where the solved field is near zero (its angle is then noise).

### 4b. The torus: zero poles, and metriko needs at least one (the crash)

`field_diag` (our new bench tool, section 4e) on the test torus (96 x 48, 1,500 asked, raw 9K triangles and the 59K S1
copy alike):

- the curvature guess is defined everywhere (no face has size zero; none under a tenth of the median; the torus has no
  umbilic points, its meridian bends 2.5 to 4 times harder than its parallel everywhere);
- the solved field is strong everywhere (smallest face 0.33 of the largest) and lies **3.2 degrees off the curvature
  direction** on the raw torus, 1.8 degrees on the S1 copy: a near-perfect grid along meridians and parallels;
- and it has **zero singularities**. On a torus that is the ideal cross field (the surface's Euler number is 0, so no
  pole is required), and it is exactly what metriko cannot digest: the motorcycle graph is seeded from the singular
  vertices (`tmesh/motorcycle.h`, `gen_ports(singular)`), with none it traces nothing, the T-mesh has **0 T-halves and 0
  T-quads**, quantization has nothing to do, and `compute_tutte_parameterization` (`tutte/tutte_params.h:241`) reads
  the first entry of an empty list of T-quad half-data (`data.begin()->half`) and dies with signal 11. The crash
  handler's backtrace names that function; the stage prints before it say "t-mesh: 0 thalfs, 0 live tquads".
- The smoothest field on the same torus has 12 poles (6 of each kind, 4 quads apart), so it passes, with a worse grid
  (22.5 degrees off the curvature direction).

So the torus is not a weakness of the curvature estimate; it is the estimate being too good for the pipeline behind it.
Condition: **no singular vertex at all**. Any closed surface of genus 1 with a clean cross field will do this (a ring,
a handle, a tube bent into a loop); a sphere-like shape cannot (it must have poles).

### 4c. The dense armor copy: poles too close together, and one T-mesh collapse the collapser cannot digest (the throw)

The failing input is the operator's working mesh of the dense Goblin Armor (2.7M triangles collapsed to 400K, S1 to
70,148), kept from the A1 run and copied to `work/engine_a2/input/goblin_dense_work_70k.obj`; scale 0.0170614
(5,000 asked). A direct base pass reproduces the throw in 3.95 s; the smoothest field on the same mesh finishes in
24.5 s with 4,464 quads (301 patches).

What `field_diag` measures on it (curvature-aligned, metriko's default smoothing):

- the curvature guess is defined on 95.4 % of faces (4.6 % under a tenth of the median: the flat plate faces), and the
  solved field is weak on only 4.2 % of faces. So "undefined on flat or umbilic faces" is NOT the cause: those faces get
  a smooth interpolated direction, as on the smoothest field.
- **128 singularities (56 three-poles, 72 five-poles), nearest neighbour 0.69 quad edges on average, and 114 of the 128
  sit closer than one quad edge to another pole.** The smoothest field on the same mesh: 97 poles, 74 closer than a quad.
  The extra, tightly paired poles are born where the per-triangle curvature guess flips direction within a quad's width
  (the armor's bevels and rims are a few triangles wide; the guess is read and smoothed at the triangle scale, about
  0.9 of a quad edge, while the quads are 2.3 triangle edges across).
- Every pole pair closer than a quad produces zero-length arcs in the quantization: **594 of 2,112 T-halves (28 %)**
  come out zero-length against 358 of 1,616 (22 %) for the smoothest field, in 396 patches against 303. metriko then
  collapses those zero-width T-quads (`tmesh/emesh_collapse_tq_execute.ipp`), merging each band's two sides into one
  line; the check at line 178, `top_bgn == top_end`, "the merged line ends on different sides", rejects a band whose
  merged line starts on one side and finishes on the other with no run on the far end, a shape that chained zero-width
  bands around a pole cluster produce. The stage prints put the throw in "t-mesh collapse" (3.99 s in), after the
  parametrization and quantization succeeded.
- It is a matter of which cluster you get, not how many: the 150K reference's working mesh, which the suite passes with
  the curvature-aligned field every time, has MORE of them (145 poles, 119 closer than a quad) and survives its collapse.

Condition: **many poles closer than one quad edge to each other** (here 89 % of them), from a curvature guess that is
taken at the triangle scale; the failure point is downstream, in the T-mesh collapse, and whether it fires on a given
shape is luck of the configuration.

### 4d. What changes the armor outcome: the smoothing radius of the curvature guess (measured, our side only)

`guidanceSmooth` is a public constructor argument of `FaceRosyField`; `field_diag` passes it (lib.h cannot, it uses the
default). Same mesh, same scale, curvature-aligned:

| smoothing (mean face areas) | radius, about | poles | closer than a quad | zero-length T-halves | field off the curvature dir | outcome |
|---|---|---:|---:|---:|---:|---|
| 0 (the raw guess) | 0 | 137 | 124 | | 11.7 deg | THROW in the motorcycle graph: "Orientation should be ccw order" |
| 4 (metriko's default) | 2 edges, 0.9 quad | 128 | 114 | 594 | 5.4 deg | THROW in the T-mesh collapse: "the merged line ends on different sides" |
| 12 | 3.5 edges, 1.5 quads | 123 | 109 | 558 | 4.6 deg | collapse passes, THROW in extraction: "degenerate uv triangle" |
| 36 | 6 edges, 2.6 quads | 115 | 95 | 492 | 4.2 deg | **whole, 4,576 quads, 15.5 s** |
| 100 | 10 edges, 4.4 quads | 111 | 87 | 466 | 4.0 deg | **whole, 4,577 quads, 12.7 s** |
| 300 | 17 edges, 7.6 quads | 113 | 83 | 478 | 4.2 deg | **whole, 4,706 quads, 14.0 s** |

Reading it: smoothing the guess at the quad scale instead of the triangle scale removes about one pole in seven, thins
the clusters (114 -> 87 within a quad), cuts the zero-length arcs by a fifth, aligns the field BETTER (5.4 -> 4.0
degrees, because the triangle-scale guess is partly meshing noise, exactly as metriko's own comment says), and the dense
armor comes through whole. The clusters do not vanish (83 to 95 remain within a quad): they are the bevels and rims
themselves, two or three quads wide, where a pair of opposite poles is the honest answer at this quad size; sizing
(Phase C) and feature curves (Phase B) are what resolve those, not smoothing. None of this touches the torus (zero poles
at every setting; its grid is already perfect).

### 4e. The tool: `src/field_diag.cpp` (ours, GPL, in the bench; metriko and PMP untouched)

Runs metriko's pipeline on a working mesh exactly as `lib.h` does but one named stage at a time with a line printed
after each, a signal handler that prints a backtrace, the field report above (`--calign`, `--guidance S`, `--stop
field|comb|param|quantization|collapse`, `--dump prefix.csv` writes per-face size of the guess and of the solved field
plus the pole list, `--out quads.obj`). `lldb` cannot attach in this harness (it sits at "run" forever), so this is the
way to see inside a base pass. Build: `cmake --build build-dbg --target field_diag` (the `build-dbg/` folder is
RelWithDebInfo, `-O2 -g`, configured against the main build's fetched libigl and Eigen; gitignored).

Outputs for the record: `work/engine_a2/field/*_diag.txt` (stage prints and reports), `*.csv` (per-face data),
`goblin_calign_g{0,12,36,100,300}.obj` (the results of the smoothing sweep, unsnapped).

### 4f. The proposal (not built; David's call, Phase B's first design note)

The two failures need two different rules, both ours, both outside the submodule, both needing our own copy of the
pipeline driver (`lib.h`'s `compute_quadrangulation_impl`, 90 lines, MPL-2.0; it would live in our tree as
`src/quadre_base.h` under its own licence header, with metriko's headers included unchanged). That copy is where S5 (our
field) and S6 (per-face size, feature isolines) plug in anyway, so it is not extra work, it is the first Phase B step.

1. **No poles at all (the torus): decide before the expensive part.** After the field solve (0.03 to 0.3 s), count the
   singular vertices; with zero, metriko's T-mesh path cannot run. Two options, in order of ambition: (a) today's
   behaviour made cheap: use the smoothest field for that pass and say so ("this shape's grid needs no poles; the layout
   stage needs at least one, so the smoothest field was used"), which saves the crashed pass and its 1 to 15 s; (b) the
   right answer, Phase D: a pole-free seamless map can be extracted directly (QEx on the integer-grid map, no T-mesh),
   which would give the torus the perfect pole-free grid the field already describes. (a) is a three-line pre-check in
   the pipeline copy; (b) is a stage.
2. **Poles too close (the armor): make the curvature guidance a quad-scale, confidence-weighted guide, which is S5.**
   Three parts, cheapest first: (a) smooth the curvature guess at the quad scale (`guidanceSmooth` tied to the quad
   edge in mean face areas, about 36 to 100 on our 12-triangles-per-quad working meshes, instead of metriko's fixed 4):
   one line in the pipeline copy, measured above to pass the dense armor and improve alignment; (b) weight the guidance
   per face by its confidence (the size of the smoothed guess against a threshold, flow.py's `(strength /
   threshold)^2`), so flat plates and weak spots lean on the smoothest field instead of on noise, which is the blend the
   task describes; metriko's normalisation is one scalar for the whole mesh, so this is a per-face weight on the
   right-hand side, five lines; (c) singularity sanitisation as the design's S5 says: pairs closer than one quad merged
   by local re-smoothing (metriko's author left a recipe in the smoothest branch, commented out: diffuse, renormalise,
   repeat with a coarse-to-fine time, "lets close singularity pairs annihilate"; measured by them, 126 -> 108 poles on
   nefertiti). (a) and (b) are the first Phase B commit; (c) its own commit, suite before and after, because it moves
   poles everywhere.
3. **Keep the fallback.** The child-process pass and the smoothest-field retry stay: the T-mesh collapse can still throw on
   a configuration we did not see, and the student always gets a result.

Why not patch metriko: both root causes are legitimate limits of its design (a T-mesh needs a seed; a collapser handles
the configurations its author saw), and both are reached only through the field, which the design hands to us at S5.
A patch to carry would be the two-line guard in `tutte_params.h` (an empty T-mesh is an error, not a crash) and it is
worth sending upstream as a report, not carrying.

### 4g. The same smoothing on the suite's four working meshes (evidence for 4f, unsnapped, through `field_diag`)

`bench/guidance_suite.sh`: the four suite working meshes (from the count sweep, 5,000 asked, curvature-aligned), the
field's guidance smoothed over 4 (metriko's fixed default), 36 and 100 mean face areas, one base pass each through
`field_diag`, then the ruler on the unsnapped result (`work/engine_a2/guidance/`). "off guess" is the field against
the smoothed guess it is asked to follow (the tool's number); "flow°" is the ruler's loops against the FORM's own
curvature at the quad scale on the reference; they are not the same thing, and they disagree below.

| shape | smoothing | poles | closer than a quad | zero-length arcs | off guess | quads | pass s | ruler flow° | ruler ang° | angBad% |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Chibi | 4 | 52 | 2 | 216 | 8.5 | 4,194 | 9.4 | 10.3 | 2.5 | 0.00 |
| | 36 | 50 | 10 | 216 | 7.2 | 4,355 | 10.6 | 11.0 | 2.7 | 0.00 |
| | 100 | 46 | 6 | 196 | 6.4 | 4,574 | 10.0 | 10.9 | 2.9 | 0.02 |
| bucket | 4 | 32 | 6 | 60 | 14.7 | 4,391 | 11.2 | 18.8 | 3.6 | 0.00 |
| | 36 | 22 | 2 | 28 | 13.9 | 4,564 | 10.3 | 18.7 | 3.3 | 0.00 |
| | 100 | 18 | 0 | 0 | 13.1 | 4,833 | 9.5 | 18.7 | 3.0 | 0.00 |
| Goblin Armor (150K ref) | 4 | 145 | 119 | 688 | 5.4 | 4,530 | 20.2 | 11.3 | 5.1 | 0.20 |
| | 36 | 137 | 108 | 664 | 4.1 | 4,517 | 18.4 | 12.5 | 4.9 | 0.18 |
| | 100 | 131 | 96 | 570 | 4.0 | 4,564 | 16.0 | 12.6 | 5.9 | 0.31 |
| bracket | 4 | 40 | 2 | 224 | 3.8 | 4,575 | 8.4 | 9.7 | 1.9 | 0.00 |
| | 36 | 40 | 4 | 236 | 3.0 | 4,621 | 9.8 | 10.2 | 2.1 | 0.00 |
| | 100 | 40 | 4 | 216 | 2.5 | 4,679 | 9.3 | 10.4 | 2.1 | 0.00 |

Reading it honestly: every run is whole at every radius (the suite never failed on this field; the dense armor copy
is the one that does). Poles go down everywhere the shape has noise to lose (bucket 32 -> 18 with its last close
pair gone, Chibi 52 -> 46, armor 145 -> 131) and stay put on the hard-edged bracket. The tool's own alignment number
improves at every step, but **the ruler says the loops drift about a degree further off the FORM** on the Chibi
(10.3 -> 11.0), the armor (11.3 -> 12.6) and the bracket (9.7 -> 10.4): a wider radius follows an easier, blurrier
target, and at the armor's rims and the bracket's edges the blur is real alignment lost. The bucket, where the
form has little direction, is the one shape that only gains (fewer poles, squarer corners). So a single wider radius
is a trade, not a free fix: it buys the dense armor's survival and fewer poles with a degree of loop alignment on the
features. That is the measured case for S5's confidence weighting (4f, point 2b) over a bigger blur: smooth hard
where the guess is weak or noisy, not at the rims. The first number for the Phase B note: radius about 36 (2.6
quads) where confidence is low, metriko's 4 (0.9 quads) where it is high, and the blend in between.


## 5. Against the task's "done looks like"

- The pre-scale factor measured on the engine suite with the ruler: 0.95, section 2a; the suite table before and
  after with counts and times on every suite shape: section 2b; one commit (section 7).
- The field failures reproduced on the torus and the armor copy with `--base-pass`, the stage and the condition
  located (sections 4b, 4c), the cause written up in plain language (section 3), the proposal with evidence
  (sections 4d, 4f, 4g). No one-line guard on our side makes both cases pass: the torus needs the zero-pole rule and
  the armor the quad-scale guidance, and both need our own copy of metriko's pipeline driver to reach the field, which
  is Phase B's first step; so nothing was built as engine behaviour, and the fallback to the smoothest field stays.
- Nothing installed in David's Blender; the shipped `CADRE_REMESHER/quadre/` untouched; `external/metriko` and
  `external/pmp` at the same commits as A1 (`git submodule status` clean); results under `ab_harness/work/engine_a2/`
  (outside git): `repro/` (the two failures and the smoothest controls), `field/` (stage prints, field reports,
  per-face CSVs, the smoothing sweep's results), `sweep/` (the count sweep and its working meshes), `suite_before/`,
  `suite_after/`, `guidance/` (section 4g).

## 6. What A2 says about the next steps (for David's decision, not taken)

1. **Phase B's first design note can now say what S5 must do** (4f): quad-scale, confidence-weighted curvature
   guidance; a zero-pole rule; pole-pair sanitisation; the pipeline driver copied into our tree to reach the field.
   The measured smoothing table (4d, 4g) is the starting point for the first number in that note.
2. **A metriko report, not a patch to carry:** an empty T-mesh (zero singularities) is a crash, not an error, at
   `tutte_params.h:241`; a two-line check would turn it into a message. Worth sending upstream once the engine has a
   GitHub home.
3. **The torus deserves a pole-free path one day** (Phase D): the field already describes the perfect grid.
4. The count at low asks and on coarse inputs (section 2b's last paragraph) is for Phase C, where arc lengths change
   anyway.

## 7. Repository state and time

`SOFTWARE/QUADRE_ENGINE/` (own git, no remote; the laptop pushes): bab7cc9 FIX 1 (the pre-scale in the CLI,
`bench/prescale_sweep.sh`, README), 5729a92 the FIX 2 diagnostics (`src/field_diag.cpp` + its CMake target,
`bench/guidance_suite.sh`). `git status` clean; `git submodule status` unchanged from A1 (metriko 7932da9, PMP
d5c43e1a). The main build is `build/` (Release, `-O2`); `build-dbg/` (RelWithDebInfo, gitignored) holds `field_diag`.
This notes file lives in `CADRE_REMESHER/` for the laptop to commit with the day's docs (the iMac's `SOFTWARE/.git` is
broken). Nothing installed in David's Blender; the scratch operator in `ab_harness/work/engine_op/` still carries the
A1 binary (rebuild it with `blender/make_scratch_op.sh` to pick up the pre-scale). Session 16:05 to about 16:45 on the iMac.
