# Work order: `quadre_engine --s1-guard` (for Opus 5.5; written by Fable, 2026-11-11, iMac)

**Goal.** Give the whole engine one opt-in switch that passes the three rebuild rules through to the rebuild
program it starts. The specification is section 18 of
`/Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE/CADRE_REMESHER/QUADRE_ENGINE_REBUILD_RUNAWAY_FIX_DESIGN_2026-11-10.md`;
read sections 17 and 18 first. Base: engine commit c5fe86e.

**Before starting, all must hold (else stop and report):** `scutil --get LocalHostName` prints `Davids-iMac`;
`/Volumes/BAYUS25_26` is mounted; `git -C /Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE/QUADRE_ENGINE log --oneline -1`
starts `c5fe86e` and `status --short` prints nothing; `pgrep -fl "quadre_engine|isotropic_remesh"` prints nothing.

**File you may change (only this one):** `SOFTWARE/QUADRE_ENGINE/src/quadre_engine_cli.cpp`.

**Step 0, BEFORE changing anything (the switch-off baseline).** Make
`/Volumes/BAYUS25_26/QUADRE_CORPUS/_runs/s1guard_2026-11-11/`. With the c5fe86e `build/quadre_engine` as it is, run
the whole engine on the four suite inputs in `/Volumes/BAYUS25_26/QUADRE_CORPUS/_runs/stage1_2026-11-10_r1/inputs/`
(`chibi.s1in.obj`, `bucket.s1in.obj`, `bracket.s1in.obj`, `goblin.s1in.obj`) into `base/`:
`quadre_engine <in> base/<name>.obj --count 5000 --s1-cap 90 --json base/<name>.json > base/<name>.log 2>&1`,
each through `SOFTWARE/CADRE_REMESHER/ab_harness/tl.sh 900`, one at a time. Then run the Chibi a second time into
`base2/` and `cmp` the two quad OBJs: if the engine is not repeatable run to run, say so in the report and use
"same quads, same status" in place of byte-identical for T1.

**The change.**
1. A `bool s1_guard = false;` beside the other options; `else if (a == "--s1-guard") s1_guard = true;`; one usage
   line near `--s1-bin`: `--s1-guard     the rebuild looks before it cuts, snaps to the right side and slides short (opt-in)`.
2. In the main rebuild loop, after the features arguments are added to `s1_args` and before `run_capped`: when
   `s1_guard`, push `--inside-guard`, `--snap-side`, `--short-slides`.
3. In `run_s1_plain`: build the argument list as a named vector, the same three pushed when `s1_guard`.
4. After the line that prints `S1: working mesh ...`: when `s1_guard`, read `s1_log`, take the last line starting
   with `rebuild:` and print `S1: <that line>`; print nothing if there is none.
5. JSON: `"s1_guard": true|false` directly after the `"s1"` field.

**Build.** `source /Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE/QUADRE_ENGINE/tools/env.sh` then
`cmake --build /Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE/QUADRE_ENGINE/build --target quadre_engine`. No new warnings.

**Tests (same folder; one run at a time; every run through `tl.sh`).**
- **T1, switch off (must hold).** The four suite shapes as in step 0 into `off/`. Each quad OBJ identical (`cmp`) to
  `base/` (or, if step 0 showed the engine is not repeatable, same status and same quad count). The log's `S1:`
  lines identical to `base/`.
- **T2, switch on, suite (must hold: all four end with status ok).** The same four with `--s1-guard` into `on/`.
  Record per shape, on beside off: status, quads, the `S1: working mesh` line, the `S1: rebuild:` line, any
  fallback the log reports, total seconds.
- **T3, 635748 (must hold: with `--s1-guard` the log shows `S1: working mesh` at the first edge, no retry).** Whole
  engine on `/Volumes/BAYUS25_26/QUADRE_CORPUS/thingi10k/tier1_obj/635748.obj`, `--count 5000 --s1-cap 90 --json`,
  with `--s1-guard`, limit 900 s. Record everything after the rebuild: status, error text if any, quads, seconds.
  The switch-off result already exists: `stage1_2026-11-10_rerun/today/t635748_K0.json` (failed in the rebuild
  after 180 s); do not rerun it.
- **T4, the fifteen (record only).** The shapes listed in
  `/Volumes/BAYUS25_26/QUADRE_CORPUS/_runs/stage1_2026-11-10_probe_s1/instr/fourteen_edges.txt` (ids in column 1,
  inputs `thingi10k/tier1_obj/<id>.obj`; skip 940414, its input has 1.2 million triangles), whole engine with
  `--s1-guard`, `--count 5000 --s1-cap 90 --json`, limit 600 s each, into `fifteen/`. Per shape: did it get past
  the rebuild (and at which edge), the `S1: rebuild:` line, final status and error text, quads, seconds. The
  switch-off results are in `stage1_2026-11-10_rerun/today/t<id>_K0.json`: put their status beside the new one.
  Fable's by-hand rebuild results for the same shapes are in `r4b_2026-11-11/fifteen/summary.txt`.

**Report (your final message, and the same text saved as `s1guard_2026-11-11/S1GUARD_REPORT.md`):** the
`git diff --stat`; whether the engine is repeatable (step 0); one table per test; each "must hold" as PASS or
FAIL; anything that surprised you, in plain words; what you verified by running and what you inferred; what you
did not do. No em dashes. Save the change as `s1guard_2026-11-11/s1guard.patch`.

**Do not:** commit (Fable checks, then commits); touch any file but the one named; change the rebuild program or
any threshold; change `--s1-cap` or any default; run Blender; install or delete anything; run two heavy jobs at
once.

**Stop and report at once, without trying a fix, if:** T1 fails after one honest look for a plain mistake in your
own change; a suite shape with the switch on does not end with status ok (finish T2 for the other shapes first,
then stop: do not go on to T3 and T4); anything needs a second file. A shape in T4 failing AFTER the rebuild is
not a stop: record it and go on.
