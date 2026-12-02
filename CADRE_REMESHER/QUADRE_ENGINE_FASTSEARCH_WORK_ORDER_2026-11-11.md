# Work order: a fast nearest-face search, `--fast-search` (for Opus 5.5; written by Fable, 2026-11-11, iMac)

**Goal.** Add a second nearest-face index (a bounding box tree) beside PMP's `TriangleKdTree` in the engine's
remeshing class, opt-in, giving the same answers, fast on CAD shapes. The specification is section 23 of
`/Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE/CADRE_REMESHER/QUADRE_ENGINE_REBUILD_RUNAWAY_FIX_DESIGN_2026-11-10.md`;
read sections 21 to 23 first, then `TriangleKdTree` and every use of `kd_tree_` in `src/quadre_remeshing.cpp`.
Base: engine commit 14b5e7e.

**Before starting, all must hold (else stop and report):** `scutil --get LocalHostName` prints `Davids-iMac`;
`/Volumes/BAYUS25_26` is mounted; `git -C /Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE/QUADRE_ENGINE log --oneline -1`
starts `14b5e7e` and `status --short` prints nothing; `pgrep -fl "build/quadre_engine|build/isotropic_remesh"` prints
nothing.

**Files you may change (only these four):** in `SOFTWARE/QUADRE_ENGINE/src/`: `quadre_remeshing.cpp`,
`quadre_remeshing.h`, `isotropic_remesh.cpp`, `quadre_engine_cli.cpp`.

**The change.**
1. A small abstract interface (e.g. `struct SurfaceSearch`) with virtual `nearest(p)`, `nearest_side(p, n)`,
   `face_normal(f)` and a virtual destructor, returning the existing `NearestNeighbor` (move that struct out of
   `TriangleKdTree` if needed). `TriangleKdTree` derives from it; its code and results do not change.
2. `TriangleBvh`, as section 23 says: one leaf per triangle; median split of centres along the longest axis of the
   centres' box (`std::nth_element`); leaves of 8 or fewer; nodes in one flat `std::vector`, each with the box of
   its triangles' corners; search visits the nearer child first and skips a node whose box distance (squared) is
   not less than the best so far; leaves call the SAME point-to-triangle function `TriangleKdTree` calls; an
   answer replaces the best only when strictly closer. `face_points_` and `face_normals_` filled exactly as
   `TriangleKdTree` fills them (degenerate face = zero normal). `nearest_side` skips a face when
   `dot(face_normals_[f], n) <= -0.3` before computing its distance and returns an invalid face if none passed.
3. `RemeshGuard`: `bool fast = false;` (comment "fast nearest-face search, section 23"). The class keeps its guard
   pointer when any of the five flags is set. Where the tree is built (`preprocessing`): `TriangleBvh` when
   `guard_ && guard_->fast`, else `TriangleKdTree` exactly as today. `kd_tree_` becomes
   `std::unique_ptr<SurfaceSearch>`.
4. A free function declared in the header, e.g.
   `void search_selftest(const SurfaceMesh& mesh, long n, unsigned seed);` that builds both indexes on `mesh` and
   prints what section 23 says: for `nearest` and for `nearest_side`, on n points near the surface (a random
   point on a random face, moved up to 5 percent of the diagonal in a random direction) and n points anywhere in
   the box grown by 10 percent: the count of answers whose distance differs by more than 1e-6 of the diagonal,
   the count where one index found a face and the other none, the largest difference, and each index's build
   time and query time. Fixed seed, so runs repeat.
5. `isotropic_remesh.cpp`: `--fast-search` sets `guard.fast` (usage text, header comment). The `rebuild:` line is
   printed when any flag is set and does NOT change its text. `--search-selftest N`: read the input, triangulate
   as the program already does for a rebuild, call the self-test, exit 0 (no output mesh is written; accept and
   ignore the output path if one is given).
6. `quadre_engine_cli.cpp`: option `--s1-fast` (off by default) that adds `--fast-search` to both rebuild commands,
   in the same two places `--s1-guard` adds its three; one usage line; JSON `"s1_fast": true|false` right after
   `"s1_guard"`.

**Build.** `source /Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE/QUADRE_ENGINE/tools/env.sh` then
`cmake --build /Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE/QUADRE_ENGINE/build --target isotropic_remesh quadre_engine`.
No new warnings from the four files.

**Tests. Outputs under `/Volumes/BAYUS25_26/QUADRE_CORPUS/_runs/fast_2026-11-11/` (make it). One run at a time, each
through `SOFTWARE/CADRE_REMESHER/ab_harness/tl.sh`. Put the loops in scripts in that folder and run them in the
background. Scripts and inputs to copy and re-point (never edit in place): `/Volumes/BAYUS25_26/QUADRE_CORPUS/_runs/r6a_2026-11-11/`
(`run5_r4.sh <out> <four|five> <flags>`, `run_t3.sh`, `run_t4.sh`, `run_t5.sh`, `inputs/`). ALL =
`--inside-guard --snap-side --short-slides`; FAST = `--fast-search`.**

- **T1, switch off (must hold).** `five` with no switch: checksums equal to
  `stage1_2026-11-10_r1/before/SHA256SUMS.txt`. `four` with ALL: every OBJ identical (`cmp`) to `r6a_2026-11-11/all/`.
  `four` with `--inside-guard --snap-side`: identical to `r3c_2026-11-11/both/`.
- **T2, the self-test (must hold: 0 differing answers, 0 found-against-none, on every shape).**
  `--search-selftest 200000` on `stage1_2026-11-10_r1/inputs/bracket.s1in.obj`, `.../goblin.s1in.obj`, and
  `thingi10k/tier1_obj/52137.obj`, `500118.obj`, `76143.obj`, `271875.obj`. Record the timings of both indexes.
- **T3, the rules with the fast search (must hold as listed).** `four` with ALL FAST: bracket inside=0 and
  triangles within 2 percent of 71,538; Goblin Armor triangles within 5 percent of 70,482; all four end. `run_t3`
  adapted (ball, capsule with ALL FAST): rescued 0, inside 0. `run_t4` adapted (635748, three edges, ALL FAST):
  all end, inside 0. `run_t5` adapted (plate ladder, ALL FAST): every rung ends with inside 0. The tetrahedron
  (`52137.obj --edge 0.572599 --iters 10` ALL FAST): ends inside 40 s. For every run record seconds and triangles
  beside the same run without FAST (logs in `r6a_2026-11-11/`), and whether the OBJ is byte-identical to it.
- **T4, speed on the slow shapes (record only), rebuild program alone, 120 s limit, ALL then ALL FAST:**
  `500118.obj --edge 0.943478 --iters 10 --feature 30`; `271875.obj --edge 1.91338 --iters 10 --feature 30`; and the
  fifteen of `r4b_2026-11-11/fifteen/run_fifteen.sh` (copy it; ALL FAST only, 60 s limit as there), with the times
  from `r4b_2026-11-11/fifteen/summary.txt` beside the new ones.
- **T5, FAST alone on the five (record only).** `five` with FAST only: per shape, is the OBJ identical to the
  no-switch one, triangles, seconds.
- **T6, the engine (must hold: status ok on all four).** The four suite inputs through `quadre_engine` with
  `--count 5000 --s1-cap 90 --s1-guard --s1-fast --json ...` (as in `s1guard_2026-11-11/suite.sh`), and once with no
  switch on the bucket: quad OBJ identical (`cmp`) to `s1guard_2026-11-11/base/bucket.obj`.

**Report (your final message, and saved as `fast_2026-11-11/FAST_REPORT.md`):** `git diff --stat`; a table per
test; each must-hold PASS or FAIL; the speed numbers side by side; surprises in plain words; what you verified by
running against what you inferred; what you did not do. No em dashes. Save the change as `fast_2026-11-11/fast.patch`.

**Do not:** commit; touch any other file; change `TriangleKdTree`'s behaviour or any threshold or default; add
threads; run Blender; install or delete anything; run two heavy jobs at once.

**Stop and report at once, without trying a fix beyond one honest look for a plain mistake in your own change, if:**
T1 is not identical; the self-test reports any differing answer; a plate rung or 635748 is not 0 with ALL FAST.
Slower-than-hoped numbers are not a stop: finish and report them.
