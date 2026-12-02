# Work order: the four switches become the engine's default (for Opus 5.5; written by Fable, 2026-11-24, iMac)

**Goal.** David's word, 2026-11-24 17:14: "Yes, make it the default". The four opt-in switches
`--form 1 --count-requantize --s1-guard --s1-fast` become what `quadre_engine` does when no switch is given, and each
gets a way to switch it off. Nothing else changes. The test is exact: the new build with NO switch must give, byte
for byte, what today's build gives WITH the four switches; and the new build with the four switched off must give
what today's build gives with none.

Base: engine commit c15ae15. One file: `src/quadre_engine_cli.cpp`.

Short names:

    E = /Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE/QUADRE_ENGINE
    C = /Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE/CADRE_REMESHER
    H = $C/ab_harness
    X = $H/work/defaults_2026-11-24        (new; you make it; all outputs and your scripts go here; internal disk)

**Before starting, all must hold (else stop and report):**
- `scutil --get LocalHostName` prints `Davids-iMac`.
- `git -C $E log --oneline -1` starts `c15ae15` and `git -C $E status --short` prints nothing.
- `pgrep -fl "quadre_engine|isotropic_remesh"` prints nothing.
- `$X` does not exist yet. `df -g /` shows 4 or more GB available.

**Rules.** Scripts start with `export PATH=/usr/bin:/bin:/usr/sbin:/sbin:$PATH`. Absolute paths; `git -C $E ...`.
One engine run at a time. Never run with the working directory in a folder that holds `operator.py`. Nothing here
needs the external drive; do not read or write `/Volumes/BAYUS25_26`. The only file you may change outside `$X` is
`$E/src/quadre_engine_cli.cpp`.

One engine run (do NOT use `run_form.sh` here: it always adds `--form`):

    $H/tl.sh 300 $E/build/quadre_engine <input.obj> $X/<dir>/<tag>.obj --count 5000 --calign <switches> \
        --json $X/<dir>/<tag>.json > $X/<dir>/<tag>.log 2>&1

Inputs: chibi `$H/work/input/B01_chibi_ref_world.obj`; bucket `.../B02_bucket_ref_world.obj`; firstsculpt
`.../B06_firstsculpt_ref_world.obj`; alientree `.../B07_alientree_ref_world.obj`; studentB
`.../B10_studentB_ref_world.obj`; bracket `.../B08_bracket_ref_world.obj`; goblin
`$C/AB_2026-11-06/goblin_ref_150k_world.obj`.

FOUR below means the switches `--form 1 --count-requantize --s1-guard --s1-fast`.

## Step A. Before the change (today's build), into `$X/before/`

| tag | shapes | switches |
|---|---|---|
| `<shape>_four` | all seven | FOUR |
| `<shape>_none` | bucket, bracket | (none) |
| `bucket_noguard` | bucket | `--form 1 --count-requantize --s1-fast` |
| `bucket_nofast` | bucket | `--form 1 --count-requantize --s1-guard` |
| `bucket_norq` | bucket | `--form 1 --s1-guard --s1-fast` |
| `bucket_noform` | bucket | `--count-requantize --s1-guard --s1-fast` |

Every run must end with a `result:` line. If one does not, stop and report.

## Step B. The change

1. The four declarations (about lines 295 to 298) become:

```cpp
    double form_stiffness = 1.0;     // stage 1, default since 2026-11-24 (--form K; --form 0 switches it off): the field is pulled to the shape's own direction, stiffness in quad units
    bool count_requantize = true;    // stage 1, step 4, default since 2026-11-24 (--no-count-requantize): the count corrected inside the pass by rounding the arcs again
    bool s1_guard = true;    // default since 2026-11-24 (--no-s1-guard): the rebuild runs with --inside-guard --snap-side --short-slides
    bool s1_fast = true;     // default since 2026-11-24 (--no-s1-fast): the rebuild runs with --fast-search (section 23)
```

2. In the option parsing, keep the existing `--s1-guard`, `--s1-fast`, `--count-requantize` and `--form` lines as they
   are (old command lines must keep working), and add three:

```cpp
        else if (a == "--no-s1-guard") s1_guard = false;
        else if (a == "--no-s1-fast") s1_fast = false;
        else if (a == "--no-count-requantize") count_requantize = false;
```

   Put each right after its positive twin.

3. The usage text. In the `--s1-guard` and `--s1-fast` lines replace `(opt-in)` with `(default; --no-s1-guard switches
   it off)` and `(default; --no-s1-fast switches it off)`. In the `--count-requantize` and `--form K` paragraphs,
   wherever the text says the switch is opt-in or off by default, say instead that it is the default since
   2026-11-24 and how to switch it off (`--no-count-requantize`; `--form 0`), changing as few words as possible.
   Read the two paragraphs before editing; quote the before and after text in the report.

Do NOT touch line 156 (`const double form_stiffness = argc > 21 ? std::atof(argv[21]) : 0.0;`): that is the child's
own argument and the parent always passes it. Nothing else in the file changes: no logic, no message, no JSON field.

Build: `source $E/tools/env.sh` then `cmake --build $E/build --target quadre_engine`. No new warnings from this file.

## Step C. After the change, into `$X/after/`

| tag | shapes | switches |
|---|---|---|
| `<shape>_default` | all seven | (none) |
| `<shape>_four` | chibi, bracket | FOUR (the old spelling still works) |
| `<shape>_off` | bucket, bracket | `--form 0 --no-count-requantize --no-s1-guard --no-s1-fast` |
| `bucket_noguard` | bucket | `--no-s1-guard` |
| `bucket_nofast` | bucket | `--no-s1-fast` |
| `bucket_norq` | bucket | `--no-count-requantize` |
| `bucket_noform` | bucket | `--form 0` |

## Step D. The checks (all must hold; `cmp` on the `.obj` files)

- **D1.** `after/<shape>_default.obj` is byte-identical to `before/<shape>_four.obj`, all seven shapes.
- **D2.** `after/<shape>_four.obj` is byte-identical to `before/<shape>_four.obj` (chibi, bracket).
- **D3.** `after/<shape>_off.obj` is byte-identical to `before/<shape>_none.obj` (bucket, bracket).
- **D4.** Each switch alone: `after/bucket_noguard.obj` = `before/bucket_noguard.obj`; the same for `nofast`,
  `norq`, `noform`.
- **D5.** `after/chibi_default.json` says `"form_stiffness": 1`, `"s1_guard": true`, `"s1_fast": true`; and
  `after/bucket_off.json` says `"form_stiffness": 0`, `"s1_guard": false`, `"s1_fast": false`.
- **D6.** `$E/build/quadre_engine --help` (or the engine run with no arguments, whichever prints the usage) shows the
  three new `--no-...` words. Paste the changed usage lines.

## Report

Your final message, also saved as `$X/DEFAULTS_REPORT.md`: the checks; `git -C $E diff` in full; the build's last
lines; D1 to D6 each PASS or FAIL with the evidence (one line per `cmp`); the usage text before and after; surprises
in plain words; what you verified by running against what you inferred; what you did not do. Save the diff as
`$X/defaults.patch`. No em dashes.

## Do not

Commit (Fable reads the diff and commits). Change any other file, the README, any threshold, message or logic.
Change `isotropic_remesh`'s own defaults. Touch the submodules, the harness scripts or the drive. Run Blender.

## Stop and report at once if

A "before starting" check fails; a step A run has no `result:` line; the build fails for a reason that is not a plain
slip in your edit; any of D1 to D5 fails after one honest look for a slip in your own edit. In every stop case leave
the edit in place and say so.
