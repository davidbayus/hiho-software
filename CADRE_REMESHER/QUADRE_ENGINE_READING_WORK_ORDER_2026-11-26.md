# Work order: the reading of narrow bends, two readings for two jobs, behind one switch (for Opus 5.5; written by Fable, 2026-11-26, 08:30, iMac)

**Goal.** With `--aniso` on, one smoothed reading of the bend does two jobs: it gives the rule its bend, and through
the rule's sides it feeds the gradation. The smoothing that keeps the gradation calm also blurs narrow bends. This
order adds one switch, absent by default:

- `--aniso-sharp T`: after the gradation, each face's own two sides are also held to what a second, sharper reading
  of the bend asks there (`side = min(side, the rule on the sharp reading)`). `T` is the smoothing of that second
  reading, in mean face areas like `--size-smooth`; 0 = none. Absent = off.

With the switch absent the engine's output stays byte for byte what it is today, with and without `--aniso`.
Small: about 20 lines in `run_base`, about 8 in the CLI, one build, about 25 engine runs. **Everything in the
foreground.**

The design is section 22 of
`/Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE/CADRE_REMESHER/QUADRE_ENGINE_THIN_QUADS_DESIGN_2026-11-10.md`. Read
22.6 and 22.7, then in `src/quadre_base.h`: `bend_tensor_field` and `bend_along` (near line 222), and in `run_base`
the sizing block (from `double grid = scale, count_factor = 1.0;` to `grid = scale * inv_mean;`, near lines 2595 to
2716). In `src/quadre_engine_cli.cpp` find every place `--aniso-grade` / `aniso_grade` appears (the child's
`argv[28]`, the hand-over to the child pass, the option parsing, the usage text, the JSON): `--aniso-sharp` follows
the same path everywhere, one place after it.

You build, run and report. Fable reads the diff, checks the numbers against a stand-in and commits. **You do not
commit.**

Short names:

    E  = /Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE/QUADRE_ENGINE
    C  = /Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE/CADRE_REMESHER
    H  = $C/ab_harness
    I  = $H/work/input                             (read-only; the bench inputs, <code>_ref_world.obj)
    X  = $H/work/defaults_2026-11-24               (read-only; $X/after/<shape>_default.obj = today's default results)
    Y  = $H/work/strength_2026-11-25               (read-only; $Y/runs/<code>_engine_c<n>.obj = the setting to read at Exoside's counts; $Y/pieces/)
    R  = $H/work/request_2026-11-25                (read-only; $R/lib.sh names the default-check inputs: `inp <shape>`)
    O  = $H/work/reading_2026-11-26/order          (new; you make it; every output and script of yours goes here)
    SC = /private/tmp/claude-501/-Users-davidbayus-Desktop-DR-BAYUS/b2b948ae-62eb-4cf4-a65f-6f945399e9a2/scratchpad/odump   (new; scratch, for the size dumps only)
    D0 = /private/tmp/claude-501/-Users-davidbayus-Desktop-DR-BAYUS/bf73f6dd-e4f9-4fec-b797-383367b0d1c7/scratchpad/dump    (read-only; this morning's dumps)

## Before starting, all must hold (else stop and report)

- `scutil --get LocalHostName` prints `Davids-iMac`.
- `git -C $E rev-parse --short HEAD` prints `8d33bdd` and `git -C $E status --short --ignore-submodules=all` prints
  nothing. **Never run a plain `git status` or `git log` in `$E` on this Mac** (iCloud; it can hang): only the two
  commands above and `git -C $E diff -- src > file`.
- `pgrep -fl "quadre_engine|isotropic_remesh"` prints nothing.
- `$O` does not exist yet. `df -g /` shows 3 or more GB available.

## Rules

Scripts start with `export PATH=/usr/bin:/bin:/usr/sbin:/sbin:$PATH` and are run with `/bin/bash`. Write shape
names out in loops. Absolute paths; `git -C $E ...`, never `cd` into the repository for git. **One engine run at a
time.** Run everything in the foreground, one script after another; do not start background jobs and wait on them.
Never run Python or the engine from a folder that holds `operator.py`; run from `/tmp`. Do not start Blender.
Every engine run goes through this function:

    # run <dir> <tag> <input.obj> <count> [switches...]
    run() { d=$1; t=$2; in=$3; n=$4; shift 4; mkdir -p $O/$d; cd /tmp
      $H/tl.sh 300 $E/build/quadre_engine "$in" $O/$d/$t.obj --count $n --calign "$@" --json $O/$d/$t.json > $O/$d/$t.log 2>&1
      echo "$d/$t rc=$? $(grep -m1 '^result:' $O/$d/$t.log || echo NO_RESULT_LINE)" >> $O/progress.txt; }

and the setting to read is

    SET="--aniso 1 --size-map --relax-shape own --size-smooth 1.5 --aniso-grade 1.5"

The six bench rows (code, input, typed count):

    B01_chibi        $I/B01_chibi_ref_world.obj        4650
    B02_bucket       $I/B02_bucket_ref_world.obj       4020
    B06_firstsculpt  $I/B06_firstsculpt_ref_world.obj  4040
    B07_alientree    $I/B07_alientree_ref_world.obj    4200
    B11_studentC_p1  $Y/pieces/B11_studentC_ref_p1.obj 2200
    B08_bracket      $I/B08_bracket_ref_world.obj      5500

Build: `source $E/tools/env.sh; cmake --build $E/build --target quadre_engine`. **The only files you may edit
outside `$O` and `$SC` are `$E/src/quadre_base.h` and `$E/src/quadre_engine_cli.cpp`.** `external/metriko` is NOT
touched. The README is not touched. Known on today's build: the engine is deterministic; the base pass runs in a
child process, so a new option has to be handed to the child the way `--aniso-grade` is; the `aniso:` log line
already travels from the child to the parent's log.

## The change

**1. `BaseOptions`** (`quadre_base.h`): after `double aniso_grade = 0.0;` add

    // Thin quads, section 22 (two readings for two jobs): with aniso on, after the gradation each face's own two
    // sides are also held to what a second, sharper reading of the bend asks there. aniso_sharp = the smoothing of
    // that second reading, in mean face areas like size_smooth (0 = none). Below 0 = off.
    double aniso_sharp = -1.0;

**2. The CLI** (`quadre_engine_cli.cpp`): `--aniso-sharp T` sets it (a value below 0 is a usage error, like
`--aniso-grade`'s); the parent's own variable starts at `-1.0`; it is handed to the child pass one place after
`aniso_grade` (the child reads `argv[29]`, default `-1.0`) and set on `opt` beside `opt.aniso_grade`. In the usage
text, after the two `--aniso-grade` lines, add

    "  --aniso-sharp T   with --aniso, each triangle's own two sides are also held to a second, sharper reading of the bend, smoothed\n"
    "                    over T mean face areas (0 = none); the gradation keeps the calm one (thin-quads design note section 22; off by default)\n"

In the JSON, add `"aniso_sharp": {}` right after `"aniso_grade": {}` (and its value in the argument list at the
same place). Nothing else in the CLI.

**3. `run_base`, the `if (opt.aniso > 0) {` branch.** Right after the closing brace of the gradation block
(`if (opt.aniso_grade > 1.0) { ... }`, the one that fills `entries` and sweeps) and before the second-half loop
(the one that starts `for (int i = 0; i < hm->nF; ++i) {` and computes `pair = std::max({pair, ...`), insert exactly
this and nothing else:

    // Thin quads, section 22: two readings for two jobs. The gradation above was fed the calm reading, so it
    // carries no scatter; each face's own two sides are now also held to what a sharper reading asks there.
    MatXd side_calm;
    if (opt.aniso_sharp >= 0.0) {
        side_calm = side;
        const MatXd S_sharp = bend_tensor_field(*hm, opt.aniso_sharp);
        for (int i = 0; i < hm->nF; ++i) {
            const Row3d n = hm->faceNormal.row(i);
            const Row3d dj[2] = {extf.block(i, 0, 1, 3), extf.block(i, 3, 1, 3)};
            for (int j = 0; j < 2; ++j) {
                const double b_deg = bend_along(S_sharp, i, n, dj[j]) * 180.0 / PI;
                const double l = b_deg > opt.aniso_b0 ? std::sqrt(opt.aniso_b0 / b_deg) : 1.0;
                const double hs = std::pow(h(i), 1.0 - A) * std::pow(l, a2 * A);
                if (hs < side(i, j)) side(i, j) = hs;
            }
        }
    }

(`extf` still holds unit vectors here: this runs BEFORE the second half divides them. `A`, `a2`, `h`, `side` are
the first half's own. `bends` is NOT touched: the log's `ratio` and the dump's two bends stay the calm reading's.)
No expression and no order inside the first half, the gradation or the second half changes.

**4. The log.** Only when `opt.aniso_sharp >= 0.0`, append to `aniso_stats`, after the `graded:` tail if there is
one:

    "; sharp: a second reading at smoothing {:g}, {} of {} sides shortened ({:.1f} %), most by a factor {:.2f}; before it the curves would add {:.0f} % quads"

(sides shortened = entries of `side` smaller than `side_calm` by more than 1e-9, out of `2 * nF`; "most by a
factor" = the largest `side_calm / side`; the last number = `100 * (sum of area / (calm0 * calm1) / sum of area -
1)`.) With the switch absent the `aniso:` line is byte for byte today's.

Nothing else. No change to `sizing_field`, `bend_tensor_field`, `bend_along`, the gradation, the dump, the last
map, the relaxation, any default.

## Checks

After the build, in this order. **Must hold** (each verified on today's build; if one fails, stop: do not try to
repair, save `git -C $E diff -- src > $O/stopped.patch` and report what differs):

- M1. The build finishes with no new warning from the two edited files (save the log as `$O/build.log`).
- M2. The setting to read, switch absent, on the six bench rows: `run set <code>_c<n> <input> <n> $SET`; `cmp` each
  `.obj` with `$Y/runs/<code>_engine_c<n>.obj` (for example `$Y/runs/B01_chibi_engine_c4650.obj`,
  `$Y/runs/B11_studentC_p1_engine_c2200.obj`): identical. And the `aniso:` line of each log equals the `aniso:` line
  of `$Y/runs/<code>_engine_c<n>.log` (`diff` of the two `grep '^aniso:'` outputs prints nothing).
- M3. The dump with the switch absent is the same file as this morning's: with
  `QUADRE_SIZE_DUMP=$SC/B01_chibi_c4650_absent.sizes` exported for this one run (make `$SC` first, `unset` after),
  `run setd B01_chibi_c4650 $I/B01_chibi_ref_world.obj 4650 $SET`; `cmp $SC/B01_chibi_c4650_absent.sizes
  $D0/B01_chibi_c4650.sizes`: identical. (If `$D0/B01_chibi_c4650.sizes` no longer exists, skip M3 and say so.)
- M4. The sharp reading equal to the calm one shortens nothing: `run set B01_chibi_c4650_sharp1.5
  $I/B01_chibi_ref_world.obj 4650 $SET --aniso-sharp 1.5`; `cmp` its `.obj` with
  `$Y/runs/B01_chibi_engine_c4650.obj`: identical, and its `aniso:` line ends with a `sharp:` tail that says 0 sides
  shortened.
- M5. Without `--aniso` the switch does nothing: `source $R/lib.sh` only for `inp` (then set `O` again and define
  `run` as above; do not use the `run` of `lib.sh`); `run def chibi_sharp_noaniso $(inp chibi) 5000 --aniso-sharp 0`;
  `cmp` with `$X/after/chibi_default.obj`: identical.
- M6. The default on the seven bench shapes: `run def <shape>_default $(inp <shape>) 5000` for chibi bucket
  firstsculpt alientree studentB bracket goblin; `cmp` each with `$X/after/<shape>_default.obj`: identical. (The
  bracket and the goblin take a minute or two each.)

**Then run and record** (no pass mark; a run that fails or does not finish is reported by name, with the last 15
lines of its log, and the rest go on):

- R1. With a dump each (export `QUADRE_SIZE_DUMP=$SC/<tag>.sizes` for the one run, `unset` after), the Chibi and
  the first sculpt at `T` = 0 and 0.25:
  `run sharp B01_chibi_c4650_t0 $I/B01_chibi_ref_world.obj 4650 $SET --aniso-sharp 0`,
  `run sharp B01_chibi_c4650_t0.25 ... --aniso-sharp 0.25`,
  `run sharp B06_firstsculpt_c4040_t0 $I/B06_firstsculpt_ref_world.obj 4040 $SET --aniso-sharp 0`,
  `run sharp B06_firstsculpt_c4040_t0.25 ... --aniso-sharp 0.25`.
  The dumps are named `$SC/B01_chibi_c4650_t0.sizes` and so on (four files, about 28 MB each).
- R2. Without a dump, the other four bench rows at `T` = 0: `run sharp <code>_c<n>_t0 <input> <n> $SET --aniso-sharp 0`
  for B02_bucket 4020, B07_alientree 4200, B11_studentC_p1 2200, B08_bracket 5500.

Write into the report, for every run of R1 and R2: the `rc`, the `result:` line's quad count and seconds, the whole
`aniso:` line, the `relax:` line and the `count:` lines.

## What not to touch, and when to stop

Do not change any default, any other switch, the README, metriko, the add-on, or anything outside `$O` and `$SC`
besides the two source files. Do not run the bench ruler, Blender, or any shape not named here. Do not commit,
stash, reset or switch branches. Do not delete anything. Stop when the runs are done and the report is written, or
at the first failed "must hold".

## Report

`$O/READING_REPORT.md`: what was changed (line numbers), the checks M1 to M6 with pass or fail, the recorded items
of R1 and R2, and anything that surprised you. Save the diff as `$O/reading.patch`
(`git -C $E diff -- src > $O/reading.patch`). Write the report BEFORE your final reply. End your reply with the
path of the report, one line per check, and one line per R-run that did not finish (or "all R-runs finished").
