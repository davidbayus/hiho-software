# Work order R2: the look-first rule in cutting (for Opus 5.5; written by Fable, 2026-11-11, iMac)

**Goal.** In the engine's own copy of the remeshing class, make `split_long_edges` look at where the midpoint
would land before it cuts, behind an opt-in switch, and print a count of inside edges in the finished mesh.
The rule is section 9 of `SOFTWARE/CADRE_REMESHER/QUADRE_ENGINE_REBUILD_RUNAWAY_FIX_DESIGN_2026-11-10.md`. Read
sections 8 and 9 of that note first. Section 9 is the specification; do not change its numbers.

**Before starting, all must hold (else stop and report):** `scutil --get LocalHostName` prints `Davids-iMac`;
`/Volumes/BAYUS25_26` is mounted; `git -C /Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE/QUADRE_ENGINE log --oneline -1`
starts `e6f3866` and `status --short` prints nothing; `pgrep -fl "quadre_engine|isotropic_remesh"` prints nothing.

**Files you may change (only these three):**
`SOFTWARE/QUADRE_ENGINE/src/quadre_remeshing.cpp`, `src/quadre_remeshing.h`, `src/isotropic_remesh.cpp`.

**The change.**
1. `quadre_remeshing.h`: a small struct, e.g. `RemeshGuard { bool guard = false; bool report = false; long refused_a = 0,
   refused_b = 0, edges = 0, far = 0, inside = 0; double longest_inside = 0; }`, and an optional last argument
   `RemeshGuard* guard = nullptr` on `quadre::uniform_remeshing` (and through the class). With a null pointer, or
   both flags false, the code path must be the one at e6f3866.
2. `split_long_edges` (line 643): when the guard is on, projection is on and the edge is not a crease: compute
   `m = (p0 + p1) * 0.5f`, `nn = kd_tree_->nearest(m)`, `d = norm(m - nn.nearest)`, `L = norm(p1 - p0)`.
   Rule A: `d > 0.25 L` and `dot(vnormal_[v0], vnormal_[v1]) < 0`: count `refused_a`, skip the edge (do not set
   `ok = false` for it). Rule B: else if `d > 0.45 L`: count `refused_b`, skip. Otherwise cut exactly as today.
   Reusing `nn` for the new vertex's projection is wanted (split `project_to_reference` into the search and the
   part that uses the result) but ONLY if test 1 stays byte-identical; if it does not, call the search twice and
   say so.
3. The finished count: at the end of `uniform_remeshing`, after the last round and its `remove_caps`, BEFORE
   `postprocessing()` (the search tree is freed there), when guard or report is set: over every edge that is not
   a crease, the same `m`, `d`, `L`; `far` when `d > 0.25 L`; `inside` when far and the ends' `vnormal_` dot is
   below 0; `longest_inside`; `edges` = edges looked at. This loop must not change the mesh.
4. `isotropic_remesh.cpp`: options `--inside-report` and `--inside-guard` (add to the usage text and the header
   comment), passed in; after the `result:` line print, only when either is set,
   `rebuild: cuts refused A=%ld B=%ld; finished mesh: %ld edges, far=%ld inside=%ld longest_inside=%.4g`.
   With neither option the program prints exactly what it prints today.

**Build.** `cd` is not needed: `source /Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE/QUADRE_ENGINE/tools/env.sh` then
`cmake --build /Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE/QUADRE_ENGINE/build --target isotropic_remesh`.
No new warnings from the three files.

**Tests. Everything is written under `/Volumes/BAYUS25_26/QUADRE_CORPUS/_runs/r2_2026-11-11/` (make it). One run at
a time, never two side by side. Every run through `SOFTWARE/CADRE_REMESHER/ab_harness/tl.sh <seconds>`.**

- **T1, switches off.** `/Volumes/BAYUS25_26/QUADRE_CORPUS/_runs/stage1_2026-11-10_r1/run5.sh r2_off` (it writes to
  `stage1_2026-11-10_r1/r2_off/`; that one folder is allowed). Then
  `diff stage1_2026-11-10_r1/before/SHA256SUMS.txt stage1_2026-11-10_r1/r2_off/SHA256SUMS.txt` must print nothing.
- **T2, report only.** A copy of `run5.sh` in the r2 folder, output folder `r2_2026-11-11/report/`, each of the five
  commands with `--inside-report` added. Same checksums as `before/` (diff must print nothing). Keep the five
  `rebuild:` lines: they are the baseline damage.
- **T3, ball and capsule.** Write a small script in the r2 folder that makes a triangulated ball (radius 10, about
  2,000 triangles, no poles needed to be nice) and a capsule (radius 5, length 30, about 2,000 triangles), closed,
  outward normals. Run each at `--edge 0.5 --iters 10 --feature 30` with no switch and with `--inside-guard`.
  Must hold: `A=0 B=0`, and the two OBJ files identical (`cmp`).
- **T4, 635748.** Input `/Volumes/BAYUS25_26/QUADRE_CORPUS/_runs/stage1_2026-11-10_probe_s1/whole/t635748_K0.obj.s1in.obj`,
  flags `--iters 10 --feature 30 --feature-min-len 4.52600204`, with `--inside-guard`, at `--edge 0.744569208`,
  `--edge 0.496379472` and `--edge 0.744569`, limit 60 s each. Must hold: all three END with a `result:` line. Also the
  first one with `--inside-report` only, limit 60 s: it is expected to be killed at the limit (the runaway); record
  what happened.
- **T5, the plate ladder.** A copy of
  `/Volumes/BAYUS25_26/QUADRE_CORPUS/_runs/stage1_2026-11-10_probe_s1/instr/r0/make_plate.py` in the r2 folder,
  changed to take the thickness as an argument: boxes 40 x 40 x T for T = 3, 1.5, 0.75, 0.4, 0.2. Each at `--edge 0.5`
  and `--edge 0.745`, flags `--iters 10 --feature 30 --feature-min-len 4.5`, once with `--inside-report` and once with
  `--inside-guard`, limit 60 s each (20 runs). Must hold: every `--inside-guard` run ENDS.
- **T6, the four suite shapes with the guard on.** The first four commands of `run5.sh` with `--inside-guard`, output
  `r2_2026-11-11/guard/`. Nothing must hold here; record `A`, `B`, far, inside, and whether each OBJ is identical to
  `before/` (`cmp`).

**Report (your final message, and the same text saved as `r2_2026-11-11/R2_REPORT.md`):** the `git diff --stat`;
whether the search result is reused or searched twice; one table for T1 to T6 with, per run: ended or killed,
seconds, triangles, A, B, far, inside, longest; each "must hold" as PASS or FAIL; anything that surprised you, in
plain words. No em dashes.

**Do not:** commit (Fable checks, then commits); touch `external/`, `CMakeLists.txt`, the engine CLI, or anything
under `SOFTWARE/` outside the three files; change 0.25 or 0.45; add clearing, flipping or smoothing changes (those
are R3 to R5); run Blender; install or delete anything; start a second heavy run while one is going.

**Stop and report at once, without trying a fix, if:** T1 or T2 is not byte-identical after one honest look for a
plain mistake in your own change; the guard fires on the ball or the capsule; a T4 or T5 guard run does not end;
anything needs a file outside the three.
