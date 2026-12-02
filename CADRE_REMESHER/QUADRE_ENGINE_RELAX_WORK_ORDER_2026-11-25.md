# Work order: the relaxation after the quads are cut, behind two switches (for Opus 5.5; written by Fable, 2026-11-25 morning, iMac)

**Goal.** After the last map the engine cuts the quads out and relaxes them: 200 rounds in which every quad is
pulled to its closest square. That squares thin quads back up and re-spreads the sizes (design note section 14.2).
This order adds two switches, both absent by default, and with both absent the engine's output stays byte for byte
what it is today:

- `--relax-rounds N`: the number of rounds (today 200).
- `--relax-shape square | own | request`: what each quad is pulled to. `square` = today's. `own` = a rectangle with
  the proportions the quad has as extracted, any size. `request` = the rectangle the sizing asks for at the quad's
  centre, size held.

Three parts, each ends in a saved copy of the sources and its own checks: (A) the rounds and the engine's own
relaxation function, squares only; (B) `own`; (C) `request`.

The design is section 15 of
`/Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE/CADRE_REMESHER/QUADRE_ENGINE_THIN_QUADS_DESIGN_2026-11-10.md`. Read
sections 14.2 and 15 (15.2, 15.6 and 15.7 above all), then in `src/quadre_base.h` the function
`conformalize_on_surface_held` (near line 1210) and the last 60 lines of `run_base` (from `// ------ qex on the slim
result ------` to the end), and in `external/metriko/include/metriko/patching.h` the function
`conformalize_on_surface` and `extract_quad_mesh` (lines 50 to 130; read only).

You build, run and report numbers. Fable reads the diff, judges the pictures and commits. **You do not commit.**

Short names:

    E  = /Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE/QUADRE_ENGINE
    C  = /Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE/CADRE_REMESHER
    H  = $C/ab_harness
    X  = $H/work/defaults_2026-11-24               (read-only; $X/after/<shape>_default.obj = today's default results)
    P  = $H/work/thinquads_2026-11-24              (read-only; aspect_probe.py; s12/coin_probe.py, s12/coin_regions.py)
    T2 = $P/step2b                                 (read-only; last night's results, $T2/on/)
    T  = $H/work/relax_2026-11-25                  (Fable's folder of this morning; read-only except $O below;
                                                    $T/lib.sh, $T/tools/ruler.sh, ruler_table.py, objdiff.py; $T/a/ raw results)
    O  = $T/order                                  (new; you make it; every output and script of yours goes here)
    B  = /Applications/Blender.app/Contents/MacOS/Blender      (5.2.0 LTS; NOT "Blender 5.3.app")

## Before starting, all must hold (else stop and report)

- `scutil --get LocalHostName` prints `Davids-iMac`.
- `git -C $E log --oneline -1` starts `3daa371` and `git -C $E status --short` prints nothing.
- `pgrep -fl "quadre_engine|isotropic_remesh"` prints nothing.
- `$O` does not exist yet. `df -g /` shows 4 or more GB available.

## Rules

Scripts start with `export PATH=/usr/bin:/bin:/usr/sbin:/sbin:$PATH` and are run with `/bin/zsh`. In zsh a list held
in a variable is NOT split into words by `for s in $ALL`: write the names out, or use `${=ALL}`. Absolute paths;
`git -C $E ...`, never `cd` into the repository for git. **One engine run at a time.** Never run Python or the engine
from a folder that holds `operator.py`; run from `/tmp`. Every engine run goes through this function:

    # run <dir> <tag> <input.obj> <count> [switches...]
    run() { d=$1; t=$2; in=$3; n=$4; shift 4; mkdir -p $O/$d; cd /tmp
      $H/tl.sh 300 $E/build/quadre_engine "$in" $O/$d/$t.obj --count $n --calign "$@" --json $O/$d/$t.json > $O/$d/$t.log 2>&1
      echo "$d/$t rc=$? $(grep -m1 '^result:' $O/$d/$t.log || echo NO_RESULT_LINE)" >> $O/progress.txt; }

The inputs are named by `inp <shape>` in `$T/lib.sh` (source it, then set `O=$T/order` and define `run` as above;
do not use the `run` of `lib.sh`, it writes into `$T`). The seven bench shapes: chibi bucket firstsculpt alientree
studentB bracket goblin. The eighth shape is `coin`.

Build: `source $E/tools/env.sh; cmake --build $E/build --target quadre_engine`. The only files you may create or
edit outside `$O` are `$E/src/quadre_base.h` and `$E/src/quadre_engine_cli.cpp`. `external/metriko` is a submodule
and is NOT touched. The README is not touched. Known on today's build: the engine is deterministic (results
reproduce byte for byte); a line the pass wants in the main log travels through the `.txt` the child writes and is
printed by the parent (the `sizemap:` line, added last night, is the model); `BaseResult` is filled by position
for its first seven members, so new members go at the END; the child's own log is deleted when its pass succeeds.

**After every build, before anything else, the two "must hold" checks of that part.** If one fails, stop: do not try
to repair the design, save the diff (`git -C $E diff > $O/stopped.patch`) and report what differs.

## Part A. The rounds, and the engine's own relaxation function (squares only)

### A1. `src/quadre_base.h`

- `struct BaseOptions`, after `bool size_map = false;`:

```cpp
    // The relaxation after the quads are cut (thin-quads design note, section 15). relax_rounds -1 = today's two
    // functions, untouched (metriko's conformalize_on_surface, or conformalize_on_surface_held with hard edges);
    // 0 or more = relax_quads_on_surface with that many rounds. relax_shape: what each quad is pulled to there,
    // 0 its closest square, 1 a rectangle with its own proportions as extracted, 2 the rectangle the sizing asks for.
    int relax_rounds = -1;
    int relax_shape = 0;
```

- `struct BaseResult`, as the LAST member:
  `std::string relax_stats;   // section 15: one line about the relaxation (empty when relax_rounds is -1)`

- Directly after the closing brace of `conformalize_on_surface_held` (which stays character for character), add:

```cpp
// Thin-quads design note, section 15 (2026-11-25): the same relaxation with a choice of how many rounds and of what
// each quad is pulled to. conformalize_on_surface_held above and metriko's own stay as they are and still do the
// work when neither --relax-rounds nor --relax-shape is given.
//   shape 0  every quad to its closest square, size free (what the two functions above do)
//   shape 1  every quad to a rectangle with the proportions it has as extracted, size free; a quad that is folded
//            as extracted is pulled to a square, and no rectangle is thinner than kRelaxThinnest to 1
//   shape 2  every quad to the rectangle `request` gives it (its side along edge 0-1, its side along edge 0-3), size held
struct RelaxReport {
    int rounds = 0;
    long folded_start = 0, folded_end = 0, taken_back = 0, to_square = 0, capped = 0;
    double last_move = 0, moved_mean = 0, moved_max = 0;
};
inline constexpr double kRelaxThinnest = 8.0;
inline RelaxReport relax_quads_on_surface(metriko::MatXd& pos, const metriko::MatXi& idx, const metriko::MatXd& V, const metriko::MatXi& F,
                                          const std::vector<char>& held, const int shape, const metriko::MatXd& request,
                                          const int max_iter, const double tol = 1e-6) {
    using namespace metriko;
    RelaxReport rep;
    const MatXd pos0 = pos;
    VecXi n_quads = VecXi::Zero(pos.rows());
    for (int i = 0; i < idx.rows(); ++i) for (int j = 0; j < 4; ++j) ++n_quads(idx(i, j));
    MatXd N;
    igl::per_face_normals(V, F, N);
    igl::AABB<MatXd, 3> tree;
    tree.init(V, F);
    VecXd sqrD; VecXi I; MatXd C;
    tree.squared_distance(V, F, pos, sqrD, I, C);
    auto convex = [&](const MatXd& P, const VecXi& face_of, int q) {
        Row3d n = Row3d::Zero();
        for (int j = 0; j < 4; ++j) n += N.row(face_of(idx(q, j)));
        for (int j = 0; j < 4; ++j) {
            const Row3d c = P.row(idx(q, j)), a = P.row(idx(q, (j + 3) % 4)), b = P.row(idx(q, (j + 1) % 4));
            if ((b - c).cross(a - c).dot(n) <= 0) return false;
        }
        return true;
    };
    vec<char> guarded(idx.rows());
    for (int q = 0; q < idx.rows(); ++q) { guarded[q] = convex(pos, I, q); if (!guarded[q]) ++rep.folded_start; }
    // what each quad is pulled to: a rectangle with half-sides a (along its edge 0-1) and b (along its edge 0-3),
    // corners in the cyclic order of the quad. a = b = 1 is the unit square of the two functions above.
    vec<Eigen::Matrix<double, 3, 4>> src(idx.rows());
    for (int q = 0; q < idx.rows(); ++q) {
        double a = 1.0, b = 1.0;
        src[q] << -a,  a, a, -a,
                  -b, -b, b,  b,
                   0,  0, 0,  0;
    }
    const bool size_free = shape != 2;
    vec<Eigen::Matrix<double, 3, 4>> fit(idx.rows());
    for (int it = 0; it < max_iter; ++it) {
        #pragma omp parallel for schedule(static)
        for (int i = 0; i < idx.rows(); ++i) {
            Eigen::Matrix<double, 3, 4> p;
            for (int j = 0; j < 4; ++j) p.col(j) = pos.row(idx(i, j)).transpose();
            const Eigen::Matrix4d T = Eigen::umeyama(src[i], p, size_free);
            fit[i] = (T.topLeftCorner<3, 3>() * src[i]).colwise() + T.topRightCorner<3, 1>();
        }
        MatXd next = MatXd::Zero(pos.rows(), 3);
        for (int i = 0; i < idx.rows(); ++i) for (int j = 0; j < 4; ++j) next.row(idx(i, j)) += fit[i].col(j).transpose();
        for (int v = 0; v < pos.rows(); ++v) next.row(v) = (n_quads(v) > 0 && !held[v]) ? Row3d(next.row(v) / n_quads(v)) : Row3d(pos.row(v));
        VecXi I_next;
        tree.squared_distance(V, F, next, sqrD, I_next, C);
        for (int v = 0; v < pos.rows(); ++v) if (held[v]) { C.row(v) = pos.row(v); I_next(v) = I(v); }
        for (bool changed = true; changed; ) {
            changed = false;
            for (int q = 0; q < idx.rows(); ++q) {
                if (!guarded[q] || convex(C, I_next, q)) continue;
                for (int j = 0; j < 4; ++j) {
                    const int v = idx(q, j);
                    if (C.row(v) == pos.row(v)) continue;
                    C.row(v) = pos.row(v);
                    I_next(v) = I(v);
                    changed = true;
                    ++rep.taken_back;
                }
            }
        }
        for (int q = 0; q < idx.rows(); ++q) if (!guarded[q]) guarded[q] = convex(C, I_next, q);
        const double move = (C - pos).rowwise().norm().maxCoeff();
        pos = C;
        I   = I_next;
        rep.rounds = it + 1;
        rep.last_move = move;
        if (move < tol) break;
    }
    for (int q = 0; q < idx.rows(); ++q) if (!convex(pos, I, q)) ++rep.folded_end;
    if (pos.rows() > 0) {
        const VecXd d = (pos - pos0).rowwise().norm();
        rep.moved_mean = d.mean();
        rep.moved_max = d.maxCoeff();
    }
    return rep;
}
```

  (Part A leaves the loop that fills `src` as written: every quad gets the unit square. The loop body is the held
  function's, with `src[i]` in place of `square`, `size_free` in place of `true`, and the counters.)

- In `run_base`, replace the block that starts with the comment `// Step B4: with features the quads are relaxed by
  our copy of metriko's relaxation, the feature vertices held` and ends with the closing brace of its `else`
  (the line after `std::tie(q_pos, q_idx) = extract_quad_mesh(*hm, q_faces, opt.refine);`) by exactly:

```cpp
    // Step B4: with features the quads are relaxed by our copy of metriko's relaxation, the feature vertices held.
    // Section 15 of the thin-quads note: with relax_rounds 0 or more, the engine's relax_quads_on_surface does the
    // work on both kinds of shape; with -1 the two branches below are today's, character for character.
    MatXd q_pos;
    MatXi q_idx;
    std::string relax_stats;
    if (opt.refine && opt.relax_rounds >= 0) {
        std::tie(q_pos, q_idx) = extract_quad_mesh(*hm, q_faces, false);
        long on = 0;
        std::vector<char> held_q(q_pos.rows(), 0);
        if (!feat.edges.empty()) {
            held_q = quad_vertices_on_features(q_pos, *hm, ft.edge_is_feature, on);
            layout_stats += std::format("; {} quad vertices on features held in the relaxation", on);
        }
        const int shape = 0;
        const MatXd request;
        const RelaxReport rr = relax_quads_on_surface(q_pos, q_idx, hm->pos, hm->idx, held_q, shape, request, opt.relax_rounds);
        relax_stats = std::format("relax: {} rounds run of {} asked; each quad pulled to {}; {} quads folded as extracted, {} at the end; {} pulled to a square instead, {} proportions capped at {:g} to 1; the guard took back {} corner moves; last move {:.1e}; points moved {:.3f} on average, {:.3f} at most (quad edges)",
                                  rr.rounds, opt.relax_rounds,
                                  shape == 1 ? "a rectangle with its own proportions as extracted, size free" : shape == 2 ? "the rectangle the sizing asks for, size held" : "its closest square, size free",
                                  rr.folded_start, rr.folded_end, rr.to_square, rr.capped, kRelaxThinnest, rr.taken_back, rr.last_move, rr.moved_mean, rr.moved_max);
    } else if (!feat.edges.empty()) {
        std::tie(q_pos, q_idx) = extract_quad_mesh(*hm, q_faces, false);
        if (opt.refine) {
            long on = 0;
            std::vector<char> held_q = quad_vertices_on_features(q_pos, *hm, ft.edge_is_feature, on);
            conformalize_on_surface_held(q_pos, q_idx, hm->pos, hm->idx, held_q);
            layout_stats += std::format("; {} quad vertices on features held in the relaxation", on);
        }
    } else {
        std::tie(q_pos, q_idx) = extract_quad_mesh(*hm, q_faces, opt.refine);
    }
```

- After `res.map_stats = std::move(map_stats);` add `res.relax_stats = std::move(relax_stats);`.

### A2. `src/quadre_engine_cli.cpp`

In the pattern of last night's `size_map` plumbing:

- `base_pass` reads, after `size_map`:
  `const int relax_rounds = argc > 26 ? std::atoi(argv[26]) : -1;` and
  `const int relax_shape = argc > 27 ? std::atoi(argv[27]) : 0;`, sets `opt.relax_rounds` and `opt.relax_shape`, and
  writes `<< st.relax_stats << "\n"` as one more line at the very END of the `.txt`.
- `main` has `int relax_rounds = -1, relax_shape = 0;   // section 15 (opt-in, --relax-rounds N, --relax-shape S): the relaxation after the quads are cut (quadre_base.h)`
  and `bool relax_given = false;`. The argument `--relax-rounds N` sets `relax_rounds = std::atoi(...)` and
  `relax_given = true`; a value under 0 prints the usage and returns 2. The argument `--relax-shape S` sets
  `relax_shape` to 0 for `square`, 1 for `own`, 2 for `request`, and `relax_given = true`; any other word prints
  `--relax-shape takes square, own or request` to stderr and returns 2. After the argument loop:
  `if (relax_given && relax_rounds < 0) relax_rounds = 200;` and, directly after it,
  `if (relax_shape == 2 && !size_map) { std::fprintf(stderr, "--relax-shape request needs --size-map\n"); return 2; }`.
  (In part A the shapes 1 and 2 are accepted and carried but `run_base` still uses squares; that is intended.)
- `base_in_child` appends `std::to_string(relax_rounds), std::to_string(relax_shape)` as the last two arguments and
  reads one more line `relax_stats` after `map_stats`, printed as it is after the `sizemap:` line when not empty.
- `usage()` gets, after the `--size-map` lines:

```
  --relax-rounds N  the rounds of the relaxation after the quads are cut (default 200; 0 = none)
  --relax-shape S   what each quad is pulled to in that relaxation: square (the default), own (a rectangle with the
                    proportions the quad has as extracted, so the rows stay where the last map put them), or request
                    (the rectangle the sizing asks for; needs --size-map); opt-in, thin-quads design note section 15
```

- The JSON gets ` "relax_rounds": {}, "relax_shape": {},` after `"size_map": {},` with `relax_rounds, relax_shape`
  in the matching place of the argument list.

Nothing else changes. No default changes. The fallback chain is not touched. `--no-refine` still means no
relaxation at all, whatever the two new switches say.

### A3. Build and checks

Build. No new warnings from the new code. A plain slip you may fix and must report; anything else, stop.

- **A-1, must hold:** no switch, the seven bench shapes at 5000 into `$O/a_default/` (tags `<shape>_default`): each
  OBJ byte-identical (`cmp`) to `$X/after/<shape>_default.obj`.
- **A-2, must hold:** `--aniso 1 --size-map` on the coin and the Chibi into `$O/a_am/` (tags `coin_am`, `chibi_am`):
  byte-identical to `$T2/on/coin_am.obj` and `$T2/on/chibi_am.obj`.
- A-3, record: `--relax-rounds 200` on the seven bench shapes into `$O/a_r200/` (tags `<shape>_r200`). For each:
  `cmp` against `$O/a_default/<shape>_default.obj` (IDENTICAL or DIFFERS), and where it differs
  `/usr/bin/python3 $T/tools/objdiff.py <default> <r200>`. This is the new function against today's two. Either
  answer is a result; do not stop. Also the same for the coin and the Chibi with `--aniso 1 --size-map
  --relax-rounds 200` (tags `coin_am_r200`, `chibi_am_r200`) against `$O/a_am/`.
- A-4, record: the coin with `--aniso 1 --size-map --relax-rounds N` for N = 0, 5, 20, 50 into `$O/a_rounds/`
  (tags `coin_am_r0`, `coin_am_r5`, ...); the Chibi the same for N = 5 and 20. `cmp` `coin_am_r0.obj` against
  `$T/a/coin_am_raw.obj`. Write every `relax:` line into `$O/relax_lines.txt` (file name, then the line), now and
  for every later run that prints one.
- Copy `$E/src/quadre_base.h` and `$E/src/quadre_engine_cli.cpp` into `$O/partA_src/`. Do not commit.

## Part B. `own`: each quad pulled to a rectangle with its own proportions

### B1. `src/quadre_base.h`, two places only

- In `relax_quads_on_surface`, replace the loop that fills `src` by exactly:

```cpp
    vec<Eigen::Matrix<double, 3, 4>> src(idx.rows());
    for (int q = 0; q < idx.rows(); ++q) {
        double a = 1.0, b = 1.0;
        if (shape == 1 && guarded[q]) {
            const Row3d p0 = pos.row(idx(q, 0)), p1 = pos.row(idx(q, 1)), p2 = pos.row(idx(q, 2)), p3 = pos.row(idx(q, 3));
            a = 0.25 * ((p1 - p0) + (p2 - p3)).norm();
            b = 0.25 * ((p3 - p0) + (p2 - p1)).norm();
            if (!(a > 0) || !(b > 0)) { a = b = 1.0; ++rep.to_square; }
            else if (a > kRelaxThinnest * b) { a = kRelaxThinnest * b; ++rep.capped; }
            else if (b > kRelaxThinnest * a) { b = kRelaxThinnest * a; ++rep.capped; }
        } else if (shape == 1) {
            ++rep.to_square;
        }
        src[q] << -a,  a, a, -a,
                  -b, -b, b,  b,
                   0,  0, 0,  0;
    }
```

- In `run_base`, replace `const int shape = 0;` by `const int shape = opt.relax_shape == 1 ? 1 : 0;`.

### B2. Build and checks

- **B-1, must hold:** as A-1, into `$O/b_default/`.
- **B-2, must hold:** as A-2, into `$O/b_am/`.
- B-3, record: `--aniso 1 --size-map --relax-shape own` on the coin and the seven bench shapes into `$O/b_own/`
  (tags `<shape>_am_own`). All eight should finish; a run that does not is reported by name with its last log lines,
  and the work goes on.
- B-4, record: `--relax-shape own` with no other switch on the coin and the seven bench shapes into `$O/b_alone/`
  (tags `<shape>_own`); `--size-map --relax-shape own` on the coin and the Chibi into `$O/b_m/` (tags `coin_m_own`,
  `chibi_m_own`).
- B-5, record: the coin and the Chibi with `--aniso 1 --size-map --relax-shape own --relax-rounds 50` and
  `--relax-rounds 500` into `$O/b_rounds/` (tags `coin_am_own_r50`, `coin_am_own_r500`, and the Chibi's).
- B-6, record: the time. Set `QUADRE_TIMING=1` for all runs of this order (as `step_b.sh` of last night did); from
  the `time:` part of the `field:` line, the `quads` seconds of `chibi_default` (A-1), `chibi_am` (A-2) and
  `chibi_am_own` (B-3), and the same three for the Goblin Armor (`goblin_default`, and `goblin_am_own`; the middle
  one from `$T2/on/goblin_am.log`).
- Copy the two sources into `$O/partB_src/`. Do not commit.

## Part C. `request`: each quad pulled to the rectangle the sizing asks for

### C1. `src/quadre_base.h`

- Directly after the closing brace of `relax_quads_on_surface`, add:

```cpp
// Section 15, candidate (c): per quad, the sides the sizing asks for at its centre (read from the working-mesh face
// nearest the centre, as the last map reads them), given to the quad's own two directions, and scaled once so that
// the request and the quads as extracted agree on average. Column 0 = the side along edge 0-1, column 1 = along 0-3.
inline metriko::MatXd relax_request(const metriko::MatXd& pos, const metriko::MatXi& idx, const metriko::MatXd& V, const metriko::MatXi& F,
                                    const metriko::MatXd& face_sizes) {
    using namespace metriko;
    MatXd cen(idx.rows(), 3);
    for (int q = 0; q < idx.rows(); ++q) cen.row(q) = (pos.row(idx(q, 0)) + pos.row(idx(q, 1)) + pos.row(idx(q, 2)) + pos.row(idx(q, 3))) / 4.0;
    igl::AABB<MatXd, 3> tree;
    tree.init(V, F);
    VecXd sqd; VecXi parent; MatXd closest;
    tree.squared_distance(V, F, cen, sqd, parent, closest);
    MatXd req(idx.rows(), 2);
    double log_sum = 0;
    long n = 0;
    for (int q = 0; q < idx.rows(); ++q) {
        const Row3d p0 = pos.row(idx(q, 0)), p1 = pos.row(idx(q, 1)), p2 = pos.row(idx(q, 2)), p3 = pos.row(idx(q, 3));
        const Row3d e1 = 0.5 * ((p1 - p0) + (p2 - p3)), e2 = 0.5 * ((p3 - p0) + (p2 - p1));
        const int f = parent(q);
        const Row3d d0 = face_sizes.block(f, 0, 1, 3), d1 = face_sizes.block(f, 3, 1, 3);
        const double h0 = face_sizes(f, 6), h1 = face_sizes(f, 7);
        const bool straight = std::abs(e1.dot(d0)) * std::abs(e2.dot(d1)) >= std::abs(e1.dot(d1)) * std::abs(e2.dot(d0));
        req(q, 0) = straight ? h0 : h1;
        req(q, 1) = straight ? h1 : h0;
        const double l1 = e1.norm(), l2 = e2.norm();
        if (l1 > 0 && l2 > 0 && req(q, 0) > 0 && req(q, 1) > 0) { log_sum += std::log(l1 / req(q, 0)) + std::log(l2 / req(q, 1)); n += 2; }
    }
    req *= n > 0 ? std::exp(log_sum / n) : 1.0;
    return req;
}
```

- In `relax_quads_on_surface`, in the loop that fills `src`, add one more branch after the `else if (shape == 1)`
  branch:

```cpp
        } else if (shape == 2 && request.rows() == idx.rows() && request(q, 0) > 0 && request(q, 1) > 0) {
            a = 0.5 * request(q, 0);
            b = 0.5 * request(q, 1);
        }
```

- In `run_base`, replace the two lines `const int shape = opt.relax_shape == 1 ? 1 : 0;` and `const MatXd request;`
  by exactly:

```cpp
        const int shape = (opt.relax_shape == 2 && face_sizes.rows() != hm->nF) ? 0 : opt.relax_shape;
        const MatXd request = shape == 2 ? relax_request(q_pos, q_idx, hm->pos, hm->idx, face_sizes) : MatXd();
```

  (`face_sizes` is the per-face table of step 2b, declared earlier in `run_base`; it has `hm->nF` rows when
  `--size-map` is on and none otherwise. If it is not in scope at this place, stop and report.)

### C2. Build and checks

- **C-1, must hold:** as A-1, into `$O/c_default/`.
- **C-2, must hold:** as A-2, into `$O/c_am/`.
- C-3, record: `coin_am_own` and `chibi_am_own` again into `$O/c_own/`; `cmp` against `$O/b_own/` (part C should
  not have changed `own`).
- C-4, record: `--aniso 1 --size-map --relax-shape request` on the coin and the seven bench shapes into `$O/c_req/`
  (tags `<shape>_am_req`).
- C-5, record: `$E/build/quadre_engine <coin input> /tmp/x.obj --count 5000 --calign --relax-shape request` (no
  `--size-map`): the exit code and the message.
- Copy the two sources into `$O/partC_src/`, and `git -C $E diff > $O/relax.patch`. Do not commit.

## Measurements (after part C; no engine runs)

1. The coin, by region: `/usr/bin/python3 $P/s12/coin_probe.py` on, in this order, `$T2/on/coin_default.obj`,
   `$T2/on/coin_am.obj`, `$T/a/coin_am_raw.obj`, `$O/a_rounds/coin_am_r5.obj`, `coin_am_r20.obj`, `coin_am_r50.obj`,
   `$O/b_own/coin_am_own.obj`, `$O/b_rounds/coin_am_own_r50.obj`, `coin_am_own_r500.obj`, `$O/c_req/coin_am_req.obj`,
   `$O/b_alone/coin_own.obj`, `$T2/on/coin_default_raw.obj`, `$O/b_m/coin_m_own.obj`, `$T2/on/coin_m_raw.obj`,
   `$P/steps12/coin/exoside/coin_exoside_q5000_symoff_ad50_ac1.obj`. Into `$O/coin_table.txt`.
2. Thin quads: `/usr/bin/python3 $P/aspect_probe.py <file> 0` on every OBJ under `$O/b_own/`, `$O/b_alone/`,
   `$O/b_m/`, `$O/b_rounds/`, `$O/c_req/`, and `$O/a_rounds/`, one line each with the file name in front. Into
   `$O/aspect_table.txt`.
3. The ruler, one shape at a time (Blender 5.2, about ten seconds a shape):
   `$T/tools/ruler.sh $O/ruler <shape> label=path ...` for the coin and the seven bench shapes, with these labels
   in this order, leaving out a label whose file does not exist:
   `today` = `$X/after/<shape>_default.obj` (coin: `$T2/on/coin_default.obj`);
   `own_alone` = `$O/b_alone/<shape>_own.obj`;
   `both_today` = `$T2/on/<shape>_am.obj` (studentB and bracket: `$T/a/<shape>_am.obj`);
   `both_raw` = `$T/a/<shape>_am_raw.obj`;
   `both_own` = `$O/b_own/<shape>_am_own.obj`;
   `both_request` = `$O/c_req/<shape>_am_req.obj`;
   `exoside` = for chibi `$H/work/bench/B01_chibi_exoside_q5000_symX_ad50_ac1.obj`, bucket
   `B02_bucket_exoside_q5000_symoff_ad50_ac1.obj`, firstsculpt `B06_firstsculpt_exoside_q5000_symoff_ad50_ac1.obj`,
   alientree `B07_alientree_exoside_q5000_symoff_ad50_ac1.obj`, bracket `B08_bracket_exoside_q5000_symX_ad50_ac1.obj`,
   coin `$P/steps12/coin/exoside/coin_exoside_q5000_symoff_ad50_ac1.obj`.
   Then `/usr/bin/python3 $T/tools/ruler_table.py $O/ruler coin chibi bucket firstsculpt alientree studentB bracket goblin > $O/ruler_table.txt`.
4. Pictures, one result per picture, Blender 5.2, from `/tmp`:
   `$H/tl.sh 300 $B -b --factory-startup --python $H/render.py -- $O/look/<tag> 1600 <views> "<tag>=<file>"`.
   Views `threeq,front` for `coin_am_own`, `coin_am_req`, `coin_own`, `bucket_am_own`, `firstsculpt_am_own`,
   `alientree_am_own`, `studentB_am_own`, `bracket_am_own`, `bracket_own`, `goblin_am_own`; views
   `threeq,front,head` for `chibi_am_own`, `chibi_am_req`, `chibi_own`. Do not judge them; Fable looks.

## Report

`$O/RELAX_REPORT.md`: what you changed (in your own words, short), the must-hold checks with their `cmp` lines, the
answer to A-3 per shape, the tables, `$O/relax_lines.txt`, the times of B-6, every run that did not finish, every
slip you fixed, and anything that surprised you. Numbers as measured; where a number is missing say so. Then stop.

## Do not

Commit, stash, reset or switch branches. Touch `external/`, the README, `tools/`, the add-on (`CADRE_REMESHER/quadre/`),
or anything in `$T` outside `$O`. Change a default. Run two engine jobs at once. Run Blender 5.3. Go on past a
failed must-hold check. Start anything that is not in this order (no steps 3 to 5, no bench, no corpus).
