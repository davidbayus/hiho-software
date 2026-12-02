# Quadre 0.4.13: "Fit for Subdivision" (notes, 2026-11-30)

**READ THIS FIRST (added 2:30 PM the same day).** The build described in sections 1 to 8 below is the day's SECOND
build. David found a major fault in it at his class's own count and it was replaced by a THIRD build the same
afternoon. **Section 9 at the end is the build that exists now.** Where sections 3 and 5 say "box off = 0.4.12, file
for file" and give a zip checksum, that is true of the second build only: the third build's box-off result on an
ordinary sculpt is **0.4.7's**, file for file, and its zip is the one named in section 9.

Built Mon 2026-11-30 on the iMac in David's main session. Fable 5.2 planned, measured, read the pictures and
checked; Opus 5.5 executed two written work orders. Design: `QUADRE_FIT_FOR_SUBDIVISION_DESIGN_2026-11-30.md`.
Work orders: `QUADRE_0413_WORK_ORDER_2026-11-30.md`, `QUADRE_0413_WORK_ORDER_2_2026-11-30.md`.
David's goal for the day, his words: "Let's get to something that we can give as a parting gift to our students."
His go on the build: 11:39 ("Go"). His word on the default: 12:46 ("Let's go not ticked").

## 1. What changed

0.4.13 = 0.4.12 plus ONE thing: a checkbox in the panel, **"Fit for Subdivision"**, under the Symmetry buttons,
**not ticked by default**. Tooltip: "For sculpts: places the clean shape so it sits on your sculpt once you add a
Subdivision Surface or Multires. Leave it off to use the low-poly shape as it is".

With the box ticked, one step is added at the end of the finishing pass (`relax.finish_quads`, on the half shape
before the mirror step). Five rounds; in each, for every point: where Subdivision Surface will finally put it (the
Catmull-Clark limit rule), the nearest place on the original to that (the pass's own `snap`, so its reach, its
thin-wall test and its piece test apply), and the point moved by the difference **along its own normal only**.
A quad that a round's moves would fold, or turn more than 30 degrees from where it faced before the step, gets its
points' moves halved (four times at most, then none). With symmetry on, the rule reads the whole shape (the half
with its mirror images in memory) and plane points stay exactly on their plane.

Never moved by the step: open-border points and every point the pass itself holds or slides; points of any face
that is not a quad; around hard edges the add-on KEPT as lines, every point sharing a quad with a kept-line point
whose quads face 30 degrees apart or more.

With the box off the result is 0.4.12's, file for file. Files touched: `relax.py` (the step), `operator.py`
(the box's state carried to the pass), `props.py`, `ui.py`, the version in `__init__.py` and
`blender_manifest.toml`.

## 2. How it was found (the morning)

Friday's bench (thin-quads design note, section 29) had the step with three holds and one open problem: a thin ear
drawn with too few quads came out crumpled. On a stand-in (`ab_harness/work/fitaddon_2026-11-30/tools/fa_try.py`)
eight rule sets were tried on Quadre's own results. Moving a point along its normal only cured the crumple AND
measured better than Friday's guarded step on every shape; a 30 degree turn limit costs nothing and removes the few
quads turned further. A 20 degree limit, an edge-stretch limit and a "faces the other way" refusal were tried and
not chosen. Table and pictures: the design note.

## 3. The gates (all held)

Results: `ab_harness/work/fitaddon_2026-11-30/gates/`. Tools: `gates.sh`, `tools/run_fit.py`, `tools/gate_check.py`,
`tools/fit_math_test.py`, `corpus.sh`, `tools/corpus_table.py`, `pics.sh`, `tools/student_path_fit.py`,
`tools/gui_shot.py`.

- **Box off = 0.4.12, byte for byte**, on 15 runs: the five bench sculpts, the bracket, Suzanne, the lumpy ball, the
  six-case suite (the full class Chibi with X at 5,000 and 1,500 and without, the bucket, Suzanne with and without
  X) and the Goblin Armor with X. Released 0.4.12 itself gave Friday's kept files byte for byte the same morning.
- **The symmetry math** on a made shape (the half and the quarter with their mirrors in memory against the whole):
  PASS. `test_child.py`: five PASS.
- **Box on**, David's measure (after Subdivision Surface level 2, how far the original lies from the result, in
  hundredths of a quad edge, mean / worst hundredth; box off, then on):

| shape | box off | box on | at the judged features (mean) | folded quads off, on |
|---|---|---|---|---|
| Chibi | 7.18 / 43.5 | 1.49 / 26.9 | 11.5, 1.7 | 0, 0 |
| bucket | 4.45 / 18.7 | 0.69 / 9.0 | | 0, 0 |
| first sculpt | 8.38 / 51.3 | 3.16 / 32.6 | 18.7, 10.8 | 3, 2 |
| alien tree | 7.53 / 36.7 | 1.66 / 19.3 | 12.5, 3.6 | 2, 2 |
| student C | 7.60 / 32.9 | 1.37 / 16.3 | | 4, 4 |
| Suzanne (open) | 6.68 / 33.7 | 1.71 / 17.6 | | 5, 5 |
| lumpy ball | 2.43 / 8.0 | 0.58 / 3.0 | | 0, 0 |
| the class Chibi, X, 5,000 | 6.96 / 51.3 | 1.66 / 32.7 | | 0, 0 |
| the class Chibi, X, 1,500 | 10.63 / 52.6 | 2.50 / 32.9 | | 0, 0 |
| the class Chibi, 5,000 | 6.27 / 34.7 | 1.24 / 21.0 | | 0, 0 |
| suite bucket | 4.27 / 17.7 | 0.60 / 7.3 | | 0, 0 |
| suite Suzanne, 5,000 | 6.96 / 29.9 | 1.83 / 17.6 | | 0, 0 |
| suite Suzanne, X, 2,000 | 10.87 / 46.1 | 3.85 / 33.9 | | 0, 0 |
| Goblin Armor, X | 24.22 / 154.8 | 16.85 / 140.7 | | 100, 88 |
| bracket (hard edges) | 18.65 / 49.3 | 18.55 / 49.1 | | 29, 29 |

- The low-poly shape itself (no Subdivision), the same measure: level or a little closer on the sculpts (Chibi
  4.10 / 33.0 to 3.42 / 22.6), a little farther on the lumpy ball (1.41 / 5.6 to 1.62 / 6.6): the points sit
  slightly outside the sculpt so that the subdivided surface lands on it.
- Open-border points: none moved (Suzanne: 108, 110 and 72 border points). Symmetric results: exactly mirrored
  (worst gap 0.000001), the centre line on the plane. No measurable extra time (the armor 29.9 s off, 29.5 s on).
- **As a student would**, fresh user folders: see section 5.

## 4. The corpus of 60 (Thingi10K Tier 1, mostly hard-edged parts, never looked at before)

`gates/CORPUS.txt`; box off then on through the real operator at 5,000, no symmetry.
- 58 give a result with the box off and with it on. t236142 does not finish within 400 s with the box OFF.
  t1514904 takes 265 s with the box off; run alone with the box on it finishes (430 s, folded quads 227 to 219).
  That slowness is the add-on's own and was there before this build.
- The step never skipped itself. **No shape has more folded quads with the box on**; 16 have fewer (3,930 to 3,831
  in all). No open-border point moved.
- **Hard edges, the limit of this build.** Where the add-on kept a hard edge as a line, the step leaves it alone: of
  59,555 points on edges of 75 degrees or more, 92 percent did not move. On 33 of the 58 shapes it does move points
  on hard edges the engine had not kept (4,503 points, up to 1.1 quad edges on t940414): a dense hard-surface shape
  is simplified before the engine sees it, and its edges are then found only in part.
- **Tried and NOT built (a scratch copy, 12:45):** treat every edge whose two quads face 75 (or 60) degrees apart as
  hard. It stops those moves completely (bracket 65 to 0, t940414 2,853 to 0) and it also freezes the sharp folds
  of sculpts, the Chibi's eye-socket rims among them: Chibi 1.49 / 26.9 becomes 2.12 / 34.5 at 75 and 3.14 / 41.6 at
  60, the alien tree's judged features 3.6 become 6.6, and the socket visibly goes soft again
  (`pics/TRIAL_hard_eye.png`, `TRIAL_hard_ears.png`). A switch by "how much of the shape is sharp edges" does not
  separate the classes either: sculpts at 500 to 1,000 quads have 5 to 7.5 percent of their points on such edges,
  and a sixth of the hard-edged parts have less than that. **What tells them apart is the ORIGINAL, not the quads:**
  a hard-surface edge is sharp between two neighbouring faces of the original itself, a sculpt's crisp socket is
  smooth at the original's own resolution. A rule that reads the original at the nearest place is the next design
  (December). Until then the box is for sculpts, and the tooltip and the post say so.

## 5. The zip and the student path

`quadre-v0.4.13.zip`, 5,827,574 bytes, sha256 `7d5f2d9248f12f198041922b53afbfad51b7fb26997021c345ddde312183319d`,
Blender 5.2.0 LTS `--command extension build` (12:57). Its file list is the 0.4.12 zip's, its contents are the
tree, and the four engine libraries are byte-identical to 0.4.12's (so the Mac first-press line still holds).
Copies: `CADRE_REMESHER/`, `SJSU_ALL/ART102_FA26/ADDONS_ASSETS/`, and the post folder
`SJSU_ALL/ART102_FA26/DISCORD_POSTS/2026-11-30_QUADRE_0.4.13_UPDATE/` (with `POST_DRAFT.txt` and the panel's
screen grab `QUADRE_FIT_FOR_SUBDIVISION_CHECKBOX.png`).

This is the day's SECOND build. The first (11:47, 5,827,571 bytes, sha256 starts f57d5f70) had the box ticked by
default and the older tooltip; every gate of section 3 ran on it. The second differs in `props.py` only (the
tooltip's text and `default=False`; checked file against file), and was tested for exactly that:
- the tree with the box at its default on the class Chibi with X = the 0.4.12 zip's file, byte for byte, and no
  "Fit for Subdivision" line; with the box ticked = the first build's box-on file, byte for byte;
- the zip installed in fresh Blender user folders (`tools/student_path_fit.py`):

| run | the class Chibi (1,444,858 faces), X, 5,000 | the Goblin Armor chest (1,348,372 faces), X, 5,000 |
|---|---|---|
| Blender 5.2 LTS, box as installed (off) | 5,060 quads, no open edges, smooth, 14.5 s, the step not run | 8,008 quads, no open edges, smooth, 30.1 s, the step not run |
| Blender 5.2 LTS, box ticked | the same quads, 14.6 s, "moved 2594 of 2594 points" | the same quads, 30.4 s, "moved 3978 of 4056 points" |
| Blender 5.3, box ticked | the same, 14.7 s | the same, 22.8 s (3,979 points moved) |

- upgrade in place, Blender 5.2 LTS, no restart: 0.4.7 (5,074 faces, not smooth) then this zip over it: the
  manifest reads 0.4.13, 5,060 faces, smooth, the box off, the step not run.
- The panel in a real window after Install from Disk: `pics/GUI_window_0.4.13.png` (the box shows, unticked).
- Not rerun on the second build: the 15-run gates, the corpus, `test_child.py`, the pictures (their code is
  unchanged; they set the box themselves).

## 6. Pictures

`ab_harness/work/fitaddon_2026-11-30/pics/`. After Subdivision Surface level 2, labelled, one camera a subject:
`GATE_SHEET_*` and `GATE_CLOSE_*` (your original, Quadre 0.4.7 = what students have, 0.4.13 box off, 0.4.13 box on),
`PHONE_*` the same without the box-off panel, `GATE_CAGE_*` the low-poly shape itself box off against on,
`CHECK_bracket.png`, `GUI_window_0.4.13.png` and `GUI_panel_*.png` (the panel in a clean Blender 5.2 LTS).
Fable's read, labels on: clear gains on the class Chibi (mouth back, sockets crisper), the alien tree's knob and
pit, student C's brow marks and cheek dots, Suzanne; mixed on the first sculpt's ears (hollows and pits back, faint
ripples); **the low-poly shape without Subdivision looks rougher with the box on** (`GATE_CAGE_firstsculpt_ears`),
which is why the box is off by default; the Goblin Armor whole either way, no clear gain; the bracket shows no
difference.

## 7. Not checked / known

- **Windows.** Never observed for any version. The step is numpy and Blender's own nearest-point search, both
  already used by the finishing pass.
- The step cannot draw a feature the quads missed (an ear that came out a stub stays a stub).
- Faint ripples on thin, finely detailed features (the first sculpt's ears): the step fits the subdivided surface
  at one place a point, and detail finer than a quad shows up as ripple. A fit that reads more places a quad is
  the cure to design.
- Hard-surface parts with the box ticked: section 4.
- Not looked at in pictures: the corpus shapes. One run a shape everywhere.
- David has seen five pictures from the first build of the day (box on); his own verdict on them is not recorded.
- The two slow corpus shapes and the audit findings left open in the 0.4.12 notes are unchanged.

## 8. Records

Laptop commit kit: `ab_harness/commits_2026-11-30/` (README, the patch, the six files as they were). The iMac
cannot commit `SOFTWARE`. Nothing is installed in David's Blenders by this build. Nothing is posted: the draft and
the zip wait on his "stage".

## 9. The afternoon: David's finding, and the third build (the one on disk)

**What David saw (about 1:55 PM).** In the look-file, his class Chibi with Symmetry X at 1,500 quads: the face
deformed, box off and box on alike. His words: "that's a major deformation and downgrade in quality". 0.4.7 at
the same count is fine. The morning's gates had leaned on 5,000 and on averages and had not looked at that face.

**What it was** (pictures `pics/LOW1500_face_*`, `SWEEP_faces_*`, `DIAG_four_layouts_*`; tools and result meshes
`scratch_kept/`):
- The layout at 1,500 has no loop on the eye sockets' inner rim; quads run across it, the socket walls come out
  as ramps and the face between the eyes reads as a raised plate.
- Both versions have the fault on different counts: over ten typed counts (500 to 3,000) 0.4.7 breaks at 500 and
  is soft at 1,660; 0.4.12 breaks at 1,500, smears a socket at 750, creases the brow at 1,660.
- 0.4.11 = 0.4.12 at all ten counts: the shift came with 0.4.8 (11-06), which changed how a dense closed sculpt is
  simplified before the engine sees it (one voxel pass, then edge collapse, in place of 0.4.7's up to three voxel
  passes, each 1.5 times coarser). It was meant for thin shells and was applied to every dense closed shape.
- Quadre builds four candidate layouts a press and keeps the lowest "loops + corners" score. Forced one by one, a
  clean candidate existed at all four bad cases (the engine's own map each time); the score kept the broken one.
  Two quick judges did not tell them apart (raw quad centres off the shape; edges across sharp folds). David's
  subdivision measure at the sockets does (19.3 against 13.7 at 1,500) but over the whole shape does not.
  **The choosing is not fixed by this build. It needs its own design and a low-count bench read as pictures.**

**The third build** (design `QUADRE_0413_SIMPLIFY_PATH_DESIGN_2026-11-30.md`, work order
`QUADRE_0413_WORK_ORDER_3_2026-11-30.md`; David's word about 2:07 PM: "No if you found the solution let's fix it").
ONE edit in `operator.py::_make_decimated_copy`: a thin shell over its triangle budget is collapsed as before; any
other dense closed shape over the budget gets 0.4.7's coarser voxel passes again, pass for pass. Run in a scratch
copy first over all 15 gate runs, then built. Gates, all held (`gates/CHECK47.txt`, `CHECK3.txt`, `CHECKS.txt`,
`MEASURE.txt`; the earlier builds' results are in `gates/builds_on_the_0412_path/`):
- **Box off = Quadre 0.4.7, byte for byte:** the class Chibi with X at all ten counts from 500 to 3,000 (1,500 and
  1,660 among them), at 5,000 with and without X; the five bench sculpts at their counts; first sculpt, alien tree,
  student C and bucket at 1,500 and 2,500; the lumpy ball; the suite bucket; all three Suzannes. 31 of 33 runs.
  The two that differ, as designed: the bracket (the same points, six more faces: the small hole 0.4.11 closes) and
  the Goblin Armor (thin shell: the 11-06 path, the same file as the 0.4.12 zip's; 0.4.7 gives 24,312 faces in
  pieces there).
- **The box on the new base** (David's measure after Subdivision 2, mean / worst hundredth, box off then on):
  Chibi 7.00 / 46.9 to 1.59 / 27.1; bucket 4.43 / 21.5 to 0.74 / 9.1; first sculpt 7.40 / 42.6 to 2.74 / 33.4; alien
  tree 7.91 / 36.9 to 1.80 / 20.9; student C 7.60 / 32.9 to 1.37 / 16.3; Suzanne 6.68 / 33.7 to 1.71 / 17.6; lumpy
  ball 2.43 / 8.0 to 0.58 / 3.0; armor 24.22 / 154.8 to 16.85 / 140.7; bracket unchanged. The class Chibi with X:

| typed | made | box off, whole | box off, sockets | box on, whole | box on, sockets |
|---|---|---|---|---|---|
| 500 | 548 | 19.75 / 93.1 | 28.3 | 8.06 / 58.0 | 18.4 |
| 750 | 752 | 15.94 / 136.8 | 12.8 | 6.00 / 94.4 | 5.6 |
| 1,000 | 1,024 | 12.12 / 42.6 | 15.2 | 2.33 / 26.2 | 5.6 |
| 1,250 | 1,278 | 11.87 / 63.1 | 16.1 | 3.03 / 43.7 | 5.6 |
| 1,500 | 1,464 | 10.76 / 58.9 | 16.2 | 2.73 / 40.5 | 5.1 |
| 1,660 | 1,676 | 12.21 / 76.3 | 24.5 | 4.43 / 51.8 | 14.2 |
| 1,750 | 1,684 | 10.94 / 70.8 | 14.2 | 3.03 / 32.6 | 5.3 |
| 2,000 | 2,028 | 9.74 / 66.3 | 17.6 | 2.29 / 42.0 | 6.1 |
| 2,500 | 2,492 | 8.27 / 46.3 | 13.1 | 1.79 / 28.1 | 3.5 |
| 3,000 | 2,900 | 8.10 / 41.9 | 13.5 | 1.66 / 24.5 | 3.6 |

  Four other sculpts at 1,500 and 2,500: the mean falls to between a fifth and two fifths with the box on
  (`CHECK3.txt`). No run has more folded quads with the box on; no open-border point moved; symmetric results
  exactly mirrored. The symmetry math: PASS. `test_child.py`: five PASS.
- The three dense corpus shapes (the only ones of the 60 that reach the changed code) finish box off and on, no
  more folded quads (t940414 179 to 142).
- **The zip:** `quadre-v0.4.13.zip`, 5,827,844 bytes, sha256
  `22f448e4d310d32c0bb9df04650947ddda049dea98762581c2655e295dbbc273` (built 14:25). File list = 0.4.12's, contents =
  the tree, engine libraries byte-identical. Installed in fresh folders: Blender 5.2 LTS box off (the class Chibi
  at 1,500 with X: 1,464 quads, the step not run; the armor 8,008 quads), box on in 5.2 LTS and 5.3, and the upgrade
  from 0.4.7, where the press before and the press after the upgrade give the SAME 1,464 quads.

**What this build is and is not.** On an ordinary dense sculpt it gives the quads 0.4.7 gives, at every count
tried, so nothing a student does today gets worse; it adds the thin-shell path, smooth shading, hole closing, the
five 0.4.12 fixes and the checkbox. It gives up what 0.4.8 had gained on the class Chibi at 5,000 (the ruler's
loops 9.4 to 8.6), and it keeps 0.4.7's own bad draws (the class Chibi at 500: no sockets; soft sockets at 1,660).
A shape the add-on's own test calls a thin shell still takes the 11-06 path and can differ from 0.4.7.

**Rule from this day:** every Quadre gate includes the class's own counts (the class Chibi with X at about 1,500
and at 1,660, the count of David's own class retopo) as PICTURES of the face. A suite mean hides one broken face.

## 10. Installed in David's iMac Blenders (15:46, on his word)

"Fix with the new install and then we can call it for today." The third build's zip (sha256 starts 22f448e4) went
into Blender 5.3 (`--command extension install-file -r user_default --enable`) and into Blender 5.2 LTS (the same
with `--no-prefs`: his 5.2 was open with unsaved work, so the open window and his preferences file were left
alone; that window runs the old 0.4.11 until he restarts it). Before the install the two installed copies were
exactly the 0.4.11 and 0.4.12 zips, both kept.

Checked in each Blender with his real settings (`ab_harness/work/fitaddon_2026-11-30/tools/installed_check.py`,
results `gates/installed/`): installed folder = the zip file for file, enabled, manifest 0.4.13, box default off.
The class Chibi with Symmetry X: in 5.2 LTS, 1,500 (1,464 quads) and 1,660 (1,676 quads) with the box untouched are
Quadre 0.4.7's kept files byte for byte, and 1,500 with the box ticked is the tested build's file byte for byte. In
5.3 the same, except 1,660 sits 0.000003 from the 5.2-made 0.4.7 file: Quadre 0.4.7 run in that same Blender 5.3
gives the installed copy's file byte for byte, so that is Blender 5.3 against 5.2, not the code.
The laptop's Blenders are not touched (11-27: 5.3 = 0.4.12, 5.2 = 0.4.7).
15:55: told of the open window, David answered "that's a students blend file you can close it without saving";
that Blender 5.2 was closed without saving. No Blender is running; both open with 0.4.13 from now on.
