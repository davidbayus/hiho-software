# The Quadre engine, Phase A1 notes (usable end to end, wrapped, measured), 2026-11-06, iMac (Fable)

Phase A1 of `QUADRE_ENGINE2_DESIGN_2026-11-06.md` (section 5), as re-planned in the A0 notes (section 7) after Gate A:
S1 = an isotropic working mesh inside the engine, snap to the sculpt, a first count correction, the engine driven from
a scratch copy of Quadre's operator through `child.py`, then the six-case suite, the eleven shapes and the Goblin Armor
on the ruler and in pictures, and a blind sheet for David. House rules kept: one change at a time, the suite before and
after each, nothing inside metriko or PMP, nothing installed in David's Blender (0.4.11 stays), results and pictures
outside git under `ab_harness/work/engine_a1/`, every step committed in `SOFTWARE/QUADRE_ENGINE/` (its own repository;
never the broken iMac `SOFTWARE/.git`).

Repository state at the end: see section 8. Timing: session 13:46 to the time in section 8.

---

## 1. The engine-level suite (the ruler before and after every engine change)

`bench/suite_a1.sh`: the engine on four closed reference surfaces the ruler already knows (the 150K Chibi, the 150K
bucket, the 150K Goblin Armor, the 2.6K bracket), curvature-aligned field, 5,000 quads asked, under `tl.sh`'s 300 s
limit, then `summ.sh` against each shape's own reference. Columns as in the harness README (`flow°` loops off the form,
`ang°` corner error, `fidV‰` vertices off the sculpt, `fidS‰` sculpt detail lost).

**Before (the A0 base as committed, on the raw references):**

| shape | result | time |
|---|---|---:|
| Chibi 150K | FAIL: "t-mesh collapse left 2 zero-width tquads" | 21 s |
| bucket 150K | 4,675 quads, closed | 28 s |
| Goblin Armor 150K | CRASH (no output; the A0 bus error) | |
| bracket 2.6K | FAIL: "no intersection" (quads smaller than the triangles) | 1 s |

So the raw base finishes one of the four. Every step below keeps all four whole.

## 2. Step A: S1, the isotropic working mesh inside the CLI (commit 004273b)

Design, half a page: the base needs well-shaped triangles (A0 finding), so before it runs, the input is remeshed by
PMP's uniform isotropic remeshing (split long edges, collapse short ones, flip for valence, tangential smoothing, project
back onto the input; 10 passes) to a triangle budget of **12 triangles per asked quad, at least 50K, at most 400K**
(the task asked for 8 to 16; 12 is the middle; 5,000 asked gives 60K). PMP's own Eigen (5.0.1) and libigl's (3.4)
cannot share one program, so S1 stays the sibling program `isotropic_remesh`, started by the engine with
`posix_spawn` and polled under a **time cap** (`--s1-cap`, default 90 s): on a timeout the pass is killed and tried once
more with 1.5x the edge; a second timeout fails with "the surface rebuild did not finish in 90 s, even with bigger
triangles; a paper-thin or folded part of this shape may be the cause". `--no-s1` hands the input to the base as it is;
`--work FILE` keeps the working mesh (the operator needs it for the guide map). The engine also refuses open or doubled
edges before any work ("this shape is not closed (N open edges ...); the Quadre engine handles closed shapes only for
now"), because the base takes closed meshes only (boundaries are Phase D).

Verified: the working mesh of every run has **0.00 % of corners under 10 degrees** (the engine prints it; the task's bar
was under 0.5 %; `bench/tri_quality.py` on the bracket's working mesh: 70,034 triangles, 0.0 % under 10, median smallest
corner 51 degrees, edge ratio p95 1.44). PMP overshoots the budget by about 20 % (60K asked, 70K to 73K made).

| shape | S1 (tris in, corners < 10 deg in) | working mesh | base | result | time (S1 + base) |
|---|---|---|---|---|---:|
| Chibi | 150K, 1.71 % | 73,198 tris, 0.00 % | 9.4 s | 4,194 quads, closed | 11.1 s |
| bucket | 150K, 0.22 % | 72,332 tris, 0.00 % | 11.8 s | 4,391 quads, closed | 13.3 s |
| Goblin Armor | 150K, 2.40 % | 70,308 tris, 0.00 % | 20.8 s | 4,530 quads, closed, genus 3 kept | 23.0 s |
| bracket | 2.6K, 31.6 % | 70,034 tris, 0.00 % | 8.7 s | 4,575 quads, closed, genus 2 kept | 25.5 s (S1 16.8 s: 2.6K to 70K is all splits) |

Ruler after step A (reference = each shape's 150K surface):

| result | faces | poles | flow° | ang° | angBad% | fidV‰ | fidS‰ | fidMax‰ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Chibi | 4,194 | 52 | 10.3 | 2.5 | 0.00 | 0.03 | 0.81 | 17.0 |
| bucket | 4,391 | 32 | 18.8 | 3.6 | 0.00 | 0.03 | 0.41 | 4.6 |
| Goblin Armor | 4,530 | 145 | 11.3 | 5.1 | 0.20 | 0.12 | 2.81 | 28.8 |
| bracket | 4,575 | 40 | 9.7 | 1.9 | 0.00 | 0.05 | 4.78 | 16.7 |

(The bracket's detail lost is high because its reference is the bevelled 2.6K part itself and a 70K isotropic mesh
at 3.3 cm edges rounds every bevel; the eye says the same, section 6.)

## 3. Step B: snap to the original input (commit b44df95)

After the base, every result vertex moves to the closest point of the **original** input (libigl's
`point_mesh_squared_distance`, an AABB tree), with the two guards of Quadre's finishing pass: a hit further than half
a quad edge is left alone (some other part of the shape), and a hit whose surface faces the other way is left alone
(the far side of a thin wall; the facing sign is a majority vote because the base's winding is not known in advance).
`--no-snap` leaves the quads on the working mesh. Cost: under 0.25 s.

What it did: vertices off the sculpt (`fidV‰`) 0.03 to 0.12 -> **0.00** on all four; detail lost 0.81 -> 0.77 (Chibi),
0.41 -> 0.39, 2.81 -> 2.78, 4.78 -> 4.59. Small, because PMP already projects the working mesh onto the input (mean
move 0.1 to 0.7 % of a quad edge); the big detail gap is sizing (Phase C), not snapping. On the armor 18 of 4,526
vertices faced away and were kept where they were (the thin-wall guard working); nothing was too far.

## 4. Step C: count correction, S9's first version (commit 0e70748)

When the first pass lands more than 10 % under the ask, the quad edge is scaled by sqrt(got / asked) and the base runs
once more on the same working mesh; the pass closer to the ask is kept; both counts are reported (`count_first_quads`
in the JSON, "first pass N quads, corrected to M" in the operator's message). `--no-count-fix` for one pass.

| shape | first pass | second pass | kept | base time |
|---|---:|---:|---:|---:|
| Chibi | 4,194 (84 %) | 5,069 | 5,069 (+1.4 %) | 21.6 s |
| bucket | 4,391 (88 %) | 5,088 | 5,088 (+1.8 %) | 25.5 s |
| Goblin Armor | 4,530 (91 %) | not needed | 4,530 | 20.5 s |
| bracket | 4,575 (92 %) | not needed | 4,575 | 8.4 s |

Ruler after step C (the Chibi and bucket rows changed; the others are step B's):

| result | faces | poles | flow° | ang° | angBad% | fidV‰ | fidS‰ | fidMax‰ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Chibi | 5,069 | 52 | 10.6 | 2.5 | 0.01 | 0.00 | 0.66 | 14.7 |
| bucket | 5,088 | 32 | 18.6 | 3.7 | 0.00 | 0.00 | 0.33 | 4.6 |
| Goblin Armor | 4,530 | 145 | 11.4 | 5.1 | 0.19 | 0.00 | 2.78 | 28.8 |
| bracket | 4,575 | 40 | 9.7 | 2.0 | 0.00 | 0.00 | 4.59 | 16.7 |

More quads = less detail lost (0.77 -> 0.66 on the Chibi), the same poles and corners.

## 5. Step C2 (not in the plan, found by the child-process test): a crash in the base becomes a message

The child-process test's "normal run" (a plain torus, 1,500 asked) killed the engine with signal 11 **inside metriko's
curvature-aligned field**, with or without S1; the smoothest field gives a whole genus-1 result (1,570 quads). The base
is not ours to patch, so the engine now runs **each base pass as a child process of itself** (`quadre_engine
--base-pass <work.obj> <out.obj> <scale> <calign> <refine>`, under `--base-cap`, default 150 s): a crash is "the engine
crashed (signal 11) while building the quad layout", a timeout is "the quad layout did not finish in 150 s", and when
the curvature-aligned field crashes or throws the pass is tried once more with the smoothest field and the result says
"field smoothest (fallback)". The torus now comes back whole in 26 s.

Lesson, do not re-derive: `fork()` for this deadlocked at once on macOS (the child showed 0.02 s of CPU and sat there,
twice 150 s) because `posix_spawn` had already been used in the process; re-exec of the engine itself is the way, and it
ports to Windows.

Suite after C2: identical numbers to step C (the success path is unchanged); the fallback never triggered on the four.

---

## 6. Step D: the scratch operator (nothing shipped, nothing installed)

`SOFTWARE/QUADRE_ENGINE/blender/` holds the three files that differ from 0.4.11 plus `make_scratch_op.sh`, which copies
the shipped `CADRE_REMESHER/quadre/` (untouched, still 0.4.11) to `ab_harness/work/engine_op/quadre/`, lays the three
over it and puts `quadre_engine` + `isotropic_remesh` in its `lib/`.

- `child.py`: one change, the runner program is picked by step name (`RUNNERS`), so the `'engine'` step starts
  `quadre_engine_runner.py` and the QuadWild steps still start `engine_runner.py`.
- `quadre_engine_runner.py`: started by `child.py` exactly like `engine_runner.py` (Blender's bundled Python, `-I`,
  deadline + ready file + `.error` file); it starts the engine binary with the panel's Quad Count, `--calign`,
  `--json`, `--work`, kills it at the deadline or when Blender is gone, and writes the engine's own plain-English line
  (from the JSON) as the failure.
- `operator.py`: `_prep` as 0.4.11 minus the voxel path, the symmetry cut and the sharp marks (an input over 400K
  triangles is collapse-decimated to 400K, never voxelled; with X or Y ticked the student is told "Symmetry is not in the
  Quadre engine yet, the whole shape was remeshed"); the job runs one `'engine'` step through `child.run_steps` (time
  limit 300 s, Esc, crash safety), then draws Quadre's guide map (`flow.write_flow_fields`, the "own" map only) on the
  engine's working mesh; `_finish` as 0.4.11: import, shade smooth, tiny holes, the finishing pass `relax.finish_quads`
  turned toward the guide and snapped to the original with `closest_point_on_mesh`, no crease lines yet, result named
  `X_clean`, original hidden, "Done! Clean shape has N faces (you asked for M) [working mesh ..., first pass ...,
  engine N s]". No QuadWild fallback: a failure is reported so the bench sees it.
- Materials: 0.4.11 does NOT carry material ids onto the result (checked: `operator.py` only reads material borders to
  mark edges), so neither does the scratch copy; "materials by nearest face" in the task brief is the design's S8
  wish, not shipped behaviour. Noted for Phase D.
- Symmetry: not yet (the engine sees the whole shape; the X rows below are therefore not mirror-symmetric).

Smoke test (`bench/run_op.py`, the bucket's dense blend, 299K triangles, 5,000 asked): "Done! Clean shape has 5,012
faces (you asked for 5,000) [working mesh 68,756 triangles in 1.9 s; first pass 4,423 quads, corrected to 5,012;
engine 21.0 s]", 28.8 s wall through Blender.

Child-process test (`bench/test_child_a1.py`, the shipped `test_child.py` adapted: no in-Blender fallback exists for
the new engine, and the open flat grid is refused up front, so the hang is a runner that never returns). It found two
real gaps before passing 5 of 5: the torus crash (section 5), and **orphans after Esc**: `child.py` killed the runner
alone and the engine binary plus its surface rebuild ran on unseen (QuadWild ran inside the runner, so 0.4.11 never had
this). Fixed twice over: the runner starts in a process group of its own and `stop()` kills the group (POSIX), and the
engine itself leaves (killing its own child) when the program that started it is gone. A third "failure" was the test's
own counter matching the harness shell whose command line quoted the pattern; the counter now matches engine
executables only. Final run, alone on the machine:

```
TEST PASS normal run (torus, 1,500 asked): FINISHED, 1,362 faces in 12.6 s, children left 0
TEST PASS runner missing: "the Quadre engine program could not be started", 0.1 s
TEST PASS engine crash (runner dies): "the engine stopped unexpectedly on this shape", 0.1 s, Blender still here
TEST PASS Esc during the engine: CANCELLED in 1.5 s, children left 0
TEST PASS hang stopped by the time limit: "got stuck" message in 8.1 s (limit 8 s), children left 0
```

Determinism: the engine run twice on the bucket reference gives byte-identical OBJ files.

## 6b. Step C3: shapes of more than one piece are refused up front (commit 9709bfc)

Student A's sculpt is 63 separate pieces; the base's Poisson solve is singular on it and threw "initial Poisson solve
(SparseLU) failed" after 13 s (student C, 2 pieces: "Orientation should be ccw order" after 110 s). The engine now
counts pieces with the closedness check and refuses at once: "this shape is 63 separate pieces; the Quadre engine
handles one connected piece for now (join the pieces, or clean them up one at a time)". Suite unchanged (all four are one
piece). Pieces are Phase D work, like boundaries.


---

## 7. Step E: the bench through the scratch operator

Inputs: the suite's dense blends rebuilt into scratch (`prep_input.py` + `prep_more.py` + the armor pulled from
`COSTUME_&_ASSETS_DEMO (11).blend`: Chibi 2.9M triangles, bucket 299K, Suzanne 63K, armor 2.7M); the eleven bench shapes
from their **150K reference surfaces** in `ab_harness/work/input/` (the dense blends are not on this Mac; AutoRemesher
and QuadriFlow were benchmarked the same way in October). So for the B-rows the engine's input is the ruler's own
reference: `fidV‰` reads 0.00 by construction and `fidS‰` (detail lost) is the honest fidelity column; the suite rows
and the armor row went through the full path (dense input, collapse to 400K, S1, snap, finishing pass to the dense
original). `bench/bench_a1.sh`, three Blender processes side by side, 341 s for the 18 runs; results, engine logs and
intermediate files in `ab_harness/work/engine_a1/op/`.

**What finished and what did not (every run through the operator, 5,000 asked unless noted):**

| run | result | faces (asked) | wall time | engine time |
|---|---|---:|---:|---:|
| Chibi 5,000 X (dense) | whole | 5,188 (+3.8 %) | 61.5 s | 29.6 s (two passes) |
| Chibi 1,500 X (dense) | whole | 1,384 (-7.7 %) | 71.3 s | 28.9 s |
| Chibi 5,000 no symmetry (dense) | whole, identical to the X run (symmetry not in yet) | 5,188 | 63.6 s | |
| bucket (dense) | whole | 5,012 (+0.2 %) | 29.5 s | 21.7 s |
| Suzanne 5,000 and 2,000 X | REFUSED: "not closed (336 open edges)" | | 0.5 s | |
| Goblin Armor (dense) | whole, genus 3 kept; **curvature-aligned field threw ("the merged line ends on different sides"), smoothest field used** | 4,945 (-1.1 %) | 105.1 s | 74.1 s (three passes) |
| B01 Chibi ref | whole | 5,069 | 35.3 s | |
| B02 bucket ref | whole | 5,088 | 39.5 s | |
| B03 Suzanne ref | REFUSED: not closed (336) | | 0.6 s | |
| B04 film head ref | REFUSED: not closed (691 open edges) | | 0.9 s | |
| B05 hand ref | REFUSED: not closed (220) | | 0.9 s | |
| B06 first sculpt ref | whole | 4,912 | 43.7 s | 36.3 s |
| B07 alien tree ref | whole | 4,855 | 34.4 s | |
| B08 bracket ref | whole, genus 2 kept | 4,575 (-8.5 %) | 33.2 s | |
| B09 student A ref | REFUSED (after C3): "63 separate pieces" (before C3: Poisson solve failed, 13 s) | | 1.0 s | |
| B10 student B ref (hard surface) | whole | 5,040 | 22.1 s | |
| B11 student C ref | REFUSED (after C3): "2 separate pieces" (before C3: "Orientation should be ccw order", 110 s) | | 0.8 s | |

So: 11 whole results of 18 runs; every result is closed with no non-manifold edges and every count is within 10 % of
the ask; the 7 that did not finish each end in one plain-English sentence (5 open shapes, 2 multi-piece shapes), none
hangs, none crashes Blender. The time budget (<= 60 s on the armor) is missed: 74 s inside the engine because the
curvature-aligned field failed first (its pass is wasted) and the count correction added a third pass; the Chibi at the
dense path is 30 s in the engine and 60 s wall (the collapse of 2.9M triangles and the OBJ round trip are the rest).

**The ruler, suite (reference = the 150K surfaces; the engine ignores symmetry, so its X rows are not mirror-symmetric):**

| case | result | faces | poles | flow° | ang° | angBad% | fidV‰ | fidS‰ | fidMax‰ |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Chibi 5,000 X | **Quadre engine A1** | 5,188 | 52 | 8.2 | 2.4 | 0.01 | 0.00 | 0.69 | 15.3 |
| | Exoside 1.4 | 5,910 | 75 | 6.8 | 7.0 | 0.38 | 0.01 | 0.27 | 3.8 |
| | Quadre 0.4.7 | 5,074 | 64 | 9.4 | 5.2 | 0.08 | 0.01 | 0.57 | 14.0 |
| Chibi 1,500 X | **Quadre engine A1** | 1,384 | 52 | 9.5 | 3.9 | 0.04 | 0.00 | 1.92 | 20.0 |
| | Exoside 1.4 | 2,278 | 64 | 7.2 | 7.0 | 0.18 | 0.01 | 0.66 | 7.5 |
| | Quadre 0.4.7 | 1,464 | 48 | 10.3 | 5.8 | 0.10 | 0.01 | 1.54 | 18.9 |
| Chibi 5,000 no sym | **Quadre engine A1** | 5,188 | 52 | 8.2 | 2.4 | 0.01 | 0.00 | 0.69 | 15.3 |
| | Exoside 1.4 | 6,052 | 74 | 6.7 | 6.3 | 0.28 | 0.01 | 0.26 | 3.3 |
| | Quadre 0.4.7 | 5,082 | 54 | 8.7 | 5.6 | 0.01 | 0.00 | 0.50 | 16.8 |
| bucket 5,000 | **Quadre engine A1** | 5,012 | 32 | 14.6 | 4.3 | 0.01 | 0.01 | 0.32 | 3.0 |
| | Exoside 1.4 | 4,676 | 66 | 11.7 | 9.5 | 0.12 | 0.01 | 0.30 | 2.1 |
| | Quadre 0.4.7 | 4,909 | 91 | 10.3 | 6.8 | 0.10 | 0.01 | 0.32 | 3.8 |
| Suzanne 5,000 / 2,000 X | Quadre engine A1 | refused (open) | | | | | | | |
| | Exoside 1.4 | 6,124 / 2,874 | 104 / 92 | 8.7 / 9.3 | 7.7 / 8.7 | 0.22 / 0.75 | 0.04 | 0.33 / 0.63 | 3.4 / 5.0 |
| | Quadre 0.4.7 | 5,239 / 2,038 | 105 / 56 | 11.5 / 12.7 | 6.3 / 7.9 | 0.08 / 0.61 | 0.01 | 0.52 / 1.37 | 4.9 / 18.7 |

Suite means over the four cases the engine finished: **engine 47 poles / loops 10.1 / corners 3.2 / bent 0.02 % /
detail lost 0.90**; Exoside 70 / 8.1 / 7.5 / 0.24 / 0.37; Quadre 0.4.7 64 / 9.7 / 5.9 / 0.07 / 0.73. The finishing pass
earns its keep: the same Chibi result is loops 10.6 straight out of the engine (section 4) and 8.2 after `relax.py`
turned it toward the guide map.

**The Goblin Armor (dense blend through the operator; Exoside and 0.4.11 rows from the thin-shell day):**

| result | faces | poles | flow° | ang° | angBad% | warp° | fidV‰ | fidS‰ | fidMax‰ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Quadre engine A1** (smoothest field, fallback) | 4,945 | 97 | 13.3 | 6.2 | 0.31 | 8.0 | 0.02 | 2.89 | 31.5 |
| Exoside 1.4 (adaptive) | 16,838 | 209 | 7.6 | 6.3 | 0.40 | 3.9 | 0.07 | 0.54 | 8.5 |
| Quadre 0.4.11, X | 7,970 | 424 | 13.9 | 11.3 | 2.29 | 10.9 | 0.11 | 2.30 | 29.3 |

(The A0 base with the curvature-aligned field on the isotropic 82K copy scored 11.0 / 4.6 here; the operator run lost
that field to the exception above and got the smoothest one, 13.3. Making the curvature-aligned field hold on this
shape is worth two degrees on its own.)

**The eleven shapes (engine input = the 150K reference; Exoside, 0.4.7 and AutoRemesher rows from October):**

| shape | result | faces | poles | flow° | ang° | angBad% | fidS‰ | fidMax‰ |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| B01 Chibi | **engine A1** | 5,069 | 52 | 8.6 | 2.6 | 0.01 | 0.69 | 14.3 |
| | Exoside / 0.4.7 / AutoRemesher | 5,956 / 5,074 / 2,563 | 79 / 64 / 61 | 7.0 / 9.4 / 10.7 | 7.2 / 5.2 / 5.1 | 0.40 / 0.08 / 0.31 | 0.27 / 0.57 / 0.93 | 3.7 / 14.0 / 18.3 |
| B02 bucket | **engine A1** | 5,088 | 32 | 14.4 | 4.6 | 0.01 | 0.33 | 5.1 |
| | Exoside / 0.4.7 / AutoRemesher | 4,657 / 4,909 / 3,767 | 68 / 91 / 50 | 12.2 / 10.2 / 12.7 | 9.6 / 6.8 / 8.2 | 0.14 / 0.10 / 0.98 | 0.31 / 0.33 / 0.46 | 2.4 / 3.9 / 3.5 |
| B03 Suzanne | engine A1 | refused (open, 336 edges) | | | | | | |
| B04 film head | engine A1 | refused (open, 691 edges) | | | | | | |
| B05 hand | engine A1 | refused (open, 220 edges) | | | | | | |
| B06 first sculpt | **engine A1** | 4,912 | 131 | 13.6 | 5.8 | 0.06 | 0.71 | 14.8 |
| | Exoside / 0.4.7 / AutoRemesher | 7,175 / 5,442 / 4,305 | 330 / 265 / 75 | 12.9 / 14.4 / 17.6 | 9.1 / 7.6 / 6.8 | 0.56 / 0.24 / 0.20 | 0.38 / 0.62 / 0.87 | 9.4 / 23.2 / 12.4 |
| B07 alien tree | **engine A1** | 4,855 | 136 | 12.7 | 5.8 | 0.04 | 0.71 | 20.1 |
| | Exoside / 0.4.7 / AutoRemesher | 6,807 / 5,392 / 4,925 | 240 / 172 / 94 | 11.7 / 14.1 / 15.6 | 8.4 / 8.4 / 7.0 | 0.36 / 0.52 / 0.13 | 0.40 / 0.71 / 0.73 | 6.9 / 22.5 / 10.9 |
| B08 bracket | **engine A1** | 4,575 | 40 | 8.1 | 3.3 | 0.00 | 3.38 | 15.4 |
| | Exoside / 0.4.7 / AutoRemesher | 10,298 / 5,200 / 4,573 | 42 / 48 / 140 | 12.9 / 9.1 / 13.1 | 6.7 / 5.1 / 11.0 | 0.24 / 0.21 / 4.65 | 0.90 / 0.18 / 2.93 | 6.6 / 2.8 / 11.5 |
| B09 student A | engine A1 | refused (63 pieces) | | | | | | |
| B10 student B (hard surface) | **engine A1** | 5,040 | 8 | 2.1 | 0.2 | 0.00 | 0.62 | 3.7 |
| | Exoside / 0.4.7 / AutoRemesher | failed / 4,928 / 4,234 | - / 8 / 8 | - / 2.6 / 2.2 | - / 1.5 / 3.1 | - / 0.00 / 0.00 | - / 0.63 / 0.32 | - / 5.6 / 2.4 |
| B11 student C | engine A1 | refused (2 pieces) | | | | | | |

Means over the five shapes with all three rows (B01, B02, B06, B07, B08):

| tool | poles | loops off form | corner error | bent corners % | detail lost ‰ | worst spot ‰ | quads |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Quadre engine A1** | 78 | 11.5 | 4.4 | 0.02 | 1.16 (0.61 without the bracket) | 13.9 | 4,900 |
| Exoside 1.4 | 152 | 11.3 | 8.2 | 0.34 | 0.45 (0.34) | 5.8 | 6,979 |
| Quadre 0.4.7 | 128 | 11.4 | 6.6 | 0.23 | 0.48 (0.56) | 13.3 | 5,203 |
| AutoRemesher 1.2 | 84 | 13.9 | 7.6 | 1.25 | 1.18 | 11.3 | 4,027 |

Reading it against the design's bar (section 0): **corners, bent corners and poles are already past Exoside** (half the
corner error, a tenth of the bent corners, half the poles, on every shape); **loops off the form are level with Exoside
and 0.4.7 on the mean** (better on the Chibi and the bracket, worse on the bucket and the armor, where the form has
little direction and the smoothest field wins out); **detail lost is the gap**: 0.61 against 0.34 on the sculpts and
3.38 on the bevelled bracket, because the quads are one size and nothing shrinks at a rim or a bevel (S3 sizing) and
nothing rings a feature (S4). The worst-spot column says the same (13.9 against 5.8). Nothing in A1 was meant to move
these; they are Phases B and C.

## 8. The eye (one mesh per image, 1,400 px, `work/engine_a1/op/renders_a1/`, described before judged)

- **Bucket, front** (`bucket_engine_front.png` against `bucket_exoside_front.png`): the engine lays one continuous
  lattice over the whole body, tilted about 30 degrees on the big dome, quads square and all one size; the central nub
  is crossed straight through with a single 3-pole near its tip and no ring at its base; the valleys between lobes are
  crossed at an angle, not followed; each lobe tip gets one 3-pole; about a dozen poles in all, no clusters. Exoside: a
  tight ring of small quads on the nub with four poles around its base, loops along the valleys, loops wrapping each lobe
  and converging on its tip, quads clearly smaller at the nub and tips than on the dome. Verdict: the engine's grid is
  the more uniform with far fewer poles; Exoside rings the nub, follows the valleys and sizes down at the tips.
- **Chibi, head** (`chibi_engine_head.png` against `chibi_exoside_head.png`): the engine's grid is vertical and
  horizontal over the whole head at one size, slightly narrower columns where the head wraps round; the eye sockets are
  not ringed (the vertical lines run straight into each recess, bend at the rim and cross its floor), each socket has a
  3-5 pair at its lower corners and a 5-pole at the top inner corner, two 3-poles on the crown, a 5-pole on each side at
  the neck. Exoside: each socket ringed by three or four loops with a 5-pole at each of its four corners, quads smaller
  on the face than on the crown, a pole cluster at the chin centre (a 6-pole with 3-poles around it), the neck ringed.
  Body (`chibi_engine_front.png`): rings wrap arms and legs, a 5-pole at each armpit and at the crotch, 3-pole clusters at
  the fingertips, nothing ringed at the neck.
- **Goblin Armor, front** (`goblin_engine_front.png` against `goblin_exoside_front.png`, the smoothest-field result):
  one coarse grid of a single quad size over plate, dish floor and shoulder discs; the loops bend down into the dish and
  run across its floor with no ring at the lip, a 3-5 pair at the top of the rim and a short pole run at its bottom; the
  plate's rim and the disc rims are crossed, one pole per disc; each narrow wall between plate and side frame is one
  column of stretched quads with a line of 5-poles along it; the hem is a clean band. Exoside: the dish ringed by three
  or four loops with four poles inside, two or three loops parallel to the plate rim with one pole per corner, each disc
  ringed, the walls rows of thin quads, quads shrinking at every rim.
- **Bracket, three-quarter** (`bracket_engine_threeq.png` against `bracket_exoside_threeq.png`): the engine lays a
  rectilinear grid on each flat face aligned with the box edges, one 3-pole per box corner, a clean cylinder grid on the
  boss, the holes crossed by the grid with a ring of 5-poles at each rim and no concentric loops, and the bevelled edges
  visibly rounded off (the 3.3 cm isotropic working mesh rounds the 4 cm bevels: that is the 3.4 per mille detail lost).
  Exoside: crisp hard edges, the boss ringed at its base, the holes ringed by concentric loops, quads a little smaller
  around them.

Verdict from the pictures, which agrees with the ruler and with A0: the engine's quads are the most even and the fewest
poles on the bench; what is missing everywhere is rings at features and smaller quads at rims and bevels (S3, S4, S5).

## 9. The blind sheets for David (his eye decides; nothing above is a judgement in his place)

`CADRE_REMESHER/AB_2026-11-06/ENGINE_A1_BLIND/BLIND_A1_<shape>.png`: Chibi, bucket, Goblin Armor, B06 first sculpt, B07
alien tree, B08 bracket. Three slots A, B, C per sheet (the Quadre engine A1, Exoside 1.4, the shipped Quadre: 0.4.7 on
the bench shapes, 0.4.11 on the armor), order drawn per shape, pole dots hidden, three views stacked (three-quarter,
front, back). **The key is `BLIND_A1_KEY.json` in the same folder: do not open it before he ranks.** No sheet for B10
(Exoside has no result on that shape) nor for the refused shapes.


### 9b. David's picks (14:45, in chat, his words) and the key

Key (opened after he ranked): Chibi A 0.4.7 / B engine / C Exoside; bucket A 0.4.7 / B engine / C Exoside; Goblin Armor
A Exoside / B 0.4.11 / C engine; first sculpt A Exoside / B 0.4.7 / C engine; alien tree A 0.4.7 / B engine / C Exoside;
bracket A Exoside / B engine / C 0.4.7.

| shape | his words | his pick | = | engine A1 was |
|---|---|---|---|---|
| Chibi | "it's much harder than before... based on what I see along the neck, especially, I think C is the best one, although C is the one that's asymmetric, which is kind of weird" | C | **Exoside** | B (the asymmetric one: the engine ignores symmetry; Exoside and 0.4.7 ran with X) |
| bucket | "the nice thing to see is they're much closer than what they used to be, but if I pick, my pick would be again C" | C | **Exoside** | B |
| Goblin Armor | "they all look horrible. I don't know what to say about that... every single one" | none | | C |
| first sculpt | "really hard to tell. They're almost identical, which is good... I honestly cannot tell the difference" | tie | | C (tied with Exoside and 0.4.7) |
| alien tree | "A or B. A and B look identical. C, you can see there's a difference on how they end, little rounded bits that look like they might run to poles" | A or B | **engine A1 and 0.4.7, tied, over Exoside** | B |
| bracket | "C looks the best in certain aspects of it, but in terms of the overall border sharpness, I'm going to say B, with A in second place and C in last. Border and silhouette retention is really important... in the C column you can clearly see... bevels along the edges, which just is like a no-go. A and B both look good... I can't tell the difference between A and B" | B, A, C | **engine A1 first, Exoside second, 0.4.7 last** | B |

Tally against Exoside on the six sheets: engine ahead 2 (alien tree, tied with 0.4.7; bracket), Exoside ahead 2 (Chibi,
bucket), level 1 (first sculpt), no pick 1 (armor, "all horrible"). On 2026-10-03 the same eye picked Exoside 9 of 10
against Quadre 0.4.7; his own read today: "much closer than what they used to be", "much harder than before".

Two things to raise with him, not corrections: (1) on the Chibi he took C for the asymmetric one; the engine (B) is the
only result without symmetry, so the sheet he picked is Exoside's symmetric one; (2) on the bracket he ranked the engine
first for border sharpness and called C's visible bevels a no-go, while the close-up (section 8) and the ruler (detail
lost 3.38 against 0.18) say the engine ROUNDS the bevels and 0.4.7 keeps them; at the sheet's 800 px per slot the 4 cm
bevel on a 3.2 m part is a line either way. His standing words, "border and silhouette retention is really important",
are the brief for S1/S4 either way.

## 10. Against the task's "done looks like"

- `build/quadre_engine` takes any closed, one-piece sculpt copy from the bench and returns a whole quad mesh snapped to
  the sculpt, within 10 % of the asked count: yes, on every such shape (Chibi, bucket, armor, bracket, first sculpt,
  alien tree, student B, the torus), 11 to 74 s. Open shapes (Suzanne, film head, hand) and multi-piece shapes (students
  A and C) end in one plain-English sentence at once; nothing hangs or crashes Blender.
- The scratch operator runs it inside Blender headless on all six suite cases and the eleven shapes: yes (the runs
  above), through `child.py` with the time limit, Esc and crash safety proven by the five-case test.
- Notes with the ruler tables and the blind sheet path: this file. Everything committed in `SOFTWARE/QUADRE_ENGINE`
  (section 11). Nothing installed in David's Blender; 0.4.11 and the shipped `quadre/` untouched; metriko and PMP
  unmodified; results and pictures under `ab_harness/work/engine_a1/` (outside git) and the blind sheets in
  `AB_2026-11-06/ENGINE_A1_BLIND/`.
- Not done, as noted: symmetry (the X rows are whole-shape runs), materials (0.4.11 does not carry them either),
  features and sizing (Phases B and C), the QuadWild fallback (Phase D), the 60 s armor budget (74 s with the field
  fallback), a universal binary and Windows.

## 11. Repository state and time

`SOFTWARE/QUADRE_ENGINE/` (own git, no remote; the laptop pushes): 004273b step A, b44df95 step B, 0e70748 step C,
604f5f7 step C2 (crash safety + field fallback), bb4b114 step D (blender/ + bench scripts + test + README), e095110
(bench fixes), 9709bfc step C3 (one piece). `git status` clean. The shipped `CADRE_REMESHER/quadre/` is byte-for-byte
0.4.11; the scratch copy is `ab_harness/work/engine_op/quadre/` (rebuild it any time with
`blender/make_scratch_op.sh`). This notes file lives in `CADRE_REMESHER/` and is for the laptop to commit with the rest
of the day's docs (the iMac's `SOFTWARE/.git` is broken). Session 13:46 to about 14:35 on the iMac.

## 12. What A1 says about the next steps (for David's decision, not taken)

1. **Phase B (features) and C (sizing) are the whole visible gap**, exactly as A0 said; A1 changed nothing there and
   was not meant to. The pictures and the detail-lost column are the proof.
2. **The curvature-aligned field is fragile**: a crash on a torus, an exception on the dense armor copy; the smoothest
   field never failed. The fallback keeps every run whole, but Phase B's alignment work sits on top of this field, so its
   failure modes inside metriko (`FieldType::CurvatureAligned`) should be understood first; the field is ours to replace
   (S5 is where our own alignment goes anyway).
3. **The count correction costs a whole base pass** (10 to 25 s); a cheaper way is to calibrate the first pass's scale
   from the quantization's known rounding-down (the first pass lands 84 to 92 % every time, so a 0.93 factor up front
   would land most runs inside 10 % in one pass). One line, worth a suite run.
4. **Open shapes and pieces are Phase D** (boundaries and the symmetry plane as isolines inside the map); until then
   the three open bench shapes and the two multi-piece ones stay refused, in plain English.
5. The bracket's rounded bevels say S1 must keep hard edges (PMP's feature-preserving mode made skinny triangles in A0
   and failed; the design's answer is S4 curves embedded after S1, not during it).
