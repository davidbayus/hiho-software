# Rest stance: planner test on David's latest recording (2026-11-27, iMac, Fable 5.2)

David's test, his words: "the last recording ... we could pull that down from the iCloud and run the new rig on it."
Take `2026-11-25_15-19-23` (and `2026-09-19_16-06-36`). The add-on was NOT changed: the 1.5.12 edits were applied to
`core/build_rig.py` in memory and the rig was built and bound with the add-on's own functions.

Write-up: `SOFTWARE/HIHO_MOCAP/REST_STANCE_DESIGN_2026-11-27.md` section 10. Work order:
`SOFTWARE/HIHO_MOCAP/REST_STANCE_WORK_ORDER_2026-11-27.md`.

## Pictures (real Blender 5.2 viewport screenshots)
- `STANCE_TEST_1_PLAYING.jpg`: the new rig playing the 11-25 take, four frames.
- `STANCE_TEST_2_REST.jpg`: rest pose on David's 11-25 proportions, new stance next to today's A-pose.
- `STANCE_TEST_3_HAND_ROLL.jpg`: a flat test glove stuck to the hand bones, same frame, same camera, three builds
  (installed 1.5.11, the table as written, the planner-corrected table). Blue = back of the hand, orange = palm.
- `screenshots/`: the single frames those were made from.

## Scripts
- `edits_1512.py`: every text edit of the work order as (old text, new text). Variant A = the approved table,
  variant B = the planner-corrected table. The work order applies it; the tests apply it in memory.
- `stance_test.py`: the headless test (rest pose, "stand in the rest pose", all 3,600 frames against today's build and
  against a T-pose build). `Blender --background --factory-startup --python stance_test.py -- <take> <out.json>`.
  It only works on the UNEDITED 1.5.11 tree (it applies the edits itself).
- `tree_check.py`: for after the build, on the edited tree, factory settings.
- `test_rest_stance.py`: the test the work order adds to `MOCAP_CALIBRATION_FILES/`.
- `gui_shots.py`: the screenshots (needs a Blender window; opens one, takes the pictures, quits).
- `explore_rest.py`, `make_v2.py`, `foot_angles.py`: how the findings were reached (rest geometry of T / A / stance,
  the corrected rolls, the planted-foot angles in five takes).

## Results
- `results/result_1125_b52.json`, `result_1125_b53.json`, `result_0919_b52.json`: every number (Blender 5.2 and 5.3
  give identical results).
- `results/stance_block_variant_A.txt`, `_B.txt`: the generated table blocks.
- `results/v2_rolls_52.json`: the first roll computation (before the heel change); the final table is
  `SOFTWARE/HIHO_MOCAP/REST_STANCE_TABLE_PLANNER_2026-11-27.json`.
- `expected_after_edit/`: what `build_rig.py` and `properties.py` must look like after the work order's edits
  (`.txt` so nothing imports them).
