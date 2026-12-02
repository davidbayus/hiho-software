# WORK ORDER 2: Quadre 0.4.13, the box OFF by default (2026-11-30, iMac)

Written by Fable 5.2 (David's main session) for Opus 5.5 to execute, after work order 1
(`QUADRE_0413_WORK_ORDER_2026-11-30.md`, executed 11:40 to 11:50, every gate held). ONE small edit in ONE file, the
same version number (0.4.13 has not left this Mac), then the tests that the edit can touch and the zip again.

Why: David, 12:46, on whether the box is ticked by default: "Let's go not ticked". With the box off by default the
tooltip's last sentence ("Turn it off to ...") no longer reads right, and the corpus run showed the step is made for
sculpts (on hard-surface parts it moves some hard edges the engine did not keep as lines), so the tooltip says so.

(An extra rule for those hard edges was tried in a scratch copy at 12:45 and is NOT part of this order: holding
every edge of 75 degrees or more also froze the Chibi's eye-socket rims. It is recorded for December.)

## Rules (the same as work order 1)

- Edit only `SOFTWARE/CADRE_REMESHER/quadre/props.py`, and write only where this order says.
- Use the text below EXACTLY. No other change, no reformatting.
- No git. Nothing installed in David's Blenders. Nothing posted. Never delete a file (the scripts overwrite their
  own result files, and step 3 rebuilds the zip in place: both are expected).
- Never run Python or Blender from inside a folder that holds an `operator.py`. Scripts are run with `/bin/bash`.
- David's own Blender may be open (a Blender process without `-b`): leave it alone, never `killall`.
- **Stop and report instead of improvising** when a "must hold" does not hold, a script errors in a way this
  order does not name, or the file does not contain the text to replace.
- `S=/private/tmp/claude-501/-Users-davidbayus-Desktop-DR-BAYUS/7a4d30e1-4844-4e88-9885-8f006ccc0963/scratchpad/q13`,
  `C=/Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE/CADRE_REMESHER`, `A=$C/ab_harness/work/fitaddon_2026-11-30`,
  `BL=/Applications/Blender.app/Contents/MacOS/Blender` (5.2 LTS), `BL53="/Applications/Blender 5.3.app/Contents/MacOS/Blender"`.

## Step 0: before anything

1. The tree must be work order 1's result. From `$C`:
   `patch -p1 -R --dry-run -s < ab_harness/commits_2026-11-30/change_fit_for_subdivision_0_4_13.patch; echo "exit $?"`
   must print only `exit 0`.
2. Keep the first zip for the record: `cp $C/quadre-v0.4.13.zip $S/quadre-v0.4.13_first_build_box_ticked.zip`.

## Step 1: `quadre/props.py`

Replace

```python
        description=(
            "Places the clean shape so it sits on your sculpt once you add "
            "a Subdivision Surface or Multires. Turn it off to use the "
            "low-poly shape as it is"
        ),
        default=True,
```

with

```python
        description=(
            "For sculpts: places the clean shape so it sits on your sculpt "
            "once you add a Subdivision Surface or Multires. Leave it off "
            "to use the low-poly shape as it is"
        ),
        default=False,
```

Then save the change for the laptop, from `$C` (the patch becomes the whole of 0.4.13 against 0.4.12; the first
build's patch is kept beside it under a new name):

```
K=ab_harness/commits_2026-11-30
mv $K/change_fit_for_subdivision_0_4_13.patch $K/change_fit_for_subdivision_0_4_13_first_build_box_ticked.patch
for f in relax.py operator.py props.py ui.py __init__.py blender_manifest.toml; do diff -u --label a/quadre/$f --label b/quadre/$f $K/before/$f quadre/$f; done > $K/change_fit_for_subdivision_0_4_13.patch
```

Must hold: `diff $K/change_fit_for_subdivision_0_4_13_first_build_box_ticked.patch $K/change_fit_for_subdivision_0_4_13.patch`
shows changes only in the `props.py` part: the four changed text lines above (three description lines and the
default), nothing else. Record that diff in your report.

## Step 2: tests

The gate runs of work order 1 set the box explicitly (off, on), and `relax.py`, `operator.py` and `ui.py` are not
touched, so those results stand and are NOT rerun. What this edit can touch is the DEFAULT and the installed zip:

1. **The default is off, and off is 0.4.12.** One run of the tree with the box left at its default, on the class
   Chibi with X, into a new folder, compared with the 0.4.12 zip's kept result:
   ```
   mkdir -p $S/default && cd $S/run && $C/ab_harness/tl.sh 600 $BL -b --factory-startup --python $A/tools/run_fit.py -- $C/ab_harness $C $S/abw/input/chibi_sculpt_full.blend $S/default dflt 5000:X:- > $S/default/_log.txt 2>&1
   grep -E "^AB |QUADRE: Fit|Traceback" $S/default/_log.txt
   cd /tmp && python3 $A/tools/gate_check.py same $A/gates/zip_suite_chibi_q5000_symX_fit-.obj $S/default/dflt_q5000_symX_fit-.obj
   ```
   Must hold: one `AB OK` line, NO `QUADRE: Fit for Subdivision` line, and `SAME FILE, byte for byte`.
2. **The box still works when ticked.** The same shape with the box on, compared with work order 1's box-on result:
   ```
   cd $S/run && $C/ab_harness/tl.sh 600 $BL -b --factory-startup --python $A/tools/run_fit.py -- $C/ab_harness $C $S/abw/input/chibi_sculpt_full.blend $S/default tick 5000:X:1 > $S/default/_log_on.txt 2>&1
   grep -E "^AB |QUADRE: Fit|Traceback" $S/default/_log_on.txt
   cd /tmp && python3 $A/tools/gate_check.py same $A/gates/on_suite_chibi_q5000_symX_fit1.obj $S/default/tick_q5000_symX_fit1.obj
   ```
   Must hold: one `AB OK` line, one `QUADRE: Fit for Subdivision moved 2594 of 2594 points (0 held)` line, and
   `SAME FILE, byte for byte`.

## Step 3: the zip (only if step 2 held)

1. `cd $C && "$BL" --command extension build --source-dir quadre --output-filepath quadre-v0.4.13.zip`
2. Must hold: the sorted file listing (`unzip -l ... | awk '{print $4}' | sort`) equals `quadre-v0.4.12.zip`'s;
   unzipped into a NEW folder `$S/q0413b/quadre`, `diff -rq $S/q0413b/quadre $C/quadre | grep -v __pycache__` prints
   nothing; the four engine libraries (`lib_quadpatches.dll`, `lib_quadwild.dll`, `liblib_quadpatches.dylib`,
   `liblib_quadwild.dylib` in `lib/`) are byte-identical by `cmp` to those in `$S/q0412/quadre/lib/`;
   `grep -c "default=False" $S/q0413b/quadre/props.py` prints `3`. Record the size and `shasum -a 256`.
3. **As a student would, fresh user folders each time** (headless; pipe to a file, grep after). The test script is
   `$A/tools/student_path_fit.py` (the harness's `student_path_test.py` plus a switch for the box):
   ```
   CH="/Users/davidbayus/Desktop/SJSU_ALL/ART102_FA26/CHIBI_LOWPOLY_BASE.blend::Cube.001::5000::X"
   AR="/Users/davidbayus/Desktop/SJSU_ALL/ART102_FA26/COSTUME_&_ASSETS_DEMO (11).blend::Roundcube.006_clean.003::5000::X"
   T=$S/b52; mkdir -p $T/ext $T/cfg $T/scr
   BLENDER_USER_EXTENSIONS=$T/ext BLENDER_USER_CONFIG=$T/cfg BLENDER_USER_SCRIPTS=$T/scr "$BL" -b --python $A/tools/student_path_fit.py -- $C/quadre-v0.4.13.zip "$CH" "$AR" > $S/b52_default.txt 2>&1
   T=$S/b52on; mkdir -p $T/ext $T/cfg $T/scr
   QUADRE_FIT=1 BLENDER_USER_EXTENSIONS=$T/ext BLENDER_USER_CONFIG=$T/cfg BLENDER_USER_SCRIPTS=$T/scr "$BL" -b --python $A/tools/student_path_fit.py -- $C/quadre-v0.4.13.zip "$CH" "$AR" > $S/b52_on.txt 2>&1
   T=$S/b53on; mkdir -p $T/ext $T/cfg $T/scr
   QUADRE_FIT=1 BLENDER_USER_EXTENSIONS=$T/ext BLENDER_USER_CONFIG=$T/cfg BLENDER_USER_SCRIPTS=$T/scr "$BL53" -b --python $A/tools/student_path_fit.py -- $C/quadre-v0.4.13.zip "$CH" "$AR" > $S/b53_on.txt 2>&1
   T=$S/bup; mkdir -p $T/ext $T/cfg $T/scr
   BLENDER_USER_EXTENSIONS=$T/ext BLENDER_USER_CONFIG=$T/cfg BLENDER_USER_SCRIPTS=$T/scr "$BL" -b --python $C/ab_harness/upgrade_test.py -- $C/quadre-v0.4.7.zip $C/quadre-v0.4.13.zip "$CH" > $S/bup.txt 2>&1
   ```
   Record every line starting `SP` or `UP` and every line with `QUADRE:`, `Error` or `Traceback`. Must hold:
   - all four logs: the installed manifest says `0.4.13` and every press ends with a result (`SP OK` / `UP NEW`);
   - `b52_default.txt`: both `SP box (Fit for Subdivision):` lines say `False`, and there is NO
     `QUADRE: Fit for Subdivision` line;
   - `b52_on.txt` and `b53_on.txt`: both `SP box` lines say `True`, and each log has two
     `QUADRE: Fit for Subdivision moved` lines;
   - `bup.txt` (the default after an upgrade from 0.4.7): NO `QUADRE: Fit for Subdivision` line.

## Step 4: report (your final message)

Plain text: which steps ran; every "must hold" with HELD or NOT HELD and the line that shows it; the diff of the two
patches (step 1); the zip's size and sha256; the student-path lines; anything surprising, word for word. If you
stopped early, say exactly where and why. Do not write any other document.
