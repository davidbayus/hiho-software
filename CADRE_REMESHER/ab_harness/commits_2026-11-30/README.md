# Quadre 0.4.13: two commits, one a change, for the LAPTOP to make (2026-11-30, rewritten 2:35 PM)

Built and tested on the iMac, which cannot commit SOFTWARE (its `.git` is missing most objects). The working tree
is the ground truth: `quadre/` is at 0.4.13 (the day's THIRD build) and the zip is built (sha256 starts 22f448e4).
Notes: `QUADRE_v0.4.13_NOTES_2026-11-30.md` (section 9 first).

The two changes:
1. **"Fit for Subdivision"**: a checkbox, off by default (`change_1_fit_for_subdivision.patch`; design
   `QUADRE_FIT_FOR_SUBDIVISION_DESIGN_2026-11-30.md`). It carries the version bump to 0.4.13.
2. **Ordinary sculpts go back to 0.4.7's simplify path**
   (`change_2_ordinary_sculpts_on_the_0_4_7_simplify_path.patch`; design
   `QUADRE_0413_SIMPLIFY_PATH_DESIGN_2026-11-30.md`). This one repairs a fault that 0.4.8 to 0.4.12 carry
   (the class Chibi's face deformed at 1,500 quads), so **0.4.11 and 0.4.12 must never be handed out**.

**0.4.11 and 0.4.12 are not committed yet either** (kits `ab_harness/commits_2026-11-06/README.md` and
`ab_harness/commits_2026-11-09/README.md`; the 11-09 kit expects the tree at 0.4.12). So do all of it in one go,
from `CADRE_REMESHER/`, after `git -C SOFTWARE reset` and the iCloud checks of the 11-09 handoff
(`grep version quadre/blender_manifest.toml` must say 0.4.13 before you start):

    K=ab_harness/commits_2026-11-30
    # 1. take the tree back to 0.4.12: the two changes reversed, last first
    patch -p1 -R -s < $K/change_2_ordinary_sculpts_on_the_0_4_7_simplify_path.patch
    patch -p1 -R -s < $K/change_1_fit_for_subdivision.patch
    grep version quadre/blender_manifest.toml        # must now say 0.4.12
    for f in relax.py operator.py props.py ui.py __init__.py blender_manifest.toml; do cmp quadre/$f $K/before/$f; done   # must print nothing

    # 2. the 11-09 kit exactly as its own README says (it steps back to 0.4.11, runs the 11-06 kit, and comes
    #    forward to 0.4.12 one commit a change). Skip this step if 0.4.12 is already committed.

    # 3. the two changes forward, one commit each, then the docs
    patch -p1 -s < $K/change_1_fit_for_subdivision.patch
    git add quadre/relax.py quadre/operator.py quadre/props.py quadre/ui.py quadre/__init__.py quadre/blender_manifest.toml
    git commit -m "Quadre 0.4.13: Fit for Subdivision, a checkbox (off by default) that places the points for the subdivided surface (one change, 2026-11-30)"
    patch -p1 -s < $K/change_2_ordinary_sculpts_on_the_0_4_7_simplify_path.patch
    git add quadre/operator.py
    git commit -m "Quadre 0.4.13: only thin shells are collapsed, other dense shapes take 0.4.7's voxel passes again; box off gives 0.4.7's quads (one change, 2026-11-30)"
    git add QUADRE_FIT_FOR_SUBDIVISION_DESIGN_2026-11-30.md QUADRE_0413_SIMPLIFY_PATH_DESIGN_2026-11-30.md QUADRE_0413_WORK_ORDER_2026-11-30.md QUADRE_0413_WORK_ORDER_2_2026-11-30.md QUADRE_0413_WORK_ORDER_3_2026-11-30.md QUADRE_v0.4.13_NOTES_2026-11-30.md ab_harness/commits_2026-11-30
    git commit -m "Quadre: 0.4.13 designs, work orders, notes and the commit kit (2026-11-30, docs)"
    git status --short quadre/                      # must print nothing: the tree is back at 0.4.13, byte for byte

Each commit message ends with "Co-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>".

`patch` leaves no `.orig` files when a patch applies cleanly; if one appears, stop and look. The round trip was
verified on the iMac on a copy of the built zip's files: change 2 reversed gives the day's second build, then
change 1 reversed gives the 0.4.12 zip's files byte for byte, and both replayed give the tree.

Records only, do NOT apply: `change_fit_for_subdivision_0_4_13.patch` (both changes in one, the whole of 0.4.13
against 0.4.12), `..._first_build_box_ticked.patch`, `..._second_build_0412_path.patch` (the same as change 1),
`change_fit_for_subdivision_0_4_13.diff`, `work_order_3_only.diff`, `operator_before_work_order_3.py`.

Not for git (ignored by pattern, disk only): `ab_harness/work/fitaddon_2026-11-30/` (the gate tools, results and
pictures), `AB_2026-11-30/`, every `*.zip`. The repository is PUBLIC: the docs above name shapes by code only; scan
them for a student's real name before the push, as always.

## The tests (so the laptop can rerun them; nothing is installed, factory settings, source imported by path)

All in `ab_harness/work/fitaddon_2026-11-30/` (it syncs by iCloud; check the files are local first). Scratch folder
`S` = any empty folder outside the project; unzip `quadre-v0.4.12.zip` flat into `$S/q0412/quadre/` and
`quadre-v0.4.7.zip` into `$S/q047/quadre/`; the suite inputs go to `$S/abw/input/` by the harness README's
"Set up the inputs once" with `work` replaced by `$S/abw`.

    /bin/bash gates.sh $S runs q047     # Quadre 0.4.7 over the 15 gate runs (what box off must equal)
    /bin/bash gates.sh $S runs zip      # the 0.4.12 zip, never posted (what the armor must equal)
    /bin/bash gates.sh $S runs off      # the tree, box off          (lanes may run side by side, three at most)
    /bin/bash gates.sh $S runs on       # the tree, box on
    /bin/bash gates3.sh $S sweep off    # the class Chibi with X at ten counts from 500 to 3,000; then: sweep on
    /bin/bash gates3.sh $S low q047     # four other sculpts at 1,500 and 2,500; then: low off, low on
    /bin/bash gates3.sh $S check47      # box off = 0.4.7 byte for byte, per gate shape     -> gates/CHECK47.txt
    /bin/bash gates3.sh $S check3       # the sweep and the low counts against 0.4.7         -> gates/CHECK3.txt
                                        #   (the kept 0.4.7 sweep files are in scratch_kept/sweep_results/)
    /bin/bash gates.sh $S check         # borders, mirror, folded quads; the armor = 0.4.12  -> gates/CHECKS.txt
    /bin/bash gates.sh $S measure       # David's subdivision test                           -> gates/MEASURE.txt
    /bin/bash gates.sh $S math          # the symmetry math on a made shape                  -> gates/MATH.txt
    /bin/bash pics3.sh                  # THE FACES at every count, as pictures: read them   -> pics/REBUILD_*.png

Run every script with `/bin/bash` (zsh does not split `$VAR` into words), and never from a folder that holds an
`operator.py`. The class files in `SJSU_ALL/ART102_FA26/` may be iCloud-only: `brctl download <file>` first.
