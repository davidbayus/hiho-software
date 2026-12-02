# QUADRE — thin shells: why the Goblin Armor beat 0.4.7, and the fix (2026-11-06, iMac)

**Occasion:** David, Friday before office hours, Blender 5.2 open on the Goblin Armor demo asset
(`SJSU_ALL/ART102_FA26/COSTUME_&_ASSETS_DEMO (11).blend`): "Exoside does it in very short order. And Quadre
can't get it done. And even if it does, it's going for so long that it's not tenable... use this as a point
of improvement if we can find the reason why we fail when Exoside succeeds." Plus: results should come
back **shaded smooth**, as Exoside's do.

Machine note: this is desktop work by his request ("get in there... go hard on this"); the 2026-10-08
clarification (studio tool dev on the desktop is fine) applies. Commits are local; the desktop never pushes.

Companion files: `QUADRE_v0.4.11_NOTES_2026-11-06.md` (what shipped), `AB_2026-11-06/` (pictures + tables),
scratch harness logs summarised in section 3.

## 1. The shape

`Roundcube.006_clean.003`: 1,348,372 quads (2,696,744 triangles), one closed shell, 0.59 x 0.67 x 0.63 m,
surface 1.741 m2, volume 0.00709 m3, so the wall is about **8 mm** thick (2 x volume / area). An armor plate,
not a blob. His panel settings: Quad Count 5,000, Symmetry X on.

## 2. What Exoside did (his run, Nov 5, 13:41:39 to 13:42:01)

Engine log: `22.199s: Remeshing succeeded.` Settings file: 5,000 quads, adaptive size 50, auto hard edges,
no symmetry. Result: **16,838 faces** (asked 5,000: Exoside overshoots on hard edges, as on the benchmark),
closed, every face smooth-shaded. Its bridge copies the input's shading (`qr_operators.py` 639-670): the
output FBX carries no normals, so Blender imports it smooth, and it flips to flat only when the input was flat.

## 3. What Quadre 0.4.7 did, measured

### 3.1 His own run (Nov 5, 11:54; the engine's temp folder survived in `/var/folders/.../blender_3JvV2F`)
Engine input 48,208 triangles (the voxel copy, X-bisected), rebuilt by the engine to 17,661, 513 sharp edges.
All four layouts finished in about a minute and delivered **1,086 to 1,232 faces for a 2,500 half-target**
(13 to 15 patch partitions unsolved). The count retry did not help (1,102 to 1,495). So: fast but a quarter
of the asked count, on a shredded surface (see 3.3).

### 3.2 Headless, same mesh, his settings (real operator, Blender 5.2.0 LTS, M3 iMac)
| stage | time | note |
|---|---|---|
| prep (voxel copy, bisect, export) | 4.4 s | copy = 46,088 triangles in **20 pieces**; thin-wall warning fired |
| engine step 1 (rebuild) | 30.6 s | 23,262 in, **77,465 out**, 403 sharp |
| flow maps | 3.6 s | |
| four layouts, side by side | 59.6 s | ~1,000 patches each, 123 to 143 unsolved, ~30 s of patch tracing each |
| finishing pass + mirror | 3.1 s | |
| **total** | **103 s** | 1.3 GB peak |
Result: **24,312 faces for 5,000 asked**, 2 boundary + 6 non-manifold edges, 20 fragments, flat-shaded. Score
(loops + corners off) 41 to 43 degrees; the Chibi scores about 10.

### 3.3 Why, step by step
1. **The simplify step shreds thin walls.** The voxel size comes from the area (6.6 mm here); the wall is
   8 mm, so the first pass already breaks the shell into 4 pieces (114,088 triangles). That is over the 100K
   budget, so the operator re-voxels at 1.5 x (9.9 mm, bigger than the wall) and gets 46,088 triangles in
   **20 pieces**, with three quarters of the volume gone. The thin-wall warning (2026-07-06 research) saw this
   coming and warned, but the run went on.
2. **The engine sizes its own rebuild by "sphericity", and thin shells score terribly.** From the engine
   source (cgg-bern/quadwild-bimdf, `AutoRemesher.h`, `ExpectedEdgeL`): rebuild edge length = min(L0, L1),
   where L1 gives 10,000 triangles and L0 gives 2000 / KScale, with KScale = sphericity squared and
   sphericity = pi^(1/3) (6V)^(2/3) / A of the mesh it is handed. So the engine works at
   **max(10,000, 2000 / sphericity^2)** triangles. A ball is 1.0; the whole armor is 0.10 (190K triangles);
   the shredded half was 0.145 (96K). Checked by arithmetic against both runs' printed KScale (his 0.115
   vs printed 0.120; mine 0.021 vs 0.024). `Parameters.scaleFact` does nothing to this (rebuild identical at
   1, 3, 0.33 and 10), like `alpha` before it. Nothing in the wrapper's API sets the edge length.
3. **Fragments and rims become thousands of features.** On the shredded copy the engine finds 400 to 500
   sharp edges, traces ~1,000 patches, mostly 3- and 5-cornered, and leaves 120+ unsolved. The count floor
   lands at 12K per half. A student who pre-decimates to 80K and hands that in is worse off: the operator's
   own 35-degree test marks 4,076 to 7,054 edges, the engine rebuilds at 99K to 169K triangles with 7.5K to
   13K features, and the run either returns 55,474 faces (211 s) or hits the 300 s limit ("got stuck",
   348 s). That is the "not tenable" experience.

### 3.4 Measured alternatives on this shape (headless; asked 5,000)
Simplify paths (dense 2.7M-triangle shell):
| path | time | result |
|---|---|---|
| voxel 6.6 mm (today's size) | 3.5 s | 114,088 tris, 4 pieces (then re-voxel 9.9 mm: 46,088, 20 pieces) |
| edge collapse straight from the sculpt | 22.0 s | 80,000 tris, 1 piece |
| **voxel at wall/2 (4.07 mm), then collapse to 80K** | **2.1 + 1.5 s** | 80,000 tris, 1 piece |
| voxel 3.3 mm, then collapse | 2.5 + 2.4 s | 80,000 tris, 1 piece |

Engine on an intact copy:
| what the engine was handed | engine rebuild | layouts | total | faces | holes |
|---|---|---|---|---|---|
| 0.4.7 as is (shredded 23K half, X) | 23K -> 77K, 31 s | 60 s | 103 s | 24,312 | broken |
| intact 80K copy, X, engine rebuild ON | 40K -> 91K, 22 s | 84 s | 111 s | 10,868 | 1 non-manifold edge |
| intact 20K copy, **engine rebuild OFF** | 1 s | 18-22 s | 22-27 s | 6,679 | 46 boundary edges |
| intact 40K copy, engine rebuild OFF | 1 s | 32 s | 38 s | 9,146 | none |
| intact 20K copy, X, engine rebuild OFF | 0.5 s | 9 s | 11 s | 6,034 | 108 boundary edges |
| Exoside 1.4 | | | 22 s | 16,838 | none |

Reading: once the engine is handed an intact surface at a sane size and told not to rebuild it, this shape
takes 11 to 38 s instead of 103 s, and the count lands at 1.2 to 1.8 x the ask instead of 4.9 x (Exoside:
3.4 x). Resolution matters for holes: about 8 triangles per asked quad came out clean, 4 left small holes.
With the engine's rebuild off its hard-edge detector found nothing on these copies (same layouts with the
detector on and off), so the rims are not forced lines on this path.

## 4. Design: four changes, one at a time (0.4.8, 0.4.9, 0.4.10, 0.4.11)

**A. The simplify step never crushes a wall (0.4.8).** On a closed shape, cap the voxel size at half the
wall (2 x volume / area). If the voxel pass overshoots the triangle budget, collapse edges down to the
budget instead of re-voxelizing coarser (collapse is 1.5 to 2.5 s on 300K to 470K triangles). If the
wall-safe voxel would mean more than about 1.5 M triangles (a paper-thin sheet), skip the voxel pass and
collapse the sculpt itself (22 s here). Blobby shapes keep today's voxel size; the thin-wall warning
becomes a plain information line. Pieces are counted on the copy as before (an intact copy now gives the
right count; the shredded copy said "20 pieces" of a one-piece shape).

*As built, measured:* this moves more than thin shells. Any shape whose first voxel pass overshoots the
100K budget used to get a coarser second pass (1.5 x the voxel); now it gets the finer first pass collapsed
to 80K. The Chibi (first pass 111,560 triangles at 51 mm) and the bucket (121,940 at 31 mm) both take
that road, so their results moved, for the better on the six-case suite (MEAN row): loops off the form
10.48 -> 10.03 deg, corners 6.27 -> 6.08, bent corners 0.16 -> 0.13 %, poles 69.7 -> 68.0, detail kept
level (0.80 -> 0.79). Per case: Chibi 5,000 X loops 9.4 -> 8.6 and corners 5.2 -> 4.2; bucket poles
91 -> 70 with corners 6.8 -> 7.1; Suzanne (under 100K, never simplified) identical. The eleven-shape
bench was not rerun today (dense inputs need rebuilding from the private key).

**B. Thin shells skip the engine's rebuild (0.4.9).** When the shape is thin-walled (the same test), Quadre
hands the engine a copy at its own size, `remesh=False`: about 8 triangles per asked quad (per half when a
symmetry axis is on), never under 20K and never over 100K, built by the wall-safe voxel pass + collapse
from A. Everything else (flow maps, four layouts, finishing pass) is unchanged. Blobby and open shapes keep
the engine's rebuild, so the suite does not move. Why not for every shape: the engine's rebuild also fixes
triangle quality on messy sculpts, and switching it off everywhere is a benchmark-and-blind-picks change,
not a Friday one.

**C. Results come back shaded smooth (0.4.10).** `Mesh.shade_smooth()` on the imported result before the
finishing pass (which only moves vertices). Always smooth, by David's words. Exoside copies the input's
shading instead; a hard-surface student can Shade Flat or Shade Auto Smooth in one click, and the note
records the alternative.

**D. Tiny holes in a closed shape are closed (0.4.11).** Found while measuring B: where the armor has a
strip narrower than a quad (the inner wall of the chest-plate recess, about 1 cm at a 2 cm quad), the
engine leaves that patch out, and the result had 4 small holes with symmetry on (32 boundary edges, loops
of 5 to 11 edges, all at that wall) and none without. Exoside leaves none. So when the input was closed
(read before the symmetry cut), every boundary loop of the result that does not touch a mirror plane and
has at most 16 edges is filled (`bmesh.ops.holes_fill`), triangulated and joined back into quads (a stray
triangle at most); bigger loops are counted and reported with the advice to raise the Quad Count or use
Fill Holes. On an open input nothing is touched: a small loop there may be real. The finish message says
how many were closed.

## 5. Tests, in order
1. Six-case suite on the untouched source (baseline), then after A, B, C and D. A moved it (for the
   better, see 4A); B must not move it (no thin shell in the suite); C changes no geometry; D only acts
   where a closed shape's result has a boundary loop.
2. The armor, headless, real operator, 5,000 with and without X: time, faces, holes, non-manifold edges,
   smooth faces, the ruler against Exoside's result (reference = the sculpt collapsed to 150K).
3. `ab_harness/test_child.py` untouched (child code not changed).
4. Zip built with Blender's `extension build`, installed into the iMac's Blender 5.2 (and 5.3 Beta) with
   the real installer, the panel checked in a GUI Blender.

## 6. Open / not today
- Holes on thin shells: 8 triangles per quad plus the hole closer (D) handle the armor at 5,000 and
  15,000. Below the engine's floor on this shape they come back bigger: asked 2,000, the engine still
  delivers about 7,500 faces (its patches cannot be made coarser) with 88 boundary edges before D.
- The ragged band of 5-poles along the recess wall of the chest plate, in every Quadre result and not in
  Exoside's (see the picture sheet). Not a thin-shell matter: the engine's layout on a strip narrower than
  a quad.
- A student who pre-decimates to under 100K triangles still gets the operator's angle test on a decimated
  sculpt (thousands of marks). The crease-lines design (2026-10-04) owns that; a cheap guard would be to
  treat any input over ~20K triangles as a sculpt.
- Quality on this shape is still Exoside's, clearly. The harness ruler against the sculpt (collapsed to
  150K, world space), asked 5,000:

  | | faces | poles | loops off (deg) | corners off (deg) | bent corners % | detail lost (per mille) |
  |---|---|---|---|---|---|---|
  | Exoside 1.4 | 16,838 | 209 | 7.6 | 6.3 | 0.40 | 0.54 |
  | 0.4.7 today, X | 24,312 | 1,701 | 16.4 | 14.7 | 4.52 | 3.42 |
  | intact 80K copy, X, engine rebuild on | 10,868 | 725 | 14.9 | 13.8 | 3.90 | 2.44 |
  | 20K copy, rebuild off | 6,679 | 340 | 13.7 | 10.7 | 2.04 | 2.61 |
  | 40K copy, rebuild off | 9,146 | 479 | 14.2 | 13.0 | 3.18 | 2.16 |
  | 20K copy, X, rebuild off | 6,034 | 298 | 14.0 | 11.0 | 2.47 | 3.06 |

  Today's fixes make the run fast and whole; they do not close the loops / corners / detail gap on a
  hard-edged thin shell. That is the adaptive-sizing + hard-edge work (parity plan Phase 3, crease lines).
- The engine's rebuild-size rule could be fed a blobbier mesh on purpose (a ballast solid), but it would
  steal resolution from the real surface; rejected.

## 7. The afternoon push for Exoside quality (2026-11-06, David: "keep pushing, the goal is Exoside quality")

Method from here on, by his rule (`feedback_image_inspection_protocol`): one mesh per image at full resolution,
matched close-ups of the chest plate, described before judged, Exoside as the reference in the same framing.
Ruler = the harness metrics against the sculpt collapsed to 150K; armor, 5,000 asked, X symmetry unless noted.

**What Exoside's close-up shows (reference):** a straight grid on the plate's face; the dish ringed by three or four
concentric loops over its lip, wall and floor with four 3-poles inside; two or three loops parallel to the plate's
rounded-square rim all the way round, one pole per corner; the narrow wall between plate and frame as one or two
rows of thin quads with loops along it; quads shrink at every rim; 209 poles in all.

**What 0.4.11's close-up shows:** the grid crosses the dish (no ring), no loop follows the plate rim, the wall is a
column of 5-poles down both sides with knots at the lower corners, loops meet the mirror seam at a V, quads stay one
size through the rims. The gap is structural: Exoside's flow rings every feature and shrinks at it.

| experiment | faces | poles | loops off | corners off | bent % | detail lost | holes | verdict |
|---|---|---|---|---|---|---|---|---|
| Exoside 1.4 | 16,838 | 209 | 7.6 | 6.3 | 0.40 | 0.54 | 0 | reference |
| 0.4.11 X | 7,970 | 424 | 13.9 | 11.3 | 2.29 | 2.30 | 0 | baseline |
| 0.4.11 X, 15,000 asked (count-matched) | 17,130 | 520 | 12.0 | 10.3 | 1.19 | 1.28 | 0 | count is not the gap |
| AutoRemesher 1.2 (MIQ + QEx, adaptive on) | 5,574 | 398 | 13.1 | 13.0 | 4.92 | 2.96 | 0 | same method family as Exoside, no better |
| fold lines (October finder), 13 lines | 8,936 | 675 | 14.9 | 16.4 | 6.62 | 1.61 | 11 closed | rims followed in parts, knots at corners |
| fold lines, rims of walls allowed + rings closed, 30 lines | 10,688 | 1,127 | 16.4 | 22.8 | 14.2 | 1.23 | 45 closed, 20 left | worse: fragments become T-junctions |
| 8 longest lines, engine rebuild off | 10,050 | 892 | 15.6 | 16.6 | 7.07 | 1.61 | 22 closed | worse |
| 8 longest lines, engine rebuild on (ballast) | 7,908 | 528 | 14.7 | 15.3 | 5.15 | 1.73 | 0 | worse |
| lines marked without moving copy vertices (ballast) | 13,552 | | | | | | 4 closed | worse (score 47) |
| ballast only (engine rebuild on at 36K, no lines) | 7,944 | 558 | 14.2 | 11.2 | 2.14 | 2.62 | 0 | rebuild does not help |
| copy smoothed 10 passes at quad scale | 6,060 | 278 | 14.1 | 10.1 | 1.77 | 3.60 | 48 edges | fewer poles, same wall column, detail lost |
| copy smoothed 30 passes | 6,158 | 272 | 16.4 | 10.5 | 1.75 | 5.23 | 0 | same, more detail lost |
| engine flow config HALF | 8,088 | | | | | | 0 | same as default |
| integer solver MST / ROUND2EVEN / SYMMDC / EDGETHRU | 8,764 / 11,766 / 16,126 / 7,970 | | | | | | 0 / 0 / 34 / 0 | none better (scores 33.9 / 37.8 / 40.8 / 32.8 vs 32.8) |
| solver NODETHRU; isometry off; non-quad regularity off | 7,970 each | | | | | | 0 | byte-identical to default: inert fields |
| align singularities off | 8,108 | | | | | | 0 | same (32.2) |
| region-boundary loops, threshold 45 (37 loops, 18 % of area in bands) | 23,904 | | | | | | 124 closed, 5 left | engine floods thin strips with quads |
| region-boundary loops, threshold 60 (15 loops, 8 % of area) | 17,424 | | | | | | 64 closed, 2 left | same |

**The loop finder (`ab_harness/exp_lines_2026-11-06/regions.py`):** classify the copy's faces into fold bands and
calm regions by the bend at the quad scale (read from the copy's own normals over a 0.35-quad radius; the
dense sculpt's probe read stroke noise), drop small blobs, fill small islands, take the band boundaries as
loops, smooth them onto the sculpt, mark them. On the armor it draws the right things (two rings round each
shoulder disc, the dish rim, both rims of the plate's wall, the hem), see `AB_2026-11-06/GOBLIN_region45_loops.png`.
The engine's answer is the row above: a strip between two rings 1.5 cm apart at an 18 mm quad is a patch it
cannot fill at this count, so it floods it or leaves it out. Only a smaller quad there (adaptive sizing)
resolves that, and the engine has no such thing.

**Engine facts added today:** the ballast trick works as arithmetic says (a far sphere of radius 0.12 m on the
X half lands the engine's rebuild at 36K triangles; its quads are stripped from the result), so the sphericity
rule can be cancelled on purpose; the engine keeps our marked lines through its rebuild when the copy really folds
along them (2,950 of 2,215 marked edges came back after rebuild, i.e. all of them plus splits); AutoRemesher's
`--sharp-edge` and `--adaptivity 0` variants produced no output on this shape.

**Reading so far:** on a hard-edged thin shell the engine's patch tracer turns any feature smaller than a quad
(the 1 cm wall at a 2 cm quad, the rounded corners) into knots, with or without lines, with or without its own
rebuild. Lines handed as fragments (arcs, loose ends, doubled rims) make it worse. The two things Exoside has and
the engine lacks are (a) features as clean closed loops that bound patches, and (b) quads that shrink at the rims
(adaptive sizing, parity plan Phase 3).

## 8. Exoside, read from its bridge and its engine (David: "analyze the exoside codebase and then explain why ours doesn't work")

What can be read on this Mac: the Blender bridge (`quad_remesher_1_4/`, three Python files, 1,609 lines) and the
engine binary's public surface (`xremeshlib.dylib`, 14 MB, universal: its exported API with `nm`, its option
vocabulary and class names with `strings`, its linked libraries with `otool`). The algorithms themselves are
compiled and are not readable; everything below marked *inference* is a reading of names, not of code.

**Facts from the bridge and the API.**
- It sends the **full-resolution mesh** (FBX, 1,348,372 quads, 47 MB on this piece) and the engine reads it
  directly: no decimation step on either side. Engine time 22 s.
- The engine API takes, besides points and faces: normals (`QRLib_setNormals`), hard-edge flags
  (`setHardEdges`), material ids, smoothing groups, point colours as a painted density map
  (`colorToDensity` / `densityToColor`), and **guide curves** (`addCurve`, `UserCurves`, `FileCurves`,
  `GlobalCurvesType`, `GlobalCurvesStrength`).
- Option vocabulary: `TargetQuadCount`, `TargetEdgeLength`, `ExactQuadCount`, **`CurvatureAdaptivness`**,
  **`VarDensityRatio`**, **`MaxQuadRatio`**, **`AutoDetectHardEdges` + `AutoDetectHardEdges_Angle`**,
  `UseHardEdgeFlags`, `UseEdgesSelections`, `UseMaterialIds`, `UseIndexedNormals`, `UseSmoothingGroups`,
  `UseVertexColorMap`, **`DenoiseStrength`**, `SmoothVF`, `ApproxMaxChordalLength`, `NodeSize`,
  `MaxThreadCount`, `PreProcess_WeldPoints_CreaseWeldedEdges`, `PostProcess_SplitPointsOnCreasedNormals`,
  `PostProcess_EdgeCreasingFileOut`, symmetry through an `MXMeshSymmetryCache`.
- Internal class names: `MXMeshCurvatureAlgo`, `MXMeshFeatureCurvesCache`, `MXMeshCurves`, `MXPolyline`,
  a step called `AfterCutByCurves`, `MXMeshNormalsCache`, `MXMeshUVs` / `MXMeshUVsCache` / `MXEmbedding`,
  `MXTopology`, `SmoothVF`. No third-party geometry library is linked or named (no CoMISo, Gurobi, Eigen,
  CGAL, libigl, QEx strings): it is one in-house engine.
- His run's settings file: 5,000 quads, adaptive size 50 %, hard edges by angle on, no symmetry.

**Pipeline, as inferred from those names:** denoise the input (`DenoiseStrength`) → curvature analysis at the
quad scale (`MXMeshCurvatureAlgo`) → feature curves from hard edges by angle, split normals, material
borders and user curves, as clean polylines (`MXMeshFeatureCurvesCache`, `MXPolyline`) → **cut the mesh along
them** (`AfterCutByCurves`) → a smooth vector field (`SmoothVF`) → a **UV embedding of the whole surface**
(`MXMeshUVs`, `MXEmbedding`: a global parametrization) with density varying by curvature
(`CurvatureAdaptivness`, `VarDensityRatio`, `MaxQuadRatio`) → quads read off the UV grid → post-processing
of creases. That is the integer-grid-map family (QuadCover / MIQ style), engineered in-house, with features
and sizing built in from the start.

**Why Quadre's engine cannot do what Exoside does on this piece.** Quadre wraps QuadWild-BiMDF, a
*patch-layout* remesher: cross field → separatrices traced into patches → each patch filled with a regular
grid whose side counts an integer solver picks → smoothing. Measured consequences on the armor:

1. **Alignment only at patch borders.** Inside a patch the quads are a transfinite grid between its sides,
   not field-aligned. Count-matched (17,130 faces) the loops are still 12.0 deg off the form against Exoside's
   7.6. Exoside's UV embedding aligns everywhere.
2. **No adaptive sizing.** The integer solver aims at one target size per patch; `alpha`, `scaleFact` and
   `isometry` are inert in this build (measured today and in October). Exoside's 50 % adaptivity gave 16,838
   faces for 5,000 asked: small quads on every rim, big ones on the plates. Our 10-02 measurement already said
   adaptive sizing is the whole detail gap and a third of the flow gap.
3. **Features must be clean closed curves, and ours are fragments.** Exoside detects hard edges by angle on the
   denoised full-resolution mesh and cuts along them; its rims come out as rings. Our engine's own detector
   finds nothing on a decimated sculpt (its erode/dilate step eats the rims), and every line Quadre handed it
   today (13, 30, 8 lines; moved or not; rebuild on or off) made the ruler worse, because the tracer answers an
   arc with a T-junction and a loose end with a pole knot (section 7 table).
4. **Features smaller than a quad.** The 1 cm wall at a 2 cm quad: Exoside's density rule puts a row of 5 mm
   quads there; QuadWild's uniform patches either leave the patch out (holes, now closed by 0.4.11) or knot it
   (the column of 5-poles on both walls in every Quadre result).
5. **Resolution.** Exoside reads the 1.35M-quad sculpt; Quadre must hand its engine at most 100K triangles, so
   rims with 3 to 5 mm fillets arrive as 6 to 7 mm triangles and the copy's lumps read as curvature (the
   finder's bend median on the copy is 24 deg per quad edge by area; a sphere reads 3.1 against 2.9 expected,
   so the measure is right and the copy really is that bent at that scale).
6. **Symmetry.** Exoside keeps symmetry inside the engine; Quadre cuts the mesh and mirrors, which adds a border
   feature and a seam where loops meet at a V.

**What would close the gap, honestly:** not a setting. An engine of the other family with the same three
pieces engineered together: feature curves cut into the mesh, a field plus global parametrization with a
curvature-driven size field, and a robust quad extraction. AutoRemesher (MIT, the same family: field +
MIQ + QEx) scores 13.1 deg here, no better than Quadre, which says the family alone is not enough; the
feature and sizing engineering is the hard part. That is the parity plan's Phase 3/4 ("own the engine"), and
it needs a C++ toolchain neither Mac has today (no cmake, no brew). Until then Quadre's ceiling on hard-edged
thin shells is what section 7 measures: whole and fast, not Exoside's flow.
