# Work order R3: snap to the right side (for Opus 5.5; written by Fable, 2026-11-11, iMac)

**Goal.** In the engine's own copy of the remeshing class, make the snap back onto the original surface accept
only a face on the point's own side, behind a new opt-in switch `--snap-side`. The specification is section 11 of
`SOFTWARE/CADRE_REMESHER/QUADRE_ENGINE_REBUILD_RUNAWAY_FIX_DESIGN_2026-11-10.md`; read sections 8 to 11 first.
Do not change its numbers (-0.3, 0.1). R2 (commit bf99559) is the base; read its code first.

**Before starting, all must hold (else stop and report):** `scutil --get LocalHostName` prints `Davids-iMac`;
`/Volumes/BAYUS25_26` is mounted; `git -C /Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE/QUADRE_ENGINE log --oneline -1`
starts `bf99559` and `status --short` prints nothing; `pgrep -fl "quadre_engine|isotropic_remesh"` prints nothing.

**Files you may change (only these three):**
`SOFTWARE/QUADRE_ENGINE/src/quadre_remeshing.cpp`, `src/quadre_remeshing.h`, `src/isotropic_remesh.cpp`.

**The change.**
1. `RemeshGuard` (header): add `bool side = false;` and `long rescued = 0, none = 0; double farthest = 0;`. The class
   keeps a guard pointer when any of `guard`, `report`, `side` is set (today: guard or report).
2. `TriangleKdTree`: a `std::vector<Point> face_normals_` filled in the constructor beside `face_points_`
   (normalized cross product of the face's two edges; a degenerate face gets the zero vector, which passes the
   side test). A public `Point face_normal(Face f) const`. A second query
   `NearestNeighbor nearest_side(const Point& p, const Point& n) const` with its own recursion: identical to
   `nearest_recurse` except that a face with `dot(face_normals_[f.idx()], n) <= -0.3` is skipped before its
   distance is computed. If nothing passes, the returned `face` is invalid (`!face.is_valid()`). Do not alter
   `nearest` or `nearest_recurse`.
3. A private helper, e.g. `NearestNeighbor snap_search(const Point& p, const Point& n)`: `nn = nearest(p)`; if
   `dot(face_normal(nn.face), n) > -0.3` return it; else `nn2 = nearest_side(p, n)`; if `nn2.face` is valid:
   `++rescued`, `farthest = max(farthest, norm(p - nn2.nearest))`, return `nn2`; else `++none`, return `nn`.
4. `tangential_smoothing`, only when `guard_ && guard_->side && use_projection_`:
   - first projection loop: `project_with(v, snap_search(points_[v], vnormal_[v]))` in place of
     `project_to_reference(v)`;
   - right after that loop, save every vertex's `vnormal_` into a temporary vertex property (add it, remove it at
     the end, like `update`);
   - last projection loop: `project_with(v, snap_search(points_[v], saved[v]))`.
   Nothing else in the sliding step changes (R4 is the step that touches the slides).
5. `split_long_edges`, only when side is on, projection on, the edge not a crease: the new point's carried normal
   is `ns = vnormal_[v0] + vnormal_[v1]`; if `norm(ns) < 0.1` snap as today; else normalize it and place the new
   vertex with the side rule. When `--inside-guard` is also on, keep R2's look exactly as it is (plain `nearest`
   for the test); if the cut goes ahead, reuse that `nn` when it passes the side test, otherwise use
   `nearest_side` (count rescued / none / farthest the same way). Read `v0`, `v1` normals BEFORE `mesh_.split`.
6. `isotropic_remesh.cpp`: option `--snap-side` (usage text and header comment); the `rebuild:` line is printed when
   any of the three options is set and gains `; snaps rescued=%ld none=%ld farthest=%.4g` at its end.
   With none of the three options the program prints exactly what it prints today.

**Build.** `source /Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE/QUADRE_ENGINE/tools/env.sh` then
`cmake --build /Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE/QUADRE_ENGINE/build --target isotropic_remesh`.
No new warnings from the three files.

**Tests. Outputs under `/Volumes/BAYUS25_26/QUADRE_CORPUS/_runs/r3_2026-11-11/` (make it). One run at a time. Every
run through `SOFTWARE/CADRE_REMESHER/ab_harness/tl.sh <seconds>`. R2's scripts and inputs are in
`/Volumes/BAYUS25_26/QUADRE_CORPUS/_runs/r2_2026-11-11/` (`run5_r2.sh`, `run_t5.sh`, `make_plate.py`,
`make_ball_capsule.py`, the plates, ball and capsule it made): copy and adapt them into the r3 folder, do not
edit them in place. Below, SIDE = `--snap-side`, BOTH = `--inside-guard --snap-side`.**

- **T1, switches off.** `/Volumes/BAYUS25_26/QUADRE_CORPUS/_runs/stage1_2026-11-10_r1/run5.sh r3_off`, then `diff` of
  `before/SHA256SUMS.txt` against `r3_off/SHA256SUMS.txt` must print nothing.
- **T2, report only.** The five with `--inside-report`: checksums equal to `before/`, and the five `rebuild:` lines
  equal to R2's `report/` lines apart from the new `snaps rescued=0 none=0 farthest=0` tail.
- **T2b, R2 unchanged.** 635748 (`.s1in` input and flags as in R2's T4) at `--edge 0.744569208` with `--inside-guard`
  only: the OBJ must be identical (`cmp`) to R2's `t4/guard_0.744569208.obj`.
- **T3, ball and capsule.** R2's ball and capsule at `--edge 0.5 --iters 10 --feature 30`, with SIDE and with BOTH.
  Must hold: rescued=0, none=0, and each OBJ identical (`cmp`) to R2's switch-off OBJ.
- **T4, 635748.** `.s1in` input, flags `--iters 10 --feature 30 --feature-min-len 4.52600204`, at edges 0.744569208,
  0.496379472 and 0.744569, each with SIDE and with BOTH, limit 60 s. Must hold: the three BOTH runs END. The SIDE
  runs: record ended or killed (not a must-hold).
- **T5, the plate ladder.** T = 3, 1.5, 0.75, 0.4, 0.2, edges 0.5 and 0.745, flags as in R2's T5, each with SIDE and
  with BOTH (20 runs), limit 60 s. Must hold: every BOTH run ENDS.
- **T6, the four suite shapes.** The first four commands of `run5.sh` with SIDE and with BOTH (8 runs). Nothing must
  hold; record the line and whether each OBJ is identical to `before/`.

**Report (your final message, and the same text saved as `r3_2026-11-11/R3_REPORT.md`):** the `git diff --stat`
(against bf99559); one table for T1 to T6 with, per run: ended or killed, seconds, triangles, A, B, far, inside,
longest, rescued, none, farthest; for T4, T5 and T6 put R2's `inside` numbers (report-only and guard-only, from
`r2_2026-11-11/R2_REPORT.md`) in two extra columns beside the new ones; each "must hold" as PASS or FAIL;
anything that surprised you, in plain words; what you did not verify. No em dashes.

**Do not:** commit (Fable checks, then commits); touch `external/`, `CMakeLists.txt`, the engine CLI, or anything
under `SOFTWARE/` outside the three files; change -0.3, 0.1, 0.25 or 0.45; shorten the slides or snap between
them (that is R4); add flipping (R5); run Blender; install or delete anything; run two heavy jobs at once.

**Stop and report at once, without trying a fix, if:** T1, T2 or T2b is not identical after one honest look for a
plain mistake in your own change; the ball or capsule rescues anything or differs; a BOTH run in T4 or T5 does
not end; anything needs a file outside the three. If `inside` does not fall, that is NOT a stop: finish the
tests and report the numbers.
