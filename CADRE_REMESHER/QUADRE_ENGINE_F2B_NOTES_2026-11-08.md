# The Quadre engine, F2b of the field plan: the prescribed-cone field, trivial connections (2026-11-08, Sun evening, iMac Davids-iMac, Fable 5.1; David's word at 21:44: "usage has reset, start a new session and pick back up where you left off")

Plan: `QUADRE_ENGINE_FIELD_PLAN_2026-11-07.md` F2 (the gate is F2's). What this builds on: `QUADRE_ENGINE_F2_NOTES_2026-11-08.md`
section 3, point 3 (the field cannot be talked into moving a cone by local boundary data; what moves cones is a solve
that takes the cone set as its input) and point 4 (three faces per cone site, the base ring is open chains, bending
chains need a +1 and a -1 at different vertices). Repo before: 492fa27. Opt-in flag first (`--prescribed-cones`),
default OFF until the gate passes.

## 1. Design note (written before the code, 21:50)

**The idea in one line.** The plain field (F1's annealed, feature-pulled field) is right almost everywhere. Its one
fault is that the cones a chain needs sit one edge beside the chain. So instead of solving a new field from nothing,
keep the plain field's own rotation across every edge and apply the smallest correction that moves each cone where
the list says, with the field held to the chains while it does so. Crane 2010 (trivial connections) is exactly that
machinery: the unknowns are one rotation angle per edge, the constraints say how much the field turns around every
vertex and around every handle, and the solve asks for the smallest change.

**The cone list, one integer per vertex, in metriko's own reading (index 1 = three quads meet, -1 = five).**
1. Corners by their angle: `corner_cone_index` (a box corner at 270 degrees is +1, a saddle at 450 is -1, a flat turn
   is 0), the rule the corner halos already satisfy.
2. Chain cones by the turning rule, the same code as F2 (per chain and side, T = the sum of pi minus the side's angle
   at each vertex; round(T / 90 degrees) cones of index sign(T), on loops and on the interior of open chains alike),
   at the vertices where the cumulative turning crosses equal shares, snapped to a usable vertex within a quarter
   share. Usable: at least three faces on the cone's side (F2's fact), and no other cone of this chain within three
   edges (a +1 and a -1 at one vertex cancel). Preferred within the window: a vertex that already carries a pole of
   the wanted index, then one with such a pole one edge off on that side (the plain field's own attempt, moved by one
   edge), then the least mismatch to the far field.
3. The sculpt's remaining cones from the plain field's poles. A pole on a corner is replaced by the corner's cone. A
   pole within two edges of a chain is "parked": on each chain side, opposite-sign parked poles within three edges of
   each other cancel first (a dislocation pair), then up to n_S parked poles of the side's sign are claimed by that
   side's turning budget (the chain cone replaces them), and what is left is moved onto its nearest chain vertex (the
   index added there). A pole three or more edges from every chain is kept as it is, with its index (a -2 stays -2).
4. The sum. Every valid cross field has indices summing to 4 times the Euler characteristic (the bracket is genus two:
   the sum is -8). The plain field's poles satisfy it, so the list drifts only where the rule replaced poles: the
   stats line prints the sum against 4 chi, and when they differ the list is balanced in this order: first the chain
   side whose turning rounded hardest in the needed direction gets one cone more or fewer (the rounding is the only
   soft step of the rule), then a free pole of the wrong sign nearest to a chain is dropped. Each balancing step is
   printed; a list that cannot be balanced stops the opt-in path with a plain message.

**The solve.** Let x_e be the rotation the field makes across edge e beyond parallel transport (metriko's effort over
four), oriented from face 0 to face 1, and x0 the plain field's values. Constraints, all linear in x:
- one per vertex: the signed sum of x around the vertex equals the plain field's sum plus (2 pi / 4) times (the
  prescribed index minus the plain field's index there). Where the index is unchanged the row asks for nothing new;
- one per handle (two per genus): the signed sum of x around a non-contractible loop equals the plain field's sum
  (the loops from a tree-cotree decomposition: a spanning tree of the vertices, a spanning tree of the faces over the
  edges the first did not use, the edges in neither close one loop each through the face tree);
- alignment, see below.
Minimise the sum of (x - x0) squared under these rows: x = x0 + M^T (M M^T + eps I)^-1 (b - M x0), one sparse
factorisation of a matrix the size of the vertex count plus a few. The correction is a harmonic field with sources
at the cones that move (a dipole from the parked vertex to the chain vertex), decaying away from them; the
curvature guidance, the annealing's work and the alignment the plain field had everywhere else are kept, because
where the rows are already satisfied the correction is zero. eps is tiny and only there for redundant rows (a vertex
whose faces are all pinned has its row implied by the alignment rows); the residual of every row is printed.
Then the field is rebuilt from one face by walking the faces: the cross on the far face is the near face's cross
carried across the edge by the connection and turned by x_e; the mismatch on every edge not in the walk is printed
(zero when the connection is flat, as it must be); then `compute_principal_matching` reads the indices back and
every prescribed vertex is checked (landed or missed). The one rule the rebuild needs: |x_e| under 45 degrees on
every edge, or the matching reads the complement and the index flips; the largest |x_e| and the count over 40
degrees are printed.

**How feature alignment enters, and why as rows.** Both faces of every chain edge, the corner halos and the rim halo
are pinned to a direction already (the plain field's pull C). A flat connection with cones only cannot follow a
curved chain: between two cones the field is parallel, so on a flat plate it is constant, and a constant field is
tangent to a circle at eight points, not along it; and rotating the solved field afterwards sets one global phase,
which cannot serve creases that run in different directions. So the alignment becomes rows: for every edge whose two
faces are both pinned, x_e is fixed to the value that carries one pinned direction exactly onto the other (the
representative nearest the plain field's x0_e); and for every connected band of pinned faces beyond the first, one
row along a face-tree path to the first band fixes the band's phase (the plain field's sum along that path), since
the edge rows alone leave each band free to turn as a whole. At every chosen cone site the pins on the cone side's
faces around that vertex are released (the extra quarter turn must spread over several edges to stay under 45
degrees; with three faces released it spreads over four edges, about 24 degrees each; the other side stays pinned,
so the chain is held through the vertex). The B3 layout treats a pole on a chain vertex as a fixed junction node and
splits the chain there, so a released site is a corner to the layout, which is what the four poles on Exoside's ring
are.

**Where it plugs in.** `run_base`, right after the plain guided field and the zero-pole rule (and after F2's own block,
which stays as it is): the new block replaces `rawf`'s compressed values and field, recomputes the matching, and
everything downstream reads it unchanged: the F1 pole counts, the seam, the cut mesh, the combed and extrinsic fields,
the sizing field, the layout. Flag `--prescribed-cones` through the CLI and the base-pass child like `--loop-cones`;
default OFF until the gate passes; the default path must stay byte-identical to 492fa27's suite.

**What is measured** (the bracket's base pass with every crease under `QUADRE_DEBUG_LAYOUT=1 QUADRE_DEBUG_CORNERS=1`,
then the symmetric Chibi with `--symmetry y`, then the suite): the cone list's sum against 4 chi; the rows' residual;
the largest |x_e|; poles before and after; prescribed cones landed or missed; poles on chain vertices against parked
(the parked-pole print); opposite-sign pairs within three edges; the layout with every crease in (the retry or not,
the regions that are not quads); the suite's rows against `engine_f1/suite_f1` and Exoside; the symmetric Chibi's
rim (lays out or not) and its seam.

**Gate F2 (from the plan):** the bracket with every crease lays out without the retry and its base ring's four cones
sit ON the ring; the symmetric Chibi's rim lays out and its seam crosses square; the Chibi, bucket and armor rows not
worse than F1's within noise. Pass: pictures one mesh per image, described before judged, and a blind sheet of the
symmetric Chibi (engine with cones, engine plain, Exoside symmetric) in `AB_<today>/ENGINE_F2B_BLIND/`, the key sealed;
the flag on by default only then. Fail: stop there, the code stays opt-in, the notes say what moved and what did not.

**Commits planned (one change each, the suite before and after):** (1) F2's chain-cone chooser factored into a
function both blocks call, F2's bracket report byte-identical; (2) the cone list and its report behind the flag, the
field untouched; (3) the generators and the constraint rows with a self-check on the plain field (every residual
zero when nothing moves); (4) the solve and the rebuild, cones only, measured; (5) the alignment rows and the released
sites, measured; then the suite and the symmetric Chibi.

## 2. As it went (22:00 to 23:05; the bracket's first pass with every crease under `QUADRE_DEBUG_LAYOUT=1`, runs in `ab_harness/work/engine_f2b/`)

**Step 1 (08738a0), the chooser factored out of F2.** F2's bracket report and result byte-identical (`refactor_t3`, `refactor_default`).

**Step 2 (669d62e), the cone list.** The first list, by F2's per-side turning rule, came out 5 cones too negative and needed
three rounding changes and three dropped poles to reach 4 chi (`list_bracket`). Printing each chain's geometry and its
cumulative turning showed why (`list_bracket3`): the bracket's top face at z = 6.9 is a trefoil pocket whose outline,
chain 19 (206 vertices), is three circular arcs meeting at cusps; at each cusp the wall side turns about -170 degrees
and the plate side about +125 in one vertex, and the corner rule had let the chain run through (surface angles 381 to
397, not a clean cone). The per-side rule reads a cusp as two cones on the wall side and one deficit on the plate side,
and reads the two L-shaped creases (chains 0 and 3, +90 on one side, -86 on the other) as a +1 / -1 pair each, which
the plain field never has. A cone belongs to a vertex, not to a side: the chain's cones come from the sum of both sides'
turning, its angle defect (a hole's rim -360 + 4; the boss top's rim +360 + 3; an L +4; chain 19 -941 = -10.5, 10
cones, exactly the net count of the plain field's poles along it). With that rule, the budgets claiming the plain
field's poles within five edges of a chain, and the plain field's own on-chain poles kept as sites first, the bracket's
list is 40 cones summing to -8 = 4 chi with no balancing step at all: 16 corners (+8), 10 on chain 19, 4 on each hole
rim, 4 on the boss top's rim (23 chain cones, -15), one free pole kept, 23 of the plain field's 42 poles claimed, one
dislocation pair on the chain cancelled, 16 replaced by their corners (`list_bracket5`, `list_bracket6`).

**Step 3 (f64a694), the rows.** 35,903 vertex rows, 4 handle loops (chi = -2, as predicted), the trees 35,902 + 71,809 + 4
= 107,715 edges; on the plain field metriko's indices come back to 4e-14 and every loop holonomy is a whole number of
quarter turns to 7e-15. Written relative to the plain field's own edge rotations, so the plain field satisfies every
row when nothing moves.

**Step 4 (094fdb9), the solve, cones only.** Residual 7e-8, closure 0.01 degrees (a flat connection), 40 of 40 prescribed
cones landed, poles 42 to 42, and the parked-pole list fell from nine to one: the four cones beside the trefoil
outline now sit ON it (`solve_bracket_noalign`). Without alignment the field drifts between the cones and the layout
fails at 98 places (F1: 51), as the design note said it would. Two stray poles where an edge hit exactly 45 degrees.

**Step 5, the alignment, nine attempts.** The pinned faces (both faces of every chain edge, the halos) form 979 bands,
one or two faces each, because the pull leaves every chain vertex's middle faces free.
1. Alignment rows with the plain field's representatives plus 978 band-connecting path rows with the plain field's
   sums: residual 0.22 rad, closure 22 degrees, poles 83 (`solve_bracket_align2`). A row's right-hand side is only
   known up to a quarter turn, and every path that a moving cone crosses is off by exactly one.
2. Two passes (the pockets within two edges of a changed vertex relaxed first, then the rows added with representatives
   nearest the first solution): second pass residual 0.22 again, largest edge rotation 59 degrees (`solve_bracket_align3`).
   Isolated: the path rows alone are consistent (variant A, 5e-7) but squeeze 73 degrees onto single edges; the pocket
   alignment rows alone (variant B) land all 40 cones with no stray pole but are inconsistent (0.22): a representative of
   90 degrees on one edge plants a cone pair.
3. The squeeze itself (`solve_bracket_own`, variants F, G, H): at a site the whole quarter turn went through the two wall
   rungs (43 + 47 degrees) and nothing through the four released plate edges, because every neighbouring ring vertex is
   still fenced and spreading along the plate costs more than leaking into the open wall. Releasing both sides, a wider
   and cheaper pocket, or the cone side along the chain made it worse (58 to 87 degrees): the stray poles then sat at
   ordinary chain vertices with +45 / -45 / -45 / +43 on their rungs, a quarter-turn sheet between the plate side and the
   wall side slipping through the fence's gaps, half of it on every free middle face.
4. The fence closed (each chain vertex's middle faces pinned to the chain's tangent, in a copy of C for the rows, so each
   chain side is one band), no path rows, one pass with the plain field's representatives: consistent except around the
   old pole positions, where the plain field's rotation is mid-cone and rounds to a quarter turn (`solve_bracket_fence`,
   residual 0.26). Representatives nearest zero instead: residual 0.022 (1.3 degrees spread over 89 vertices and 109
   edges), 40 of 40 landed, no stray pole, parked poles none, the layout failed at 58 places (`solve_bracket_fence2`).
   With the own-pole bookkeeping fixed and the cone side alone released: failed at 49 places against F1's 51, poles 50
   (`solve_bracket_fence3`). The remaining 1.3 degrees were pins that disagree: the chain's tangent against a corner
   halo's crease at the cusps and the wall junctions, 30 to 38 degrees apart.
5. Those conflicts left free (31 edges) and the fence kept out of the halos: residual 2.6e-7, closure 0.02 degrees, 39 of
   40 landed, 5 stray poles, largest edge rotation 101 degrees on a released fan, the layout failed at 58 places
   (`solve_bracket_fence4`). This is the state committed as step 5.

## 3. The gate: NOT PASSED

**The default path is unchanged:** the suite without the flag (`engine_f2b/suite_default`) is byte-identical to F1's
`engine_f1/suite_f1` on all four shapes, so the engine's results are exactly what they were at 492fa27.

**The bracket with every crease:** the first pass fails at 58 places (F1: 51) with 20 regions that are not quads, and
they sit AT the new sites (three-sided regions bounded by two adjacent ring cones); the retry with 15 chains, which
succeeds under F1, now fails too ("collapse thalf"), so the engine falls back to a layout with no hard edges at all.
The base ring's four cones DO sit on the ring (the parked-pole list is empty), so the gate's first clause is met and
its second (lays out without the retry) is not. Best of the nine attempts: 49 failures (`solve_bracket_fence3`), with
inconsistent rows.

**Correction, 2026-11-09 night (the audit, `QUADRE_STRATEGY_AUDIT_2026-11-09.md` sections 3.1 and 3.2):** the Chibi's mirror plane is x = -2.692 in the bench's world space, not y = 0. Measured on the 150K reference, the shape against its own mirror image: about x = -2.692 the gap is 0.005 at the median (0.010 for the worst tenth); about y = 0 it is 0.017 (0.086 for the worst tenth, a quad edge and a half). Exoside's and shipped Quadre's symmetric Chibi results are exactly mirrored about x = -2.692. Every `--symmetry y` run on the Chibi therefore cut it front from back, and what those runs showed (the detail lost, the chevrons, the rim's turns, the pinch points) is not evidence about mirror symmetry. On the true plane the cap still fails (2 regions), and the whole shape with the plane marked as a line lays out on the first pass.

**The symmetric Chibi (`--symmetry y --prescribed-cones`, `engine_f2b/chibi_sym_f2b`):** the rim (714 vertices) reads an
angle defect of 393 degrees (cap side 360, shape side 33) = four +1 cones on the rim; the list has 44 cones summing to
8 = 4 chi (five of the plain field's -1 poles sit ON the rim and stay, three +1 beside it claimed, seven moved onto it);
the solve is inconsistent on the capped half (residual 0.1 rad, largest edge rotation 216 degrees, closure 45, poles 44
to 62, 20 stray) and the first pass fails as before ("orientation should be ccw"), the fallback without the rim as under
F1: 7,950 quads, the same result as F1's (`chibi_sym_f1`). The rim does not lay out; the seam is as it was.

**The suite with the flag** (`engine_f2b/suite_f2b`, F1's rows from `engine_f1/suite_f1`, Exoside's from the plan):

| shape | setting | quads | poles | loops (deg) | corners (deg) | detail lost |
|---|---|---|---|---|---|---|
| Chibi | F1 (default) | 6,128 | 48 | 9.8 | 2.0 | 0.50 |
| Chibi | F2b | 6,128 | 48 | 9.8 | 2.0 | 0.50 |
| Chibi | Exoside | 5,956 | 79 | 7.0 | 7.2 | 0.27 |
| bucket | F1 (default) | 5,651 | 14 | 19.1 | 2.8 | 0.29 |
| bucket | F2b | 5,651 | 14 | 19.1 | 2.8 | 0.29 |
| bucket | Exoside | | | 10.2 | | close |
| Goblin Armor | F1 (default) | 13,707 | 122 | 12.1 | 4.2 | 1.91 |
| Goblin Armor | F2b | 13,707 | 122 | 12.1 | 4.2 | 1.91 |
| Goblin Armor | Exoside | | 209 | 7.6 | 6.3 | 0.54 |
| bracket | F1 (default, the retry pass) | 9,727 | 40 | 12.1 | 2.5 | 1.27 |
| bracket | F2b (the fallback without hard edges) | 8,214 | 40 | 12.7 | 3.0 | 3.50 |
| bracket | Exoside | 10,298 | 42 | 12.9 | 6.7 | 0.90 |

The three sculpts have no hard edge at the default 30 degrees, so their cone list is the plain field's poles exactly
and the solve returns the plain field (residual 0, closure 4e-14 degrees, every row of the ruler the same but one
noise digit on the armor). The bracket is worse than F1 because the hard edges fall away entirely.

**What was learned (for the next design):**
1. The cone list is right and simple: a chain's cones come from its angle defect (both sides' turning summed per vertex,
   at equal shares of the cumulative sum), corners by their angle, and the plain field's poles claimed by the chains'
   budgets within five edges. On the bracket it reproduces the plain field's own net count on every chain and sums to 4
   chi with no balancing. F2's per-side turning rule is wrong where the two sides disagree in sign (an L bend, a cusp).
2. The F2 notes' point 3 is confirmed: a solve that takes the cone set as its input moves the cones. Relative to the plain
   field, with the vertex and handle rows alone, the trivial connection is exact (residual 1e-7, closure 0.01 degrees)
   and every one of the 40 prescribed cones lands on its chain vertex; nothing is parked beside a chain any more.
3. Feature alignment together with prescribed cones is an integer problem, not a linear one. Every alignment row is
   known only up to a quarter turn, and the quarter turns must be chosen coherently with the cones: the plain field's
   choice is wrong by one on every row a moving cone crosses, the first pass's choice is incoherent across the hundreds
   of one-face bands, and the nearest-zero choice needs the fence closed and still meets pins that disagree by 30 to 38
   degrees at the cusps and the wall junctions. These are the period jumps of mixed-integer quadrangulation (Bommes 2009,
   in the plan's sources); CoMISo rounds them greedily and re-solves. Picking them by rounding once does not work.
4. The quarter turn has to pass through the pole vertex's edges, and on a fenced chain vertex it reaches 45 to 101
   degrees on single edges, which the principal matching reads as the complement, so the cone is read elsewhere. The
   plain field parks its cones one edge off for this reason: that is the nearest vertex with enough free edges.
5. Cones on the ring are necessary, not sufficient: with every cone where asked and a consistent field, the layout still
   fails at the sites. The T-mesh regions between two adjacent ring cones come out three-sided, so the B3 layout's
   treatment of a pole on a chain vertex (the ports it shoots) is the other half of the problem and was never exercised
   before, since no field had put a pole there.

**The honest next step.** Two routes, David's call: (a) the plan's fallback, feature lines as patch boundaries in
QuadWild's manner, where the field needs no cones on the chains at all (weeks, not sessions); or (b) the field route
continued as a real mixed-integer solve (the period jumps of the alignment rows and the cones together, greedy rounding
with re-solves, plus the layout's pole-on-chain ports), a session of its own and a risk of more. The cheap third thing,
if the field route is dropped: the cone list and the connection solve stay useful as diagnostics (the chain's angle
defect against the plain field's poles says at a glance where a field is wrong). The default stays F1's; nothing of
F2b runs unless `--prescribed-cones` is given.

## 4. Records

Engine repo `SOFTWARE/QUADRE_ENGINE`: 08738a0 (step 1, the chooser factored out), 669d62e (step 2, the cone list),
f64a694 (step 3, the rows), 094fdb9 (step 4, the solve, cones only), 6b7b65a (step 5, the alignment rows), 14f1617 (README
item 13 and the Not yet line). Runs under `ab_harness/work/engine_f2b/`: `refactor_*` (byte-identity), `list_bracket*` (the cone list's
six forms), `rows_bracket*`, `solve_bracket_noalign` (step 4), `solve_bracket_align*`, `solve_bracket_var[A-H]`,
`solve_bracket_own`, `solve_bracket_resid`, `solve_bracket_fence*` (the nine alignment attempts), `suite_f2b`,
`suite_default` (byte-identical to `engine_f1/suite_f1`), `chibi_sym_f2b`. No pictures, no sheet (the gate rule).
Nothing installed in David's Blender, submodules untouched, nothing deleted. Handoff `SESSION_HANDOFF_2026-11-08.md`,
memory `project_quadre_engine2.md` (F2B block), TASKS.md, README item 13, the side-session note.
