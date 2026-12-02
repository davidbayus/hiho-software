# QUADRE v0.4.11 — thin shells come through whole and fast, results shaded smooth (2026-11-06, iMac)

**Occasion:** David, Friday before office hours, the Goblin Armor demo asset open in Blender 5.2: "Exoside
does it in very short order. And Quadre can't get it done... use this as a point of improvement if we can
find the reason why we fail when Exoside succeeds", and "have it that when our pieces are remeshed, that
they are shaded smooth, not flat." Findings, design and every table: `QUADRE_THIN_SHELL_DESIGN_2026-11-06.md`.
Pictures: `AB_2026-11-06/`.

Desktop work by his request (studio-tool dev on the desktop is fine, 2026-10-08). Local commits only; the
desktop never pushes.

Zip: `CADRE_REMESHER/quadre-v0.4.11.zip` (Blender 5.2.0 LTS `--command extension build`). v0.4.7 kept as the
one previous zip; v0.4.3 moved to `SOFTWARE/ARCHIVES/OLD_ZIPS/`. Installed in the iMac's Blender 5.2 and
5.3 Beta. **The laptop and the students are still on 0.4.7** (his call; the staged student package is unchanged).

## What was wrong, in one paragraph

The armor is a closed shell with an 8 mm wall. Quadre's simplify step picked a 6.6 mm voxel from the area,
overshot the triangle budget, and re-voxelized at 9.9 mm, bigger than the wall: the copy handed to the
engine was 20 fragments with three quarters of the volume gone. The engine then sized its own rebuild of
the surface by how ball-like the mesh is (from its source: 2000 / sphericity² triangles, never under
10,000), and a shredded thin shell scores so low that it rebuilt at 77K to 96K triangles, traced about a
thousand patches, left over a hundred unsolved, and after 103 s delivered 24,312 broken faces for 5,000
asked (his own run: 1,138). Exoside: 22 s, 16,838 faces, whole, smooth.

## What changed (four changes, one commit each, each measured before the next)

1. **0.4.8 — the simplify step never crushes a wall.** On a closed shape the voxel is capped at half the
   wall (2 x volume / area), and when the voxel pass overshoots the budget the copy is brought down by edge
   collapse instead of a coarser voxel. A paper-thin sheet that would need over 1.5 M voxel triangles skips
   the voxel pass and collapses the sculpt itself. The thin-wall warning is now one information line ("Thin
   walls — simplifying at a finer size so they come through whole"). `operator.py`.
2. **0.4.9 — thin shells skip the engine's rebuild.** A thin-walled shape is handed to the engine at
   Quadre's own size, 8 triangles per asked quad (per half with symmetry on), between 20K and 100K, with the
   engine's remesh switched off (`remesh=False`; its `scaleFact` turned out to do nothing). Blobby and open
   shapes keep the engine's rebuild. `operator.py`, `stages.py`, `engine_runner.py` (the rebuild step takes
   an optional 1/0 argument; old callers unchanged).
3. **0.4.10 — results come back shaded smooth.** Always. Exoside copies the input's shading instead; a
   hard-surface student is one Shade Flat away. `operator.py`.
4. **0.4.11 — tiny holes in a closed shape are closed.** Where a strip of the shape is narrower than a quad
   (the inner wall of the chest-plate recess) the engine leaves the patch out. When the input was closed,
   boundary loops of up to 16 edges that do not touch a mirror plane are filled and joined into quads;
   bigger loops are reported ("raise the Quad Count, or fill them (Mesh → Clean Up → Fill Holes)"). Open
   inputs are never touched. `operator.py`.

What the student sees: the same panel. New lines in the finish message when they apply: "N tiny holes
closed where the shape is finer than the quads" and the heads-up for bigger ones.

## Measured (real operator, headless, Blender 5.2.0 LTS, M3 iMac 24 GB)

The armor (1,348,372 quads), 5,000 asked:

| | time | faces | whole? | shading |
|---|---|---|---|---|
| Exoside 1.4 (his run, Nov 5) | 22 s | 16,838 | yes | smooth |
| Quadre 0.4.7, X symmetry | 103 s | 24,312 | no: 20 fragments, 2 boundary + 6 non-manifold edges | flat |
| 0.4.8, X | 105 s | 7,556 | yes | flat |
| 0.4.8, no symmetry | 191 s (under load) | 8,774 | yes | flat |
| 0.4.9, X | 29 s | 7,954 | 4 tiny holes (32 boundary edges) | flat |
| 0.4.9, no symmetry | 33 s | 9,067 | yes | flat |
| **0.4.11, X** | **22 s** (alone) | 7,970 | yes (2 holes closed on the half) | smooth |
| **0.4.11, no symmetry** | **33 to 41 s** (alone, two runs) | 9,067 | yes | smooth |
| 0.4.11, X, 15,000 asked | 57 s | 17,130 | yes | smooth |
| 0.4.11, 2,000 asked | 26 s | 7,555 | 4 closed, 2 left, reported | smooth |

Where the time goes now (X, 5,000, alone): reading the 2.7M-triangle sculpt and making the copy 5 s,
engine step 1 under 1 s, four layouts side by side 13 s, finishing pass + mirror 2 s. Without symmetry
the layouts take 23 to 30 s on 40K triangles.

The harness ruler against the sculpt (collapsed to 150K, world space), 5,000 asked:

| | faces | poles | loops off (deg) | corners off (deg) | bent corners % | detail lost (per mille) |
|---|---|---|---|---|---|---|
| Exoside 1.4 | 16,838 | 209 | 7.6 | 6.3 | 0.40 | 0.54 |
| Quadre 0.4.7, X | 24,312 | 1,701 | 16.4 | 14.7 | 4.52 | 3.42 |
| Quadre 0.4.11, X | 7,970 | 424 | 13.9 | 11.3 | 2.29 | 2.30 |
| Quadre 0.4.11, none | 9,067 | 541 | 14.4 | 13.6 | 2.78 | 1.89 |

Six-case suite (MEAN row; the engine's patch layout shifts with any change to its input, so read the mean):

| | 0.4.7 | 0.4.8 to 0.4.11 |
|---|---|---|
| Loops off the form (deg) | 10.48 | 10.03 |
| Corner error (deg) | 6.27 | 6.08 |
| Badly bent corners (%) | 0.16 | 0.13 |
| Poles | 69.7 | 68.0 |
| Sculpt detail lost (per mille) | 0.80 | 0.79 |

0.4.8 moved the Chibi and the bucket (both overshoot the first voxel pass, so they used to get the coarser
second pass and now get the finer first pass collapsed): Chibi 5,000 X loops 9.4 -> 8.6, corners 5.2 ->
4.2; bucket poles 91 -> 70, corners 6.8 -> 7.1. Suzanne (never simplified) is identical. 0.4.9, 0.4.10
and 0.4.11 left every suite number where 0.4.8 put it.

## Checked

- Suite before and after each of the four changes (tables above).
- The armor at 5,000 with and without X, at 2,000, and at 15,000 with X; holes located by hand (all at the
  recess wall, none at the seam); shading counted (every face smooth).
- `ab_harness/test_child.py`: all five cases pass (normal run; fallback inside Blender gives the same
  mesh; a child that dies; Esc during the layouts; the hang stopped at the 8 s test limit), no child left.
- Zip built and installed with the real installer; panel and a press checked in David's open Blender 5.2.

## Not checked / known

- **Quality on hard-edged thin shells is still Exoside's**, clearly (ruler above; the ragged band of
  5-poles along the recess wall in every Quadre result, see the picture sheet). Today fixed "can't get it
  done"; the loops / corners / detail gap on this kind of shape is the adaptive-sizing and hard-edge work
  (parity plan Phase 3, crease lines design).
- **The engine's floor on this shape is about 7,500 faces.** Asked 2,000 it still delivers 7,555; the
  finish message says so ("you asked for 2,000").
- One non-manifold edge on the mirror seam in every symmetric result, 0.4.7 included: the mirror step
  welds two seam edges into one there. Pre-existing, not touched.
- A student who pre-decimates a thin shell to under 100K triangles still gets the old path: the
  operator's own 35-degree test marks thousands of edges on a decimated sculpt and the engine rebuilds at
  up to 169K triangles (measured: 211 s, or the 300 s limit). The crease-lines design owns that.
- The eleven-shape benchmark was not rerun (dense inputs need rebuilding from the private key).
- Windows: still unobserved; the child-process change is one optional argument.
- Timings are from the M3 iMac with the suite running alongside unless marked; the laptop's M4 will differ.
