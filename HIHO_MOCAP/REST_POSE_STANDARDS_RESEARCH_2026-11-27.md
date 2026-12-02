# Rest pose: what the standard rigs actually use (Research, 2026-11-27)

**Status:** research only; nothing in the add-on changed. Written on the iMac. One web research pass (sources below;
**U** = could not be confirmed on a page) plus a first-hand measurement of Blender's bundled Rigify Human metarig.

**David's words (2026-11-27):** after seeing the stacked fingers, "we can turn the palms towards the camera. I mean, to
be quite honest, what I would love to do is just what is the most standardized, tested, and used REST post setup."

**Pictures and numbers:** `SOFTWARE/MEDIA/REST_HAND_2026-11-27/` (today's HIHO hand, two fix mockups, the Rigify
reference, same framing).

**DECIDED (David, 2026-11-27): "Yes, standard hand."** Palms to the floor, thumb forward, fingers spread with a slight
curl. Pictures: `SOFTWARE/MEDIA/STANDARD_REST_2026-11-27/`.

**UPDATED same day, after a side-by-side in real Blender: David picked Auto-Rig Pro's stance.** HIHO keeps its bones,
count and axes, and copies Auto-Rig Pro's articulation (lower arms, slight elbow and knee bends, palms flat down,
slightly curled fingers). Measured on Auto-Rig Pro's Human reference, hips matched in height: arms about 21 degrees
below horizontal, elbows bent about 12 degrees, knees about 7, palms almost exactly to the floor, fingertips 13 to 20
percent of the hand's length apart, fingers curled 10 to 17 degrees. Rigify: 28, 21.5, 10. HIHO today: 45, 1, 2.

## The answer

- **Arms: there is no single standard.**
  - T-pose: VRM (required), Mixamo's rigged output, Unity's advice.
  - A-pose: Unreal 5's Manny and Quinn, and Character Creator's newer bodies.
  - Unreal's retargeter exists to reconcile the two.
  - HIHO keeps the A-pose default chosen on 2026-10-15, with T-pose a switch away.
- **Palms: there IS agreement. Palms face the floor.**
  - VRM requires it.
  - Auto-Rig Pro's Smart tool requires it to detect the hand.
  - Vendors describe it as the standard.
  - No source found recommends palms facing forward.
  - So turning the palms toward the camera would make HIHO *less* standard.
  - The stacked look in Front view is the normal price of palms-down hands. Modelers do hands in Top view, and even
    Rigify's own rig partly stacks from the front (picture 7).
- **Thumb:** forward, about 45 degrees between sideways and forward (VRM's rule). HIHO's thumb already sits at 45
  degrees.
- **Fingers: spacing and curl are not standardized, but the reasons point one way.**
  - VRM wants them straight and parallel (an exchange format).
  - Auto-Rig Pro wants them spread apart and slightly curved.
  - Rigify ships them slightly curled.
  - Mixamo's own staff say fingers too close together get read as one finger ("1 finger for a mitten").
  - Only the auto-riggers explain why spacing matters, and the reason is the same everywhere: enough gap for the tool
    to tell the fingers apart.

**Recommendation for the student rig's hand:**
1. Palms stay to the floor.
2. The thumb stays forward.
3. The fingers spread the way the T-pose already has them (Fix A), plus splay (Fix B).
4. A slight curl at the finger joints, which Auto-Rig Pro and Rigify both use so finger bending has a direction.

The student handout says the same for their own character: palms down, fingers spread, a slight bend at elbows,
knees and fingers.

## By standard

| Standard | Arms | Palms | Fingers | Thumb | Required? |
|---|---|---|---|---|---|
| Mixamo upload | "default or neutral pose", no T/A rule | not stated | close fingers can merge into one ("mitten") | not stated | neutral, unposed |
| Mixamo output | T-pose (community, U for Adobe's own word) | U | U | U | its default |
| Unreal 5 Manny/Quinn | A-pose (third-party guides; Epic gives no angle) | U | U | U | no; the retargeter edits poses |
| VRM 1.0 | T-pose, arms parallel to the ground | **down** ("palm plane must toward the -Y axis") | straight, parallel to the ground | 45 degrees between sideways and forward | **required** |
| Character Creator 4 | A-pose (CC3 Base+), T-pose (older bases); export offers both | not stated | not stated | not stated | bind pose fixed |
| Unity Humanoid | "model in a T-pose" | not stated | not stated | not stated | recommended |
| Rigify Human metarig (measured) | about 28 degrees below horizontal | down, tilted toward the body | slightly curled, close | forward and down | a template, not required |
| Auto-Rig Pro Smart | T or A | **"The palm must face the floor"** | **"Fingers spread apart"**, bones slightly curved | not stated | needed for auto-detection |

Retargeting: Epic's docs say to match the two characters' reference poses, and give tools (Edit Retarget Pose, Auto
Align) for when they differ. Auto-Rig Pro's docs say rest-pose differences cause rotation errors, "especially true for
the fingers."

## Mixamo's rigging flow (for "emulate Mixamo's setup")

**The steps (Adobe help):** upload the character, place markers on the wrists, elbows, knees and groin (a chin marker
per community and third-party pages), rig ("a few minutes"), then Download or Find Animations.

**Skeleton detail options:**
- "Standard Skeleton (65)" is confirmed.
- Users also mention 3-chain and 2-chain fingers and a no-fingers option; exact labels and bone counts are U.
- So Mixamo's choice is how many bones per finger, or none. It is not how many fingers.
- Mixamo finds the fingers from the mesh, and fails when they touch.

**Symmetry:** a symmetry toggle exists per users; its label is U.

**Preview:** whether Mixamo plays an animation right after rigging is U.

## Sources

- VRM 1.0 T-pose: https://github.com/vrm-c/vrm-specification/blob/master/specification/VRMC_vrm-1.0/tpose.md
- Mixamo: https://helpx.adobe.com/creative-cloud/faq/mixamo-faq.html ; https://helpx.adobe.com/creative-cloud/help/mixamo-rigging-animation.html ;
  community: https://community.adobe.com/t5/mixamo-discussions/the-skeleton-has-1-finger-on-each-hand-although-i-want-all-fingers/td-p/12029210 ,
  https://community.adobe.com/questions-696/mixamo-standard-65-bone-skeleton-589638 ; guide: https://scil-wiki.su.edu/books/character-creation/page/rigging-characters/revisions/76
- Epic retargeting: https://dev.epicgames.com/documentation/en-us/unreal-engine/ik-rig-animation-retargeting-in-unreal-engine ;
  https://dev.epicgames.com/documentation/unreal-engine/auto-retargeting-in-unreal-engine ; guide: https://miica2.github.io/docs/unreal-characters/retarget-pose
- Reallusion: https://manual.reallusion.com/Character-Creator-4/Content/ENU/4.0/17_Export/Bind-Pose-for-Exporting-Characters.htm ;
  https://manual.reallusion.com/Character-Creator-5/Content/ENU/5.0/17-Export/FBX-Advanced-Settings-Character.htm
- Unity: https://docs.unity.com/en-us/engine/current/manual/assets-and-media/asset-types/models/creating-dccassets/using-humanoid-chars
- Rigify: https://docs.blender.org/manual/en/4.1/addons/rigging/rigify/basics.html ; measured from Blender 5.2's bundled
  metarig (`SOFTWARE/MEDIA/REST_HAND_2026-11-27/rigify_hand.py`)
- Auto-Rig Pro: https://www.lucky3d.fr/auto-rig-pro/doc/auto_rig.html ; https://www.lucky3d.fr/auto-rig-pro/doc/ge_export_doc.html
- Vendor articles: https://blog.neural4d.com/comparisons/a-pose-vs-t-pose/ ; https://mocaponline.com/blogs/news/tpose-animation-retargeting-fix
