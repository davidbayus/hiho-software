# Work order: thin quads, step 2b, the last map follows the sizes (for Opus 5.5; written by Fable, 2026-11-24 night, iMac)

**Goal.** The engine's last map (`seamless_slim`) spaces the rows of quads between two poles by the surface's own
shape, so the sizes the pass asks for do not arrive (design note section 13). This order gives the last map the
sizes as its target, behind a new switch `--size-map` that is off by default. Two parts, each ends in a saved copy of
the sources: (A) the engine's own copy of `seamless_slim`, unchanged, results byte-identical; (B) the target and the
switch. With the switch absent the engine's output stays byte for byte what it is today, after each part.

The design is section 13 of
`/Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE/CADRE_REMESHER/QUADRE_ENGINE_THIN_QUADS_DESIGN_2026-11-10.md`. Read
sections 12.4 and 13, then `external/metriko/include/metriko/tutte/tutte_slim.h` (all of it, 267 lines), then in
`src/quadre_base.h` the sizing block of `run_base` (from `auto extf = compute_extrinsic_field` to
`std::string layout_stats_prefix;`) and the lines around the call `seamless_slim(` near the end of `run_base`.

You build, run and report numbers. Fable reads the diff, judges the pictures and commits. **You do not commit.**

Short names:

    E  = /Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE/QUADRE_ENGINE
    C  = /Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE/CADRE_REMESHER
    H  = $C/ab_harness
    K  = $H/work/stage1_2026-11-10/controls        (ball.obj, lumpy_ball.obj, capsule.obj; read-only)
    X  = $H/work/defaults_2026-11-24               ($X/run_lib.sh names the seven bench inputs; read-only)
    P  = $H/work/thinquads_2026-11-24              (aspect_probe.py; s12/coin_probe.py, s12/coin_regions.py; read-only)
    T1 = $P/steps12                                (tonight's earlier results; read-only: before/, s2_on/, coin/coin.obj)
    T  = $P/step2b                                 (new; you make it; every output and script of yours goes here)
    B  = /Applications/Blender.app/Contents/MacOS/Blender      (5.2.0 LTS; NOT "Blender 5.3.app")

## Before starting, all must hold (else stop and report)

- `scutil --get LocalHostName` prints `Davids-iMac`.
- `git -C $E log --oneline -1` starts `339bc02` and `git -C $E status --short` prints nothing.
- `pgrep -fl "quadre_engine|isotropic_remesh"` prints nothing.
- `$T` does not exist yet. `df -g /` shows 4 or more GB available.

## Rules

Scripts start with `export PATH=/usr/bin:/bin:/usr/sbin:/sbin:$PATH`. Absolute paths; `git -C $E ...`, never `cd`
into the repository for git. **One engine run at a time.** Every engine run goes through this function, from `/tmp`:

    # run <dir> <tag> <input.obj> <count> [switches...]
    run() { d=$1; t=$2; in=$3; n=$4; shift 4; mkdir -p $T/$d; cd /tmp
      $H/tl.sh 300 $E/build/quadre_engine "$in" $T/$d/$t.obj --count $n --calign "$@" --json $T/$d/$t.json > $T/$d/$t.log 2>&1
      echo "$d/$t rc=$? $(grep -m1 '^result:' $T/$d/$t.log || echo NO_RESULT_LINE)" >> $T/progress.txt; }

Build: `source $E/tools/env.sh; cmake --build $E/build --target quadre_engine`. The only files you may create or
edit outside `$T` are `$E/src/quadre_slim.h` (new), `$E/src/quadre_base.h` and `$E/src/quadre_engine_cli.cpp`.
`external/metriko` is a submodule and is NOT touched. Checked on today's build by Fable: the engine is
deterministic (tonight's default results reproduce byte for byte); a line the pass wants in the main log travels
through the `.txt` the child writes and is printed by the parent (the `aniso:` line, added tonight, is the model);
`BaseResult` is filled by position for its first seven members, so new members go at the END.

## Part A. The engine's own copy of the last map (no change in results)

A1. Create `$E/src/quadre_slim.h` as a copy of `$E/external/metriko/include/metriko/tutte/tutte_slim.h` with only
these changes: the include guard becomes `QUADRE_SLIM_H`; directly under metriko's copyright block add the comment

    // The Quadre engine's own copy of metriko's seamless_slim (external/metriko, include/metriko/tutte/tutte_slim.h,
    // submodule commit 7932da9), taken 2026-11-24 so the last map can be given a target (thin-quads design note,
    // section 13). MPL-2.0 as the original. Changes from the original are marked "quadre:".

the namespace is `quadre` instead of `metriko`; the function is named `seamless_slim_sized`; the first line of its
body is `using namespace metriko;` and the types in its signature are qualified (`metriko::MatXd`,
`const metriko::Hmesh&`, `const metriko::vec<bool>&`, `const metriko::VecXi&`); it takes one more, last, parameter
`const metriko::MatXd* target = nullptr   // quadre: per face of hc, see below; nullptr = metriko's own target`,
which part A does not use. Everything else character for character, including the `#include` lines and the
`#pragma omp` lines.

A2. In `src/quadre_base.h`: add `#include "quadre_slim.h"` directly after `#include "feature_chains.h"`, and change
the one call `seamless_slim(*hm_emb, *hm_cut, seam1, hold, uv_cut, slim_max_iter, slim_rel_tol)` to
`seamless_slim_sized(...)` with the same seven arguments.

A3. Build. **Must hold:** the seven bench shapes (inputs as in `$X/run_lib.sh`), count 5000, no switch, into
`$T/a_default/`: each OBJ byte-identical to `$T1/before/<shape>_default.obj`. If any differs, stop.

A4. Copy `$E/src/quadre_slim.h` and `$E/src/quadre_base.h` into `$T/partA_src/`. Do not commit.

## Part B. The target and the switch

### B1. `src/quadre_slim.h`

Directly after the line `igl::doublearea(hc.pos, hc.idx, area);`, add exactly:

```cpp
    // quadre: the sized target (thin-quads design note, section 13.5). target, per face of hc: the two field
    // directions of the face (unit, in space; columns 0-2 and 3-5) and the quad's side along each, in nominal quads
    // (columns 6 and 7). The map should advance by 1 / side per unit walked along a direction, so with
    // M = side_u u u' + side_v v v' (in the face's frame) it is J M that should be a rotation: the face's gradient
    // rows are multiplied by M once, here, and the face weighs by its area in quads. With both sides 1, M is the
    // identity. M is built from directions in space, so it is the same on both sides of a seam.
    if (target) {
        for (int f = 0; f < nf; ++f) {
            const Eigen::RowVector3d u3 = target->block(f, 0, 1, 3);
            Eigen::Vector2d u(u3.dot(F1.row(f)), u3.dot(F2.row(f)));
            const double un = u.norm();
            const double su = (*target)(f, 6), sv = (*target)(f, 7);
            if (un < 1e-9 || !(su > 0) || !(sv > 0)) continue;   // no usable direction or size: the face keeps metriko's target
            u /= un;
            const Eigen::Vector2d v(-u(1), u(0));
            const Eigen::Matrix2d M = su * u * u.transpose() + sv * v * v.transpose();
            for (int j = 0; j < 3; ++j) {
                const Eigen::RowVector2d d = Eigen::RowVector2d(dx(f, j), dy(f, j)) * M;
                dx(f, j) = d(0);
                dy(f, j) = d(1);
            }
            area(f) /= su * sv;
        }
    }
```

Nothing else in the file changes.

### B2. `src/quadre_base.h`

- `struct BaseOptions`, after `aniso_b0`:

```cpp
    // Thin quads, step 2b (design note section 13): the last map takes the sizes as its target, so the rows of quads
    // sit where the sizing (one size, or one per direction with aniso) asks for them instead of evenly between poles.
    bool size_map = false;
```

- `struct BaseResult`, as the LAST member: `std::string map_stats;   // step 2b: one line about the sized last map (empty when size_map is off)`

- `run_base`, directly after the line `auto extf = compute_extrinsic_field(*cmbf, 4);`:

```cpp
    // Thin quads, step 2b: what the last map needs of the sizes. Per face of the working mesh the two field
    // directions (unit, in space) and the quad's side along each, in nominal quads (1 until the sizing sets them).
    MatXd face_sizes;
    if (opt.size_map) {
        face_sizes.resize(hm->nF, 8);
        for (int i = 0; i < hm->nF; ++i) face_sizes.row(i) << extf.block(i, 0, 1, 3), extf.block(i, 3, 1, 3), 1.0, 1.0;
    }
```

- In the `if (opt.aniso > 0) { ... }` branch of the sizing block, directly after the closing brace of the inner
  loop `for (int j = 0; j < 2; ++j) { ... }` (the one that sets `hd[j]`):

```cpp
                if (opt.size_map) { face_sizes(i, 6) = hd[0]; face_sizes(i, 7) = hd[1]; }
```

- Directly after the closing brace of the `else { ... }` branch (today's loop, which stays character for
  character) and before `inv_mean /= hm->nF;`:

```cpp
        if (opt.size_map && !(opt.aniso > 0)) for (int i = 0; i < hm->nF; ++i) { face_sizes(i, 6) = h(i); face_sizes(i, 7) = h(i); }
```

- Replace the line with the call `MatXd uv = seamless_slim_sized(...)` by exactly:

```cpp
    // Thin quads, step 2b: each face of the cut mesh takes the sizes of the working-mesh face its centre lies in
    MatXd target;
    std::string map_stats;
    if (opt.size_map) {
        MatXd cen(hm_cut->nF, 3);
        for (int f = 0; f < hm_cut->nF; ++f) cen.row(f) = (hm_cut->pos.row(hm_cut->idx(f, 0)) + hm_cut->pos.row(hm_cut->idx(f, 1)) + hm_cut->pos.row(hm_cut->idx(f, 2))) / 3.0;
        igl::AABB<MatXd, 3> size_tree;
        size_tree.init(hm->pos, hm->idx);
        VecXd sqd;
        VecXi parent;
        MatXd closest;
        size_tree.squared_distance(hm->pos, hm->idx, cen, sqd, parent, closest);
        target.resize(hm_cut->nF, 8);
        long sized = 0;
        for (int f = 0; f < hm_cut->nF; ++f) {
            target.row(f) = face_sizes.row(parent(f));
            if (target(f, 6) < 0.999 || target(f, 7) < 0.999) ++sized;
        }
        map_stats = std::format("sizemap: the last map takes the sizes as its target; {} of {} faces of the cut mesh ask for a side under the nominal quad ({:.1f} %); a face's centre lies at most {:.1e} from the working face it reads",
                                sized, hm_cut->nF, 100.0 * sized / hm_cut->nF, std::sqrt(std::max(0.0, sqd.maxCoeff())));
    }
    MatXd uv = seamless_slim_sized(*hm_emb, *hm_cut, seam1, hold, uv_cut, slim_max_iter, slim_rel_tol, opt.size_map ? &target : nullptr);
```

  (The engine already uses `igl::AABB<MatXd, 3>` near line 1290 of this file; if the types of `sqd`, `parent` or
  `closest` have to differ to compile, follow that place and say so.)

- After `res.aniso_stats = std::move(aniso_stats);` add `res.map_stats = std::move(map_stats);`.

### B3. `src/quadre_engine_cli.cpp`

In the pattern of tonight's `aniso` plumbing: `base_pass` reads `const bool size_map = argc > 25 ? std::atoi(argv[25]) != 0 : false;`,
sets `opt.size_map`, and writes `<< st.map_stats << "\n"` as one more line at the very END of the `.txt`; `main` has
`bool size_map = false;` and the argument `--size-map` (no value) sets it; `base_in_child` appends
`size_map ? "1" : "0"` as the last argument and reads one more line `map_stats` after `aniso_stats`, printed as it
is after the `aniso:` line when not empty; `usage()` gets, after the `--aniso-b0` lines,
`--size-map` = "the last map follows the sizes: rows of quads sit where the sizing asks for them (one size, or one per direction with --aniso) instead of evenly between poles (opt-in)";
the JSON gets ` "size_map": {},` after `"aniso_b0": {},` with `size_map` in the matching place of the argument list.

Nothing else changes. No default changes. The fallback chain is not touched.

### B4. Build and checks

Build. No new warnings from the new code. A plain slip you may fix and must report; anything else, stop.

- **B-1, must hold:** no switch, the seven bench shapes at 5000 into `$T/b_default/`: each OBJ byte-identical to
  `$T1/before/<shape>_default.obj`.
- **B-2, must hold:** `--aniso 1` WITHOUT `--size-map`, into `$T/b_aniso/`: `chibi_a1` (chibi, 5000) byte-identical
  to `$T1/s2_on/chibi_a1.obj`, and `coin_a1` (`$T1/coin/coin.obj`, 5000) byte-identical to `$T1/s2_on/coin_a1.obj`.
- **B-3, the runs (record; nothing here is a pass mark).** Into `$T/on/`, one at a time, with the environment
  variable `QUADRE_TIMING=1` set for these runs (it adds a `time:` part to a `field:` line). Count 5000 unless the
  table says otherwise. `coin` = `$T1/coin/coin.obj`; the bench inputs as in `$X/run_lib.sh`; controls from `$K`.

  | tag | input | switches |
  |---|---|---|
  | coin_default | coin | (none) |
  | coin_default_raw | coin | `--no-refine` |
  | coin_m | coin | `--size-map` |
  | coin_m_raw | coin | `--size-map --no-refine` |
  | coin_am | coin | `--aniso 1 --size-map` |
  | coin_am_raw | coin | `--aniso 1 --size-map --no-refine` |
  | chibi_default | chibi | (none) |
  | chibi_default_raw | chibi | `--no-refine` |
  | chibi_m | chibi | `--size-map` |
  | chibi_am | chibi | `--aniso 1 --size-map` |
  | chibi_am_raw | chibi | `--aniso 1 --size-map --no-refine` |
  | bucket_m | bucket | `--size-map` |
  | bucket_am | bucket | `--aniso 1 --size-map` |
  | lumpy_ball_m | lumpy_ball | `--size-map` |
  | lumpy_ball_am | lumpy_ball | `--aniso 1 --size-map` |
  | ball_m | ball | `--size-map` |
  | capsule400_am | capsule, count 400 | `--aniso 1 --size-map` |
  | firstsculpt_am | firstsculpt | `--aniso 1 --size-map` |
  | alientree_am | alientree | `--aniso 1 --size-map` |
  | bracket_m | bracket | `--size-map` |
  | goblin_m | goblin | `--size-map` |
  | goblin_am | goblin | `--aniso 1 --size-map` |

  For each: the `result:` line; the `sizemap:` line; the `aniso:` line when there is one; the `sizing:` line; every
  `count:` line; every line that starts `form: the quad layout failed`, `features: the quad layout failed`,
  `sizing: the quad layout failed` or `field: the curvature-aligned field failed`; from the `time:` part, the
  seconds of `final map` (quote the whole `time:` part); and the run's seconds. For `coin_default` and
  `chibi_default` say whether the OBJ is byte-identical to `$T1/before/..._default.obj` (expected: the timing
  variable changes no result; not required). A run without a `result:` line is a finding: quote the last 15 lines
  of its log and of any `*.base.failed*.log` beside it, and go on. **If any `sizemap:` line reports a distance over
  0.01, stop and report** (the cut mesh would not be where this order assumes).
- **Tables.** Saved in `$T/`:
  - `aspect_table.txt`: `/usr/bin/python3 $P/aspect_probe.py <result.obj> 0` on every OBJ in `$T/on/`, one row
    each with the file's name in front; for `capsule400_am` add the word `capsule` as third argument.
  - `coin_table.txt`: `/usr/bin/python3 $P/s12/coin_probe.py` on the six coin results in `$T/on/` plus
    `$T1/coin/exoside/coin_exoside_q5000_symoff_ad50_ac1.obj` (all in one call), and then
    `/usr/bin/python3 $P/s12/coin_regions.py` on the same seven files.
- Copy `$E/src/quadre_slim.h`, `$E/src/quadre_base.h` and `$E/src/quadre_engine_cli.cpp` into `$T/partB_src/`, save
  `git -C $E diff > $T/step2b.patch` and `git -C $E status --short > $T/status.txt`. Do not commit. Leave the
  working tree as it is and the build as built.

## Renders (one mesh per image; Fable judges them)

    $H/tl.sh 300 $B -b --factory-startup --python $H/render.py -- $T/look/<tag> 1600 <views> "<tag>=<file.obj>"

- views `threeq,front`: `coin_m`, `coin_am`, `coin_am_raw`, `bucket_m`, `bucket_am`, `lumpy_ball_am`, `goblin_m`,
  `goblin_am`, `bracket_m`.
- views `threeq,front,head`: `chibi_m`, `chibi_am`, `chibi_am_raw`.

Pole dots stay on. Skip any that has no OBJ. No crops, no montage.

## Report

Your final message, also saved as `$T/STEP2B_REPORT.md`: the before-starting checks; part A: what the copy changed
(a `diff` of `quadre_slim.h` against metriko's file, in full if it is under 40 lines), the build's last lines, the
seven `cmp` results; part B: the diff summary, anything that differs from this order by a character and why, the
build's last lines, B-1 and B-2 results, the B-3 table with the lines asked for, `aspect_table.txt` and
`coin_table.txt` in full; the render files written; surprises in plain words; what you verified by running against
what you inferred; what you did not do. No em dashes. Do not say whether the result is good.

## Do not

Commit, stash or reset. Touch `external/`, `sizing_field`, `bend_tensor_field`, `bend_along`, the fallback chain,
any default, the README, the harness scripts, or anything under `$P` outside `$T`. Change a formula, a threshold or
the code blocks above beyond a plain slip. Raise the number of iterations of the last map. Try a second idea if a
number disappoints. Run two engine runs at once. Run Blender 5.3. Install, delete or move anything. Use
`/Volumes/BAYUS25_26`.

## Stop and report at once if

A before-starting check fails; A3 fails; the build fails for a reason that is not a plain slip; B-1 or B-2 fails
and one honest look does not find a plain slip in what you typed (then put nothing back: leave the tree as it is,
save the diff as `$T/stopped.patch`, and say which check failed and by how much); a `sizemap:` distance over 0.01.
A failing B-3 run is NOT a stop.
