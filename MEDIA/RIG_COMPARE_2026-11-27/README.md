# Rest stance comparison in real Blender (2026-11-27, iMac)

Real Blender 5.2 viewport screenshots of five rigs side by side, all scaled so the hip joints sit at the same height.
The same scene is saved as `~/Desktop/HIHO_ALL/HIHO_RIG_REST_COMPARE_2026-11-27.blend` (open it in Blender 5.2 with
Auto-Rig Pro installed; nothing is bound, nothing animated).

Left to right: **Auto-Rig Pro** (its Add Armature > Human reference bones), **HIHO, Auto-Rig Pro stance** (mockup:
HIHO's own 63 bones, lengths from the draft public-data table, 56 bones aimed the way their Auto-Rig Pro counterparts
point; spine, neck, head and hips stay HIHO's), **HIHO today**, **Rigify** (Human meta-rig), **HIHO, Rigify bends**
(the earlier mockup).

David's call after seeing them: Auto-Rig Pro's stance is the one (keep HIHO's bone count and axes, copy the
articulation). Measured (`compare_measurements.json`):

| Rig | Arms below horizontal | Elbow bend | Knee bend | Palm faces floor (1 = flat) |
|---|---|---|---|---|
| Auto-Rig Pro | 21 deg | 12 deg | 7 deg | 0.98 |
| HIHO, Auto-Rig Pro stance | 21 | 12 | 7 | 0.98 |
| HIHO today | 45 | 1 | 2 | 0.69 |
| Rigify | 28 | 21.5 | 10 | 0.83 |

Pictures: A = all five from the front; A2 = Auto-Rig Pro, the HIHO mockup and HIHO today from the front; B = the same
three in perspective; C = side views (one rig each); D = right hand, three-quarter view; E = right hand, Top view.

How they were made: `gui_compare.py`, run in a Blender 5.2 window (Auto-Rig Pro's add-rig button needs a window):
`Blender empty_start.blend --python gui_compare.py -- <out folder> <save path>`. Mockups only: the add-on is unchanged.
