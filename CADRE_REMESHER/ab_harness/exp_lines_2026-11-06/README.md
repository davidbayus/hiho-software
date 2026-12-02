# Afternoon experiments toward Exoside quality (2026-11-06, iMac, all NEGATIVE, nothing shipped)

Results and the Exoside analysis: `../../QUADRE_THIN_SHELL_DESIGN_2026-11-06.md` sections 7 and 8.
Everything here ran from a scratch copy of the 0.4.11 add-on with env-switched hooks (the three `.diff` files
show the hooks against the shipped files; apply them to a COPY of `quadre/`, never to the source):

- `crease_test.py`: the October chain finder plus today's ring closure, close-parallel rims
  (`QCREASE_SAMESIDE`), `QCREASE_NOMOVE`, guarded closure walk.
- `regions.py`: feature LOOPS from fold-band boundaries (bend read from the copy's normals at the quad scale,
  `QREGION_TH` 45 to 60 is the sane range on the armor, 18 to 8 % of area in bands).
- `operator_hooks.diff`: `QCREASE`, `QREGION`, `QBALLAST` (a far sphere that cancels the engine's sphericity
  rule so its rebuild lands at ~36K triangles), `QSMOOTH` (smooth the copy at the quad scale).
- `stages_switches.diff`: `QFLOW`, `QSATSUMA`, `QRP_<field>` overrides of the engine's quadrangulation settings.
- `lib_switches.diff`: `QUADRE_REMESH`, `QUADRE_ENGINE_SHARP_ANGLE`.
- `profile_quadre.py`: the per-stage timing harness used all day (`--src`, `--object`, `--count`, `--sym-x`,
  `--no-angle-test`; strips a ballast sphere when `QBALLAST` is set).
- `draw_lines.py`: draws a saved `.npz` of lines/loops on the copy; `bend_area.py` / `bend_sanity.py`: the
  bend-measure checks (sphere reads 3.1 against 2.9 expected).

Inspection protocol for any picture: one mesh per image at full resolution, matched close-ups, describe the
flow before judging (memory `feedback_image_inspection_protocol`).
