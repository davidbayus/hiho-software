# Quadre engine: why the surface rebuild (stage S1) never finishes

Probe run 2026-11-10, 18:20 to 19:12, on the iMac. Diagnosis only: nothing was fixed, and the engine's own folder
(`SOFTWARE/QUADRE_ENGINE`, HEAD ecb3375) was not touched. `git status --short` there prints nothing.

## Short answer

The rebuild cuts long edges in half and then snaps each new middle point onto the original surface. On the
shapes that stick, some edges of the working mesh run **through the inside of the solid**, from one face of a
plate to the opposite face. The middle of such an edge sits inside the plate, so the snap drops it straight
onto the nearest face, half a plate-thickness away. The new edge from that point back to the far face is
still as long as the plate is thick, so it is still "too long" and gets cut again, and the same thing happens
again. When the plate is thicker than about 1.33 target edges, the cutting can never make these edges short
enough. Each cut also adds new through-the-plate edges (the new point is joined to the corners across from it),
so the number of edges to cut grows by 1.4 to 1.7 times on every pass instead of shrinking. The program does
stop each round after 10 passes (PMP's own limit), but by then the mesh has grown by an order of magnitude, the
cleanup step after it slows to a crawl, and the next round starts from an even bigger pile. In practice it
never ends.

It is **not** a NaN, not a point thrown far away, and not a broken size setting: none of those appeared in
any run.

Eight of the other fourteen shapes stick the same way. Five stick for different reasons (all still in the first
round at 30 s, or simply slow), and one was too big to instrument. Table below.

## What was run

**Part 1, instrumented copy.** In `/Volumes/BAYUS25_26/QUADRE_CORPUS/_runs/stage1_2026-11-10_probe_s1/instr/`:
copies of `src/isotropic_remesh.cpp`, `src/feature_chains.h`, PMP's `src/pmp` (without the viewers), Eigen and
the predicates library. Built there with the same compiler flags the engine's build uses (read from its
`compile_commands.json` and `build.ninja`), by `build.sh` in that folder. An unchanged copy
(`isotropic_remesh_plain`) behaves exactly like the engine's own program: edge 0.744569 finishes with 53,320
triangles in 3.4 s, edge 0.744569208 is still running at 20 s. So the copy reproduces the fault.

Prints were added only in the copy of PMP's `algorithms/remeshing.cpp` (the untouched original is saved beside
it as `remeshing.cpp.orig`; the three rounds as `remeshing.cpp.round1`, `.round2`, and the live file is round 3):

- Round 1: per pass of `split_long_edges()`: pass number, edge count, longest edge, the split threshold, the size
  setting's range, how many edges were cut; after every snap (`project_to_reference`) a check for a NaN or
  infinite position and for a move over 2 target edges, with the nearest original face and its smallest
  corner angle; a check for a size setting that drifted; a hard stop at 3 million edges.
- Round 2: per pass, how far the snap moved the new points (in target edges), how many new points still have a
  too-long edge, and how many have an edge **no shorter than the edge just cut**, with examples.
- Round 3: from round 7 on, full detail of cuts whose new point moved half a target edge or more: both end
  points, their surface directions (normals), the edge direction, and where the point landed.

One change from the work order: PMP already stops each cutting step after 10 passes, so a 12-pass stop would
never fire inside one step and would cut the healthy control short across rounds. The pass stop is 120 passes
in total (12 per round) instead; the 3-million-edge stop is as asked and is the one that fired.

Runs on shape 635748 (input `.../stage1_2026-11-10_probe_s1/whole/t635748_K0.obj.s1in.obj`, all with
`--iters 10 --feature 30 --feature-min-len 4.52600204`, 60 s cap, one at a time):

| Edge | Result |
|---|---|
| 0.744569 (healthy control) | finished, 3.7 s, 53,320 triangles (same as the engine's program) |
| 0.744569208 | hard stop at 3 million edges, 21.6 s, in round 8 pass 4 |
| 0.496379472 | hard stop at 3 million edges, 17.6 s, in round 3 pass 4 |

## The mechanism, with the evidence

Shape 635748 is a plate. Its flat underside is at height 43.5358 and its top at 45.0262, so the plate is
**1.4904 thick**. The split threshold is 4/3 of the target edge: 0.9928 at edge 0.744569208, 0.6618 at
edge 0.496379472. The plate is thicker than either, so an edge that crosses it can never pass the test.

1. **No NaN, no wild snaps, no size drift.** Every run ends with:
   `INSTR HARD STOP: edges 3000003 > 3M in it 8 pass 4; splits this pass 194860; bad projections 0; off-sizing 0; 21.36s`
   (and the same zeros at 0.496379472). The size setting stays put every pass:
   `vsizing min 0.744569 max 0.744569`.

2. **The edges that keep getting cut run through the plate.** Round 3, edge 0.744569208:
   `INSTR LATE #1 it 7 pass 0: edge len 1.5452 ends (2.72912 87.1456 45.0262) [n 0.010 0.091 0.996, off-surface 0] (2.77868 86.7409 43.5358) [n -0.002 -0.723 -0.691, off-surface 0]; endpoint normals dot -0.754; edge dir (0.032 -0.262 -0.965); mid (2.7539 86.9433 44.281) -> (2.7539 86.9433 43.5358) moved 0.745209; ref face 137 normal (-0.000 0.000 -1.000) ... new vertex longest edge 1.55982`
   One end is on the top face (height 45.0262, facing up), the other on the underside (height 43.5358, facing
   down): the two ends face opposite ways (`normals dot -0.754`) and the edge points almost straight down
   (`edge dir ... -0.965`). Its middle, at 44.281, is inside the plate, and the snap drops it 0.745209 (half the
   1.4904 thickness) onto the underside. The edge just cut was 1.5452 long; the longest edge at the new point
   is 1.55982, **longer than the edge that was cut**. Examples #2 to #4 are the same (1.56631 cut, 1.50975 left;
   1.60983 cut, 1.57669 left; 1.52305 cut, 1.52664 left), and they share end points, so they fan out from the
   same few vertices.

3. **Late in the run, every cut is of this kind, and the pile grows each pass.** Round 2 and 3 counts,
   edge 0.744569208, round 7 (columns: how far the snap moved the new point, in target edges):
   `INSTR it 7 pass 5 MOVED/target <0.01:0 <0.1:0 <0.5:0 >=0.5:13696; after split, new vertex still has a too-long edge: 13459; has an edge no shorter than the one split: 2216`
   `INSTR it 7 pass 9 MOVED/target <0.01:0 <0.1:0 <0.5:0 >=0.5:67759; after split, new vertex still has a too-long edge: 67128; has an edge no shorter than the one split: 15191`
   Cuts per pass in round 7: 5,771, 6,437, 7,737, 10,066, 13,696, 19,503, 28,774, 43,712, 67,759 (about 1.5 times
   per pass). Round 8: 75,509, 123,173, 191,912, 292,967. The longest edge stays near 1.79 the whole time
   (`longest 1.78935`), it never comes down.

4. **The round-by-round pile-up, and where the time goes.**
   `INSTR it 7 after split: 720660 edges (4.05s)` then `INSTR it 7 after collapse: 364740 live edges (19.47s)`:
   the cleanup step after one runaway cutting step took 15 s, and round 8 started from 364,740 edges instead of
   about 80,000. (The earlier process sample put the time in the cutting step's snap; in these runs the
   cleanup step was the slow one in the last round before the stop. Both are where a ballooning mesh would
   spend time.)

5. **The healthy control has the same weakness, it just stays small.** At edge 0.744569 the same kind of cut
   appears from round 1 on, and every cutting step also runs to PMP's 10-pass limit, but the pile grows only
   about 1.15 to 1.2 times per pass and the cleanup clears it:
   `INSTR it 9 pass 9 MOVED/target <0.01:0 <0.1:0 <0.5:0 >=0.5:8381; after split, new vertex still has a too-long edge: 7946; has an edge no shorter than the one split: 1048`
   So the difference between 0.744569 and 0.744569208 is not a different mechanism. The tiny change of edge
   length moves every vertex a little, and in the stuck run round 7 starts with more of these through-the-plate
   edges, enough to tip the growth from about 1.2 to about 1.5 per pass. That is why the outcome looks random
   against the edge length (0.6 finishes, 0.5 does not, 0.9 finishes).

6. **Smaller target edges make it worse.** At 0.496379472 the plate is 3.0 target edges thick; it runs away by
   round 3 (`INSTR it 3 pass 3 ... >=0.5:307910 ... has an edge no shorter than the one split: 65977`).

**Where the fault shows in the code:** in PMP's `Remeshing::split_long_edges()` (`external/pmp/src/pmp/algorithms/remeshing.cpp`),
where a cut edge's middle is snapped by `project_to_reference()` and nothing checks that the edge got shorter,
so an edge crossing the inside of the solid is cut again and again.

## The other fourteen shapes

Original program, untouched (`QUADRE_ENGINE/build/isotropic_remesh`), every run with `--iters 10 --feature 30
--feature-min-len <that shape's length>`, 30 s cap, one at a time. Full-precision edges and lengths were
recomputed from each shape's own rebuild input with the engine's formula; the method gives exactly 0.496379472,
0.744569208 and 4.52600204 for 635748, and agrees with every 6-digit value in the engine's logs.

**Every one of the 28 runs was still going at 30 s. Every second edge rounded to 6 digits also stuck.**
"Same?" is judged from the instrumented copy at the full second edge (30 s): **yes** means the late passes
are made of cuts whose new point moves half a target edge or more, a sizeable share leave an edge no
shorter than the one cut, and the cuts per pass grow, exactly as in 635748.

| Shape | Input tris | 1st edge: RSS at 30 s | 2nd edge: RSS at 30 s | 2nd, 6 digits | Instrumented (2nd edge) | Same as 635748? |
|---|---|---|---|---|---|---|
| 55922 | 732 | stuck, 267 MB | stuck, 266 MB | stuck, 261 MB | round 3: cuts 111,566 to 261,730 per pass, 99.8 % moved 0.5+ | **yes** |
| 331045 | 1,028 | stuck, 998 MB | stuck, 566 MB | stuck, 586 MB | 3M edges in round 0 pass 8 at 5.4 s; all snaps under 0.01 | no: first-round blow-up of needle triangles |
| 1536356 | 1,136 | stuck, 1096 MB | stuck, 128 MB | stuck, 129 MB | round 2: 42,742 to 177,464 per pass, all moved 0.5+ | **yes** |
| 77917 | 1,228 | stuck, 585 MB | stuck, 253 MB | stuck, 253 MB | round 2: 52,749 to 144,299; points dropped 1.26 to 1.31 onto a flat face | **yes** |
| 42501 | 1,260 | stuck, 401 MB | stuck, 635 MB | stuck, 639 MB | 3M edges in round 3 at 20.4 s; 991,905 snaps over 2 target edges, each a drop of 2.52 onto a flat face | **yes**, thicker part |
| 462522 | 1,836 | stuck, 152 MB | stuck, 656 MB | stuck, 650 MB | 3M edges in round 3 at 12.0 s; 77,693 to 206,150 per pass | **yes** |
| 375245 | 2,682 | stuck, 1485 MB | stuck, 112 MB | stuck, 47 MB | round 2: 33,421 to 149,029 per pass, all moved 0.5+ | **yes** |
| 501151 | 11,560 | stuck, 134 MB | stuck, 80 MB | stuck, 80 MB | round 2: 24,839 to 74,587 per pass, nearly all moved 0.5+ | **yes** |
| 129906 | 15,754 | stuck, 98 MB | stuck, 71 MB | stuck, 70 MB | round 2: 19,504 to 86,778 per pass, all moved 0.5+ | **yes** |
| 236142 | 26,614 | stuck, 44 MB | stuck, 44 MB | stuck, 44 MB | still in round 0 at 30 s; all snaps under 0.01; passes take 1 to 5 s | no: slow first round |
| 472130 | 39,646 | stuck, 66 MB | stuck, 67 MB | stuck, 67 MB | still in round 0 at 30 s; all snaps under 0.01; edges doubling per pass | no: slow first round |
| 76143 | 88,542 | stuck, 73 MB | stuck, 73 MB | stuck, 73 MB | still in round 0 at 30 s; all snaps under 0.01 | no: slow first round |
| 274379 | 191,204 | stuck, 72 MB | stuck, 71 MB | stuck, 59 MB | healthy cutting (done in 2 to 3 passes from round 1), but each round's flip-and-smooth step takes about 8.5 s | no: slow, not runaway |
| 940414 | 1,194,952 | stuck, 292 MB | stuck, 252 MB | stuck, 292 MB | skipped (input over 200,000 triangles) | unknown |

So: **8 of 14 stick the same way** (55922, 1536356, 77917, 42501, 462522, 375245, 501151, 129906), plus 635748
makes 9 of the 15. The other kinds:

- **331045, first-round blow-up.** Its input has very long needle triangles (longest edge 9.45 against a target of
  0.095, 100 times). In round 0 every snap is on the surface (under 0.01 target edges), but cutting a needle's
  long side leaves another long side, the longest edge only shrinks about 20 % per pass, and the edge count
  grows 2 to 2.7 times per pass: 3 million edges by pass 8, at 5.4 s. The healthy 635748 control does a milder
  version of this too (448,566 edges at the end of round 0 against about 80,000 at the end).
- **236142, 472130, 76143, still in the first round at 30 s.** All snaps are on the surface, but each pass is slow
  (236142: about 20,000 cuts per pass, 1 to 5 s per pass, longest edge 183.8 down to 26.6 over nine passes).
  Whether they would finish in the engine's 90 s, or blow up like 331045, is not known from 30 s.
- **274379, slow, not runaway.** Cutting settles normally (round 2 needs 2 passes), but each round's
  flip-and-smooth step takes about 8.5 s, so 10 rounds would need roughly 90 s or more.
- **940414** (1.19 million triangles) was not instrumented, as allowed; nothing is known beyond "stuck at 30 s".

## What is still unknown

- **How the through-the-plate edges first appear.** They are present from round 1 on, even in the healthy
  control, so they are made by one of the earlier steps (the cleanup that merges short edges, the edge flips,
  or the smoothing that slides points and re-snaps them, possibly across a thin rim onto the opposite face).
  The prints did not watch those steps, and three rounds were the limit.
- **Why 0.744569 tips one way and 0.744569208 the other**, beyond "slightly different starting counts of
  through-the-plate edges in round 7". Not traced point by point.
- **Exactly why the slow-first-round shapes are slow.** Each snap there costs about 0.1 to 0.4 ms, which points at the
  nearest-face search on references full of long thin triangles, but that was not measured directly.
- **Whether the five "no" shapes and 940414 would finish** with more time. Every run here was capped at 30 s.
- Thickness of the solid parts of the eight "yes" shapes was read only from a few examples (42501: drops of
  2.52; 77917: drops of 1.26 to 1.31), not measured.

## Where everything lives

All under `/Volumes/BAYUS25_26/QUADRE_CORPUS/_runs/stage1_2026-11-10_probe_s1/`:

- `instr/`: the copies, `build.sh` (the build), `runcap.sh` (runs a program and kills it at its cap),
  `isotropic_remesh_plain` (unchanged copy), `isotropic_remesh_instr` (round 3 prints), `remeshing.cpp.orig`,
  `remeshing.cpp.round1`, `remeshing.cpp.round2`, `fourteen_edges.txt` (full-precision edges and lengths for
  all 15 shapes), `obj/` (build objects).
- `instr/out/`: the 635748 runs. Key logs: `r3_stuck_0744569208.log`, `r3_stuck_0496379472.log`,
  `r3_control_0744569.log` (round 3); `r2_stuck_0744569208.log`, `r1_*.log`, `plain_*.log`. The control
  outputs (`r3_control_0744569.obj` and others) are the finished 53,320-triangle meshes.
- `fourteen/`: `summary_original.txt` (the 28 original-program runs), `summary_followup.txt` (6-digit reruns and
  instrumented runs), one log per run (`t<id>_first.log`, `t<id>_second.log`, `t<id>_second6.log`,
  `t<id>_second_instr.log`), `run_fourteen.sh`, `run_followup.sh`.

The exFAT drive also holds macOS `._` side files next to these; they are harmless.

At the end, `pgrep -f isotropic_remesh` printed nothing, and `git -C .../SOFTWARE/QUADRE_ENGINE status --short`
printed nothing.

## R0. Where the inside edges come from, and whether the nearest-point search is right (2026-11-10)

Measured 19:10 to 19:29 on the iMac, step R0 of `QUADRE_ENGINE_REBUILD_RUNAWAY_FIX_DESIGN_2026-11-10.md`. Measuring
only: nothing was fixed or guarded, and the engine's own folder was not touched (HEAD ecb3375).

### What was run

- **The test.** An edge with ends p0, p1, length L and midpoint m is an inside edge when the nearest point q of the
  original surface (PMP's own reference mesh and its own kd-tree search, the one `project_to_reference` uses) is
  more than 0.25 L from m. Crease (feature) edges and locked edges are skipped and counted separately.
- **The build.** `instr/r0/remeshing_r0.cpp` is PMP's untouched `remeshing.cpp` with read-only counting added;
  `instr/r0/build_r0.sh` links it with the earlier probe's unchanged PMP objects into `instr/r0/isotropic_remesh_r0`.
  The measuring only reads positions and asks the kd-tree; it changes nothing. Proof: every run that finishes gives
  a byte-identical OBJ to the untouched `isotropic_remesh_plain` (same md5): 635748 at 0.744569 (**53,320
  triangles**, as before), 635748 at 0.744569208 with no feature options, and all four plate runs. The 3-million-edge
  hard stop is kept; each run had a 60 s cap (`runcap.sh`), one at a time.
- **Where it counts.** Before round 0 (right after preprocessing); in each round (i) at the start, (ii) after
  `split_long_edges`, (iii) after `collapse_short_edges`, (iv) after `flip_edges`, (v) after `tangential_smoothing`;
  and after `remove_caps` (postprocessing only removes bookkeeping, so it was not measured separately).
- **Creation, step by step.** Split: the new vertex's edges that are inside right after the cut and the snap (also
  split out: how many came from cutting an edge that was not inside). Collapse: each edge of the surviving vertex
  that used to run to the removed vertex, tested before and after. Flip: the old edge before, the new edge after.
  Smoothing: every edge tested at the start of the step and at the end (smoothing moves every free point and does
  not change which points are joined), also split into its three parts: the snap at the start, the five sliding
  moves, the snap at the end. A vertex count was added for smoothing: points whose surface direction (normal) at the
  end of the step points the opposite way from the start.
- **Shapes.** 635748 (`whole/t635748_K0.obj.s1in.obj`, 308 reference triangles) at 0.744569208, 0.744569 and
  0.496379472 with `--iters 10 --feature 30 --feature-min-len 4.52600204`, and 0.744569208 with no feature options.
  A plain plate 40 x 40 x 1.5, twelve triangles (`instr/r0/plate_40x40x1.5.obj`, made by `make_plate.py`), at 0.5
  and 0.745, with `--iters 10 --feature 30 --feature-min-len 4.5` and without feature options.

| run | result |
|---|---|
| 635748, 0.744569208 | hard stop at 3 million edges, round 8 split pass 4, 46 s (the counting doubles the time; 21.6 s before) |
| 635748, 0.744569 | finished, 53,320 triangles, byte-identical to the plain program |
| 635748, 0.496379472 | hard stop at 3 million edges, round 3 split pass 4, 44 s |
| 635748, 0.744569208, no feature options | finished, 46,452 triangles (plain program: same file, 3.3 s) |
| plate 0.5 / 0.745, with features | finished, 47,802 / 24,246 triangles, 1.7 s / 0.8 s |
| plate 0.5 / 0.745, no features | finished, 46,474 / 23,724 triangles, 1.7 s / 0.7 s |

### Inside edges per round

Each cell: inside edges / all edges (longest inside edge). Skipped crease edges: 100 before round 0, 1,353 after
on 635748.

**635748 at 0.744569208 (runs away)**

| round | (i) start | (ii) after split | (iii) after collapse | (iv) after flip | (v) after smoothing |
|---|---|---|---|---|---|
| before 0 | 0 / 462 | | | | |
| 0 | 0 / 462 | 0 / 448,566 | 0 / 89,103 | 0 / 89,103 | **690** / 89,103 (2.73) |
| 1 | 690 / 89,103 | 3,712 / 189,765 (1.77) | 2,012 / 56,703 | 1,634 / 56,703 (2.41) | 1,079 / 56,703 (2.00) |
| 2 | 1,079 | 3,639 / 103,758 | 3,225 / 57,864 | 2,148 / 57,864 | 1,535 / 57,864 |
| 3 | 1,535 | 7,557 / 137,847 | 6,494 / 67,746 | 4,764 / 67,746 | 2,941 / 67,746 |
| 4 | 2,941 | 21,285 / 220,980 | 14,666 / 92,367 | 11,931 / 92,367 | 6,933 / 92,367 |
| 5 | 6,933 | 31,365 / 276,591 | 14,778 / 93,156 | 12,174 / 93,156 | 6,371 / 93,156 |
| 6 | 6,371 | 27,417 / 265,242 | 15,205 / 93,621 | 12,133 / 93,621 | 6,988 / 93,621 |
| 7 | 6,988 / 93,621 (2.31) | 118,629 / 720,660 (1.79) | 107,410 / 364,740 | 99,099 / 364,740 (2.66) | 74,884 / 364,740 (2.41) |
| 8 | 74,884 / 364,740 | hard stop during split | | | |

**635748 at 0.744569 (healthy)**

| round | (i) start | (ii) after split | (iii) after collapse | (iv) after flip | (v) after smoothing |
|---|---|---|---|---|---|
| before 0 | 0 / 462 | | | | |
| 0 | 0 / 462 | 0 / 448,566 | 0 / 89,103 | 0 / 89,103 | **690** / 89,103 (2.73) |
| 1 | 690 | 3,712 / 189,765 | 2,012 / 56,703 | 1,634 / 56,703 | 1,079 / 56,703 |
| 2 | 1,079 | 3,450 / 102,840 | 3,051 / 57,342 | 2,003 / 57,342 | 1,486 / 57,342 |
| 3 | 1,486 | 8,253 / 143,760 | 6,671 / 68,058 | 4,766 / 68,058 | 2,846 / 68,058 |
| 4 | 2,846 | 12,815 / 180,345 | 8,638 / 74,199 | 6,338 / 74,199 | 3,505 / 74,199 |
| 5 | 3,505 | 11,705 / 178,284 | 6,233 / 67,422 | 4,339 / 67,422 | 2,528 / 67,422 |
| 6 | 2,528 | 11,462 / 179,433 | 8,034 / 72,771 | 5,701 / 72,771 | 3,427 / 72,771 |
| 7 | 3,427 | 13,046 / 195,696 | 7,294 / 70,833 | 5,088 / 70,833 | 3,310 / 70,833 |
| 8 | 3,310 | 18,231 / 233,424 | 11,840 / 84,531 | 8,736 / 84,531 | 5,175 / 84,531 |
| 9 | 5,175 | 16,926 / 238,287 (1.97) | 10,170 / 79,980 | 7,389 / 79,980 | 4,079 / 79,980 (2.29) |
| after remove_caps | **4,114 / 79,980 (2.29)** | | | | |

The two runs are identical through round 1 and part ways from round 2 on (1,535 against 1,486 at the end of round 2;
6,933 against 3,505 at the end of round 4). The runaway run starts round 7 with 6,988 inside edges, the healthy run
with 3,427. The healthy result still carries 4,114 inside edges (longest 2.29) in the finished 53,320-triangle mesh.

**Plate 40 x 40 x 1.5 at 0.745, with features** (8 of the 12 box edges kept as creases; the four 1.5-long upright
edges are dropped as short chains)

| round | (i) start | (ii) after split | (iii) after collapse | (iv) after flip | (v) after smoothing |
|---|---|---|---|---|---|
| before 0 | 0 / 18 | | | | |
| 0 | 0 / 18 | 0 / 101,832 | 0 / 32,727 | 0 / 32,727 | **74** / 32,727 (2.78) |
| 1 | 74 | 616 / 52,353 | 617 / 28,206 | 375 / 28,206 | 268 / 28,206 |
| 3 | 469 | 1,572 / 58,683 | 1,571 / 30,741 | 914 / 30,741 | 593 / 30,741 |
| 5 | 701 | 2,268 / 73,995 | 2,269 / 33,072 | 1,268 / 33,072 | 803 / 33,072 |
| 7 | 985 | 2,682 / 86,823 | 2,683 / 34,737 | 1,584 / 34,737 | 927 / 34,737 |
| 9 | 1,012 | 3,334 / 97,341 | 3,334 / 36,369 | 1,969 / 36,369 | 1,363 / 36,369 |
| after remove_caps | **1,372 / 36,369 (2.07)** | | | | |

Plate at 0.5 with features: 0 until round 0's flip (7), **222** after round 0's smoothing, 1,454 at the end of round 9,
**1,466** left at the end (longest 1.94). Without feature options the plate at 0.5 and 0.745 ends with 1,631 and
1,445 inside edges. The plate never runs away (under 2 s every time), but it is not clean either: it finishes with
inside edges, and their number creeps up round by round. Every plate inside edge seen joins the top face to the
bottom face (midpoint at height 0.75, half the thickness, snapped 0.75 to a face).

### Which step creates them: the four creation counts

Totals over the whole run (per-round numbers are in `instr/r0/summary.txt`):

| run | split: new inside edges | of those, from cutting an edge that was NOT inside | collapse | flip (removed) | smoothing (removed) |
|---|---|---|---|---|---|
| 635748 0.744569208 (to the stop) | 1,956,443 | 1,757 | 216 | 33,211 (53,118) | 52,828 (95,290) |
| 635748 0.744569 | 380,381 | 1,061 | 157 | 11,698 (29,647) | 11,053 (28,922) |
| 635748 0.496379472 (to the stop) | 1,746,072 | 6,706 | 175 | 27,981 (51,010) | 45,154 (74,076) |
| 635748 0.744569208 no features | 307,824 | 1,257 | 1,912 | 8,121 (27,875) | 6,703 (14,500) |
| plate 0.5 features | 222,562 | 424 | 9 | 4,864 (20,475) | 2,471 (9,034) |
| plate 0.745 features | 128,956 | 78 | 6 | 3,511 (11,301) | 1,386 (5,098) |

Round 0, where the first ones appear (635748, both edges identical): split 0 (of 149,368 cuts), collapse 0 (of
119,821), flip 0 (of 10,868), **smoothing 690**. Inside the smoothing step: the snap at the start 0, the five sliding
moves 9,173 (counted while points are still off the surface), the snap at the end 180 more; net 690 from 0.
138 points ended the step with their surface direction reversed (on the opposite face). Same pattern at 0.496379472
(smoothing 1,100, nothing else) and on the plate (0.745: smoothing 74, flip 1 and cleared 1; 0.5: flip 7, then
smoothing 218). Without feature options collapse and flip also make a few in round 0 (635748: collapse 1,036,
flip 47, smoothing 980; plate 0.745: collapse 140, flip 57, smoothing 139).

From round 1 on, cutting multiplies them: in round 7 of the runaway run 209,013 cuts, 208,495 of them on edges that
were already inside, gave 320,136 new inside edges; only 127 came from cutting an edge that was not inside. Flips
and smoothing each make some every round but remove more than they make (runaway round 7: flips made 22,637 and
removed 30,948; smoothing made 40,084 and removed 64,299). Collapse makes almost none (0 to 87 per round with
features).

Examples (first cases printed, 635748):

- Smoothing, round 0, case 3: an edge with both ends on the top face (height 45.0262, length 1.117). After the
  step one end is on the underside (43.5358, normal now (0.161, -0.627, -0.762)), the other still on top; length
  1.533, midpoint 0.745209 above the underside (half the 1.4904 thickness), ratio 0.486. Cases 4 and 5 the same
  (ratios 0.475 and 0.428).
- Smoothing, a point that changed face, round 0: starts on the underside at (-13.93, 72.44, 43.5358), facing down;
  the five sliding moves carry it 3.03 sideways and up to height 45.7063, 0.68 off the surface; the snap at the end
  puts it on the top face (45.0262). Other examples move 1.1 to 2.4 and land on the opposite face of the rim. On the
  plate, a point in the middle of the top face, (30.78, 14.02, 1.5), is moved to height -0.31 by the sliding moves
  (through the plate) and snapped onto the bottom.
- Split, round 1, case 2: cutting the inside edge from case 3 above (1.533 long) gives halves and connecting edges
  that are again inside (lengths 1.50 to 2.25, ratios 0.33 to 0.50).
- Flip, round 1, case 1: an edge 0.83 long on the top face is flipped into an edge 1.495 long from the top face to
  the underside, ratio 0.498.

### Question 2: the nearest-point search against brute force

635748 at 0.744569208, the first 10 inside edges met by `split_long_edges` in round 7 (cases 1 to 4 are the same
edges as LATE #1 to #4 above):

| # | edge L | kd-tree face, distance | brute force face, distance | agree within 1e-4 |
|---|---|---|---|---|
| 1 | 1.5452 | 137, 0.745209 | 137, 0.745209 | yes (difference 0) |
| 2 | 1.56631 | 137, 0.745209 | 137, 0.745209 | yes |
| 3 | 1.60983 | 137, 0.745209 | 137, 0.745209 | yes |
| 4 | 1.52305 | 137, 0.745209 | 137, 0.745209 | yes |
| 5 | 1.04729 | 1, 0.420929 | 1, 0.420929 | yes |
| 6 | 1.05054 | 284, 0.462521 | 284, 0.462521 | yes |
| 7 | 1.14295 | 284, 0.462521 | 284, 0.462521 | yes |
| 8 | 1.14853 | 284, 0.468307 | 284, 0.468307 | yes |
| 9 | 1.00394 | 224, 0.410439 | 224, 0.410439 | yes |
| 10 | 1.14814 | 225, 0.439077 | 225, 0.439077 | yes |

The nearest points are the same to the printed digits in every case. Beyond the ten: the first 20,000 inside cuts
from round 7 on were all checked the same way; 0 disagree, largest difference 1.1e-8 (the healthy run: 20,000, 0,
1.3e-8; no features: 20,000, 0, 6.8e-9).

Plate at 0.5 with features, the first 10 inside edges cut in round 7: all ten run from the top face to the bottom
(length 1.508 to 1.624, midpoint at height 0.75); kd-tree and brute force both give face 1 (the bottom) at distance
0.75, difference 0, all agree. 20,000 checked, 0 disagree, largest difference 0 (same at 0.745). The plate's first 10
cuts of round 0 (any edge, not only inside ones) also agree exactly. Where the top and bottom faces are equally near
(midpoint exactly half-way), both searches pick the same face.

### The answers

**Question 1.** The first inside edges are made by the smoothing step in round 0: its sliding moves carry points
across the thin rim (or straight through the plate) and the snap at the end puts them on the opposite face; before
that step there are none (0 before round 0 and 0 after round 0's cut, merge and flip on 635748 with features).
After that, cutting is what multiplies them (nearly every new inside edge comes from cutting an edge that was already
inside), flips and smoothing keep making a few thousand per round while removing more, and merging (collapse) makes
almost none.

**Question 2.** The nearest-point search returns the truly nearest face: 10 of 10 printed cases agree with brute
force on 635748 and 10 of 10 on the plate, and 0 of 20,000 checked cuts per run disagree (largest difference about
1e-8). So there is no second fault in the search; the snap lands where it is told to.

### Still unknown

- Why the sliding moves carry a point so far (1 to 3 units, up to four target edges, and off the face it started on)
  in round 0. The count shows that it happens and where the point lands, not which neighbours or which surface
  direction pushed it. Round 0 starts from long thin triangles (the cut of a 12- or 308-triangle input), which is
  the likely setting, but this was not traced.
- The "surface direction reversed" vertex count after round 0 is not a clean measure: from round 1 on the starting
  directions come from a mesh that already holds inside edges, so the count there (about 1,000 to 50,000) is not read
  as "points that changed face".
- Why the plate keeps a steady few hundred to 1,500 inside edges without running away while 635748 runs away. The
  plate's inside edges survive the merge step almost untouched (for example 2,682 after the cut, 2,683 after the
  merge in round 7), while on 635748 the merge removes up to half. Not traced.
- What the finished healthy 635748 mesh (4,114 inside edges) and the finished plates (1,372 to 1,631) look like
  where those edges are. Not looked at.
- The 0.25 threshold also flags an honest edge that cuts across a 90 degree corner (its midpoint is 0.35 L off the
  surface). Crease edges are skipped, but the plate's four short upright edges are not creases, so a small part of
  the plate counts may be corner edges rather than through-the-plate edges. Not separated.

### Where the outputs live

All under `/Volumes/BAYUS25_26/QUADRE_CORPUS/_runs/stage1_2026-11-10_probe_s1/instr/r0/` (the earlier probe's
files in `instr/` are unchanged):

- `remeshing_r0.cpp` (the counting copy), `remeshing_orig_copy.cpp` (PMP's original, used for a build check),
  `build_r0.sh`, `isotropic_remesh_r0`, `isotropic_remesh_origcheck`, `obj/`.
- `make_plate.py`, `plate_40x40x1.5.obj`.
- `run_r0.sh` (the eight runs), `summarize.py` (log to table), `summary.txt` (every round of every run).
- `out/`: one log per run (`t_0744569208.log`, `t_0744569.log`, `t_0496379472.log`, `t_0744569208_nofeat.log`,
  `plate_05_feat.log`, `plate_0745_feat.log`, `plate_05_nofeat.log`, `plate_0745_nofeat.log`, and
  `plate_05_feat_q2inside.log`, `plate_0745_feat_q2inside.log` for the plate's question 2 cases), the finished
  meshes, and `out/plaincheck/` (the plain program's outputs used for the byte-identical check). In the logs:
  `R0 CENSUS` lines are the per-step counts, `R0 CREATED` the creation counts, `R0 CASE` the printed examples,
  `R0 Q2` the search check.

At the end, `pgrep -f isotropic_remesh` printed nothing, and `git -C .../SOFTWARE/QUADRE_ENGINE status --short`
printed nothing (HEAD ecb3375).
