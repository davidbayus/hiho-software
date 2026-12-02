# Work order: finished results with the rebuild guard on, for the eye (for Opus 5.5; written by Fable, 2026-11-24, iMac)

**Goal.** Measurement only. No engine code changes. Run the bench shapes through the scratch operator (finishing pass
on) twice, with the rebuild guard and fast search OFF and ON, and hand back the finished meshes, one ruler table,
the timings and one-mesh-per-image renders. Fable judges the pictures; you do not.

Why: `--s1-guard --s1-fast` took the corpus from 35 whole of 60 to 55. Before David is asked whether they become
defaults, nobody has looked at what they do to the finished bench results (the open item in
`SESSION_HANDOFF_2026-11-12_DESKTOP.md`). The corpus drive is NOT at this Mac today. Nothing here needs it.

Short names used below:

    E  = /Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE/QUADRE_ENGINE
    C  = /Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE/CADRE_REMESHER
    H  = $C/ab_harness
    S1 = $H/work/stage1_2026-11-10
    W  = $H/work/guardlook_2026-11-24          (new; you make it)
    B  = /Applications/Blender.app/Contents/MacOS/Blender      (5.2.0 LTS; NOT "Blender 5.3.app")

**Before starting, all must hold (else stop and report):**
- `scutil --get LocalHostName` prints `Davids-iMac`.
- `git -C $E log --oneline -1` starts `7deb273` and `git -C $E status --short` prints nothing.
- `pgrep -fl "quadre_engine|isotropic_remesh"` prints nothing.
- `df -g /` shows 5 or more GB available. If at any later point it shows under 3, stop and report.
- `$W` does not exist yet.

**Rules for every command.**
- Start every script with `export PATH=/usr/bin:/bin:/usr/sbin:/sbin:$PATH` and `cd $W`. Never run anything with the
  working directory inside a folder that holds `operator.py` (`$S1/q0411`, any `engine_op/quadre`): it shadows
  Python's own module.
- One heavy job at a time. Every Blender or engine run goes through `$H/tl.sh 900 ...`.
- Put the loops in scripts inside `$W` and keep them (they are the record). Long loops run in the background.
- If David has Blender open on screen, leave it alone. Your runs are separate headless (`-b`) processes.

## Step 1. A fresh scratch operator with today's engine

The scratch operator in `$S1/engine_op` carries the engine from 2026-11-10, which does not know the new switches.
Do not touch it. Build a new one:

    SHIPPED=$S1/q0411 zsh $E/blender/make_scratch_op.sh $W/engine_op

Check: `$W/engine_op/quadre/lib/quadre_engine` and `.../lib/isotropic_remesh` are byte-identical (`cmp`) to
`$E/build/quadre_engine` and `$E/build/isotropic_remesh`. If not, stop and report.

## Step 2. The runs (14, one at a time)

Shapes and inputs:

| code | input |
|---|---|
| B01_chibi | `$H/work/input/B01_chibi_ref_world.obj` |
| B02_bucket | `$H/work/input/B02_bucket_ref_world.obj` |
| B06_firstsculpt | `$H/work/input/B06_firstsculpt_ref_world.obj` |
| B07_alientree | `$H/work/input/B07_alientree_ref_world.obj` |
| B10_studentB | `$H/work/input/B10_studentB_ref_world.obj` |
| B08_bracket | `$H/work/input/B08_bracket_ref_world.obj` |
| goblin | `$C/AB_2026-11-06/goblin_ref_150k_world.obj` |

Settings:

| tag | QUADRE_ENGINE_FLAGS |
|---|---|
| base | `--form 1 --count-requantize` |
| guard | `--form 1 --count-requantize --s1-guard --s1-fast` |

One run (keep the WHOLE log, not a grep of it):

    QUADRE_ENGINE_FLAGS="<flags>" QUADRE_TIMING=1 $H/tl.sh 900 $B -b --factory-startup \
        --python $E/bench/run_op.py -- $H $W/engine_op <input> $W/op_out <tag>_<code> 5000: \
        > $W/op_out/_log_<tag>_<code>.txt 2>&1

The result is `$W/op_out/<tag>_<code>_q5000_symoff.obj`; the operator's temp files are copied to
`$W/op_out/_quadre_work_<tag>_<code>_q5000_symoff/`.

Order: all seven `base` runs first, then all seven `guard` runs. Run `base_B01_chibi` alone first and look at its log:
it must contain a line starting `QUADRE ENGINE:` that shows the flags, and a line `AB OK`. If that first run fails,
stop and report (the path is broken; do not debug the operator).

For each `guard` run confirm the `QUADRE ENGINE:` line carries `--s1-guard --s1-fast`, and find the engine's JSON
report among the copied temp files and confirm it says `"s1_guard": true` and `"s1_fast": true`. If the JSON is
not among the copied files, say so and rely on the command line.

A run that fails or falls back is a FINDING, not a stop: record its log's last 20 lines and go on.

## Step 3. Same as 2026-11-10?

For the five shapes that have a stage 1 finished result, compare with `cmp`:

    $W/op_out/base_<code>_q5000_symoff.obj   against   $S1/op_out/form_<code>_q5000_symoff.obj

(codes B01_chibi, B02_bucket, B06_firstsculpt, B07_alientree, goblin). Record identical or not for each. If not
identical, record both face counts. Not a stop either way.

## Step 4. The ruler, one table

The metrics come from `$H/metrics.py` (run by Blender; read `$H/summ.sh` to see the call). Write your own small
script in `$W` (do not edit anything in `$H` or `$S1`) that, per shape, runs `metrics.py` with REF = that shape's
input file on these result files, in this order, skipping any that do not exist:

1. Exoside's result:
   - B01_chibi: `$H/work/suite/chibi_exoside_q5000_symoff_ad50_ac1.obj`
   - B02_bucket, B06_firstsculpt, B07_alientree: `$H/work/bench/<code>_exoside_q5000_symoff_ad50_ac1.obj`
   - goblin: `$S1/goblin/goblin_exoside_q5000_symoff_ad50_ac1.obj`
   - B08_bracket and B10_studentB: none (no Exoside result without symmetry on this Mac)
2. `$W/op_out/base_<code>_q5000_symoff.obj`
3. `$W/op_out/guard_<code>_q5000_symoff.obj`

and prints, from the JSON `metrics.py` writes, these columns per row:
`faces`, `singular` (poles), `curv_misalign_strong_mean_deg` (loops off the form), `curv_misalign_strong_gt20_pct`,
`angle_dev_mean` (corners), `fid_rev_mean_pm` (detail lost), `aspect_mean`, `aspect_p95`, `aspect_gt2_pct` (quads
thinner than 2 to 1), `selfcross_faces_pct`. Save as `$W/ruler.txt`. Keep the JSON files beside it.

Sanity check of your script: its Exoside row for B01_chibi should read close to 6052 faces, 74 poles, loops 6.7,
corners 6.3, detail 0.26 (from `$S1/finished_ruler_all.txt`). If it is far off, you have the wrong REF or the wrong
columns: fix the script, not the data.

## Step 5. The timings, one table

From each run's log line `Info: Done! Clean shape has N faces (you asked for 5,000) [working mesh T triangles in
X s; engine Y s]` and the `AB OK ... time=Zs` line: per shape, base against guard: faces, working-mesh triangles,
rebuild seconds, engine seconds, whole-run seconds. Also any line in a log that starts `form:`, `sizing:`, `s1:` or
mentions a fallback or a retry, quoted as is. Save as `$W/timings.txt`.

## Step 6. The renders (one mesh per image, never two in one frame)

For each of the 14 results, and for the five Exoside files of step 4:

    $B -b --factory-startup --python $H/render.py -- $W/look/<name> 1600 <views> "<label>=<file.obj>"

with `<name>` = `<code>_<tag>` (tags `base`, `guard`, `exoside`), `<label>` = the same, and `<views>` =
`threeq,front,back` (for B01_chibi add `head`: `threeq,front,back,head`). Read the top of `$H/render.py` for the
argument format and how the output files are named. Pole dots stay ON (do not set NO_POLES). Do not crop, do not
montage, do not put two meshes in one image.

## Report

Your final message, also saved as `$W/REPORT.md`:
- each "before starting" check and its result;
- step 1's `cmp` result;
- the 14 runs: OK or failed, in one table;
- step 3's identical / not identical list;
- `ruler.txt` and `timings.txt` pasted in full;
- the list of render files written;
- surprises in plain words; what you verified by running against what you inferred; what you did not do.

No em dashes. No opinion on whether the guard results look better or worse: that is Fable's job from the pictures.

## Do not

Change, build or commit anything in `$E`. Edit any file outside `$W`. Touch `$S1`, `$H/*.py`, `$H/*.sh`. Run
`Blender 5.3.app`. Install, delete or move anything. Run two heavy jobs at once. Try the corpus (the drive is away).
Fix a failing shape.

## Stop and report at once if

A "before starting" check fails; step 1's `cmp` differs; `base_B01_chibi` fails; free disk drops under 3 GB;
anything asks for a password or a permission you were not given here.
