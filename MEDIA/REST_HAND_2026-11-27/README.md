# Rest-pose hand pictures (2026-11-27, iMac)

The HIHO mocap rig's right hand at rest, built by the add-on's own `core/build_rig.py` from take
`2026-11-25_15-19-23` (real bone lengths), drawn as colored sticks: thumb red, index orange, middle yellow, ring green,
pinky blue. Orthographic, same framing in every picture. "Palm view" looks straight at the palm.

1. Today's A-pose, Front view: the four fingers line up behind each other.
2. Today's A-pose, palm view: fingers parallel past the knuckles, tips 13 to 19 mm apart (centre to centre).
3. Fix A (mockup): the T-pose hand swung down with the arm, so the A-pose keeps the T-pose spread (18 to 23 mm).
4. Fix B (mockup): Fix A, and each finger keeps its knuckle bone's angle instead of going parallel (35 to 39 mm).
5. Fix B, Front view: still stacked. Front-view stacking comes from the palm facing the floor, not from the spread.

Mockups only; the add-on is unchanged. Scripts: `rest_hands.py` (builds and measures today's rig) and `hand_mock.py`
(the three layouts), run with Blender 5.2 LTS `--background --factory-startup --python <script> -- <out folder>`.

## Reference: Blender's bundled Rigify "Human" metarig (same sticks, colors, framing)

6. Rigify, palm view: knuckle bones start spread across the wrist, fingers fan slightly and curl gently, thumb forward
   beside the index. Fingertips 24 to 38 mm apart on a 1.98 m metarig (its hand is about 15 percent longer than the
   take's).
7. Rigify, Front view: the palm still faces mostly down (arms 28 degrees below horizontal); index, middle and ring
   partly overlap from the front, the thumb hangs clear in front.

Script: `rigify_hand.py` (needs `rest_hands.py` beside it). Numbers: `rigify_measurements.json`.
