# Work order R4: shorter slides, a snap after each (for Opus 5.5; written by Fable, 2026-11-11, iMac)

**Goal.** In the engine's own copy of the remeshing class, limit each slide of `tangential_smoothing` to half a
target edge and snap every moved point back to the surface after each slide, behind a new opt-in switch
`--short-slides`. The specification is section 15 of
`/Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE/CADRE_REMESHER/QUADRE_ENGINE_REBUILD_RUNAWAY_FIX_DESIGN_2026-11-10.md`;
read sections 8 and 12 to 15 first. Do not change its numbers (0.5; and R2/R3's -0.3, 0.1, 0.25, 0.45).
R3 (commit af1c010) is the base; read its code in `tangential_smoothing`, `project_with`, `snap_search` first.

**Before starting, all must hold (else stop and report):** `scutil --get LocalHostName` prints `Davids-iMac`;
`/Volumes/BAYUS25_26` is mounted; `git -C /Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE/QUADRE_ENGINE log --oneline -1`
starts `af1c010` and `status --short` prints nothing; `pgrep -fl "quadre_engine|isotropic_remesh"` prints nothing.

**Files you may change (only these three):**
`SOFTWARE/QUADRE_ENGINE/src/quadre_remeshing.cpp`, `src/quadre_remeshing.h`, `src/isotropic_remesh.cpp`.

**The change.**
1. `RemeshGuard` (header): add `bool slides = false;`, `long clamped = 0;`, `double longest_slide = 0;` with a
   one-line comment "Step R4". The class keeps its guard pointer when any of `guard`, `report`, `side`, `slides`
   is set (`uniform_remeshing`, the line that sets `guard_`).
2. `tangential_smoothing`: `const bool slides = guard_ && guard_->slides && use_projection_;`. When `slides`:
   - in BOTH branches, just before `update[v] = u;`: `len = norm(u)`; `guard_->longest_slide = max(..., len)`;
     if `len > 0.5 * target_edge_length_`: `u *= (0.5 * target_edge_length_ / len)` and `++guard_->clamped`;
   - after the "update vertex positions" loop and the existing `vertex_normals(mesh_);` (leave both where they
     are), a new loop over vertices: for each `v` that is not boundary and not locked, snap exactly as the
     opening loop does (`side` ? `project_with(v, snap_search(points_[v], vside_[v]))` : `project_to_reference(v)`);
   - the closing "project at the end" loop is skipped (`if (use_projection_ && !slides)`).
   When `slides` is false every line executes exactly as at af1c010.
   `vside_` only exists when `--snap-side` is on (see `preprocessing`); `--short-slides` alone must not create
   or read it.
3. `isotropic_remesh.cpp`: option `--short-slides` (usage text and header comment); the `rebuild:` line is printed
   when any of the four options is set and gains `; slides clamped=%ld longest=%.4g` at its end ONLY when
   `--short-slides` is set (so the lines of the other three options stay exactly as at af1c010).

**Build.** `source /Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE/QUADRE_ENGINE/tools/env.sh` then
`cmake --build /Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE/QUADRE_ENGINE/build --target isotropic_remesh`.
No new warnings from the three files.

**Tests. Outputs under `/Volumes/BAYUS25_26/QUADRE_CORPUS/_runs/r4_2026-11-11/` (make it). One run at a time.
Every run through `SOFTWARE/CADRE_REMESHER/ab_harness/tl.sh <seconds>`. R3's scripts and inputs are in
`/Volumes/BAYUS25_26/QUADRE_CORPUS/_runs/r3c_2026-11-11/` (`run5_r3b.sh <out> <four|five> <flags>`, `run_t3.sh`,
`run_t4.sh`, `run_t5_r3b.sh`, `inputs/`): copy them into the r4 folder and re-point the output path there; do
not edit them in place. Below: SLIDES = `--short-slides`; SS = `--snap-side --short-slides`;
ALL = `--inside-guard --snap-side --short-slides`.**

- **T1, switches off (must hold).** The five shapes with no switch (`five`): `shasum` equal to
  `stage1_2026-11-10_r1/before/SHA256SUMS.txt`. Then the four suite shapes (`four`) with `--inside-guard --snap-side`:
  every OBJ identical (`cmp`) to `r3c_2026-11-11/both/`. Then `five` with `--inside-report`: OBJs identical to
  `r3c_2026-11-11/report/` and the five `rebuild:` lines identical to the ones in its logs.
- **T3, ball and capsule.** `--edge 0.5 --iters 10 --feature 30`, with off, SS and ALL. Must hold for SS and ALL:
  rescued=0, none=0, inside=0, triangles within 3 percent of off. Record clamped and longest.
- **T4, 635748.** As `run_t4.sh` (three edges, 60 s limit), with SLIDES, SS and ALL (9 runs). Must hold: the three
  ALL runs END. Record the rest.
- **T5, the plate ladder.** As `run_t5_r3b.sh` (five thicknesses, two edges, 60 s limit), with SS and ALL (20
  runs). Must hold: every ALL run ENDS with inside=0.
- **T6, the four suite shapes.** `run5 <out> four` with SS and with ALL (8 runs). Must hold: bracket ALL ends,
  inside=0, triangles within 2 percent of 71,810; Goblin Armor ends inside 60 s with SS and with ALL, triangles
  within 5 percent of `r3c_2026-11-11/both/goblin.obj`'s count. Record Chibi and bucket.

**Report (your final message, and the same text saved as `r4_2026-11-11/R4_REPORT.md`):** the `git diff --stat`
(against af1c010); one table for T1 to T6 with, per run: ended or killed, seconds, triangles, A, B, far, inside,
longest_inside, rescued, none, farthest, clamped, longest slide; for T4, T5 and T6 put R3's numbers for the same
run (from the logs in `r3c_2026-11-11/t4`, `t5`, `both`, `side`) in extra columns for inside, rescued, farthest,
triangles and seconds; each "must hold" as PASS or FAIL; anything that surprised you, in plain words; what you
did not verify. No em dashes. Also save the change as `r4_2026-11-11/r4.patch` (`git diff`).

**Do not:** commit (Fable checks, then commits); touch `external/`, `CMakeLists.txt`, the engine CLI, or anything
under `SOFTWARE/` outside the three files; change any threshold; touch cutting, merging or flipping; add
flipping of inside edges (R5); run Blender; install or delete anything; run two heavy jobs at once.

**Stop and report at once, without trying a fix, if:** T1 is not identical after one honest look for a plain
mistake in your own change; any ALL run in T4, T5 or T6 does not end; the bracket or the armor fails its
must-hold; anything needs a file outside the three. If `inside` on 635748 does not fall, or a plate's `inside`
is not 0, that is NOT a reason to try a fix: finish the tests and report the numbers.
