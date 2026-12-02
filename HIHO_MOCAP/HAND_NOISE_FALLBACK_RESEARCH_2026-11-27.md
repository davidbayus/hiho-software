# Broken Hands and a Fallback Pose: Research Note (2026-11-27)

*iMac, Opus 5.5 session, 13:30 PST. Research and measurement only: no add-on code changed, nothing installed, David's
open Blender file read but not saved. Builds on `FINGER_LENGTH_FIX_DESIGN_2026-10-04.md` (bone LENGTHS, fixed in
1.5.7; its "What this does NOT fix" section is this note's subject), the `BUGS_AND_BACKLOG.md` item "a per-frame
finger sanity clamp belongs in Cleanup next to Lock Feet", `MOCAP_CORRECTION_RESEARCH_2026-08-11.md` (the correction
ladder), `GLOVE_BUILD_COMPARISON_2026-08-11.md` (the glove, parked) and `PERSONAL_UPLIFT_CLEAN_DATA_RESEARCH_2026-11-27.md`
(the clean-data chain). Pictures, numbers and the scripts that made them: `SOFTWARE/MEDIA/HAND_NOISE_2026-11-27/`
(the scripts ran from a scratch folder; their relative paths point there).*

## What David asked (his words, voice-typed)

Looking at the baked TANTRUM preview (`HIHO_MOCAP_2026-11-25_v1.5.12-PREVIEW_TANTRUM_RAW.blend`, take
`2026-11-25_15-19-23`) at frame 1276: "These broken fingers, especially how the finger rotations go every which way,
like you stuck your hand in a blender, is really problematic ... what is out there? What are our potential solutions
for, at the very least, if noise becomes this strong, we can have it default back to a more rest type pose for the
hand, where at the very least, let's keep the fingers straight. Let's keep the shape of the hand together."
Mid-session he added that he was "intentionally trying to shake my arms as violently and as quickly as I could ...
it's a good test case."

## 1. What is happening at frame 1276

Blender frame 1276 is video frame 1275 (the loader puts data frame 0 on Blender frame 1, `core/output_rig.py`).

**The rig** (sheets `HAND_RIGHT_126_1266_1276.png`, `HAND_LEFT_126_1266_1276.png`; back of the hand toward the
viewer, same framing; frame 126 = a cleanly tracked open hand for reference). At 1276 the right hand's palm bones still
fan from the wrist, but the fingers cross each other in an X, one loops up into a triangle and comes back down, one
hooks sideways and points back at the wrist. The left hand's knuckles bunch together and every fingertip points a
different way. A sixth of a second earlier (1266) both hands already have fingers folded back on themselves.

**The cameras** (sheet `CAMERAS_AT_1276.png`). The right hand is a **closed fist**, smeared by motion in every view
that shows it (facing, front-left, behind-right). The side camera has both hands blurred and cut by the top edge.
In the front-right camera the right fist points straight at the lens and the tracker put the right hand at the hip.
The left hand is not readable in any camera; behind, the tracker drew a full hand where the video shows a
see-through blur.

**The tracker reports confidence anyway.** Every finger point at 1276 was "seen" by 3 or 4 of the six cameras
(`per_camera_weights.npy`, non-empty entries). The model draws a plausible hand on a blur, so "how many cameras
saw it" is not a trust signal. FreeMoCap 2.0 alpha.23 saves no usable disagreement-between-cameras number (the
shim writes a placeholder, `process_take_fmc2.py`), so the trust signal has to come from the hand's own shape.

## 2. Why fingers are fragile on this rig at all (not only in tantrums)

Measured on this take from the calibration and the 3D points (`pixels.py`):

| | Typical across the six cameras |
|---|---|
| Distance from camera to a hand | 1.1 to 2.4 m |
| Whole hand on screen (wrist to middle fingertip) | 39 to 67 px |
| A fingertip bone on screen | 5 to 8 px |
| The same fingertip bone in the picture the tracker actually reads (estimate) | about 1.5 px |

The last row is an estimate: the tracker (RTMW, `rtmw-x-l_256x192`) crops the person, pads the box and shrinks it to
256 px tall before looking. A 15 mm fingertip bone is then about a pixel and a half. Move.ai says the same thing about
its own commercial system: fingers clean up slower because "the pixel density is lower" at a distance, and it rates its
finger tracking "around 70% quality" against 90% for the body. The RTMW paper's own table agrees: hands are its weakest
part (hand AP 61.0 at 256x192, the lowest of its body-part scores on COCO-WholeBody).

## 3. How bad, and how often (four FreeMoCap 2.0 takes, same measures)

"Visibly broken" = a finger joint bent backward past 60 degrees (a real finger cannot), or the palm's five points off
their usual shape by more than 25 mm. Limits set from anatomy before looking at frame 1276.

| Take | Fingers folded back (right / left) | Palm out of shape (right / left) | Fingertip shake, mm per frame |
|---|---|---|---|
| 11-16 ring test | 8 % / 6 % | 3.5 % / 3 % | 3.7 / 4.4 |
| 11-18 15-46 | 6.5 % / 6.5 % | 3 % / 1 % | 2.9 / 3.9 |
| 11-18 16-02 | 0.1 % / 0.2 % | 0 % / 0 % | 1.7 / 2.3 |
| **11-25 TANTRUM** | **25 % / 25 %** | **9 % / 11.5 %** | **7.7 / 7.5** |

The tantrum take is three to four times worse than the calm ones: a good stress test, as David says. Even the calm
takes show small sideways kinks at the fingertips in many frames (the fingertip bone is about the size of the
tracker's point error). That low-level wobble is a separate, everyday problem from the tantrum tangles.

**How long the bad stretches last (tantrum, both measures plus sideways kinks):** the middle stretch is 8 frames
(an eighth of a second); 58 to 67 % of broken frames sit in stretches under half a second; the longest are 1.6 s
(left) and 3.4 s (right). So "hold the last good hand" covers most stretches but not all.

**Open or closed survives the noise (right hand checked).** "Openness" = how far the fingertips sit from the wrist,
over the palm's length (about 1.7 open, about 1.0 or less in a fist). It reads 1.69 at clean frame 126 (open in the
rig) and **0.83 at frame 1276, closed, matching the fist on camera**, and it jumps about half as much from frame to
frame as a fingertip's direction does. The left hand could not be checked: no camera shows it clearly at 1276.

**Consequence for the fallback David described:** at 1276 his hands were fists. A fallback to the rest hand (open,
straight fingers) would show open hands in the middle of a punch. The fallback pose needs to know at least open
versus closed.

## 4. What is out there

**Learned hand models (HaMeR, WiLoR, Dyn-HaMR and relatives).** These recover a full hand from video and handle
blur and occlusion far better than a keypoint tracker. Nearly all are built on **MANO**, the standard hand model,
whose license is non-commercial research only and forbids training commercial models with it. WiLoR's weights are
CC BY-NC-ND. Their training data is scraped. Not usable in a free AGPL student HIHO, and not clean for the studio
track.

**Hands from the arms (Body2Hands, CVPR 2021).** Predicts finger poses from arm motion alone, so it needs no view of the
hand. Trained on online conversational-gesture video; the mirror of its repo lists CC BY-NC 4.0 (official LICENSE
file not checked). The idea, not the model, is worth keeping: see section 5, level C.

**Commercial markerless systems** (Move.ai, Rokoko Vision): their public docs give capture advice (get closer,
keep fingers in sight, fingers out of view = bad) and say finger cleanup takes longer. No documented automatic
fallback found. The industry answer for clean fingers is a glove.

**Old, solid hand science (free, no data needed):**
- **Finger joints are hinges with limits.** The two outer finger joints bend one way only, almost no sideways give.
  ajc27's upstream add-on ships Limit Rotation on finger bones; HIHO left them out (`HAND_BONES_DESIGN.md`) and has
  only the wrist limit, at influence 0 (`core/bind_to_rig.py`).
- **The fingertip joint follows the middle joint**, about two-thirds of its bend (the most-used finger constraint in
  hand modelling, Lin et al., cited by Neff and Seidel 2006). One "curl" number per finger drives both.
- **Hands live in a small space.** Santello, Flanders and Soechting (1998): two combined patterns ("synergies")
  explain over 80 % of the hand shapes people make when grasping 57 familiar objects. A hand fallback can live in that
  small space instead of in 40 free bones.

**Better input at the source:**
- **RTMW at 384x288** (same family, bigger input): hand AP 61.0 rises to 66.4 on the same benchmark, at a bit over
  twice the compute (13.1 to 29.3 GFLOPs). Whether FreeMoCap 2.0 alpha.23 can run it is not checked.
- **A second-stage hand tracker on a crop around each wrist** (what MediaPipe Hands does): the hand fills the
  model's picture instead of 10 to 15 px of it. A bigger build; hand training sets are mostly non-commercial.
- **Capture practice:** more light means a shorter exposure and less smear (60 fps does not shorten the exposure);
  cameras nearer the hands. Fast fists will always blur somewhat.

## 5. A ladder of fixes for HIHO (no code before David picks)

**A. Know when a hand is broken (every option needs it).** The hand's own shape: folded-back joints, sideways bends at
the outer joints, the palm out of shape, plus hand speed. Measured above; cheap; runs on the take before the rig.

**B. "Steady hands", no learning, clean by construction (student-track candidate).**
1. **Joint limits** on the finger bones (the upstream approach): stops backward and sideways bends, the "blender" look.
2. **Curl-only fingers:** each finger reduced to one curl plus a small spread, the fingertip joint at two-thirds of
   the middle joint. Noise can then only make a finger more or less closed, never a zigzag. This is literally "keep
   the fingers straight, keep the shape of the hand together", and it calms the everyday fingertip wobble on good
   takes too. Cost: loses independent fingertip motion (rarely real at this resolution anyway).
3. **Fallback when A says broken:** ease into a stand-in pose over about a tenth of a second, hold, ease back. The
   stand-in: the last good hand for short stretches, then the nearest of a few poses (relaxed, fist, perhaps point)
   chosen by "openness", which survives the noise. The 1.5.12 standard rest hand is the "relaxed" member.

**C. Learned from David's own clean frames (studio track).** A personal hand space: the synergy idea fitted to his
own calm takes, so a noisy frame is pulled to the nearest hand David actually makes. Small data is fine (it is a
few numbers per hand, not a deep network). Further on, the Body2Hands idea retrained on his own takes: arm motion to
hand curl. Same clean-data standing as the personal lifter (his data; the tracker's labels still come from RTMPose).

**D. Better input.** One cheap experiment: process the tantrum take with RTMW 384x288 (if FreeMoCap 2.0 takes it)
and re-run section 3's table. A crop-based hand tracker and the glove stay later.

**Not useful alone:** more smoothing. The 7 Hz filter already runs; smoothing a tangle gives a slower tangle.

## 6. Questions for David

1. Is "Steady hands" (B, with A) a **student-track item for spring**, a studio-track experiment first, or both? It
   is already in the backlog next to Lock Feet; it is not in the 11-27 student-track list.
2. **What should a broken hand fall back to:** always the relaxed rest hand, or last good hand, then relaxed or fist by
   openness (recommended: the tantrum fists are why)?
3. **Curl-only fingers:** always on, or a checkbox (stronger cleanup, less finger detail)?
4. OK to run the **384x288 tracker experiment** on the tantrum take (one reprocess, about twice the processing time)?

Next if he says go: a design note (Fable plans it, per the coding split) with the detector's limits tested on all
four takes (calm takes must come through nearly untouched), then a work order.

## Sources

- RTMW paper, Table 1 (hand AP by input size): https://arxiv.org/abs/2407.08634 ; MMPose release notes: https://github.com/open-mmlab/mmpose/releases
- Move.ai finger quality and pixel density: https://help.move.ai/en/articles/8867756-what-is-the-quality-of-your-system ; https://help.move.ai/en/articles/8867729-how-accurate-is-your-finger-tracking ; https://docs.move.ai/knowledge/finger-tracking-best-practice-1
- MANO license: https://mano.is.tue.mpg.de/license.html ; WiLoR license notice: https://github.com/Dimios45/WiLoR
- Body2Hands: https://people.eecs.berkeley.edu/~evonne_ng/projects/body2hands/ ; https://openaccess.thecvf.com/content/CVPR2021/html/Ng_Body2Hands_Learning_To_Infer_3D_Hands_From_Conversational_Gesture_Body_CVPR_2021_paper.html
- Hand synergies (Santello, Flanders, Soechting 1998, J. Neurosci.): https://pmc.ncbi.nlm.nih.gov/articles/PMC6793309 ; Weiss and Flanders 2004: https://www.ece.uvic.ca/~bctill/papers/mocap/Weiss_Flanders_2004.pdf
- Two-thirds fingertip coupling (Lin et al., via Neff and Seidel 2006): https://www.cs.ucdavis.edu/~neff/papers/amdo_06_NeffSeidel.pdf
- Rokoko on optical finger occlusion (vendor view): https://rokoko.com/insights/imu-vs-ai-vision

## 7. David's answers (2026-11-27, about 13:40 PST, his words)

- Scraped-data models: "off limits, obviously."
- Body2Hands: "really interesting. It is non-commercial, but remember, everything we do is research ... I'm not too
  concerned about my ... experimental contemporary art short films getting in trouble with body to hands." Then: "I
  guess if we push the timeline far out enough, that does maybe become problematic for students. So I agree that the
  idea is still worth keeping." (The idea is kept; the model itself is not adopted.)
- **Steady hands: "if old hand science gets us most of the way there for free, let's dive right in, because the broken
  hand stuff, that's going to be constant ... definitely steady hands, and student track ... let's put this as top
  priority, and also ... for studio work as well. This is important."**
- Still open: questions 2 (fallback target), 3 (curl-only always or a checkbox), 4 (the 384x288 test). They go into
  the Steady hands design note with recommendations.
