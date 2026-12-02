# The Quadre engine, Phase A notes (A0: prove the base), 2026-11-06, iMac (Fable)

David's go (evening of 11-06): "Yeah, okay, let's go for it." Name: **the Quadre engine**. This note records what
Phase A0 of `QUADRE_ENGINE2_DESIGN_2026-11-06.md` (section 5) measured in the first build session, in the order
the design asked: build the base (metriko) from pip-installed tools, run it on our shapes at 5,000 quads, time it,
check the results are whole, put them on the ruler against Exoside and Quadre, and look.

Repository: `SOFTWARE/QUADRE_ENGINE/` (its own git, first commit 5bfef1c). Results, inputs and pictures live outside
git in `CADRE_REMESHER/ab_harness/work/engine_in/`, `work/engine_a0/` and `work/engine_a0/renders/`.

---

## 1. What was built

- Tools, no brew: cmake 4.4.4, ninja 1.13 and pybind11 3.1 installed from pip wheels into `~/quadre_engine_tools`
  with Blender 5.2's own Python (`tools/env.sh` puts them on the path). Apple clang 21 + the macOS SDK from the
  Command Line Tools. The pip `cmake` wrapper script does not run (its module is not on the path); the real binary
  is `cmake/data/bin/cmake`, which `env.sh` uses.
- `external/metriko` as a git submodule (MPL-2.0, commit 7932da9, 2026). libigl v2.6.4 and Eigen are fetched by
  CMake at configure time (metriko's own FetchContent). Eigen's solvers only: no SuiteSparse, no OpenMP on these
  Macs (Apple clang ships no libomp; brew is not installed).
- `src/quadre_engine_cli.cpp` -> `build/quadre_engine`: OBJ in, OBJ out, `--count N` (quad edge = sqrt(area / N),
  turned into metriko's scale = edge / bounding-box diagonal) or `--scale S`, `--calign` (metriko's
  curvature-aligned field instead of its smoothest field), `--no-refine`, `--json report.json`. It checks the input
  (all triangles, boundary and non-manifold edge counts, components) and the output (quads, boundary, non-manifold,
  degenerate faces, Euler number, metriko's patch count) and reports the time. Build time 21 s; arm64 only for now.
- `bench/prep_inputs.py` (collapse-decimated copies of the harness references), `bench/prep_variants.py`
  (smoothed and voxel variants), `bench/run_a0.sh` (the engine over a list of inputs, both fields, under
  `tl.sh`'s time limit). Lesson learned the hard way: never name a zsh variable `path` (it is tied to `PATH`).
- `src/isotropic_remesh.cpp` on `external/pmp` (the PMP library, MIT, submodule, commit d5c43e1a): PMP's uniform
  isotropic remeshing as a bench tool, written because of finding 3 below; its result is section 6. `bench/tri_quality.py`
  measures triangle quality (section 3's table).

Smoke test on metriko's own model: fertility.obj (27,954 triangles) at scale 0.01 gives **7,885 quads, exactly
metriko's published number**, closed, genus 4 (Euler -6), in 4.1 s against their 2.1 s on an M5 with SuiteSparse and
OpenMP. So the build is right and this iMac, with Eigen alone, runs the base about twice as slow as their table.

## 2. The runs (5,000 quads asked unless noted; M3 iMac; "closed" = no boundary or non-manifold edges, Euler right)

| input (triangles) | field | result | time |
|---|---|---|---|
| Chibi, collapse-decimated 50K | smoothest | FAIL: "the region does not unfold into one plane" (closure 0.030) | 11.2 s |
| Chibi, collapse 50K | curvature | FAIL, same (0.031) | 9.5 s |
| Chibi, collapse 50K, 2,000 / 10,000 asked | smoothest | FAIL, same (0.019 / 0.043) | 10.4 / 10.5 s |
| Chibi, collapse 50K, refine off | smoothest | FAIL, same (0.030) | 11.0 s |
| Chibi, collapse 50K then 10 smoothing passes | smoothest | FAIL, same (0.014) | 5.0 s |
| Chibi, the 150K reference itself (collapse) | smoothest | FAIL: "edge: 3 ports at the q-vert" (extraction) | 76.9 s |
| **Chibi, voxel remesh 2.6 cm (69K)** | smoothest | **4,278 quads, closed** | **8.1 s** |
| **Chibi, voxel 69K** | curvature | **4,004 quads, closed** | **16.3 s** |
| Chibi, voxel 69K, 2,000 / 10,000 asked | smoothest | 1,715 / 9,145 quads, closed | 9.5 / 7.9 s |
| **Chibi, voxel 1.5 cm (208K)** | curvature | **4,584 quads, closed** | **61.6 s** |
| **bucket, collapse 50K** | smoothest | **4,618 quads, closed** | **4.8 s** |
| **bucket, collapse 50K** | curvature | **4,470 quads, closed** | **4.8 s** |
| armor, collapse 50K | smoothest | FAIL: "Orientation should be ccw order" (motorcycle graph) | 23.9 s |
| armor, collapse 50K | curvature | FAIL, same | 39.1 s |
| armor, collapse 50K then 10 smoothing passes | smoothest | FAIL: "no loop through thalf" (quantization) | 2.6 s |
| armor, the 150K reference itself | smoothest | CRASH (bus error, exit 138, no message) | |
| armor, voxel 4 mm then collapse to 70K (voxels made it genus 25) | smoothest | FAIL: "collapse thalf error" | 86.0 s |
| armor, voxel 4 mm then collapse to 120K (genus 25) | smoothest | FAIL: unfold (closure 0.239) | 72.2 s |
| Suzanne | | not run: 336 boundary edges (the eye sockets); metriko takes closed meshes only | |

Where the failures are thrown, in metriko: the unfold check is `tmesh/emesh_collapse_path.h:61` (collapsing a
zero-length T-mesh arc needs the faces around the region's boundary to unfold flat within 1e-6; ours miss by 0.01
to 0.24, i.e. the strip of faces around the region carries real curvature); the ccw check is
`tmesh/motorcycle.h:132` (a corner of the integer-grid map is folded at a singularity despite the injectivity
barrier); the ports check is `qex/gen_q_port.h:45` (extraction); the loop failure is
`quantization/quantization_basisloop.h:80`. Four different stages, one common cause (section 3).

## 3. Finding: the base needs isotropic triangles, and every failure is on skinny ones

Triangle quality of every input, measured (`minAng` = a triangle's smallest corner; `defect` = how far a vertex's
corner angles miss 360 degrees, a measure of how lumpy the surface is at the triangle scale):

| input | tris | corners < 5 deg | < 10 deg | < 20 deg | median min corner | edge ratio p95 | max defect | defect > 5 deg | engine |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| Chibi collapse 50K | 50,000 | 1.14 % | 6.3 % | 20.0 % | 33.7 | 4.48 | 311 | 1.32 % | FAIL |
| Chibi collapse 50K + smooth 10 | 50,000 | 0.13 % | 3.5 % | 16.5 % | 37.5 | 3.72 | 189 | 0.97 % | FAIL |
| Chibi reference 150K (collapse) | 150,000 | 0.57 % | 4.7 % | 20.7 % | 32.9 | 4.17 | 240 | 0.48 % | FAIL |
| **Chibi voxel 69K** | 69,124 | 0.03 % | 0.1 % | 0.2 % | 42.1 | 2.02 | 34 | 0.81 % | **OK** |
| **bucket collapse 50K** | 50,000 | 0.09 % | 0.4 % | 5.2 % | 38.7 | 2.66 | 21 | 0.48 % | **OK** |
| armor collapse 50K | 50,000 | 3.90 % | 16.5 % | 45.1 % | 21.9 | 5.62 | 315 | 15.4 % | FAIL |
| armor reference 150K | 150,000 | 0.92 % | 6.2 % | 32.3 % | 25.7 | 4.49 | 392 | 7.3 % | CRASH |
| **fertility (metriko's)** | 27,954 | 0 % | 0 % | 0 % | 54.9 | 1.32 | 33 | 1.98 % | **OK** |

The line is clean: every input with more than about 3 % of corners under 10 degrees (and vertices with angle
defects over 180 degrees) fails somewhere in the pipeline; every input with well-shaped triangles passes, at every
count and with both fields. Smoothing the lumps away helps a little (closure 0.030 -> 0.014) but skinny triangles
stay skinny. Blender's collapse decimation (what Quadre's open-shape path and the harness references use) makes
skinny triangles; a voxel remesh makes good ones but destroys thin shells (the 4 mm voxel turned the genus-3 armor
into genus 25 and still left the collapse step to shred the triangles).

**What this means for the design.** Stage S1 (the working mesh) cannot be "feature-preserving quadric collapse"
alone as section 2.2 says. It has to deliver an isotropic triangulation (target: no corners under 10 degrees,
edge ratios under about 3), with the topology of the input kept (no voxels on thin shells), and crests kept where
the sizing field says they matter. The standard tool is isotropic surface remeshing (split long edges, collapse
short ones, flip for valence, tangential smoothing, project back to the input; Botsch and Kobbelt 2004); the PMP
library (MIT) ships it with feature-edge preservation, and `src/isotropic_remesh.cpp` wraps it for the bench.
A hardening pass inside metriko's collapse (tolerating holonomy in the unfold) is a second, later line of work; the
clean input is the first, because it also makes the field and the map better.

## 4. Speed

5 to 16 s at 50K to 69K triangles; 62 s at 208K (the Chibi voxel copy, curvature field, about the working-mesh size
the design plans for). The design's budgets were 90 s on the Chibi and 60 s on the armor; the base is inside the
first, and SuiteSparse plus OpenMP would roughly halve it (metriko's own table). The failed runs spent 10 to 86 s
before throwing, so the time limit in `child.py` stays essential.

## 5. Quality of the raw base, before any of our stages (the ruler, then the eye)

The ruler (`summ.sh`, reference = the 150K surface; `flow°` loops off the form, `ang°` corner error, `fidS‰` sculpt
detail lost):

Chibi, 5,000 asked, X symmetry for Exoside and Quadre only (the base has no symmetry yet):

| result | faces | poles | flow° | ang° | angBad% | fidV‰ | fidS‰ | fidMax‰ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Quadre engine base, smoothest field (voxel 69K in) | 4,278 | 42 | 22.0 | 3.7 | 0.05 | 0.14 | 0.90 | 19.3 |
| Quadre engine base, curvature field (voxel 69K in) | 4,004 | 46 | 10.8 | 2.8 | 0.05 | 0.12 | 1.16 | 20.2 |
| Exoside 1.4 | 5,956 | 79 | 7.0 | 7.2 | 0.40 | 0.01 | 0.27 | 3.7 |
| Quadre 0.4.7 | 5,074 | 64 | 9.4 | 5.2 | 0.08 | 0.01 | 0.57 | 14.0 |

bucket, 5,000 asked, no symmetry:

| result | faces | poles | flow° | ang° | angBad% | fidV‰ | fidS‰ | fidMax‰ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Quadre engine base, smoothest field | 4,618 | 12 | 22.3 | 3.1 | 0.00 | 0.01 | 0.34 | 4.3 |
| Quadre engine base, curvature field | 4,470 | 32 | 17.7 | 3.1 | 0.00 | 0.01 | 0.36 | 4.5 |
| Exoside 1.4 | 4,657 | 68 | 12.2 | 9.6 | 0.14 | 0.01 | 0.31 | 2.4 |
| Quadre 0.4.7 | 4,909 | 91 | 10.2 | 6.8 | 0.10 | 0.01 | 0.33 | 3.9 |

Reading the numbers: the base's quads are the squarest of any tool on the bench (corners 3 degrees off against
Exoside's 7 to 10, no bad corners at all) with far fewer poles (12 to 46 against 64 to 91), and its loops are the
furthest off the form (the smoothest field ignores curvature by construction; the curvature-aligned field closes
most of that gap on the Chibi, 10.8 against Exoside's 7.0, less on the bucket). Detail lost on the Chibi (0.9 to
1.2 against 0.27) is the voxel copy's doing plus no snapping yet: the base's vertices sit on the 69K voxel copy,
not on the sculpt (fidV 0.12 against 0.01); S8's snap removes that. The count lands 8 to 20 % under the ask
(quantization rounds arcs down); S9's correction loop is for this.

The eye, by the protocol (one mesh per image at 1,400 px, described before judged; pictures in
`work/engine_a0/renders/`, `bucket_*_front.png`, `chibi_*_front.png` and `_head.png`):

- **Bucket (the lumpy student sculpt), engine curvature field:** one clean grid draped over the whole body, loops
  running diagonally across the main mass, quads all one size. The central nub is crossed straight through with
  a 3-pole and a 5-pole at its base; the valleys between lobes are crossed at an angle; the lobe tips each get one
  3-pole. The smoothest field is the same picture with the grid even more parallel and only 12 poles.
  **Exoside:** concentric loops ring the nub (four poles in a ring at its base), loops run along the lobe valleys,
  loops wrap each lobe and converge on its tip, quads shrink at the nub and the tips. **Quadre 0.4.7:** rings the
  nub too, follows the lobes moderately, more poles (91) with 5-3 pairs in the open and a few wavy loops.
- **Chibi, engine curvature field:** a very regular vertical-horizontal grid on the face and body, loops around the
  arms and legs, 5-poles at the armpits, 3-poles at the fingertips, a 3-5 pair at the crotch. The eye sockets are
  NOT ringed: the grid runs straight into and across each recess, bending at the rim, with one 3-5 pair at the
  bottom corner of each. The jaw line is crossed. **Exoside:** each socket ringed by concentric loops with a pole at
  each of its four corners, quads smaller on the face and around the eyes than on the top of the head, the neck
  ringed; one flaw, a pole cluster (a 6-pole with 3-poles) at the chin centre. **Quadre 0.4.7:** one loop rings each
  socket (poles at the top corners), uniform size, messy pole clusters in both armpits.

Verdict from the pictures, which agrees with the ruler: the base's integer-grid map and extraction produce the
cleanest, most regular quads and the fewest poles on the bench; what is missing is everything the design assigns
to S3, S4 and S5 (features ringed by loops, the field turned to the form where the form has a direction, quads
that shrink at rims). Nothing the base does would have to be undone.

## 6. The isotropic-remesh test (PMP) on the armor and the Chibi: the armor passes

`isotropic_remesh` (PMP's `uniform_remeshing`, 10 passes, projected back onto the input; target edge from the
asked triangle count) on the 150K references, then the engine at 5,000:

| input | PMP time | triangles out | corners < 10 deg | max defect | engine, field | result | time |
|---|---:|---:|---:|---:|---|---|---:|
| **armor, isotropic 70K asked** | 1.7 s | 82,004 | 0.0 % | 71 | smoothest | **4,454 quads, closed, genus 3 kept** | **16.3 s** |
| **armor, isotropic 70K** | | | | | curvature | **4,517 quads, closed** | **18.3 s** |
| armor, isotropic 70K with 45-degree feature edges kept (6,557 edges) | 1.9 s | 90,608 | 1.7 % | 342 | smoothest | FAIL: "Orientation should be ccw order" | 154 s |
| armor, isotropic 120K asked | HUNG (killed after 15 min of CPU) | | | | | not run | |
| **Chibi, isotropic 70K** | 1.4 s | 85,244 | | | curvature | **4,408 quads, closed** | **15.1 s** |

So the hard-surface thin shell passes once its triangles are well shaped, with its topology intact (Euler -4, the
same genus 3 as the sculpt), and the rule from section 3 sharpens: the feature-pinned remesh keeps 1.7 % skinny
corners near the pinned edges and fails, the plain one keeps 0.0 % and passes; the bucket passed at 0.4 %. Features
therefore enter through the field and the map (S4, S5), not through the triangulation. PMP's remesher is not
bulletproof either: at 5.8 mm edges on the armor it never finished (a loop inside one of its passes), so S1 needs
its own time cap and a fallback edge length, and `child.py`'s limit stays around the whole engine.

The armor on the ruler (reference = the 150K surface; Exoside and 0.4.11 rows from today's thin-shell work):

| result | faces | poles | flow° | ang° | angBad% | warp° | fidV‰ | fidS‰ | fidMax‰ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Quadre engine base, smoothest field (isotropic 82K in) | 4,454 | 66 | 14.6 | 6.0 | 0.39 | 8.8 | 0.11 | 2.85 | 26.0 |
| **Quadre engine base, curvature field (isotropic 82K in)** | 4,517 | 116 | **11.0** | **4.6** | **0.08** | 5.6 | 0.10 | 2.80 | 28.6 |
| Exoside 1.4 (16,838 faces, adaptive) | 16,838 | 209 | 7.6 | 6.3 | 0.40 | 3.9 | 0.07 | 0.54 | 8.5 |
| Quadre 0.4.11, X symmetry | 7,970 | 424 | 13.9 | 11.3 | 2.29 | 10.9 | 0.11 | 2.30 | 29.3 |

Before any of our stages, the base with the curvature field already beats the shipped engine on this piece on
loops (11.0 against 13.9), corners (4.6 against 11.3), bad corners (0.08 against 2.29 %) and poles (116 against
424), at about half the face count; detail lost is the same as 0.4.11's (the isotropic input at 7.6 mm edges rounds
the rims and nothing snaps back yet). Exoside stays well ahead on loops and detail, with three times the quads.

The Chibi isotropic copy against the voxel copy (both curvature field, 5,000): loops 10.3 against 10.8, corners 2.3
against 2.8, vertices off the sculpt 0.03 against 0.12 per mille, detail lost 0.77 against 1.16: PMP's projection
onto the input keeps the surface where the voxel copy had already moved it, so the isotropic remesh is the better
S1 on fidelity too.

The eye, armor, front view (pictures `goblin_engine_iso70k_front.png`, `goblin_exoside_front.png`,
`goblin_quadre0411_front.png` in `work/engine_a0/renders/`, smoothest-field result rendered): the base lays a
coarse grid of one quad size over the plate; the loops bend down into the dish and continue across its floor (no
ring at the lip), cross the plate's rounded-square rim and the shoulder discs (one 3-pole on each disc, no ring),
run the narrow wall between plate and frame as a single column of stretched quads, and give the hem a clean band;
66 poles, no knots, no seam. Exoside rings the dish with three or four loops and four poles inside, runs two or
three loops parallel to the plate rim all round with one pole per corner, rings each disc, makes the walls rows of
thin quads, and shrinks quads at every rim. 0.4.11 rings the dish lip once, knots the plate's lower corners and
both walls with 5-pole columns, and shows the mirror seam down the centre. Verdict: on hard surface the raw base is
cleaner than 0.4.11 and far coarser than Exoside at the features; what is missing is sizing (Exoside spends 16.8K
quads, small at the rims), feature curves and alignment, i.e. S3, S4, S5, as the design says.

## 7. Gate A, as it stands (David decides)

- Builds on the iMac from pip tools, yes. Runs without crash and whole on clean inputs, yes: bucket, Chibi (voxel
  and isotropic copies, every count, both fields, 208K triangles in 62 s) and **the armor on its isotropic copy
  (both fields, 16 to 18 s, genus kept)**. On skinny inputs it throws, and once crashed (armor 150K).
- Decision point from the design: "if metriko's base is slower than 90 s on the Chibi copy or fails injectivity on
  sculpts, the alternative base is Directional". It is inside 90 s, and its failures are input-quality failures,
  not sculpt failures: the same sculpt passes when triangulated well. Recommendation: **keep metriko as the base,
  make S1 an isotropic, topology-preserving remesh (PMP's, MIT), and go to A1.** Directional is not needed.
- A1 as designed, with two changes from today: S1 = the PMP remesh (with a time cap and a fallback edge length,
  because PMP hung once), features kept out of S1; S8 = Quadre's finishing pass and snap to the sculpt. Wrap the
  CLI behind `child.py` from a scratch copy of the operator, run the six-case suite and the eleven shapes, blind
  sheet for David. Then B (features) and C (sizing), which the armor pictures show are the whole visible gap.
- Open for David: (1) Gate A itself; (2) PMP as a dependency (MIT; it bundles Eigen 5.0.1 while libigl fetches
  Eigen 3.4, two copies in the build today, one to be chosen when S1 moves into the engine binary); (3) nothing
  installed in his Blender, 0.4.11 unchanged.
- Not done today: universal binary, Windows CI, SuiteSparse, any change inside metriko or PMP.
