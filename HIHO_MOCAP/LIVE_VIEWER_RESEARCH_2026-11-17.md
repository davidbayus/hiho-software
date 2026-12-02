# Live Stick-Figure Preview: Research (2026-11-17)

**Status:** Research only. No code written, nothing installed, the add-on untouched. Written on the laptop. Updated the
same day with David's answers: the live view is a fun preview, never on during a recording; it may be a setup tool too;
and his pick for the first step (sections 3 and 7).

**David's words (2026-11-17):**

- The idea: "it could just be sticks ... the data points connected with lines"; "this isn't for anything important.
  This is just to help excite students"; "something to research."
- Fun only: "We don't need this to actually run during the recording. This is just something for students to engage
  with for fun."
- Setup: "the live viewer could have more uses. It could help with the camera setup ... in a class environment ...
  we'll have more pairs of eyes on it. So if people can watch the live viewer, they can see when the performer gets out
  of shot, and the stick figure starts getting sketchy with the noise ... We could have the performer practicing while
  we're setting up cameras, and we can see the movement stabilize from super super noisy to not noisy at all. And when
  we are not noisy at all, then we know we have optimal camera setup."
- First step: "that's really the first thing we could do ... when we do our cameras up, right? Like our first call of
  the cameras, that we should have live stick figure on, right? ... But then when we go to actually record, right, we
  drop that from the equation so we don't have any frame rate issues."

---

## The short answer

- **Your first step is the right one, and it is small.** Live 2D stick figures drawn on each camera's tile in Show
  Cameras, gone the moment Show Cameras closes for Record. The concrete recommendation is section 7.
- **"Gone at Record" is already how HIHO is built.** Show Cameras is its own program. Blender only lets Record or Record
  Calibration start after that program has completely exited, so the cameras and the computer are free again. I
  checked this in the code (section 6).
- **The tools are already installed.** The FreeMoCap 1.8.2 environment that runs Show Cameras already has MediaPipe and
  its "full" pose model. Measured today on this laptop, on pictures from yesterday's Art 241 take: about 13
  thousandths of a second per picture, the body found in every picture. With all six tiles that should give about 10
  updates a second per tile (a quick flip-book, fine for checking framing); with two tiles, about 30 (close to smooth).
  The live numbers are estimates from that measurement.
- **Can it be designed, built and tried by about Nov 30?** Yes, if the design doc is approved this week. It is one new
  overlay next to the board badge Show Cameras already draws, and one new switch that only the Show Cameras button
  turns on (section 7).
- **It has two jobs.** Fun: students watching themselves live, before and between takes. Setup: seeing when a camera
  cuts off the performer, while the cameras are going up. The setup job may be the bigger reason to build it.
  Yesterday's test had two cameras that saw the whole body only about half the time; live sticks would have shown that
  before recording (section 3).
- **FreeMoCap's "real-time viewer" is not a piece HIHO can borrow.** It is the real-time processing mode inside the
  FreeMoCap 2.0 desktop app. What Jon is building right now is development work in no release yet, and in FreeMoCap
  the live tracker stays on while you record, which HIHO will not do (section 1).

---

## 1. What FreeMoCap's real-time viewer is today

### Where it lives

| Piece | Where | In a release? |
|---|---|---|
| The real-time processing mode in the FreeMoCap 2.0 desktop app | the main FreeMoCap repo, every 2.0 alpha | **Yes**, alpha only. Latest is alpha.26, Nov 11, 2026 |
| Jon's "streaming" rework | an open pull request, branch `development-streaming` | **No**. Open, not merged |
| The `sfn26` branch: new real-time controls, live hand tracking, a stream other programs can read | a branch only | **No** |

The evidence:

- The 2.0 docs that ship with alpha.23 list a "Realtime 3D skeleton" feature, live 3D pose streamed to the app's
  viewport ([intro.mdx, alpha.23](https://github.com/freemocap/freemocap/blob/v2.0.0-alpha.23/freemocap-docs/docs/intro.mdx#L31)).
- The real-time code is in the latest release, alpha.26
  ([realtime folder at alpha.26](https://github.com/freemocap/freemocap/tree/v2.0.0-alpha.26/freemocap/core/pipeline/realtime)),
  and the alpha.26 notes add a hardware choice to both the real-time and the processing settings
  ([alpha.26 release](https://github.com/freemocap/freemocap/releases/tag/v2.0.0-alpha.26)).
- The releases still carry the project's warning that alphas are rough and can have data-affecting bugs
  ([alpha.26 release](https://github.com/freemocap/freemocap/releases/tag/v2.0.0-alpha.26)) and do not run on
  Intel Macs ([alpha.25 release](https://github.com/freemocap/freemocap/releases/tag/v2.0.0-alpha.25)).

**What you probably heard about** is Jon's current development work, not the shipped mode:

- **The streaming rework.** Jon opened it on Oct 15, 2026 and it is still open: 206 commits touching about 1,000
  files ([PR #925](https://github.com/freemocap/freemocap/pull/925)). It began as a way to feed live motion to other
  apps (the VMC format that VTuber-style tools use), and grew into a rework of live tracking, recording and playback.
  The pull request's summary (Jon notes it was machine-written) says the dev video showed live-rendering and startup
  problems plus jitter in the skeleton, and that the work is ready for testing, not a claim of better accuracy (same
  link). It has companion pull requests in
  the camera library ([skellycam #146](https://github.com/freemocap/skellycam/pull/146)) and the tracker library
  ([skellytracker #91](https://github.com/freemocap/skellytracker/pull/91)), both still open drafts. Jon walks
  through it in his YouTube video
  ["FreeMoCap Dev Update - 2026-10-15"](https://www.youtube.com/watch?v=kkj2Ba7TcHY). I did not watch the video;
  this is from the written pull requests.
- **The `sfn26` branch.** Its Nov 10 notes describe a "Real-time processing" start/stop button and a new
  "Processing settings" window ([SFN26-INTEGRATION.md](https://github.com/freemocap/freemocap/blob/sfn26/SFN26-INTEGRATION.md)).
  The Nov 14 commits add live hand tracking, and two Nov 13 commits are titled "push at sfn"
  ([sfn26 commits](https://github.com/freemocap/freemocap/commits/sfn26)). The Society for Neuroscience meeting runs
  Nov 14 to 18, 2026 ([SfN meetings page](https://www.sfn.org/meetings)), so this looks like a conference demo build.
  That last part is my guess from the name and the dates, not something the project says.
- **A stream other programs can read.** Merged into `sfn26` (not into a release) on Nov 10: the live stream can now
  be read by programs other than FreeMoCap, with a small Python kit that needs only two common libraries. The first
  outside user was a robot dashboard on a Raspberry Pi
  ([PR #932](https://github.com/freemocap/freemocap/pull/932)). This matters for Option 3 later.

### How the shipped real-time mode works

Read from the code in the latest release (alpha.26):

- **Cameras:** it takes the whole camera group, or any subset you pick
  ([realtime_router.py](https://github.com/freemocap/freemocap/blob/v2.0.0-alpha.26/freemocap/api/http/realtime/realtime_router.py#L25-L28)).
- **Tracker:** RTMPose whole-body by default (the same family HIHO's default Process uses), with a "find the person
  first" step, or MediaPipe in its light model as the other choice
  ([camera_node_config.py](https://github.com/freemocap/freemocap/blob/v2.0.0-alpha.26/freemocap/core/pipeline/realtime/camera_node_config.py#L67-L72)).
  One person only for now (same file, [line 83](https://github.com/freemocap/freemocap/blob/v2.0.0-alpha.26/freemocap/core/pipeline/realtime/camera_node_config.py#L83)).
- **Hardware:** it picks the fastest thing available on its own: NVIDIA graphics cards first, then Apple's CoreML on a
  Mac, then the plain processor
  ([realtime_skeleton_inference_node_config.py](https://github.com/freemocap/freemocap/blob/v2.0.0-alpha.26/freemocap/core/pipeline/realtime/realtime_skeleton_inference_node_config.py#L12)).
- **Calibration:** without one, you get 2D only (dots and lines on each camera picture). With one, it builds the 3D
  skeleton. It uses the most recent calibration and picks up a new one by itself
  ([realtime_aggregator_node.py](https://github.com/freemocap/freemocap/blob/v2.0.0-alpha.26/freemocap/core/pipeline/realtime/realtime_aggregator_node.py#L1-L13)).
- **Smoothing:** built in, on the 2D dots
  ([camera_node_config.py](https://github.com/freemocap/freemocap/blob/v2.0.0-alpha.26/freemocap/core/pipeline/realtime/camera_node_config.py#L95))
  and as fixed bone lengths in 3D
  ([realtime_aggregator_node.py](https://github.com/freemocap/freemocap/blob/v2.0.0-alpha.26/freemocap/core/pipeline/realtime/realtime_aggregator_node.py#L1-L13)).
- **Camera speed:** it is tuned for 30-a-second cameras
  ([camera_node_config.py](https://github.com/freemocap/freemocap/blob/v2.0.0-alpha.26/freemocap/core/pipeline/realtime/camera_node_config.py#L23)).
  HIHO records at 60.
- **During a take:** starting a mocap recording leaves the live tracker running
  ([mocap_router.py](https://github.com/freemocap/freemocap/blob/v2.0.0-alpha.26/freemocap/api/http/mocap/mocap_router.py#L201-L208)).
  Only a calibration recording pauses it, and the code explains why: "Skeleton inference is the realtime throughput
  bottleneck"
  ([realtime_pipeline.py](https://github.com/freemocap/freemocap/blob/v2.0.0-alpha.26/freemocap/core/pipeline/realtime/realtime_pipeline.py#L378-L386)).
  The `sfn26` branch is the same
  ([realtime_pipeline.py on sfn26](https://github.com/freemocap/freemocap/blob/sfn26/freemocap/core/pipeline/realtime/realtime_pipeline.py)).

### How fast is it?

**Nobody has published a live frame rate.** The closest numbers are Jon's own Mac tests from Nov 3 to 6, on a Mac mini
with an M4 Pro chip:

- RTMPose using Apple's CoreML handled about **80 camera pictures a second**. With the plain processor only, about
  **19** ([COREML-RESULTS](https://github.com/freemocap/freemocap/blob/sfn26/benchmarks/COREML-RESULTS-2026-11-03.md)).
- Those numbers come from processing recorded video, and the test notes themselves warn against reading them as live
  speed ([MAC-WINDOWS](https://github.com/freemocap/freemocap/blob/sfn26/benchmarks/MAC-WINDOWS-2026-11-06.md)).
- Their camera tests only tried 30 a second; the 60 and 90 modes were never run. One of their two Mac cameras could
  not hold 30 a second in that test (same link).

**Your laptop** is a plain M4 with 16 GB (checked on the laptop today), a step below the M4 Pro. HIHO's own
measurement on it (from processing recorded takes, not live): RTMPose through FreeMoCap 2.0 handles about **50 camera pictures a second, all six cameras
added together** ([MULTI_ACTOR_RESEARCH_2026-09-19.md](MULTI_ACTOR_RESEARCH_2026-09-19.md#L86)). Split six ways,
that is about 8 pictures a second per camera. Split two ways, about 25.

**Is Discord the only source?** No. Everything above is on GitHub. I did not log in anywhere or post anything.

---

## 2. How HIHO pops up its windows today

**Blender never touches the cameras.** When a student clicks Show Cameras, Record Mocap, or Record Calibration,
Blender starts a separate Python program, `external/record_take.py`, inside the FreeMoCap 1.8.2 environment. That
program opens its own window. This is what lets HIHO run on current Blender
([external_capture.py, top](operators/external_capture.py#L1-L13);
[record_take.py, top](external/record_take.py#L1-L24)).

- The window is OpenCV's plain picture window, drawing a grid of small square tiles, three across
  ([record_take.py](external/record_take.py#L42-L43)). The Show Cameras version is the `_preview` part
  ([record_take.py](external/record_take.py#L421)).
- **One camera window at a time is already enforced.** Blender refuses to open a second camera window while one is
  open, and greys out Show Cameras, Record Mocap and Record Calibration until it closes
  ([external_capture.py](operators/external_capture.py#L108), [line 131](operators/external_capture.py#L131),
  [line 149](operators/external_capture.py#L149), [line 180](operators/external_capture.py#L180);
  [calibration.py](operators/calibration.py#L111)).
- The processing jobs are separate programs too, with no window. They run in their own group so Cancel can stop
  everything they started ([external_runner.py](core/external_runner.py#L72-L76)).
- **Show Cameras already runs a live check on every tile:** the board badge reads the calibration board about 3
  times a second ([record_take.py](external/record_take.py#L204-L213)). A body overlay would sit beside it. Show
  Cameras opens the cameras in the same mode as recording, 1280 by 720 at 60 a second, so what you frame is what
  you record ([camera_manager.py](core/camera_manager.py#L25-L26); [record_take.py](external/record_take.py#L421-L428)).
- You also have two hand-run launchers that call the same script with the same environment, outside Blender:
  [HIHO_Camera_Preview.command](HIHO_Camera_Preview.command) and [HIHO_Record.command](HIHO_Record.command).

**What runs where:**

| Button or job | Program | Environment |
|---|---|---|
| Show Cameras (the picker window) | `external/record_take.py --preview` | FreeMoCap 1.8.2 |
| Record Mocap (countdown + REC window) | `external/record_take.py --show` | FreeMoCap 1.8.2 |
| Record Calibration | `external/record_take.py` | FreeMoCap 1.8.2 |
| Solve and score the calibration | `external/calibrate.py`, `external/score_calibration.py` | FreeMoCap 1.8.2 |
| Process Mocap, RTMPose (the default) | `external/process_take_fmc2.py` | FreeMoCap 2.0 alpha.23 |
| Process Mocap, MediaPipe | `external/process_take.py` | FreeMoCap 1.8.2 |
| Map the Volume | `external/volume_map.py` | FreeMoCap 1.8.2 |

Sources: [external_capture.py](operators/external_capture.py#L197-L201), [calibration.py](operators/calibration.py#L95-L99),
[process.py](operators/process.py#L140-L148), [volume_map.py](operators/volume_map.py#L39-L56). The two
environments are set once per machine in the add-on preferences ([properties.py](properties.py#L256-L280)).

What is already inside them (checked today, nothing installed): the 1.8.2 environment has OpenCV 4.8.1 and
MediaPipe 0.10.14. The 2.0 environment's tracker can use Apple's CoreML. HIHO's folder also already holds MediaPipe's
light pose model, in [mediapipe_models/](mediapipe_models/).

**Prior art in your own work:** PPParty V2 already did live single-webcam body tracking, as a separate Python program
outside Blender with its own preview window, streaming into Blender. It held a steady 30 pictures a second on an M3 Mac with body and hands
tracked together ([mediapipe_sender.py](../PPPARTY_V2/mediapipe_sender.py)), and 24 to 26 on a laptop
([BENCHMARKS.md](../PPPARTY_V2/BENCHMARKS.md#L28)).

**Also consistent with the plan:** the wrapper doc says HIHO is not a real-time performance tool and the take is captured and
baked ([wrapper architecture, section 3.2](HIHO_MOCAP_WRAPPER_ARCHITECTURE.md#L98)). A preview that saves nothing does not
change that. The same doc left open whether a preview should live inside Blender or in a separate window
([section 11.8, question 5](HIHO_MOCAP_WRAPPER_ARCHITECTURE.md#L510)); HIHO has since gone with separate windows.

---

## 3. Two jobs for a live view: fun and setup

### Fun: a preview mode, before and between takes

The goal is students watching themselves move as sticks, live. It never runs during a real take. Easy to start and fun to
watch matter more than accuracy or smoothness. That points to the simplest version: sticks drawn right on the camera
pictures students already see in Show Cameras, with nothing to set up first. A "sticks on black" view, big on a
projector, is the most "just sticks" form of your idea; whether to offer it is your call (section 7).

### Setup: catch framing problems while the cameras go up

**What happened yesterday.** In the first Art 241 test, four cameras saw the whole body 98 to 100% of the take, but
the lowest camera only 42% and the closest one 56%. Both cut off the head and shoulders even with you crouched, and
the left shoulder point flew off in 60 frames
([ART241_FIRST_RING_TEST_2026-11-16.md](ART241_FIRST_RING_TEST_2026-11-16.md#L76-L80)). Live sticks on those two
tiles would have shown a missing head and a jumpy shoulder while you were still placing cameras.

The setup job splits into two stages, because moving a camera breaks the calibration:

**Stage A, before calibrating (cameras still moving): live 2D sticks on each tile, no calibration needed.**

- Each switched-on camera's tile gets its own stick figure.
- A simple "whole body in frame" badge per tile, like the board badge: green when the head, both hands and both feet
  are inside the picture with a small margin, amber naming what is cut off ("head cut", "feet cut"). MediaPipe gives
  33 body points per picture, including the nose, ears, wrists, heels and toes, each with a "how sure" score
  ([MediaPipe pose guide](https://ai.google.dev/edge/mediapipe/solutions/vision/pose_landmarker)), which is what the
  badge would read.
- It could also show how much of the last few seconds each camera saw the whole body, the live cousin of yesterday's
  42% and 56%.
- This automates your manual check (arms up, then crouch, while watching Show Cameras): the performer warms up in the
  middle, everyone watches the tiles, and a camera gets moved until its badge stays green.

**Stage B, after calibrating (cameras locked): a live 3D figure to map the clean area.**

- Once the ring is calibrated, a live 3D stick figure from several cameras lets the performer walk toward the edges
  and everyone sees where the figure starts to shake. That maps the clean area live; at BASEMENT it was about 0.75 to
  1 m from the center ([VOLUME_MAP_DESIGN_2026-07-18.md](VOLUME_MAP_DESIGN_2026-07-18.md#L10),
  [ART241 run sheet](ART241_FIRST_RING_TEST_2026-11-16.md#L173)).
- HIHO already has a definition of "clean" for this: Map the Volume calls a spot clean when its shake is no more than
  twice the shake at the center ([volume_map.py](external/volume_map.py#L11-L13), [line 35](external/volume_map.py#L35)).
  A live version could use the same rule.
- If a camera has to move in Stage B, the calibration is gone: back to Stage A, then recalibrate.
- Stage B is Option 3 below, much bigger work, and not part of the first step.

**Two cautions, stated plainly:**

1. **Live sticks will always shake more than the processed take.** The live view uses a lighter model, sees each
   picture once, and has none of the processing's clean-up. So "not noisy at all" can never mean perfectly calm. It
   needs a defined threshold. In Stage A the threshold is simple and mostly about framing (whole body in, figure not
   breaking up). In Stage B it should be relative, like Map the Volume's "no more than twice the center", not an
   absolute number. In Stage A, a shaky 2D figure on one tile tells you about that camera's framing, light or
   distance; it cannot tell you how good the ring is in 3D. That is Stage B's job.
2. **A calm figure does not prove the calibration is right.** A flipped floor once scored GOOD
   ([GROUNDPLANE_SANITY_CHECK_DESIGN_2026-07-04.md](GROUNDPLANE_SANITY_CHECK_DESIGN_2026-07-04.md#L5-L10)). The
   calibration quality number and the floor check still have to pass first
   ([ART241 run sheet](ART241_FIRST_RING_TEST_2026-11-16.md#L169)). Live sticks check framing and coverage; they do
   not replace those checks.

**How it fits ART 175.** Students learn to design a ring for a specific performance. Stage A makes that visible: a team
moves a camera and the whole class sees, on the projector, whether the performer stays whole in that view. Stage B
(later) would let them walk their choreography's edges and tape the clean floor. "More pairs of eyes" is exactly what
a shared live window gives.

---

## 4. Three ways to build it, as a preview mode

All three are previews: on before and between takes, off for real takes. Speeds are for this laptop and are estimates
unless marked measured.

### Option 1: open FreeMoCap 2.0's own app (no code)

- **What it needs:** the FreeMoCap 2.0 desktop app installed beside HIHO
  ([download page](https://freemocap.org/download.html)), and HIHO's camera windows closed so only one program holds
  the cameras. Without a calibration it shows 2D sticks on each camera picture; for 3D it needs a calibration it
  recognizes (whether it takes HIHO's 1.8.2 calibration file is untested).
- **How fast:** about 8 pictures a second per camera with six on, about 25 with two (from HIHO's RTMPose measurement in
  section 1, not a live test).
- **Easy to start?** No: a second app, a camera hand-over, and its own settings.
- **Fun to watch?** Yes, especially its 3D view once calibrated.
- **What could go wrong:** it is an alpha that Jon is reworking right now; two programs can fight over the cameras;
  FreeMoCap 2.0 has had trouble telling cameras apart, and an August alpha recorded every connected camera whatever you
  picked ([FreeMoCap V2 notes](FREEMOCAP_V2_STREAM_NOTES_2026-07-06.md#L30-L31),
  [#863 in the same notes](FREEMOCAP_V2_STREAM_NOTES_2026-07-06.md#L103-L105)); students could record in the wrong
  app; one more install on every classroom Mac.
- **Off for real takes?** Only by habit (quit it before recording in HIHO). FreeMoCap keeps its live tracker on during
  its own recordings by design, and HIHO cannot grey anything out in another app. Fine for you to look at once; not
  for students.

### Option 2: live sticks in Show Cameras (your pick)

- **What it is:** a body overlay on each switched-on tile of Show Cameras, beside the board badge, plus the "whole body
  in frame" badge from Stage A. Q closes the window as today, before Record.
- **What it needs:** nothing new installed (MediaPipe and its full pose model are already in the 1.8.2 environment,
  section 5); no calibration; the same "one camera window at a time" lock that already exists; a design doc first.
- **How fast (measured base, estimated live):** about 10 updates a second per tile with six tiles, about 30 with two
  (section 5). The cameras run at 60, so the overlay simply skips pictures, which is fine for a preview.
- **Easy to start?** Yes: it is the Show Cameras button students already press first.
- **Fun to watch?** Yes, on the camera pictures; more so as "sticks on black" on a projector.
- **What could go wrong:** the live figure wobbles and can lose a limb when the performer is small in a wide camera
  (fine for fun, and for setup that wobble is the signal); students may read the live sticks as the take's quality, so
  say it out loud: the processed take is better (on his July stream Jon himself called real-time a toy next to
  processing, [FreeMoCap V2 notes](FREEMOCAP_V2_STREAM_NOTES_2026-07-06.md#L25-L28)); the board badge and the body
  overlay share the same window loop, so with the board up both slow a little; the first launch pauses while the model
  loads.
- **Off for real takes?** Yes, by construction (section 6).

### Option 3: live 3D sticks from the calibrated ring (Stage B, later)

- **What it is:** three to six cameras tracked, combined through the calibration into one 3D figure, shown turning in
  its own window.
- **What it needs:** a current calibration; the 3D combining step (cheap: Jon's tests put it at a couple of
  thousandths of a second per snapshot,
  [MAC-WINDOWS](https://github.com/freemocap/freemocap/blob/sfn26/benchmarks/MAC-WINDOWS-2026-11-06.md)); the most new
  code of the three.
- **How fast:** about 10 snapshots a second with MediaPipe on all six cameras (section 5), enough for a slow walk to the
  edges.
- **Easy to start?** Medium: only after a good calibration, and cameras must not move.
- **Fun to watch?** The most fun of the three.
- **What could go wrong:** the heaviest load (fans, heat) and the biggest temptation to leave it on into a take;
  streaming into Blender would add Blender's own slowdowns, which is where PPParty V1's frame-rate cliff lived
  ([PPParty V2 design](../PPPARTY_V2/V2_DESIGN.md#L24)); and it duplicates what Jon is building now. Your rule on
  upstream work is "watch, don't duplicate"
  ([pre-basement research](PRE_BASEMENT_CAPTURE_RESEARCH_2026-07-01.md#L47)); since his stream is now designed for
  outside programs (PR #932, section 1), reading it later may beat building our own.
- **Off for real takes?** Yes, with the same lock as Option 2, but with the most at stake.

### Side by side

| | Option 1: FreeMoCap app | Option 2: sticks in Show Cameras | Option 3: live 3D ring |
|---|---|---|---|
| Easy to start | no | **yes** (the first button) | medium (after calibration) |
| Fun to watch | yes | yes | most |
| Helps camera setup | a little | **yes** (Stage A) | **yes** (Stage B) |
| New code | none | small | large |
| New installs | a whole app | none | none |
| Calibration needed | only for 3D | no | yes |
| Rough speed on this laptop | 8 to 25 a second | about 10 (six tiles) to 30 (two) | about 10 a second |
| HIHO can switch it off for takes | **no** | **yes** | **yes** |
| Ready for ART 175 in spring | not as a student tool | yes, if built by Nov 30 | no |

---

## 5. Which pose model, and how fast

Show Cameras runs in the FreeMoCap 1.8.2 environment (section 2). What is there, and what is lighter:

| Model | Where it is | Speed on this laptop | Notes |
|---|---|---|---|
| **MediaPipe pose, "full"** | **installed** in the 1.8.2 environment | **measured: about 13 thousandths of a second per picture, about 77 pictures a second** | Body found in all 240 test pictures. **Recommended.** |
| MediaPipe pose, "heavy" | installed in the 1.8.2 environment | measured: about 50 thousandths, about 20 a second | Too slow for six live tiles. |
| MediaPipe pose, "lite" | the file is in HIHO's [mediapipe_models/](mediapipe_models/) folder, **not** in the environment | not measured; MediaPipe's lightest | Using it means placing the file into the environment first, an install step to plan, not to do now ([STEP_4B_BUILD_REPORT.md](STEP_4B_BUILD_REPORT.md#L34-L36)). |
| RTMPose "rtmw-x" (heavy, what Process uses) | the FreeMoCap 2.0 environment only | about 60 pictures a second in processing (your Nov 16 take: 21,600 pictures in about 5.7 minutes) | A different environment from Show Cameras. |
| RTMPose "rtmw-l-m" (lighter) | listed by FreeMoCap 2.0, not downloaded on this laptop | not measured | Same environment problem, plus a download. |
| RTMPose "rtmpose-m" (body only) | the model file is cached from an old test, the library that runs it is not installed | not measured | Same problem. |

How I measured: 240 pictures from camera 0 of yesterday's take (`HIHO_ALL/HIHO_CAPTURES/2026-11-16_16-01-48`),
run through MediaPipe in the 1.8.2 environment one after another, the way a live window would. Recorded pictures, not
live cameras. Where the files are: MediaPipe's own folder in the 1.8.2 environment holds the full and heavy pose models
but not lite (checked today). The RTMPose files were found in the laptop's model caches. Your 21,600-picture figure is
from the Nov 16 processing run.

**What that means live, with all six tiles on:** six pictures at about 13 thousandths each is about a twelfth of a
second, plus drawing the window and the board badge, so roughly 10 updates a second per tile. With two tiles on,
about 30. A flip-book rate is fine for framing. If it feels slow, the overlay can update half the tiles on each pass.

---

## 6. The hard rule: preview on before and between takes, off for real takes

**Why it matters:** tracking is heavy work, and a recorder that falls behind does not always say so.

- Audit item **C7**: Record is still allowed while Process or Solve runs, and RTMPose runs six trackers at once, so a
  take recorded then "may drop frames (not measured)" ([AUDIT_2026-09-25.md](AUDIT_2026-09-25.md#L248-L250)). The
  code today only checks for an open camera window before allowing Record, not for processing
  ([external_capture.py](operators/external_capture.py#L180-L181)).
- Audit item **C3**: if every camera runs slow together, the take is saved as if it were a normal 60, with no warning
  ([AUDIT_2026-09-25.md](AUDIT_2026-09-25.md#L220-L224)). I did not re-check whether that has been fixed since.
- It has happened: with other heavy apps open on Aug 22, the recording would not stop and two cameras dropped to 25 a
  second ([ART241 run sheet](ART241_FIRST_RING_TEST_2026-11-16.md#L155-L156)); takes on Aug 1, Aug 22 and Sept 5 came
  in slow ([record_take.py](external/record_take.py#L44-L46)).
- FreeMoCap's own code calls the live tracker the bottleneck (section 1).

**Confirmed in the code: when Show Cameras closes, the cameras and the computer are fully free before Record or Record
Calibration can start.**

1. Closing Show Cameras (Q) stops every camera thread and releases every camera, then closes the window
   ([record_take.py](external/record_take.py#L421-L493); [camera_manager.py](core/camera_manager.py#L256-L264)), and
   the program exits. A pose model running inside that program goes with it.
2. Blender treats the window as finished only once the program has actually exited: it reads until the program's
   output closes, then waits for the exit ([external_runner.py](core/external_runner.py#L320-L341)). It also clears
   any old "done" file before launching, so a stale one cannot fake it
   ([external_runner.py](core/external_runner.py#L249-L263)).
3. Only then does Blender free the one camera-window seat
   ([external_capture.py](operators/external_capture.py#L96-L100)), and that seat is what un-greys Record Mocap and
   Record Calibration ([external_capture.py](operators/external_capture.py#L180-L181),
   [calibration.py](operators/calibration.py#L111)).
4. Record and Record Calibration are separate launches of the same script with their own switches
   ([external_capture.py](operators/external_capture.py#L197-L201), [calibration.py](operators/calibration.py#L127-L131)),
   so a body overlay that only the Show Cameras button asks for can never ride along into a recording.

**One thing to know:** the board badge is not Show-Cameras-only. Record Calibration also turns it on, on purpose, so
the badge counts board reads during the calibration take, sampling every camera about 3 times a second
([calibration.py](operators/calibration.py#L127-L131); [record_take.py](external/record_take.py#L204-L213)). That
light check is part of the calibration design. The body overlay must not follow it there: calibration recordings need
clean frames too.

**The guards for Options 2 and 3:**

1. **Show Cameras only.** A new switch that only the Show Cameras button passes; Record Mocap and Record Calibration
   never do.
2. **One seat.** Already exists: the live window can never be open while either Record runs, and both stay greyed out
   while it is open.
3. **Finish C7.** Grey out Show Cameras and both Records while Process or Solve runs, with hover text saying why, as
   the audit proposed ([AUDIT_2026-09-25.md](AUDIT_2026-09-25.md#L248-L250)). Separate from the first step, but it
   belongs in the same rule.
4. **The hand-run launchers.** [HIHO_Camera_Preview.command](HIHO_Camera_Preview.command) bypasses Blender's lock; it
   should keep running without the body overlay, or refuse to start while a recording is in progress. A design-doc
   detail.
5. **Teach it.** "Live sticks are the warm-up, never the take." One line in the run sheet.

Still to test on real hardware: a quick close-then-Record with the overlay on (does any camera stay busy for a
moment?), and whether macOS lets two programs hold one camera. The audit already lists "recording during processing
drops frames" as needing a live run ([AUDIT_2026-09-25.md](AUDIT_2026-09-25.md#L437-L439)).

---

## 7. Recommendation: the first step

**Build Option 2, Stage A only: live 2D stick figures on the switched-on tiles of Show Cameras, with a "whole body in
frame" badge, gone when Show Cameras closes.**

**What it is, in the window you already use:**

- On each switched-on tile: the performer's stick figure drawn over the camera picture, and a small badge under the
  board badge: green "whole body" or amber "head cut" / "feet cut" / "hands cut".
- Excluded tiles (right-click) get no sticks, the same way the board count already ignores them
  ([record_take.py](external/record_take.py#L231-L241)).
- Optional, your call: a key that switches the sticks on and off, and a "sticks on black" view for fun and the
  projector.

**Where it lives (described for the design doc, not built):** a body reader that sits beside the board reader in
`external/record_take.py` (the board reader is `_BoardReader`,
[record_take.py](external/record_take.py#L204-L213); the Show Cameras window is `_preview`,
[record_take.py](external/record_take.py#L421)), switched on by one new switch on the Show Cameras launch
(`HIHO_MOCAP_OT_preview_cameras`, which today passes `--preview --board-overlay`,
[external_capture.py](operators/external_capture.py#L152-L160)). The design behind the board badge is
[BOARD_READ_OVERLAY_DESIGN_2026-09-05.md](BOARD_READ_OVERLAY_DESIGN_2026-09-05.md).

**Environment and model:** the FreeMoCap 1.8.2 environment that Show Cameras already runs in, with MediaPipe's "full"
pose model, already installed there (section 5). Nothing to install.

**Live rate:** about 10 updates a second per tile with six tiles, about 30 with two (estimates from today's
measurement, section 5).

**Off at Record:** already true by construction, confirmed in the code (section 6). The new switch must never be added
to Record Mocap or Record Calibration.

**By about Nov 30?** Yes, it is small enough, if:

- the design doc is written and you approve it this week (it is one overlay, one switch, one badge);
- the build stays one change, tested on recorded video first and then on the live ring;
- it gets one real try at a ring session before the 30th (BASEMENT, or 241 if the kit is still up).

What could push it: the live window turning out slower than the measurement (the fallback is updating half the tiles
per pass); MediaPipe on live cameras behaving differently from recorded pictures; or finding we want the lite model,
which means an install step to plan first.

**Questions for you before the design doc:**

1. Sticks on every switched-on tile, or only some?
2. "Whole body in frame" margin: how strict? (A small margin, say a few percent of the picture, is a starting
   guess.)
3. Should the voice announce it, like the board count ("five cameras see all of you"), for a solo performer who
   cannot see the screen?
4. Want a "sticks on black" view for the fun side, now or later?
5. Stage B (live 3D, mapping the clean area) and finishing C7: later, as separate steps?

---

## Sources

**Upstream (FreeMoCap on GitHub, read 2026-11-17, no login):**
- Releases: [all releases](https://github.com/freemocap/freemocap/releases),
  [alpha.26](https://github.com/freemocap/freemocap/releases/tag/v2.0.0-alpha.26),
  [alpha.25](https://github.com/freemocap/freemocap/releases/tag/v2.0.0-alpha.25)
- Docs shipped with alpha.23: [intro.mdx](https://github.com/freemocap/freemocap/blob/v2.0.0-alpha.23/freemocap-docs/docs/intro.mdx#L31)
- Real-time code at alpha.26: [camera_node_config.py](https://github.com/freemocap/freemocap/blob/v2.0.0-alpha.26/freemocap/core/pipeline/realtime/camera_node_config.py),
  [realtime_aggregator_node.py](https://github.com/freemocap/freemocap/blob/v2.0.0-alpha.26/freemocap/core/pipeline/realtime/realtime_aggregator_node.py),
  [realtime_skeleton_inference_node_config.py](https://github.com/freemocap/freemocap/blob/v2.0.0-alpha.26/freemocap/core/pipeline/realtime/realtime_skeleton_inference_node_config.py),
  [realtime_pipeline.py](https://github.com/freemocap/freemocap/blob/v2.0.0-alpha.26/freemocap/core/pipeline/realtime/realtime_pipeline.py),
  [realtime_router.py](https://github.com/freemocap/freemocap/blob/v2.0.0-alpha.26/freemocap/api/http/realtime/realtime_router.py),
  [mocap_router.py](https://github.com/freemocap/freemocap/blob/v2.0.0-alpha.26/freemocap/api/http/mocap/mocap_router.py)
- Development work: [PR #925](https://github.com/freemocap/freemocap/pull/925),
  [PR #932](https://github.com/freemocap/freemocap/pull/932),
  [skellycam #146](https://github.com/freemocap/skellycam/pull/146),
  [skellytracker #91](https://github.com/freemocap/skellytracker/pull/91),
  [sfn26 commits](https://github.com/freemocap/freemocap/commits/sfn26),
  [SFN26-INTEGRATION.md](https://github.com/freemocap/freemocap/blob/sfn26/SFN26-INTEGRATION.md),
  [realtime-loop.md](https://github.com/freemocap/freemocap/blob/sfn26/current-work-plans/02-pipeline/realtime-loop.md)
- Benchmarks: [COREML-RESULTS-2026-11-03.md](https://github.com/freemocap/freemocap/blob/sfn26/benchmarks/COREML-RESULTS-2026-11-03.md),
  [MAC-WINDOWS-2026-11-06.md](https://github.com/freemocap/freemocap/blob/sfn26/benchmarks/MAC-WINDOWS-2026-11-06.md)
- Video (title and date only, not watched): [FreeMoCap Dev Update - 2026-10-15](https://www.youtube.com/watch?v=kkj2Ba7TcHY)
- Other: [docs.freemocap.org WebSocket API page](https://docs.freemocap.org/reference/websocket-api) (the only docs
  page about live data), [FreeMoCap download page](https://freemocap.org/download.html),
  [SfN meetings page](https://www.sfn.org/meetings),
  [MediaPipe pose landmarker guide](https://ai.google.dev/edge/mediapipe/solutions/vision/pose_landmarker)

**HIHO (this folder):** [external_capture.py](operators/external_capture.py), [record_take.py](external/record_take.py),
[calibration.py](operators/calibration.py), [process.py](operators/process.py), [volume_map.py](operators/volume_map.py),
[external_runner.py](core/external_runner.py), [camera_manager.py](core/camera_manager.py), [properties.py](properties.py),
[external/volume_map.py](external/volume_map.py), [AUDIT_2026-09-25.md](AUDIT_2026-09-25.md),
[ART241_FIRST_RING_TEST_2026-11-16.md](ART241_FIRST_RING_TEST_2026-11-16.md),
[BOARD_READ_OVERLAY_DESIGN_2026-09-05.md](BOARD_READ_OVERLAY_DESIGN_2026-09-05.md),
[GROUNDPLANE_SANITY_CHECK_DESIGN_2026-07-04.md](GROUNDPLANE_SANITY_CHECK_DESIGN_2026-07-04.md),
[VOLUME_MAP_DESIGN_2026-07-18.md](VOLUME_MAP_DESIGN_2026-07-18.md), [STEP_4B_BUILD_REPORT.md](STEP_4B_BUILD_REPORT.md),
[HIHO_MOCAP_WRAPPER_ARCHITECTURE.md](HIHO_MOCAP_WRAPPER_ARCHITECTURE.md), [CAMERA_MANAGER_DESIGN.md](CAMERA_MANAGER_DESIGN.md),
[FREEMOCAP_V2_STREAM_NOTES_2026-07-06.md](FREEMOCAP_V2_STREAM_NOTES_2026-07-06.md),
[MULTI_ACTOR_RESEARCH_2026-09-19.md](MULTI_ACTOR_RESEARCH_2026-09-19.md),
[PRE_BASEMENT_CAPTURE_RESEARCH_2026-07-01.md](PRE_BASEMENT_CAPTURE_RESEARCH_2026-07-01.md),
[V2_CHANGEOVER_DESIGN_2026-09-18.md](V2_CHANGEOVER_DESIGN_2026-09-18.md).

**PPParty V2 (prior art):** [mediapipe_sender.py](../PPPARTY_V2/mediapipe_sender.py),
[BENCHMARKS.md](../PPPARTY_V2/BENCHMARKS.md), [V2_DESIGN.md](../PPPARTY_V2/V2_DESIGN.md).

**Checked or measured on the laptop today, nothing changed:** the chip (Apple M4, 16 GB); OpenCV 4.8.1 and MediaPipe
0.10.14 in the 1.8.2 environment; which MediaPipe pose models that environment holds (full and heavy, not lite);
CoreML available to the 2.0 environment's tracker; the RTMPose model files in the laptop's caches; MediaPipe full
and heavy timed on 240 pictures from the Nov 16 take (scratch script outside the repo); the local alpha.23 copy's
real-time code matches the GitHub release.
