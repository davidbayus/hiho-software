# Work order: the fallback order, hard edges before the form term (for Opus 5.5; written by Fable, 2026-11-24, iMac)

**Goal.** One small change in one function, then tests. When a quad layout fails and hard edges are in it, the
engine today switches the form term off first and only then tries the hard-edge retry. Change the order so the
hard-edge retry runs first with the form term kept, and the form term is dropped after it. The specification and
the evidence are section 13 of
`/Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE/CADRE_REMESHER/QUADRE_ENGINE_STAGE1_NOTES_2026-11-10.md`. Read that
section, then `run_base` in `src/quadre_engine_cli.cpp` (the lambda that starts near line 684, to its end near
line 778). Base: engine commit 7deb273.

Short names:

    E   = /Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE/QUADRE_ENGINE
    C   = /Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE/CADRE_REMESHER
    H   = $C/ab_harness
    S1  = $H/work/stage1_2026-11-10
    R   = /Volumes/BAYUS25_26/QUADRE_CORPUS/_runs
    SRC = /Volumes/BAYUS25_26/QUADRE_CORPUS/thingi10k/tier1_obj
    F   = $R/formorder_2026-11-24        (new; you make it; all outputs and your scripts go here)

**Before starting, all must hold (else stop and report):**
- `scutil --get LocalHostName` prints `Davids-iMac`; `/Volumes/BAYUS25_26` is mounted.
- `git -C $E log --oneline -1` starts `7deb273` and `git -C $E status --short` prints nothing.
- `pgrep -fl "quadre_engine|isotropic_remesh"` prints nothing.
- `$F` does not exist yet. `df -g /` shows 4 or more GB available.

**Rules.** Scripts start with `export PATH=/usr/bin:/bin:/usr/sbin:/sbin:$PATH`. Absolute paths; `git -C $E ...`.
One engine run at a time. Never run with the working directory in a folder that holds `operator.py`. The only file
you may change outside `$F` is `$E/src/quadre_engine_cli.cpp`.

One engine run (it adds `--count 5000 --calign --form <K> --json`, a 300 s limit and the timing report; read it):

    $S1/run_form.sh <out_dir> <tag> <input.obj> <K> [extra flags]

ALL4 below means K = 1 with the extra flags `--count-requantize --s1-guard --s1-fast`.

## Step A. Before the change (today's build)

Into `$F/before/`, one at a time:

| tag | input | K | extra flags |
|---|---|---|---|
| chibi_all4 | `$H/work/input/B01_chibi_ref_world.obj` | 1 | `--count-requantize --s1-guard --s1-fast` |
| bucket_all4 | `$H/work/input/B02_bucket_ref_world.obj` | 1 | same |
| firstsculpt_all4 | `$H/work/input/B06_firstsculpt_ref_world.obj` | 1 | same |
| alientree_all4 | `$H/work/input/B07_alientree_ref_world.obj` | 1 | same |
| studentB_all4 | `$H/work/input/B10_studentB_ref_world.obj` | 1 | same |
| goblin_all4 | `$C/AB_2026-11-06/goblin_ref_150k_world.obj` | 1 | same |
| bracket_all4 | `$H/work/input/B08_bracket_ref_world.obj` | 1 | same |
| bucket_gf | bucket | 0 | `--s1-guard --s1-fast` |
| bracket_gf | bracket | 0 | `--s1-guard --s1-fast` |
| bracket_plain | bracket | 0 | (none) |
| t76901_all4 | `$SRC/76901.obj` | 1 | `--count-requantize --s1-guard --s1-fast` |

For four corpus shapes the "before" already exists from this afternoon's stopped run, same build, same flags; do
not rerun them: `$R/all4_2026-11-24/corpus_all4/t<id>_K1.log` and `.obj` for 107067, 225959, 1382593, 635748.

## Step B. The change

In `run_base`, today:

```cpp
        BaseOutcome o = base_in_child(s, field_calign, adaptivity);
        ++passes;
        // Stage 1 (2026-11-10): never worse than today. ... (three comment lines)
        if (!o.ok && form_now > 0) {
            std::printf("form: the quad layout failed with the form term on this shape (%s); trying today's field\n", o.error.substr(0, o.error.find("; offending")).c_str());
            std::fflush(stdout);
            form_now = 0.0;
            form_fell_back = true;
            o = base_in_child(s, field_calign, adaptivity);
            ++passes;
        }
        // Step B7f (2026-11-07): ... the block that drops the chains near the offending vertices and tries once more
        if (!o.ok && !feature_edges.empty() && features_retried_chains == 0) { ... }
        // Step B6: ...
        if (!o.ok && !feature_edges.empty()) { ... }
```

Make it:

```cpp
        BaseOutcome o = base_in_child(s, field_calign, adaptivity);
        ++passes;
        // Stage 1 (2026-11-10): never worse than today. ... (the three comment lines stay)
        // 2026-11-24 (stage 1 notes, section 13): that order holds only when no hard edges are in the layout. With
        // hard edges in it the failure is nearly always theirs (corpus, 11-10: the term was dropped on 34 shapes, all
        // with hard edges, and on at least 29 the next attempt, term off, failed on the hard edges again), so their
        // retry (B7f, below) runs first with the term kept, and the term is dropped after it.
        auto drop_form = [&]() {
            std::printf("form: the quad layout failed with the form term on this shape (%s); trying today's field\n", o.error.substr(0, o.error.find("; offending")).c_str());
            std::fflush(stdout);
            form_now = 0.0;
            form_fell_back = true;
            o = base_in_child(s, field_calign, adaptivity);
            ++passes;
        };
        if (!o.ok && form_now > 0 && feature_edges.empty()) drop_form();
        // Step B7f (2026-11-07): ... (this block is NOT changed)
        if (!o.ok && !feature_edges.empty() && features_retried_chains == 0) { ... }
        // hard edges in the layout: the form term's turn comes after their retry, with the same creases
        if (!o.ok && form_now > 0) drop_form();
        // Step B6: ... (not changed)
        if (!o.ok && !feature_edges.empty()) { ... }
```

The message text stays exactly as it is (other scripts read it). Nothing else in the file changes: no new option,
no usage text, no JSON field. Build:

    source $E/tools/env.sh
    cmake --build $E/build --target quadre_engine

No new warnings from this file.

## Step C. After the change

Into `$F/after/`: the eleven runs of step A again, plus the four corpus shapes 107067, 225959, 1382593, 635748 with
ALL4 (tags `t<id>_all4`, inputs `$SRC/<id>.obj`).

## Step D. The checks

A run "had the problem" when its BEFORE log has BOTH a `features:` line showing more than 0 edges of the working
mesh AND the line `form: the quad layout failed with the form term`.

- **M1 (must hold).** `bucket_gf`, `bracket_gf`, `bracket_plain` (K = 0): the after `.obj` is byte-identical (`cmp`)
  to the before `.obj`.
- **M2 (must hold).** Every K = 1 run that did NOT have the problem: byte-identical before and after. Say for each
  of the eleven whether it had the problem.
- **M3 (must hold).** 107067 and 225959 after the change: the log has NO line
  `form: the quad layout failed with the form term`, and the last `field: guidance` line contains
  `form: stiffness 1`.
- **Record, for every run that had the problem** (bracket_all4, t76901_all4 and the four corpus shapes, as far as
  they qualify), before beside after: every line of the log that starts `form:`, `features:`, `sizing:`,
  `field: the`, `count:`, in order (cut each to 200 characters); the number of attempts (count the `.base.failed*.log`
  files plus one, or read the engine JSON's pass count; say which); the form stiffness in the last `field: guidance`
  line; the hard edges kept (the `features: N edges in, M kept in ...` line of the attempt that succeeded, or 0 if
  the hard edges were dropped); quads; total seconds; the `result:` line. Whole before and not whole after, or the
  reverse, goes at the top of the report.

## Report

Your final message, also saved as `$F/FORMORDER_REPORT.md`: the checks; `git -C $E diff` in full (it should be
about fifteen lines); the build's last lines; M1, M2, M3 each PASS or FAIL with the evidence; the before/after
record; surprises in plain words; what you verified by running against what you inferred; what you did not do. No
em dashes. Save the diff as `$F/formorder.patch`.

## Do not

Commit (Fable reads the diff and commits). Change any other file, any threshold, default or message. Add an
option. Touch the submodules, the harness scripts, `$S1`, or anything under `$R` outside `$F`. Run Blender. Run the
60-shape corpus (that is the next order). Try a second idea if a check fails.

## Stop and report at once if

A "before starting" check fails; the build fails for a reason that is not a plain slip in your edit; M1 or M2
fails after one honest look for a mistake in your own edit; M3 fails (then the design is wrong, not your code:
report the two logs). In every stop case leave the edit in place and say so; do not revert it.
