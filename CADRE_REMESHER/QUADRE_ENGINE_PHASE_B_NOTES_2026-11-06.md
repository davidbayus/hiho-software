# The Quadre engine, Phase B notes: features as grid lines (2026-11-06 night, iMac, Fable, side session)

David's order (20:20, after ranking the Phase C sheets): Phase B (features) now, symmetry right after B if he OKs the
order. Design doc: section 0 (the bar), stages S4 and S6, section 5 (Gate B). Previous records: A0, A1, A2, C notes in
this folder. The engine repo starts at 3520383 (the Phase C README commit).

## 1. Design note (half a page, written before the code)

**What a feature is here.** A hard edge is an edge of the input whose two faces bend more than an angle (default 30
degrees, Exoside's "hard edges by angle" from its manual; `--feature-angle`), plus any edge the user marks (a side file
`<in>.marks` or `--marks FILE`, one input edge per line as two 1-based vertex numbers, the OBJ convention). Found by
PMP's `detect_features` on the input, kept only in chains: a chain runs from corner to corner (a corner is a vertex
where three or more feature edges meet, or where the line turns by more than 60 degrees) or closes into a loop; a chain
with a loose end is dropped (a loose end would be a pole with nothing to anchor it, the design's rule), and so is a
chain shorter than four quad edges. The S1 rebuild (PMP's isotropic remesh) keeps the kept edges as mesh edges, so the
working mesh carries every feature as a clean edge chain; it writes them beside the working mesh (`<work>.features`).
A0 measured that pinned features make skinny triangles and the base fails above about 2 percent of corners under 10
degrees; section 2 measures this again on the kept chains, and the fallback is the Phase C path (no features), said
in the report.

**How a feature becomes a grid line.** Reading metriko end to end (`parameterization_integ.ipp`, `motorcycle.h`,
`emesh.h`, `quantization.h`, `tutte_params.h`, `tutte_slim.h`) changes one assumption of the design: the integer grid
does NOT come from the first parametrization. That map is solved with `seamless = false` (rotations across the seam,
real translations, nothing rounded) and is used for one thing only, tracing the motorcycle tracks from the poles.
The quads are read from a second map: the T-mesh of those tracks gets integer arc lengths (the quantization), every
T-patch is laid out by Tutte as a rectangle of that integer size, SLIM relaxes the result with the cones held, and the
quads are the integer isolines of that. So a feature is pinned to the grid exactly when it is an ARC of the T-mesh:
the quantization then gives the strip on each side of it a whole number of quads, Tutte puts the arc on a grid line,
and SLIM is told to hold the feature vertices like cones. Our driver copy (`src/quadre_base.h`) therefore grows its own
motorcycle-graph builder (metriko's `Mgrph` constructor and `Mcurv::add_segment` copied under the MPL, 150 lines,
`Mgrph`'s members are public): every feature chain is a curve laid down before any track moves, one segment per mesh
edge, a node at every chain vertex; corners are fixed junction nodes and shoot tracks in the two or three grid
directions the chains do not cover (so a corner is a proper four-way node of the layout, never an L); a loop with no
corner gets one seed node the same way, so it cannot vanish as a "trailing run"; a pole that sits on a chain splits
it; metriko's ports that point along a chain are dropped (the chain is that separatrix). Tracks that reach a feature
edge stop there as T-junctions (a node on the edge, the chain's segment split), because metriko's own hit test counts a
ray that starts on a segment as a hit and would throw, so the test is done before it. Everything downstream (T-mesh,
quantization, the embedding cut, which already takes a segment lying on a mesh edge, Tutte, SLIM, extraction) is
metriko's, untouched; SLIM receives the feature vertices in its fixed list.

**The field and the first map.** The cross field is pulled to every feature edge on its two faces (the edge direction
to the fourth power, a penalty weight of 1000 in our guided solve, which is hard in practice), and with no curvature
guidance asked it is the smoothest field with the features as boundary data. The first map then has the feature as an
approximate isoline (exactly where the field is curl-free, as around a convex rim), which is all the tracing needs:
tracks must stop at the feature, and tracks running nearly parallel to it must not graze it. metriko's `constraint`
rows and `integerIdcs` are reachable from our copy (public members, set between `setup()` and `integ()`), but an
equality row per feature edge would go through `sparse_null_space`'s dense `FullPivLU` over every touched column
(thousands of rows and columns on the armor) and would fill the Poisson system; and the first map is not what the quads
are read from. So the exact constancy is NOT imposed in version 1; the drift of the across coordinate along each chain
is measured and reported, and an exact projection of the first map (our own small sparse KKT solve on the cut mesh) is
the named next step if the drift shows up as grazing tracks or collapse failures.

**Corners and poles.** A corner where three hard edges meet (a box corner) is a pole by geometry; the field solve with
the three alignments puts a 3-pole there and metriko's matching finds it, so the corner node is a singular node with
its remaining ports. A corner on a flat plate (two chains at 90 degrees) needs no pole: the cross contains both
directions. A rounded rim with no corner turns the field by a full turn, so the solve puts four 3-poles inside the
dish, as Exoside's result has.

**What is measured.** Per feature run: edges found, chains kept and dropped, corners, loops, the drift (max change of
the across coordinate along a chain, in quads), tracks stopped at features, T-mesh arcs that are features, and the
share of result quad edges that lie on a feature line within a tenth of a quad. The suite (`bench/suite_a1.sh`) before
and after each commit with the ruler (poles, loops, corners, detail lost) next to the Phase C and Exoside rows.

**Numeric goal.** The Goblin Armor's detail lost at or under 0.6 at Exoside's count (Exoside 0.54, Phase C 1.85); the
bracket's bevels as crisp rings with loops no worse than Phase C (11.7 ON, 9.6 one size); the Chibi and the bucket
unchanged within noise (no features found on sculpts at 30 degrees, or only short chains that are dropped); the sphere
still uniform.

**Steps, one commit each, the suite before and after each:** B1 the feature finder (PMP detection + marks + chains in
the S1 tool, the side file, the engine reading it and reporting); B2 the field pulled to the feature edges; B3 the
motorcycle graph built by us with the chains as arcs, corners and loop seeds as nodes, tracks stopping at features;
B4 feature vertices held in SLIM; B5 the count correction aware of features (a layout forced wider by one-quad strips
is not scaled down again); B6 fallbacks (any failure on the feature path re-runs the Phase C path and the JSON says
`features_fell_back`). Then pictures and blind sheets for David (armor and bracket, front and three-quarter, one mesh
per image).

## 2. What was built (commits in `SOFTWARE/QUADRE_ENGINE`, 20:47 to 21:36, the engine suite before and after each: B1 5e53cea, B2 eca6241, B3 6e5134f, B4 cb7a22c, B5+B6 9a6e463, B6 fix + README 08daa89; suites in `ab_harness/work/engine_b/suite_b1` to `suite_b6`)

| step | what | where |
|---|---|---|
| B1 | the feature finder: PMP's `detect_features` on the input at `--feature-angle` (default 30) plus `--marks FILE` (one input edge per line, two 1-based vertex numbers); sorted into chains by `src/feature_chains.h` (corner to corner or closed; a corner is three or more feature edges meeting or a turn over 60 degrees; chains with a loose end and chains under four quad edges dropped, repeated until stable); the S1 remesh keeps the kept edges as mesh edges and writes them beside the working mesh (`<work>.features`); the engine reads them, rebuilds the chains on the working mesh and reports them (JSON `feature_edges`, `feature_chains`, `feature_loops`, `feature_corners`) | `src/isotropic_remesh.cpp`, `src/feature_chains.h`, the CLI, `src/quadre_base.h` |
| B2 | the cross field pulled to every feature edge on its two faces: the edge direction to the fourth power enters our guided solve as a penalty of weight 100 (`--feature-weight`), hard in practice (the field is off the feature by 0.00 degrees mean on the bracket); with no curvature guidance asked, the smoothest field with the features as boundary data | `quadre_base.h`, `build_guided_field` |
| B3 | the motorcycle graph built by us (metriko's constructor and `add_segment` copied under the MPL into `quadre_base.h`): every feature chain a curve from the start, one segment per mesh edge, a node per chain vertex; corners and two seeds per corner-free loop are fixed junction nodes shooting tracks in the grid directions the chain does not cover; a pole on a chain splits it; ports along a chain dropped; a track reaching a feature edge or vertex stops there as a T-junction (node on the edge, the chain's segment split, the two halves registered on the edge's two faces so metriko's angular sort at the node stays defined); feature curves left out of metriko's own hit test. Everything after (T-mesh, quantization, collapses, embedding cut, Tutte, SLIM, extraction) is metriko's, untouched | `quadre_base.h`: `build_motorcycle_graph`, `trace_segment` |
| B4 | the feature vertices of the embedded mesh held in SLIM like the cones (a T-mesh arc is a feature arc when every node on it is a feature node; its cut-mesh vertices come from the embedding's half data); and metriko's final relaxation of the quads copied with a held set: the quad vertices that lie on a feature edge stay where the extraction put them | `quadre_base.h`: `conformalize_on_surface_held`, `quad_vertices_on_features` |
| B5 | the count rule with features: a first pass OVER the aim is kept as is (every strip between two feature lines is at least one quad wide, and a smaller quad edge does not take those back); a pass under the aim is corrected as before | the CLI |
| B6 | the fallback: a layout that fails with the features in it is run once more on the Phase C path, the report and the JSON (`features_fell_back`) say so | the CLI |

Also: `bench/region_marks.py`, the October region-boundary loop finder (`ab_harness/exp_lines_2026-11-06/regions.py`) run headless on an OBJ, its loops written as a marks file (section 4).

## 3. The finding that changes the armor's plan: its rims are not hard edges at any scale

Hard edges by angle were measured on three versions of the Goblin Armor with the B1 finder (chains at least four quad
edges, loose ends dropped):

| mesh | angle | edges flagged | kept in chains | why nothing survives |
|---|---|---|---|---|
| the 150K reference (the suite's input) | 30 / 45 / 60 | 12,758 / 6,557 / 3,905 | 0 / 0 / 0 | 4,299 / 1,966 / 1,353 edges in chains with a loose end, the rest in chains shorter than four quads |
| the dense sculpt itself (2.7M triangles, about 1 mm edges, `Roundcube.006_clean.003` exported from David's blend) | 30 / 45 | 23,646 / 10,382 | 0 / 0 | the same: 9,391 / 3,679 loose, 14,255 / 6,703 short |
| the uniform 8 mm working mesh (the proxy, where a millimetre fillet concentrates into one or two edges) | 20 / 30 / 45 | 11,067 / 6,978 / 3,559 | 0 / 0 / 0; with no length rule at 30: 4,015 edges in 2,545 chains with 1,552 corners | the flagged edges form a jagged BAND one or two triangles wide around each rim, not a line |

So the rims that Exoside rings are fillets a few millimetres wide: smooth at the sculpt's own scale, and a hard edge
only when read at the quad scale (18 mm), which is exactly the design's S4(c), crest lines of the curvature at the
quad scale, not S4(b). Phase B's hard-edge path therefore does nothing on the armor by itself. The bracket, a real
hard-surface part, is where the path is proven (section 4). For the armor the October region-boundary loop finder
(the thin-shell doc, section 7: fold bands by the bend at the quad scale, their boundaries as closed loops) gives the
right loops, and they enter the engine as user marks: section 4 measures that.

## 6. Symmetry by the capped half (design paragraph, NOT built: his OK for the order is not on record)

TASKS.md and the 20:20 handoff both have the symmetry order "awaiting his OK", so nothing was coded. The route, now
that Phase B's machinery exists: (1) cut the input at the mirror plane (x = 0 for X symmetry) by splitting every
triangle the plane crosses, keep the half on one side; (2) cap the open rim with a flat disc (the rim polygon
triangulated in the plane; a rim with several loops gets one cap each) so the half is a closed shape again, which is
all the engine takes; (3) run the closed half with the cap's rim as a feature loop (the marks path of B1: the rim
edges are known exactly, no detection), so the quantization lands a row of quad edges on the plane and SLIM holds
it there (B4); (4) drop the quads whose centre lies on the cap (the cap is flat and exactly on the plane, so its quads
are the ones with all four corners within a hair of x = 0 on the cap's side); (5) mirror the rest, merge the plane
vertices pairwise (they coincide by construction, the feature loop is on the plane), and check closure; (6) count:
the half runs at half the ask less the cap's share, where the cap's share is its area over the half's area times the
asked half count, with Adapt Quad Count ON applied to the half as today. The seam then crosses square because the
plane is a grid line, which is what Exoside's symmetric Chibi shows and ours lacked. Test, when his OK comes: the
Chibi at 5,000 with X symmetry against Exoside's symmetric result (`work/suite/chibi_exoside_q5000_symX_ad50_ac1.obj`),
the ruler plus his eye on the neck and the chin. Risks: a pole exactly on the plane (the field's symmetry is not
enforced on the half, so a pole may sit a quad off the plane and its mirror twin makes a pair); the cap's rim as a
feature loop with corners where the shape's silhouette turns sharply at the plane (a corner node there is fine, B3
handles corners); the dish-shaped caps on a shape like the armor's shoulders (several loops).

## 4. The suite, step by step (reference = the 150K surfaces; 5,000 asked, curvature field, Adapt Quad Count ON)

The Chibi, the bucket and the armor find no hard-edge chains at 30 degrees and are byte-identical to Phase C at every
step (5,818 / 52 / 9.8 / 2.7 / 0.51; 4,874 / 32 / 18.3 / 3.6 / 0.32; 14,042 / 145 / 10.9 / 4.3 / 1.85). The bracket
(1,027 hard edges on the working mesh, 14 chains: 3 loops and 11 corner to corner, 8 corners) is where each step shows:

| version | faces | poles | loops off (deg) | corners off (deg) | detail lost (per mille) | self-crossing % | time |
|---|---:|---:|---:|---:|---:|---:|---:|
| Phase C (C6 ON) | 8,122 | 40 | 11.7 | 2.2 | 4.86 | 25.1 | 26.9 s |
| B1 feature-kept working mesh | 8,855 | 40 | 11.9 | 1.9 | 3.91 | 25.1 | 38.5 s |
| B2 field pulled to the features | 8,308 | 40 | 11.4 | 2.2 | 3.64 | 17.8 | |
| B3 chains as arcs of the layout | 8,432 | 40 | 11.2 | 2.0 | 3.80 | 5.3 | |
| **B4 feature vertices held (SLIM + relaxation)** | **8,432** | **40** | **11.3** | **3.1** | **2.22** | 5.3 | 26.8 s |
| B4 with metriko's relaxation instead | 8,432 | 40 | 11.4 | 2.0 | 3.11 | 5.3 | |
| B4 with no relaxation | 8,432 | 40 | 11.4 | 3.8 | 1.82 | 5.3 | |
| B5 + B6 | identical to B4 | | | | | | |
| Exoside 1.4 (X symmetry, Adapt Quad Count ON) | 10,298 | 42 | 12.9 | 6.7 | 0.90 | 0.7 | |
| Quadre 0.4.7 (X symmetry) | 5,200 | 48 | 9.1 | 5.1 | 0.18 | 0.6 | |

Reading it: every step moved the bracket the right way; the layout step (B3) is what cut the self-crossing share from
25 to 5 percent (the quads stopped straddling the creases), and holding the crease vertices (B4) is what cut the
detail lost in half again. The relaxation trade: metriko's own relaxation rounds the creases off (3.11), none at all
leaves the corners rough (3.8 degrees), the held relaxation sits between (2.22 at 3.1). The bracket's layout: 14
feature curves laid down (1,027 segments), 6 corner nodes, 6 loop seeds, 34 ports along features dropped, 158
tracks, 58 stopped at a feature, 71 T-mesh arcs are features, 1,070 cut-mesh vertices held in SLIM, 491 quad
vertices held in the relaxation; the field is off the feature direction by 0.00 degrees mean, 0.1 worst. Exoside's
0.90 is at 10,298 quads (its Adapt Quad Count ON doubled the ask on this shape too); the engine's 8,432 is the same
setting (curves add 68 percent, the bevels are curves); 0.4.7's 0.18 is at 5,200. The 0.4.7 number is the finishing pass holding hard edges on a low-poly input
(2,604 triangles with the creases as its own edges), which is why it is so low; its loops and corners are worse.

## 5. The eye (one mesh per image, 1,400 px, `ab_harness/work/engine_b/renders/`, described before judged)

- **Engine B, bracket, three-quarter:** the top face meets the front face along one straight crisp line; the front
  face is a regular grid with rows parallel to that edge and vertical columns; the two box corners come to points;
  the cylinder's top disc is ringed with concentric loops and radial spokes, its wall has straight vertical columns and
  horizontal rings, the fillet at its base a band of loops; the two recess rims are rings of quads stepping down; the
  slanted face at the right end a regular grid. **Front:** the front face a regular near-square grid, its top edge one
  line of quad edges, the outline crisp on all sides; the cylinder's columns and rings; the fillet band where it meets
  the plate; the columns bend gently toward the cylinder's base, no pole on the face.
- **Phase C, same views:** every edge of the block rounded over by two or three quad rows, the corners blunt, the
  cylinder's rim soft, the recesses soft: a soap bar.
- **Exoside, same views:** edges crisp as in B, the same rings on the cylinder and the recesses, a few irregular
  rows at the right end.
- **Engine B, armor, three-quarter (`goblin_engineB_threeq.png`, the Phase C result since no feature was laid down):**
  the chest dish ringed by concentric loops down its wall and across its floor, each shoulder disc the same with
  spokes to its centre, the plate's rounded rim carrying a band of small quads that follows it, the narrow walls
  between plate and frame rows of small quads, the hem a band, the chest and the back strap regular grids, no knots;
  the loops follow the rims but the quads still straddle the rim crests: the Phase C picture, unchanged.
- So on the bracket the engine is now in Exoside's class for crispness, with the ruler still at 1.82 to 2.22 against
  Exoside's 0.90 (its quads are smaller at the rims, and its crease vertices sit exactly on the crease line of the
  input, where ours sit on the working mesh's edges and are then snapped to the input surface, not to its crease).

## 4b. The armor through the feature path: the region loops as marks (all attempts, nothing delivered by features)

`bench/region_marks.py` ran the October finder on the 150K reference (quad count 5,000, threshold 45 and 60 degrees
per quad edge): 86 loops kept at 45 (11,432 edges marked, 23 percent of the area in fold bands), 77 at 60 (8,546
edges, 10 percent); the long ones (50 to 160 quad edges) are the rims, the short ones (8 to 15) are blobs. The finder
slides the loop vertices along the surface to smooth the zigzag, so its output is a moved copy of the reference plus
the marks.

| run | what the S1 tool kept | what happened |
|---|---|---|
| moved copy, marks at 60, B3 build (no fallback yet) | 3,586 feature edges on the working mesh | the first map folded at a seed or corner ("Orientation should be ccw order") with sizing on, with sizing off and with the smoothest field: no result after 208 s |
| moved copy, marks at 45, B3 build | 4,337 | an invalid layout ("no loop through thalf 2"): no result after 20 s |
| the same two on the B5/B6 build (fallback + guards) | the same | the feature layout failed the same way, the fallback reran on the same feature-kept working mesh, and metriko's own path failed on it too ("no loop through thalf", 90 s and 16 s) |
| the same with the fallback fixed (S1 rerun plainly before the rerun) | | the feature layout failed, the plain rebuild ran, and metriko's path failed on the plain rebuild of the MOVED copy ("thalf 84 not on its tquad", "the merged line ends on different sides", "the region does not unfold into one plane", 31 s) |
| the moved copy with `--no-features` | none | the same three failures: the moved copy itself is a bad input (4.6 percent of its corners under 10 degrees against the reference's 2.4; the finder's vertex sliding made slivers), not the fallback |
| the pristine reference with the marks at 45 | 0 (the unsmoothed band boundaries zigzag, every turn is a corner, every chain is short) | the Phase C path as is: 14,042 quads, detail lost 1.85, identical to the suite |

So the armor gets no feature loops tonight. Three things are in the way, in order: (1) the loops must come from a
crest finder that returns clean lines without moving the input's vertices (S4c: the bend at the quad scale on the
working mesh, thinned to its crest, closed into rings; the October finder's bands are the right signal, its vertex
sliding is not); (2) the paired rims of the 8 mm wall are one working-mesh triangle apart, and two hard-aligned
feature loops one triangle apart distort the first map there (the fold at a seed, the invalid T-mesh): the working
mesh needs smaller triangles between close features (PMP's adaptive remesh, min edge a quarter of the nominal, or
a split of the strip), which also answers A0's skinny-triangle finding for pinned features; (3) the guards of B6
then get their real test. The fallback itself is proven to run (it rebuilt the working mesh and reran); what it
could not do is rescue a damaged input.

## 7. Gate B, as it stands (David's eye decides)

- Armor dish, plate rim and shoulder discs as rings with one pole per corner: **not reached by this path**; the
  armor's rims are not hard edges at any scale (section 3) and the region loops could not be laid down (4b). The
  armor's result is the Phase C result, unchanged (14,042 quads, 145 poles, loops 10.9, corners 4.3, detail lost
  1.85; Exoside 0.54). The numeric goal of 0.6 is not met, for the reasons above.
- The bracket's bevels as crisp rings with loops no worse than Phase C: **yes** (loops 11.3 against 11.7; detail lost
  4.86 to 2.22; the pictures in section 5).
- The Chibi and the bucket unchanged within noise: **yes**, byte-identical (no chains found at 30 degrees).
- The sphere still uniform: the feature path is never taken on it (no hard edges), so Phase C's check stands.
- Poles within 2x Exoside: the bracket 40 against Exoside's 42; the armor 145 against 209.
- Blind sheets for David: `CADRE_REMESHER/AB_2026-11-06/ENGINE_B_BLIND/BLIND_B_bracket.png` (A/B/C shuffled: the
  engine B, Exoside 1.4, Quadre 0.4.7; poles hidden; key `BLIND_B_KEY.json`, not opened; a first key was spoiled by a
  shell error that echoed it and was replaced by a fresh draw). No armor sheet: the engine's armor result is the one
  he already ranked at 20:20 (the Phase C sheet), so a new sheet would ask him the same question.

## 8. Next steps (for David's decision, not taken)

1. **The crest finder (S4c), the real Phase B for sculpts:** the bend at the quad scale on the working mesh (the
   sizing field already has it, diffused over 4 face areas), thinned to the crest edge of each fold band (the edge
   where the bend is highest across the band), closed into rings or ended on other crests, embedded as working-mesh
   edges without moving the input; then everything from B2 on applies unchanged. This is what the armor's rims need.
2. **The working mesh between close features:** PMP's adaptive remesh (min edge a quarter of the nominal where two
   feature loops are closer than two edges), so the 8 mm wall's two rims get a proper strip of triangles between them.
3. **The crease vertices onto the input's crease:** the snap puts them on the input surface, not on its crease line;
   a snap along the feature (closest point on the input's own hard edges) would take the bracket from 2.22 toward
   Exoside's 0.90.
4. **Symmetry by the capped half** (section 6) once his OK for the order is on record.
5. The exact constancy of the first map along features (section 1) only if drift shows up on real hard-surface shapes;
   on the bracket it did not.

## 9. David's blind ranking of the bracket sheet (2026-11-07, 07:30, iMac; key opened after he ranked)

Key: A = Quadre 0.4.7, B = Exoside 1.4, C = the engine (Phase B). **His ranking: Exoside, then THE ENGINE, then 0.4.7.**

His words, in order:
- "My gut, they all three of them have different aspects that are sought after. [A] did the best job of maintaining
  the silhouette, but the quad flow is uneven. Especially on the big flat faces. B is too dense and then C has the
  best combination of qualities but you can see on this certain parts of edges it wears a little bit so I'm going to
  say it's so hard. Each one of them, it has a different, there's a different side that makes it change my opinion.
  I would say C B A or maybe B C A. Only because on the C one, you can see where the cylinder column goes upward.
  There's an extreme, that sharp crease where it extrudes upwards, got beveled. Where in B, it kept it. B, C, A.
  Final answer. But I would say they're all pretty close. A is the worst. Sorry, I'm staring at these intensely.
  B is the best. That's my stand. B is the best. C is next, then A. Final answer." (The letter before "did the best
  job" dropped out of the transcription; from the order he speaks in, it is A.)
- After the key: "I will say that if C is ours, I almost picked that as the best. It was a very, very close call."
- On the crease: "Yeah, it's at the base of the cylinder that extrudes up from the block. What I'm saying is that in
  the B test, that point where the cylinder separates from the block as it extrudes up is very sharp, where with
  ours, it reduced the sharpness and kind of created a little bit of a bevel curvature up into the cylinder. It is
  not a end of the world sort of thing, but it was enough for me to question my vote."

So the engine's first bracket sheet: second of three, ahead of the shipped Quadre, behind Exoside by one detail.
Against the ruler (detail lost: Exoside 0.90, the engine 2.22, 0.4.7 0.18): his eye put 0.4.7 last for its uneven
flow on the flat faces, and Exoside first despite "too dense" (10,298 quads against the engine's 8,432 and 0.4.7's
5,200). The detail-lost number and his eye disagree on 0.4.7 again, as on 10-03; on the engine against Exoside
they agree in order. The sheet was checked after the key: the panel he called C is the engine's own render (same
bent columns on the cylinder, same recess shapes), the panel he called B is Exoside's (straight columns, tight base
ring, the irregular rows at the right end).

**The crease he saw, traced the same morning (the same binary, run again with `--work` kept):**
- The input's crease at the cylinder base is a true 90 degree corner: all 177 input vertices on that ring sit
  exactly at the plate's height, nothing between the wall and the plate.
- But the input's triangles around that ring are slivers: 400 edges have both ends on the ring, the faces there
  are about 0.00001 in area (the bracket averages 0.011 per face), 16 faces in the input have zero area, and the
  sliver normals point anywhere (up, tilted, sideways). PMP's angle test compares the normals of the two faces at
  each edge, so at this ring it sees steps of 0 to 40 degrees between slivers instead of one 90 degree step:
  **0 of the 1,027 feature edges lie on the base ring** (the cylinder's top rim got 128). The working mesh then
  rounded the corner (8 of its 35,445 vertices lie on the crease line) and the layout had nothing to hold there.
- Output vertices at the crease (on the line within 0.004 / up the wall by 0.004 to 0.03 / out on the plate by
  0.004 to 0.03): the engine 10 / 10 / 26; Exoside 6 / 44 / 33; 0.4.7 37 / 2 / 19. Exoside's ring sits a hair above
  the corner but as one clean ring of small quads, so it reads sharp; the engine has no ring there and its quads
  straddle the corner one quad high: his "little bit of a bevel curvature". 0.4.7 put 37 vertices on the line
  because its finder runs in Blender on the mesh BEFORE triangulation (`quadre/operator.py`, "the angle test only
  runs on the student's own geometry", 35 degrees), where that ring is one clean edge; the engine's finder runs
  on the exported, triangulated OBJ, slivers and all.

**What fixes it (the next step for the bracket, his call, not coded):** (a) in the addon, hand Blender's own sharp
edges to the engine as `--marks` (the hook exists since B1; 0.4.7's `export_sharp_features` already writes that
list), so the engine never depends on the triangulation; (b) for standalone runs, a sliver-tolerant finder: give
each sliver (area under a small fraction of the median) the normal of its nearest healthy neighbour before the
angle test, or collapse the slivers first; then the base ring is a chain like the top rim and everything from B2
on applies unchanged. Section 8's item 3 (the crease snap) stays as the second half of the answer: once the ring
is a chain, its vertices still have to land on the input's crease line, not just on its surface.
