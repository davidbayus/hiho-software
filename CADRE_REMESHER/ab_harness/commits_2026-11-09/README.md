# Quadre 0.4.12: one commit per change, for the LAPTOP to make (2026-11-09)

Five fixes from the 11-09 code audit, built and tested on the iMac, which cannot commit SOFTWARE (its `.git` is
missing most objects). The working tree is the ground truth: `quadre/` is at 0.4.12 and the zip is built. Notes:
`QUADRE_v0.4.12_NOTES_2026-11-09.md`.

0.4.11 is not committed yet either, and its kit (`ab_harness/commits_2026-11-06/README.md`) expects the tree at
0.4.11. So do both in one go, from `CADRE_REMESHER/`, after `git -C SOFTWARE reset` and the iCloud checks in the
11-09 handoff (`grep version quadre/blender_manifest.toml` must say 0.4.12 before you start):

    K=ab_harness/commits_2026-11-09
    # 1. take the tree back to 0.4.11: the six patches reversed, last first
    for p in 6_version_0_4_12 5_small_shapes_symmetry 4_plain_temp_names 3_symmetry_own_axes 2_world_placement 1_cancel_on_file_open; do
        patch -p1 -R -s < $K/change_$p.patch || break
    done
    grep version quadre/blender_manifest.toml        # must now say 0.4.11

    # 2. the 0.4.11 kit, exactly as its own README says (skip this step if 0.4.11 is already committed)

    # 3. the five changes forward, one commit each, then the version
    patch -p1 -s < $K/change_1_cancel_on_file_open.patch
    git add quadre/operator.py
    git commit -m "Quadre: opening another file during a cleanup no longer leaves the button dead (cancel, one change, 2026-11-09)"
    patch -p1 -s < $K/change_2_world_placement.patch
    git add quadre/operator.py
    git commit -m "Quadre: a parented shape's result lands on the original (world matrix, one change, 2026-11-09)"
    patch -p1 -s < $K/change_3_symmetry_own_axes.patch
    git add quadre/operator.py
    git commit -m "Quadre: symmetry follows the shape's own axes, the turn stays on the object (one change, 2026-11-09)"
    patch -p1 -s < $K/change_4_plain_temp_names.patch
    git add quadre/operator.py quadre/stages.py quadre/lib/__init__.py
    git commit -m "Quadre: the engine's temp file gets a plain fixed name, Windows short names for accented folders (one change, 2026-11-09)"
    patch -p1 -s < $K/change_5_small_shapes_symmetry.patch
    git add quadre/operator.py quadre/relax.py quadre/util/bisect.py
    git commit -m "Quadre: the symmetry step's distances shrink with the shape, small shapes keep a clean seam (one change, 2026-11-09)"
    patch -p1 -s < $K/change_6_version_0_4_12.patch
    git add quadre/__init__.py quadre/blender_manifest.toml
    git commit -m "Quadre 0.4.12 (version, 2026-11-09)"
    git add QUADRE_v0.4.12_NOTES_2026-11-09.md ab_harness/commits_2026-11-09
    git commit -m "Quadre: 0.4.12 notes, the commit kit and its tests (2026-11-09, docs)"
    git status --short quadre/                      # must print nothing: the tree is back at 0.4.12, byte for byte

Each commit message ends with "Co-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>".

The round trip was verified on the iMac on a copy: the six patches reversed give the 0.4.11 zip's files byte for
byte, and replayed forward they reproduce the tree after each change. `patch` leaves no `.orig` files when a
patch applies cleanly; if one appears, stop and look.

## The tests (so the laptop can rerun them; nothing is installed, factory settings, source imported by path)

    B=/Applications/Blender.app/Contents/MacOS/Blender
    # per change: T1 parented and transformed objects, T2 turned objects with symmetry, T3 and T3u the size sweep, T8 names
    $B -b --factory-startup --python ab_harness/commits_2026-11-09/fix_tests.py -- "$PWD" T1 T2 T3 T3u T8
    # change 1, in a real window (sandbox the user folders first, as in the 11-09 handoff's student-path recipe):
    $B --factory-startup --window-geometry 80 80 1000 700 --python ab_harness/commits_2026-11-09/gui_cancel_test.py -- "$PWD" <scratch dir> <report.json>

The suite inputs (`chibi_sculpt_full.blend`, `bucket.blend`, `suzanne.blend`) are not in `ab_harness/work/input` on
the iMac; they are rebuilt by the README's prep recipe into a scratch `AB_WORK`.
