# Quadre Engine 2 — an open-source quad remesher of Exoside's class (design, v0.1, 2026-11-06, iMac)

**Decision (David, 2026-11-06, after the afternoon's measurements):** "lets build the new engine, start the design
doc. I want max effort on this. our task is to build a opensource engine of equal quality to exosides." And:
"ill keep using the current quadre for now." So: Quadre 0.4.11 and its QuadWild engine stay in service and
stay the fallback; Engine 2 is a separate track that replaces QuadWild only when it beats it on the bench and in
his blind picks. Name: "Engine 2" is a placeholder; David names it.

Companion reading, in this order: `QUADRE_THIN_SHELL_DESIGN_2026-11-06.md` sections 7 and 8 (what was measured
today and what Exoside is), `QUADRE_EXOSIDE_PARITY_PLAN_2026-10-02.md` (the five-phase plan this document
executes as Phase 3/4), `QUADRE_PHASE0_BENCHMARK_2026-10-02.md` (the eleven shapes), `QUADRE_FLOW_QUALITY_DESIGN_
2026-10-02.md` (the flow map and finishing pass we keep), `QUADRE_NEW_IDEAS_RESEARCH_2026-10-03.md` section 8
(Exoside's sizing rule, measured). House rules apply: no code before this design is agreed; one change at a
time; the suite and the eleven shapes before and after every change; nothing is "better" until David's eye says so.

---

## 0. Goal and the bar

**Revised goal (David, 2026-11-06 afternoon, after Phase A0's results; his words, "Exocyte" is the transcription of
Exoside):** "Let's go with gate A, your recommendation." Then: "let's actually change our new goal... can we beat
Exocyte? Can you beat Exocyte? Not me, but I can help you. But can you beat Exocyte? Let's find out. Let's change the
goal. Not comparable to Exocyte or even with Exocyte. Better. So what decides that metric? Uniformity. The ability to
take any manifold shape. And that is, I guess, really the thing there. Manifold. So one solid shape and give it the
best load topology possible based on, you know, curvature, the needs of being able to have a low poly object describe
high poly visuals, the current standards of what artists need as assets. That's what we want to be looking towards...
it does seem that if we build our own engine, we could potentially beat Exocyte's results. So also the other thing too
is we need to get more data. There must be repositories of objects that are getting tested for remeshing for
scientific and educational purposes. There probably is a large inventory of objects that we could work with beyond
what we've given as our test cases. I know we've spent time making sure that those objects are uniquely qualified to
test the limits, and I want us to keep them, but I also want us to see, like, is it a numbers game? Is it about, like,
what is it that made Exocyte so good, right? It's the testing, it's the reshaping... on this type of object, we can
see how it's working... there's so many variables that my guess is that it's a numbers game."

So the bar below moves from "match Exoside" to **"better than Exoside"**, and the bench grows from twelve shapes to a
corpus (`QUADRE_ENGINE_CORPUS_RESEARCH_2026-11-06.md`). What "better" means in numbers is proposed at the end of this
section and is David's to confirm. "Uniformity", confirmed by David the same afternoon: "you read uniformity correctly. I mean, you know, we just want consistent quad a hard thing to teach. That's like flow and quad scale relatively. So of course, like, you know, if we need density in a specific area, that's a different question, but we want the shape of the quads to be consistent." So: uniformity = the SHAPE of the quads is
consistent (square, and their size changes smoothly relative to their neighbours); density (more quads where the
form needs them, S3) is a separate question and stays adaptive.


**Goal.** A free, open-source, offline quad remesher that students run from the same one-button Quadre panel, on the
Mac lab machines and on their own laptops, and that gives results David's eye cannot tell from Exoside's.

**The bar, measurable (all on the eleven benchmark shapes plus the Goblin Armor, 5,000 quads asked, X symmetry
where the bench says so):**

| what | Exoside today | Quadre 0.4.11 today | Engine 2 must |
|---|---|---|---|
| loops off the form (deg, mean of the nine shapes all tools finish) | 10.4 | 12.1 | <= 10.4 |
| corner error (deg) | 7.9 | 7.0 | <= 7.9 |
| badly bent corners (%) | 0.43 | 0.27 | <= 0.43 |
| sculpt detail lost (per mille) | 0.39 | 0.79 | <= 0.45 |
| the armor: loops / corners / detail lost | 7.6 / 6.3 / 0.54 | 13.9 / 11.3 / 2.30 | within 1.0 deg / 1.0 deg / 0.1 of Exoside |
| whole results (no holes, no non-manifold edges) | yes | yes since 0.4.11 | always, or a plain-English failure |
| time, 1.35M-quad armor at 5,000, M3 iMac | 22 s | 22 to 41 s | <= 60 s; 2.9M-triangle Chibi <= 90 s |
| David's blind picks, whole shapes, shuffled | 9 of 10 against 0.4.7 | | at least 5 of 10 against Exoside |
| platforms | mac, win, linux | mac arm64 + x64, win (unobserved) | mac arm64 + x64 universal, Windows x64; Linux if it comes free |
| licence, dependencies | commercial | GPL-3.0, QuadWild (GPL) | GPL-3.0-or-later; every dependency MPL / BSD / MIT / GPL-compatible; zero paid |

The ruler is `ab_harness/metrics.py`, the bench is `bench_run.sh`, the eye is `render.py` + `montage.py` blind
sheets, inspected by the protocol in `feedback_image_inspection_protocol` (one mesh per image, full resolution,
matched close-ups, describe the flow before judging).

**"Better than Exoside", proposed in numbers (for David to confirm):** on every bench shape and on the corpus, (1)
loops off the form, corner error, bad corners and detail lost each no worse than Exoside's, (2) fewer poles than
Exoside at the same count, (3) whole results on at least as many corpus shapes as Exoside (it failed 1 of 11 in
October), (4) David's blind picks at least 6 of 10 against Exoside (was 5), (5) time within 1.5x Exoside's on the
armor. Gate F uses these.

**Non-goals for the first version:** user-drawn guide curves (Exoside 1.0 did not have them either; they come as a
later phase), density painting with vertex colours, hex or tri output, UV transfer. Material borders, Blender's
marked sharp edges, seams and face-set borders ARE in (they are already read by Quadre's operator).

---

## 1. What binds the design (facts measured, not opinions)

1. **Adaptive sizing is most of the gap.** With adaptive size off, Exoside's loops score 8.2 and detail lost 0.54 on
   the Chibi; with it on, 6.8 and 0.27; Quadre 11.1 / 0.59. So sizing is the whole detail gap and a third of the
   flow gap (10-02). Exoside's measured rule: quad length along a direction depends only on the bend along that
   direction, length = min(1, sqrt(10 / bend)) in even-quad units (bend in degrees per even-quad edge), ramp
   between neighbouring strips p90 1.27, p99 1.80; flat areas never grow, quads are added instead (10-04).
2. **Loops must ring the features first; size cannot be fixed after the layout** (loop cuts failed, 10-04; sliding
   lines to the size rule zigzags them).
3. **Features must reach the layout as clean closed curves, and patch engines cannot take them.** Every way of
   handing QuadWild feature lines on the armor (13, 30, 8 lines; chains; region loops; rebuild on or off) scored
   worse, because a strip between two rings 1.5 cm apart at an 18 mm quad is a patch it floods or skips, and
   every loose end becomes a knot (today, section 7 of the thin-shell doc). Exoside's rims come out as rings.
4. **Alignment inside patches is the other two thirds of the flow gap:** QuadWild fills a patch with a transfinite
   grid; count-matched (17,130 faces) its loops are still 12.0 deg off against 7.6.
5. **Noise at the quad scale must be handled on purpose.** Probing the dense sculpt's normals reads stroke noise
   (median 39 deg per quad edge on flat plates); reading the decimated copy's normals over a 0.35-quad radius is
   right (a sphere reads 3.1 against 2.9 expected). Exoside has a `DenoiseStrength`.
6. **The rim corridor is the look David picks.** Exoside's close-up: two or three loops parallel to every rim, the
   dish ringed with four 3-poles inside, one pole per plate corner, quads a third the size at rims, 209 poles on
   the armor against our 424 to 1,127.
7. **Symmetry belongs inside the engine.** Our cut-and-mirror route adds a border feature and a seam where loops
   meet at a V, and halves the volume the engine reasons about.
8. **Count semantics are Exoside's (its manual, 1.0, pages 6 to 7):** the count is approximated, never exact;
   Adaptive Size 0 = equal quads everywhere; Adaptive Quad Count OFF = respect the count (smaller quads on curves,
   bigger on flats); ON = the count sets the flat-area quad size and curves get more, smaller quads on top (its
   example: 100 asked gives 99 / 80 / 616). David's own run used ON (16,838 for 5,000).
9. **Full-resolution input, 22 seconds.** Exoside reads the 1.35M-quad sculpt as is. We may still simplify for
   speed, but features and sizing must be read at full fidelity, and the result must be snapped to the sculpt.
10. **Exoside's own order of operations (from its engine's names):** denoise, curvature analysis, feature curves
    (hard edges by angle plus every user guide source), cut by curves, smooth vector field, UV embedding of the
    whole surface with curvature-driven density, quads off the grid, crease post-processing. One in-house engine,
    no third-party libraries linked.

---

## 2. The architecture: field, global parametrization, extraction (the integer-grid-map family)

The engine is of the family Exoside belongs to: a cross field aligned to features and curvature, a **seamless
global parametrization** of the whole surface into an integer grid map (IGM) whose unit is the local quad size,
and extraction of the quads as the grid's isolines. Patches never exist; alignment and sizing hold everywhere.
The reference papers are Mixed-Integer Quadrangulation (Bommes, Zimmer, Kobbelt 2009), Integer-Grid Maps for
Reliable Quad Meshing (Bommes et al. 2013), Quantized Global Parametrization (Campen, Bommes, Kobbelt 2015) and
QEx (Ebke et al. 2013); the robustness story is "Quantized Global Parametrization" plus a locally injective
map, which is what the metriko library implements end to end (section 3).

### 2.1 Data in, data out
- In: the selected object's evaluated mesh (polygons triangulated), its marked sharp edges, seams, material and
  face-set borders; the panel's Quad Count, Adaptive Size (0 to 100, default 50), Adapt Quad Count (default ON
  to match Exoside's Blender default), Detect Hard Edges (on), symmetry X/Y/Z.
- Out: an all-quad mesh (closed if the input was closed), shaded smooth, material ids carried over by nearest
  face, marked sharp edges on feature loops, the count report ("N faces, you asked for M"), and a plain-English
  failure message when a stage cannot finish (never a hang: every stage has a time budget).

### 2.2 Stages

**S1. Prepare + working mesh.** Weld doubles at 1e-5 of the diagonal, drop wire edges and stray points, split
non-manifold edges, triangulate. Build the **working mesh M1** by feature-preserving quadric edge collapse of the
input M0 (the sculpt stays as the reference): target 150K to 400K triangles chosen from the count and the
adaptivity (a 5,000-quad job needs about 8 triangles per quad at the SMALLEST quad size the sizing field will
ask for; the budget is computed after S3's first pass, so S1 may run twice: coarse pass, then the final pass with
a per-face size budget). Collapse error bounded by a normal-deviation cap so rims keep their crest. Keep a BVH
of M0 for snapping and measuring. (Quadre's wall-aware voxel pass from 0.4.8 is NOT used here: voxels lose
crests; collapse keeps them.)

**S2. Denoise, analysis only.** Bilateral normal filtering of M1's face normals (Zheng et al. 2011; guided variant
Zhang et al. 2015), radius 0.35 of the even-quad edge, 3 to 5 passes. Produces the smooth normal field Ñ used by
S3 and S4. M1's geometry is not moved (the result snaps to M0, so geometry fidelity is M0's).

**S3. Curvature and the sizing field h.** Principal curvatures and directions per face at the quad scale, from Ñ
differenced over half a quad edge (the measure validated today, sphere 3.1 vs 2.9) plus a quadric fit over the
0.35-quad radius for the directions. Sizing: let b be the bend in degrees per even-quad edge along each
principal direction; Exoside's rule l(b) = min(1, sqrt(10 / b)); with adaptivity a in [0, 1]:
l = (1 - a) + a * l(b). The field is made gradation-limited (neighbour ratio capped at 1.3 by a fast-marching
relaxation; Exoside's measured p90 1.27) and smoothed over one quad. Normalisation: Adapt Quad Count OFF scales
h so that the integral of 1 / h^2 over M0 equals the asked count; ON sets h = sqrt(area / count) on the flattest
areas (l = 1) and lets curves add quads. Anisotropy (the rule is per direction) is carried as two lengths per
face, (h_u, h_v) along the principal directions; version 1 may use the smaller of the two isotropically and keep
anisotropy as a Phase C option.

**S4. Features.** Three sources, combined like Exoside's guides: (a) the user's marks (sharp, seams, material
borders, face-set borders) read on M0 and mapped to M1 edge paths; (b) auto hard edges: dihedral angle on Ñ
between neighbouring faces of M1 above a threshold (Exoside's manual, page 12: edges you expect detected "have an
angle greater than 30°", and the detection "can sometimes fail with extreme noise" or many degenerate triangles,
which is why S1 and S2 exist; ours starts at 30 and is tested on the bench) kept only in chains of at least 4 quad
edges; (c) soft creases: crest lines of the
curvature field at the quad scale (the finder's good parts from October: strength above a threshold, ratio to the
other curvature, a peak test so a tube is not a fold, minimum length, the "gentle" threshold David chose), but
only when the chain closes into a ring or ends on another feature or a border; loose ends are dropped, because a
loose end is a pole. Curves are then embedded: each curve becomes an edge path of M1 by splitting the triangles
it crosses (so the curve IS a set of mesh edges), smoothed along itself onto M0. Corners: a turn of more than 35
deg on a curve, or a meeting of curves. Everything closer than one quad to a mirror plane is carried onto it.

**S5. Cross field.** Face-based 4-RoSy on M1 by the connection Laplacian (metriko's field, section 3), extended
with: hard alignment on every feature edge's two faces (the edge direction, raised to the fourth power), soft
alignment to the principal direction weighted by how clearly the shape has a direction (our flow.py confidence,
(strength / threshold)^2, with the "stricter" and "smoother" variants kept as the layout candidates the operator
already knows how to score), boundary alignment on open borders, mirror-plane alignment. Singularity
sanitisation: pairs closer than one quad are merged by local re-smoothing; a budget warning when the count exceeds
Exoside's typical (about one pole per 25 quads on the bench). The field is combed along a seam tree from the
singularities (metriko).

**S6. Seamless integer-grid parametrization.** metriko's RosyParameterization (MIQ-style energy with the combed
field as the target Jacobian, integer transition functions across the seam, iterative rounding with a local
injectivity barrier), extended with three constraint types: (1) **per-face target size:** the target Jacobian of
face f is R_f / h_f (anisotropic: diag(1/h_u, 1/h_v) in the principal frame), which is the standard way a sizing
field enters MIQ; (2) **feature edges as integer isolines:** along a feature curve the coordinate across it is
constant and integer (libigl's MIQ "hard features" semantics), corners are integer in both coordinates; (3)
**borders and mirror planes as isolines** (open meshes and symmetry; metriko lists boundaries as "planned", so this
is ours to build on its structures).

**S7. Quantization, embedding, extraction.** metriko as is: motorcycle graph of the map, T-mesh, Quantized Global
Parametrization with integer arc lengths and "no degenerate patch", collapses of thin T-quads, Tutte embedding and
SLIM relaxation per patch, QEx-style extraction, conformal relaxation. Our change: the arc lengths are measured in
the h-metric (an arc's length is the integral of 1/h along it), so quantization respects the sizing field; and
feature curves are T-mesh arcs with their integer coordinates pinned.

**S8. Finish.** Quadre's finishing pass as it is in 0.4.11 (`relax.py`): square up, turn toward the guide, snap
every vertex to M0, slide vertices on feature lines along their line, hold corners, close tiny holes, report. Then
the mirror step for symmetry runs *inside* S8 on the engine's own half with the plane isoline, so the seam crosses
square. Materials and sharp marks transferred from M0 by nearest face / nearest feature.

**S9. Count correction.** The count is approximate (Exoside's too). After S7, if the result is further than 5 %
from the ask with Adapt Quad Count OFF, h is rescaled by sqrt(got / asked) and S6 + S7 run again (seconds); with
ON the flat-area size is corrected the same way. Two tries, then report what was made.

**S10. Validation and fallback.** Closed in, closed out (Euler characteristic and no boundary loops); all quads; no
non-manifold edges; no folded quad (signed area against M0's normal). Any failure of a stage, or the time budget,
falls back to the QuadWild engine (today's 0.4.11 path) with a message saying so, so the student always gets a
result.

### 2.3 Where each stage runs
S1 to S7 in the C++ engine as one child process per job (the operator's `child.py` already runs engine steps as
separate programs with a time limit, Esc, crash safety); S8 to S10 in Python inside Blender as today. Candidate
layouts: the operator already builds four layouts and keeps the best; Engine 2 keeps that (three field variants
plus curvature-free), scored by `score.py`, so the layout lottery works for us.

---

## 3. Building blocks, read today (2026-11-06)

| piece | what it gives | licence | state | role |
|---|---|---|---|---|
| **metriko** (komietty, header-only C++) | the whole reliable IGM pipeline: 4-RoSy field by connection Laplacian (Viertel & Osting style), seam cut and combing, MIQ-style parametrization with iterative rounding and a local injectivity barrier, motorcycle-graph T-mesh, QGP quantization "no degenerate patch", Tutte + SLIM embedding, QEx-style extraction, relaxation; one call `compute_quadrangulation(V, F, scale)`; 0.8 to 38 s for 6K to 112K vertices on an M5 | MPL-2.0 | 336 commits, no release, closed meshes only, one global scale, no alignment constraints, no features, no symmetry; "guarantees a valid result" (to verify on our shapes) | **the base**: S5 field, S6 map, S7 quantization/embedding/extraction |
| libigl core + Eigen | geometry, sparse linear algebra, cut-mesh and Dijkstra helpers metriko uses | MPL-2.0 | mature | dependency of the base |
| SuiteSparse (CHOLMOD), OpenMP | faster sparse solves and threading, optional in metriko | LGPL/GPL mix; optional | mature | optional speed |
| Directional (Vaxman) | directional field design with constraints, seamless integration, meshing of isoline arrangements into polygons | MPL-2.0 (some files other open licences) | maintained library | the alternative field + integration if metriko's field proves limiting; reference for alignment constraints |
| libQEx | robust extraction from imperfect maps | GPL-3.0 | reference implementation; reported to sometimes not terminate | not needed if the map is valid (metriko's own extraction); fallback candidate |
| QuadWild-BiMDF (today's engine) | patch-based remesher | GPL-3.0 | shipped in 0.4.11 | **the fallback** until Engine 2 wins |
| AutoRemesher 1.2 | Instant-Meshes hierarchy for fields on big meshes, libQEx + MIQ pipeline | MIT | scored 13.1 deg on the armor | reference for the field hierarchy and for a full-res-capable pipeline; not the base |
| quadami (Blender add-on, fork of AutoRemesher + libQEx, 2025) | a Blender-native C++ remesher with CI for Windows, Linux, mac arm64, fold detection, untangling, "Follow Marks" | GPL-3.0-or-later | 0.2.0 "known limits", mac untested | reference for packaging and CI; a possible collaboration |
| Ray 2025, "On Quad Mesh Extraction From Messy Grid Preserving Maps" | the newest word on extraction from imperfect maps | paper, no code found | | reading for S7's failure cases |
| Coudert-Osmont et al. 2024, "Quad Mesh Quantization Without a T-Mesh" | quantization without the T-mesh | paper | | reading, if QGP's T-mesh fights the sizing field |
| Corman & Crane 2025, Rectangular Surface Parameterization | the spike of 10-04 (ended, no win) | Matlab AGPL, Python port MIT | | not used; its lesson stands (the map does not place loops, the field does) |
| our own: `flow.py`, `relax.py`, `score.py`, the October finder, today's `regions.py` | curvature reading, confidence, finishing pass, scoring, line finding | GPL (Quadre) | shipped / experiment | S3, S4, S8, the layout scoring |

Why metriko and not building from libigl's MIQ: libigl's MIQ needs CoMISo (GPL, heavy build) and gives no
validity guarantee; its extraction needs libQEx. metriko gives a locally injective map plus quantization that
guarantees a valid T-mesh and extracts itself, on libigl core only. Its gaps (features, sizing, boundaries,
symmetry) are exactly the three constraint types in S6 and the h-metric in S7, which are our contribution and the
hard part of the engineering, as AutoRemesher's 13.1 on the armor shows (same family, no feature/sizing care).

---

## 4. Toolchain and packaging (verified on the iMac today)

- Apple Command Line Tools present (Apple clang 21, macOS SDK); **no brew, no cmake**: cmake 4.4.4, ninja 1.13 and
  pybind11 3.1 install from pip wheels into Blender's own Python (downloads verified, nothing installed yet).
- Blender 5.2's bundled Python is 3.13, ABI `cpython-313-darwin`, headers present, so a pybind11 module is possible;
  **the design chooses a standalone command-line engine instead** (`quadre_engine2 <in.obj> <features.txt>
  <settings.json> <out.obj>`), run through today's `child.py`: crash and hang isolation, no ABI coupling to Blender
  versions (students on 5.2 LTS and 5.3), one binary per platform.
- Build: CMake + ninja, C++20, `-O2`, `CMAKE_OSX_ARCHITECTURES=arm64;x86_64` for one universal binary; Windows x64 by
  GitHub Actions (quadami's workflows are the template); Linux the same way when it comes free. Submodules: metriko,
  libigl (core), Eigen. SuiteSparse optional, off in the student build.
- Repo location: `SOFTWARE/QUADRE_ENGINE2/` (git, code and design docs only, same boundary rule as the rest);
  engine binaries ship inside the Quadre extension's `lib/` beside the QuadWild dylibs; size budget 20 MB.
- Machines: the iMac builds today; the laptop is the HIHO dev lead for mocap, and Quadre dev has lived on both
  since 10-08's clarification; **the iMac's `SOFTWARE/.git` cannot commit** (`project_imac_software_git_incomplete`),
  so Engine 2 gets its own repository, committed wherever it is built, pushed from the laptop only.

---

## 5. Phases and gates (one change at a time; the suite and the bench before and after; blind sheets at every gate)

**A. Prove the base (1 to 2 sessions).** A0: build metriko's example on the iMac from pip-cmake; run it on the
suite's closed shapes (Chibi copy, bucket, Suzanne, the armor copy) at the scale that gives 5,000 quads; time,
validity, the ruler against Exoside and 0.4.11; look. A1: wrap it as `quadre_engine2` (OBJ in, OBJ out, settings
JSON), drive it from a scratch copy of the operator through `child.py`, finishing pass on. **Gate A:** builds on
both Macs, runs the four shapes without crash, results whole; the numbers are on the record whatever they are.
Decision point: if metriko's base is slower than 90 s on the Chibi copy or fails injectivity on sculpts, the
alternative base is Directional's integration with metriko's quantization, decided then.

**B. Features (3 to 5 sessions).** S4 curves (user marks first, then auto hard edges, then crest rings), S5 hard
alignment, S6 integer isolines, S7 pinned arcs. One source at a time, bench after each. **Gate B:** armor dish,
plate rim and shoulder discs come out as rings with one pole per corner; poles within 2x Exoside; suite loops not
worse than 0.4.11; David's look at full-resolution close-ups.

**Order changed by David, 2026-11-06 17:06 ("let go with your reccomendations", after A1's blind picks and A2's findings): C (sizing) runs BEFORE B (features), and A2's two proposals (the wider smoothing radius for the curvature guess, the zero-pole rule) are C's first commits.**

**Order changed again, 2026-11-06 20:20 (after David ranked the Phase C sheets; recommended, awaiting his OK): B (features) now, then SYMMETRY right after B instead of inside Phase D in January (the Chibi was lost on symmetry alone), by the capped-half route in `QUADRE_ENGINE_PHASE_B_NOTES_2026-11-06.md` section 6; then sizing's refinements. Phase B's design note (same file, section 1) records what reading metriko changed in S6: the integer grid comes from the T-mesh quantization, not from rounding the first map, so a feature is pinned by being a T-mesh arc.**

**Phase B's sheet, 2026-11-07 07:30 (bracket, key opened after): David ranked Exoside, THE ENGINE, 0.4.7 ("a very, very close call"). The deciding detail, the cylinder's base crease going soft in ours, traced to the feature finder: the exported OBJ's triangles around that ring are slivers, so the angle test sees no hard edge there (0 feature edges on the ring); shipped Quadre finds it in Blender before triangulation. Fix proposed in the Phase B notes section 9 (Blender's sharp edges as `--marks` + a sliver-tolerant finder), his call; symmetry's OK still pending.**

**Phase B2, step 1, 2026-11-07 07:55 to 09:25 (David's go for the three next steps, symmetry included: "Okay, let's go ahead with our next steps." / "Yes, sorry, that's correct."):** the bracket's base crease: the sliver sweep in S1, a node-order bug fixed in the motorcycle graph, corner halos in the field, a targeted retry of the layout without the creases it fails on, and the crease snap on the result (`QUADRE_ENGINE_PHASE_B2_NOTES_2026-11-07.md`). Bracket 2.22 to 1.32 detail lost, base sharp, sculpts byte-identical; the base ring as a layout chain is still open (its four poles; the exact-isolines route folds the map, opt-in). Next: S4c, then symmetry.

**Phase B2, steps 2 and 3, 2026-11-07 09:35 to 10:25:** David: "a crest is pretty specific... we want this to be something that gives exercise quality results on all different types of morphologies": the fold finder (S4c) parked as a design note (B2 notes section 4); symmetry by the capped half built as an opt-in (`--symmetry`, `src/symmetry.h`): exactly mirrored and closed, but the layout fails with the rim as a feature loop (a pole beside the loop, the base ring's failure) so the seam is not a grid line yet. The shared root is at the field level (S5): the field must place its cones on or away from feature loops; that is the next step for hard edges and symmetry both (B2 notes section 6).

**Paused and banked, 2026-11-09 07:06 (David: "lets pause and bank then", after F1, F2 and F2b of the field plan, `QUADRE_ENGINE_FIELD_PLAN_2026-11-07.md`): the engine's default is F1's path at 14f1617; the field route waits for a new-year decision between the plan's patch fallback and a real mixed-integer solve plus the layout's pole-on-chain ports. Phases E and F (robustness, ship as Quadre 0.5 with the QuadWild fallback) are the way to students and are undone; they fit winter break's "finalize tools", not November. Quadre 0.4.11 is the student candidate meanwhile.**

**Audited, 2026-11-09 night (David: "audit our dev and look at our current plan... assess wether our current dev trajectory is still what you would recommend. And if not, design a new strategy."): `QUADRE_STRATEGY_AUDIT_2026-11-09.md`. Verdict: do not resume the field route (neither the patch fallback nor the mixed-integer solve); do not stop the engine. Found: the symmetry tests ran on the wrong plane for the Chibi; symmetry works on the true plane by marking the mirror line on the whole shape (no cap); the field follows the form too weakly and one stiffness term closes most of the loops gap on the Chibi and all of it on the bucket (scratch build, two shapes); the engine gives a whole result on 18 of 30 random corpus shapes and refuses five of the twelve bench shapes. Proposed order, awaiting his decision: his eye on three waiting sheets, the form-following field, symmetry by a marked centre line, coverage with the shipped engine as the safety net, a private beta for him; shells and hard-edged parts after that. Nothing was committed to the engine repository.**

**C. Adaptive sizing (3 to 5 sessions).** S3 field, per-face target in S6, h-metric arcs in S7, both count
semantics, the gradation limit. **Gate C:** the armor wall is a row of thin quads; detail lost <= 0.6 on the
armor and <= 0.45 mean on the bench; count within 10 % with Adapt Quad Count OFF; blind sheets.

**D. Boundaries, symmetry, count loop, validation (2 to 4 sessions).** Open shapes (hand, open head), mirror
planes inside the engine, S9, S10 and the fallback. **Gate D:** all eleven shapes finish whole; symmetric Chibi
seam crosses square; every failure path speaks plain English.

**E. Robustness and speed (2 to 4 sessions).** Noise, degenerate triangles, self-contacts, the 2.9M-triangle
Chibi under 90 s, memory under 4 GB on an 8 GB lab Mac, Windows build on CI, the student zip installed in a
sandbox. **Gate E:** the bench runs twice with identical results; no crash on the eleven shapes plus five student
shapes from the private key.

**F. Ship (1 to 2 sessions).** Quadre 0.5 with Engine 2 default and QuadWild fallback, notes, Discord draft for
David, laptop and both Blenders. **Gate F:** David's blind picks at least 5 of 10 against Exoside.

Order of work inside each phase: design note (half a page), code, bench, blind sheet, David's words, then the next.
Rough total: 12 to 22 sessions. A is the only phase with a decision point that could change the base.

---

## 6. Risks and what we do about them

| risk | why it is real | mitigation |
|---|---|---|
| metriko's "guaranteed valid" does not hold on our sculpts | 336 commits, no release, tested on classic clean models | A0 runs it on our shapes before any integration; Directional + own quantization as the alternative base |
| per-face sizing breaks QGP's guarantees or the injectivity barrier | sizing changes the metric the map is rounded in | introduce sizing as a metric on M1 (Panozzo 2014: deform the working mesh so a uniform map becomes adaptive) first, which keeps the base untouched; move to the native h-metric only if the deformation route zigzags (our reshape experiment's lesson: the layout lottery came from the patch engine, not from the stretch) |
| hard feature constraints make the map infeasible | too many or crossing constraints | soft-then-hard: features enter the field first, the map second; corners limited to real corners; a feature budget by length as in the crease design |
| speed on 300K faces | sparse solves are the cost | SuiteSparse optional; M1 budget from the sizing field; multithreaded field setup; the 60 s budget enforced by the child time limit with QuadWild as fallback |
| noise and degenerate triangles | sculpts are messy | S1 cleanup + S2 denoise are their own tested stages with the bench's noisiest shapes |
| licensing | GPL engine, MPL base, optional LGPL/GPL solver | all compatible with GPL-3.0-or-later; SuiteSparse off in the student build until checked |
| Windows | never observed for Quadre either | CI from day one of Phase A; a Windows volunteer on the eleven shapes (report #5, still open) |
| David's eye disagrees with the ruler | it did on 10-03 (ruler said squarer, he picked Exoside 9 to 1) | blind sheets at every gate; the inspection protocol for Claude's own looking; his three crops (neck rings, crease loop, chin) as standing checks |
| scope creep (guide curves, painting) | Exoside has them | after F only; the architecture leaves room (curves are just more S4 edge paths; density paint multiplies h) |

---

## 7. Research basis (today's reading; classic references by name)

Open-source pieces: [metriko](https://github.com/komietty/metriko), [libQEx](https://github.com/hcebke/libQEx),
[Directional](https://github.com/avaxman/Directional) ([docs](https://avaxman.github.io/Directional/)),
[quadwild](https://github.com/nicopietroni/quadwild), [quadami](https://github.com/KajetanMuczynski/quadami),
[QuadRemesher reference pipeline on libigl MIQ](https://github.com/anthonyramos47/QuadRemesher), AutoRemesher
([coverage](https://www.cgchannel.com/2020/08/check-out-open-source-auto-retopology-tool-autoremesher/)),
[topological IGM initialisation (Livesu, 2022)](https://www.sciencedirect.com/science/article/pii/S0097849323000341).
Papers: Mixed-Integer Quadrangulation (Bommes et al. 2009); Integer-Grid Maps for Reliable Quad Meshing (Bommes
et al. 2013); Quantized Global Parametrization (Campen et al. 2015); [QEx](https://www.graphics.rwth-aachen.de/media/papers/ebck2013_1.pdf)
(Ebke et al. 2013); Instant Field-Aligned Meshes (Jakob et al. 2015); [QuadriFlow](https://www.researchgate.net/publication/326463904_QuadriFlow_A_Scalable_and_Robust_Method_for_Quadrangulation)
(Huang et al. 2018); Frame Fields: Anisotropic and Non-Orthogonal Cross Fields (Panozzo et al. 2014);
[Frame field generation through metric customization](https://www.researchgate.net/publication/283889371_Frame_field_generation_through_metric_customization)
(Jiang et al. 2015); Reliable Feature-Line Driven Quad-Remeshing (Pietroni et al. 2021, our current engine);
[On Quad Mesh Extraction From Messy Grid Preserving Maps](https://arxiv.org/abs/2507.15404) (Ray 2025);
[Quad Mesh Quantization Without a T-Mesh](https://dl.acm.org/doi/10.1145/3306346.3323019) (Coudert-Osmont et al.
2024); NeurCross / CrossGen (2024 to 2025, neural fields; their pipelines use libigl seamless parametrization +
libQEx and report libQEx slower but higher quality than QuadWild's extraction); bilateral normal filtering (Zheng et
al. 2011), guided mesh normal filtering (Zhang et al. 2015); curvature-adaptive remeshing (Dunyach et al. 2013).
Exoside: its Blender bridge and its [1.0 user manual](https://www.exoside.com/quadremesherdata/QuadRemesher_1.0_UserDoc.pdf)
(saved at `SOFTWARE/R&D/exoside_reference/`), engine option names from the binary (thin-shell doc, section 8).

---

## 8. Open questions for David

**His go, 2026-11-06 evening: "Yeah, okay, let's go for it. Let's put this all in the handoff and we'll begin building
in the next session."** Then his answers, same evening: **(1) the name is "the Quadre engine"** ("A name, Quadre. The
Quadre engine."), so "Engine 2" in this document is retired; the module and binary are `quadre_engine`, the repository
`SOFTWARE/QUADRE_ENGINE/`. **(2) Either Mac builds it:** "Which Mac builds it? Either or. This rule of we only build on
the laptop is for hi-ho work only... Anything else that we do dev-wise any and all machines are good." **(3) Adapt Quad
Count defaults ON** (he accepted the proposed defaults: "everything else, and yeah, we're good"). **(4 and 5) Downloads
OK.** Phase A's step list is in the 2026-11-06 handoff.

1. **The name.** "Engine 2" is a placeholder.
2. **Where it is built.** The iMac has the toolchain today; the laptop is assumed to (Command Line Tools come with
   git). The engine gets its own repository; the laptop pushes.
3. **Adaptive Quad Count default.** Exoside's Blender default is ON (more quads than asked on detailed shapes: his
   armor got 16,838 for 5,000). Students follow demos that type 5,000; ON matches what they see in Exoside.
4. **Phase A's decision point:** if metriko's base fails on sculpts, the fallback base (Directional) costs about two
   more sessions. His go is needed only if that happens.
5. **Downloads.** Phase A clones metriko, libigl and Eigen from GitHub and installs cmake, ninja and pybind11 from
   PyPI into Blender's Python (or a scratch venv). His standing OK from 10-03 covered GitHub and PyPI for spikes;
   this is the same scope, asked again here because it is a build, not a spike.

---

## 9. Phase A0 outcome (2026-11-06, iMac, first build session)

Full record: `QUADRE_ENGINE_PHASE_A_NOTES_2026-11-06.md`. Repository `SOFTWARE/QUADRE_ENGINE/` (own git, two commits).
The base builds from pip tools and reproduces metriko's published fertility result exactly (7,885 quads) at about
twice their M5 time (Eigen solvers only). **Finding that changes S1:** metriko fails, in four different stages, on
every collapse-decimated sculpt copy (skinny triangles: 3 to 16 % of corners under 10 degrees, vertex angle
defects over 180 degrees) and passes on every isotropic input, including the Goblin Armor after PMP's uniform
isotropic remeshing (4,454 quads, closed, genus kept, 16 s) and the Chibi at 208K triangles (62 s). So S1 is an
isotropic, topology-preserving surface remesh (PMP, MIT, now a submodule and a bench tool), not quadric collapse,
and never voxels on thin shells (a 4 mm voxel turned the genus-3 armor into genus 25). Feature-pinned remeshing
reintroduces skinny triangles near features and fails again: features enter through S4/S5, not through S1's
triangulation. Quality of the raw base on the ruler: the squarest quads and fewest poles on the bench (armor: 66
poles against Exoside's 209 and 0.4.11's 424; corners 6.0 against 6.3 and 11.3) and loops off the form between
Exoside and 0.4.11 (armor 14.6 against 7.6 and 13.9; Chibi with the curvature field 10.8 against 7.0 and 9.4). The
eye agrees: clean regular grids, nothing ringed, no sizing. Gate A recommendation: keep metriko, make S1 the
isotropic remesh, go to A1. David's decision.
