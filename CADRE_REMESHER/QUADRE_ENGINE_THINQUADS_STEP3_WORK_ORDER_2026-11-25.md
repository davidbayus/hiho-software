# Work order: thin quads step 3, gradation per direction, behind one switch (for Opus 5.5; written by Fable, 2026-11-25, 10:30, iMac)

**Goal.** With `--aniso` on, each side of a quad is sized from the bend along it, with nothing limiting how fast a
side may grow from one place to the next. This order adds one switch, absent by default:

- `--aniso-grade G`: a side may be at most `G` times longer, per quad edge of distance, than the side in the
  nearest direction on a neighbouring triangle (a min-propagation, the same law as `sizing_field`'s own
  gradation). 0 or absent = off.

With the switch absent the engine's output stays byte for byte what it is today, with and without `--aniso`.
One part, small: about 50 lines in `run_base`, a few lines in the CLI, one build, about twenty engine runs.

The design is section 19 of
`/Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE/CADRE_REMESHER/QUADRE_ENGINE_THIN_QUADS_DESIGN_2026-11-10.md`. Read
19.1 to 19.6, then in `src/quadre_base.h`: the gradation loop at the end of `sizing_field` (lines 170 to 198, the
model for the new loop) and in `run_base` the sizing block (from `double grid = scale, count_factor = 1.0;` to
`grid = scale * inv_mean;`). In `src/quadre_engine_cli.cpp` find every place `--aniso-b0` / `aniso_b0` appears
(parsing, the hand-over to the child pass, any usage text): `--aniso-grade` follows the same path everywhere.

You build, run and report. Fable reads the diff, checks the numbers against a stand-in and commits. **You do not
commit.**

Short names:

    E  = /Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE/QUADRE_ENGINE
    C  = /Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE/CADRE_REMESHER
    H  = $C/ab_harness
    X  = $H/work/defaults_2026-11-24               (read-only; $X/after/<shape>_default.obj = today's default results)
    T  = $H/work/relax_2026-11-25                  (read-only; $T/order/b_own/<shape>_am_own.obj = this morning's results)
    R  = $H/work/request_2026-11-25                (Fable's folder; read-only except $O below; $R/lib.sh; $R/e1/, $R/dump/)
    O  = $R/order3                                 (new; you make it; every output and script of yours goes here)

## Before starting, all must hold (else stop and report)

- `scutil --get LocalHostName` prints `Davids-iMac`.
- `git -C $E log --oneline -1` starts `e0460bc` and `git -C $E status --short` prints nothing.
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

The inputs are named by `inp <shape>` in `$R/lib.sh` (source it, then set `O=$R/order3` and define `run` as above;
do not use the `run` of `lib.sh`). Shapes: chibi bucket firstsculpt alientree studentB bracket goblin, and `coin`.

Build: `source $E/tools/env.sh; cmake --build $E/build --target quadre_engine`. **The only files you may edit
outside `$O` are `$E/src/quadre_base.h` and `$E/src/quadre_engine_cli.cpp`.** `external/metriko` is NOT touched.
The README is not touched. Known on today's build: the engine is deterministic; the base pass runs in a child
process, so a new option has to be handed to the child the way `--aniso-b0` is; the `aniso:` log line already
travels from the child to the parent's log.

## The change

**1. `BaseOptions`** (`quadre_base.h`): after `double aniso_b0 = 10.0;` add

    // Thin quads, step 3 (design note section 19): gradation per direction. A side may be at most aniso_grade times
    // longer, per quad edge of distance, than the side in the nearest direction on a neighbouring face. 0 = off.
    double aniso_grade = 0.0;

**2. The CLI** (`quadre_engine_cli.cpp`): `--aniso-grade G` sets it, handed to the child pass exactly as
`--aniso-b0` is. If there is a usage text that lists `--aniso-b0`, add one line for `--aniso-grade` in the same
style. Nothing else in the CLI.

**3. `run_base`, the `if (opt.aniso > 0) {` branch.** Today one loop over the faces computes the two bends, the two
sides `hd[0]`, `hd[1]`, and uses them at once. Split it in two, changing NO expression and NO order inside either
half:

*First half*, a new loop before the existing one: for every face compute `b[0]`, `b[1]` and `hd[0]`, `hd[1]`
with exactly today's expressions and keep them in two matrices declared before it,
`MatXd side(hm->nF, 2), bends(hm->nF, 2);` (`side(i, j) = hd[j]`, `bends(i, j) = b[j]`).

*Between the halves*, only when `opt.aniso_grade > 1.0`, the gradation:

    - one entry per non-boundary edge `e` of `hm` (the same walk as `sizing_field`'s gradation loop): the two face
      ids `f0 = e.face0().id`, `f1 = e.face1().id`; `d` = the distance between the two faces' centres computed
      exactly as there (`(c0 - c1).norm() / 3.0` with `c` the sum of the three corner positions);
      `allowed = std::pow(opt.aniso_grade, std::max(d, 1e-3))`; and the pairing of the directions: with
      `a0 = extf.block(f0, 0, 1, 3)`, `a1 = extf.block(f0, 3, 1, 3)`, `b0 = extf.block(f1, 0, 1, 3)`,
      `b1 = extf.block(f1, 3, 1, 3)` (all still unit vectors here: this runs BEFORE `extf` is divided),
      `straight = |a0.b0| + |a1.b1| >= |a0.b1| + |a1.b0|`.
    - keep a copy of `side` as it is before the sweeps (for the log's numbers).
    - sweeps, 500 at most, until one sweep changes nothing: for every entry, for `a` in 0, 1 with
      `b = straight ? a : 1 - a`:
          if (side(f0, a) > allowed * side(f1, b) + 1e-12) { side(f0, a) = allowed * side(f1, b); changed = true; }
          if (side(f1, b) > allowed * side(f0, a) + 1e-12) { side(f1, b) = allowed * side(f0, a); changed = true; }

*Second half*, the existing loop: everything it does today, in today's order, except that it no longer computes
the bends and the sides: `b[j]` is read from `bends(i, j)` and `hd[j]` from `side(i, j)`. (`pair`, `ratio`,
`face_sizes`, the dump row, the four `extf` divisions, `inv_mean`, `inv2_area`, `iso_inv2_area`, `area`, `over15`,
`over2`, `most`, `shortest` all stay as they are and where they are.) The dump therefore writes the sides after
the gradation and the bends as before.

**4. The log.** Only when `opt.aniso_grade > 1.0`, append to `aniso_stats` after it is formatted:

    "; graded: growth at most {:.2f} per quad edge, {} of {} sides shortened ({:.1f} %), most by a factor {:.2f}, {} sweeps; before the gradation the curves would add {:.0f} % quads"

(sides shortened = entries of `side` smaller than the kept copy by more than 1e-9, out of `2 * nF`; "most by a
factor" = the largest `copy / side`; the last number = `100 * (sum of area / (copy0 * copy1) / sum of area - 1)`.)
With the switch off the `aniso:` line is byte for byte today's.

Nothing else. No change to `sizing_field`, `bend_tensor_field`, the last map, the relaxation, any default.

## Checks

After the build, in this order. **Must hold** (each verified on today's build; if one fails, stop: do not try to
repair, save `git -C $E diff > $O/stopped.patch` and report what differs):

- M1. The build finishes with no new warning from the two edited files (save the log as `$O/build.log`).
- M2. The setting under test, switch absent: `run am <shape>_am_own $(inp <shape>) 5000 --aniso 1 --size-map --relax-shape own`
  for `chibi` and `coin`; `cmp` each `.obj` with `$T/order/b_own/<shape>_am_own.obj`: identical. And the Chibi with
  `--size-smooth 1.5` added (`run am chibi_s1.5 ...`): `cmp` with `$R/e1/chibi_s1.5.obj`: identical. And the
  `aniso:` line of `$O/am/chibi_am_own.log` equals the `aniso:` line of `$T/order/b_own/chibi_am_own.log`
  (`diff` of the two `grep '^aniso:'` outputs prints nothing).
- M3. `--aniso-grade 0` equals absent: `run am chibi_g0 $(inp chibi) 5000 --aniso 1 --size-map --relax-shape own --size-smooth 1.5 --aniso-grade 0`;
  `cmp` with `$R/e1/chibi_s1.5.obj`: identical.
- M4. The dump with the switch absent is the same file as before: with `QUADRE_SIZE_DUMP=$O/dump/chibi_s1.5.sizes`
  exported for this one run (make `$O/dump` first, `unset` after), `run amd chibi_s1.5 $(inp chibi) 5000 --aniso 1 --size-map --relax-shape own --size-smooth 1.5`;
  `cmp $O/dump/chibi_s1.5.sizes $R/dump/chibi_s1.5.sizes`: identical.
- M5. The default on the seven bench shapes: `run def <shape>_default $(inp <shape>) 5000` for chibi bucket
  firstsculpt alientree studentB bracket goblin; `cmp` each with `$X/after/<shape>_default.obj`: identical.

**Then run and record** (no pass mark; a run that fails or does not finish is reported by name, with the last 15
lines of its log, and the rest go on):

- R1. The Chibi with the switch, three values, each with its own dump: for `G` in 1.3 1.4 1.5:
  `QUADRE_SIZE_DUMP=$O/dump/chibi_g$G.sizes run g chibi_g$G $(inp chibi) 5000 --aniso 1 --size-map --relax-shape own --size-smooth 1.5 --aniso-grade $G`
  (export for the one run, unset after).
- R2. The Chibi with the switch at the old smoothing: `run g chibi_s4_g1.4 $(inp chibi) 5000 --aniso 1 --size-map --relax-shape own --aniso-grade 1.4`.
- R3. The coin: `run g coin_g1.4 $(inp coin) 5000 --aniso 1 --size-map --relax-shape own --size-smooth 1.5 --aniso-grade 1.4`
  and the same without `--aniso-grade` as `coin_s1.5` (for comparison).
- R4. The other six bench shapes with `--aniso 1 --size-map --relax-shape own --size-smooth 1.5 --aniso-grade 1.4`:
  `run g <shape>_g1.4 ...` for bucket firstsculpt alientree studentB bracket goblin, and each once more with the
  same switches WITHOUT `--aniso-grade` as `<shape>_s1.5` (the bracket and the goblin take a minute or two each).

Write into the report, for every run of R1 to R4: the `rc`, the `result:` line's quad count and seconds, the whole
`aniso:` line, and the `relax:` line.

## What not to touch, and when to stop

Do not change any default, any other switch, the README, metriko, the add-on, or anything in `$R` outside `$O`. Do
not run the bench ruler, Blender, or any shape not named here. Do not commit, stash, reset or switch branches.
Stop when the runs are done and the report is written, or at the first failed "must hold".

## Report

`$O/STEP3_REPORT.md`: what was changed (line numbers), the checks M1 to M5 with pass or fail, the recorded items of
R1 to R4, and anything that surprised you. Save the diff as `$O/step3.patch` (`git -C $E diff > $O/step3.patch`).
Write the report BEFORE your final reply. End your reply with the path of the report, one line per check, and one
line per R-run that did not finish (or "all R-runs finished").
