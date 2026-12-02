# Experiment: fold lines found on the sculpt and handed to the engine (2026-10-04, not shipped)

Design and results: `../../QUADRE_CREASE_LINES_DESIGN_2026-10-04.md`.

- `crease_test.py`: the finder (design Steps A to D, first cut). Lives inside a scratch copy of `quadre/`.
- `on_line.py`: how much of each marked line ended up with result edges lying on it.

**To run it:** copy `quadre/` to a scratch folder, drop `crease_test.py` in, and in the copy's `operator.py`
add, just before the comment "Mark sharp edges from angle threshold, seams, material boundaries":

```
            if os.environ.get('QCREASE') and simplified:
                from . import crease_test
                crease_test.mark(bm, mesh, matrix, max(props.quad_count // ((2 if sym_x else 1) * (2 if sym_y else 1)), 1), tuple(evaluated_obj.matrix_world.translation), sym_x, sym_y)
```

Then `QCREASE=1 QCREASE_TH=20 QCREASE_RATIO=2 QCREASE_OUT=<lines.npz> ./tl.sh 400 $B -b --factory-startup
--python run_quadre.py -- <scratch folder> <input.blend> <outdir> <tag> 5000:` and
`python3 exp_crease/on_line.py <lines.npz> <result.obj>`. Without `QCREASE` the copy is 0.4.7 exactly.
The bucket input comes from `prep_more.py` on `../BUG_REPORTS/ORGANIC TEST2.blend`.

- `find_lines.py`: test 2. The finder alone on a saved reference surface, kept lines drawn in red, three views:
  `QCREASE_RATIO=2 $B -b --factory-startup --python exp_crease/find_lines.py -- work/input/<code>_ref_world.obj <out_prefix> 5000 20,60 700`

**Second route (tried 2026-10-04, worse, kept for the record):** `QCREASE_AFTER=1` skips marking the copy and
instead calls `crease_test.inject` after the engine's first step. Second hook, in the copy's `operator.py` just
before the comment "One folder per layout":

```
            if os.environ.get('QCREASE_AFTER'):
                from . import crease_test
                crease_test.inject(self.qw.remeshed_path, self.qw.sharp_path)
```
