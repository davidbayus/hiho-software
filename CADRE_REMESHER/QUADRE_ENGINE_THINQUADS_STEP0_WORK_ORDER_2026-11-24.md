# Work order: thin quads, step 0, the two-lengths test (for Opus 5.5; written by Fable, 2026-11-24, iMac)

**Goal.** Find out whether the engine can deliver quads that are shorter one way than the other when asked, before
any real code is written. A throwaway probe (one block, read from the environment, never committed) asks for it on
shapes with a known right answer; a small script measures what came out. The specification is section 10 of
`/Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE/CADRE_REMESHER/QUADRE_ENGINE_THIN_QUADS_DESIGN_2026-11-10.md`. Read
sections 1, 2 and 10 of it first, then lines 2353 to 2382 of `src/quadre_base.h`.

You report numbers. Fable decides which of section 10.4's three outcomes it is.

Short names:

    E  = /Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE/QUADRE_ENGINE
    H  = /Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE/CADRE_REMESHER/ab_harness
    S1 = $H/work/stage1_2026-11-10
    K  = $S1/controls                      (ball.obj, capsule.obj, bent_limb.obj; read-only)
    T  = $H/work/thinquads_2026-11-24      (new; you make it; all outputs and your scripts go here)
    B  = /Applications/Blender.app/Contents/MacOS/Blender      (5.2.0 LTS; NOT "Blender 5.3.app")

**Before starting, all must hold (else stop and report):**
- `scutil --get LocalHostName` prints `Davids-iMac`.
- `git -C $E log --oneline -1` starts `c15ae15` and `git -C $E status --short` prints nothing.
- `pgrep -fl "quadre_engine|isotropic_remesh"` prints nothing (another job may have been running earlier today; it
  must be over).
- `$T` does not exist yet. `df -g /` shows 4 or more GB available.

**Rules.** Scripts start with `export PATH=/usr/bin:/bin:/usr/sbin:/sbin:$PATH`. Absolute paths; `git -C $E ...`,
never `cd` into the repository for git. One engine run at a time. Never run with the working directory in a folder
that holds `operator.py`. The only file you may edit outside `$T` is `$E/src/quadre_base.h`, and it must be back to
its committed state when you finish.

One engine run, used for every run below (it adds `--count`, `--calign`, `--form <K>`, `--json`, a 300 s limit and
the timing report; read it):

    COUNT=3000 [QUADRE_ANISO_PROBE=<k>] $S1/run_form.sh <out_dir> <tag> <input.obj> 0 --adaptive 0 --no-count-fix [--no-refine]

"raw" below means with `--no-refine`; "refined" means without it.

## Step A. Today's answers, before any edit

Into `$T/before/`: `capsule_raw`, `capsule_refined`, `ball_raw`, `bent_limb_raw` (no probe variable set). All four
must end with a `result:` line in their log. If one does not, stop and report.

## Step B. The probe

In `$E/src/quadre_base.h`, find the block that begins `if (opt.adaptivity > 0) {` and calls `sizing_field` (about
line 2364). Directly after that block's closing brace, before the line `std::string layout_stats_prefix;`, add
exactly this:

```cpp
    // THROWAWAY PROBE, thin quads step 0 (design note section 10). Never commit.
    if (const char* probe = std::getenv("QUADRE_ANISO_PROBE")) {
        const double k = std::atof(probe);
        double fsum = 0;
        for (int i = 0; i < hm->nF; ++i) {
            for (int j = 0; j < 4; ++j) {
                const double n = extf.block(i, 3 * j, 1, 3).norm();
                const double c = n > 0 ? extf(i, 3 * j + 2) / n : 0.0;
                const double fac = 1.0 + k * c * c;
                extf.block(i, 3 * j, 1, 3) *= fac;
                fsum += fac;
            }
        }
        grid *= fsum / (4.0 * hm->nF);
        std::printf("aniso probe: k %g, mean vector factor %.4f\n", k, fsum / (4.0 * hm->nF));
        std::fflush(stdout);
    }
```

Nothing else changes. Build:

    source $E/tools/env.sh
    cmake --build $E/build --target quadre_engine

No new warnings from this block. If it does not compile as written, you may fix a plain slip (a type, a missing
include) and must say what you changed; do not redesign it.

## Step C. Unchanged when the probe is not asked for (must hold)

Into `$T/absent/`: the same four runs as step A, no probe variable. Each result OBJ must be byte-identical (`cmp`)
to its `$T/before/` twin. If any differs, stop, restore the file (step F), and report.

## Step D. The probe runs (one at a time)

Into `$T/probe/`:

| tag | input | QUADRE_ANISO_PROBE | raw or refined |
|---|---|---|---|
| capsule_k0.5_raw | capsule | 0.5 | raw |
| capsule_k1_raw | capsule | 1 | raw |
| capsule_k2_raw | capsule | 2 | raw |
| capsule_k1_refined | capsule | 1 | refined |
| bent_limb_k1_raw | bent_limb | 1 | raw |
| ball_k1_raw | ball | 1 | raw |

For each, find the line `aniso probe: k ...` (in the run's log or in the `<tag>.obj.base.log` beside it) and quote
it. If a run with the variable set has no such line anywhere, the probe did not run: stop and report. A run that
fails in the layout is a finding: quote the last 15 lines of its log and go on to the next.

## Step E. The measurement

Write `$T/aspect_probe.py`, plain `python3` (use numpy if `python3 -c "import numpy"` works, plain lists if not; no
Blender). Usage: `aspect_probe.py <result.obj> <k> [capsule]`. It reads the vertices and the four-sided faces and
prints one row:

- quads; vertices; poles = vertices whose number of edges is not 4 (also how many have 3, how many 5, how many 6+);
- for each quad with corners `v0 v1 v2 v3`: `e1 = ((v1 - v0) + (v2 - v3)) / 2`, `e2 = ((v3 - v0) + (v2 - v1)) / 2`,
  `L1 = |e1|`, `L2 = |e2|`, `d1 = e1 / L1`, `d2 = e2 / L2`, `z1 = d1.z`, `z2 = d2.z`;
  `x = ln((1 + k z2^2) / (1 + k z1^2))` (what was asked) and `y = ln(L1 / L2)` (what came out);
- **slope** = sum(x y) / sum(x x) over all quads (with k = 0, x is zero everywhere: print `-`);
- the median of `|y - x|`; the number of quads with `|x| > 0.2` and, over those, the median of `exp(y - x)`;
- the median, 90th and 99th percentile of `max(L1, L2) / min(L1, L2)` over all quads, and the share over 2;
- with the word `capsule` as third argument, also: for quads whose centre has `|z| < 0.9` (the barrel): the median
  length of the side pair nearer to Z (larger `|z_i|`), the median length of the other pair, the median of
  (other / nearer); for quads whose centre has `|z| > 1.4` (the cap tops): the median of long over short.

Run it on all four `before` results (k given as 1 for these, so the row shows what an untouched result scores
against the k = 1 request: the slope should be near 0) and on every `probe` result with its own k. Save the table
as `$T/step0_table.txt`, with each run's quad count beside its `before` twin's (the ratio).

Check of the script itself, must hold: on `before/capsule_raw` the barrel's median (other / nearer) is between 0.9
and 1.1 (today's quads are square) and poles are 8. If not, the script is wrong: fix the script.

## Step F. Put the engine back (must be done even if a step above stopped you after step B)

    git -C $E diff > $T/step0_probe.patch
    git -C $E checkout -- src/quadre_base.h
    git -C $E status --short            (must print nothing)
    source $E/tools/env.sh && cmake --build $E/build --target quadre_engine

Then `capsule_raw` once more into `$T/restored/`: byte-identical to `$T/before/capsule_raw.obj`. If not, say so
plainly at the top of the report.

## Step G. Renders (one mesh per image; Fable judges them)

    $B -b --factory-startup --python $H/render.py -- $T/look/<tag> 1600 front,threeq "<tag>=<file.obj>"

for: `before/capsule_raw`, `probe/capsule_k1_raw`, `probe/capsule_k2_raw`, `probe/capsule_k1_refined`,
`before/bent_limb_raw`, `probe/bent_limb_k1_raw`, `before/ball_raw`, `probe/ball_k1_raw` (skip any that has no
OBJ). Pole dots stay on. Through `$H/tl.sh 300`. No crops, no montage.

## Report

Your final message, also saved as `$T/STEP0_REPORT.md`: the checks; the exact block as added (if it differs from
the order by a character, say so); build output's last lines; step C's four `cmp` results; `step0_table.txt` in
full; each probe run's `aniso probe:` line, `result:` line and seconds; step F's results (`git status --short`
output, the restored `cmp`); the render files written; surprises in plain words; what you verified by running
against what you inferred; what you did not do. No em dashes. Do not say which of section 10.4's outcomes it is.

## Do not

Commit. Leave `quadre_base.h` changed. Touch any other source file, the submodules, the harness scripts or `$S1`.
Change the probe's formula, a threshold or a default. Try a second idea if the numbers disappoint. Run Blender 5.3.
Install, delete or move anything.

## Stop and report at once (after doing step F if the file is edited) if

A "before starting" check fails; step A or step C fails; the probe line is missing from a probe run; the build
fails for a reason that is not a plain slip.
