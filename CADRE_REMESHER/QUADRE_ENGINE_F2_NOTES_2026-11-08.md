# The Quadre engine, F2 of the field plan: cones on feature loops by design (2026-11-08, Sun, iMac Davids-iMac, Fable 5.1; David's go relayed at 11:09; the loop of F1 stays on by his decision, judged by his eye after F2)

Plan: `QUADRE_ENGINE_FIELD_PLAN_2026-11-07.md` F2. F1's finding that this builds on: `QUADRE_ENGINE_F1_NOTES_2026-11-08.md` section 5.
Repo before: 8955ae0. Budget warning from David: records at every step, a commit at every working point.

## 1. Design note (written before the code, 11:09)

**The problem, restated from F1.** A closed feature loop (the bracket's base ring, the symmetry rim) is pulled to its own
direction on both faces of every loop edge. A field aligned to a curve that turns, turns with it, continuously; an
integer cone cannot sit on such a vertex, so the cones the region needs land one edge off the loop, and the layout gets
regions with three corners there. Smoothing (F1) cannot move an integer across pinned faces. So the cones must be put
on the loop on purpose, at chosen vertices, by the field itself.

**1. How many, from the turning.** For loop L and side S, the turning on that side is T_S = the sum over the loop's
vertices of (pi minus the angle the side-S faces make at that vertex), the discrete geodesic curvature of the loop seen
from side S. The cones side S needs on the loop: n_S = round(T_S / 90 degrees), each of index sign(T_S). Expected: the
base ring, plate side -360 degrees = four -1 cones (the plate outside a circle turns a full turn the wrong way), wall
side 0 (a circle around a cylinder is a geodesic on the wall); the symmetry rim, cap side +360 = four +1 (a flat disc),
shape side about 0 (the mirror section of a symmetric shape is a geodesic). Both are printed before anything else runs,
and the rule is trusted only if they read so.

**2. Where.** The cumulative turning along the loop crosses equal shares (every T_S / n_S); each cone at the vertex
where a share is crossed. The phase (which vertex is the first) is free for a circle, so it is anchored by the field:
after the plain guided solve, each loop vertex gets a mismatch, the angle (mod 90) between the loop's tangent there
and the field's cross on the faces three edges away on side S (outside the pulled band); the anchor is the vertex with
the smallest mismatch, the others follow at equal turning shares from it, each snapped to the least-mismatched vertex
within a quarter share. For the ring this puts the four cones where the plate's grid lines are tangent to it.

**3. How the field puts the cone there: the cone template, weighed against a window.** The index of a vertex is decided
by the field on the faces around it alone. So at a chosen vertex v, on the cone's side, the faces around v get the
directions an ideal cone of index s has there: in the vertex's own unfolded frame (metriko keeps each half-edge's angle
around its vertex), the cross angle goes from the loop's tangent at the outgoing edge to the tangent at the incoming
edge by a total rotation of (the small turn the loop makes at v) + s x 90 degrees, spread evenly over the side's faces;
the other side keeps the loop's direction. Those faces join the pull with its full weight; the field then has index s
at v whatever the rest does, and the loop's total index on that side is satisfied, so no cone is needed beside the
loop. This is the corner halo's idea (the sectors around a box corner pinned to their creases) for a vertex where the
turning is chosen rather than given by a crease. The window (option a: lift the pull around v and let the field choose)
is kept as the comparison in the first measurement if the template misses; the corner route (option c) is already
there: B3 makes every pole on a chain vertex a fixed junction node and splits the chain at it, and loops with a pole on
them get no seeds, so the layout treats a placed cone as it treats a box corner. The clean-cone corner rule in
`feature_chains.h` is not involved (the cones are not corners by angle and are not meant to be).

**What is deliberately not in F2's first step:** the shape side of the symmetry rim. Its turning is about zero, so the
rule places nothing there; yet the Chibi's field parks a -1 one edge off the rim on the shape side (its own cone,
pushed off the plane by the pull). If the bracket passes and the rim still fails on that pole, the next step is to adopt
such a pole: a template of its index at the nearest rim vertex (one edge away only), a second commit.

**Order in the base pass.** Chains built, pull C built, the guided field solved once (F1's loop inside) as now; then for
every closed chain: the two turnings printed, the cones chosen, the templates written into C; the field solved again
with the templates; the matching, the pole counts (the placed cones are checked: index wanted against index found,
printed), the layout as before. Switch: `--no-loop-cones` (default on). Measured first on the bracket's base pass with
`QUADRE_DEBUG_LAYOUT=1 QUADRE_DEBUG_CORNERS=1` (the parked poles, the regions that are not quads, the retry or not),
then the symmetric Chibi, then the suite.

**Gate F2 (from the plan):** the bracket with every crease lays out without the retry and its base ring holds as a grid
line with its four poles on it; the symmetric Chibi's rim lays out and its seam crosses square; the Chibi, bucket and
armor rows not worse than F1's. Pass: pictures described before judged and one blind sheet of the symmetric Chibi
(engine F2 symmetric, engine plain suite_b6, Exoside symmetric), the key sealed. Fail: where, with the diagnostics, stop.

## 2. As it went

**Attempt 1 (10:20, the bracket's base pass, run `ab_harness/work/engine_f2/bracket_t1`).** Question 1 answered as
predicted: the three closed loops of the bracket read "loop 28 side 0: 64 vertices, turning -360 deg = 4 cones of index
-1; side 1: turning 4 deg = 0", the same for loop 29, and "loop 30 side 0: 128 vertices, turning 360 deg = 4 cones of
index 1; side 1: 3 deg = 0". Templates on 36 faces; 11 of the 12 cones landed with the index wanted, one missed (v835
wants 1 got 0). The layout: worse, not better (failed at 61 places against 51, 18 regions that are not quads, 19 chains
dropped), and the first pass's field had 54 poles against 42, 10 opposite-sign pairs within three edges against 2, 45
poles within two edges of a feature against 29. Two reasons, both in the diagnostics:
1. The four poles that break the layout (v574, v579, v4218, v4220, one edge off the base ring at the plate's top) are not
   on a closed loop: the base ring is cut by its saddle corners into open chains, and the rule only looked at loops.
2. The template adds a cone but does not remove the field's own cone nearby (a pole already on or beside the loop stays,
   pinned by the band, and the field balances the new cone with an opposite one: the pair v1582 / v23186 at the cap rim
   beside the missed cone). The miss itself: a vertex with two faces on the cone's side asks for a 45 degree step
   between them, which the matching cannot resolve.
Design answer: (a) the turning rule applies to the interior of open chains too (centred shares along the chain; the
corners keep their own cones); (b) a candidate vertex needs at least three faces on the cone's side; (c) in each share's
window the site is, in order, a vertex that already carries a pole of the wanted index, then one with such a pole one
edge off on that side, then the least mismatch: the template then locks an existing cone in instead of adding one.

**Attempt 2 (10:55, `engine_f2/bracket_t2`): open chains, the 3-face minimum, existing poles preferred.** Worse again:
first pass 75 poles, 35 opposite-sign pairs within three edges, 68 within two edges of a feature, 20 regions that are
not quads, failed at 58 places. New in the diagnostics: chains that bend on a flat region read "+90 deg on side 0, -86 on
side 1" (chains 0 and 3, about 33 vertices each), so the rule asked for a +1 on one side and a -1 on the other, and
placed them at the same vertex (v13092 twice): a pair that cancels. The breaking poles v574 and v4220 were still parked.

**Attempt 3 (11:15, `engine_f2/bracket_t3`): the same with a cross-side clash check.** 30 sites, templates on 105 faces,
28 landed, 2 missed; the field: 77 poles, 38 pairs, 70 within two edges, 21 bad regions, failed at 61 places; v574 and
v4220 still parked. **The window (option a, `QUADRE_LOOP_CONE_WINDOW=2`, `engine_f2/bracket_w2`):** the pull cleared on
266 faces around the same 30 sites; 1 cone landed, 29 did not (the field's 40 poles stayed exactly where they were, 0
pairs), and the freed band lost its alignment: 19 bad regions, failed at 76 places, 20 of 35 chains dropped on the
retry. **The default path (`engine_f2/bracket_default`) is byte-identical to F1's suite result** (9,727 quads).

## 3. The gate (11:20): NOT PASSED on the bracket; the symmetric Chibi and the suite not run

The bracket with every crease retries in every F2 setting (template 61 places, template with the clash check 61, the
window 76; F1 alone 51), and the base ring's cones (v574, v4220 and their mirrors) are parked one edge off the ring in
every setting. The rule says stop here: no Chibi, no suite, no pictures, no sheet. The code is committed opt-in
(`--loop-cones`, repo 0a16ba4), so the engine's results are unchanged and the turning diagnostic stays available.

**What was learned, for the next design (the finding of the day):**
1. Question 1 is settled: the turning rule reads the cones a loop needs exactly (rings -360 and 4 degrees, the cap +360
   and 3, bending chains +90 and -86), on loops and on open chains alike.
2. Question 3 is answered in the negative for both mechanisms tried. A template adds a cone where it is written, but it
   does not remove the field's own cone nearby: the solve is linear (plus the mild anneal), and the pinned band between
   the two keeps the old cone from merging into the new one, so the field balances every template with an opposite
   cone and the pole count climbs (42 to 54 to 77 as more templates were written). Freeing the band (the window) does
   not draw the cone in either: the field's cones stay exactly where the smooth solve put them, and the band loses its
   alignment for nothing.
3. So the field cannot be talked into moving a cone by local boundary data, pinned or freed. What moves cones is a
   solve that takes the cone set as its input: the trivial-connection field (Crane 2010, listed in the plan's sources):
   prescribe every cone (the chain cones by the turning rule, the corners by their angle, the sculpt's remaining cones
   where the plain field has them, each parked pole moved onto its chain vertex), then solve for the smoothest field
   with exactly those cones (a sparse least-squares on the edge rotations with one constraint per vertex and one per
   non-contractible loop), and align it to the features afterwards by the matching. Nothing about it is in metriko; it
   is a session of its own, and it is the honest next step if David wants the field route to continue. The fallback in
   the plan (feature lines as patch boundaries, QuadWild's manner) remains the other route.
4. Smaller facts: a cone site needs three faces on its side (two faces give a 45 degree step the matching cannot
   resolve); the bracket's base ring is not a loop in the chain set (the saddle corners cut it into arcs), so any loop
   rule must cover open chains; chains that bend on a flat region need a +1 and a -1 on opposite sides at different
   vertices.

**Records:** engine repo 0a16ba4 (F2 opt-in) on 8955ae0 (README) on 2acd10b (F1). Runs `ab_harness/work/engine_f2/`
(bracket_t1, bracket_t2, bracket_t3, bracket_w2, bracket_default). Handoff `SESSION_HANDOFF_2026-11-08.md`, memory
`project_quadre_engine2.md` (F2 block), TASKS.md, README item 12, the side-session note.
