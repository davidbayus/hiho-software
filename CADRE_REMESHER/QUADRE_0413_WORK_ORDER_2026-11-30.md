# WORK ORDER: Quadre 0.4.13, "Fit for Subdivision" (2026-11-30, iMac)

Written by Fable 5.2 (David's main session) for Opus 5.5 to execute. Design: `QUADRE_FIT_FOR_SUBDIVISION_DESIGN_
2026-11-30.md` (read its "The design" and "Gates" parts first). ONE change to the add-on, then tests, then the zip.

## Rules

- Work only in `SOFTWARE/CADRE_REMESHER/quadre/` (five files named below) and write only where this order says.
- Use the code below EXACTLY. Do not improve, rename, reorder or reformat anything else in those files.
- **No git** (the iMac's `SOFTWARE/.git` is broken). **Nothing is installed in David's Blenders.** Nothing is posted.
- Never delete a file. Never run Python or Blender from inside `CADRE_REMESHER/quadre/` or any folder that holds
  an `operator.py` (it shadows Python's own): every script here does its own `cd`.
- David's own Blender 5.2 may be open (a process `/Applications/Blender.app/Contents/MacOS/Blender` with no `-b`):
  leave it alone; never `killall` Blender.
- Run scripts with `/bin/bash <script>` (zsh does not split `$VAR` into words).
- **Stop and report instead of improvising** when: a "must hold" below does not hold; a script errors in a way this
  order does not name; a file to edit does not contain the text to replace. Report what you saw, word for word.
- Scratch folder (already holds the unzipped 0.4.12 and 0.4.7 and the suite inputs):
  `S=/private/tmp/claude-501/-Users-davidbayus-Desktop-DR-BAYUS/7a4d30e1-4844-4e88-9885-8f006ccc0963/scratchpad/q13`
- `C=/Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE/CADRE_REMESHER`, `A=$C/ab_harness/work/fitaddon_2026-11-30`,
  `BL=/Applications/Blender.app/Contents/MacOS/Blender` (5.2 LTS), `BL53="/Applications/Blender 5.3.app/Contents/MacOS/Blender"`.

## Step 0: before anything

1. `diff -rq $S/q0412/quadre $C/quadre | grep -v __pycache__` must print nothing (the tree is 0.4.12).
2. Save the five files as they are, for the laptop's commit kit:
   `mkdir -p $C/ab_harness/commits_2026-11-30/before && cp $C/quadre/{relax.py,operator.py,props.py,ui.py,__init__.py,blender_manifest.toml} $C/ab_harness/commits_2026-11-30/before/`

## Step 1: `quadre/relax.py`

**1a.** After the `MIN_LINE_LENGTH = 4.0` line and its comment block (before `def load_flow`), add:

```python
# --- Fit for Subdivision (0.4.13) ---
# After the rounds of the pass the points sit on the original, and a
# Subdivision Surface or Multires then pulls the surface off it: bumps go
# soft, pits fill in. With the box ticked the points are moved so that the
# SUBDIVIDED surface lies on the original instead.
# See QUADRE_FIT_FOR_SUBDIVISION_DESIGN_2026-11-30.md
FIT_ROUNDS = 5

# No quad may end up facing more than this many degrees away from where it
# faced before the step. A thin ear drawn with too few quads crumples
# without it (measured 2026-11-30)
FIT_MAX_TURN = 30.0

# A move that would fold a quad or turn it too far is halved, this many
# times at most; after that the points of that quad stay put for the round
FIT_HALVINGS = 4

# Quads around a point of a kept line facing this many degrees apart or more
# make it a hard edge there. The step leaves hard edges and the quads
# touching them alone: under subdivision it would only chase the rounding of
# the edge, which is held with a crease or a bevel, not by moving points
FIT_HARD_ANGLE = 30.0
```

**1b.** After the whole `_vertex_normals` function (before `def finish_quads`), add:

```python
def _quad_normals(X, Q):
    n = np.cross(X[Q[:, 2]] - X[Q[:, 0]], X[Q[:, 3]] - X[Q[:, 1]])
    return n / np.maximum(np.linalg.norm(n, axis=1), 1e-20)[:, None]


def _point_normals(X, Q):
    """Each point's normal from the quads around it, weighted by their size.
    The same whichever corner a quad starts at, so a mirror image gives the
    mirrored normal exactly."""
    n = np.cross(X[Q[:, 2]] - X[Q[:, 0]], X[Q[:, 3]] - X[Q[:, 1]])
    out = np.zeros_like(X)
    for k in range(4):
        np.add.at(out, Q[:, k], n)
    return out / np.maximum(np.linalg.norm(out, axis=1), 1e-20)[:, None]


def _folded(X, Q):
    """Which quads have a corner that turns the wrong way."""
    P = X[Q]
    n = _quad_normals(X, Q)
    bad = np.zeros(len(Q), dtype=bool)
    for k in range(4):
        corner = np.cross(P[:, (k + 1) % 4] - P[:, k], P[:, (k + 3) % 4] - P[:, k])
        bad |= (corner * n).sum(1) <= 0
    return bad


def _whole_shape(n_verts, Q, sym_x, sym_y, on_x, on_y):
    """The half shape's quads together with their mirror images.

    Returns (the quads of the whole shape, for every point of the whole
    shape the point of the half it is a copy of, and the sign of each of
    its coordinates). Points on a mirror plane are shared, not copied.
    """
    source = np.arange(n_verts)
    sign = np.ones((n_verts, 3))
    for axis, use, on_plane in ((0, sym_x, on_x), (1, sym_y, on_y)):
        if not use:
            continue
        n = len(source)
        off = np.nonzero(~on_plane[source])[0]
        twin = np.arange(n)
        twin[off] = n + np.arange(len(off))
        flipped = sign[off].copy()
        flipped[:, axis] *= -1.0
        source = np.concatenate([source, source[off]])
        sign = np.concatenate([sign, flipped])
        # A mirror image winds the other way round: reversed, it faces out again
        Q = np.concatenate([Q, twin[Q][:, ::-1]])
    return Q, source, sign


def _limit_rule(n_points, Q):
    """What the Catmull-Clark limit position of every point is built from:
    each edge once (as two lists of points), each quad corner with the corner
    opposite it, and the number of edges at every point."""
    corner = Q.ravel()
    nxt = np.roll(Q, -1, axis=1).ravel()
    far = np.roll(Q, -2, axis=1).ravel()
    edges = np.unique(np.minimum(corner, nxt) * n_points + np.maximum(corner, nxt))
    e0, e1 = edges // n_points, edges % n_points
    valence = np.bincount(np.concatenate([e0, e1]), minlength=n_points).astype(float)
    return e0, e1, corner, far, valence


def _limit(X, rule):
    """Where Subdivision Surface finally puts every point: for a point with
    n edges, (n*n*p + 4*sum(edge neighbours) + sum(far corners)) / (n*(n+5))."""
    e0, e1, corner, far, valence = rule
    edge_sum = np.zeros_like(X)
    np.add.at(edge_sum, e0, X[e1])
    np.add.at(edge_sum, e1, X[e0])
    far_sum = np.zeros_like(X)
    np.add.at(far_sum, corner, X[far])
    n = np.maximum(valence, 1.0)[:, None]
    return (n * n * X + 4.0 * edge_sum + far_sum) / (n * (n + 5.0))


def _fit_movable(X, Q, polys, free, line_points, border, on_x, on_y):
    """Which points the fit may move: the ones the pass itself moves freely,
    minus the points of any face that is not a quad (the limit rule is for
    quads), minus the surroundings of hard edges: every point sharing a quad
    with a point of a kept line where the quads face FIT_HARD_ANGLE apart or
    more. Open borders are not hard edges; their points are simply not free."""
    n_verts = len(X)
    allowed = np.zeros(n_verts, dtype=bool)
    allowed[free] = True
    for p in polys:
        if len(p) != 4:
            allowed[list(p)] = False

    open_border = np.zeros(n_verts, dtype=bool)
    open_border[border] = True
    open_border &= ~(on_x | on_y)
    on_kept_line = np.zeros(n_verts, dtype=bool)
    on_kept_line[line_points] = True
    on_kept_line &= ~open_border
    if on_kept_line.any():
        normals = _quad_normals(X, Q)
        min_cos = math.cos(math.radians(FIT_HARD_ANGLE))
        rows, cols = np.nonzero(on_kept_line[Q])
        around = {}
        for row, col in zip(rows, cols):
            around.setdefault(int(Q[row, col]), []).append(int(row))
        hard = np.zeros(n_verts, dtype=bool)
        for point, quads in around.items():
            N = normals[quads]
            if (N @ N.T).min() < min_cos:
                hard[point] = True
        allowed[np.unique(Q[hard[Q].any(1)])] = False
    return np.nonzero(allowed)[0]


def _fit_for_subdivision(X, Q, movable, snap, reach, sym_x, sym_y, on_x, on_y):
    """Move the movable points so that the shape's SUBDIVIDED surface lies on
    the original. Returns the new positions; X itself is left as it is.

    Each round: where Subdivision Surface will finally put every point, the
    nearest place on the original to that (snap, which refuses places too
    far away, on the wrong side of a thin wall or on another piece), and the
    point moved by the difference, along its own normal only: a point that
    slides sideways toward the far side of a thin feature crumples it. With
    symmetry on, the rule reads the whole shape (the half and its mirror
    images), so a point on the centre line sees both its sides.
    """
    X = X.copy()
    n_verts = len(X)
    whole_quads, source, sign = _whole_shape(n_verts, Q, sym_x, sym_y, on_x, on_y)
    rule = _limit_rule(len(source), whole_quads)
    was_folded = _folded(X, Q)
    faced = _quad_normals(X, Q)
    min_cos = math.cos(math.radians(FIT_MAX_TURN))
    smallest = 0.5 ** FIT_HALVINGS
    for _ in range(FIT_ROUNDS):
        whole = X[source] * sign
        limit = _limit(whole, rule)[:n_verts]
        normals = _point_normals(whole, whole_quads)[:n_verts]
        target = limit.copy()
        snap(target, movable, normals, reach)
        step = np.zeros_like(X)
        step[movable] = target[movable] - limit[movable]
        step = (step * normals).sum(1)[:, None] * normals
        share = np.ones(n_verts)
        for _ in range(60):
            trial = X + share[:, None] * step
            bad = _folded(trial, Q) & ~was_folded
            bad |= (_quad_normals(trial, Q) * faced).sum(1) < min_cos
            points = np.unique(Q[bad])
            points = points[share[points] > 0.0]
            if len(points) == 0:
                break
            share[points] = np.where(share[points] <= smallest * 1.001, 0.0, share[points] * 0.5)
        X = X + share[:, None] * step
        X[on_x, 0] = 0.0
        X[on_y, 1] = 0.0
    return X
```

**1c.** In `finish_quads`: change the signature line

`def finish_quads(mesh, snap, flow_map, sym_x, sym_y, lines=None, plane_eps=PLANE_EPS):`

to

`def finish_quads(mesh, snap, flow_map, sym_x, sym_y, lines=None, plane_eps=PLANE_EPS, fit=False):`

and add to the end of its docstring (before the closing `"""`), as its own paragraph:

```
    fit=True adds the Fit for Subdivision step after the rounds (see
    FIT_ROUNDS above).
```

**1d.** In `finish_quads`, replace

```python
    on_line = np.zeros(0, dtype=np.int64)
    if lines is not None:
```

with

```python
    on_line = np.zeros(0, dtype=np.int64)
    line_points = on_line   # every point on a kept line, held ones included
    if lines is not None:
```

and replace

```python
            on_line, line_a, line_ab, line_l2, at_corner = found
            held = at_corner | on_x[on_line] | on_y[on_line]
```

with

```python
            on_line, line_a, line_ab, line_l2, at_corner = found
            line_points = on_line
            held = at_corner | on_x[on_line] | on_y[on_line]
```

**1e.** In `finish_quads`, replace

```python
    if not np.isfinite(X).all():
        raise ValueError("finishing pass produced gaps")
```

with

```python
    if fit:
        try:
            movable = _fit_movable(X, Q, polys, free, line_points, border, on_x, on_y)
            fitted = _fit_for_subdivision(
                X, Q, movable, snap, SNAP_REACH * float(size.mean()),
                sym_x, sym_y, on_x, on_y,
            )
            if not np.isfinite(fitted).all():
                raise ValueError("it produced gaps")
            moved = int((np.abs(fitted - X).max(1) > 0.0).sum())
            print(
                f"QUADRE: Fit for Subdivision moved {moved} of {n_verts} points "
                f"({n_verts - len(movable)} held)"
            )
            X = fitted
        except Exception as e:
            print(f"QUADRE: skipped Fit for Subdivision ({e})")

    if not np.isfinite(X).all():
        raise ValueError("finishing pass produced gaps")
```

## Step 2: `quadre/operator.py`

**2a.** In `_Job.__init__`, change

`                 input_closed=False, plane_eps=relax.PLANE_EPS):`

to

`                 input_closed=False, plane_eps=relax.PLANE_EPS, fit=False):`

and directly after the line `        self.input_closed = input_closed` add:

```python
        # The Fit for Subdivision box, as it stood when the button was pressed
        self.fit = fit
```

**2b.** In `_prep`, in the `return _Job(` call, after the line `                plane_eps=plane_eps,` add:

`                fit=props.fit_subdivision,`

**2c.** In `_finish_quads`, replace

```python
        try:
            lines = relax.load_lines(job.qw, job.sym_x, job.sym_y, job.plane_eps)
        except Exception as e:
            print(f"QUADRE: finishing pass ran without the crease lines ({e})")
            lines = None
        relax.finish_quads(
            mesh, snap, relax.load_flow(job.qw.remeshed_path, job.flow_path),
            job.sym_x, job.sym_y, lines, job.plane_eps,
        )
```

with

```python
        fit = job.fit
        try:
            lines = relax.load_lines(job.qw, job.sym_x, job.sym_y, job.plane_eps)
        except Exception as e:
            print(f"QUADRE: finishing pass ran without the crease lines ({e})")
            lines = None
            # Without the lines a hard edge cannot be told from open ground
            fit = False
        relax.finish_quads(
            mesh, snap, relax.load_flow(job.qw.remeshed_path, job.flow_path),
            job.sym_x, job.sym_y, lines, job.plane_eps, fit=fit,
        )
```

## Step 3: `quadre/props.py`

After the whole `quad_count: IntProperty(...)` block, add (same indentation as `quad_count`):

```python

    # Off = the result is exactly what 0.4.12 gives. See
    # QUADRE_FIT_FOR_SUBDIVISION_DESIGN_2026-11-30.md
    fit_subdivision: BoolProperty(
        name="Fit for Subdivision",
        description=(
            "Places the clean shape so it sits on your sculpt once you add "
            "a Subdivision Surface or Multires. Turn it off to use the "
            "low-poly shape as it is"
        ),
        default=True,
    )
```

## Step 4: `quadre/ui.py`

At the very end of `draw` (after the two `row.prop(props, "symmetry_...` lines), add:

```python

        layout.separator()

        # Sits the result on the sculpt as it will be AFTER subdividing
        layout.prop(props, "fit_subdivision")
```

## Step 5: the version

`quadre/__init__.py`: `"version": (0, 4, 12),` becomes `"version": (0, 4, 13),`.
`quadre/blender_manifest.toml`: `version = "0.4.12"` becomes `version = "0.4.13"`.

Then save the change for the laptop: from `$C`,
`for f in relax.py operator.py props.py ui.py __init__.py blender_manifest.toml; do diff -u ab_harness/commits_2026-11-30/before/$f quadre/$f; done > ab_harness/commits_2026-11-30/change_fit_for_subdivision_0_4_13.diff`
(a record; the laptop's kit is written later by Fable).

## Step 6: tests, in this order

The baseline lane (`zip`: released 0.4.12 over every gate shape) has ALREADY been run by Fable: `$A/gates/zip_*.obj`,
`$A/gates/_runs_zip.txt`. Do not rerun it.

1. **Math.** `/bin/bash $A/gates.sh $S math`. Must hold: the last line is `MATH RESULT: PASS`.
2. **The runs.** `/bin/bash $A/gates.sh $S runs off` and `/bin/bash $A/gates.sh $S runs on` (they may run side by
   side as two background jobs; about five minutes each; wait for both `RUNS ... DONE` lines). Record
   `$A/gates/_runs_off.txt` and `_runs_on.txt` in your report. Must hold: no `AB FAIL`, no `Traceback`, and the
   `on` lane has as many `AB OK` lines as the `zip` lane. A line `SKIPPED: ... is not on this Mac` is allowed only
   where the `zip` lane has the same line.
3. **The checks.** `/bin/bash $A/gates.sh $S check`. Must hold in `$A/gates/CHECKS.txt`:
   - every line starting `A.` says `SAME FILE, byte for byte`;
   - every `open-border points` line ends `moved 0 (must be 0)`;
   - every `mirror, box on` line reports a worst gap under 0.00002.
   Record (do not judge): the `points on a 30-degree edge` lines and the `folded quads` lines.
4. **The measure.** `/bin/bash $A/gates.sh $S measure` (about five minutes). Record `$A/gates/MEASURE.txt`.
5. **The child-process test, ALONE** (no other Blender of yours running):
   `cd /tmp && $BL -b --factory-startup --python $C/ab_harness/test_child.py -- $C $S/tc 2>&1 | grep -E "^TEST|Traceback"`
   Must hold: five `TEST PASS` lines, no `TEST FAIL`, then `TEST DONE` (record them word for word).

## Step 7: the zip (only if every "must hold" of step 6 held)

1. `cd $C && "$BL" --command extension build --source-dir quadre --output-filepath quadre-v0.4.13.zip`
2. Must hold: `unzip -l quadre-v0.4.13.zip | awk '{print $4}' | sort` equals the same listing of
   `quadre-v0.4.12.zip` (no file more, no file less); unzipped into `$S/q0413/quadre`, `diff -rq $S/q0413/quadre
   $C/quadre | grep -v __pycache__` prints nothing; the four engine libraries in `lib/` are byte-identical to
   0.4.12's (`diff -rq $S/q0413/quadre/lib $S/q0412/quadre/lib`). Record the zip's size and `shasum -a 256`.
3. **As a student would, fresh user folders each time** (headless; pipe output to a file, grep after):
   ```
   T=$S/sp52; mkdir -p $T/ext $T/cfg $T/scr
   BLENDER_USER_EXTENSIONS=$T/ext BLENDER_USER_CONFIG=$T/cfg BLENDER_USER_SCRIPTS=$T/scr "$BL" -b --python $C/ab_harness/student_path_test.py -- $C/quadre-v0.4.13.zip "/Users/davidbayus/Desktop/SJSU_ALL/ART102_FA26/CHIBI_LOWPOLY_BASE.blend::Cube.001::5000::X" "/Users/davidbayus/Desktop/SJSU_ALL/ART102_FA26/COSTUME_&_ASSETS_DEMO (11).blend::Roundcube.006_clean.003::5000::X" > $S/sp52.txt 2>&1
   ```
   the same with `T=$S/sp53`, `"$BL53"`, output `$S/sp53.txt`; then the upgrade, in 5.2:
   ```
   T=$S/up52; mkdir -p $T/ext $T/cfg $T/scr
   BLENDER_USER_EXTENSIONS=$T/ext BLENDER_USER_CONFIG=$T/cfg BLENDER_USER_SCRIPTS=$T/scr "$BL" -b --python $C/ab_harness/upgrade_test.py -- $C/quadre-v0.4.7.zip $C/quadre-v0.4.13.zip "/Users/davidbayus/Desktop/SJSU_ALL/ART102_FA26/CHIBI_LOWPOLY_BASE.blend::Cube.001::5000::X" > $S/up52.txt 2>&1
   ```
   Record every line starting `SP` or `UP` (or whatever prefix the two scripts print) plus any line with `QUADRE:`,
   `Error` or `Traceback`. Must hold: the installed manifest says 0.4.13, the operator and the panel properties
   are present, every press ends with a result, and each log has a `QUADRE: Fit for Subdivision moved` line.

## Step 8: report (your final message)

Plain text, no summary of the code. In this order: which steps ran; every "must hold" with HELD or NOT HELD and
the line that shows it; the full text of `CHECKS.txt` and `MEASURE.txt`; the `_runs_off.txt` and `_runs_on.txt`
lines; the five `TEST` lines; the zip's size and checksum; the student-path lines; anything surprising, word for
word. If you stopped early, say exactly where and why. Do not write a handoff, a memory note or any other document.
