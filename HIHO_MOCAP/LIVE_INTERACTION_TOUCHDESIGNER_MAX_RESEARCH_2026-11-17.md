# Live Interaction: HIHO Gear into TouchDesigner and Max (Research, 2026-11-17)

**Status:** Research only. No code written, nothing installed, the add-on untouched. Written on the laptop. Companion
to [LIVE_VIEWER_RESEARCH_2026-11-17.md](LIVE_VIEWER_RESEARCH_2026-11-17.md), which covers the live stick-figure
preview; read that first.

**David's words (2026-11-17):** "We have a lot of students working with Touch Designer as well, and Max. So there is
in the department a big desire for live interaction. Unfortunately, as a filmmaker, that is not my cup of tea, so I'm
not as interested in that professionally. But for my students, I think it would be well worth us doing research as
well on how the current HiHo setup could be, and when I mean that, I mean our gear, right? Could be also plugged into a
custom Touch Designer add-on, or Max setup." He added that this "goes all the way back to Green Room."

---

## The short answer

- **The gear on its own: yes, for one or two cameras, today, for free, in TouchDesigner.** Plug a C922 into a Mac, open
  TouchDesigner's free licence, and add the free MediaPipe plugin: live body tracking from one webcam, on a Mac,
  offline. Max is paid and has only old (2023) body-tracking examples. **Six cameras tracked at once in TouchDesigner
  or Max is not realistic on one laptop:** each camera needs its own tracker, nobody has published six USB webcams
  working that way on a Mac, and the same USB rules apply.
- **HIHO's calibrated 3D skeleton streamed live into TouchDesigner or Max: nothing does this yet.** FreeMoCap has no
  OSC, TouchDesigner or Max bridge. Jon's open streaming work lists VMC output (a format built on OSC) as follow-up
  work, not done yet. HIHO could build its own: the live 3D figure from the viewer doc (its Option 3), sending body points out over
  OSC, which both programs read. That is the biggest piece of work in either doc.
- **The Green Room / PPParty "OSC receiver" was never actually OSC.** Despite the file name, it decoded the Live Link
  Face app's own data and PPParty's own packets. What carries over is the shape (a separate tracking program sending
  data over the network) and PPParty's MediaPipe sender loops, not the data format.
- **The take rule still holds.** Live interaction is its own mode, never during a HIHO take. A camera serves one
  program at a time: either TouchDesigner/Max has it, or HIHO is recording with it.

**Recommendation:**

1. **Build nothing for this before the December lock-in.** It is not on ART 175's path, and Live Sticks comes first.
   (Update, same day: Live Sticks is now being built as a separate experiment outside the add-on, in
   `SOFTWARE/HIHO_EXPERIMENTS/LIVE_STICKS_2026-11-17/`. This doc does not touch it.)
2. **Cheap now, no code:** a 15-minute test of one C922 into TouchDesigner's free licence with the MediaPipe plugin,
   on any student's Mac. If it works, the deliverable is a one-page student handout, "Borrow a HIHO camera for
   TouchDesigner", not software.
3. **If the Live Sticks experiment works,** the cheapest first bridge is an OSC output added to that experiment: one
   camera's 2D sticks sent to TouchDesigner or Max on the same Mac. Being outside the add-on, it can be tried without
   touching HIHO, and it is the same step PPParty's senders would need (section 2, prior art). Only between takes,
   never during one (section 3). Your call, after the experiment has been judged.
4. **Later (summer at the earliest):** decide between a small "HIHO Live Out" (HIHO's live figure sent as OSC) and
   waiting for FreeMoCap's own VMC output, then writing a recipe for it. Your standing rule on upstream work is "watch,
   don't duplicate" ([pre-basement research](PRE_BASEMENT_CAPTURE_RESEARCH_2026-07-01.md#L47)). A good club or
   CS-student project either way.

---

## 1. Level 1: the gear on its own, straight into TouchDesigner or Max

### The gear and its USB rules

Six Logitech C922s, powered hubs, the M4 laptop. The rules, from HIHO's own testing:

- Two C922s at 1280 by 720, 60 a second, fit on one USB "lane"; four on one lane failed. This laptop has three
  independent lanes, one per port, so six cameras means two per port
  ([SIX_CAMERA_SCALING_RESEARCH_2026-07-04.md](SIX_CAMERA_SCALING_RESEARCH_2026-07-04.md#L63-L72)).
- Two cameras per powered hub, hubs carry cameras only, one hub per laptop port
  ([ART241 run sheet](ART241_FIRST_RING_TEST_2026-11-16.md#L148-L149)).
- C922s slow themselves to about 30 a second in dim light
  ([ART241 run sheet](ART241_FIRST_RING_TEST_2026-11-16.md#L151-L152)).

These are physics, not software: TouchDesigner and Max face exactly the same limits. A student Mac with fewer ports
holds fewer cameras at 60. Field reports from other Apple Silicon Macs (not HIHO's kit) describe two to four USB
webcams working at once, helped by lower resolutions and spreading cameras across ports
([OBS forum thread](https://obsproject.com/forum/threads/problems-using-5-usb-cameras-in-obs-with-a-macbook-pro-m1.145681)).

### TouchDesigner on a Mac

- **Runs on Apple Silicon**, recommended by the maker, macOS 13 or later
  ([System Requirements](https://derivative.ca/UserGuide/System_Requirements)).
- **Webcams:** each camera is a Video Device In TOP, using Apple's own camera system on a Mac. Several cameras can
  stream at once with several of these; the page states no limit on how many
  ([Video Device In TOP](https://derivative.ca/UserGuide/Video_Device_In_TOP)).
- **Identical cameras can swap places** after a restart, a known TouchDesigner forum problem
  ([forum thread](https://forum.derivative.ca/t/multiple-identical-webcams-keeping-them-in-order/186711)). HIHO's
  camera picker exists for the same reason; TouchDesigner students would need their own fix.
- **Body tracking on a Mac: the MediaPipe plugin.** Free (MIT licence), maintained (latest release Nov 6, 2026),
  about 2,900 stars ([repo](https://github.com/torinmb/mediapipe-touchdesigner),
  [releases](https://github.com/torinmb/mediapipe-touchdesigner/releases)). From its README: it runs on Mac and PC with
  no installation; it runs MediaPipe inside a built-in web browser with graphics-card help; the models are stored
  inside it, so it works offline; input is limited to 720p; you pick one webcam from a drop-down; the browser adds at
  least 3 frames of delay; and the tracking is heavy on both the processor and the graphics chip (same link). It publishes no frame rate,
  and does not say whether several copies can track several cameras at once.
- **Body tracking that does NOT work on a Mac:** the Body Track CHOP is Windows-only and needs an NVIDIA RTX card
  ([Body Track CHOP](https://derivative.ca/UserGuide/Body_Track_CHOP)); Kinect and ZED depth cameras are listed as
  Windows-only ([System Requirements](https://derivative.ca/UserGuide/System_Requirements)).
- **Sending the result elsewhere:** TouchDesigner's OSC In and Out use the network (UDP) on a port you choose
  ([OSC In CHOP](https://derivative.ca/UserGuide/OSC_In_CHOP)). A small community example already sends the MediaPipe
  plugin's tracking out as OSC (MIT, one star, so unproven)
  ([MediaPipeTouchDesignerOSC](https://github.com/jts3k/MediaPipeTouchDesignerOSC)).

### Max on a Mac

- **Paid.** Student prices: $250 for a permanent licence, or $90 a year
  ([Cycling '74 student shop](https://cycling74.com/shop/students)). I found no free tier. Older Cycling '74 guidance
  says Max keeps running patches unsaved after its trial; I could not open that page today, so treat it as
  unconfirmed for Max 9.
- **Webcams:** `jit.grab`. From Max 9.0.5 it has a "unique ID" that tells identical cameras apart and stays the same
  after restarts ([jit.grab reference](https://docs.cycling74.com/reference/jit.grab)). One Mac user ran three
  identical USB webcams this way, but the MediaPipe pose example patch could not tell them apart until edited
  ([forum thread](https://cycling74.com/forums/using-multiple-identical-cameras-with-posemaxpat)).
- **Body tracking:** no maintained package. The examples are from 2023: a pose example under GPL-3
  ([jweb-pose-landmarker](https://github.com/lysdexic-audio/jweb-pose-landmarker), last change June 2023) and a hands
  example ([jweb-mediapipe](https://github.com/robtherich/jweb-mediapipe), last change July 2023). The community thread
  collecting them: [forum](https://cycling74.com/forums/n4m-facemesh-handpose-google-mediapipe).
- **Receiving OSC is built in:** `udpreceive` takes OSC-compatible messages on a port you choose
  ([udpreceive reference](https://docs.cycling74.com/reference/udpreceive)). So the easiest Max route is to let
  something else do the tracking (TouchDesigner's plugin, or later HIHO) and send it to Max as OSC.

### How many cameras, how fast?

- **USB:** six at 60 a second on this laptop, two per port. Fewer on Macs with fewer ports.
- **Tracking:** each tracked camera needs its own tracker. For scale: HIHO's own measurement today, MediaPipe's "full"
  pose model in Python on this laptop, took about 13 thousandths of a second per picture, about 77 pictures a second
  for all cameras together (viewer doc, section 5). The TouchDesigner plugin runs differently (in a browser, with
  graphics-card help) and publishes no speed. **Realistic: one or two tracked cameras per laptop**, untested on HIHO's
  kit.
- **Resolution:** the free TouchDesigner licence caps pictures at 1280 by 1280
  ([Non-Commercial licence](https://derivative.ca/UserGuide/TouchDesigner_Non-Commercial)). HIHO's 1280 by 720 fits;
  1080p would not. The plugin takes 720p anyway.
- **Not tested on HIHO's kit:** all of Level 1. The 15-minute test in the recommendation would settle the basics.

---

## 2. Level 2: HIHO's calibrated 3D skeleton, live into TouchDesigner or Max

### Does a bridge already exist?

**No.**

- FreeMoCap's issues and pull requests show nothing for OSC or TouchDesigner
  ([search: osc](https://github.com/freemocap/freemocap/issues?q=osc),
  [search: touchdesigner](https://github.com/freemocap/freemocap/issues?q=touchdesigner)). A request to see skeletons
  in real time has been open since 2022 ([issue #181](https://github.com/freemocap/freemocap/issues/181)). I did not
  search FreeMoCap's Discord or GitHub Discussions.
- Jon's open streaming work began as a way to support VMC apps, and lists VMC and LSL output as follow-up work
  ([PR #925](https://github.com/freemocap/freemocap/pull/925)). It is not merged or
  released (viewer doc, section 1).
- **VMC is OSC.** The VMC protocol sends each bone's position and rotation as OSC messages over the network, usually
  on port 39539 or 39540, with Unity's bone names
  ([VMC protocol](https://protocol.vmc.info/english)). So if FreeMoCap ships VMC output, TouchDesigner's OSC In and
  Max's `udpreceive` should be able to read it. That last step is my inference, not tested.
- Jon's `sfn26` work also made his live stream readable by other programs
  ([PR #932](https://github.com/freemocap/freemocap/pull/932)), but in its own compact format over a web connection,
  not OSC. Reaching TouchDesigner or Max from that would need a small translator program in between.

### What HIHO would need to build ("HIHO Live Out")

1. **A live 3D figure**: the viewer doc's Stage B / Option 3. Track three to six calibrated cameras, then combine them
   through the calibration. The combining library is already in the 1.8.2 environment (aniposelib, checked today).
2. **An OSC sender**: send each body point as an OSC message to a port on the same Mac or across the room. OSC is a
   simple, open standard, but no OSC library is installed in either HIHO environment today (checked), so one would
   have to be added or a small sender written.
3. **A format students can use.** Two choices:
   - **Plain points**, one message per body point (for example "left wrist: x, y, z"). Easiest in TouchDesigner and
     Max; this is what students patch with.
   - **VMC**, bone positions plus rotations, for avatar apps. Harder, because it needs bone rotations, which is
     exactly what Jon's PR #925 is building.
4. **Speed:** about 10 updates a second with six cameras, more with three (viewer doc, section 5). Fine for
   interaction that follows the body, choppy for fast music-tight work. Delay adds on top.

**Size:** the largest piece of work across both docs. It only makes sense after Stage B exists, and it is a natural
club or CS-student project.

### Prior art in the archive: Green Room V0.7.0 and PPParty V1

Read only, nothing changed.

- **The "OSC receiver" never spoke OSC.** Green Room's `core/osc_receiver.py` receives the Live Link Face iPhone app's
  data and decodes its binary packets ([green_room/core/osc_receiver.py](../green_room/core/osc_receiver.py)). PPParty
  V1's receiver handles that plus PPParty's own "MPPT" packets from its webcam sender
  ([PPPARTY_V1_ARCHIVE/core/osc_receiver.py](../PPPARTY_V1_ARCHIVE/core/osc_receiver.py)). Both are based on FOSCAP,
  which is GPL-3.0-or-later ([same file](../PPPARTY_V1_ARCHIVE/core/osc_receiver.py);
  [FOSCAP licence](../R&D/foscap/LICENSE)). The legacy notes describe the same lineage
  ([CLAUDE_LEGACY_2026-05-17.md](../CLAUDE_LEGACY_2026-05-17.md)).
- **What is reusable:**
  - **The shape:** a tracking program outside the main app, sending each frame over the network. TouchDesigner and
    Max need exactly that, pointed outward.
  - **The senders:** PPParty V1's and V2's `mediapipe_sender.py` already do webcam, then MediaPipe, then network
    packets, as separate programs ([V1 sender](../PPPARTY_V1_ARCHIVE/mediapipe_sender.py),
    [V2 sender](../PPPARTY_V2/mediapipe_sender.py)). V2 measured a steady 30 a second from one webcam on an M3 Mac
    (same V2 link). Changing their packing from PPParty's own format to OSC is the main step to reach TouchDesigner
    or Max from one camera.
  - **Lessons:** a big receive buffer for busy Wi-Fi, and dropout handling for when a hand disappears
    ([CLAUDE_LEGACY_2026-05-17.md](../CLAUDE_LEGACY_2026-05-17.md); [V1 receiver](../PPPARTY_V1_ARCHIVE/core/osc_receiver.py)).
- **What is not reusable:** the packet formats (TouchDesigner and Max would not understand them) and the receivers
  themselves (they push into Blender; here HIHO would be the sender, not the receiver).

---

## 3. The take rule: live interaction is its own mode

- **Never during a HIHO take.** Same reasons as the viewer doc, section 6: tracking competes with the recorder, and a
  slowed take can be saved with no warning (audit C3,
  [AUDIT_2026-09-25.md](AUDIT_2026-09-25.md#L220-L224)). With heavy apps open on Aug 22, two cameras dropped to 25 a
  second ([ART241 run sheet](ART241_FIRST_RING_TEST_2026-11-16.md#L155-L156)). TouchDesigner is a heavy app.
- **One camera, one program.** At Level 1, TouchDesigner or Max owns the cameras; quit it before HIHO records. Whether
  macOS even lets two programs share one camera is untested (viewer doc, section 6).
- **At Level 2,** a HIHO Live Out would take the same one camera-window seat as Show Cameras, so Blender greys out
  Record Mocap and Record Calibration while it runs, as it already does for Show Cameras
  ([external_capture.py](operators/external_capture.py#L180-L181), [calibration.py](operators/calibration.py#L111)).
- **Unlike the fun preview, a performance runs long.** That is fine, because nothing is being recorded by HIHO. To
  keep a record of a live piece, record TouchDesigner's or Max's output, not a HIHO take at the same time.

---

## 4. Licences: what students would hit

| Tool | Cost | What students hit |
|---|---|---|
| TouchDesigner Non-Commercial | free | Pictures capped at 1280 by 1280; some pro operators locked (shared memory, DirectX); each key works once on one computer, 10 keys per account; no paid work with it; forum support only ([Non-Commercial](https://derivative.ca/UserGuide/TouchDesigner_Non-Commercial)) |
| TouchDesigner Educational | $300, after Derivative approves the student or school | Any resolution and the full feature set; some extras need an NVIDIA card, so they do nothing on a Mac; still no paid work ([Educational](https://derivative.ca/UserGuide/TouchDesigner_Educational)) |
| MediaPipe TouchDesigner plugin | free, MIT | Nothing to pay; 720p input limit ([repo](https://github.com/torinmb/mediapipe-touchdesigner)) |
| Max | $250 student permanent, $90 a year student | No free tier found ([student shop](https://cycling74.com/shop/students)) |
| Max pose example patches | free (GPL-3, Unlicense) | Unmaintained since 2023 (section 1) |

**For HIHO (AGPL, zero paid dependencies):** HIHO itself would only ever send OSC, an open standard. HIHO would not
depend on TouchDesigner or Max; students bring their own. Nothing paid would enter HIHO. Any outside code HIHO took in
for this would need an AGPL-friendly licence (MIT and GPL-3.0-or-later are the ones that came up here).

---

## 5. Questions for David

1. Is lending a C922 to TouchDesigner students fine, as long as the ring kit is back for HIHO sessions?
2. Does the department already have TouchDesigner Educational licences or a Max site licence? (I did not assume.)
3. Who would own a HIHO Live Out if it happens: the club, a CS student, or a summer project?
4. Should the 15-minute TouchDesigner test happen before winter break, or wait?

---

## Sources

**TouchDesigner (derivative.ca, read 2026-11-17):** [Non-Commercial](https://derivative.ca/UserGuide/TouchDesigner_Non-Commercial),
[Educational](https://derivative.ca/UserGuide/TouchDesigner_Educational),
[System Requirements](https://derivative.ca/UserGuide/System_Requirements),
[Video Device In TOP](https://derivative.ca/UserGuide/Video_Device_In_TOP),
[Body Track CHOP](https://derivative.ca/UserGuide/Body_Track_CHOP), [OSC In CHOP](https://derivative.ca/UserGuide/OSC_In_CHOP),
[forum: identical webcams](https://forum.derivative.ca/t/multiple-identical-webcams-keeping-them-in-order/186711).

**MediaPipe for TouchDesigner:** [torinmb/mediapipe-touchdesigner](https://github.com/torinmb/mediapipe-touchdesigner)
(MIT, v0.6.1 on 2026-11-06, checked through GitHub's public API),
[jts3k/MediaPipeTouchDesignerOSC](https://github.com/jts3k/MediaPipeTouchDesignerOSC).

**Max (cycling74.com):** [student shop](https://cycling74.com/shop/students), [jit.grab](https://docs.cycling74.com/reference/jit.grab),
[udpreceive](https://docs.cycling74.com/reference/udpreceive),
[forum: identical cameras](https://cycling74.com/forums/using-multiple-identical-cameras-with-posemaxpat),
[forum: MediaPipe in Max](https://cycling74.com/forums/n4m-facemesh-handpose-google-mediapipe),
[jweb-pose-landmarker](https://github.com/lysdexic-audio/jweb-pose-landmarker), [jweb-mediapipe](https://github.com/robtherich/jweb-mediapipe).

**FreeMoCap and VMC:** [PR #925](https://github.com/freemocap/freemocap/pull/925), [PR #932](https://github.com/freemocap/freemocap/pull/932),
[issue #181](https://github.com/freemocap/freemocap/issues/181), [VMC protocol](https://protocol.vmc.info/english).

**Other:** [OBS forum: several USB cameras on an M1 Mac](https://obsproject.com/forum/threads/problems-using-5-usb-cameras-in-obs-with-a-macbook-pro-m1.145681).

**HIHO and the archive (read only):** [LIVE_VIEWER_RESEARCH_2026-11-17.md](LIVE_VIEWER_RESEARCH_2026-11-17.md),
[SIX_CAMERA_SCALING_RESEARCH_2026-07-04.md](SIX_CAMERA_SCALING_RESEARCH_2026-07-04.md),
[ART241_FIRST_RING_TEST_2026-11-16.md](ART241_FIRST_RING_TEST_2026-11-16.md), [AUDIT_2026-09-25.md](AUDIT_2026-09-25.md),
[PRE_BASEMENT_CAPTURE_RESEARCH_2026-07-01.md](PRE_BASEMENT_CAPTURE_RESEARCH_2026-07-01.md),
[external_capture.py](operators/external_capture.py), [calibration.py](operators/calibration.py),
[green_room/core/osc_receiver.py](../green_room/core/osc_receiver.py),
[PPPARTY_V1_ARCHIVE/core/osc_receiver.py](../PPPARTY_V1_ARCHIVE/core/osc_receiver.py),
[PPPARTY_V1_ARCHIVE/mediapipe_sender.py](../PPPARTY_V1_ARCHIVE/mediapipe_sender.py),
[PPPARTY_V2/mediapipe_sender.py](../PPPARTY_V2/mediapipe_sender.py), [CLAUDE_LEGACY_2026-05-17.md](../CLAUDE_LEGACY_2026-05-17.md),
[FOSCAP licence](../R&D/foscap/LICENSE).

**Checked on the laptop today, nothing changed:** aniposelib present in the 1.8.2 environment; no OSC library in
either HIHO environment.

Some web facts here were first gathered by a research helper and then re-checked by me against the pages linked
(TouchDesigner licences and requirements, the plugin's README and GitHub record, the Body Track CHOP, the VMC spec,
Max prices, `jit.grab`, `udpreceive`). The forum threads were not re-opened.
