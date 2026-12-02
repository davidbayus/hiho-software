# WORK ORDER 3: Quadre 0.4.13, ordinary sculpts go back to 0.4.7's simplify path (2026-11-30, iMac)

Written by Fable 5.2 (David's main session) for Opus 5.5 to execute. Design and why:
`QUADRE_0413_SIMPLIFY_PATH_DESIGN_2026-11-30.md`. David's word, about 2:07 PM: "No if you found the solution let's
fix it". ONE small edit in ONE function, the same version number (0.4.13 has not left this Mac), then the tests
and the zip again. Fable ran this exact edit in a scratch copy first; every "must hold" below was seen to hold there.

## Rules (the same as work orders 1 and 2)

- Edit only `SOFTWARE/CADRE_REMESHER/quadre/operator.py`, and write only where this order says.
- Use the code below EXACTLY. No other change, no reformatting.
- No git. Nothing installed in David's Blenders. Nothing posted. Never delete a file (step 0 MOVES old results
  aside; the scripts overwrite their own result files; step 4 rebuilds the zip in place: all expected).
- Never run Python or Blender from inside a folder that holds an `operator.py`. Scripts are run with `/bin/bash`.
- David's own Blender may be open (a Blender process without `-b`): leave it alone, never `killall`.
- **Stop and report instead of improvising** when a "must hold" does not hold, a script errors in a way this
  order does not name, or the file does not contain the text to replace.
- At most THREE Blenders of yours at once. Long runs as background jobs; wait for their completion notices.
- `S=/private/tmp/claude-501/-Users-davidbayus-Desktop-DR-BAYUS/7a4d30e1-4844-4e88-9885-8f006ccc0963/scratchpad/q13`,
  `C=/Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE/CADRE_REMESHER`, `A=$C/ab_harness/work/fitaddon_2026-11-30`,
  `BL=/Applications/Blender.app/Contents/MacOS/Blender` (5.2 LTS), `BL53="/Applications/Blender 5.3.app/Contents/MacOS/Blender"`.
  The drive `BAYUS25_26` must be mounted (`ls /Volumes/BAYUS25_26/QUADRE_CORPUS` works); if it is not, stop.

## Step 0: before anything

1. The tree must be work order 2's result. From `$C`:
   `patch -p1 -R --dry-run -s < ab_harness/commits_2026-11-30/change_fit_for_subdivision_0_4_13.patch; echo "exit $?"`
   must print only `exit 0`.
2. `cp $C/quadre/operator.py $C/ab_harness/commits_2026-11-30/operator_before_work_order_3.py`
3. `cp $C/quadre-v0.4.13.zip $S/quadre-v0.4.13_second_build_0412_path.zip`
4. `/bin/bash $A/gates3.sh $S prepare` (moves the earlier builds' lane files into `gates/builds_on_the_0412_path/`).

## Step 1: `quadre/operator.py`, in `_make_decimated_copy`

Replace

```python
                # Over budget: collapse edges down to it (1–3 s on a few
                # hundred thousand triangles). Re-voxelizing coarser, as
                # 0.4.7 did, is what shredded thin shells
                if tris > budget_max:
                    self._collapse(temp_obj, budget_target)
                    tris = sum(len(p.vertices) - 2 for p in temp_obj.data.polygons)
```

with

```python
                # Over budget. A thin shell: collapse edges down to it (1–3 s
                # on a few hundred thousand triangles); re-voxelizing coarser,
                # as 0.4.7 did, is what shredded thin shells. Any other shape:
                # the coarser voxel passes 0.4.7 made, pass for pass. The
                # engine's layout is touchy about the copy it is handed, and
                # collapsing ordinary sculpts too (0.4.8 to 0.4.12) moved
                # which Quad Counts draw a broken layout: the class Chibi's
                # eye sockets came out as ramps at 1,500 (2026-11-30). With
                # this an ordinary sculpt gets the copy, and so the quads,
                # that 0.4.7 gave it
                if tris > budget_max and thin:
                    self._collapse(temp_obj, budget_target)
                    tris = sum(len(p.vertices) - 2 for p in temp_obj.data.polygons)
                elif tris > budget_max:
                    for _ in range(2):
                        voxel *= 1.5
                        mod = temp_obj.modifiers.new("_quadre_decimate", 'REMESH')
                        mod.mode = 'VOXEL'
                        mod.voxel_size = voxel
                        bpy.ops.object.modifier_apply(modifier=mod.name)
                        tris = sum(len(p.vertices) - 2 for p in temp_obj.data.polygons)
                        if tris <= MAX_INPUT_TRIS:
                            break
```

Then, in the docstring of the same function, replace

```python
        rest of the way by edge collapse; open shapes are collapse-decimated
        from the start, because voxel remeshing turns an open shell into
        scraps. The voxel is never bigger than half the wall, so a thin
        shell (armor, a cup, clothing) comes through whole, not in pieces.
```

with

```python
        rest of the way by coarser voxel passes (a thin shell: by edge
        collapse); open shapes are collapse-decimated from the start,
        because voxel remeshing turns an open shell into scraps. For a thin
        shell (armor, a cup, clothing) the voxel is never bigger than half
        the wall, so it comes through whole, not in pieces.
```

Then save the change for the laptop, from `$C`:

```
K=ab_harness/commits_2026-11-30
mv $K/change_fit_for_subdivision_0_4_13.patch $K/change_fit_for_subdivision_0_4_13_second_build_0412_path.patch
for f in relax.py operator.py props.py ui.py __init__.py blender_manifest.toml; do diff -u --label a/quadre/$f --label b/quadre/$f $K/before/$f quadre/$f; done > $K/change_fit_for_subdivision_0_4_13.patch
diff -u $K/operator_before_work_order_3.py quadre/operator.py > $K/work_order_3_only.diff
```

Must hold: `work_order_3_only.diff` shows changes only inside `_make_decimated_copy` (the docstring lines and the
block above). Put that diff in your report.

## Step 2: the runs (background jobs, at most three Blenders at once; wait for every DONE line)

```
/bin/bash $A/gates.sh $S runs off          # 15 gate runs, the tree, box off      -> RUNS off DONE
/bin/bash $A/gates.sh $S runs on           # the same, box on                     -> RUNS on DONE
/bin/bash $A/gates3.sh $S sweep off        # the class Chibi, X, ten low counts   -> SWEEP off DONE
/bin/bash $A/gates3.sh $S sweep on         #                                      -> SWEEP on DONE
/bin/bash $A/gates3.sh $S low q047         # four other sculpts at 1,500 and 2,500, Quadre 0.4.7 -> LOW q047 DONE
/bin/bash $A/gates3.sh $S low off          #                                      -> LOW off DONE
/bin/bash $A/gates3.sh $S low on           #                                      -> LOW on DONE
/bin/bash $A/gates3.sh $S dense off        # the three dense corpus shapes        -> DENSE off DONE
/bin/bash $A/gates3.sh $S dense on         #                                      -> DENSE on DONE
```

Must hold: no `AB FAIL`, no `AB HANG`, no `Traceback` in any of them; `gates/_runs_off.txt` and `_runs_on.txt`
have 15 `AB OK` lines each and no `SKIPPED` line; each sweep prints 10 `AB` lines, each low lane 8, each dense lane 3.

## Step 3: the checks (each alone, in this order)

1. `/bin/bash $A/gates.sh $S math` . Must hold: the last line is `MATH RESULT: PASS`.
2. `/bin/bash $A/gates3.sh $S check47` -> `gates/CHECK47.txt`. Must hold:
   - `SAME FILE, byte for byte` on these twelve lines: `B01_chibi_q6230_symoff`, `B02_bucket_q4640_symoff`,
     `B06_firstsculpt_q8540_symoff`, `B07_alientree_q6930_symoff`, `B11_studentC_q7090_symoff`,
     `lumpy_ball_q5000_symoff`, `suite_chibi_q5000_symX`, `suite_chibi_q1500_symX`, `suite_chibi_q5000_symoff`,
     `suite_bucket_q5000_symoff`, `suite_suzanne_q5000_symoff`, `suzanne_q5000_symoff`;
   - `bracket_q5000_symoff` is `DIFFERENT` with the same points and six more faces (`4989 / 4989 points,
     4986 / 4992 faces`): 0.4.11 closes the small hole 0.4.7 leaves there;
   - `armor_q5000_symX` is `DIFFERENT` (0.4.7 gives 24,312 faces in pieces) and says `thin-shell path: yes`.
   Record the `suite_suzanne_q2000_symX` line as it is (a small shape with symmetry; not judged).
3. `/bin/bash $A/gates.sh $S check` -> `gates/CHECKS.txt`. The lines starting `A.` compare with the 0.4.12 zip and
   are now expected to say DIFFERENT for ordinary sculpts: do NOT judge them, EXCEPT: must hold: the `A.` line
   under `== armor_q5000_symX` says `SAME FILE, byte for byte` (thin shells are untouched). Must hold too: every
   `open-border points` line ends `moved 0 (must be 0)`; every `mirror, box on` line reports a worst gap under
   0.00002; no `folded quads` line has a larger number for box on than for box off.
4. `/bin/bash $A/gates.sh $S measure` -> `gates/MEASURE.txt`. Record it. Must hold: on every line except
   `bracket_q5000_symoff`, the first number after `box on` (after Subdivision level 2) is smaller than the first
   number after `box off`.
5. `/bin/bash $A/gates3.sh $S check3` -> `gates/CHECK3.txt`. Must hold: all ten lines under "the class Chibi,
   Symmetry X: box off against Quadre 0.4.7's kept sweep file" and all eight under "other sculpts at low counts"
   say `SAME FILE, byte for byte`; no `open-border points` part shows a moved count other than 0. Record the rest.
6. ALONE: `cd /tmp && $BL -b --factory-startup --python $C/ab_harness/test_child.py -- $C $S/tc3 2>&1 | grep -E "^TEST|Traceback"`
   Must hold: five `TEST PASS` lines, no `TEST FAIL`, then `TEST DONE`.

## Step 4: the zip (only if every "must hold" of steps 2 and 3 held)

1. `cd $C && "$BL" --command extension build --source-dir quadre --output-filepath quadre-v0.4.13.zip`
2. Must hold: the sorted file listing equals `quadre-v0.4.12.zip`'s; unzipped into a NEW folder `$S/q0413c/quadre`,
   `diff -rq $S/q0413c/quadre $C/quadre | grep -v __pycache__` prints nothing; the four engine libraries in `lib/`
   are byte-identical by `cmp` to those in `$S/q0412/quadre/lib/`; `grep -c "default=False" $S/q0413c/quadre/props.py`
   prints `3`. Record the size and `shasum -a 256`.
3. **As a student would, fresh user folders each time** (headless; pipe to a file, grep after):
   ```
   CH="/Users/davidbayus/Desktop/SJSU_ALL/ART102_FA26/CHIBI_LOWPOLY_BASE.blend::Cube.001::1500::X"
   AR="/Users/davidbayus/Desktop/SJSU_ALL/ART102_FA26/COSTUME_&_ASSETS_DEMO (11).blend::Roundcube.006_clean.003::5000::X"
   T=$S/c52; mkdir -p $T/ext $T/cfg $T/scr
   BLENDER_USER_EXTENSIONS=$T/ext BLENDER_USER_CONFIG=$T/cfg BLENDER_USER_SCRIPTS=$T/scr "$BL" -b --python $A/tools/student_path_fit.py -- $C/quadre-v0.4.13.zip "$CH" "$AR" > $S/c52_default.txt 2>&1
   T=$S/c52on; mkdir -p $T/ext $T/cfg $T/scr
   QUADRE_FIT=1 BLENDER_USER_EXTENSIONS=$T/ext BLENDER_USER_CONFIG=$T/cfg BLENDER_USER_SCRIPTS=$T/scr "$BL" -b --python $A/tools/student_path_fit.py -- $C/quadre-v0.4.13.zip "$CH" "$AR" > $S/c52_on.txt 2>&1
   T=$S/c53on; mkdir -p $T/ext $T/cfg $T/scr
   QUADRE_FIT=1 BLENDER_USER_EXTENSIONS=$T/ext BLENDER_USER_CONFIG=$T/cfg BLENDER_USER_SCRIPTS=$T/scr "$BL53" -b --python $A/tools/student_path_fit.py -- $C/quadre-v0.4.13.zip "$CH" "$AR" > $S/c53_on.txt 2>&1
   T=$S/cup; mkdir -p $T/ext $T/cfg $T/scr
   BLENDER_USER_EXTENSIONS=$T/ext BLENDER_USER_CONFIG=$T/cfg BLENDER_USER_SCRIPTS=$T/scr "$BL" -b --python $C/ab_harness/upgrade_test.py -- $C/quadre-v0.4.7.zip $C/quadre-v0.4.13.zip "$CH" > $S/cup.txt 2>&1
   ```
   (The class Chibi is pressed at 1,500 here on purpose: the count the fault was found at.) Record every line
   starting `SP` or `UP` and every line with `QUADRE:`, `Error` or `Traceback`. Must hold:
   - all four logs: the installed manifest says `0.4.13`, every press ends with a result (`SP OK` / `UP NEW`), no
     `Error`, no `Traceback`;
   - `c52_default.txt`: both `SP box` lines say `False`, NO `QUADRE: Fit for Subdivision` line; the Chibi's `SP OK`
     line says `1,464 faces`; the armor's says `8,008 faces`;
   - `c52_on.txt`, `c53_on.txt`: both `SP box` lines say `True`; two `QUADRE: Fit for Subdivision moved` lines each;
   - `cup.txt`: the `UP OLD` line and the `UP NEW` line show the SAME number of faces (`1,464 faces`), and there
     is NO `QUADRE: Fit for Subdivision` line.

## Step 5: report (your final message)

Plain text: which steps ran; every "must hold" with HELD or NOT HELD and the line that shows it;
`work_order_3_only.diff`; the full text of `CHECK47.txt`, `CHECK3.txt` and `MEASURE.txt`; from `CHECKS.txt` the
armor's `A.` line, every `folded quads` line and every `mirror, box on` line; the TEST lines; the zip's size and
sha256; the student-path lines; anything surprising, word for word. If you stopped early, say exactly where and
why. Do not write any other document.
