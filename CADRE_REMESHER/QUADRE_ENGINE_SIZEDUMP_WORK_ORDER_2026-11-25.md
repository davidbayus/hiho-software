# Work order: a diagnostic dump of the per-direction sizes (for Opus 5.5; written by Fable, 2026-11-25, 10:10, iMac)

**Goal.** The engine does not write out the sizes it asks for. This order adds a diagnostic dump behind an
environment variable. With `QUADRE_SIZE_DUMP=<path>` set, a base pass that runs with `--aniso` above 0 writes two
text files (the sizes per triangle of the working mesh, and the first map's coordinates per triangle corner).
With the variable unset nothing is written, no log line is added, and the engine's output stays byte for byte what
it is today. With the variable set the engine's RESULT is also byte for byte the same: the dump only reads values
the pass already has.

No new command-line switch. No change to anything the pass computes. One part, small: about 40 lines of C++ in one
file, one build, eleven engine runs.

The design is section 18.5 of
`/Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE/CADRE_REMESHER/QUADRE_ENGINE_THIN_QUADS_DESIGN_2026-11-10.md`. Read
18.5, then in `src/quadre_base.h`: `bend_tensor_field` and `bend_along` (lines 211 to 273), and in `run_base` the
block from `auto extf = compute_extrinsic_field(*cmbf, 4);` (line 2578) to the lines that fill `hm->cfn` after
`rp.integ();` (line 2720).

You build, run and report. Fable reads the diff and commits. **You do not commit.**

Short names:

    E  = /Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE/QUADRE_ENGINE
    C  = /Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE/CADRE_REMESHER
    H  = $C/ab_harness
    X  = $H/work/defaults_2026-11-24               (read-only; $X/after/<shape>_default.obj = today's default results)
    T  = $H/work/relax_2026-11-25                  (read-only; $T/order/b_own/<shape>_am_own.obj = this morning's results)
    R  = $H/work/request_2026-11-25                (Fable's folder of this session; read-only except $O below; $R/lib.sh)
    O  = $R/order                                  (new; you make it; every output and script of yours goes here)

## Before starting, all must hold (else stop and report)

- `scutil --get LocalHostName` prints `Davids-iMac`.
- `git -C $E log --oneline -1` starts `413594b` and `git -C $E status --short` prints nothing.
- `pgrep -fl "quadre_engine|isotropic_remesh"` prints nothing.
- `$O` does not exist yet. `df -g /` shows 3 or more GB available.

## Rules

Scripts start with `export PATH=/usr/bin:/bin:/usr/sbin:/sbin:$PATH` and are run with `/bin/bash`. Write shape
names out in loops (`for s in chibi bucket ...`). Absolute paths; `git -C $E ...`, never `cd` into the repository
for git. **One engine run at a time.** Never run Python or the engine from a folder that holds `operator.py`; run
from `/tmp`. Do not start Blender. Every engine run goes through this function:

    # run <dir> <tag> <input.obj> <count> [switches...]
    run() { d=$1; t=$2; in=$3; n=$4; shift 4; mkdir -p $O/$d; cd /tmp
      $H/tl.sh 300 $E/build/quadre_engine "$in" $O/$d/$t.obj --count $n --calign "$@" --json $O/$d/$t.json > $O/$d/$t.log 2>&1
      echo "$d/$t rc=$? $(grep -m1 '^result:' $O/$d/$t.log || echo NO_RESULT_LINE)" >> $O/progress.txt; }

The inputs are named by `inp <shape>` in `$R/lib.sh` (source it, then set `O=$R/order` and define `run` as above;
do not use the `run` of `lib.sh`, it writes into `$R`). The seven bench shapes: chibi bucket firstsculpt alientree
studentB bracket goblin. The eighth shape is `coin`.

Build: `source $E/tools/env.sh; cmake --build $E/build --target quadre_engine`. **The only file you may edit
outside `$O` is `$E/src/quadre_base.h`.** `external/metriko` is a submodule and is NOT touched. The README and
`quadre_engine_cli.cpp` are not touched. Known on today's build: the engine is deterministic (results reproduce
byte for byte); the base pass runs in a child process that inherits the environment, so `std::getenv` in
`run_base` sees a variable set on the command line of the parent.

## The change, in `run_base` (`src/quadre_base.h`)

Add `#include <fstream>` with the other standard headers if it is not already there.

**1. Before `if (opt.adaptivity > 0) {`** (the sizing block), next to `std::string size_stats, aniso_stats;`:

    const char* size_dump = std::getenv("QUADRE_SIZE_DUMP");   // (diagnostic) thin-quads design note, section 18.5
    MatXd dump_rows;                                             // one row per face, filled in the aniso loop

**2. In the `if (opt.aniso > 0) {` branch**, right after `const MatXd S = bend_tensor_field(*hm, opt.size_smooth, &one);`:

    MatXd S_raw; VecXd one_raw;
    if (size_dump) { S_raw = bend_tensor_field(*hm, 0.0, &one_raw); dump_rows.resize(hm->nF, 29); }

(`bend_tensor_field` with a smoothing of 0 returns the tensor before smoothing. The function is not changed.)

**3. In that branch's loop over the faces**, after `hd[0]` and `hd[1]` are computed and BEFORE the four lines that
divide `extf` (so nothing that follows is reordered), one line:

    if (size_dump) dump_rows.row(i) << hm->faceArea(i), n, d0, d1, b[0], b[1], one(i), h(i), hd[0], hd[1], S.row(i), S_raw.row(i), one_raw(i);

29 numbers: area (1), normal (3), field direction 0 (3), field direction 1 (3), the bend along each (2, radians per
quad edge as the code holds them), the one-size bend (1), today's one size `h` (1), the two asked sides (2), the
smoothed tensor (6), the tensor before smoothing (6), the one-size bend before smoothing (1).

**4. Right after the sizing block closes** (after the `}` that ends `if (opt.adaptivity > 0)`, before
`std::string layout_stats_prefix;`): if `size_dump` is set and `dump_rows.rows() == hm->nF`, write the file
`<size_dump>` as text, numbers with 10 significant digits (`std::format("{:.10g}", x)` or `std::setprecision(10)`):

    # quadre size dump 1: unit <unit> scale <scale> nV <nV> nF <nF> aniso <opt.aniso> aniso_b0 <opt.aniso_b0> adaptivity <opt.adaptivity> size_smooth <opt.size_smooth> gradation <opt.gradation> size_b0 <opt.size_b0> grid <grid> count_factor <count_factor>
    v <x> <y> <z>                       one line per vertex of hm, in order: hm->pos(v, k) * unit (the input's own coordinates)
    f <i> <j> <k> <the 29 numbers>      one line per face, in order: i j k = F(f, 0), F(f, 1), F(f, 2) (0-based, the F given to run_base)

`unit` is the scalar from `auto unit = grid_unit(V, scale);` at the top of `run_base`; `grid` and `count_factor`
hold their final values at this point. Also append (open in append mode) ONE line to the file `<size_dump>.passes`:
`nF <nF> aniso <opt.aniso> size_smooth <opt.size_smooth>`, so a reader can see how many passes wrote (a later pass
overwrites the two data files; that is accepted).

**5. Right after the loop that fills `hm->cfn`** (the three `hm->cfn(f.id * 3 + k) = ...` lines after
`rp.integ();`): if `size_dump` is set and `dump_rows.rows() == hm->nF`, write the file `<size_dump>.uv`:

    # quadre first map 1: nF <nF> grid <grid>
    <re0> <im0> <re1> <im1> <re2> <im2>     one line per face, in order: hm->cfn(f * 3 + 0), (f * 3 + 1), (f * 3 + 2), real then imaginary

Nothing else. No log line, no new option, no change to any value the pass uses. If a file cannot be opened, skip
it silently (the pass must not fail because of the dump).

## Checks

After the build, in this order. **Must hold** (each was verified on today's build; if one fails, stop: do not try
to repair, save `git -C $E diff > $O/stopped.patch` and report what differs):

- M1. The build finishes with no new warning from `quadre_base.h` (save the build log as `$O/build.log`).
- M2. Variable unset, the setting under test on the Chibi and on the coin:
  `run am chibi_am_own $(inp chibi) 5000 --aniso 1 --size-map --relax-shape own` and the same for `coin`.
  `cmp` each `.obj` with `$T/order/b_own/<shape>_am_own.obj`: identical. No file named `*.passes` anywhere in `$O`.
- M3. Variable set, same two runs into another folder:
  `QUADRE_SIZE_DUMP=$O/dump/chibi.sizes run amd chibi_am_own $(inp chibi) 5000 --aniso 1 --size-map --relax-shape own`
  (make `$O/dump` first; `export` the variable for that one run only and `unset` it after) and the same for
  `coin` with `$O/dump/coin.sizes`. `cmp` each `.obj` with `$T/order/b_own/<shape>_am_own.obj`: identical. The
  files `$O/dump/<shape>.sizes`, `.sizes.uv` and `.sizes.passes` exist; the `.sizes` file has 1 + nV + nF lines
  and the `.uv` file 1 + nF lines, with nV and nF as its header says.
- M4. Variable unset, the default on the seven bench shapes: `run def <shape>_default $(inp <shape>) 5000` for
  chibi bucket firstsculpt alientree studentB bracket goblin; `cmp` each with `$X/after/<shape>_default.obj`:
  identical. (The goblin and the bracket take a minute or two each.)
- M5. Variable SET, the default on the Chibi (no `--aniso`): `cmp` with `$X/after/chibi_default.obj`: identical,
  and no dump file is written for it (the dump needs `--aniso`).

**Record** (no pass mark; write the numbers down): the header line of each `.sizes` file; the content of each
`.passes` file (how many lines); the size of each dump file; the run time of the Chibi with the variable unset and
set (the `result:` line's seconds); the three lines 2, 3 and the last line of `$O/dump/coin.sizes`.

## What not to touch, and when to stop

Do not change any default, any switch, the README, the CLI file, metriko, the add-on, or anything in `$R` outside
`$O`. Do not run the bench ruler, Blender, or any shape not named here. Do not commit, stash, reset or switch
branches. Stop when the checks are done and the report is written, or at the first failed "must hold".

## Report

`$O/SIZEDUMP_REPORT.md`: what was changed (line numbers), a table of the checks M1 to M5 with pass or fail and the
`cmp` results, the recorded items, and anything that surprised you. Save the diff as `$O/sizedump.patch`
(`git -C $E diff > $O/sizedump.patch`). End your reply with the path of the report, the pass or fail of each
check in one line each, and the `.passes` line counts.
