# Work order: the turn limit, one opt-in switch (for Opus 5.5; written by Fable, 2026-11-26, 09:45, iMac)

**Goal.** With `--aniso` on, the rule that sizes a quad's side from the bend is a square root:
`l = min(1, sqrt(b0 / bend))`. This order adds one switch, absent by default:

- `--aniso-turn T`: the side is also held to `T / bend`, so across a bend one quad turns `T` degrees at most
  (`l = min(1, sqrt(b0 / bend), T / bend)`). `T` in degrees, above 0. Absent = off.

It acts in the FIRST rule only (the calm reading, before the gradation). The second, sharp reading of
`--aniso-sharp` keeps the square root alone: do not touch it. With the switch absent the engine's output stays byte
for byte what it is today, with and without `--aniso`, with and without `--aniso-sharp`.

Small: about 10 lines in `run_base`, about 8 in the CLI, one build, about 35 engine runs of a quarter minute (the
bracket and the goblin a minute or two). **Everything in the foreground.**

The design is section 24 of
`/Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE/CADRE_REMESHER/QUADRE_ENGINE_THIN_QUADS_DESIGN_2026-11-10.md`. Read
24.1, 24.2 and 24.5, then in `src/quadre_base.h` the aniso branch of `run_base` (from
`if (opt.aniso > 0) {` near line 2606 to the `} else {` near line 2739). The last switch built the same way was
`--aniso-sharp`: its whole patch is
`/Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE/CADRE_REMESHER/ab_harness/work/reading_2026-11-26/order/reading.patch`.
Read it first. In `src/quadre_engine_cli.cpp`, `--aniso-turn` / `aniso_turn` follows the path of `--aniso-sharp` /
`aniso_sharp` everywhere, one place after it.

You build, run and report. Fable reads the diff, checks the numbers against a stand-in and commits. **You do not
commit.**

Short names:

    E  = /Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE/QUADRE_ENGINE
    C  = /Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE/CADRE_REMESHER
    H  = $C/ab_harness
    I  = $H/work/input                             (read-only; the bench inputs, <code>_ref_world.obj)
    X  = $H/work/defaults_2026-11-24               (read-only; $X/after/<shape>_default.obj = today's default results)
    Y  = $H/work/strength_2026-11-25               (read-only; $Y/runs/<code>_engine_c<n>.obj = the setting to read at Exoside's typed counts; $Y/pieces/)
    RD = $H/work/reading_2026-11-26/order          (read-only; $RD/sharp/<code>_c<n>_t0.obj = the setting to read with --aniso-sharp 0)
    R  = $H/work/request_2026-11-25                (read-only; $R/lib.sh names the default-check inputs: `inp <shape>`)
    O  = $H/work/turn_2026-11-26/order             (new; you make it; every output and script of yours goes here)
    SC = /private/tmp/claude-501/-Users-davidbayus-Desktop-DR-BAYUS/6eb042d2-81f7-4666-907f-178f2e64abbb/scratchpad/odump   (new; scratch, for the size dumps only)
    D0 = /private/tmp/claude-501/-Users-davidbayus-Desktop-DR-BAYUS/bf73f6dd-e4f9-4fec-b797-383367b0d1c7/scratchpad/dump    (read-only; this morning's dumps)

## Before starting, all must hold (else stop and report)

- `scutil --get LocalHostName` prints `Davids-iMac`.
- `git -C $E rev-parse --short HEAD` prints `cae237d` and `git -C $E status --short --ignore-submodules=all` prints
  nothing. **Never run a plain `git status` or `git log` in `$E` on this Mac** (iCloud; it can hang): only the two
  commands above and `git -C $E diff -- src > file`.
- `pgrep -fl "quadre_engine|isotropic_remesh"` prints nothing.
- `$O` does not exist yet (`$H/work/turn_2026-11-26/` itself exists and holds Fable's files: leave them alone).
  `df -g /` shows 3 or more GB available.

## Rules

Scripts start with `export PATH=/usr/bin:/bin:/usr/sbin:/sbin:$PATH` and are run with `/bin/bash`. Write shape
names out in loops. Absolute paths; `git -C $E ...`, never `cd` into the repository for git. **One engine run at a
time.** Run everything in the foreground, one script after another; do not start background jobs and wait on them.
Never run Python or the engine from a folder that holds `operator.py`; run from `/tmp`. Do not start Blender.
Make the source edits with your editing tool, by hand, not with a script. Every engine run goes through this
function:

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
child process, so a new option has to be handed to the child the way `--aniso-sharp` is; the `aniso:` log line
already travels from the child to the parent's log.

## The change

**1. `BaseOptions`** (`quadre_base.h`): right after `double aniso_sharp = -1.0;` add

    // Thin quads, section 24 (the turn limit): with aniso on, a side is also held to aniso_turn over the bend, so
    // across a bend one quad turns at most aniso_turn degrees (Exoside's own measured law: 21.5 at its Adaptive
    // Size 50). In the first rule only, on the calm reading, before the gradation; the sharp reading keeps the
    // square root. 0 = off.
    double aniso_turn = 0.0;

**2. `run_base`, the first loop of the `if (opt.aniso > 0) {` branch** (the one that fills `side` and `bends`).
Beside `long over15 = 0, over2 = 0;` declare `long turn_binds = 0;`. Then in the inner loop, today

    const double b_deg = b[j] * 180.0 / PI;
    const double l = b_deg > opt.aniso_b0 ? std::sqrt(opt.aniso_b0 / b_deg) : 1.0;
    hd[j] = std::pow(h(i), 1.0 - A) * std::pow(l, a2 * A);

becomes

    const double b_deg = b[j] * 180.0 / PI;
    double l = b_deg > opt.aniso_b0 ? std::sqrt(opt.aniso_b0 / b_deg) : 1.0;
    // section 24: one quad turns at most aniso_turn degrees across a bend (the shorter of the two rules)
    if (opt.aniso_turn > 0.0 && b_deg > opt.aniso_turn && opt.aniso_turn / b_deg < l) { l = opt.aniso_turn / b_deg; ++turn_binds; }
    hd[j] = std::pow(h(i), 1.0 - A) * std::pow(l, a2 * A);

(the word `const` leaves `l`; one line and one comment are added). **Do NOT touch the second place the rule
appears**, inside `if (opt.aniso_sharp >= 0.0) { ... }` (its own `const double l = ...` stays exactly as it is).

**3. The log.** Right after the statement `aniso_stats = std::format("aniso: A {:.2f}, ...` (it ends with
`ratio.size(), q(0.5), q(0.1), pair);`) and before `if (opt.aniso_grade > 1.0) {`, add

    if (opt.aniso_turn > 0.0)
        aniso_stats += std::format("; turn: a quad may turn {:g} deg at most, the shorter rule on {} of {} sides ({:.1f} %) before the gradation",
                                   opt.aniso_turn, turn_binds, 2 * hm->nF, 100.0 * turn_binds / (2.0 * hm->nF));

With the switch absent the `aniso:` line is byte for byte today's.

**4. The CLI** (`quadre_engine_cli.cpp`), seven places, each one place after `aniso_sharp`'s:

- the child pass: `const double aniso_turn = argc > 30 ? std::atof(argv[30]) : 0.0;` with the comment
  `// thin quads, section 24: the turn limit, degrees (0 = off)`; and `opt.aniso_turn = aniso_turn;` after
  `opt.aniso_sharp = aniso_sharp;`
- the usage text, after the two `--aniso-sharp` lines:

      "  --aniso-turn T    with --aniso, a quad may turn at most T degrees across a bend: a side is the shorter of the square-root rule's\n"
      "                    and T over the bend (Exoside's own measured law is 21.5; thin-quads design note section 24; off by default)\n"

- the parent's variable, after `double aniso_sharp = -1.0; ...`:
  `double aniso_turn = 0.0;   // thin quads, section 24 (opt-in, --aniso-turn T): the turn limit, degrees (quadre_base.h)`
- the parsing, after the `--aniso-sharp` line:
  `else if (a == "--aniso-turn") { aniso_turn = std::atof(value("--aniso-turn")); if (aniso_turn <= 0) { usage(); return 2; } }`
- the hand-over to the child (`run_capped({own_exe, "--base-pass", ...`): `std::format("{:g}", aniso_turn)` as one
  more element right after `std::format("{:g}", aniso_sharp)`
- the JSON: `\"aniso_turn\": {}, ` right after `\"aniso_sharp\": {}, ` in the format string, and `aniso_turn` right
  after `aniso_sharp` in its argument list.

Nothing else. No change to `sizing_field`, `bend_tensor_field`, `bend_along`, the gradation, the sharp block, the
dump or its header line, the last map, the relaxation, any default.

## Checks

After the build, in this order. **Must hold** (each verified on today's build; if one fails, stop: do not try to
repair, save `git -C $E diff -- src > $O/stopped.patch` and report what differs):

- M1. The build finishes with no new warning from the two edited files (save the log as `$O/build.log`).
- M2. The setting to read, switch absent, on the six bench rows: `run set <code>_c<n> <input> <n> $SET`; `cmp` each
  `.obj` with `$Y/runs/<code>_engine_c<n>.obj` (for example `$Y/runs/B01_chibi_engine_c4650.obj`,
  `$Y/runs/B11_studentC_p1_engine_c2200.obj`): identical. And the `aniso:` line of each log equals the `aniso:` line
  of `$Y/runs/<code>_engine_c<n>.log` (`diff` of the two `grep '^aniso:'` outputs prints nothing).
- M3. The setting to read with `--aniso-sharp 0`, switch absent, on the six bench rows:
  `run sharp <code>_c<n>_t0 <input> <n> $SET --aniso-sharp 0`; `cmp` each `.obj` with `$RD/sharp/<code>_c<n>_t0.obj`
  (for example `$RD/sharp/B01_chibi_c4650_t0.obj`, `$RD/sharp/B11_studentC_p1_c2200_t0.obj`): identical, and the
  `aniso:` lines equal. (The bracket takes about 50 seconds here.)
- M4. The dump with the switch absent is the same file as this morning's: with
  `QUADRE_SIZE_DUMP=$SC/B01_chibi_c4650_absent.sizes` exported for this one run (make `$SC` first, `unset` after),
  `run setd B01_chibi_c4650 $I/B01_chibi_ref_world.obj 4650 $SET`; `cmp $SC/B01_chibi_c4650_absent.sizes
  $D0/B01_chibi_c4650.sizes`: identical. (If `$D0/B01_chibi_c4650.sizes` no longer exists, skip M4 and say so.)
- M5. A limit too high to bind changes nothing: `run set B01_chibi_c4650_turnhigh $I/B01_chibi_ref_world.obj 4650
  $SET --aniso-turn 100000`; `cmp` its `.obj` with `$Y/runs/B01_chibi_engine_c4650.obj`: identical, and its
  `aniso:` line holds a `turn:` tail that says 0 sides.
- M6. Without `--aniso` the switch does nothing: `source $R/lib.sh` only for `inp` (then set `O` again and define
  `run` as above; do not use the `run` of `lib.sh`); `run def chibi_turn_noaniso $(inp chibi) 5000 --aniso-turn 21.5`;
  `cmp` with `$X/after/chibi_default.obj`: identical.
- M7. The default on the seven bench shapes: `run def <shape>_default $(inp <shape>) 5000` for chibi bucket
  firstsculpt alientree studentB bracket goblin; `cmp` each with `$X/after/<shape>_default.obj`: identical. (The
  bracket and the goblin take a minute or two each.)

**Then run and record** (no pass mark; a run that fails or does not finish is reported by name, with the last 15
lines of its log, and the rest go on):

- R1. With a dump each (export `QUADRE_SIZE_DUMP=$SC/<tag>.sizes` for the one run, `unset` after), the Chibi and
  the first sculpt, three settings each:
  `run turn B01_chibi_c4650_turn21.5 $I/B01_chibi_ref_world.obj 4650 $SET --aniso-turn 21.5`,
  `run turn B01_chibi_c4650_turn25 ... $SET --aniso-turn 25`,
  `run turn B01_chibi_c4650_turn21.5_t0 ... $SET --aniso-turn 21.5 --aniso-sharp 0`,
  and the same three for `B06_firstsculpt_c4040_...` with `$I/B06_firstsculpt_ref_world.obj 4040`.
  The dumps are named `$SC/B01_chibi_c4650_turn21.5.sizes` and so on (six files, about 28 MB each).
- R2. Without a dump, the other four bench rows at 21.5: `run turn <code>_c<n>_turn21.5 <input> <n> $SET --aniso-turn 21.5`
  for B02_bucket 4020, B07_alientree 4200, B11_studentC_p1 2200, B08_bracket 5500. (The bracket is a hard-edged
  part and may fail or run long here: report it, do not chase it.)

Write into the report, for every run of R1 and R2: the `rc`, the `result:` line's quad count and seconds, the whole
`aniso:` line, the `relax:` line and the `count:` lines.

## What not to touch, and when to stop

Do not change any default, any other switch, the README, metriko, the add-on, or anything outside `$O` and `$SC`
besides the two source files. Do not run the bench ruler, Blender, or any shape not named here. Do not commit,
stash, reset or switch branches. Do not delete anything. Stop when the runs are done and the report is written, or
at the first failed "must hold".

## Report

`$O/TURN_REPORT.md`: what was changed (line numbers), the checks M1 to M7 with pass or fail, the recorded items
of R1 and R2, and anything that surprised you. Save the diff as `$O/turn.patch`
(`git -C $E diff -- src > $O/turn.patch`). Write the report BEFORE your final reply. End your reply with the
path of the report, one line per check, and one line per R-run that did not finish (or "all R-runs finished").
