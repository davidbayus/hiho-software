# First HIHO ring test in Art 241: run sheet (written 2026-11-16, laptop)

David, 11-16: lab days in 102 this week; "we're going to do our first HIHO mocap demo in 241 before winter break ...
this will be the first time testing the ring in a new space ... we want to maintain best practices." Students work on
their A3 projects while he runs it.

What this is: a checklist built from rules we already learned at BASEMENT, plus the things a NEW room can break.
Nothing in the addon changes for this test (one change at a time: the room is the change). Build = HIHO MOCAP 1.5.9,
FreeMoCap 2.0 alpha.23 engine (alpha.26 stays parked until after this test). No student names in this file (public repo).

## TODAY: Mon 11/16, Art 241, during 102 (3:00 to 5:50). David picked today at 08:50.

Laptop checked at 08:55 (read-only):
- HIHO MOCAP **1.5.9 is installed in Blender 5.2 LTS** and matches the canonical zip file for file.
- The RTMPose models are **cached on the laptop**, so processing works even if campus wifi is bad.
- The FreeMoCap 2.0 (alpha.23) and 1.8.2 environments are both there; 40 past calibrations in `~/freemocap_data/calibrations/`.
- Disk: 28 GB free. **Battery: 33% at 08:55. Bring the charger;** six cameras + processing drain it fast.

**09:05 David: MINIMAL TEST TODAY, Wednesday's class is the same setup, so whatever breaks today gets fixed for Wed.**
His gear facts: calibration board IS in 241; USB adapters: yes; two tripods (with him, grabbed 11/15); gaff tape and
the letter tape are at BASEMENT and won't make it today; brightness is fine (241 lights go bright). His worry: power,
because 241's ceiling is far higher than BASEMENT's, so nothing goes up high the way it does there.
- **Power, the fix:** each camera already has its own 16 ft active extension, so the camera end needs NO power.
  Put the laptop + all three hubs together on ONE table next to the outlets: 4 plugs (3 hubs + laptop charger), a
  power strip if the wall runs short. The six extensions run out from that table to the cameras. Hub rule stands:
  two cameras per hub, one hub per laptop port, cameras only.
- **Nothing on the ceiling today.** Highest camera = top of a tripod. Two or three cameras per tripod at different
  heights on the SmallRig arms, the rest clamped to table edges / shelves / chair backs. Rough ring around the spot,
  open on one side.
- **No letter tape:** in Show Cameras, cover one lens with a hand and see which tile goes dark; write Camera_N =
  position on paper or the phone. Phone photo of the ring.
- **No gaff tape:** put the ring in a corner away from the walkways, run the extensions along the wall / under tables.
- **If mounting points run out:** four cameras still proves the pipeline (BASEMENT ran four for months).
- **For Wednesday:** gaff tape, letter tape, a power strip / extension cord, and the BASEMENT stands if there's a trip.

**09:20 David: "I think we need longer USB cables."** He has a tape measure and will send lots of pictures.
Reach today, per camera = the camera's own cord + one 16 ft active extension (about 21 ft, to be measured).
Measurements that settle it:
1. Hub table to each camera spot, along the path the cable really takes (floor, wall, up the tripod), not straight line.
2. Ring center to each camera, and each camera's height off the floor.
3. Tripod max height; rough ceiling height; where the outlets are.
4. The camera's own cord length (measure one) and the extension's label.
If a spot is out of reach: move a hub closer (it then needs its own outlet there), or chain a second active extension
(test with the speed probe before trusting it). Buy nothing until the numbers are in.
Photos (the image protocol, `MEMORY/feedback_image_inspection_protocol.md`): originals, not screenshots; one subject per
photo; the tape measure's number readable in a close-up; one wide shot of the ring from the open side; the hub table and
outlets; each camera mount. Claude crops and describes each before saying anything about it.

Rough clock for class (a plan, not a promise; the stopwatch is part of the test):
- Before 3:00 (if 241 is free): unlock the footlocker, pick the spot. Post the 102 lab-week announcement before class.
- 3:00: tell the class it's a lab day; start the setup stopwatch.
- ~3:30: speed probe, then Show Cameras + the letter table.
- ~3:45: calibration dance + check.
- ~4:00: first take, process (3 to 6 min), spawn the rig, look at it. A second take only if the first one says something.
- ~5:15: breakdown stopwatch. Locked by 5:50.

Still open (only David knows): which calibration board is in 241, and whether the BASEMENT stands come today or the
ring goes on his three 241 tripods + table clamps only.

## RESULTS (read 2026-11-17 from his photos, the take folder and his baked file; nothing changed in any of them)

David, 11-17: "It went well in the sense that we were able to get a recording, but two things got in our way."
(1) the two kit stands were left behind, so the ring went on the softbox light stand, his tripods (one standing on a
table), a desk-edge clamp, a plywood crate and a table clamp; (2) height: "In the basement, it's much easier because we
have the low ceilings." "The calibration was workable. Floor was okay." "I had to crouch ... if I had stood up fully,
I would have been completely out of shot ... we have too many low cameras."

What the files say (each number checked this morning):
- **Recording: perfect.** Calibration 15:55, take 16:01:48, 60 s at a true 60 fps, 3600 of 3600 frames on all six
  cameras. Processed (RTMPose) in about 5.7 minutes. Body tracked in 100% of frames.
- **Calibration: workable, 1.69 px** (the addon's own scorer). October BASEMENT calibrations: 0.50 to 0.56 px. Two
  cameras' lens numbers came out unlike the other four (the one that read the board least, 22%, is one of them). Floor:
  OK; feet sit 40 to 45 mm above the calibration floor while standing still.
- **Heights (solved by the calibration): 0.76, 0.88, 1.14, 1.25, 1.35, 1.41 m.** BASEMENT's ring (08-01) has two
  cameras at about 1.8 m. Here, nothing above 1.41 m: the whole ring sat in BASEMENT's middle and low bands.
- **Who saw the whole body** (3D points projected back into each camera, checked against the frames at 31 s): the
  lowest (0.76 m) only 42% of the take; the closest (1.3 m from the center) 56%. Both cut off the head and shoulders,
  even with David crouched. **CORRECTED 11-17:** that check projected the NOSE, which can't see the top of the head. The
  Live Sticks rule and Fable's look at seven raw frames show a THIRD camera, the one on the plywood crate (1.14 m),
  also had the head above its top edge most of the take (in frame about 27%). So three of six cameras clipped the head;
  only three (the silver tripod, the desk-edge clamp, the tripod on the table) framed him fully.
- **The cost of that:** the left shoulder point flew off in 60 frames (short bursts at about 31, 32, 44 and 56 s). Leaving
  those out, the upper body is about 2 to 3 times shakier than the October BASEMENT takes; feet and legs are close to
  BASEMENT. Zero left/right leg swaps.
- **His file** (`HIHO_ALL/HIHO_MOCAP_2026-11-16_1st_241_TEST_BAKED&SMOOTHED.blend`, Blender 5.3): finished state (one
  baked NLA strip, frames 2031 to 3600, no action, no constraints). The 31 s burst is before the strip. The biggest
  one-frame jump left in the baked rig is 17 cm (left upper arm, frame 3170, about 53 s), not at the 44 or 56 s bursts;
  whether frame 3170 is a real fast move or a pop is for David's eye.
- Take log row 19 added, his words verbatim, one-word verdict left blank for him.

Which camera was where (no letter tape, so this is read from what each camera sees in its own video, for this day only):
Camera_0 silver tripod (1.25 m) / Camera_1 desk-edge clamp by the footlocker (0.88 m) / Camera_2 softbox light stand
(1.35 m, the closest one) / Camera_3 plywood crate (1.14 m) / Camera_4 black tripod on the table (1.41 m, least board
time) / Camera_5 low clamp by the table (0.76 m).

### For Wednesday 11/18 (same kit, nothing to buy; David 11-17: still in 241)
1. **Bring the two kit stands.** They are the two HIGH cameras: fully extended, camera at the very top, aimed down at
   the chest. Target about 1.8 to 2.0 m (BASEMENT's high band).
2. If a stand is missing: take the flash and softbox off the light stand and put the camera at the top of the pole;
   on the tripods, raise the center column and put the camera on the head, not on an arm low on the column. A tripod on
   a table counts.
3. Middle cameras about 1.2 to 1.4 m; low cameras about 0.9 to 1.0 m (not 0.76), **tilted up** so the head is in.
4. Keep every camera at least about 1.5 m from the center.
5. **New 2-minute check before calibrating:** stand at the center, arms straight up, then crouch. In Show Cameras every
   tile must show hands and feet with room to spare. Any tile that cuts you off: move it back or re-aim it. This is the
   check that would have caught both cut-off cameras.
6. In the calibration dance, spend extra board time at the camera that read the board least.
   Floor shot: only TWO cameras need a clear look at the flat board (checked in FreeMoCap's code 11-17: the floor is
   read from the first 2 seconds, and each board corner needs two cameras). Lay it where the two high cameras see it
   big and flat, already still when Record is pressed; the other cameras aim for the body. A third camera with an
   equally good view makes the floor a little steadier (tested on saved calibrations 11-17); a camera that sees the
   board only as a thin sliver adds nothing.
7. Coil the extra cable at the hub end, not in loops across the open floor (tripping, and it's in every shot).

### For ART 175 in Art 141 (David 11-17: "we won't be working in 241 ... room 141, which unfortunately is pretty small")
Measure first: room length and width, ceiling height, what the ceiling is (solid or drop tiles), where the outlets are,
and anything on the walls a clamp could hold (shelf edges, rails, door frames, pipes). Then choose among:
- **The two kit stands + light stands**, camera at the top: free, already ours, portable (fits "set up and break down
  every class").
- **Floor-to-ceiling tension poles** (the spring-loaded kind used for photo backdrops): one pole can carry a high, a
  middle and a low camera on the SmallRig clamps, with almost no floor footprint, which matters in a small room. Needs a
  ceiling it can press against (drop tiles need a pad or the grid).
- **Clamping to the room itself** (shelves, rails, frames) with the super clamps: free, depends on the room, and
  anything touching the building is the department's call.
In a small room the high band matters more, not less: cameras can't back away, so they have to look down from above to
fit a standing person. Buy nothing until the 141 numbers are in.

## Goals for the day (in order)
1. Six cameras running at a true 60 fps in 241's light.
2. One good calibration in 241.
3. One David take, processed to a rig, with a verdict in his own words in the take log.
4. Two numbers ART 175 needs: setup time and breakdown time (stopwatch, start to finish).

Not a goal: a student performer. No student-performer take until the consent form exists (S01 stays reserved).
Students working in the room should stay OUT of the camera volume and out of frame.

## Before class (home or office)
- [ ] Laptop disk: 28 GB free on 11-16 (94% full). A six-camera 60 s take plus processing needs a few GB. Don't go
      below ~15 GB.
- [ ] Charger. Three USB-C to USB-A adapters (the Anker pair from the kit + one more). Gaff tape. Tape for letters.
- [ ] Calibration board: which one is in 241 (the second Signs.com board ordered 9/27 to campus) or bring the July
      board from BASEMENT. **(David: which?)**
- [ ] Stands: his three tripods are in 241; the summer-kit stands are at BASEMENT. **(David: bring them?)**
- [ ] Footlocker combo: David has it.

## Setup in 241 (start the stopwatch)
- [ ] Pick a corner or open floor away from the student tables and walkways. Ring = the BASEMENT shape: about 270
      degrees with an open side, three heights (high / mid / low), cameras aimed at the center.
- [ ] **Tape letters A to F on the 241 cameras, clockwise from the open side**, same as BASEMENT. Camera numbers
      (Camera_0..5) reshuffle every time USB is replugged; the letters don't.
- [ ] USB: two cameras per powered hub, hubs carry cameras only, one hub per laptop port (the M4's ports are on
      separate controllers). 16 ft active extensions between hub and laptop if needed.
- [ ] **Tape every cable to the floor** where people walk. The room is full of students this time.
- [ ] Lights: room lights ON and steady. C922s slow themselves down to about 30 fps in dim light, which is the
      most likely new-room problem.

## Pre-flight on the laptop (5 minutes, catches most problems)
- [ ] Quit memory-hungry apps first: Chrome, Zoom, Substance Painter, Keynote, Photoshop (the 08-22 rule: with them
      open, the recording wouldn't stop and two cameras dropped to 25 fps).
- [ ] Double-click `diagnostics/HIHO_Camera_Speed_Probe.command` with no Blender camera windows open. Every camera
      must read **OK 60 in BOTH passes** (alone, then all at once). Note the brightness numbers: at BASEMENT on 9/05
      they ran about 100 to 130. If one camera shows ~30 fps, it's light or a shared hub. Fix that before recording.
      (Why bother: the addon writes the fps we ASKED for, not the fps we GOT, so a slow camera won't warn you. Audit C3.)
- [ ] Open Blender **from the Dock/Finder yourself** (never from Claude: cameras show "no cameras detected"). Use
      **Blender 5.2 LTS**, the students' version and the 241 kit's version. If macOS asks for camera access, Allow.
- [ ] "Save to" in the HIHO panel = `~/Desktop/HIHO_ALL`.
- [ ] Show Cameras: six tiles, and write down which Camera_N is which letter for TODAY (per-session table).

## Calibrate (once, at the start)
- [ ] The Calibration Dance, stations around the ring in letter order, the board badge as the cue.
- [ ] Floor shot: board flat on the floor, close to two cameras at once.
- [ ] Check the quality number and the floor badge before moving on. A bad calibration wastes every take after it.

## Record (David performs)
- [ ] Clear the volume. Start each take **standing still on the floor for 5 seconds** (floor reference).
- [ ] Stay near the center the first time: at BASEMENT the clean radius was about 1 m. 241's edge is unknown; the
      first take shows it.
- [ ] Suggested moves (same three as the planned 30 vs 60 A/B, so takes can be compared later): a walking loop, a jump,
      a fast arm swing. 30 to 60 seconds.
- [ ] Process (RTMPose). About 3 minutes for a 30 s take, about 6 for 60 s. **Don't record while it processes**
      (audit C7: it can drop frames silently).
- [ ] Spawn the rig, bake, push to NLA. Save as `HIHO_MOCAP_2026-11-XX_v1.5.9_241_<MOVE>_RAW.blend`.
- [ ] Take log: one row with David's own verdict (ceiling / usable / redo + his words).

## Breakdown (stopwatch again)
- [ ] Unplug, coil, letters stay on the cameras, everything back in the footlocker, locked.
- [ ] Phone photo of the ring before breakdown (camera spots for next time).

## After
- [ ] Keep the take downloaded (HIHO_ALL is on iCloud; evicted videos make FreeMoCap look hung).
- [ ] Write down: setup time, breakdown time, what the room did differently (light, space, noise, interruptions).

## Questions for David before the day
1. ~~Which day~~ ANSWERED 08:50: **today, Mon 11/16**.
2. Which calibration board is in 241, and do the BASEMENT stands need to come?
3. Should students watch a minute of it, or is it fully background while they work?
