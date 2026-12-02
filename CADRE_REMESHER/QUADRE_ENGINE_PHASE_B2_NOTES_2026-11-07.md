# The Quadre engine, Phase B2 notes: the bracket's crease, the crest finder, symmetry (2026-11-07, iMac, Fable)

Started 07:55 on David's go: "Okay, let's go ahead with our next steps." Read back as the three steps in order (the
bracket's crease finder, the crest finder for the armor's fillet rims, symmetry by the capped half), symmetry included;
his reply: "Yes, sorry, that's correct." Rules as yesterday: a design note before each piece of code, one change per
commit, `bench/suite_a1.sh` before and after each, pictures described before judged, nothing installed in his Blender.
The "before" for step 1 is yesterday's `suite_b6` (the binary is unchanged since 08daa89).

## 1. Step 1, the bracket's crease: design note (written before the code, 08:05)

What is wrong, measured (Phase B notes section 9): the finder marks 526 input edges over 30 degrees on the bracket and
the chain builder drops 301 of them (225 with a loose end, 76 in short chains). The input's creases are wrapped in bands
of sliver triangles: 70 percent of its faces are under 1 percent of the mean area, the cylinder's base ring sits in a
band 0.001 wide. So the marked edges form loops with gaps and spurs; a loop with a gap is two open chains with loose
ends, and the rules drop those. The base ring lost all 78 of its marked edges that way, and that is the crease David saw
go soft.

The fix, two small changes, one commit each:
- **B7a, a sliver sweep before the angle test** (the S1 tool `isotropic_remesh`): collapse every input edge shorter
  than eps, and the shortest edge of every face whose height is under eps, repeated until nothing collapses, then the
  angle test as before. eps = a tenth of the working mesh's target edge (0.0033 on the bracket, 4 percent of a quad
  edge: below anything the result can show). Simulated in Python on the bracket first: 2,604 faces to 784, the base
  ring's edges then measure 90 degrees, 394 edges marked, and no vertex of the marked set has a loose end (before:
  dozens). The sculpts have no edges that short, so the sweep should touch nothing there (the suite says).
- **B7b, the chain rule** (`feature_chains.h`): a chain that runs corner to corner is kept whatever its length; only
  chains with a loose end, and closed loops shorter than min_len, are dropped. Reason: at a junction the short link
  between two corners is part of the network; dropping it gives its neighbours loose ends, and the next pass eats
  them too (a cascade).

Dropped from the plan: the crease snap (Phase B notes 8.3). Measured this morning on the engine's bracket: all 40 quad
vertices near the cylinder's top rim lie within 0.002 of the exact rim circle (Exoside's 42 the same), so a vertex on a
FOUND crease already sits on the input's crease; the missing creases were the whole problem.

Expected after B7a + B7b: the base ring and the recess rims become chains (arcs between junctions where the cylinder
wall meets the recesses), the base crisp in the pictures, detail lost under 2.22 (Exoside 0.90), the Chibi and the
bucket unchanged, the armor unchanged (its rims are fillets, no slivers).

## 2. Step 1 as it went (08:00 to 09:00, nothing committed yet; every number below measured this morning)

Written at 09:00 as a checkpoint (the clock, not a guess), before the next attempt. The engine binary in `build/` carries all of the below; the
source is uncommitted in `SOFTWARE/QUADRE_ENGINE`.

**B7a, the sliver sweep (built, changed once).** The first rule (collapse edges shorter than a tenth of the working
edge, and the shortest edge of every face thinner than that) melted the bracket's bands (2,604 faces to 768, the base
ring found, 98 feature edges on it) but also collapsed thousands of the sculpt references' thin-but-sound triangles
(the Chibi 150,000 to 145,766 faces, the armor to 126,766), which changed their results (the Chibi's detail lost 0.51 to
0.56, the armor's count 14,042 to 13,731). Measured on all four references: the share of faces with a shortest edge
under 3 percent of the area-mean edge is 67 percent on the bracket and 0.00 percent on the three sculpts, so the rule
is now "edges shorter than 3 percent of the input's own area-mean edge", no height rule: the bracket's bands still melt
(2,604 to 828 faces, 421 edges marked, no loose end, 22 corners), the sculpts are untouched. On the bracket the S1
remesh also runs in 5 s instead of 16.

**The first full suite with the sweep (`work/engine_b2/suite_b7a`, the first rule) told two things.** The ruler crashed
because a previous shell command had left the working directory inside `CADRE_REMESHER/quadre/`, whose `operator.py`
shadows Python's own `operator` module (never run the harness from there; rerun from a safe folder it was fine). And the
bracket's number got WORSE (detail lost 4.33 against 2.22) because the layout with the new chains failed ("no loop
through thalf 2") and the engine fell back to the no-features path, the soap bar. The rest of the morning is that
failure, taken apart with the base pass run on its own (`quadre_engine --base-pass <working mesh> ... <features file>`,
25 s a run) and subsets of the feature file.

**What was found, in order (each a fact from a run):**
1. Yesterday's own crease set (matched by position) on the swept working mesh also failed ("collapse thalf error"),
   so the new mesh exposed a latent bug, not the new chains. A per-node check showed every node well formed; the
   T-mesh showed a "tquad" whose boundary ran around its four sides three times: the T-mesh walk had stitched three
   regions into one. Cause: metriko sorts the arcs at a node by their uv direction within each face (cross product),
   which is undefined for the two halves of a chain at a node on that chain (antiparallel). **B7c (built): every node
   that carries a feature arc is re-sorted by the unfolded surface angle of its arcs** (the fan of faces around a
   vertex unfolded flat; an edge node's two faces as 0 to 180 and 180 to 360), no uv involved. Checked against
   metriko's order on the pole nodes, where its order is sound: 104 of 104 the same cyclic order. With this, yesterday's
   set passes on the swept mesh, and the unswept pair still passes unchanged. The two-face registration of split
   halves from B3 stays (the same-face variant fails on both meshes).
2. With all chains, the corners (the engine now reports each corner's surface angle, the cone it needs and the field's
   index there): the bracket's twelve box corners read 270 degrees, index +1, right; its four saddle corners (a
   pocket's corner at the plate level, three creases meeting concavely) read 450 degrees and need -1; two of them had
   -2, and one near-flat corner (a kink in the base ring, 391 degrees) had -1. The surplus poles are the base ring's
   own (a cylinder on a plate needs four -1 poles at its base), parked on the nearby corners.
3. **Shifting the matching integers to move a pole does not help** (tried, removed): the corner's bookkeeping reads
   right, but the field's directions still turn the wrong amount there and the map folds anyway (the same triangle
   regions). The field itself must be right.
4. **B7d (built): corner halos.** The faces within three rings of a corner that no crease pulls yet are pulled to the
   direction of the corner's nearest crease edge, restricted to crease edges that lie in the face's plane (a crease of
   another patch seen edge-on, the other wall's rim or the vertical crease on the plate, projects to nothing and gave
   random directions on the first try, which made things worse). With the guard every corner of the bracket gets its
   cone from the field itself (22 of 22). The case without the base ring (all other chains in) then passes: ok, 115
   patches, the saddle corners with -1.
5. With the base ring in, the T-mesh still has regions with three sides, now at the ring's own poles: two sit on the
   ring, three sit ONE working-mesh edge off it, and each sends two tracks that both hit a nearby line (the ring runs
   up to 19 degrees off the uv axis there, 0.98 quads from straight over 17 vertices), which closes a triangle.
6. **B7e (built, switchable, currently harmful): the chain edges as exact isolines of the first map**, through the
   parametrization's own constraint matrix (one row per chain edge: in the chart of one of its faces, the map
   coordinate perpendicular to the chain's direction is equal at both ends; 1,549 rows on the bracket, all chain
   edges within 18 degrees of the field's axis). It straightens every chain (62 stretches, 1 stray left, that one at a
   pole on the ring) but the first map then folds at five seeds: the saddle corner v101 and the ring's four -1 poles,
   with faces collapsed to lines in uv between a pole and the ring one edge away. The dense null space costs about 70 s
   on the bracket. Run with `QUADRE_NO_ISOLINES=1` to switch it off.
7. The case that passes (everything but the base ring) has chains straying up to 0.72 quads from straight and still
   lays out: deviation alone is not the problem; the ring's poles are. The ring's turning (the field turns 360
   degrees around the cylinder) is spread gradually over the plate by the linear field solver instead of being
   concentrated at four cones on the ring, and no local pull changes that.

**Also built this morning:** the failed base pass keeps its log beside the result (`<out>.base.failed.log`; the
fallback pass used to overwrite it), and four diagnostics under `QUADRE_DEBUG_LAYOUT=1` / `QUADRE_DEBUG_CORNERS=1`
(corners and their cones, per-node arc check, T-mesh region check, chain straightness and folded seed fans).

**Where this leaves the bracket at 09:00:** the layout with every crease still fails and falls back; the layout with
every crease but the base ring works. The next attempt (time-boxed): B7e plus the ring's off-ring poles snapped onto
the ring (a one-edge matching shift is harmless) plus ports tolerant of a slightly folded fan. If that does not
carry, the fallback plan is the vertex-level crease snap of notes 8.3 for the creases the layout cannot take, and the
layout keeps the creases it can.

## 3. Step 1 done (09:25): what was built, the suite, the eye, the gate

**Commits in `SOFTWARE/QUADRE_ENGINE`** (three, by file, because the pieces were developed interleaved on one failing
case; the suite ran at four points, the final one on the committed binary): c9b41cf B7a the sliver sweep + the input's
creases side file; 7fe7537 B7c the geometric node sort, B7d corner halos, B7e the isolines (opt-in), B7f the offending
vertices on failure, the diagnostics; 9f73ac8 B7f the targeted retry, B7g the crease snap, the flags, the failed-pass
log, README. Repo clean, submodules untouched, nothing installed in David's Blender.

**The sweep's final rule, after three tries:** an input edge shorter than 3 percent of the input's area-mean edge whose
smaller face is under 0.2 percent of the mean face area, collapsed until nothing collapses. Measured on the four
references: the bracket's short edges all have such a face (the largest 0.15 percent); the armor reference has exactly
one short edge, beside a fold, with 0.33 percent, and collapsing that single triangle shifted its whole result (13,475
quads, detail lost 1.91 against 1.85) for nothing; the Chibi and the bucket have none. A dihedral test ("only beside a
crease") left gaps in the bracket's bands (151 loose-end edges dropped, the layout lost) and was dropped.

**The suite (`work/engine_b2/suite_b7c`, reference = the 150K surfaces, 5,000 asked, curvature field, Adapt Quad Count
on), against Phase B's `suite_b6` and Exoside:**

| shape | quads | poles | loops (deg) | corners (deg) | detail lost | self-cross % | note |
|---|---|---|---|---|---|---|---|
| Chibi, B2 | 5,818 | 52 | 9.8 | 2.7 | 0.51 | 45.1 | byte-identical to Phase B |
| bucket, B2 | 4,874 | 32 | 18.3 | 3.6 | 0.32 | 62.7 | byte-identical |
| armor, B2 | 14,042 | 145 | 10.9 | 4.3 | 1.85 | 25.0 | byte-identical (Exoside 0.54) |
| bracket, Phase B (B6) | 8,432 | 40 | 11.3 | 3.1 | 2.22 | 5.3 | the sheet David ranked |
| **bracket, B2** | **9,340** | **40** | **12.0** | **4.1** | **1.32** | **21.4** | 14 chains laid out, 18 dropped on the retry, 712 vertices snapped onto 406 crease edges, 20 onto 24 corners; 43 s |
| bracket, Exoside 1.4 | 10,298 | 42 | 12.9 | 6.7 | 0.90 | | |
| bracket, Quadre 0.4.7 | 5,200 | 48 | 9.1 | 5.1 | 0.18 | | |

Along the way (same binary, the base pass alone): with the exact isolines on, the retry keeps 25 of 33 chains and the
bracket measures 1.51 at 98 s; without them 22 of 33 at 25 s (1.78 before the crease snap, 1.32 with it).

**The eye (`work/engine_b2/renders/bracket_b7c_*`, one mesh per image, 1,400 px, described before judged).**
Three-quarter: the block's edges one crisp line each, the box corners points; the top disc ringed with concentric
loops and spokes; the cylinder's wall straight columns and horizontal rings, and the columns now END on one clean line
where the wall meets the plate, with the plate's rows running away from it (the base close-up: a continuous dark line
along the front, a few uneven quads right at the base, one tall and one short near the centre, a small jog near the
right pocket); the pocket rims sharp lines; inside the pockets fans of wedge-shaped quads around the walls, uneven (the
layout had to drop the chains nearest the ring and the snap pulled the rows onto the rims); the front face and the
slanted end regular grids. Against Exoside's base (a tight ring of small quads along the base, uniform): ours has the
crisp line but a rougher first row. Against yesterday's engine B (the bevel David saw): the bevel is gone.

**Gate, step 1:** the crease David saw go soft is sharp (the pictures; 40 output vertices on the base crease line
against 10, and the ruler's detail lost 2.22 to 1.32). The bent-corner share rose (3.1 to 4.1 degrees mean) and the
pockets' interiors got rougher: his eye decides, on the new blind sheet
`CADRE_REMESHER/AB_2026-11-07/ENGINE_B2_BLIND/BLIND_B2_bracket.png` (A/B/C: engine B2, engine B, Exoside; shuffled by
a sealed draw, key `BLIND_B2_KEY.json`, not opened). The sculpts are untouched.

**Not done in step 1:** B7b (the chain rule for short corner-to-corner links; the layout works without it, 23 short
chains are still dropped on the bracket); a sparse null space for the isolines (the dense one costs 70 s); the base
ring as a layout chain (its four poles break the layout, see section 2; the snap carries it for now).

## 4. Step 2, the crest finder for fillet rims (S4c): design note (written before the code, 09:30)

The armor's rims are not hard edges at any scale (Phase B notes section 3): millimetre fillets, hard only at the quad
scale. The angle test cannot see them, and a coarser remesh does not help either (a crease that runs through faces
instead of along edges shows up as two parallel lines one face apart, the "jagged band" of yesterday). So the finder
reads the BEND at the quad scale, which the engine already measures for the sizing field: per face of the working
mesh the normal-cycle curvature tensor of its three edges (dihedral times length times direction), diffused over four
mean face areas, its larger eigenvalue the bend in degrees over one quad edge and its eigenvector the direction ACROSS
the fold. A fillet band at this scale is a bump of bend about a quad wide with a ridge along its middle.

The finder, on the working mesh after the first S1 pass (`src/crest_finder.h`, GPL; the bend from `quadre_base.h`):
1. per vertex, the bend as the mean of its faces' bends, the across direction from its most bent face;
2. a crest vertex is one with bend over the threshold (`--crest-bend DEG`, 45 to start; 0 = off, the default today)
   AND at least 15 percent more bend than both of its across-neighbours (the neighbours whose edge leaves along the
   across direction, one each way). The peak test is what keeps a tube from reading as a fold: on a tube the bend is
   the same across, so nothing peaks;
3. crest edges are the mesh edges between two crest vertices; a crest end with a crest vertex two edges away through
   vertices still above half the threshold is bridged to it (the ridge passes between vertices now and then);
4. the chains as everywhere else (`feature_chains.h`): loose ends and chains under four quad edges dropped, loops kept.
The crest edges are then marks for a SECOND S1 pass on the working mesh (the first pass's hard-edge chains come along
as marks too, the angle test off), so the crests become edges the remesh keeps, and everything from B2 on applies
unchanged: the field pull, our motorcycle graph, the held vertices, the targeted retry, the crease snap. The second
pass writes the crests as the creases file, so even a crest the layout cannot hold is crisped at the end.

Expected on the armor: rings around the chest dish, the shoulder discs and the plate rim found as crest loops; the
layout holds some and drops the pairs one triangle apart (the 8 mm wall's two rims; "adaptive triangles between close
features" stays undone); the crease snap moves the nearest row onto every crest; detail lost under 1.85 (Exoside
0.54). The Chibi, the bucket and the bracket run with crests off and stay byte-identical; with crests on they are
measured too, and David's eye decides the default.

**Order changed, 09:35, on David's words:** "we are not making an engine for remeshing these four or five or six
specific parts. It needs to be for a broad multitude of things, and a crest is pretty specific. So just be mindful that
we want this to be something that gives exercise quality results on all different types of morphologies." Read as: do
not sink hours into a piece tuned on the armor. The fold finder above stays a design note (an opt-in refinement, to be
measured on the corpus when it has a disk); symmetry, which every character needs, comes next. The design for it is
Phase B notes section 6 (the capped half).

**Correction, 2026-11-09 night (the audit, `QUADRE_STRATEGY_AUDIT_2026-11-09.md` sections 3.1 and 3.2):** the Chibi's mirror plane is x = -2.692 in the bench's world space, not y = 0. Measured on the 150K reference, the shape against its own mirror image: about x = -2.692 the gap is 0.005 at the median (0.010 for the worst tenth); about y = 0 it is 0.017 (0.086 for the worst tenth, a quad edge and a half). Exoside's and shipped Quadre's symmetric Chibi results are exactly mirrored about x = -2.692. Every `--symmetry y` run on the Chibi therefore cut it front from back, and what those runs showed (the detail lost, the chevrons, the rim's turns, the pinch points) is not evidence about mirror symmetry. On the true plane the cap still fails (2 regions), and the whole shape with the plane marked as a line lays out on the first pass.

## 5. Step 3, symmetry by the capped half: design note (written before the code, 09:45)

The route is Phase B notes section 6; what is decided here is how it sits in the engine, as a wrapper around the
pipeline that exists (`--symmetry x|y|z`, the mirror plane through that coordinate's zero, as the bench's results are
set up: the bracket and the armor mirror about x = 0, the Chibi about y = 0 in the bench's world space; measured, the
armor's mirror residual is 0.001, the Chibi's 0.018 at the median, a sculpt is never exact).
1. Cut: every input triangle the plane crosses is split along it (the crossing points on its edges, shared between
   neighbours), and the half on the positive side is kept, with its vertices on the plane put exactly on it.
2. Cap: the half's open rim (one loop or several, traced along its boundary edges) is filled with a flat disc each,
   the loop ear-clipped in the plane. A loop inside another loop (a hollow shell cut across both skins) is not
   handled today: it is noted, and the cap would be wrong there.
3. The capped half is the input of everything that exists: S1 with the rim edges as marks (they are known exactly,
   the angle test finds them anyway since the shape meets its cap at a right angle), the field pulled to them, the
   layout with the rim as a feature loop (so a row of quad edges lands on the plane, held in SLIM and in the
   relaxation), the targeted retry, the crease snap. The count asked of the half is half the ask, scaled up by the
   cap's share of the capped half's area, so the shape's half gets about half the quads.
4. The snap targets the half WITHOUT its cap (a shape vertex a hair from the plane must not be pulled onto the cap).
5. After the result: the quads with all four corners on the plane are the cap's and are dropped; the rest is
   mirrored (the copies with reversed winding), the vertices on the plane shared; closure is checked and reported
   (boundary edges 0 or the failure named).
Expected on the Chibi at 5,000: a result that is exactly symmetric, with the seam crossing square because the plane
is a grid line (what Exoside's symmetric Chibi shows and ours lacked at 20:20); the ruler against the full reference,
then David's eye on the neck and the chin on a blind sheet (engine symmetric, engine as before, Exoside symmetric).
Risks, as written yesterday: a pole landing a quad off the plane makes a mirror pair; a rim corner where the
silhouette turns sharply at the plane (B3 handles corners); several loops on a shape like the armor.

## 6. Step 3, symmetry: what was built, what it does, what is not right (09:45 to 10:25)

**Commits:** 850106f (the base: a turn is a corner only at a clean cone angle, within 20 degrees of a multiple of 90;
the rim halo; rim edges as an option) and 6612420 (`src/symmetry.h`, the engine's `--symmetry x|y|z` and `--plane`,
the S1 tool's marks read before the sweep and left alone by it, `--lock-boundary`; README). The four-shape suite
without symmetry is byte-identical to 9f73ac8 (`work/engine_b2/suite_sym_check`).

**What runs, measured on the Chibi at 5,000 with `--symmetry y` (its plane in the bench's world space; the bracket and
the armor mirror about x):** the cut (the +y half, 68,651 faces, one rim loop), S1 on the open half in 1.0 s, the rim
put on the plane and capped at the working edge (714 rim edges, 13,266 interior points, 27,244 cap faces, the capped
mesh closed), the rim as a feature loop with its halo (742 faces pulled either way), the layout, the snap onto the half
without its cap, the crease snap (227 vertices onto the rim), the cap's 2,137 quads dropped, the mirror (2,299 plane
vertices shared), the mirrored half snapped onto the whole input (6,579 vertices), closure checked. 32 s in all. The
result is exactly mirrored (median mirror residual 0.002 against the sculpt's own 0.018) and closed (2 non-manifold
edges remain where rows cross the plane irregularly).

**What is not right, and why:** the layout with the rim as a feature loop fails ("no loop through thalf", six places)
and the targeted retry cannot help (the rim is the only chain: dropping it is dropping the seam), so the engine falls
back to a layout without the rim: the rows meet the plane at an angle, and after the mirror they form chevrons across
the chest (`work/engine_b2/renders/chibi_sym_front.png`, described: the head's grid regular and exactly mirrored, the
eyes mirrored, an X of diagonal rows across the chest, the rows converging at the neck). The count overshoots (8,430
quads for 5,000 asked: the half's count rule with Adapt Quad Count lands 23 percent over its aim, and the ask was
scaled for the cap's share). The ruler reads it worse than the plain result: detail lost 4.08 against 0.51 (Exoside's
symmetric Chibi 0.27 at 5,956 quads, 79 poles); 91 poles, loops 10.1, corners 2.9. Not usable yet; the machinery is.

**The failure is the bracket's base ring again.** The diagnostics name it: a pole of the field lands one or two edges
off the rim on the shape side (at a bend of the rim), its two tracks hit the rim close together and close a region
with three corners. Three things were tried this morning and recorded: (1) the rim's four turns as corners with
halos made it worse (a 65-degree bend at 425 degrees of surface angle is not a clean cone; the field dropped the
remainder beside the rim), hence the clean-cone rule, which leaves the rim one smooth loop; (2) the rim halo (the
field pulled to the rim three rings either side) did not move the pole away; (3) carrying such poles onto the chain by
the matching (within two edges) left one pole beside the rim and broke the bracket's corners, removed. The honest
conclusion, for the bracket's ring and the symmetry rim alike: **the field solver has to put its cones on or well
away from a feature loop, and it does not know about loops.** That is a field-level piece of work (a solve with the
feature loops as hard alignment and the cones placed by the loop's turning, or a trivial-connection style solve with
prescribed cones), not a layout patch, and it is the next real step for hard edges and symmetry both.

Also from this step: the Delaunay cap with interior points replaced a remesh of the capped half, which took 100 s on
the Chibi and lost the rim marks (PMP's remesh of a disc of long triangles glued to the shape); PMP's locked selection
needs an interior vertex to engage at all; a sculpt wobbles across its own mirror plane, so snapping near-plane
vertices onto it makes pinch points on the rim (868 open edges on the Chibi) and only a hair's tolerance is safe.

## 7. Where the day stands (10:25) and what is next (David's call)

- Step 1 (the bracket's crease): done and committed, detail lost 2.22 to 1.32, the base sharp, a blind sheet waiting.
- Step 2 (the fold finder): a design note, parked on David's words about generality.
- Step 3 (symmetry): built end to end as an opt-in, exactly mirrored, but the seam is not a grid line yet (above).
- Next, in order of value for every shape: the field's cones on feature loops (the shared root of the base ring and
  the symmetry rim); then the count rule for the half; then the fold finder on the corpus once it has a disk.
