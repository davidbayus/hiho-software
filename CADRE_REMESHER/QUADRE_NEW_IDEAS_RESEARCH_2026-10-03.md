# QUADRE — ideas not yet on our list for reaching Exoside quality (research, 2026-10-03 22:19, laptop)

**Status:** research only. No code, nothing tested. Written after the blind three-way picks (Exoside 7,
experiment 2, 0.4.7 1). Read against `QUADRE_EXOSIDE_PARITY_PLAN_2026-10-02.md` and
`ab_harness/exp_reshape/README.md`; this doc lists only what those two do not already cover.

Everything below marked "their claim" comes from a project's own page and has not been run here.

## 1. Automatic loop cuts after the engine (new, ours to build, no engine work)

What David pointed at on the Chibi's neck is a stack of thin rings. On a finished quad mesh a ring is
one strip of quads, and cutting that strip lengthwise (what Ctrl+R does by hand) adds a ring without
adding a single pole. So instead of stretching the surface before the engine (the reshape experiment),
work on the result after it:

- for each strip of quads, measure how much the surface turns across it;
- cut the strips that turn too much (once, twice, three times), remove strips that cross nothing
  but flat surface to pay for them;
- snap to the sculpt and run the finishing pass as now.

Why it is worth a test: it is anisotropic by construction (thin across the crease, unchanged along
it), it cannot crowd the centre line the way the stretch did, it leaves the eyes alone unless a strip
through them asks for a cut, and it is pure Blender mesh editing in Python.

Known weakness: a strip does not stop where the crease stops. A neck ring is a closed ring (ideal). A
strip through the chin dimple may wander over the whole head and add quads all along its way. So cut
only strips where most of the length needs it; the first measurement is how many strips on our eleven
shapes are of the good kind.

Literature: "Adaptive Quad Mesh Simplification" (Bozzo, Panozzo, Puppo, Pietroni, Rocca 2010) and
"Practical Quad Mesh Simplification" (Tarini et al. 2010) do the removing half of this with the same
strip operations; QuadWild's last author is one of them.

## 2. Measure Exoside's sizing rule instead of guessing it (new, half a session, no risk)

The reshape experiment's numbers (`TURN` 0.3 to 0.6, `SMAX` 2 to 6, `GROW` 0.8) were tuned by eye. The
harness already runs Exoside headless on eleven shapes. Read its results as data:

- quad edge length against how fast the surface turns, across and along separately;
- how fast size is allowed to change from one quad to the next (the ramp);
- where it does not shrink at all (flat faces, the bracket).

That gives the actual curve to aim at, and a ramp limit, which is the missing guard against the
"buildup" David named. This is measuring output meshes only, not looking inside the program.

## 3. Rectangular Surface Parameterization (Corman and Crane, SIGGRAPH 2025)

A research method built for exactly the quads David described: oblong on purpose, thin across a
crease and long along it, with crease alignment and pole placement solved in the same step. It is a
concrete, off-the-shelf form of the plan's Phase 4 ("every quad follows the map by construction").

Also useful to know: our reshape experiment (stretch the surface, lay even quads, carry them back) is
an older published trick (Panozzo et al. 2014, "Frame Fields"). This method is its successor and was
written to avoid the folds and crowding that trick produces.

Parts that exist, all free:

| Part | Where | Licence | Note |
|---|---|---|---|
| The method, official | github.com/etcorman/RectangularSurfaceParameterization | AGPL-3.0 | Matlab / Octave; C++ version announced, not seen |
| The method, Python | github.com/GCoiffier/rectangular_surface_parametrization | MIT | unofficial; needs `cyipopt` (a heavy optimiser to ship) |
| Whole-number step | github.com/mfagerlund/pyquantization | AGPL-3.0 | Python bindings to the authors' C++ |
| Quad extraction | libQEx | GPL | C++ |

Cost and risk: three unfamiliar pieces to join, one hard-to-ship dependency, and the authors state no
guarantee against folded output. So: a side spike outside the add-on on the Chibi and film head, to see
a picture, before any thought of shipping. Not a first move.

Related, no code: Autodesk's April 2026 paper "Target Face Number for Quantized Global
Parameterization" spends the extra quads where they help most. It confirms that Exoside overshooting
the typed count (5,000 typed, 5,956 delivered) is the normal way to do this.

## 4. Three free neighbours that appeared or changed since the Phase 0 benchmark

All cheap to run through the existing blind-sheet harness. All tiny projects; claims are theirs.

- **AutoRemesher "fine-details" fork** (github.com/mikenedry/autoremesher-fine-details, MIT):
  directional sizing aimed at "ears, noses, lips" and thin parts. Phase 0 measured plain AutoRemesher
  1.2 and found it behind Quadre; this fork targets our exact gap.
- **AutoRemesher's own `--anisotropy` option** (added in 1.1): the harness never turned it on
  (no mention in `ab_harness/`). Phase 0 may have measured it with its best feature off.
- **QuadForge** (github.com/nerdrx/quadforge, GPL-3.0, Blender 5.2+): its own numpy solver with
  adaptive size up to 12 to 1, a size map that "ramps rather than steps", guide curves drawn on the
  surface, rings around openings. One star, unproven. Worth reading for how it limits the ramp even
  if its meshes lose.
- **DirectionalReMesher** (github.com/akashskypatel/DirectionalReMesher, MPL-2.0): a pip-installable
  quad mesher that accepts a flow map from outside and is verified on Python 3.13 (the Python inside
  Blender 5.2). No sizing control stated. A possible second engine that takes Quadre's own map.

## 5. Looked at and not recommended

- **Learned flow maps (CrossGen, NeurCross):** already ruled out in the August landscape doc (PyTorch
  and a GPU; trained models). Nothing changed.
- **QuadGPT, QuadLink** (quad meshes written directly by a trained model): papers only, no code.
- **How Exoside works inside:** nothing public beyond its manual. Its author also wrote ZRemesher.

## 6. Already on our list, still untested, still the cheapest

Crease lines handed to the engine as features (the bucket crop, the bracket zigzag). Nothing found
tonight replaces it.

## 7. Order (David's call, 2026-10-03 22:3x: "agreed but i want to test 3 ... lets try it!")

1. Idea 2 (measure Exoside's rule). Feeds everything else.
2. Idea 3 as a side spike outside the add-on, Chibi and film head, whole-shape pictures.
3. Idea 1 (loop cuts) as a harness prototype, judged on whole-shape blind sheets, eyes checked first.
4. Idea 4 alongside: add the fork, the `--anisotropy` run and QuadForge as extra columns.

**What the spike needs (checked on the laptop tonight):** no Octave, Matlab, cmake or Homebrew is
installed, so the Python port is the route (MIT, plus `cyipopt`, `mouette`, `numba` from pip, into a
scratch virtual environment, never into Blender's Python). The whole-number step (`pyquantization`)
and the extraction step (libQEx) are C++ and need `cmake`, which pip can supply. 62 GB free. All of
it is downloads from GitHub and PyPI: David OKed these for the next session (2026-10-03 night).

## Sources

- https://github.com/etcorman/RectangularSurfaceParameterization
- https://github.com/GCoiffier/rectangular_surface_parametrization
- https://github.com/mfagerlund/pyquantization
- https://dl.acm.org/doi/10.1145/3731176
- https://github.com/AngryLoki/libQEx
- https://www.researchgate.net/publication/403764812_Target_face_number_for_quantized_global_parameterization
- http://vcg.isti.cnr.it/publication/2010/BPPPR10/
- https://github.com/mikenedry/autoremesher-fine-details
- https://github.com/huxingyi/autoremesher/releases/tag/1.1.0
- https://github.com/nerdrx/quadforge
- https://github.com/akashskypatel/DirectionalReMesher
- https://github.com/QiujieDong/CrossGen/
- https://arxiv.org/abs/2509.21420
- https://arxiv.org/abs/2605.16813
- https://www.exoside.com/quadremesherdata/QuadRemesher_1.3_UserDoc.pdf

## 8. Idea 2 done: Exoside's sizing rule, measured (2026-10-04 morning, laptop)

Tools: `ab_harness/size_rule.sh` (reads the saved results), `size_rule.py`, `size_rule_table.py`.
Ten shapes, 75,788 Exoside quads, Adaptive Size at its default 50. Output meshes only.
Unit: one "even-quad edge" = the edge of a quad if 5,000 even quads covered the sculpt.

**The rule.** A quad's length in one direction depends on how much the surface bends along that
direction, and on almost nothing else. The bend the other way does not matter (the table's columns
are flat). Each direction is sized on its own, which is why creases get thin rings.

| Bend along the length (degrees per even-quad edge) | Exoside median length | Quadre 0.4.7 |
|---|---|---|
| 0 to 5 | 0.93 | 1.00 |
| 5 to 10 | 0.96 | 0.95 |
| 10 to 20 | 0.83 | 0.89 |
| 20 to 40 | 0.62 | 0.80 |
| 40 to 80 | 0.42 | 0.68 |
| 80 and up | 0.27 | 0.62 |

Fits `length = min(1, sqrt(10 / bend))` to within 0.03 on every row. A square-root rule is the
"constant gap" rule: each quad edge is allowed to stray the same small distance from the surface
(about 2% of an even-quad edge), wherever it is.

**The ramp.** Next quad along the same strip, longer over shorter: median 1.05, nine in ten under
1.27, 99 in 100 under 1.80. Quadre 0.4.7 is the same (1.24 / 1.80). So the target for any new sizing
code: neighbours within about 1.3 of each other.

**Where it does not shrink.** Flat areas stay at 1.0 to 1.1 on seven shapes. It never makes flat
quads bigger to pay for small ones; it adds quads (5,000 typed, 4,657 to 12,301 delivered). On the
three shapes where it delivered 9,000 or more (bracket, students A and C) even the flat quads are
0.65 to 0.75.

**Worst case per edge.** Degrees turned across one quad edge, 99th percentile: Exoside 50, Quadre 77.

**Limits of this reading.** The bend probe is half an even-quad edge wide, so a knife crease and a
tight round read alike at the top row. One Adaptive Size setting only (50). The saved Chibi runs at
0 and 100 in `work/suite/` would show how the slider moves the "10".

**What it means for the ideas above.** Idea 1 (loop cuts) applies this rule directly: a strip is cut
when the bend across it, times its width, goes over the limit. The stretch experiment sized both
directions together on rounded forms (version 4), which this says is wrong: only the bending
direction should shrink.

## 9. Idea 3 started: Rectangular Surface Parameterization side test (2026-10-04, laptop)

David: "research method test, go ahead" (after loop cuts failed, see `QUADRE_LOOP_CUTS_DESIGN_2026-10-04.md`).

**Where it lives:** `~/quadre_rsp_spike/` (home folder, outside iCloud and outside the repo): `venv/`
(Python 3.13 from miniforge; mouette 1.2.7, osqp, numba, numpy, scipy, pillow from PyPI), `rsp/` (the
MIT Python port, cloned from GitHub; one local edit so it starts without `cyipopt`), `dec.py` (cuts a
reference surface down to 12,000 triangles with Blender), `iso_render.py` (draws the method's grid
lines on the shape as a texture, so a picture exists before any quads do), `in/`, `pics/`.

**What ran:** the first step (the parametrization) on the Chibi at 12,000 triangles, about 35 s, with
the port's built-in optimiser (`-optim LM`). Picture: `AB_2026-10-04/RSP_first_run_chibi.png`.

**What the picture shows:** a clean even grid, but the lines do not ring the eyes, the neck gets no
thin rings, and there are 119 to 138 poles (Exoside 79, Quadre 0.4.7 64). So with these settings it
is no better than what we have.

**Why, and the block:** the built-in optimiser only supports the two plainest settings (`none`,
`conformal`). The settings that make the method what it is (`align`: lines follow the form; `area`
and `iso`: control of size) need `cyipopt`. PyPI has no ready-made `cyipopt` for this Mac (checked:
"no matching distribution"), and building it by hand needs a Fortran compiler. conda-forge carries
it ready-made, and miniforge is already on the laptop, but David's download OK covered GitHub and
PyPI only. **Waiting on his word for conda-forge** (one separate environment inside the scratch
folder; nothing else touched).

**Still ahead even with it:** the port's flow map comes from its own library, not Quadre's (ours can
be handed in, some bridging code); the sizing rule from section 8 would have to be written as the
method's objective; then the whole-number step (`pyquantization`) and quad drawing (libQEx), both C++.

### Section 9, continued (same day, after David's "yes ok to install from conda-forge")

**Installed:** a separate conda environment `~/quadre_rsp_spike/cenv/` (Python 3.12, cyipopt 1.7.0,
numba, numpy, scipy, osqp, pillow from conda-forge; mouette from PyPI). The first `venv/` is now unused.

**Local edits to the cloned port** (`~/quadre_rsp_spike/rsp/`, not in our repo): `cyipopt` import made
optional; the step limit (`-n`) now reaches the optimiser (it was ignored and ran on without end);
a new setting `-d rule` (`src/rule.py`): the section 8 rule written as targets for the method's own
per-point size and stretch values, bend read from the 12,000-triangle mesh itself; knobs `RULE_K`,
`RULE_QUADS`, `RULE_LMIN`, `RULE_SMOOTH`, `RULE_ROT`; `main.py` saves the solution (`var.npy`).

**Runs on the Chibi (12,000 triangles, grid lines drawn as a texture, no quads made):**

| Setting | Steps | Time | What the lines do |
|---|---|---|---|
| `align` (the port's own) | 120 | about 3 min | strong stretch, but torn and folded; not usable as is |
| `iso` (the port's own) | 120 | about 3 min | even squares, no better than 0.4.7 |
| `rule`, turn weight 1 | 250 | about 4 min | even grid, diagonal across the face |
| `rule`, turn weight 0.1 | 450 | about 6 min | grid squared up to the face; size only partly follows the rule |

Last run, measured: size target reached about halfway (asked up to 1.8 times denser, got 1.6; match
0.45 on a 0 to 1 scale), stretch target less (asked 0.46, got 0.19). No run finished on its own; all
stopped at the step limit. 138 poles in every run (Exoside 79, 0.4.7 64). Picture:
`AB_2026-10-04/RSP_rule_chibi.png` (labelled, evidence only).

**What this says so far.**
- The method does not choose where loops go. That comes from the direction map handed to it, and the
  port's own map is worse than Quadre's (more poles, eyes not ringed). The method only decides how
  close together the lines sit on that map.
- The sizing rule does go in as a target and the lines do respond, but weakly at this mesh size: the
  neck crease is narrower than one 12,000-mesh triangle, so thin rings cannot form there. A finer
  mesh means 4 times the points and much longer runs in this Python port.
- Not yet tried: Quadre's own direction map handed in; a 50,000-triangle run; running to rest; the
  whole-number step and quad drawing (`pyquantization`, libQEx, both C++, not downloaded).

### Section 9, final push and verdict (2026-10-04, after David's "one more push on the research method")

**Added:** `~/quadre_rsp_spike/qfield.py` (Quadre's own direction map, `quadre/flow.py`'s first map,
computed for any triangle mesh inside Blender and saved one direction per triangle); the port takes
it through `RSP_FIELD=<file>`; `guarded.sh <GB> <log> <command>` runs one job and stops it if its
memory passes the limit, and prints the peak.

**The crash.** Two long runs were started side by side in the background (12,000 triangles, 1,500
steps; 30,000 triangles, 600 steps). The laptop ran out of application memory and David had to force
a restart. Both runs were lost, nothing else. Rerun afterwards one at a time under the guard: peak
603 MB and 1,000 MB. So neither run alone, nor the two added together, accounts for a 16 GB laptop
running out; the cause was not found. **Rule from now on: heavy runs one at a time, always through
`guarded.sh`, memory measured on a short run first.**

**Results (Chibi, Quadre's map, sizing rule as target, grid lines only):**

| Run | Peak memory | What the lines do |
|---|---|---|
| 12,000 triangles, 400 steps | | face and eye sockets squared up cleanly; one arm and one leg garbled; size nearly even |
| 12,000 triangles, 1,500 asked | 603 MB | the same: the garbling is not a matter of settling; no thin rings at neck or eye rims |
| 30,000 triangles, 600 steps | 1,000 MB | broken: one set of lines all but vanishes, wide bands and tears over the whole shape |

140 poles on the small mesh and 185 on the finer one, with Quadre's own map (the engine turns the same
kind of map into 64). Picture: `AB_2026-10-04/RSP_final_chibi.png`.

**Verdict (the stop rule agreed before the push: thin rings at the neck and eyes, or the test ends):
no thin rings. The side test ends here.** What it would still take, for the record: a direction map
cleaned of its stray pole pairs before it goes in; an optimiser that actually settles on a fine mesh
(this Python port did not in 600 steps); then the two C++ pieces for real quads. That is building a
new engine, not a side test.

**What carries forward:** the measured sizing rule (section 8); the lesson from both of today's tests
that the loops must ring the features before they can be packed closer; `iso_render.py` (lines on a
shape as a texture) and `guarded.sh`. Next on the list: crease lines handed to the current engine.
