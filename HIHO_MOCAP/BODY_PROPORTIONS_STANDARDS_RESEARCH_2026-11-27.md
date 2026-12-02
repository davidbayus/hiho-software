# Body proportions for the shipped student rig: what counts as a standard (Research, 2026-11-27)

**Status:** research only; nothing in the add-on changed. Written on the iMac. One web research pass; every source
below was opened by that pass; **U** = could not be confirmed on a page.

**David's words (2026-11-27), on design question 5 (whose proportions the ready-made rig gets):** "what I'd like to do
is find sort of what is the best universal standard in terms of proportionality for rigs."

**Which rig this is about:**
- It is the ready-made "HIHO rig" that students model around (Door B, build H of
  `STUDIO_FOR_STUDENTS_DESIGN_2026-10-15.md`).
- It is not the capture rig. The capture rig is measured from each performer's own take, and must stay that way.
- Door A fits a skeleton to each student's own character, so stylized proportions (chibi) are untouched by this
  choice.

**DECIDED (David, 2026-11-27): "Yes, public data."** The shipped rig uses public measurement data, presented as the
7.5-heads average figure.

## The answer

- **No commercial rig publishes its proportions.**
  - Unreal's Manny and Quinn, Mixamo's Y Bot and X Bot, MetaHuman, Character Creator: no official heights or limb
    ratios on any page found.
  - What exists is forum measurements (Daz Genesis 9 about 169 cm, VRoid defaults 1.6 m and 1.75 m).
  - So "match Manny" or "match Mixamo" cannot even be done from a published source.
- **The defensible standard is public human-measurement data.**
  - The classic table is Drillis and Contini (1966): segment lengths as fractions of height, the one quoted throughout
    biomechanics.
  - It can be checked against two US government surveys that are free to use: ANSUR II (US Army, released 2017) and
    the NASA Anthropometric Source Book (1978, marked "Public Use Permitted").
  - Proportions are facts, and facts are not copyrightable (US Copyright Office). The rig and mesh FILES of commercial
    characters are not free to ship; the numbers are.
- **For students, call it the 7.5-heads "average figure".**
  - It is the art-school canon: the halfway point of the body at the hips, the hand as long as the face.
  - It lines up with the measurement tables and is something they already learn in figure drawing.
  - The 8-heads "ideal" (Loomis) is the heroic version; Loomis's 1943 book is public domain in the US.
- **Exact matching buys little for retargeting.**
  - Retargeters rescale by leg and hip height: Unreal's pelvis scaling and foot planting, Auto-Rig Pro's Auto-Scale.
  - Leg length drives foot sliding; arm length drives hand contacts.
  - A clean average body, a well-defined rest pose, and freedom from anyone's license matter more.
- **A free human body exists if he wants one.** MakeHuman's base mesh has been CC0 (no rights reserved) since 2020,
  and Anny (NAVER, Apache-2.0) is built from it. Both are candidates for the class dummy body, beside his own.

## The ratio table (Drillis and Contini 1966; segment length = ratio x height)

| Segment | Ratio | Confidence |
|---|---|---|
| Upper arm | 0.186 | two sources |
| Forearm | 0.146 | two sources |
| Hand | 0.108 | two sources |
| Thigh | 0.245 | one weak source |
| Shank (knee to ankle) | 0.246 | one weak source |
| Foot length | 0.152 | one source |
| Knee height | 0.285 | one source |
| Hip bone height | 0.53 | one source |
| Head and neck | 0.182 | one source |
| Shoulder to hip | 0.29 | one source |
| Shoulder width 0.259, hip width 0.191 | | U |

**Caveats before building:**
- The standard reproduction is Winter's *Biomechanics and Motor Control of Human Movement*, Figure 4.1, an image
  the research pass could not read. Copy the numbers from a library copy before they go in code.
- Penn State's OpenLab warns that the ratios were "calculated from a population that has never been validated."
- A 1972 paper gives slightly different arm values (0.189, 0.145, 0.128).
- So: use the table as the backbone, check it against ANSUR II medians (use the measured `stature`, not the
  self-reported `Heightin`), and round to what looks right to David's eye.

## Sources

- Rigs: https://forums.unrealengine.com/t/why-are-manny-and-quinn-so-huge/548977 ; https://www.fab.com/listings/ad542ee6-34d0-4828-a56c-13846cd649d0 ;
  https://dev.epicgames.com/documentation/metahuman/metahuman-creator-body-params-tool-in-unreal-engine ; https://booth.pm/en/items/3890060 ;
  https://www.daz3d.com/forums/discussion/comment/8523421/ ; https://www.aiai.ed.ac.uk/project/openvce/resources/downloads/Bots/X-Bot-and-Y-Bot-Readme.txt
- Canons: https://en.wikipedia.org/wiki/Body_proportions ; https://www.proko.com/human-figure-proportions-idealistic-loomis ;
  https://en.wikipedia.org/wiki/Vitruvian_Man ; https://commons.wikimedia.org/wiki/File:Andrew_Loomis,_Figure_Drawing_for_All_It%27s_Worth.pdf
- Ratios: https://swordstem.com/2018/12/05/thibault-vs-modern-anthropometry/ ; https://github.com/roccopaoloni/ulti/issues/217 ;
  https://courses.grainger.illinois.edu/me481/sp2021/Anthro-Winter.pdf ; https://www.openlab.psu.edu/?p=641 ; https://www.oandplibrary.org/al/1972_01_001.asp
- Public data: https://www.openlab.psu.edu/ansur2/ ; https://www.army.mil/article/188601/for_good_measure_natick_releases_raw_data_from_army_wide_anthropometric_survey ;
  https://www.law.cornell.edu/uscode/text/17/105 ; https://ntrs.nasa.gov/citations/19790003563
- Licensing: https://www.copyright.gov/help/faq/faq-protect.html ; https://www.fab.com/eula ;
  https://community.adobe.com/t5/mixamo-discussions/mixamo-faq-licensing-royalties-ownership-eula-and-tos/td-p/13234775 ;
  https://static.makehumancommunity.org/oldsite/faq/what_changed_regarding_the_license_in_2020.html
- Retargeting: https://dev.epicgames.com/documentation/en-us/unreal-engine/fix-foot-sliding-with-ik-retargeter-in-unreal-engine ;
  https://dev.epicgames.com/documentation/en-us/unreal-engine/retargeting-operation-stack-in-unreal-engine-5-8 ;
  http://lucky3d.fr/auto-rig-pro/doc/remap_doc.html ; https://superhivemarket.com/products/retargetkit/docs
