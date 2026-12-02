# Work order, version 2: the corpus with all four switches together, on the engine with the new fallback order (for Opus 5.5; written by Fable, 2026-11-24, iMac)

Version 1 was stopped three minutes in by its own early check, which was wrong (it expected `form: stiffness 1` in
every log). What that stop uncovered, and the change made since, is section 13 of
`QUADRE_ENGINE_STAGE1_NOTES_2026-11-10.md`: read it first. This version runs on the engine WITH that change.

**Goal.** Measurement only. No engine code changes. The engine has four opt-in switches that have never been run
together on the corpus: `--form 1 --count-requantize` (stage 1, follow the form, fix the count inside the pass) and
`--s1-guard --s1-fast` (the guarded surface rebuild with the fast search). Run the same 60 corpus shapes with all
four on, compare with the three tables that exist, time one shape step by step, and measure the ruler on the shapes
that finish. Fable reads the result and decides what it means; you report numbers.

Why: the question for David is whether all four become the default. The three tables so far each test a part:

| table | setting | whole of 60 |
|---|---|---|
| `$C/rerun_today_table.txt` | all off | 35 |
| `$C/rerun_form_table.txt` | `--form 1 --count-requantize` | 33 |
| `$R/fast_2026-11-11/corpus_on3_table.txt` | `--s1-guard --s1-fast` | 55 |

Short names:

    E   = /Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE/QUADRE_ENGINE
    H   = /Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE/CADRE_REMESHER/ab_harness
    S1  = $H/work/stage1_2026-11-10
    C   = $S1/corpus
    R   = /Volumes/BAYUS25_26/QUADRE_CORPUS/_runs
    SRC = /Volumes/BAYUS25_26/QUADRE_CORPUS/thingi10k/tier1_obj
    D   = $R/all4_v2_2026-11-24         (new; you make it; every output and every script of yours goes here)
    OLD = $R/all4_2026-11-24            (version 1's stopped run: five finished shapes under the OLD order; read-only)

**Before starting, all must hold (else stop and report):**
- `scutil --get LocalHostName` prints `Davids-iMac`.
- `/Volumes/BAYUS25_26` is mounted and `$SRC/76901.obj` exists.
- `git -C $E log --oneline -1` starts `c15ae15` and `git -C $E status --short` prints nothing.
- `pgrep -fl "quadre_engine|isotropic_remesh"` prints nothing, and no headless Blender (`pgrep -fl "Blender.*-b "`).
- `$D` does not exist yet.
- Record `uptime` in the report. If the 1-minute load is above 4, wait two minutes and look again, up to three
  times; if still above 4, stop and report (timings would be wrong).

**Rules for every command.** Start every script with `export PATH=/usr/bin:/bin:/usr/sbin:/sbin:$PATH`. Absolute
paths. Never run with the working directory in a folder that holds `operator.py`. Scripts live in `$D` and stay
there. The harness scripts (`$S1/sweep.sh`, `$S1/run_form.sh`, `$S1/form_table.py`, `$S1/ruler_dirs.sh`, `$H/tl.sh`)
are used as they are, never edited.

## Part 1. The sixty shapes, all four switches on

Copy `$R/fast_2026-11-11/run_corpus_on3.sh` to `$D/run_corpus_all4.sh` and change only: `D=` to this folder, the
output names to `corpus_all4` (folder), `corpus_all4_table.txt`, `corpus_all4_load_at_start.txt`,
`corpus_all4_done.txt`, the header comment, and the sweep line to

    $S1/sweep.sh $D/corpus_all4 2 $shapes -- 1 -- --count-requantize --s1-guard --s1-fast > $D/corpus_all4_table.txt 2>&1

(the `1` is `--form 1`; two shapes at a time and `LIM=240` stay as they are). Run it in the background and wait for
`corpus_all4_done.txt`. Expect 25 to 45 minutes. Run nothing else heavy meanwhile.

Early check, about three minutes in: take the first finished shape (a `$D/corpus_all4/t*_K1.log` that has a
`result:` line). Its log must contain a line with `rebuild:` (the guard is on), and its JSON
(`$D/corpus_all4/<same tag>.json`) must say `"form_stiffness": 1`, `"s1_guard": true` and `"s1_fast": true`. A log
line `form: the quad layout failed with the form term ...` is NOT a failure of this check (it is counted in part 2).
If the JSON does not show the three switches, or the first logs show a usage error, stop the sweep (kill the script
and its children) and report.

## Part 2. The comparison

Write `$D/compare_ids.py` (model: `$R/s1guard_2026-11-11/compare.py`, but key each row by the shape id, so `t76901_K0`
and `t76901_K1` are the same shape). For the new table against each of the three tables above, print:
- whole / timed out / failed counts of both;
- every shape that changed category, with quads, seconds and the error text;
- for shapes whole in both: the median, smallest and largest quad-count ratio and time ratio (new over old).

Then three plain lines, each with the list of shape ids if any:
- G1: shapes whole in `rerun_today_table.txt` that are NOT whole in the new table.
- G2: shapes whole in `corpus_on3_table.txt` that are NOT whole in the new table.
- G3: shapes whole in `rerun_form_table.txt` that are NOT whole in the new table.

For every shape not whole in the new table: the last 12 lines of its log, in the report.

Then the form term, per shape, from each new log and JSON, saved as `$D/form_table.txt`: shape id; whole or
not; hard edges found (the number in the first `features: N edges of the working mesh` line); `form_fell_back` from
the JSON; the form stiffness in the LAST `field: guidance` line (0 or 1); hard edges kept in the result (the
`features: N edges in, M kept` line of the pass that was kept, 0 when they were dropped or there were none); the
number of attempts (the `.base.failed*.log` files beside the result, plus one per pass that worked). Under it, the
counts: of the whole shapes, form kept on how many; form dropped on how many, and of those how many have hard
edges. Beside them the same three counts read the same way from the 11-10 run's logs in
`$R/stage1_2026-11-10_rerun/form/` (old order, no guard). And for the five shapes `$OLD/corpus_all4/` finished
(107067, 472114, 1382593, 225959, 635748): old order beside new order: quads, seconds, attempts, form kept.

**The rule, checked on the corpus (report PASS or the list of shapes that break it).** Section 13.1's rule: a run
that ends with the form term dropped gives exactly the `--form 0` result. The `--form 0` twin of this run is
`$R/fast_2026-11-11/corpus_on3/t<id>_K0.obj` ONLY for shapes that took one pass there, because that run had the
count's second pass in place of `--count-requantize`. So this is a record, not a must-hold: for every whole shape
whose JSON says `"form_fell_back": true`, say whether its `.obj` is byte-identical (`cmp`) to the corpus_on3 one,
and if not, both quad counts.

Save the comparison output as `$D/compare.txt`.

## Part 3. One shape step by step: 76901

After part 1 has ended and nothing is running. Three runs of `$SRC/76901.obj`, ONE at a time, alone, each with every
output line stamped with the seconds since the start:

    mkdir -p $D/t76901
    QUADRE_TIMING=1 $H/tl.sh 300 $E/build/quadre_engine $SRC/76901.obj $D/t76901/<tag>.obj --count 5000 --calign \
        --form <K> <flags> --json $D/t76901/<tag>.json 2>&1 \
      | perl -MTime::HiRes=time -ne 'BEGIN{$t=time; $|=1} printf "%7.1f  %s", time-$t, $_' > $D/t76901/<tag>.timed.log

| tag | K | flags |
|---|---|---|
| off | 0 | (none) |
| guardfast | 0 | `--s1-guard --s1-fast` |
| all4 | 1 | `--count-requantize --s1-guard --s1-fast` |

For each: the timed log in full in the report, the total seconds, the result line, and
`stat -f "%Sm  %N" -t "%H:%M:%S" $D/t76901/<tag>.obj*` (the times the failed-attempt logs were written).
Then one table: for each run, how many seconds each attempt took (the time between one `features:` / `sizing:` /
`field:` / `count:` line and the next), which attempts failed and with what message.

## Part 4. The ruler on the shapes whole in both

For every shape that is whole in BOTH `corpus_on3` and `corpus_all4`, one at a time:

    $H/tl.sh 180 $S1/ruler_dirs.sh t<id> $SRC/<id>.obj $R/fast_2026-11-11/corpus_on3/t<id>_K0.obj $D/corpus_all4/t<id>_K1.obj

appended to `$D/ruler_rows.txt` with a `### <id>` line before each (as in
`$R/stage1_2026-11-10_rerun/ruler_rows.txt`). A shape whose ruler does not finish in 180 s is skipped and listed.
Then `$D/ruler_summary.py`, which reads the rows and prints, three times (all shapes; only shapes where the form
term was kept in the new run; only shapes where it was dropped), for each of the columns loops, >20%, corner, detail:
on how many shapes the new setting is lower (better), higher (worse), or the same within a margin (loops 0.3,
>20% 1.0, corner 0.3, detail 0.02), and the median of each column under both settings; and the same for poles and
quads as plain medians. Save as `$D/ruler_summary.txt`.

## Report

Your final message, also saved as `$D/ALL4_REPORT.md`: the checks; `uptime` at the start; the start and end time of
part 1; `corpus_all4_table.txt` in full; `compare.txt` and `form_table.txt` in full; part 3's three timed logs and the table;
`ruler_summary.txt` in full and where `ruler_rows.txt` is; surprises in plain words; what you verified by running
against what you inferred; what you did not do. No em dashes. No verdict on whether the switches should become
defaults.

## Do not

Change, build or commit anything in `$E`. Edit any file outside `$D` (the harness's own temp file
`$H/work/exp/_summ_*.json` written by `summ.sh` is expected and fine). Run Blender 5.3. Run the sweep more than
once, or two heavy jobs at once. Install, delete or move anything. Try to fix a failing shape.

## Stop and report at once if

A "before starting" check fails; the early check in part 1 fails; the drive unmounts; free space on `/` drops
under 3 GB (`df -g /`); anything asks for a password or a permission you were not given here.
