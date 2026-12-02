# Work order R3b: the corrected side rule (for Opus 5.5; written by Fable, 2026-11-11, iMac)

**Goal.** Correct the first R3 build so a point's side comes from the original surface and never from the
working mesh. Read section 12 of
`SOFTWARE/CADRE_REMESHER/QUADRE_ENGINE_REBUILD_RUNAWAY_FIX_DESIGN_2026-11-10.md` first: it is the specification.
The first build is still in the working tree, uncommitted, on top of bf99559 (saved as
`/Volumes/BAYUS25_26/QUADRE_CORPUS/_runs/r3_2026-11-11/r3_attempt1.patch`). You change it in place.

**Before starting, all must hold (else stop and report):** `Davids-iMac`; the drive mounted;
`git -C /Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE/QUADRE_ENGINE log --oneline -1` starts `bf99559`;
`git -C ... status --short` lists exactly the three `src/` files; `git -C ... diff` equals `r3_attempt1.patch`
(compare with `diff`); `pgrep -fl "quadre_engine|isotropic_remesh"` prints nothing.

**Files you may change (only these):** `src/quadre_remeshing.cpp`, and the other two only if a comment needs it.

**The change (all only when `guard_ && guard_->side && use_projection_`).**
1. A class member `VertexProperty<Point> vside_;` (the home direction). In `preprocessing()`, after the reference
   mesh and search tree are built: `vside_ = mesh_.add_vertex_property<Point>("v:r3_side");` and for every vertex
   `vside_[v] = vnormal_[v]` (at that moment `vnormal_` is the original surface's own vertex normal). In
   `postprocessing()`: remove it if it exists. When side is off the property is never added.
2. `project_with`: after setting `vnormal_[v]`, `if (vside_) vside_[v] = kd_tree_->face_normal(f);`.
3. `tangential_smoothing`: the first snap uses `vside_[v]` in place of `vnormal_[v]`; the last snap uses `vside_[v]`
   in place of `saved[v]`; delete the `saved` property and its copy loop.
4. `split_long_edges`: `ns = vside_[v0] + vside_[v1]` in place of the `vnormal_` sum (still read BEFORE
   `mesh_.add_vertex`, into local copies, since adding a vertex can move the property's storage). After the
   split: on the crease branch (`is_feature`), `vside_[vnew] = ns` normalized when its length is 0.1 or more,
   else `ns` as it is. On every other branch `project_with` sets it.
5. Nothing else changes: `nearest_side`, `snap_side`, `snap_search`, the -0.3 test, the counts, rule A and B of R2
   (they keep `vnormal_`), `count_inside_edges`, the options and the printed line.

**Build** as in the R3 work order (`tools/env.sh`, `cmake --build .../build --target isotropic_remesh`).

**Tests.** Outputs under `/Volumes/BAYUS25_26/QUADRE_CORPUS/_runs/r3b_2026-11-11/` (make it). Copy the r3 folder's
scripts (`run5_r3.sh`, `run_t3.sh`, `run_t4.sh`, `run_t5_r3.sh`) and `inputs/` and adapt the output paths; run the
SAME tests T1, T2, T2b, T3, T4, T5, T6 as `QUADRE_ENGINE_R3_WORK_ORDER_2026-11-11.md` with the same must-holds
(T1's folder name is `r3b_off`). One run at a time, every run through `tl.sh`, limits as before (300 s for the
suite shapes, 60 s for the rest).
- **Added must-hold:** the bracket with BOTH ends.
- **Added to record:** for every SIDE run that was killed in the first build, whether it now ends.

**Report (final message, and saved as `r3b_2026-11-11/R3B_REPORT.md`):** `git diff --stat` against bf99559; the same
table as R3's report with three `inside` columns beside the new numbers: R2 report-only, R2 guard-only, R3 first
build BOTH (from `R3_REPORT.md`); triangles beside R2 guard-only's for the plates and the bracket; each must-hold
PASS or FAIL; surprises in plain words; what you did not verify. No em dashes.

**Do not:** commit; touch anything outside the three files; change -0.3, 0.1, 0.25, 0.45; touch the slides (R4);
add flipping (R5); run Blender; install or delete anything; run two heavy jobs at once; edit the probe folder.

**Stop and report at once, without trying a fix, if:** T1, T2 or T2b is not identical; the ball or capsule rescues
anything or differs; a BOTH run in T4 or T5, or the bracket with BOTH, does not end. If `inside` does not fall,
that is not a stop: finish and report.
