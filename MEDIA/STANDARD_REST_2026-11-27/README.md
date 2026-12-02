# The two rest-pose decisions of 2026-11-27, as pictures (iMac)

Mockups drawn as sticks in Blender 5.2 LTS (background mode); the add-on is unchanged. Hands use real bone lengths from
take `2026-11-25_15-19-23`, built by the add-on's own `core/build_rig.py`; colors: thumb red, index orange, middle
yellow, ring green, pinky blue.

1. APPROVED standard hand, three-quarter view: palms to the floor, thumb forward, each finger keeps its knuckle
   bone's fan angle (spread), 8 degrees of curl per finger joint (5 for the thumb). Fingertips 34 to 39 mm apart.
2. Today's hand, same view: fingers parallel past the knuckles, tips 13 to 19 mm apart.
3. and 4. The same two hands in Top view (front of the character at the bottom of the picture).
5. Approved hand, Front view: still mostly stacked, which every palms-down standard shares.
6. DRAFT 7.5-heads average figure, A-pose, Front view, from the Drillis and Contini ratios as found online. Not final:
   the table is to be copied from a library copy of Winter's book and checked against ANSUR II before code.

Script: `standard_rest.py` (needs `rest_hands.py` from `../REST_HAND_2026-11-27/` beside it). Numbers:
`standard_rest_info.json`. Decisions and sources: `HIHO_MOCAP/REST_POSE_STANDARDS_RESEARCH_2026-11-27.md`,
`HIHO_MOCAP/BODY_PROPORTIONS_STANDARDS_RESEARCH_2026-11-27.md`.
