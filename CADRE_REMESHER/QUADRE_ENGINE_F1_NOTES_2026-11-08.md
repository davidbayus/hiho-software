# The Quadre engine, F1 of the field plan: metriko's annealing loop switched on inside our guided field (2026-11-08, Sun, iMac Davids-iMac, Fable 5.1; session from 09:42 PST, real `date`)

Plan: `QUADRE_ENGINE_FIELD_PLAN_2026-11-07.md` (sections 1 to 3). Repo before: `SOFTWARE/QUADRE_ENGINE` at 6612420.
Budget for the day: F1 only, stop at the gate with a report. Nothing installed in David's Blender; submodules untouched.

## 1. Design note (written before the code, 09:47)

**The problem.** The guided field is one linear solve: (L + wP) x = g + wPC (L the connection Laplacian, g the curvature
guidance, P the indicator of the faces that touch a feature edge, C the feature direction, w = 100). Only the direction
of x is used, so its length is free and sags toward zero wherever two alignments disagree (a plate against a cylinder,
a sculpt's rim against its mirror cap). A sagging field is not a critical point of the energy it was meant to minimise
once it is normalised, and that is where it drops a +1 next to a -1 and parks a loop's own cones one or two edges off
the loop. The bracket's base ring and the symmetric Chibi's rim fail in the layout for this reason (B2 notes 6).

**What metriko's author left switched off** (face_rosy_field.h, the Smoothest constructor): normalise the field to unit
length, then re-solve (M + t L) x = M x_unit and normalise again, 32 times for each t in 64, 16, 4, 1 mean face areas.
That is the harmonic cross field of Viertel and Osting computed by the MBO scheme (diffuse, renormalise, repeat); the
sweep of t from coarse to fine is the Ginzburg-Landau annealing that lets close pole pairs annihilate. His measurements:
Dirichlet energy -23 to -38 percent, curl -28 to -43 percent, Nefertiti 126 to 108 poles, a locally injective map.

**What F1 builds.** The same loop, after our guided solve and with our two pulls inside it, so alignment is never lost:

    (M + tau (L + wP)) x = M x_unit + tau (g / s + wPC),   tau = t x mean face area,   normalise after every solve.

Read it as a proximal step on the original energy: the fixed point of "solve, normalise" is the original system solved
under the unit-length rule, whatever t is; t only sets the step (coarse first, fine last). The features are pulled at
their full weight in every step, so the field stays on every crease. **The one new number is s.** The linear solve never
cared about the guidance's scale (scaling g scales x, and only the direction was used); the unit-length rule makes that
scale matter for the first time: too small and the loop drifts to the smoothest field (curvature alignment lost on the
sculpts), too large and the field follows the raw guidance (poles everywhere). s is set to the area-weighted mean length
of the plain solution x0, so g / s is the guidance at the scale where the plain solution already had unit mean length:
the balance of smoothness against alignment that David's eye ranked second on the sculpts is kept, and the loop only
corrects where the field sagged. Nothing else about the guidance (the two radii, the confidence blend) changes.

**Knobs and switch.** Schedule 64, 16, 4, 1 as the author's; 8 steps per t to start (his 32), measured today, the
step count on `--anneal-iters`; `--no-anneal` switches the loop off (default on) so the before and after are one
binary. The counts the plan asks for go on the field's stats line: poles, opposite-sign pole pairs within three edges,
poles within two edges of a feature vertex, plus the poles before and after the loop and the Dirichlet energy change.

**Gate F1 (from the plan):** the bracket with all its creases lays out with no retry and its base ring holds; the
symmetric Chibi's rim lays out; the Chibi, bucket and armor rows of the suite not worse (poles may drop). Pass: pictures
described before judged and one blind sheet of the symmetric Chibi for David. Fail: say where, stop, no F2.

**Not touched:** the submodules; the matching and singularity computation after the field; the layout and the retry;
the else branch that builds the field with metriko's own constructor (no guidance radius and no features), which stays
as it was.

## 2. What was built (09:48 to 09:55; one change, in the engine repo)

- `src/quadre_base.h`, `build_guided_field`: after the linear solve (L + wP) x = g + wPC the field is normalised to unit
  length and re-solved as (M + tau (L + wP)) x = M x_unit + tau (g / s + wPC) for t in 64, 16, 4, 1 mean face areas
  (tau = t x the mean face area), `anneal_iters` times each (one factorisation per t, `anneal_iters` solves), normalised
  after every solve. s = the area-weighted mean length of the plain solution. The matching and the singularities are
  computed after, as before. Two new fields in `BaseOptions`: `anneal` (default on) and `anneal_iters` (default 8).
- The stats line gains, when the loop runs, "anneal: N steps at each of t = 64, 16, 4, 1 face areas, guidance scale 1/s,
  Dirichlet energy (change in percent, before to after), poles before the loop"; and on every run, loop or not, the
  three counts the plan asks for: "poles P, Q opposite-sign pairs within 3 edges, R within 2 edges of a feature vertex"
  (`pole_neighbourhood_stats`, distances in mesh edges over the vertex graph; the feature vertices are the kept chains'
  vertices). Under `QUADRE_DEBUG_LAYOUT=1` the line is also printed into the pass's own log with the parked poles (the
  ones one or two edges off a feature, with index and position), so a failed first pass keeps its field's counts.
- `src/quadre_engine_cli.cpp`: `--no-anneal` and `--anneal-iters N`, both handed to the base-pass child (two more
  arguments), two fields in the JSON report (`anneal`, `anneal_iters`), two lines of help.
- Cost: about 1.3 s on a 73,000-triangle working mesh at 8 steps (the Chibi's base pass 11.7 to 13.0 s).
- Not touched: the submodules, the layout, the retry, the else branch that builds the field with metriko's own
  constructor (no features and no second guidance radius: not annealed).
- The before run (`--no-anneal`) of the four-shape suite is byte-identical to the reference `engine_b2/suite_b7c`.

## 3. Before and after (09:50 to 09:58; the same binary, `--no-anneal` / 8 steps / 32 steps; reference `engine_b2/suite_b7c`)

The ruler's rows (`ab_harness/summ.sh` against each shape's own 150K reference; loops = degrees off the form, corners =
mean angle off 90, detail lost = the surface the quads miss, in thousandths of the diagonal). Exoside's row from the plan.

| shape | loop | quads | poles | loops (deg) | corners (deg) | detail lost | opposite-sign pairs within 3 edges | Dirichlet |
|---|---|---|---|---|---|---|---|---|
| Chibi | off | 5,818 | 52 | 9.8 | 2.7 | 0.51 | 0 | |
| Chibi | 8 | 6,128 | 48 | 9.8 | 2.0 | 0.50 | 1 | -32 % |
| Chibi | 32 | 6,006 | 48 | 10.0 | 2.0 | 0.48 | 1 | -35 % |
| Chibi | Exoside | 5,956 | 79 | 7.0 | 7.2 | 0.27 | | |
| bucket | off | 4,874 | 32 | 18.3 | 3.6 | 0.32 | 0 | |
| bucket | 8 | 5,651 | 14 | 19.1 | 2.8 | 0.29 | 0 | -61 % |
| bucket | 32 | 5,721 | 14 | 18.9 | 2.9 | 0.29 | 0 | -62 % |
| bucket | Exoside | | | 10.2 | | close | | |
| Goblin Armor | off | 14,042 | 145 | 10.9 | 4.3 | 1.85 | | |
| Goblin Armor | 8 | 13,707 | 122 | 12.1 | 4.2 | 1.91 | 62 | -30 % |
| Goblin Armor | 32 | 14,183 | 115 | 12.5 | 3.8 | 1.89 | 58 | -34 % |
| Goblin Armor | Exoside | | 209 | 7.6 | 6.3 | 0.54 | | |
| bracket | off | 9,340 | 40 | 12.0 | 4.1 | 1.32 | 0 | |
| bracket | 8 | 9,727 | 40 | 12.1 | 2.5 | 1.27 | 0 | -29 % |
| bracket | 32 | 9,705 | 40 | 12.2 | 3.2 | 1.03 | 0 | -32 % |
| bracket | Exoside | 10,298 | 42 | 12.9 | 6.7 | 0.90 | | |

The bracket rows are the retry pass (18 of 35 chains dropped) in all three settings. The armor's 58 to 62 "pairs" are
read with care: its wall is one working edge thick, so a pole on one side of the wall is within three edges of one on
the other side through the rim; still, the number barely moves from 8 to 32 steps, so the loop is not annihilating them.
The count with the loop on lands a few percent over its aim (the Chibi 6,128 for 5,926 aimed, the bucket 5,651 for
5,256), inside the 10 percent that triggers no second pass, but consistently over. Time: 1.3 s added at 8 steps on the
Chibi's 73,000 triangles.

**The bracket with every crease (`--work`, `QUADRE_DEBUG_LAYOUT=1 QUADRE_DEBUG_CORNERS=1`, runs `engine_f1/bracket_*`):**

| loop | layout | first pass's field | parked poles (one or two edges off a feature, not on one) |
|---|---|---|---|
| off | failed at 53 places, 16 regions not quads, 18 of 35 chains dropped, retried | poles 42, 2 opposite-sign pairs within 3 edges, 24 within 2 edges of a feature vertex | four -1 cones one edge off the base ring: v574 (7.98, -3.45), v579 (-7.97, -3.44), v2247 (7.08, 1.45), v2376 (-7.01, 1.40), all at z = 6.9 (the plate's top) |
| 8 | failed at 51 places, 16 regions, the same 18 chains dropped, retried | poles 42, 2 pairs, 29 within 2 edges | the same four one edge off the ring (v4218 / v4220 for the front pair), plus five -1 cones two edges off the box's outer creases |
| 32 | failed at 58 places, 17 regions, the same 18 chains dropped, retried | poles 42, 2 pairs, 35 within 2 edges | the same four one edge off the ring, plus nine two edges off the outer creases |

The 16 corners read "16 cones with their pole, 0 without, 0 with the wrong pole" in all three settings (the corner halos
hold). The regions that are not quads are the same ones in all three (feature nodes at v2/v99, v165, v306, v574 with
tracks colliding beside them).

**Correction, 2026-11-09 night (the audit, `QUADRE_STRATEGY_AUDIT_2026-11-09.md` sections 3.1 and 3.2):** the Chibi's mirror plane is x = -2.692 in the bench's world space, not y = 0. Measured on the 150K reference, the shape against its own mirror image: about x = -2.692 the gap is 0.005 at the median (0.010 for the worst tenth); about y = 0 it is 0.017 (0.086 for the worst tenth, a quad edge and a half). Exoside's and shipped Quadre's symmetric Chibi results are exactly mirrored about x = -2.692. Every `--symmetry y` run on the Chibi therefore cut it front from back, and what those runs showed (the detail lost, the chevrons, the rim's turns, the pinch points) is not evidence about mirror symmetry. On the true plane the cap still fails (2 regions), and the whole shape with the plane marked as a line lays out on the first pass.

**The symmetric Chibi (`--symmetry y`, runs `engine_f1/chibi_sym_*`):** off: the layout failed at 6 places (2 regions,
both at the feature node v20870 on the rim), the rim dropped, 8,430 quads, 2 non-manifold edges, detail lost 4.08
(yesterday's reading). 8 steps: 5 regions (v20870, v31606, v42602), the engine took the rebuild fallback, 7,950 quads,
closed. 32 steps: 5 regions, 7,774 quads, closed. The first pass's field at 32 steps: poles 40, 0 opposite-sign pairs,
16 within 2 edges of a feature vertex; 11 parked poles, ten of them ON the cap plane (y = 0.000, x from -79 to -43, the
flat disc's own +1 and -1 cones pressed against the rim by the rim halo) and one on the shape side, v20870, index -1,
one edge off the rim, which is the node every bad region shares.

## 4. The eye

No pictures and no blind sheet today: the plan's rule is a sheet at a passed gate, and the gate did not pass (below).
The bracket's squarer corners (4.1 to 2.5 degrees) and the sculpts' fewer poles are the kind of change David's eye
would want to see on a sheet beside Exoside; that is his call once he has read this.

## 5. The gate (10:00): NOT PASSED, and why

1. **The bracket with all its creases lays out without the retry:** no. It retries at 0, 8 and 32 steps, and the base
   ring's four -1 cones sit one edge off the ring in every setting, on the same vertices.
2. **The Chibi's rim lays out:** no, at 8 and at 32 steps; the pole one edge off the rim on the shape side is still
   there, and the cap's cones press against the rim.
3. **The sculpts' rows not worse:** the Chibi and the bucket are better (fewer poles, squarer corners, detail lost equal
   or lower; the bucket's loops 0.6 to 0.8 degree further off the form); the armor is a little worse (loops 10.9 to 12.1
   or 12.5 degrees, detail lost 1.85 to 1.91 or 1.89, warp 4.2 to 5.0; poles 145 to 122 or 115).

**Why the loop did not do what the plan hoped.** The plan's premise was that a sagging field makes dislocation pairs
(a +1 beside a -1) and parks a loop's cones beside the loop, and that annealing would annihilate the pairs and move
the cones. The counts say the bracket has no such pairs to speak of (0 to 2 within three edges before the loop), and the
cones beside the ring are not pairs: they are the four -1 cones the plate needs around the cylinder, and the loop
leaves them exactly where they are. The reason is the pull itself: the field is held to the ring's direction on both
faces of every ring edge, and a field aligned to a circle turns continuously along it, so the integer cones can only
sit where the field is free, one edge off. Smoothing cannot move an integer across pinned faces; it does the opposite,
it tidies the free regions and pushes the turning toward the features (poles within two edges of a feature 24, 29, 35
as the loop runs longer). The symmetric rim is the same picture on a flat cap. This is what the plan's F2 is for:
choose the four spots on the ring where the turning accumulates in equal shares and give each the corner-halo
treatment, which releases the ring's constraint at those spots and lets the cone sit ON the ring; the bracket's box
corners already prove the halo trick (16 of 16 cones with their pole at the corners in every run today).

**What F1 is worth anyway, for David's decision:** the loop is the author's own measured improvement (Dirichlet energy
down 29 to 62 percent, a locally injective first map) and it made three of the four shapes better on the ruler's rows
(the bracket's detail lost 1.32 to 1.03 at 32 steps, Exoside 0.90), at the cost of a little flow on the armor. It is on
by default as the plan specified, with `--no-anneal` as the switch; whether the default stays on, and whether to go on
to F2, is his call. Nothing else was started (the budget rule: F1 only).

**Records:** engine repo 2acd10b (the code) and 8955ae0 (the README), README item 11 and the "Not yet" line, memory `project_quadre_engine2.md`
F1 block + index, TASKS.md, handoff `SESSION_HANDOFF_2026-11-08.md`, the side-session note. Runs kept under
`ab_harness/work/engine_f1/` (suite_before, suite_f1, suite_f1_32, bracket_before_dbg, bracket_f1_dbg, bracket_f1_32,
chibi_sym_before, chibi_sym_f1, chibi_sym_f1_32, smoke).
