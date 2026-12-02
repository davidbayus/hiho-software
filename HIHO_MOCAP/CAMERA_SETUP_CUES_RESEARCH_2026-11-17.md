# Camera Setup Cues: Research (2026-11-17)

**Status:** research only. Nothing built, installed or changed. Written on the laptop.
**David's question:** besides the stick figure, are there visual signals that would help students judge whether a
camera is in a good spot?
**How to read this:** a linked name means the point comes from that source. *Mine* marks my own reasoning or
arithmetic, with no source behind it. The placement rules already settled in July (about 270 degrees, three heights,
no opposed pairs, portrait) are not repeated here. **A** = works before calibration, while cameras still move.
**B** = needs a finished calibration.

## Short answer

1. Yes. Research and the commercial systems share one rule that can become a live picture: **every body part should be
   seen by at least two, better three, cameras at all times.** Counting that per joint needs no calibration, only one
   performer and the six stick figures already planned.
2. Show Cameras doesn't show two cheap things: each camera's **real frame rate** and **brightness**. C922s slow down in dim light by design.
3. Right after calibrating, the calibration already knows every camera's height. A **ring report** would have flagged
   Monday's all-low ring before the take.
4. Not worth a cue of their own: "performer too small" (not a risk at classroom distances) and lens-edge distortion.

## Ranked cues

| # | What it shows | Why it helps | When | Effort | New install? |
|---|---|---|---|---|---|
| 1 | **Framing guide** on each tile: center crosshair, a "safe area" box inset from the edges, the figure's height as a share of the frame. Rides with the planned "whole body" badge. | [Qualisys](https://docs.qualisys.com/getting-started/content/19_video_in_qtm_series/19d_tips_and_tricks_for_markerless_capture/camera_placement.htm) (markerless guide; Qualisys pairs with Theia): full height in view, centered, person at least 500 px tall. [OpenCap](https://pmc.ncbi.nlm.nih.gov/articles/PMC10586693): cameras no closer than 2 m. [OptiTrack](https://docs.optitrack.com/hardware/aiming-and-focusing) aims with "virtual crosshairs" at the volume's center. *Mine:* a C922 in portrait shows a 1.75 m person about 800 px tall at 2 m, and under 500 px only past about 3.2 m, so "too close" is the classroom risk, not "too small". | A | Small | No |
| 2 | **Joints-seen-by figure:** one extra stick figure, each joint colored by how many cameras see it now: red 0 to 1, amber 2, green 3+. | [FreeMoCap docs](http://docs.freemocap.org/documentation/detailed-setup.html): at least two, preferably three, cameras on every body part. [OpenCap](https://pmc.ncbi.nlm.nih.gov/articles/PMC10586693): "all body segments visible by at least two cameras at all times." [Captury](https://captury.helpscoutdocs.com/article/14-camera-setup): minor loss with 4 cameras fully seeing the person, worse below 4. [Chen and Davis](https://graphics.stanford.edu/papers/OcclusionMetric/): two cameras nearly settle resolution error, but hidden limbs need "many more". *Mine:* green at 3 matches HIHO's own 3-camera triangulation minimum. Count a joint only if it sits inside the picture, since a cut-off camera still guesses hidden joints. | A | Small to medium | No |
| 3 | **Health line per tile:** frames per second actually arriving, plus a brightness meter. | Logitech's [RightLight brief](https://download01.logitech.com/web/ftp/pub/pdf/cameras/rightLight2_innovation_brief_enu.pdf): in low light it "adjusts the frame rate, increasing the exposure time". [FreeMoCap docs](http://docs.freemocap.org/documentation/detailed-setup.html): rooms that look bright "can register as quite dim to a camera sensor." HIHO's own slow takes: 5, 25 and 28 fps (Aug 1, Aug 22, Sep 5; comment in `external/record_take.py`). | A | Small | No |
| 4 | **Ring report** after calibration: each camera's solved height sorted into high, mid and low; angles between neighbors; any near-opposed pair. | Heights: none of the sources I read goes below hip height. [Captury](https://captury.helpscoutdocs.com/article/14-camera-setup): above head height, looking down no more than 60 degrees. [Qualisys](https://docs.qualisys.com/getting-started/content/19_video_in_qtm_series/19d_tips_and_tricks_for_markerless_capture/camera_placement.htm): about shoulder level. [Pose2Sim](https://github.com/perfanalytics/pose2sim): hip level (two-camera advice). Opposed pairs: [FreeMoCap #258](https://github.com/freemocap/freemocap/issues/258) ("inverted and translated" skeleton). *Mine:* Monday's ring (0.76 to 1.41 m) would read "0 high, 4 mid, 2 low". 2D pictures alone can't give height; before calibrating, a tape measure on the stands does. | B | Small (numbers already in the calibration file) | No |
| 5 | **Floor coverage map:** top-down floor, each spot colored by how many cameras see a whole standing body there; warns where those cameras sit too close in angle. Tape the green area. | [Lab Camera Optimizer](https://github.com/flodelaplace/lab-camera-optimizer) (recommended by Pose2Sim) draws this floor map, scoring head-to-toe views, target 4 cameras per spot. [WorldViz](https://vizmove-guide.worldviz.com/vizmove-setup-guide/software-setup/ppt-studio/camera-placement) colors areas by 2, 3, 4 cameras; near-parallel cameras give "poor triangulation accuracy"; 90 degrees ideal, compromise is fine. Formal version: [Rahimian and Kearney](https://doi.org/10.1109/TVCG.2016.2637334). *Mine:* the predicting cousin of `volume_noise_map.py`: no walk needed. | B | Medium | No |
| 6 | **Confidence-shaded sticks:** limbs fade where the tracker is unsure. | [MediaPipe](https://developers.google.com/edge/mediapipe/solutions/vision/pose_landmarker) gives every point "visibility" and "presence" scores. [Pose2Sim](https://github.com/perfanalytics/pose2sim) ignores 2D points under 0.3 when triangulating. *Mine:* scores are not proof a joint is truly seen (see row 2). | A | Small | No |
| 7 | **Board-coverage paint** in the calibration window: corner dots stay on screen, so each tile fills in where the board has been read. | [OptiTrack](https://docs.optitrack.com/motive/calibration): wand "trails" stay drawn per camera; each camera's square turns light green at enough samples. [Pose2Sim, JOSS](https://joss.theoj.org/papers/10.21105/joss.04362): cover "as much as the field of view as possible." Monday, two cameras' lens numbers came out odd. *Mine:* this is where lens-edge distortion really matters. | Calibration | Small (dots exist since 1.4.52) | No |
| 8 | **Second-person warning** on a tile. | [Pose2Sim](https://github.com/perfanalytics/pose2sim): crowds need a person-matching step; "tripods may sometimes be mistaken for people." [MediaPipe](https://developers.google.com/edge/mediapipe/solutions/vision/pose_landmarker) looks for 1 person by default. *Not checked:* whether Monday's background students actually confused processing. | A | Medium | Probably a model file (HIHO holds single-person ones only) |
| 9 | **"Bumped" warning:** after calibration, a tile turns red if its view of the room no longer matches its view at calibration. | Vicon cameras carry bump sensors ([troubleshooting](https://vicon-help.atlassian.net/wiki/spaces/Vantage/pages/15050966/Vicon+Vantage+troubleshooting)); a knocked camera is a "bad calibration" ([system health](https://vicon-help.atlassian.net/wiki/spaces/Tracker41/pages/14320893/Monitor+system+health)). Matthis: "even a few mm" matters (July 3 research). *Mine:* webcams have no sensor, but comparing the background to a calibration snapshot (OpenCV) is the same idea. No markerless source found doing it. | B | Medium | No |
| 10 | **Facing label** per tile (front, side, back) with the performer on the "front" mark: a rough check of the ring's spread. | [MEBOW](https://openaccess.thecvf.com/content_CVPR_2020/html/Wu_MEBOW_Monocular_Estimation_of_Body_Orientation_in_the_Wild_CVPR_2020_paper.html): body direction can be read from one picture. *Mine, unproven:* a coarse shoulders-and-nose version could flag two cameras seeing mirror views. | A | Medium | No |
| 11 | **Sharpness meter** for motion blur. | [Pose2Sim robustness study](https://www.mdpi.com/1424-8220/21/19/6530): blurred, darkened video changed results more than fewer cameras or calibration error. Sharpness measures exist ([Pertuz et al.](https://doi.org/10.1016/j.patcog.2012.11.011)). *Mine:* jumpy live; short exposure plus light fixes the cause ([FreeMoCap docs](http://docs.freemocap.org/documentation/detailed-setup.html)), so last. | A | Small to medium | No |

**Rejected or folded in.** *Performer too small:* folded into row 1 (*mine*: not a classroom risk with these cameras).
*Lens-edge distortion:* [Captury](https://captury.helpscoutdocs.com/article/14-camera-setup) notes distortion
lowers effective resolution, but I found no source showing joints near a webcam's edge track worse; in practice it
shows up as cut-off (row 1) and calibration coverage (row 7). *A 3D check before the board:* possible in principle
(Pose2Sim lists a calibrator that uses body points instead of a board), but large work. *Live 3D after
calibration:* already covered in today's Live Viewer research (Stage B).

## Top picks for the next Live Sticks, after the stick figure and its badge

1. **Joints-seen-by figure (row 2).** It is the only cue that judges the whole ring before calibration, and it turns
   the published rule into one picture a class can read on the projector. Honest limit (*mine*): on Monday four
   cameras saw everything, so it would likely have stayed green; the whole-body badge catches cut-off cameras. This
   cue earns its keep on floor work, turns and crouches.
2. **Health line: real fps and brightness (row 3).** The cheapest item here, and it catches a silent failure HIHO has
   hit three times.
3. **Ring report (row 4), shown right after calibration.** It is B, so a fix costs a recalibration, but it sees what no
   2D picture can: camera height. It would have caught Monday's main problem.

The crosshair and safe-area box (row 1) are small enough to build with the whole-body badge itself. One change at a
time, each tested before the next.

**Not found:** Aaron Cherian's 2026 Northeastern dissertation (not online that I could find); Theia's own setup
guide (not public; Qualisys's Theia guidance used instead); OpenCap's best-practices web page (would not load; the
OpenCap paper used instead); any study of how small a person can be for MediaPipe specifically. *Mine, estimate:* the
C922 numbers in row 1 come from Logitech's 78-degree field of view ([spec](https://support.logi.com/hc/en-us/articles/17368770389655-C922-Pro-Stream-Webcam-Technical-Specifications)),
assuming the 720p60 mode uses the full view (not checked).

## Sources (read 2026-11-17)

- Uhlrich et al. 2023, OpenCap, PLOS Computational Biology: https://pmc.ncbi.nlm.nih.gov/articles/PMC10586693
- Pose2Sim README (camera placement, triangulation settings): https://github.com/perfanalytics/pose2sim
- Pagnon et al. 2021, Pose2Sim Part 1: Robustness, Sensors: https://www.mdpi.com/1424-8220/21/19/6530
- Pagnon et al. 2022, Pose2Sim, JOSS: https://joss.theoj.org/papers/10.21105/joss.04362
- FreeMoCap docs, detailed setup: http://docs.freemocap.org/documentation/detailed-setup.html
- FreeMoCap issue #258: https://github.com/freemocap/freemocap/issues/258
- Qualisys, markerless camera placement: https://docs.qualisys.com/getting-started/content/19_video_in_qtm_series/19d_tips_and_tricks_for_markerless_capture/camera_placement.htm
- Captury, camera setup: https://captury.helpscoutdocs.com/article/14-camera-setup
- OptiTrack, aiming and focusing: https://docs.optitrack.com/hardware/aiming-and-focusing
- OptiTrack, calibration: https://docs.optitrack.com/motive/calibration
- OptiTrack, getting started ("visible by at least two cameras"): https://docs.optitrack.com/quick-start-guides/quick-start-guide-getting-started
- Vicon Vantage troubleshooting: https://vicon-help.atlassian.net/wiki/spaces/Vantage/pages/15050966/Vicon+Vantage+troubleshooting
- Vicon Tracker, monitor system health: https://vicon-help.atlassian.net/wiki/spaces/Tracker41/pages/14320893/Monitor+system+health
- WorldViz, camera placement: https://vizmove-guide.worldviz.com/vizmove-setup-guide/software-setup/ppt-studio/camera-placement
- Lab Camera Optimizer (Delaplace et al.; their 2026 abstract not read): https://github.com/flodelaplace/lab-camera-optimizer
- Chen and Davis, Camera Placement Considering Occlusion for Robust Motion Capture (Stanford tech report): https://graphics.stanford.edu/papers/OcclusionMetric/
- Rahimian and Kearney 2017, Optimal Camera Placement for Motion Capture Systems, IEEE TVCG (abstract only): https://doi.org/10.1109/TVCG.2016.2637334
- MediaPipe Pose Landmarker guide: https://developers.google.com/edge/mediapipe/solutions/vision/pose_landmarker
- Wu et al. 2020, MEBOW, CVPR: https://openaccess.thecvf.com/content_CVPR_2020/html/Wu_MEBOW_Monocular_Estimation_of_Body_Orientation_in_the_Wild_CVPR_2020_paper.html
- Pertuz et al. 2013, focus measure operators, Pattern Recognition: https://doi.org/10.1016/j.patcog.2012.11.011
- Logitech RightLight 2 brief: https://download01.logitech.com/web/ftp/pub/pdf/cameras/rightLight2_innovation_brief_enu.pdf
- Logitech C922 specifications: https://support.logi.com/hc/en-us/articles/17368770389655-C922-Pro-Stream-Webcam-Technical-Specifications
- HIHO (this folder): `FOUR_CAM_OPTIMIZATION_RESEARCH_2026-07-03.md`, `SIX_CAMERA_SCALING_RESEARCH_2026-07-04.md`,
  `ART241_FIRST_RING_TEST_2026-11-16.md`, `LIVE_VIEWER_RESEARCH_2026-11-17.md`, `BOARD_READ_OVERLAY_DESIGN_2026-09-05.md`,
  `external/record_take.py`, `diagnostics/volume_noise_map.py`
