# Quadre "Sculpt mode": design note for an opt-in, experimental mode that gives students the new engine's best result (2026-11-27, Fri evening, iMac Davids-iMac, Fable 5.2)

Design only. **No code, no build, no engine run, no Blender run, nothing committed, nothing sent to anyone.** Read
from 14:13 (stopped a minute later at David's usage limit), read and written 21:07 to 21:16 PST by `date`. Every fact below was read in a file today;
where a fact could not be read it is listed as a QUESTION (for David) or a CHECK (for a later session). Engine HEAD
402c1fb. The add-on tree on disk is 0.4.12; the 0.4.7 facts were read from `quadre-v0.4.7.zip` and its notes.

David's direction (14:10): "why don't we start putting it towards that timeline now? Because I can feel the
momentum" and "we don't need to do real testing with the students. I just mean like I could see ourselves getting
to a benchmark, certainly, that I think this is better than what they currently have, right?"

## David, the short version

1. **What this would be:** one new checkbox in the Quadre panel, "Sculpt mode (experimental)", off by default. With
   it on, a smooth, closed sculpt goes to the new engine at its best setting. Anything the new engine cannot do
   falls back to today's Quadre with one plain sentence. With it off, Quadre behaves exactly as it does now.
2. **"Better than what students have" is likely and NOT yet proven.** The engine's best setting is level with
   Exoside by your subdivision test on five sculpts, and on 10-03 you picked Exoside over Quadre 0.4.7 nine times
   of ten. But the engine and Quadre 0.4.7 have never been put side by side. That comparison needs no new engine
   run and no build. It is step 1 of the plan and I recommend it before anything else.
3. **What can truthfully exist by Mon Dec 7:** (a) the benchmark itself, as labelled pictures and numbers, and
   (b) a test build for Apple Silicon Macs that you try in your own Blender first. Not by Dec 7: Windows, Intel
   Macs, symmetry, the ear-tip cures.
4. **Three things I found that you should know now:**
   - The engine program that exists today only starts on the newest macOS (26). A student Mac on an older macOS
     could not run it until it is rebuilt.
   - Windows is not a rebuild. One part of the engine (how it starts and stops its own helper programs) is written
     for Mac and Linux only and has to be written again for Windows.
   - The engine's source is in no public place yet (its repository has no remote on this Mac). The licences are
     all free and fit Quadre's, but they require that the source is offered with the program.
5. **You are asked nine things** (section 9), each with my recommendation. The first three unlock the plan.

## 1. What students have now

**Quadre 0.4.7** (zip `quadre-v0.4.7.zip`, 2026-10-03; notes `QUADRE_v0.4.7_NOTES_2026-10-03.md`).
- **Engine:** QuadWild (QuadWild-BiMDF), as four ready-made library files inside the add-on (`quadre/lib/`), wrapped
  the way the GPL add-on QRemeshify wraps them. The two Mac files hold both Intel and Apple Silicon code (checked
  with `file` today); the two Windows files are 64-bit.
- **Platforms** (the manifest, same line in the 0.4.7 zip and in the tree): `windows-x64`, `macos-arm64`,
  `macos-x64`. Blender 4.2 or newer. Licence GPL-3.0-or-later. **Windows has never been observed for any version**
  (0.4.7 notes, 0.4.12 notes).
- **What it does that the new engine cannot:**
  - open shapes (a hand cut at the wrist, a head with no neck cap): simplified by edge collapse, borders kept;
  - hard edges, seams, material and face-set boundaries: kept as lines through the engine and the finishing pass;
  - symmetry on X and Y: the shape is cut, one half is remeshed, the result is mirrored and welded;
  - shapes in several pieces: it runs and warns;
  - very dense sculpts: a copy is simplified first (above 100,000 triangles);
  - the count: it aims at the typed number, builds once more when it lands more than a twentieth off, keeps the
    closer result and says "you asked for N" (so close to the count, not exactly it; low counts have a floor);
  - one button, a status line that counts up, Esc stops at once, a 300 second limit, a crash in the engine cannot
    close Blender, and if the separate program cannot start it runs inside Blender as before.
- **Its quality mark:** your blind picks on 10-03, Exoside 9, Quadre 0.4.7 1.

**Built and waiting on your word "stage":**
- **0.4.11** (11-06): thin shells come through whole and fast (the Goblin Armor in 22 to 41 seconds, was broken in
  103), every result shaded smooth, tiny holes closed and reported.
- **0.4.12** (11-09): five fixes from the code audit (opening another file mid-run no longer kills the button;
  parented shapes land in the right place; symmetry follows the shape's own axes; clean centre seam on small
  shapes; names with accents cannot break the engine's files). All five faults are in 0.4.7 too.

## 2. The new engine's best setting, and what it needs

**The switches, exactly** (typed by hand today; engine 402c1fb; the bench also passes `--count N --calign`):
`--aniso 1 --size-map --relax-shape own --size-smooth 1.5 --aniso-grade 1.5 --form 16`

**What it needs:** ONE closed piece, smooth, no hard edges, not a thin shell.

**What it gives** (design note = `QUADRE_ENGINE_THIN_QUADS_DESIGN_2026-11-10.md`): level with Exoside by your
subdivision test over the whole shape on all five smooth bench sculpts (27.18); your second choice behind Exoside in
four windows (27.19); and on the first sculpt's ears you put it ahead of Exoside (handoff 14:06).

**Every known way it fails or costs:**

| what happens | how bad | where it is recorded |
|---|---|---|
| stray poles on a gently lumpy shape | the lumpy ball: 146 poles (the engine's default 22, Exoside 12) | 27.15, 27.21 |
| folded quads on hard-edged parts | the bracket: the engine drops the pull by itself and leaves 8 folded quads; small quads spill onto flat faces | 27.21, 19 |
| thin shells | the Goblin Armor: 7 folded quads, and 13,850 quads for 5,000 typed (the run's own report) | 27.21 |
| open shapes refused | Suzanne, the film head, the hand: "this shape is not closed" | 20.5 |
| shapes in several pieces refused | the engine's own message, read in its source | `quadre_engine_cli.cpp` line 482 |
| a shape that does not finish | student A: fails in the layout or runs out a 300 second clock | 20.5 |
| more quads than asked | see the table below | 27.23, 25.9 |
| no low counts | on a stand-in the sizing work alone still asks for 2,200 to 3,300 quads when 300 are typed; not run with the full setting | 25.9 |
| up to twice the time | 16 to 39 seconds on the M3 iMac for the five sculpts; the default 14 to 22 | 27.11, 27.18 |
| a small pit comes and goes with the count | the first sculpt's pit has its loop in 3 runs of 5 | 27.21, 27.22 |
| blunt ear tips | every run; lost in the engine's first step (the working mesh), before any quad is drawn | 27.21, 28.16 |
| a pinched point on a tip | a point where only two edges meet, on or beside an ear's tip in 2 runs of 3 | 28.17 item 5 |
| never run on the 60-shape corpus | so its rate of failure on shapes at large is not known | 27.25 |

**The count, typed against made** (the best setting, from `form_2026-11-27/bench/progress.txt`):

| sculpt | typed | made | over |
|---|---|---|---|
| bucket | 4,020 | 4,723 | about a sixth |
| Chibi | 4,660 | 5,768 | about a quarter |
| student C | 4,760 | 7,220 | about half again |
| first sculpt | 5,660 | 8,760 | about half again |
| alien tree | 4,620 | 7,236 | about half again |

It also answers in jumps: on the Chibi, typing a little more once gave a little fewer (4,720 typed made 5,728).

**The ear tips, since the tips session finished (section 28, handoff 14:44).** The tips are worn off in the engine's
working mesh. The best setting works on a working mesh about a tenth coarser than the default's, because that
mesh's triangle size goes by the typed count while this setting makes more quads than typed. **No switch that
exists moves the tips.** Two cures were tried by hand only (a finer working mesh; placing the points so that the
SUBDIVIDED surface lies on the sculpt). Both work by the numbers on one sculpt, with lumpy sides and a few folded
quads. **Neither is built. Neither is available to students until it is designed, built, benched and seen by you.**

## 3. The student's path, in plain words

**The switch.** One checkbox under the Symmetry row: **"Sculpt mode (experimental)"**. Off by default. Its hover
text: "For smooth, closed sculpts. A new engine that is still being tested. If it cannot handle your shape, Quadre
uses the normal clean-up instead." Nothing else in the panel changes. No second button.

**While it runs.** The same box as today: a line that counts up ("Sculpt mode: building quads... 23s"), "Blender
stays usable, Esc to cancel", the button greyed out. Esc stops the engine at once, as it does today.

**Before the engine starts, the add-on looks at the shape itself** (cheap, inside Blender; the add-on already makes
the first two tests on every shape and the third on dense ones): is it closed, is it one piece, is it a thin shell. If the shape is open, in pieces or
thin, the engine is not started at all.

**When the engine refuses, fails, runs out of time or cannot start:** today's Quadre runs on the same shape
straight away, and the finish message carries ONE extra sentence, for example: "Sculpt mode needs a closed,
one-piece shape, so the normal clean-up was used." or "Sculpt mode could not finish this shape, so the normal
clean-up was used." Never a traceback, never a dead button. The cost of a late failure is waiting twice.

**Hard-edged parts.** The engine's own report says whether it found hard edges and whether it dropped the pull
(`feature_edges`, `form_fell_back`). On the five sculpts both read "no"; on the bracket both read "yes" (read today
in the kept reports). So the rule: if the report says either, the result is thrown away and today's Quadre runs,
with the sentence "This shape has hard edges, so the normal clean-up was used."
**What no rule catches:** a gently lumpy shape. Nothing in the report tells the lumpy ball from a good sculpt. A
student would get a usable mesh with far too many poles. That is the main reason the mode says "experimental".

**The count.** Three ways; I recommend the middle one.
1. One run, and say the truth ("has 7,220 faces (you asked for 4,760)"). Fast, and often half again over.
2. **At most two runs (recommended):** run once, read how far over it landed, type a corrected count, run again,
   keep the closer one, and say the truth. This is what today's Quadre already does with its own engine. Cost: up
   to twice the time, so about half a minute to a minute and a quarter on a Mac like yours.
3. A full search like the bench's (`ab_harness/work/turn_2026-11-26/tools/t_next.py`, up to four runs). On the
   bench it took one to four runs and on two sculpts of five it still ended 3 percent off after four. Cost: up to
   four times one run, about one to two and a half minutes. Too slow for a button.
The real cure is inside the engine and is not built (25.9; 28.17 item 2). CHECK: how close two runs land on the
five sculpts (the kept runs can answer most of it without a new run).

**Symmetry.** The engine has none that works (its own symmetry switch is marked "not yet right" in its README and
is retired; the replacement, a marked centre line, is not built). So in Sculpt mode the Symmetry buttons are greyed
out with one line under them: "Sculpt mode does not do symmetry yet." A symmetric sculpt then gets a result that is
close to symmetric, not exactly. The other choice is to use today's Quadre whenever a Symmetry button is on. Your
call (section 9, item 3): you know how much your students lean on it.

**Dense sculpts.** CHECK, and it matters: the bench fed the engine 150,000-triangle copies of each sculpt. The
add-on hands its engine a copy simplified to about 80,000 triangles. Whether the best result survives that
hand-over has not been measured for this setting (it was measured once for an older setting on the Chibi and held,
section 17). If it does not, Sculpt mode hands over a finer copy.

## 4. Plumbing

**What exists in the add-on students have:**
- `quadre/child.py`: starts each engine step as a separate program with Blender's own Python, watches it, stops it
  after 300 seconds or on Esc, and reports "could not start" so the operator can run the step inside Blender.
- `quadre/engine_runner.py`: the small program that is started. It loads the QuadWild libraries and runs one step
  ("rebuild" or "layout"). **The name `quadre_engine` inside it is only a stand-in Python package name** so the
  add-on's own files load without Blender. It is not the new engine and does not call it.

**What exists as a scratch copy, never in any build** (this is the "scratch operator"):
- Source: `SOFTWARE/QUADRE_ENGINE/blender/` (`operator.py`, `child.py`, `quadre_engine_runner.py`,
  `make_scratch_op.sh`). The script copies the shipped `quadre/` folder, lays these three files over it and puts
  the two engine programs in its `lib/`.
- The copy the finishing pass was measured through on 11-25: `ab_harness/work/stage1_2026-11-10/engine_op/quadre`
  (Quadre 0.4.11's operator with the engine behind it), run headless by `QUADRE_ENGINE/bench/run_op.py`, with the
  engine program given through `QUADRE_ENGINE_BIN` and its switches through `QUADRE_ENGINE_FLAGS` (section 17.1).
- Its limits: no symmetry, no crease lines handed to the finishing pass, switches read from the environment, and it
  still has the four operator faults that 0.4.12 fixed (0.4.12 notes, section 4).

**What would be new** (one change at a time, section 8):
1. One property and one panel row.
2. One branch in the operator's job: with the switch on, one engine step in place of "rebuild" plus four layouts;
   the three tests before it; the fallback after it. With the switch off the branch is never entered.
3. A runner for the engine program, taken from the scratch `quadre_engine_runner.py`, with the switch list written
   in the add-on (never read from the environment).
4. The engine programs inside `lib/`, per platform (section 5). There are TWO and they must sit side by side:
   `quadre_engine` and `isotropic_remesh` (README, "Build").
5. The fallback sentences.
The finish stays today's: import, close tiny holes, finishing pass, name, hide the original, the message.

**CHECKS before a work order:**
- **Does the add-on's finishing pass (`quadre/relax.py`) keep a `--form 16` result?** Not checked (27.25). It only
  moves points, so loops and poles cannot change; what can change is how well the shape is held (tips, the pit, the
  subdivision distance). Measure your subdivision test before and after the pass on the five sculpts through the
  scratch operator. If the pass costs anything, Sculpt mode skips it.
- The hand-over of dense sculpts (section 3).
- Whether a program file keeps its "may be run" mark through Blender's zip install on a Mac.

## 5. Programs for the students' machines

**Today** (read with `file` and `otool`): `SOFTWARE/QUADRE_ENGINE/build/quadre_engine` and `build/isotropic_remesh`,
both `Mach-O 64-bit executable arm64`, both linking only `libc++` and `libSystem`. **Both are stamped for macOS
26.0 or newer** (the build set no older target), so they will not start on an older macOS.

**Apple Silicon Macs on older macOS, and Intel Macs.** From the build files this is a rebuild with two settings
(both chip types; an older macOS target). Nothing ready-made stands in the way: every part is compiled from source.
What cannot be known without trying: whether the newest C++ library pieces the code uses are allowed for an older
macOS target, how slow it is on an Intel Mac, and whether an Intel Mac gives the same mesh (every number in this
note was measured on Apple Silicon).

**Windows.** Not a rebuild. `src/quadre_engine_cli.cpp` starts and stops its helper programs with Mac and Linux
system calls only (`posix_spawnp`, `waitpid`, `kill`), and finds its own location with a Mac and a Linux branch and
no Windows one. Those parts need a Windows version written, then a Windows compiler has to accept the rest. What
cannot be known without trying: whether it compiles, whether results match, the speed. And there is no Windows
machine in this work: Quadre itself has never been seen running on one.

**Mac Gatekeeper.** The Mac Setup Guide (`QUADRE_SETUP_MAC.md`) exists. Its Terminal command clears the whole
`quadre` folder, so it would cover the new programs too. Its System Settings route names the two library files
only; how macOS treats a blocked PROGRAM started in the background (a dialog, or a silent stop) is not known
without trying on a Mac that downloaded the zip. Known already: the guide is not inside the zip, though the error
message names it (0.4.12 notes). In this design a blocked engine is one more "could not start", so the student gets
today's Quadre and a sentence that points to the guide.

**QUESTION FOR DAVID:** which machines do the Art 241 lab and the online section use (Mac or Windows, which macOS,
any Intel Macs)? Everything about who could receive a test build hangs on this.

## 6. Licences

Read today, each in the file named. I am not a lawyer; this is what the files say.

| part | licence | where read |
|---|---|---|
| the engine's own code | GPL-3.0-or-later | `QUADRE_ENGINE/README.md` line 5; headers of `src/symmetry.h`, `src/feature_chains.h` |
| `src/quadre_base.h`, `src/quadre_slim.h` (derived from metriko) | MPL-2.0 | their headers |
| `src/quadre_remeshing.cpp`, `.h` (copied from PMP) | MIT | their headers |
| metriko (the base library) | MPL-2.0 | `external/metriko/LICENSE`; 45 file headers |
| PMP (the working mesh) | MIT | `external/pmp/LICENSE.txt` |
| libigl | MPL-2.0 for its core; a GPL part exists | `build/_deps/libigl-src/LICENSE.MPL2`, `LICENSE.GPL`; `CMakeLists.txt` switches every COPYLEFT and RESTRICTED module off |
| Eigen | "primarily MPL2", some files BSD or similar | `build/_deps/eigen-src/COPYING.README` |
| SuiteSparse | not used | `CMakeLists.txt` (off "until its licence mix is checked"); the programs link only system libraries |

**Can it ship inside a GPL-3.0 add-on with zero paid dependencies? By these files, yes.** MIT and MPL-2.0 code may
be combined into a GPL work. The MPL allows it unless a file is marked "Incompatible With Secondary Licenses", and
no source file carries that mark (searched). No paid tool or solver is involved: the compiler is Apple's, cmake and
ninja are free, and metriko's own README says it needs no commercial solver.

**Unclear or missing, to settle before any student gets the program:**
1. The engine's repository has no licence file of its own at its top. One line of README is all that says GPL.
2. **The source must be offered with the program** (GPL and MPL both require it). The engine's repository has no
   remote on this Mac, so as far as I can see it is published nowhere. CHECK on the laptop; then your decision.
3. The zip would need a short notices file naming metriko, PMP, libigl and Eigen with their licences.
4. Two metriko files carry no licence line of their own (`lib.h`, `hmesh/hmray.h`), and two name a second author
   (Amir Vaxman, 2021, MPL). The repository's licence covers them as far as I can tell. Not verified further.
5. I did not read libigl's per-file headers, and what is compiled into the two programs was read from the build
   files, not from the programs themselves.

## 7. The gate before any student gets it

**A. The mode off changes nothing.**
- `ab_harness/suite_op.sh` (six cases) on the tree before the change and after it, with the switch off: the result
  files must be the same byte for byte (compared by checksum, not only by the table).
- `ab_harness/test_child.py` (five cases) passes, no engine program left running.
- Stated plainly: the build is identical to the version it is built ON. That is 0.4.12, the tree on disk, not 0.4.7
  (section 9, item 2).

**B. The mode on never leaves a student stuck.** New cases beside `test_child.py`: the engine programs missing; an
open shape; a shape in pieces; a hard-edged part; the engine stopped mid-run; Esc; the time limit. Each must end in
today's Quadre result (the same file as with the switch off) or a clean cancel. Then the student-path tests on the
built zip (fresh install, upgrade over 0.4.7, the button pressed in a real window), as for 0.4.12.

**C. The measuring job: the engine's best BESIDE Quadre 0.4.7.** (DONE 2026-11-27, 21:38 to 22:01: section 29 of
`QUADRE_ENGINE_THIN_QUADS_DESIGN_2026-11-10.md`, work folder `ab_harness/work/fit_2026-11-27/`. By the marks fixed
below the engine's best is better on five shapes of five; your eye is the mark still open. The extra run on a denser
file was not made. What follows is the specification as it was written.) Never made. Until it is, "better than what they
have" is likely and unproven. Specified so a later session can run it from here. **It needs no engine run and no
Exoside run:** those results are kept. It needs short Quadre 0.4.7 runs in Blender 5.2 LTS, so it waits for a free
machine (one heavy job at a time).
- **Where:** the main session proposed a measuring job to you at 21:12 that includes Quadre 0.4.7
  (`ab_harness/work/fit_2026-11-27/`, to be section 29 of the thin-quads note). If you start that one, this
  side-by-side is made there and the list below is what it must contain. Otherwise: a new
  `ab_harness/work/students_<date>/` with its own README.
- **Shapes and the one count per shape** (24.10): Chibi 5,948, bucket 4,657, first sculpt 8,751, alien tree 7,470,
  student C's one copy 7,140. Inputs: the five lines of `form_2026-11-27/bench.sh` (lines 20 to 24).
- **Four results per shape:**
  1. your original (the input itself);
  2. **what students have now:** Quadre 0.4.7 from `quadre-v0.4.7.zip`, unzipped to a scratch folder, the real
     operator run headless on the same input file by `QUADRE_ENGINE/bench/run_op.py` (it takes an OBJ), no
     symmetry, landed within 2 percent of the shape's count in up to four tries (`t_next.py`), otherwise marked
     "closest";
  3. the engine's best: the kept files `form_2026-11-27/bench/<shape>_r_f16_c<typed>.obj` (Chibi c4660, bucket
     c4020, first sculpt c5660 and its four neighbours, alien tree c4620, student C c4760);
  4. Exoside: the kept results named in the same `bench.sh` lines.
  Worth adding as a fifth, five more short runs: Quadre 0.4.12, since it is what students would get next.
  A student's own sculpt is denser than these input files. Where the dense file is on this Mac (first sculpt, alien
  tree, student C: `turn_2026-11-26/exo/*.blend`) one more 0.4.7 run on it shows whether that changes its result.
- **The measure:** your subdivision test, `form_2026-11-27/tools/f_subd.py` (Subdivision Surface levels 1 and 2;
  how far your original lies from the result, average and worst places; whole shape and at the features of
  `out/features.json`). Beside it poles and folded quads (`tools/f_read.py`) and the seconds of each run.
- **Fixed beforehand, what counts:** on a shape the engine is "better" when its average after level 2 is lower than
  0.4.7's by more than the measure's own scatter (0.2 in the average, 2 in the worst places, 27.11), it has no more
  folded quads, and your eye does not put 0.4.7 ahead. The claim "better than what they have, on smooth closed
  sculpts" stands if that holds on at least four of the five and no shape is clearly worse.
- **Pictures, in the form you judge:** per shape ONE labelled sheet after Subdivision Surface level 2, shaded
  smooth, no wireframe, one camera: your original, what students have now, the engine's best, Exoside. Then matched
  close-ups, one subject per image, at the features you have judged (the Chibi's eye sockets, the first sculpt's
  pit and ears, the alien tree's knob and pit; cameras from `form_2026-11-27/windows.conf`). Where a small feature
  is the subject, more than one run or the run named. Numbers first, then my written read, then you see the clear
  and the disagreeing windows.

**D. The checks of sections 3 to 6** (the finishing pass, the hand-over, the count in two runs, the source and
notices) each closed or decided.

## 8. A dated plan, today to Mon Dec 7, 2026

Each step is your word. One change per step, tested before the next. Opus builds from a written work order, Fable
verifies. Commits are the laptop's. The dates are the earliest each could happen, not promises. (ART 102-01 meets
Mon Nov 30, Wed Dec 2, Mon Dec 7. By the registrar's table the online section meets Tue Dec 1 and Thu Dec 3, so its
last meeting is Dec 3; I did not check the syllabus.)

| step | what | earliest | fits by Dec 7? |
|---|---|---|---|
| 1 | The measuring job of 7C: the engine beside Quadre 0.4.7, labelled pictures for you. No build. | Sat Nov 28 | **Yes.** About an hour of machine time plus my read. |
| 2 | The two checks through the scratch operator (finishing pass; dense hand-over) and the two-run count. Engine runs, no build. | Sun Nov 29 | Yes. |
| 3 | Work order, then change 1: the engine step and its runner inside the add-on, reachable only by a hidden test switch, no panel change. Gate A and B. | Mon Nov 30 | Yes. |
| 4 | Change 2: the three tests before the engine and the fallback with its sentences. | Tue Dec 1 | Yes. |
| 5 | Change 3: the checkbox, the status line, Symmetry greyed out. | Wed Dec 2 | Yes. |
| 6 | Change 4: the count in two runs. | Thu Dec 3 | Likely. |
| 7 | A test zip for Apple Silicon, installed in YOUR Blender 5.2 only. You try it on your own sculpts. | Fri Dec 4 | Likely, if steps 3 to 6 each pass first time. |
| 8 | Rebuild the two programs for older macOS and Intel; Gatekeeper tried on a second Mac from a downloaded zip. | Sun Dec 6 | **Uncertain.** It may compile first time or not at all. |
| 9 | Windows. | after Dec 7 | **No.** |
| 10 | The engine's source made public, a licence file, the notices file. | any day | Yes, small, but it is your decision and a laptop job. |

**What "a benchmark he can hand to a student" can truthfully mean on Dec 7:**
- **Certain, if step 1 comes out as expected:** the benchmark as pictures and numbers. "On smooth, closed sculpts,
  the new engine holds your shape better under Subdivision Surface than the Quadre you have now." You could show
  that on Dec 7 with nothing installed anywhere.
- **Likely:** a test build for Apple Silicon Macs that you have tried yourself, clearly marked experimental, that
  falls back to today's Quadre on everything else. Whether any student gets it is your per-item call. On Dec 7 it
  would still be: Mac only, possibly newest macOS only, no symmetry, more quads than asked (said honestly), blunt
  ear tips, too many poles on gently lumpy shapes, never run on the corpus.
- **Not by Dec 7:** Windows; a verified Intel build; symmetry; a count that lands; any cure for the tips.

**Where the two hand-tried cures of the tips session fall.** Not in this build. Each is an ENGINE change with its
own design section, build, bench and pictures (28.17: a working mesh that keeps thin tips; points placed for the
subdivided surface; a tip's point held in place). They belong to December, which you kept open for experimenting.
A cure joins Sculpt mode's switch list only after its own bench, the lumpy ball and the corpus, and your eye. The
same holds for the two items still standing from this morning (27.24: the annealing; the pull by the place), which
are what could one day cure the stray poles and the folded quads.

**One road that does not wait for any of section 5** (the main session's idea at 21:08, not tested): the "points
placed for the subdivided surface" step works on ANY finished quad mesh, Exoside's included. It could sit in the
add-on's own finishing pass (`quadre/relax.py`, plain Python) and help the Quadre students already have, on Windows
and both kinds of Mac, with no new program to build or unblock. It needs its own bench first (folds and lumps on
the one sculpt tried), and it would be its own small change with its own gate. If that bench is good, it may reach
students sooner than Sculpt mode, and the two do not exclude each other.

**The fallback: Spring.** Your rule: the student build is locked before Wed Jan 27, 2027.
- **December:** the engine cures above; the count; the Windows version and the Intel build; the engine's source
  public.
- **Early January:** the best setting on the 60-shape corpus (never run); symmetry decided; gates A to D on the
  build as it will ship.
- **By about Jan 20:** a release candidate on your machines, a week before the lock.
- **Jan 27:** the lock holds whichever is ready: 0.4.12 as it is, or 0.4.12 with Sculpt mode. If Sculpt mode is not
  through its gates, students get 0.4.12 and lose nothing.

## 9. David's decisions

1. **Run the side-by-side with Quadre 0.4.7 first, before any build?** Recommended: yes. It is the benchmark you
   asked about, it needs no engine run, and it tells us whether the rest is worth the week.
2. **Which Quadre is "today's Quadre" under Sculpt mode: 0.4.12 or 0.4.7?** A build can only be identical to one.
   Recommended: 0.4.12. It is the tree on disk and carries five fixes. That means your "stage" for 0.4.12 comes
   with or before Sculpt mode.
3. **Symmetry in Sculpt mode:** greyed out with a line saying so (recommended), or today's Quadre whenever a
   Symmetry button is on?
4. **The count:** at most two runs and say the truth (recommended), one run, or a full search.
5. **The Dec 7 target:** the benchmark as pictures, plus a Mac test build that only you try (recommended). No
   student receives anything unless you say so, item by item.
6. **Which machines do your students use** (the Art 241 lab and the online section)? I cannot read this anywhere.
7. **The engine's source: may its repository be made public** (as the HIHO software repository already is)? It is
   required before any student gets the program. Recommended: yes, with a licence file added.
8. **Windows: start in December?** Recommended: yes, as its own piece of work. And: may the three DMA Windows
   render PCs be used to try it, since there is no other Windows machine?
9. **The name on the panel:** "Sculpt mode (experimental)" (recommended), and which version number a test build
   carries.

## What is not verified (in one place)

- The engine's best setting beside Quadre 0.4.7: never measured (7C).
- Whether the add-on's finishing pass keeps a `--form 16` result; whether the add-on's simplified copy of a dense
  sculpt is fine enough; how close two runs land on the count.
- Anything on Windows, on an Intel Mac, or on a macOS older than 26. Gatekeeper's treatment of the two programs.
- The best setting on the 60-shape corpus, and on any shape beyond the five sculpts and the six controls.
- Whether the engine's source is published anywhere (no remote on this Mac; the laptop not checked).
- The 0.4.7 facts were read from its zip and notes; I did not run it. The licences were read from files, not
  judged by a lawyer.
- Which machines students use, and the online section's last meeting date.
