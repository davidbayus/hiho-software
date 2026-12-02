# Quadre 0.4.8 to 0.4.11 — one commit per change, for the LAPTOP to make (2026-11-06)

The four changes were built and tested on the iMac, but the iMac's `SOFTWARE/.git` cannot commit: it is missing
273 of 405 indexed blobs, three tag targets and reflog entries (the `.git` folder syncs through iCloud and most
loose objects never arrived). The working tree is the ground truth: `quadre/` is at 0.4.11, the zip is built and
installed on the iMac, docs are written. Commit on the laptop.

Either one commit ("Quadre 0.4.8 to 0.4.11: thin shells, shade smooth, tiny holes (2026-11-06)") or, for one
commit per change, from `CADRE_REMESHER/` with the tree at 0.4.11 (the scripts assert every replacement, and a
reverse + forward round trip reproduces the tree byte for byte; verified on the iMac):

    K=ab_harness/commits_2026-11-06
    python3 $K/replay.py reverse $K/patch_D.py; python3 $K/replay.py reverse $K/patch_C.py; python3 $K/replay.py reverse $K/patch_B.py
    git add quadre/__init__.py quadre/blender_manifest.toml quadre/operator.py
    git commit -m "Quadre 0.4.8: the simplify step never crushes a thin wall (one change, 2026-11-06)"
    python3 $K/replay.py forward $K/patch_B.py
    git add quadre/__init__.py quadre/blender_manifest.toml quadre/operator.py quadre/stages.py quadre/engine_runner.py
    git commit -m "Quadre 0.4.9: thin shells skip the engine's rebuild, handed at Quadre's own size (one change, 2026-11-06)"
    python3 $K/replay.py forward $K/patch_C.py
    git add quadre/__init__.py quadre/blender_manifest.toml quadre/operator.py
    git commit -m "Quadre 0.4.10: results come back shaded smooth (one change, 2026-11-06)"
    python3 $K/replay.py forward $K/patch_D.py
    git add quadre/__init__.py quadre/blender_manifest.toml quadre/operator.py
    git commit -m "Quadre 0.4.11: tiny holes in a closed shape are closed and reported (one change, 2026-11-06)"
    git add QUADRE_THIN_SHELL_DESIGN_2026-11-06.md QUADRE_v0.4.11_NOTES_2026-11-06.md ab_harness/commits_2026-11-06
    git commit -m "Quadre: thin-shell findings + design, 0.4.11 notes (2026-11-06, docs + commit kit)"

Change A (0.4.8) has no patch script: it is what remains after the three reversals. Each commit message may carry
"Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>".
