# The Quadre engine: closing the gap to Exoside, a plan for the field (2026-11-07, iMac, Fable; written after the morning's tuning, on David's ask)

**Audit note, 2026-11-09 night (`QUADRE_STRATEGY_AUDIT_2026-11-09.md`):** section 1 below ("one root under the two failures") joined the bracket's base ring to the Chibi's symmetry rim. The Chibi half of that came from a test on the wrong plane (y = 0; the mirror plane is x = -2.692) and from the flat cap, which makes a right-angle crease of a smooth mirror line. On the true plane, without the cap, the mirror line lays out on the first pass. The bracket's ring stands as a hard-surface problem of its own. The audit proposes a different order of work (sculpts first: a form-following field, symmetry by a marked centre line, coverage); phases F1 to F5 below are kept as the record and are not the plan unless David says so.

## 0. The gap, in numbers we measured (reference = the 150K surfaces, 5,000 asked, Adapt Quad Count on)

| shape | detail lost, engine / Exoside | poles | loops off the form (deg) | corners (deg) | David's eye |
|---|---|---|---|---|---|
| Chibi | 0.51 / 0.27 | 52 / 79 | 9.8 / 7.0 | 2.7 / 7.2 | Exoside, then the engine ("B would be better, but it's not symmetrical") |
| bucket | 0.32 / (close) | 32 / | 18.3 / 10.2 | 3.6 / | Exoside, then 0.4.7, then the engine ("close") |
| Goblin Armor | 1.85 / 0.54 | 145 / 209 | 10.9 / 7.6 | 4.3 / 6.3 | Exoside, then the engine |
| bracket (today) | 1.32 / 0.90 | 40 / 42 | 12.0 / 12.9 | 4.1 / 6.7 | yesterday's engine: Exoside, then the engine, "a very, very close call"; today's sheet waits |

Read plainly: our quads are squarer than Exoside's everywhere (corners), we use fewer poles on the sculpts, and we
lose more of the shape at rims and creases (detail lost), with loops that drift off the form more on the bucket and
the armor. Exoside also has symmetry; ours mirrors but the seam is not a grid line yet. His eye has put Exoside first
on every sheet and the engine second on three of four shapes.

## 1. One root under the two failures of today

The bracket's base ring and the Chibi's symmetry rim failed the same way: the cross field puts a pole one or two
edges beside a feature loop, two of that pole's tracks hit the loop close together, and the layout gets a region with
three corners. Everything tried downstream (holding the line as an exact isoline, moving the pole by the integer
bookkeeping, pulling the field harder) either folded the map or broke elsewhere, because the field's directions still
turned the wrong amount in the wrong place. The cause sits in how the field is solved: one linear solve (the
connection Laplacian eigenvector, with our penalty pull to features) gives a field whose length sags where
alignments disagree, and a sagging field makes dislocation pairs (a +1 next to a -1) and parks the loop's own cones
next to the loop. metriko's author knew: the constructor carries, switched off, a loop that re-solves the field with
its length forced back to one ("diffuse, renormalise, repeat", the diffusion time swept from coarse to fine as
annealing), with his measurements beside it: close singularity pairs annihilate on the way down, Dirichlet energy
-23 to -38 percent, curl -28 to -43 percent, Nefertiti 126 to 108 singularities, and the map's first solution becomes
locally injective. That is the harmonic cross field of Viertel and Osting (the Ginzburg-Landau route). We have been
running the raw eigenvector all along.

## 2. What the literature and the competition do (sources at the end)

- **Viertel and Osting 2019:** cross fields as harmonic maps to the circle, computed by the MBO scheme (diffuse,
  normalise, repeat); singularities come out well placed and few; this is what metriko's switched-off loop does.
- **Instant Meshes (Jakob et al. 2015):** an extrinsic orientation field smoothed by Gauss-Seidel sweeps over a
  multiresolution hierarchy, with hard-constrained faces held; fast, few singularities, sharp features snapped;
  later work notes its local view can leave "undesirable singularities" on free-form shapes.
- **Octahedral frames (Solomon et al. 2020 / Huang):** a field energy on spherical harmonics that aligns to sharp
  creases by itself, without detecting feature curves; smoothness alone is not enough, alignment terms are.
- **MIQ / CoMISo fields (Bommes 2009):** hard alignment constraints on feature faces and integer period jumps that
  decide where cones go; QuadWild recommends CoMISo for organic shapes; libigl's copy "does not support the feature
  alignment constraint" in the parametrization.
- **Trivial connections (Crane 2010):** the smoothest field with cones exactly where you prescribe them, a linear
  solve; the cones must be chosen first (for a feature loop, from its turning).
- **QuadWild (Pietroni et al. 2021):** sidesteps the problem at the layout level: every feature line is a patch
  boundary by construction, the patches are filled with templates, and extra irregular vertices are inserted inside
  patches by an integer program (Gurobi) so the quads stay regular; 99.5 percent of Thingi10K finishes. Their field
  is the standard one; their reliability comes from the layout. Gurobi is commercial, so that exact route is closed
  to us (zero paid dependencies), though open solvers exist (HiGHS, CBC).
- **Exoside:** proprietary; its manual's visible choices are a 30-degree hard-edge threshold, adaptive size,
  symmetry planes, and guide curves. Its armor picture, measured yesterday: two or three loops parallel to every rim,
  four 3-poles inside the dish, one pole per plate corner, quads a third the size at rims. Those are the marks of a
  field whose cones sit on or well away from the feature loops, which is the thing ours lacks.

## 3. The route, in phases with gates (one change per commit, the suite before and after, blind sheets at the gates)

**F1. Turn metriko's annealing on, with our pull inside it (one session).** The guided field's solve becomes the loop
the author left: start from the eigenvector, normalise every face's value to length one, re-solve
(M + t L + w P) x = M x + w P C for t from 64 down to 1 mean face areas, normalise again, repeat a few times per t; the
pull to features (w, C) and the curvature guidance stay inside the loop so alignment is never lost. Measure, on the
four shapes and the symmetric Chibi: the number of poles, the number of opposite-sign pairs within three edges of
each other, the number of poles within two edges of a feature line, and the layout's success with every crease in.
Gate F1: the bracket with all its creases lays out (no retry), the Chibi's rim lays out, the suite not worse on the
sculpts (the Chibi's 52 poles may drop, as Nefertiti's did), the bracket's pockets regular again.

**F2. Cones on feature loops by design (one session).** For each closed feature loop, compute the cones it needs on
each side from the loop's turning (the geodesic curvature integrated along it on that side: a plate meeting a
cylinder needs four -1 cones on the ring, a flat cap's rim needs four +1 inside the cap), place them at the spots
where the turning accumulates in equal shares, and give each spot the halo treatment that already works for box
corners (the faces around it pulled to the loop's direction), then run F1. This is Exoside's picture (four poles on
the base ring, one per corner) made deliberate. Gate F2: the base ring and the symmetry rim hold as grid lines with
their poles on them; the symmetric Chibi's seam crosses square; a blind sheet of the symmetric Chibi (engine, engine
plain, Exoside symmetric) for David.

**F3. Exact isolines back on, cheaply (one session).** With the cones in the right places, the morning's exact
isolines (B7e) stop folding; their dense null space is replaced by a direct substitution (every chain's held
coordinate becomes one variable, a linear-size change to the system instead of a dense kernel), so it costs seconds
and goes on by default. Gate F3: the bracket at Exoside's detail (0.9 or better) with every crease held and the pockets
regular; the Chibi, bucket and armor unchanged within noise.

**F4. Fillets and bevels as a class, on the corpus (one to two sessions, after the corpus has a disk).** The fold
finder at the quad scale (design note in the B2 notes, section 4) is not an armor hack: every bevelled edge on a
hard-surface model and every sharp fold on a sculpt is a crease at the quad scale that the angle test cannot see. It
is built once and measured on the corpus's hard-surface tier, not on the armor alone. Gate F4: the Phase B numeric
goal, the armor's detail lost at 0.6 or better at Exoside's count, and no regression on the corpus tier.

**F5. The corpus loop (ongoing).** Thingi10K's closed, solid, Creative Commons subset (about a thousand) with
QuadWild's own results as the free comparison column, the sculpt tier (Smithsonian CC0, Three D Scans), the stress
tier; a failure taxonomy (which stage, which shape class), Exoside on a sample under David's licence, blind sheets by
class. This is the guard against tuning to four shapes, and it is where "better than Exoside" is decided.

**The fallback route** if F1 to F3 do not hold across the hard-surface tier: a patch layout for feature-rich shapes
in QuadWild's manner (feature lines as patch boundaries, template fills, an open integer solver), beside metriko's
T-mesh for the rest. Weeks, not sessions; only if the measurements say the field route has a ceiling.

## 4. Risks, named

- F1 may move poles the sculpts like where they are: the suite and the Chibi sheet catch it; the loop's depth and
  the diffusion sweep are the knobs.
- F2's cone count from the turning is exact for clean loops (rings, box rims) and approximate for wobbling loops (a
  sculpt's cross-section); the symmetric Chibi is the test, and the rim's clean-cone corner rule from today stays.
- F3's substitution must respect the seams (a chain crossing a seam changes coordinate); the B7e code already picks
  the coordinate per edge in its own face's chart.
- Time: F1 to F3 are three sessions if nothing surprises; today's lesson is that something always does. The gates are
  what keep it honest.

## 5. What it needs from David

The corpus disk (the storage plan: the external drive, no iMac space needed); his OK to download; Exoside on a corpus
sample under his licence when F5 starts; the blind sheets at F2 and F3; the engine's name and a GitHub home.

## Sources

- metriko, `external/metriko/include/metriko/nvec/face_rosy_field.h`, the commented block in the Smoothest field
  constructor (the author's annealing loop and his measurements).
- Viertel and Osting, "An approach to quad meshing based on harmonic cross-valued maps and the Ginzburg-Landau
  theory", SIAM Journal on Scientific Computing 41(1), 2019 (arXiv 1708.02316).
- Jakob, Tarini, Panozzo, Sorkine-Hornung, "Instant Field-Aligned Meshes", SIGGRAPH Asia 2015
  ([paper](https://mitsuba-renderer.org/~wenzel/papers/instant-meshes-sga15.pdf),
  [project](https://vcg.isti.cnr.it/Publications/2015/JTPS15)).
- Solomon et al., "Octahedral Frames for Feature-Aligned Cross Fields" ([arXiv](https://arxiv.org/pdf/2007.09740)).
- Pietroni, Nuvoli, Alderighi, Cignoni, Tarini, "Reliable Feature-Line Driven Quad-Remeshing", ACM TOG 2021
  ([project](https://vcg.isti.cnr.it/publication/2021/PNACT21), [code](https://github.com/nicopietroni/quadwild/)).
- NeurCross on QuadWild's patching and its extra singularities ([arXiv](https://arxiv.org/pdf/2405.13745)).
- A 2026 cross-field paper on hard alignment constraints at sharp dihedrals ([arXiv](https://arxiv.org/pdf/2605.26062)).
- Bommes, Zimmer, Kobbelt, "Mixed-Integer Quadrangulation", SIGGRAPH 2009; Crane, Desbrun, Schröder, "Trivial
  Connections on Discrete Surfaces", SGP 2010.
- The design doc `QUADRE_ENGINE2_DESIGN_2026-11-06.md` (the bar, the stages, Exoside's measured picture) and the
  corpus research `QUADRE_ENGINE_CORPUS_RESEARCH_2026-11-06.md`.
