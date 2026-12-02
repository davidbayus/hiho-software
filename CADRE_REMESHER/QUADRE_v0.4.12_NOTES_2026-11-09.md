# Quadre 0.4.12: five fixes from the code audit (2026-11-09, Mon evening, iMac Davids-iMac, Fable 5.2)

David's words, 11-09 evening: "can you do a code audit on Quadre and tell me if you can find any fixes before we
continue?", then, on the audit's ten findings: "fix the five, then ship as 0.4.12". "Ship" means what it meant for
0.4.11 this morning: build the zip, run the student-path tests, write the Discord draft, and wait for his "stage".
Nothing reaches students without that word.

All five are in 0.4.7 too (the version students have); none came in with 0.4.11. The other four add-on findings
(a status-bar message that sticks after switching workspace tabs, a good result thrown away when the count retry
hangs, a temp copy left behind after one rare failure, the dead website link in the manifest) are NOT in this
build: he chose the five.

## 1. Design note (written before the code, 19:55)

One change at a time, a test after each, the six-case suite (`ab_harness/suite_op.sh`) before and after, and the
student-path tests on the built zip at the end. The iMac cannot commit SOFTWARE, so each change is saved as its
own patch for the laptop (`ab_harness/commits_2026-11-09/`).

**Change 1: opening another file while a cleanup runs must not kill the button.** The operator keeps "a job is
running" on the class itself (`active_job`), and only `_finish` clears it. Blender ends a running operator from
outside when another file is opened (or the window closes) and never reaches `_finish`; it calls the operator's
`cancel()` if there is one, and there is none. Fix: a `cancel()` that tells the job to stop (the engine's child
processes are killed within a moment, as with Esc), removes the timer, clears the status text and `active_job`.
Test: a real Blender window (sandboxed user folders), press the button, open another file two seconds in, then
check the button is live and a second cleanup runs to the end. The same test on the unchanged code first, to
see the bug.

**Change 2: a parented shape comes back where the original is.** Today the shape is taken into the engine's
space with the object's own rotation and scale, and the result is put at the object's own location: a parent's
position, turn and size are lost (tested: a child of an empty at x = 5, scale 2, turned 90 degrees comes back at
the origin, half size, unturned). Fix: read the object's world matrix instead (everything Blender applies to it:
parent, delta transforms, any rotation mode), take its rotation and scale part into the engine as now, and place
the result at the world position. The result stays unparented with scale 1, as today. Test: the parented Suzanne
lands on the original (surface error near zero); an unparented shape gives the same result as before.

**Change 3: symmetry follows the shape's own axes.** Today the rotation is baked in before the cut, so "X" means
the world's X through the object's origin, while Sculpt Mode and the Mirror modifier mean the object's own X
(tested: Suzanne turned 90 degrees with X on gets her front mirrored onto her back). Fix: split the world matrix
into its turn and the rest; only the rest (scale, and a parent's stretch) goes into the engine, so the engine
works along the object's own axes; the result object carries the turn as its rotation. The cut, the mirror and
the finishing pass then all work in the object's own axes with no other change. Visible difference: a rotated
original now gives a result with the same rotation (today: rotation zero with the turn baked into the mesh).
Scale is still applied (the result has scale 1). Test: the turned Suzanne with X on lands on the original like
the unturned one.

**Change 4: small shapes with symmetry keep a clean centre seam.** The symmetry step measures in fixed Blender
units (the cut's on-plane distance 0.0001, the finishing pass's plane test 0.0001, the mirror's merge distance
0.001), sizes tuned on shapes about 2 units across. On a 1 cm shape the merge distance is three quads wide
(tested: 50 non-manifold edges and 4 collapsed faces on the centre line). Two ways to fix it, to be chosen by
measurement: (a) scale those three distances with the shape; (b) one mechanism: a shape smaller than Blender's
own default primitives is scaled up for the engine and the result scaled back, so every fixed distance (ours
and the engine's own) always sees a normal-size shape. Measure first: where the damage starts as the shape
shrinks, whether a small shape without symmetry is already fine, and how big the class shapes are (so the
change does not touch them more than needed). Test: the 1 cm Suzanne with X on comes back with a clean seam;
normal-size shapes unchanged.

**Change 5: names with accents cannot break the engine's files.** The engine's temp file is named after the
object, and the path goes to the engine's C code as plain bytes; on Windows that code cannot open a path with
accented or non-Latin letters, and a double quote in an object name is not allowed in a Windows file name at
all. Fix, two parts: the temp file gets a fixed plain name (the object's name is not needed in it), which
removes the object-name half everywhere; and on Windows only, when the temp folder or the add-on's own folder
has such letters in it (a user name), the engine is given Windows' short plain spelling of that folder where
one exists, otherwise the path as it is today. The second part cannot be run on a Mac: it is written to do
nothing unless it is on Windows with such a path, and to fall back to today's behaviour on any error. It needs
one Windows volunteer to confirm. Test here: an object named with accents and a quote still works on the Mac;
the temp file has the plain name.

**Version:** 0.4.12 in the manifest and `bl_info`, as the last step.

## 2. As built (19:55 to 20:12; one change at a time, a test after each)

The six-case suite (`ab_harness/suite_op.sh`; its input blends are not in `ab_harness/work/input` on the iMac, so
they came from an earlier session's scratch copy) was run on the unchanged tree first and after every change. The
baseline reproduced the 0.4.11 notes exactly (mean loops off the form 10.03 degrees, corners 6.08, badly bent
corners 0.13 percent, poles 68.0), and **all six rows were identical after every one of the changes**: none of
them touches a shape that sits unparented, unturned and at normal size.

| # | change | the test | before | after |
|---|---|---|---|---|
| 1 | `cancel()` on the operator | real window: press, open another file two seconds in | job still marked running, never told to stop, one engine process alive, button unusable | job cleared and stopped, no engine process, button usable, a second cleanup runs to the end |
| 2 | the world matrix instead of the object's own rotation and scale | surface error of the result against the original, in shape sizes (max): child of an empty at x = 5, scale 2, turned 90 | 0.904 | 0.017 |
| | | delta transforms | 1.856 | 0.011 |
| | | axis-angle rotation mode | 0.207 | 0.026 |
| | | plain, own transform, quaternion mode | 0.018, 0.019, 0.015 | the same |
| 3 | the turn stays on the object, the engine works along the shape's own axes | Suzanne turned 90 about Z, X symmetry | 0.257 | 0.014 |
| | | turned 30 about Z, X symmetry | 0.206 | 0.006 |
| | | unturned, X symmetry | 0.007 | 0.007 |
| 4 | a fixed plain temp file name, Windows short folder names | an object named `Tête "A" 形` on the Mac | worked (the Mac reads such paths) | works; the temp files are `quadre_shape.obj`, `quadre_shape_rem.obj` |
| 5 | the symmetry step's distances shrink with the shape | Suzanne 8 cm, X, 1,500 asked: non-manifold edges | 2 | 0 |
| | | Suzanne 1.3 cm, X: non-manifold edges / collapsed faces / surface error | 50 / 4 / 0.031 | 0 / 0 / 0.006 |
| | | 27 cm, 80 cm, 2.7 units, X; every size without symmetry | clean | the same results |
| 6 | version 0.4.12 | | | |

Notes on the changes:
- **1.** The real-window test is `ab_harness/commits_2026-11-09/gui_cancel_test.py`. Blender does call `cancel()`
  when another file is opened; no second mechanism was needed.
- **2 and 3.** The world matrix is split by `decompose()`: the position and the turn go onto the result object, and
  what is left (the scale, and a parent's stretch) is the engine matrix. Visible change: a rotated original now gives
  a result with the same rotation (before: rotation zero, the turn baked into the mesh). Scale is still applied (the
  result has scale 1) and the result is still not parented. The one case in the test that stays far off is X + Y on
  Suzanne (0.19), which is right: she is not the same front and back.
- **4.** `lib.native_dir()` is used for the temp folder and for the add-on's own `lib` folder (the engine's config
  files). Its Windows branch was exercised with a stand-in for the system call (short name used; a failed call, no
  short name, or no such call at all leave the path unchanged); it has never run on Windows.
- **5.** Measured first: small shapes without symmetry are clean at every size, so only the symmetry step's three
  fixed distances were at fault (the cut's on-plane distance, the plane test in the finishing pass and the hole
  closer, the mirror's merge distance). They are now one number, `plane_eps` = 0.0001 times (the shape's longest
  side / 2), never above 0.0001 (so shapes of 2 units and up keep the old values exactly) and never below 0.000002
  (the precision of the engine's six-decimal files); the merge distance is ten times it. The broader alternative
  (scaling small shapes up for the engine) was not needed.

## 3. The built zip (20:07)

`quadre-v0.4.12.zip`, 5,824,598 bytes (sha256 starts daf9456cbfb7b005), Blender 5.2.0 LTS `--command extension
build`. Its file list is the 0.4.11 zip's, its contents are the tree, and the four engine libraries are identical
to 0.4.11's (so the Mac first-press line still holds). Copies: `CADRE_REMESHER/`, `SJSU_ALL/ART102_FA26/ADDONS_ASSETS/`,
and the post folder `SJSU_ALL/ART102_FA26/DISCORD_POSTS/2026-11-09_QUADRE_0.4.12_UPDATE/` (with `POST_DRAFT.txt`).

Tests on the zip, fresh Blender user folders each time (the 11-09 handoff's recipe):
- Fresh Install from Disk: FINISHED, manifest 0.4.12, enabled, operator and panel properties present.
- The three class shapes at 5,000 with X:

| shape | 0.4.11 this morning | 0.4.12 |
|---|---|---|
| Goblin Armor chest (1.35M faces, 0.67 units wide) | 7,970 faces, whole, smooth, 18 s, 1 non-manifold edge on the seam | 8,008 quads, whole, smooth, 20 s, **no non-manifold edge** |
| DEMO_ONLINE_1 Roundcube.020 (591K) | 5,122 quads, no open edges, 8 s | the same |
| DEMO1 Icosphere.003 (5.4M) | 5,458 quads, 22 s, the 4-edge seam pinhole | the same, pinhole included |

  The armor moved because it is smaller than 2 units, so its symmetry distances are now a third of what they were;
  its known broken seam edge went with them.
- Upgrade in place, no restart: 0.4.7 then 0.4.12 over it (the armor: 0.4.7 gives 24,312 faces, 6 non-manifold
  edges, flat, 85 s; 0.4.12 right after gives 8,008, whole, smooth, 20 s); 0.4.11 then 0.4.12 (the online demo
  sculpt, same result before and after).
- `ab_harness/test_child.py`: all five cases pass, no engine process left.
- `ab_harness/gui_test.py` (the zip installed and the button pressed in a real window): 5,262 faces in 8.4 s, the
  interface alive throughout (16 ticks a second), the original hidden. The file-open test again on the final tree: passes.

## 4. Not checked / known

- **Windows.** Never observed for any version. Change 4's short-name part has not run on a real Windows machine.
- **Changed on purpose:** a rotated original gives a rotated result (change 3).
- Shapes under about 5 mm are at the limit of the engine's six-decimal files; the floor in change 5 says so.
- The DEMO1 seam pinhole is unchanged (the hole closer leaves seam loops alone by design).
- **Audit findings NOT in this build** (David chose the five): the status-bar text that sticks on a workspace the
  student left during the run; a hang or crash in the count retry discarding the first, valid result
  (`stages.py`, the `.first` file); the temp copy left in the scene when `_make_decimated_copy` raises (a closed
  shape with zero volume divides by zero there); the manifest's website `github.com/cadre-lab/quadre` (404, and the
  `cadre-lab` name is unowned) and the Mac error message naming `QUADRE_SETUP_MAC.md`, which is not in the zip.
- The engine's scratch copy of the operator (`QUADRE_ENGINE/blender/operator.py`, not in any build) still has the
  operator bugs fixed here; carry changes 1, 2, 3 and 5 over when the engine gets its own build.

## 5. Records

Laptop commit kit `ab_harness/commits_2026-11-09/` (README, six patches, `fix_tests.py`, `gui_cancel_test.py`;
round trip verified: the patches reversed give the 0.4.11 zip's files byte for byte). Nothing installed in any of
David's Blenders (the iMac's has 0.4.11, the laptop's 0.4.7). Nothing posted: the draft waits on his "stage".
