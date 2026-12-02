# Work order: thin quads, steps 1 and 2 (for Opus 5.5; written by Fable, 2026-11-24 evening, iMac)

**Goal.** Give each of a quad's two directions its own size, set by how much the surface turns walking along that
direction, behind a new switch `--aniso A` that is off by default. Step 1 builds the direction-keeping bend (a tensor
per triangle), carries two new switches through to the pass and prints a comparison line; the RESULT does not change
yet, even with the switch on. Step 2 puts the sizes in. With the switch absent the engine's output stays byte for
byte what it is today, after each step.

The design is `/Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE/CADRE_REMESHER/QUADRE_ENGINE_THIN_QUADS_DESIGN_2026-11-10.md`.
Read sections 1, 2 and 12 (12 corrects 3.1 and 3.2; where they disagree, 12 wins). Then read, in
`src/quadre_base.h`, `sizing_field` (line 107 on) and lines 2353 to 2382, and in `src/quadre_engine_cli.cpp` the
function `base_pass` (line 139 on) and the lambda `base_in_child` (line 621 on).

You build, run and report numbers. Fable reads the diff, judges the pictures and commits. **You do not commit.**

Short names:

    E = /Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE/QUADRE_ENGINE
    C = /Users/davidbayus/Desktop/DR_BAYUS/SOFTWARE/CADRE_REMESHER
    H = $C/ab_harness
    K = $H/work/stage1_2026-11-10/controls        (ball.obj, lumpy_ball.obj, capsule.obj; read-only)
    I = $H/work/input                             (B01_chibi_ref_world.obj, B02_bucket_ref_world.obj, ...; read-only)
    X = $H/work/defaults_2026-11-24               (today's reference results in $X/after/; read-only; $X/run_lib.sh names the seven inputs)
    P = $H/work/thinquads_2026-11-24              (exists; aspect_probe.py is in it; read-only except T)
    T = $P/steps12                                (new; you make it; every output and script of yours goes here)
    B = /Applications/Blender.app/Contents/MacOS/Blender      (5.2.0 LTS; NOT "Blender 5.3.app")

## Before starting, all must hold (else stop and report)

- `scutil --get LocalHostName` prints `Davids-iMac`.
- `git -C $E log --oneline -1` starts `df1e9bc` and `git -C $E status --short` prints nothing.
- `pgrep -fl "quadre_engine|isotropic_remesh"` prints nothing.
- `$T` does not exist yet. `df -g /` shows 4 or more GB available.

## Rules

Scripts start with `export PATH=/usr/bin:/bin:/usr/sbin:/sbin:$PATH`. Absolute paths; `git -C $E ...`, never `cd`
into the repository for git. **One engine run at a time**, never two side by side. Every engine run goes through
this one function (it is `$X/run_lib.sh`'s, with the count as an argument), from the working directory `/tmp`:

    # run <dir> <tag> <input.obj> <count> [switches...]
    run() { d=$1; t=$2; in=$3; n=$4; shift 4; mkdir -p $T/$d; cd /tmp
      $H/tl.sh 300 $E/build/quadre_engine "$in" $T/$d/$t.obj --count $n --calign "$@" --json $T/$d/$t.json > $T/$d/$t.log 2>&1
      echo "$d/$t rc=$? $(grep -m1 '^result:' $T/$d/$t.log || echo NO_RESULT_LINE)" >> $T/progress.txt; }

Build: `source $E/tools/env.sh; cmake --build $E/build --target quadre_engine`. The only files you may edit outside
`$T` are `$E/src/quadre_base.h` and `$E/src/quadre_engine_cli.cpp`. Things this order leans on, checked on today's
build by Fable: the pass runs in a child process whose own log is deleted when it succeeds, so anything the pass
wants in the main log must travel through the `.txt` file the child writes and be printed by the parent, as the
`sizing:` line does (cli lines 190 and 648 to 663); the field's four vectors per triangle are unit length when
`compute_extrinsic_field` returns them; vector 2 is the opposite of vector 0 and vector 3 of vector 1 (metriko
`face_rosy_field.h` line 102); `hm` is scaled so one quad edge is 1.

## Step A. Today's answers, before any edit (today's binary)

A1. The seven reference shapes, default switches, count 5000, into `$T/before/` with the tag `<shape>_default`
(shapes and inputs as in `$X/run_lib.sh`: chibi, bucket, firstsculpt, alientree, studentB, bracket, goblin). Each
OBJ must be byte-identical (`cmp`) to `$X/after/<shape>_default.obj`. **Must hold; if any differs, stop and report.**

A2. Make the coin (step B below), then into `$T/before/`, count 5000, default switches: `ball_default`,
`lumpy_ball_default`, `capsule_default`, `coin_default`. Each must end with a `result:` line. If the coin does not,
quote the last 20 lines of its log and stop.

## Step B. The new control: a coin with rounded rims

Save this as `$T/make_coin.py` and run `$B -b --factory-startup --python $T/make_coin.py -- $T/coin`:

```python
"""make_coin.py: the rounded coin control (thin-quads design note, section 12.5).
blender -b --factory-startup --python make_coin.py -- <out_dir>
A short cylinder, radius 1, height 0.5, both rims rounded at radius 0.07, built as a surface of revolution:
256 steps around, even steps along the profile, 16 steps across each rounding, one fan at each centre."""
import bpy, bmesh, sys, os, math
out = sys.argv[sys.argv.index('--') + 1]
os.makedirs(out, exist_ok=True)
R, Hh, rho, N = 1.0, 0.25, 0.07, 256
nflat, nwall, narc = 38, 15, 16
prof = []                                     # (radius, z), from just off the top centre, outwards, down, back to the bottom centre
for i in range(1, nflat + 1): prof.append(((R - rho) * i / nflat, Hh))
for i in range(1, narc + 1):
    a = (math.pi / 2) * i / narc
    prof.append((R - rho + rho * math.sin(a), Hh - rho + rho * math.cos(a)))
for i in range(1, nwall + 1): prof.append((R, (Hh - rho) - 2 * (Hh - rho) * i / nwall))
for i in range(1, narc + 1):
    a = (math.pi / 2) * i / narc
    prof.append((R - rho + rho * math.cos(a), -(Hh - rho) - rho * math.sin(a)))
for i in range(1, nflat): prof.append(((R - rho) * (nflat - i) / nflat, -Hh))
bpy.ops.wm.read_factory_settings(use_empty=True)
bm = bmesh.new()
top = bm.verts.new((0, 0, Hh)); bot = bm.verts.new((0, 0, -Hh))
rings = [[bm.verts.new((r * math.cos(2 * math.pi * k / N), r * math.sin(2 * math.pi * k / N), z)) for k in range(N)] for (r, z) in prof]
for k in range(N):
    k2 = (k + 1) % N
    bm.faces.new((top, rings[0][k], rings[0][k2]))
    for a, b in zip(rings[:-1], rings[1:]):
        bm.faces.new((a[k], b[k], b[k2], a[k2]))
    bm.faces.new((bot, rings[-1][k2], rings[-1][k]))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
me = bpy.data.meshes.new('coin'); bm.to_mesh(me); bm.free()
ob = bpy.data.objects.new('coin', me); bpy.context.scene.collection.objects.link(ob)
bpy.context.view_layer.objects.active = ob; ob.select_set(True)
bpy.ops.object.modifier_add(type='TRIANGULATE')
bpy.ops.wm.obj_export(filepath=os.path.join(out, 'coin.obj'), export_selected_objects=True, export_materials=False,
                      export_uv=False, export_normals=False, apply_modifiers=True, forward_axis='Y', up_axis='Z')
bm2 = bmesh.new(); bm2.from_mesh(me)
print('COIN verts', len(bm2.verts), 'faces', len(bm2.faces), 'open edges', sum(1 for e in bm2.edges if len(e.link_faces) != 2),
      'volume', round(bm2.calc_volume(), 4))
bm2.free()
```

Then `$B -b --factory-startup --python $K/obj2blend.py -- $T/coin/coin.obj $T/coin/coin.blend`.
Must hold: the `COIN` line shows `open edges 0` and a positive volume between 1.5 and 1.6. If the script does not
run as written you may fix a plain slip and must say what you changed.

Exoside's own answer on the coin (the reference; same call as the 11-10 controls):

    mkdir -p $T/coin/exoside
    $H/tl.sh 400 $B -b --factory-startup --python $H/run_exoside.py -- $T/coin/coin.blend $T/coin/exoside coin 5000: > $T/coin/exoside/_log_coin.txt 2>&1

Record the `AB OK` or `AB FAIL` line. A failure here is reported, it does not stop the order.

## Step 1. The tensor, the switches, the comparison line (results unchanged)

### 1a. `src/quadre_base.h`

In `struct BaseOptions`, after the `count_target` member:

```cpp
    // Thin quads (2026-11-24; CADRE_REMESHER/QUADRE_ENGINE_THIN_QUADS_DESIGN_2026-11-10.md, sections 3 and 12): one
    // quad size per direction. aniso 0 = off (today's one size, untouched code path); 1 = each side of a quad sized by
    // the bend met walking along it; between, a geometric blend with today's size. aniso_b0 = the bend (degrees over
    // one quad edge) above which a side starts to shrink, Exoside's measured per-direction threshold (9.3; size_b0's 20
    // was the same rule made to fit square quads).
    double aniso = 0.0;
    double aniso_b0 = 10.0;
```

In `struct BaseResult`, as the LAST member (after the line with the four feature counts; NOT beside `size_stats`:
`run_base` fills the struct's first seven members by position at line 2713, so a member put in the middle would
shift them):

```cpp
    std::string aniso_stats;   // thin quads: one line about the per-direction sizes (empty when aniso is off)
```

Directly after the closing brace of `sizing_field` (before the comment that starts `// Step C3 (2026-11-06): metriko's
principal matching`), add these two functions exactly:

```cpp
// Thin quads, step 1 (2026-11-24; design note sections 3.1 and 12): the bend kept as a direction. Per face the same
// edge tensor as sizing_field (half the fold angle x edge length x edge direction, over the face's area), its two
// eigenvalues made positive (a ridge and a valley both count as a bend, as sizing_field's larger |eigenvalue| does),
// written in space through the face's own axes (six numbers: xx, xy, xz, yy, yz, zz) and diffused with
// sizing_field's own matrix. The tensor is built from the directions of the FOLD EDGES, so it reads across: see
// bend_along. one_size (optional): sizing_field's own number, the larger eigenvalue per face diffused as one number,
// for the log's comparison.
inline metriko::MatXd bend_tensor_field(const metriko::Hmesh& hm, double smooth_t, metriko::VecXd* one_size = nullptr) {
    using namespace metriko;
    const int nF = hm.nF;
    MatXd S(nF, 6);
    VecXd larger(nF);
    for (Face f: hm.faces) {
        double txx = 0, txy = 0, tyy = 0;
        for (Half h: f.adjHalfs()) {
            if (h.twin().isBoundary()) continue;
            const double w = 0.5 * h.darg() * h.len();
            const double tx = std::cos(h.farg()), ty = std::sin(h.farg());
            txx += w * tx * tx; txy += w * tx * ty; tyy += w * ty * ty;
        }
        const double a = std::max(f.area(), 1e-12);
        Eigen::Matrix2d T;
        T << txx / a, txy / a, txy / a, tyy / a;
        const Eigen::SelfAdjointEigenSolver<Eigen::Matrix2d> es(T);
        const Eigen::Vector2d lam = es.eigenvalues().cwiseAbs();
        const Eigen::Matrix2d P = es.eigenvectors() * lam.asDiagonal() * es.eigenvectors().transpose();
        larger(f.id) = lam.maxCoeff();
        const Eigen::Vector3d X = f.basisX().transpose(), Y = f.basisY().transpose();
        const Eigen::Matrix3d M3 = P(0, 0) * X * X.transpose() + P(0, 1) * (X * Y.transpose() + Y * X.transpose()) + P(1, 1) * Y * Y.transpose();
        S.row(f.id) << M3(0, 0), M3(0, 1), M3(0, 2), M3(1, 1), M3(1, 2), M3(2, 2);
    }
    if (smooth_t > 0) {
        std::vector<Eigen::Triplet<double>> T;
        for (auto e: hm.edges) {
            if (e.isBoundary()) continue;
            const int f0 = e.face0().id, f1 = e.face1().id;
            T.emplace_back(f0, f0, 1); T.emplace_back(f1, f1, 1); T.emplace_back(f0, f1, -1); T.emplace_back(f1, f0, -1);
        }
        SprsD L(nF, nF);
        L.setFromTriplets(T.begin(), T.end());
        SprsD M(nF, nF);
        M = hm.faceArea.asDiagonal();
        SprsD A = M + (smooth_t * hm.faceArea.mean()) * L;
        Eigen::SimplicialLDLT<SprsD> ldlt;
        ldlt.compute(A);
        if (ldlt.info() == Eigen::Success) {
            for (int k = 0; k < 6; ++k) S.col(k) = ldlt.solve(VecXd(M * S.col(k)));
            larger = ldlt.solve(VecXd(M * larger));
        }
    }
    if (one_size) *one_size = larger;
    return S;
}

// The turn of the surface (radians over one quad edge) met walking along the unit direction d on face i with normal
// n. The tensor holds the fold edges' directions, so it is read across the walk: w = n x d. On a cylinder the folds
// run along the axis and the surface turns walking around it (measured 2026-11-24 on the capsule control: the
// tensor read along the axis 2.003, around 0.003, for a true turn of 2.000 walking around).
inline double bend_along(const metriko::MatXd& S, int i, const metriko::Row3d& n, const metriko::Row3d& d) {
    const metriko::Row3d w = n.cross(d);
    return std::max(0.0, S(i, 0) * w(0) * w(0) + S(i, 3) * w(1) * w(1) + S(i, 5) * w(2) * w(2)
                         + 2.0 * (S(i, 1) * w(0) * w(1) + S(i, 2) * w(0) * w(2) + S(i, 4) * w(1) * w(2)));
}
```

In `run_base`: change `std::string size_stats;` (line 2363) to `std::string size_stats, aniso_stats;`. Directly
after the closing brace of the block `if (opt.adaptivity > 0) { ... }` (the place the step 0 probe sat), before
`std::string layout_stats_prefix;`, add exactly:

```cpp
    // Thin quads, step 1: the tensor and its comparison with sizing_field's one number. The sizes are not used yet.
    if (opt.adaptivity > 0 && opt.aniso > 0) {
        VecXd one;
        const MatXd S = bend_tensor_field(*hm, opt.size_smooth, &one);
        std::vector<double> ratio;
        double pair = 0;
        for (int i = 0; i < hm->nF; ++i) {
            const Row3d n = hm->faceNormal.row(i);
            const Row3d d0 = Row3d(extf.block(i, 0, 1, 3)).normalized(), d1 = Row3d(extf.block(i, 3, 1, 3)).normalized();
            pair = std::max({pair, (d0 + Row3d(extf.block(i, 6, 1, 3)).normalized()).norm(), (d1 + Row3d(extf.block(i, 9, 1, 3)).normalized()).norm()});
            if (one(i) * 180.0 / PI > 5.0) ratio.push_back(std::max(bend_along(S, i, n, d0), bend_along(S, i, n, d1)) / one(i));
        }
        auto q = [&](double p) { if (ratio.empty()) return 0.0; const size_t k = static_cast<size_t>(p * (ratio.size() - 1)); std::nth_element(ratio.begin(), ratio.begin() + k, ratio.end()); return ratio[k]; };
        aniso_stats = std::format("aniso: A {:.2f}, b0 {:.0f} deg, step 1 (sizes not used yet); the larger bend along the field's two directions against the one-size bend on the {} faces over 5 deg: median {:.2f}, lowest tenth {:.2f}, highest tenth {:.2f}; opposite field vectors differ by at most {:.1e}",
                                  opt.aniso, opt.aniso_b0, ratio.size(), q(0.5), q(0.1), q(0.9), pair);
    }
```

Where `BaseResult res{...}` is built at the end of `run_base` (line 2713), add the line
`res.aniso_stats = std::move(aniso_stats);` directly after it (outside the `if (!opt.feature_edges.empty())` block
that follows). The `BaseResult res{...}` line itself does not change.

### 1b. `src/quadre_engine_cli.cpp`

- `base_pass`: two more arguments, `const double aniso = argc > 23 ? std::atof(argv[23]) : 0.0;` and
  `const double aniso_b0 = argc > 24 ? std::atof(argv[24]) : 10.0;`, set on `opt` beside `opt.count_target`. The
  `.txt` the child writes gets one more line AT THE END, after the line with the four feature counts:
  `<< st.aniso_stats << "\n"`.
- `main`: `double aniso = 0.0, aniso_b0 = 10.0;` beside the other sizing numbers; `--aniso A` (clamped to 0 to 1)
  and `--aniso-b0 D` (must be over 0, else usage) in the argument loop, in the style of `--adaptive` and `--size-b0`.
- `base_in_child`: append `std::format("{:g}", aniso), std::format("{:g}", aniso_b0)` as the last two arguments of
  the `run_capped` list (after the count target). After `std::getline(fi, feature_counts);` read one more line,
  `aniso_stats`, and print it where the `size_stats` line is printed, right after it, if it is not empty (the line
  already starts with `aniso:`, so print it as it is, like `size_stats`).
- `usage()`: two lines, in the style of the neighbours, after the `--form` lines:
  `--aniso A` = "one quad size per direction: each side of a quad sized by the bend met walking along it; 0 = off (the default), 1 = full, between = a blend with today's one size (needs --adaptive above 0)" and
  `--aniso-b0 D` = "the bend, in degrees over one quad edge, above which a side starts to shrink with --aniso (default 10, Exoside's measured per-direction rule)".
- The JSON report: after `"form_fell_back": {},` add ` "aniso": {}, "aniso_b0": {},` on the same line of the format
  string and `aniso, aniso_b0` in the matching place of the argument list.

Nothing else changes. No default changes. The fallback chain is not touched: every attempt of a run gets the same
`aniso` (when a fallback sets `adaptivity` to 0 the per-direction block is skipped with it).

### 1c. Build and checks for step 1

Build. No new warnings from the new code (the two libigl `polar_svd` warnings are old). A plain slip (a type, a
missing include such as `<Eigen/Eigenvalues>`) you may fix and must report; anything else, stop.

- **S1-1, must hold:** with no `--aniso`, into `$T/s1_absent/`: chibi, bucket, bracket, goblin at 5000, default
  switches, each OBJ byte-identical to `$T/before/<shape>_default.obj`.
- **S1-2, must hold:** with `--aniso 1`, into `$T/s1_on/`: chibi and bucket (5000), coin, capsule, ball, lumpy_ball
  (5000). Each OBJ byte-identical to its `$T/before/..._default.obj` twin (step 1 does not use the sizes), and each
  log has at least one line that starts with `aniso:` (one is printed for every pass that succeeds). If the line is
  missing, the plumbing has a slip: find it, fix it, say what it was.
- **Record** (do not judge): the six `aniso:` lines in full.
- Copy `$E/src/quadre_base.h` and `$E/src/quadre_engine_cli.cpp` into `$T/step1_src/`, and save
  `git -C $E diff > $T/step1.patch`. Do not commit.

## Step 2. The sizes

### 2a. `src/quadre_base.h`, `run_base` only

Replace the whole sizing block and the step 1 block after it, that is everything from the line
`if (opt.adaptivity > 0) {` (2364) down to the closing brace of the step 1 block, with exactly this:

```cpp
    if (opt.adaptivity > 0) {
        VecXd h = sizing_field(*hm, opt.adaptivity, opt.size_smooth, opt.gradation, opt.size_b0, size_stats);
        double inv_mean = 0, inv2_area = 0, area = 0;
        if (opt.aniso > 0) {
            // Thin quads, step 2 (design note 12.4): one size per direction. The side of a quad along a field direction
            // d is sized by the turn of the surface walking along d (bend_along), by Exoside's rule with its own
            // per-direction threshold, blended with today's one size by A. Vectors 0 and 2 are one direction and its
            // opposite, 1 and 3 the other. The count: a quad's area is the product of its two sides.
            VecXd one;
            const MatXd S = bend_tensor_field(*hm, opt.size_smooth, &one);
            const double A = std::min(opt.aniso, 1.0), a2 = 2.0 * opt.adaptivity;
            std::vector<double> ratio;
            double pair = 0, iso_inv2_area = 0, most = 1, shortest = 1;
            long over15 = 0, over2 = 0;
            for (int i = 0; i < hm->nF; ++i) {
                const Row3d n = hm->faceNormal.row(i);
                const Row3d d0 = extf.block(i, 0, 1, 3), d1 = extf.block(i, 3, 1, 3);
                pair = std::max({pair, (d0 + Row3d(extf.block(i, 6, 1, 3))).norm(), (d1 + Row3d(extf.block(i, 9, 1, 3))).norm()});
                const double b[2] = {bend_along(S, i, n, d0), bend_along(S, i, n, d1)};
                if (one(i) * 180.0 / PI > 5.0) ratio.push_back(std::max(b[0], b[1]) / one(i));
                double hd[2];
                for (int j = 0; j < 2; ++j) {
                    const double b_deg = b[j] * 180.0 / PI;
                    const double l = b_deg > opt.aniso_b0 ? std::sqrt(opt.aniso_b0 / b_deg) : 1.0;
                    hd[j] = std::pow(h(i), 1.0 - A) * std::pow(l, a2 * A);
                }
                extf.block(i, 0, 1, 3) /= hd[0]; extf.block(i, 6, 1, 3) /= hd[0];
                extf.block(i, 3, 1, 3) /= hd[1]; extf.block(i, 9, 1, 3) /= hd[1];
                inv_mean += 0.5 * (1.0 / hd[0] + 1.0 / hd[1]);
                inv2_area += hm->faceArea(i) / (hd[0] * hd[1]);
                iso_inv2_area += hm->faceArea(i) / (h(i) * h(i));
                area += hm->faceArea(i);
                const double r = std::max(hd[0], hd[1]) / std::min(hd[0], hd[1]);
                if (r > 1.5) ++over15;
                if (r > 2.0) ++over2;
                most = std::max(most, r);
                shortest = std::min({shortest, hd[0], hd[1]});
            }
            auto q = [&](double p) { if (ratio.empty()) return 0.0; const size_t k = static_cast<size_t>(p * (ratio.size() - 1)); std::nth_element(ratio.begin(), ratio.begin() + k, ratio.end()); return ratio[k]; };
            aniso_stats = std::format("aniso: A {:.2f}, b0 {:.0f} deg; the two sides differ by more than 1.5 on {} of {} faces ({:.1f} %), by more than 2 on {} ({:.1f} %), most {:.2f}; shortest side {:.2f} of the nominal quad; curves would add {:.0f} % quads (with one size for both sides: {:.0f} %); the larger bend along the field's two directions against the one-size bend on the {} faces over 5 deg: median {:.2f}, lowest tenth {:.2f}; opposite field vectors differ by at most {:.1e}",
                                      opt.aniso, opt.aniso_b0, over15, hm->nF, 100.0 * over15 / hm->nF, over2, 100.0 * over2 / hm->nF, most, shortest,
                                      100.0 * (inv2_area / area - 1.0), 100.0 * (iso_inv2_area / area - 1.0), ratio.size(), q(0.5), q(0.1), pair);
        } else {
            for (int i = 0; i < hm->nF; ++i) {
                extf.row(i) /= h(i);
                inv_mean += 1.0 / h(i);
                inv2_area += hm->faceArea(i) / (h(i) * h(i));
                area += hm->faceArea(i);
            }
        }
        inv_mean /= hm->nF;
        count_factor = inv2_area / area;   // the quads the curves add when flat areas keep the nominal quad
        grid = scale * inv_mean;
        if (!opt.adapt_count) { grid *= std::sqrt(count_factor); count_factor = 1.0; }
    }
```

The `else` branch is today's loop, character for character; keep it so. Nothing else in the file changes in step 2.
`src/quadre_engine_cli.cpp` does not change in step 2.

### 2b. Build and checks for step 2

- **S2-1, must hold:** with no `--aniso`, into `$T/s2_absent/`: all seven reference shapes at 5000, each OBJ
  byte-identical to `$T/before/<shape>_default.obj`. Plus `chibi_aniso0` with `--aniso 0` spelled out:
  byte-identical to `$T/before/chibi_default.obj`.
- **S2-2, the runs (record; nothing here is a pass mark).** Into `$T/s2_on/`, one at a time, count 5000:

  | tag | input | switches |
  |---|---|---|
  | coin_a1 | coin | `--aniso 1` |
  | coin_a05 | coin | `--aniso 0.5` |
  | coin_a1_b20 | coin | `--aniso 1 --aniso-b0 20` |
  | lumpy_ball_a1 | lumpy_ball | `--aniso 1` |
  | ball_a1 | ball | `--aniso 1` |
  | capsule_a1 | capsule | `--aniso 1` |
  | chibi_a1 | chibi | `--aniso 1` |
  | chibi_a05 | chibi | `--aniso 0.5` |
  | chibi_a1_b20 | chibi | `--aniso 1 --aniso-b0 20` |
  | bucket_a1 | bucket | `--aniso 1` |

  For each: the `result:` line, the `aniso:` line, the `sizing:` line, every `count:` line, every line that starts
  `form:`, `features:`, `sizing: the quad layout failed` or `field: the curvature-aligned field failed`, and the
  seconds. A run that ends without a `result:` line is a finding: quote the last 15 lines of its log and of any
  `*.base.failed*.log` beside it, and go on to the next run. For ball_a1 and capsule_a1 also say whether the OBJ is
  byte-identical to its `before` twin (expected, not required).
- **The aspect table.** `/usr/bin/python3 $P/aspect_probe.py <result.obj> 0` on every OBJ in `$T/before/` (the four
  controls, chibi, bucket), every OBJ in `$T/s2_on/`, and Exoside's results `$T/coin/exoside/coin_exoside_*.obj`,
  `$K/exoside/ball_exoside_q5000_symoff_ad50_ac1.obj`, the same for `capsule` and `lumpy_ball`, and
  `$H/work/bench/B01_chibi_exoside_q5000_symX_ad50_ac1.obj`, `$H/work/bench/B02_bucket_exoside_q5000_symoff_ad50_ac1.obj`.
  One row each, with the file's name in front, saved as `$T/aspect_table.txt`. (With k = 0 the slope column prints
  `-`; the columns that matter are quads, poles, ar_med, ar_p90, ar_p99, ar>2.)
- Copy the two source files into `$T/step2_src/`, save `git -C $E diff > $T/step12.patch`. Do not commit. Leave the
  working tree as it is after step 2 (changed, uncommitted) and the build as built.

## Step 3 of this order: renders (one mesh per image; Fable judges them)

    $H/tl.sh 300 $B -b --factory-startup --python $H/render.py -- $T/look/<tag> 1600 <views> "<tag>=<file.obj>"

- views `threeq,front,top`: `coin_default` (from `$T/before/`), `coin_a1`, `coin_a05`, `coin_a1_b20`, and Exoside's
  coin as `coin_exoside`.
- views `threeq,front,head`: `chibi_default`, `chibi_a1`, `chibi_a05`, `chibi_a1_b20`, and
  `chibi_exoside` = `$H/work/bench/B01_chibi_exoside_q5000_symX_ad50_ac1.obj`.
- views `threeq,front`: `lumpy_ball_default`, `lumpy_ball_a1`, `bucket_default`, `bucket_a1`.

Pole dots stay on. Skip any that has no OBJ. No crops, no montage. If a view name is refused, read the top of
`$H/render.py` and use the nearest it offers; say which.

## Report

Your final message, also saved as `$T/STEPS12_REPORT.md`: the before-starting checks; step A's seven `cmp` results;
the `COIN` line and the Exoside line; for step 1 the diff summary (files, lines added and removed), anything that
differs from this order by a character and why, the build's last lines, S1-1 and S1-2 results, the six step 1
`aniso:` lines; for step 2 the same, S2-1's eight `cmp` results, the S2-2 table with the lines asked for,
`aspect_table.txt` in full; the render files written; surprises in plain words; what you verified by running
against what you inferred; what you did not do. No em dashes. Do not say whether the result is good.

## Do not

Commit, stash, or reset. Touch `sizing_field`, the fallback chain, any default, any other source file, the
submodules, the README, the harness scripts, `$X`, `$K` or `$P` outside `$T`. Change a formula, a threshold or the
code blocks above beyond a plain slip. Try a second idea if a number disappoints. Run two engine runs at once. Run
Blender 5.3. Install, delete or move anything. Use `/Volumes/BAYUS25_26`.

## Stop and report at once if

A before-starting check fails; step A1 fails; the coin's own checks fail; the build fails for a reason that is not
a plain slip; S1-1, S1-2 or S2-1 fails and one honest look does not find a plain slip in what you typed (then put
nothing back: leave the tree as it is, save the diff as `$T/stopped.patch`, and say exactly which check failed and
by how much). A failing S2-2 run is NOT a stop.
