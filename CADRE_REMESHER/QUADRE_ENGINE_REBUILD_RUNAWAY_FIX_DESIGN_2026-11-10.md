# Quadre engine: the surface rebuild that never ends (design note, before any code)

2026-11-10, 19:14 PST, iMac, Fable 5.2. David's pick this evening: "Yes, runaway first" (ahead of thin quads).
Engine at ecb3375, clean. Nothing is built. The evidence is Opus's probe, checked by me:
`QUADRE_ENGINE_REBUILD_RUNAWAY_PROBE_2026-11-10.md`. The corpus numbers are in the stage 1 notes, sections 11 and 12.

---

## 1. Plain English

**What goes wrong.** The engine's first step remakes your shape as small, even triangles. One part of that step
cuts every too-long edge in half, and puts the new middle point back onto the original surface. On a thin plate
or wall this goes wrong in one specific way: some edges do not lie on the surface, they run **through the inside**
of the plate, from the top face to the underside. Cut one of those in half and the middle point is inside the
plate. Put it "back on the surface" and it drops to the underside. The piece that still reaches up to the top is
as long as the plate is thick, so it is still too long, so it is cut again, and again. It never ends. The engine
gives up after three minutes and blames the shape.

**How thin is "thin".** Not paper. The 308-triangle test shape is a plate about one and a third quads thick (two
of the small triangles). That is an ordinary part, the kind the corpus is full of. Nine of the fifteen shapes
that die in this step die this way.

**This connects to your question today** (where does impossible begin). The engine's own message says a
"paper-thin or folded part" may be the cause. It is half right: thickness is the trigger. But the trigger sits at
about two triangles of thickness, which is far thicker than anything that should count as impossible. It is a
fault in the cutting, not a limit of the shape. I also suspect, and have not checked, that this is the same family
as the Goblin Armor's trouble (an 8 mm wall).

**The fix, in two parts.**
1. **A rule that guarantees an end.** Before cutting an edge, look at where its middle point would land. If it
   would land far from the edge (the sign of an edge running through the inside), do not cut it. Every cut then
   makes a shorter edge, so the cutting must stop.
2. **Stop making those inside edges in the first place,** and clear the ones that exist. One of three other parts
   of the step creates them (merging short edges, flipping edges, or sliding points). Which one is not yet known;
   a short measurement says. That part then gets the same look-first rule.

Part 1 alone gets a result on these shapes. Part 2 is what makes the result clean at the plate's rim.

**What should not change.** Shapes that work today. The rule is switched off unless asked for until the 60-shape
corpus shows nothing lost and you say yes.

**What it will not fix.** Six of the fifteen stop in the same step for other reasons (the step is very slow on
inputs made of long needle triangles). They are a second target, after this one, measured first.

---

## 2. The mechanism (from the probe)

- `pmp::uniform_remeshing` runs 10 rounds of: split long edges, collapse short edges, flip edges, smooth.
  `split_long_edges` (`external/pmp/src/pmp/algorithms/remeshing.cpp`, line 640) puts a vertex at the midpoint of
  every edge longer than 4/3 of the target and, unless the edge is a crease, calls `project_to_reference` on it.
  Nothing checks that the two halves are shorter than the edge that was cut.
- Shape 635748: a plate 1.4904 thick; the cut threshold is 0.993 (second try) and 0.662 (first try). Edges exist
  that join the top face to the underside's rim through the solid (example: length 1.545, the two ends' normals
  pointing opposite ways, dot -0.75). The midpoint moves 0.745 (half the thickness) straight down. The new vertex's
  longest edge is 1.56, longer than the edge that was cut.
- Per pass the cuts grow about 1.5 times (5,771 to 67,759 over nine passes of round 7); PMP's own cap of 10 passes
  per round only hands a ten times larger mesh to the next round. Three million edges within 21 s.
- The healthy run at a slightly different target has the same kind of edge, growing 1.15 to 1.2 times per pass,
  and the other steps clear them in time. That is why the ninth digit of the target decides the outcome.
- No not-a-number values, no far snaps along the surface. The projection does what it is asked; the edge is wrong.
- 8 of the other 14 show the same signature. 5 do not (one needle-triangle blow-up in the first round, three slow
  first rounds, one slow flip-and-smooth). One (1.19 million triangles) was not run.

Open, to be answered by step R0 below, not guessed:
1. Which step creates the inside edges (they are present from round 1).
2. On the example, the midpoint was 0.75 from the underside. Was the side wall of the plate nearer? If so the
   nearest-point search itself returned a face that is not the nearest, which would be a second fault.

---

## 3. The change

### 3.1 Where the code lives

`external/pmp` is an unmodified submodule and stays that way. The engine gets its own copy of PMP's remeshing class
in `src/` (one file, PMP's licence kept at its top, MIT), and `isotropic_remesh.cpp` calls that copy. Step R1 is
the copy alone with no change, proved byte-identical on the suite. Every later step is a change to the copy.

### 3.2 The test for an inside edge

For an edge with ends `p0`, `p1`, length `L`, midpoint `m`, and `q` = the nearest point of the original surface to
`m`: the edge is an **inside edge** when `|m - q| > t * L`. Start with `t = 0.25`.

Why this is safe on honest edges: an edge lying on a surface that curves under it has its midpoint off the surface
by about `L * (bend across the edge) / 8`. A quarter of the length would need a bend of two radians (115 degrees)
across one edge. After the first round the working triangles are far smaller than that. On the example the value
is 0.745 / 1.545 = 0.48. `t` is swept at 0.15, 0.25 and 0.35 on the controls before it is fixed.

Cost: one nearest-point search per candidate, the same search the cut already does. The cut reuses `q`.

### 3.3 The rule that guarantees an end (cutting)

In `split_long_edges`: compute `m` and `q` first. If the edge is an inside edge, do not cut it; flag it
(`einside`) and count it. Otherwise cut and place the new vertex at `q`, as today.

Every cut that happens now puts the new vertex within `t * L` of the midpoint, so each half is at most
`L * (0.5 + t)` = 0.75 L. Lengths fall by a quarter per cut at least: the loop ends. This holds whatever the
other steps do.

### 3.4 Clearing and preventing inside edges (after R0 says where they come from)

- **Clear:** at the start of each round, for each flagged inside edge, flip it if PMP's own flip is legal there and
  the flipped edge is not itself an inside edge. A through-the-plate diagonal usually has an on-surface partner.
- **Prevent:** in whichever of collapse, flip and smooth creates them, apply the same test to the edges the
  operation would make, and refuse the operation when it would make one. Only the guilty step gets the guard;
  the others stay as PMP wrote them.
- What is left flagged at the end is reported in the log with a count and the longest one, so a result with a
  nicked rim says so instead of looking fine.

### 3.5 The switch

`isotropic_remesh --inside-guard` and the engine's `--s1-guard`, off by default. With it off the engine is
byte-identical to ecb3375. The log line starts `rebuild:` and gives inside edges met, flipped away, refused, left.

---

## 4. Controls first

| shape | right answer | passes when |
|---|---|---|
| ball, capsule | the guard never fires | 0 inside edges met; output byte-identical to the switch-off run |
| the four suite sculpts | the guard never fires, or nearly | count reported; if 0, byte-identical; if not 0, a close-up of each place before anything is judged |
| NEW: a plain plate (a box 40 x 40 x 1.5, twelve triangles) at the target edges 0.5 and 0.745 | finishes in seconds, rim edges crisp, both faces flat | done under 10 s; 0 inside edges left; no vertex more than 1 % of the thickness off the box |
| NEW: the same plate at thickness 3, 1.5, 0.75, 0.4, 0.2 (a ladder) | finishes at every rung | done under 10 s each; the rung where inside edges are first met is recorded |
| 635748 at 0.496379472 and 0.744569208 | finishes | done under 10 s, 0 inside edges left, rim compared with the 0.744569 result |

The ladder is also the first measured answer to "how thin is too thin" for this step, in triangles of thickness.

---

## 5. Steps, in order, one change at a time

- **R0 (measure, scratch build on the drive, no engine code):** in Opus's instrumented copy, count inside edges
  (the 3.2 test, t = 0.25) after each of the four parts of each round on 635748 and on the plain plate. Answers
  open question 1. For ten of the flagged cases, find the nearest surface point by brute force over all 308
  triangles and compare with what the search returned. Answers open question 2. Report only.
- **R1:** the copy of PMP's class in `src/`, unchanged. Suite byte-identical. Commit.
- **R2:** the look-first rule in cutting (3.3) behind the switch. Controls. Commit.
- **R3:** clear by flipping (3.4, first bullet). Controls. Commit.
- **R4:** the guard in the step R0 named (3.4, second bullet). Controls. Commit.
- **R5:** the nine shapes by hand at the engine's own two edges; then the whole engine on them with `--s1-guard`.
- **R6:** the 60-shape corpus, switch off against switch on, with the fixed `tl.sh`, two at a time, nothing else
  running. Must hold: no shape whole with the switch off fails with it on.
- If question 2 turns out to be a real second fault (the search returns a face that is not the nearest), STOP after
  R0: that changes the plan and comes back to Fable.

Engine commits only with `git -C SOFTWARE/QUADRE_ENGINE`, one per step.

---

## 6. The gate, and the stop rule

**Passes when:** every control in section 4; the nine same-mechanism shapes get through the rebuild; R6 loses no
shape; the corpus count of whole shapes goes up (how far depends on what the layout then does with shapes it has
never seen, so no number is promised).

**Then David's word** makes the switch the default. Until then it is opt-in and in no student build.

**Stop and report when:** R0's question 2 is yes; R1 is not byte-identical; the guard fires on a ball or capsule;
a control fails after one honest retry of its step; or R6 loses a shape.

**Not in this note:** the six shapes that are slow for other reasons (their own measurement first: time per
nearest-point search on needle-triangle references); the ten layout and field failures of section 12.2; the
engine's "paper-thin or folded" message, whose wording should change once we know what the step can and cannot
do (the words are David's).

---

## 7. For David (neither blocks R0)

1. When a shape gets through with a few inside edges still left (a nicked rim), should the engine hand the result
   back with a plain warning, or refuse? My recommendation: hand it back and say so.
2. One of your students' Goblin Armor files that worked, when you can get it, for the wall-thickness check from
   earlier today. If the armor's trouble is this same fault, this fix matters for the armor too.

---

## 8. After R0 (19:30, measured by Opus, read by Fable): the plan changes in one place

Numbers are in the probe report, section R0. What they settle:

- **Open question 1: the sliding step makes them.** There are no inside edges before the first round, and none
  after the first round's cutting, merging and flipping (635748 with creases on). The first round's smoothing
  turns 0 into 690. Its five sliding moves carry points 1 to 3 units (the target edge is 0.74) while they are off
  the surface, and the snap at the end puts some on the wrong face: a point from the underside ends on the top.
  From the second round on, cutting multiplies what smoothing made (round 7: 208,495 of 209,013 cuts were on edges
  already inside).
- **Open question 2: the nearest-point search is right.** 20,000 cases against brute force, none differ. No second
  fault. The plate's side wall was simply farther than its underside in the example.
- **New, and bigger than the runaway:** the results that DO finish carry the same damage. The healthy run of
  635748 ends with 4,114 inside edges in its 53,320 triangles. The plain plate never runs away and still ends with
  about 1,500, all top to bottom. So on thin parts the engine has been handing its quad stages a working mesh with
  triangles bridging through the solid. That may be behind some of the layout failures on hard-edged shapes, and
  possibly the armor. Not yet checked; it is a lead.
- The 0.25 test also flags honest edges across a square corner where the crease was not kept. The test needs a
  second condition (below).

**So section 3.4's "prevent" goes into smoothing, and it is not a refuse-the-move rule but a better snap:**

1. **Snap to the right side.** A point being put back on the surface carries its own surface direction (its
   normal from before it moved). The snap only accepts a face that points roughly the same way (the two
   directions' dot above about -0.3), and takes the nearest of those. A point from the top can land on the top or
   on the side wall, never on the underside. Used in smoothing's snaps and in cutting's.
2. **Shorter slides.** Each sliding move is limited to half a target edge, and the point is snapped after every
   move, not once after five. A point then cannot leave the surface by more than half a triangle.
3. **The inside-edge test becomes two conditions:** the midpoint far from the surface (3.2) AND the two ends
   facing away from each other (normals' dot below 0). An honest edge across a square corner has ends at 90
   degrees and passes.

The look-first rule in cutting (3.3) stays as the guarantee of an end. Clearing by flipping (3.4, first bullet)
stays for whatever still gets through.

**Steps, revised:** R1 the engine's own copy of the class, byte-identical. R2 the look-first rule in cutting.
R3 snap to the right side. R4 shorter slides with a snap after each. R5 clear by flipping, only if R3 and R4 leave
any. Then the nine shapes, then the corpus. After each step the count of inside edges in the FINISHED mesh is the
number to watch, on the plate, the ladder and 635748: it should fall to 0, and that count goes in the log for good.

**The gate gains one line:** 0 inside edges in the finished working mesh on the plate at every rung of the ladder
that a thickness of two triangles or more covers; the rung where it stops being 0 is the measured limit.

---

## 9. R2, the exact rule (2026-11-11, about 09:07, iMac, Fable; written before the code)

Sections 3.3 and 8 pull two ways: 3.3's guarantee of an end rests on the distance test alone, and section 8 adds
the second condition (ends facing away) so honest edges across a square corner are still cut. R2 uses both, as two
rules, each counted on its own:

- For a candidate edge (too long, not locked, not a crease), with ends `p0`, `p1`, length `L`, midpoint `m`, and
  `q` = the nearest point of the original surface to `m`, and `d = |m - q|`:
  - **Rule A (through the solid):** `d > 0.25 L` and the ends' normals face away from each other (dot below 0).
    Do not cut.
  - **Rule B (the hard cap):** `d > 0.45 L`, whatever the normals say. Do not cut.
  - Otherwise cut, and put the new point at `q` (the same search result, not a second search).
- Why B: every cut that happens then puts the new point within 0.45 L of the midpoint, so each half is at most
  0.95 L. Lengths must fall; the cutting must end. A alone would let an edge with ends at, say, 80 degrees and a
  midpoint half a length off be cut into a longer piece.
- A square corner whose crease was not kept has `d` up to 0.35 L and ends at 90 degrees: neither rule fires, it
  is cut as today. Sharper unkept corners (a wedge under about 60 degrees) can meet rule B and stay long; the log
  counts them, and they are looked at before anything is decided about them.
- Crease edges and the case "projection off" are untouched.

**Switches (on `isotropic_remesh` only in R2; the engine's `--s1-guard` comes with R5's whole-engine runs):**
`--inside-report` changes nothing and prints one line; `--inside-guard` turns the two rules on and prints the same
line. With neither, the program's output and its printed lines are exactly as at e6f3866.

**The line:** `rebuild: cuts refused A=<n> B=<n>; finished mesh: <n> edges, far=<n> inside=<n> longest_inside=<len>`
where, over the finished mesh's non-crease edges, `far` = `d > 0.25 L` (R0's count, for comparison with its 4,114
and about 1,500) and `inside` = far AND ends facing away (the number to bring to 0 in R3 and R4).

**R2 passes when:** switches off, the five shapes match `stage1_2026-11-10_r1/before/` byte for byte; with
`--inside-report` alone the same five still match; with the guard on, a ball and a capsule refuse 0 cuts and match
their switch-off output byte for byte; 635748 at 0.744569208 and 0.496379472 END (each under 60 s); every rung of
the plate ladder ends under 60 s. The finished `inside` count is recorded at every run and is NOT expected to be 0
yet: R2 stops the runaway, R3 and R4 stop the damage.

---

## 10. R2 done (2026-11-11, 09:13; built by Opus from `QUADRE_ENGINE_R2_WORK_ORDER_2026-11-11.md`, checked by Fable)

Every line of section 9's "passes when" held. Full table: `R2_REPORT.md` in
`/Volumes/BAYUS25_26/QUADRE_CORPUS/_runs/r2_2026-11-11/`. Fable read the diff, rebuilt, reran the five shapes
with the switches off (byte-identical to `before/`) and reran 635748 with the guard on (same numbers as Opus's).

- **The runaway is stopped.** 635748 with the guard: 1.4 s at 0.744569208 and 4.4 s at 0.496379472. Without it
  the first is still killed at 60 s.
- **Ball, capsule, Chibi, bucket, bracket: the guard never fires**, output identical. The Goblin Armor is the one
  suite shape it touches (230 refusals, 10 triangles more).
- **Inside edges in the finished mesh (the number R3 and R4 must bring to 0), guard off then on:** 635748 at
  0.744569: 2,496 then 111. Plate 3 thick at 0.5: 283 then 9. Plate 1.5 at 0.5: 1,458 then 90; at 0.745: 1,356
  then 53. Plate 0.75 at 0.5: 4,888 then 459; at 0.745: 361 then 322. Plate 0.4 at 0.5: 1,824 then 1,661; at
  0.745: 333 and 333 (the guard never fires: these come from smoothing alone). Plate 0.2: 56 and 56, 0 and 0.
- **Baseline damage on the suite, never measured before:** Goblin Armor 1,426 inside edges of about 105,000
  (yesterday's lead, now a number); Chibi 38; bucket and bracket 0.
- **Two things to watch in R3 and R4, not faults of R2:** (1) a refused edge stays long, so guarded results on
  thin plates have fewer triangles and a few edges 2 to 4 times the target (longest 3.8 against 0.5). Once
  smoothing stops making inside edges there should be almost nothing left to refuse; if long edges remain after
  R4, that is R5's flip. (2) Rule B fired a lot at the finer edge on 635748 (64,843 looks) and on the 0.75 plate;
  what those edges are is looked at after R3, when most of them should be gone.
- **Correction to section 8:** the plain plate does not run away at these settings, with or without the guard; it
  only carries the damage. 635748 is the runaway control.
- Engine HEAD after R2: see `git -C SOFTWARE/QUADRE_ENGINE log --oneline -1`. Next: R3, snap to the right side.

---

## 11. R3, the exact rule: snap to the right side (2026-11-11, 09:36, iMac, Fable; written before the code)

**Plain English.** Every point of the working mesh knows which way its patch of surface faces (its normal). When a
point is put back onto the original surface, it may only land on a face that points roughly the same way. A point
from the top of a plate can land on the top or on the side wall. It can never land on the underside.

**The rule.**
- Each face of the original surface gets its own normal, stored once beside the search tree.
- **The side test:** a face is on the right side for a point carrying normal `n` when `dot(face normal, n) > -0.3`.
- **The snap:** search for the nearest face as today. If it passes the side test, use it (the usual case, no
  extra cost). If not, search again for the nearest face that passes (a second search that skips the faces that
  fail), and use that. If no face at all passes, keep today's answer and count it.
- **Which normal the point carries:**
  - In the sliding step: the point's normal as it stands when the step begins is used for the first snap. After
    that first snap the normals are saved, the slides run as today, and the last snap uses the SAVED normal (the
    one from before the point moved), not the one the slides left behind.
  - In cutting: the new point carries the average of its edge's two end normals. If the two ends face away from
    each other so the average is nearly nothing (length under 0.1), today's snap is used.
- The look-first test of R2 and the finished-mesh count keep the plain nearest point: they measure whether a
  midpoint is inside the solid, which is a different question.
- Crease points, locked points and border points are handled exactly as today (crease points are snapped in the
  sliding step today, and still are, by the same rule).

**Why -0.3 and not 0.** A point on a rounded edge must be free to land on a face turned a little past a right
angle from where it started. On a box, the top's normal against the side wall is 0 (allowed) and against the
underside is -1 (refused); at a box corner the blended normal against the underside is about -0.58 (refused).

**Switch.** `isotropic_remesh --snap-side`, separate from `--inside-guard` so each can be measured alone and
together. With neither (and without `--inside-report`) the program is exactly as at e6f3866. The `rebuild:` line
gains `; snaps rescued=<n> none=<n> farthest=<len>`: rescued = snaps where the plain nearest face was on the
wrong side and another was used; none = no face passed; farthest = the longest distance a rescued point moved.

**R3 passes when:** switches off and report-only, the five shapes match `before/` byte for byte; ball and capsule
with `--snap-side` rescue 0 and match their switch-off output byte for byte; every run with both switches on ENDS
(635748 at its three edges, every rung of the ladder). **The number to watch, not a pass line yet:** `inside=` in
the finished mesh on the plates, 635748 and the Goblin Armor, against section 10's numbers. It should fall a long
way. If it does not, that is a finding for Fable, not something to tune.

---

## 12. R3, first attempt failed; the cause, and the corrected rule (2026-11-11, 10:01, iMac, Fable)

**What happened.** Opus built section 11 exactly as written (the change is saved, not committed:
`r3_2026-11-11/r3_attempt1.patch` on the drive; report `R3_REPORT.md` beside it). Switches off, report-only and
R2-only all stayed byte-identical; ball and capsule untouched. With the new switch the thin plates went to 0
inside edges (0.75 at 0.745, 0.4, 0.2), but the thick plates and the bracket got far WORSE: the 3 plate at 0.5
from 9 inside edges to 31,034, the bracket from 0 to 17,723 and from 72 thousand triangles to 799 thousand, and
with the new switch alone several shapes ran without end.

**The cause, measured (probe in `r3_2026-11-11/probe/`, a copy on the drive, not the engine):** section 11 said a
point carries "its normal as it stands". But the main loop recomputes every point's normal from the WORKING mesh
right after cutting (`vertex_normals(mesh_)` in `uniform_remeshing`, between cutting and merging). So at the
first snap of the sliding step a point carries the working mesh's direction, not the original surface's. Where
the working mesh has a folded-over triangle, a point sitting exactly on the top of the plate carries the
direction (0, 0, -1), and the rule then sends it 3 units through the plate to the underside. 566 points in round
1 on the 3 plate, each one a new edge through the solid, growing every round. The rule was applying a wrong
direction faithfully. The fault is in section 11, not in the build.

**A second thing the probe showed, for R4:** after one round the working mesh on a perfectly flat face already
has folded-over triangles (points whose own triangles face the wrong way). That is the long slides, and it is
R4's job.

**The corrected rule.** A point's side never comes from the working mesh. Each point keeps a **home direction**:
the normal of the ORIGINAL-surface face it was last snapped onto.
- At the start every point is a point of the original surface: its home direction is its normal there.
- Every snap sets the point's home direction to the normal of the face it landed on.
- A new point made by a cut carries the average of its edge's two ends' HOME directions (if that average is
  shorter than 0.1, today's snap is used). A new point on a crease is not snapped (as today) and keeps that
  average as its home direction.
- The sliding step's first snap and last snap both use the point's home direction. The slides never change it,
  so nothing needs saving.
- The side test, the threshold -0.3, the second search and the counts are as in section 11. Rule A of R2 and
  the finished-mesh count are unchanged.

**Passes when:** as section 11; plus the bracket with both switches on must END and its result is recorded
beside this morning's (72 thousand triangles, 0 inside edges).

---

## 13. R3, second build: plates and bracket at 0, the Goblin Armor runs away; the cause and the last correction (2026-11-11, 10:20, iMac, Fable)

Opus built section 12 (saved: r3b_2026-11-11/r3b_attempt2.patch, report R3B_REPORT.md). Every must-hold
passed. Every rung of the plate ladder ends with 0 inside edges, with the side switch alone as well as with
both; the bracket is back to 71,810 triangles and 0; 635748 with both: 37, 33, 37 (R2 alone: 116, 276, 111).
**But the Goblin Armor, which ended in 1.6 s before, never ends with the side switch on, guard or no guard.**

**Cause, measured (probe in r3b_2026-11-11/probe/):** the cutting step. Rounds 0 to 2 are normal; from round 3
each cutting pass grows the mesh by a third (1.2 million edges by round 5, 559,356 redirected snaps). Section
9's guarantee of an end says "every cut puts the new point within 0.45 L of the midpoint". The side rule broke
it: R2's look measures the distance to the PLAIN nearest point, and the side rule may then put the new point on
another face much farther away. The new edges are longer than the one that was cut, so they are cut again.

**The correction (in cutting only):** the look uses the point the cut will really use.
- With the side switch on, find the side-correct landing point q for the midpoint BEFORE cutting. If it is
  more than 0.45 L from the midpoint, do not cut (counted under B). This holds with or without --inside-guard,
  because the side rule is what can move the point far.
- Rule A (through the solid) is unchanged and still needs --inside-guard.
- A cut that goes ahead places its new point at that same q.

**Passes when:** as section 12, plus the Goblin Armor ends with the side switch alone and with both, and is
recorded beside this morning's (70,308 triangles, 1,426 inside edges).

---

## 14. R3 done on the third build (2026-11-11, 10:23; engine af1c010; section 13's correction made and tested by Fable)

Full outputs: `/Volumes/BAYUS25_26/QUADRE_CORPUS/_runs/r3c_2026-11-11/` (the change as `r3_final.patch`; Opus's
scripts, re-pointed). Checked on this build: no switch, `--inside-report` and `--inside-guard` alone are
byte-identical to R2 (five shapes, and the four suite shapes guard-only against R2's own outputs); ball and
capsule identical with the new switch.

Inside edges in the finished working mesh (no switch / R2 guard only / R3 side only / both):
- Plate 3 thick: 283 / 9 / 0 / 0 at edge 0.5; 0 / 0 / 0 / 0 at 0.745.
- Plate 1.5: 1,458 / 90 / 0 / 0; 1,356 / 53 / 0 / 0.
- Plate 0.75: 4,888 / 459 / 0 / 0; 361 / 322 / 0 / 0.
- Plate 0.4: 1,824 / 1,661 / 0 / 0; 333 / 333 / 0 / 0.
- Plate 0.2: 56 / 56 / 0 / 0; 0 / 0 / 0 / 0.
- 635748: at 0.744569208 runs away / 116 / 92 / 37; at 0.496379472 runs away / 276 / 127 / 33; at 0.744569
  2,496 / 111 / 123 / 37. With the side switch alone it now ENDS at all three.
- Bracket: 0 / 0 / 0 / 0, 71,810 triangles throughout. Bucket 0, identical output. Chibi 38 / 38 / 38 / 38.
- Goblin Armor: 1,426 / 1,401 / 1,421 / 1,425; ends in 1.6 s.

What this says:
- **The gate line of section 8 is met on the ladder:** 0 at every rung, down to a plate 0.2 thick at a 0.745
  edge (about a quarter of an edge thick). No rung was found where it stops being 0.
- **On the plates the side rule alone does the whole job**; the guard never fires there any more (A = 0, B = 0),
  and the triangle counts are back to normal (no long refused edges left).
- **635748 still has 33 to 37, and edges up to 1.9 long against 0.74.** That is what R4 (shorter slides) and
  R5 (flip) are for; look at where they sit first.
- **The Goblin Armor's and the Chibi's counts do not move.** On a wall about one working edge thick, an honest
  edge that wraps the rim from outside to inside is counted by the same test. So those numbers are probably
  mostly not damage. Section 10 called the armor's 1,426 "yesterday's lead, now a number": that was too strong.
  Before anything is concluded about the armor, map where those edges sit (rim or mid-wall).
- Rescues are common on the thin plates (2,665 on the 0.2 plate) and move points up to 2 units: that is the
  rule working (points that slid past the rim brought back to their own face), and it is also a measure of how
  far the slides throw points, which is R4's subject.

**Lessons for the next work order:** (1) say which stored value a rule reads, by name, and check every place that
value is written (section 11 failed on "the normal as it stands"); (2) when a new rule changes where a point
lands, recheck every guarantee that was argued from the old landing point (section 13); (3) the bracket and the
Goblin Armor belong in the must-holds, not only in "record".

**Next: R4** (each slide limited to half a target edge, a snap after each), same switch family, design section
first. Then R5 if anything is left, then the engine's `--s1-guard`, the nine shapes, the corpus.

---

## 15. R4, the exact rule: shorter slides, a snap after each (2026-11-11, 10:27, iMac, Fable; written before the code)

**Plain English.** In each round the sliding step moves every point five times and only puts it back on the
surface after the fifth. A point can travel 1 to 3 units through the air in that time (the target edge is 0.74),
and that is where folded triangles and the last inside edges come from. R4 makes each move short (at most half a
target edge) and puts the point back on the surface after every move. A point is then never more than half a
triangle from where it belongs.

**The rule (all inside `tangential_smoothing`, nothing else changes).**
- **The limit.** After a point's move `u` is worked out (both branches: crease points and ordinary points), if
  its length is more than `0.5 * target_edge_length_`, it is scaled down to exactly that length. Direction kept.
- **The snap after each slide.** After the positions are updated and `vertex_normals(mesh_)` has run (as today),
  every point that is not a border point and not locked is snapped: with `--snap-side` on, by
  `project_with(v, snap_search(points_[v], vside_[v]))`; without it, by `project_to_reference(v)`.
- **The closing snap** (today's "project at the end" loop) is skipped when R4 is on: the snap after the fifth
  slide has already done it.
- The opening snap is unchanged.

**The stored values this rule reads and writes, by name (lesson 1 of section 14).**
- `target_edge_length_`: set once in `uniform_remeshing`. The limit reads it. (The guard only exists on the
  uniform path; the adaptive path never sees it.)
- `vside_` (the home direction): read by the snap, written only by `project_with`. The slides never write it.
  R4 does not change who writes it.
- `vnormal_`: today, during the slides, it is rewritten from the WORKING mesh by `vertex_normals(mesh_)` after
  every slide, so slides 2 to 5 take their "stay in the surface" direction from a mesh that may be folded.
  **Decided on purpose: with R4 on, the snap after each slide overwrites `vnormal_` of every snapped point with
  the ORIGINAL surface's normal at its landing point** (`project_with` already does this). So every slide's
  tangent step reads an original-surface normal. This is what the upstream comment ("update normal vectors, if
  not done so through projection") intended. Border and locked points are not snapped, so they keep the
  working-mesh normal exactly as today.
- `vsizing_`: written by `project_with` as today; in uniform mode it is the same number everywhere.

**Guarantees rechecked (lesson 2).** R4 does not touch cutting, merging or flipping, and does not change where a
cut's new point lands, so section 9's guarantee of an end (every cut lands within 0.45 L of the midpoint) and
section 13's correction stand as they are. The sliding step itself cannot grow the mesh: it has a fixed five
passes and adds no points. The only new cost is time: about three times as many surface searches per round.

**Switch.** `isotropic_remesh --short-slides`, separate from the other three, so it can be measured alone, with
`--snap-side`, and with all three. With it off the program is exactly as at af1c010. The `rebuild:` line gains
`; slides clamped=<n> longest=<len>`: clamped = moves that were cut short; longest = the longest move any point
asked for before the limit.

**R4 passes when (lesson 3: bracket and armor are must-holds).** ALL = `--inside-guard --snap-side --short-slides`.
- Switch off: no switch, `--inside-report`, `--inside-guard`, `--snap-side` and both together give outputs
  byte-identical to `r3c_2026-11-11/`.
- Every rung of the plate ladder with ALL: ends, 0 inside edges (it is 0 now and must stay 0).
- Bracket with ALL: ends, 0 inside edges, triangles within 2 percent of 71,810.
- Goblin Armor with ALL and with `--snap-side --short-slides`: ends inside 60 s, triangles within 5 percent of
  this morning's `both/` result.
- Ball and capsule with ALL: rescued 0, none 0, inside 0, triangles within 3 percent of their switch-off count.
  (They will NOT be byte-identical any more: a snap between slides changes a curved surface's result slightly.)
- 635748 with ALL ends at its three edges.

**The numbers to watch, not pass lines:** 635748's `inside=` (37 / 33 / 37 now) and `longest_inside` (1.9 against
0.74); rescues and `farthest` on the thin plates (2,665 and about 2 units on the 0.2 plate now; with half-edge
slides `farthest` should fall to about half an edge); seconds per run; `clamped` on the healthy shapes (if most
moves on the ball are being cut short, the limit is slowing honest smoothing and that is a finding). If the
numbers do not move, that is a finding for Fable, not something to tune.

---

## 16. The Goblin Armor's flagged edges, mapped (2026-11-11, about 10:33, iMac, Fable; read-only, nothing in the engine touched)

Section 14 asked where the armor's 1,425 "inside" edges sit before anything is concluded. Script and tables:
`/Volumes/BAYUS25_26/QUADRE_CORPUS/_runs/goblin_edge_map_2026-11-11/` (`goblin_map2.py`, `flagged_edges_inputnormals.txt`),
run on `r3c_2026-11-11/both/goblin.obj` against `stage1_2026-11-10_r1/inputs/goblin.s1in.obj`. The script's own
count is 1,441 with the same longest edge (0.01311), so it is measuring the same thing as the engine's line.

For each flagged edge: how far is it between its two ends walking ALONG the original surface, in lengths of the
edge itself? An edge that wraps a rim has a short way round. An edge that bridges the wall away from any rim has a
very long way round (out to the rim and back), or none.
- Way round under 2 lengths: 701. From 2 to 4 lengths: 558. Together 1,259 of 1,441 (87 percent): these wrap a rim.
- From 4 to 12 lengths: 155 (11 percent): through the wall but within a few edges of a rim. Worth a look in a
  picture; not yet called damage or honest.
- No way round within 12 lengths: **27 (2 percent), in about five small spots** (twelve of them around
  x 0.104, y -0.245, z 2.66; the others near y -0.156, z 2.79 at x 0.005, -0.04 and -0.065; one at x -0.166,
  y -0.193, z 2.716). These are the candidates for real bridges through the wall, or for two separate pieces of
  the armor that nearly touch. They are in the table as the rows with `inf`. Next look: a close-up of those spots.
- A second reading: judged by the working mesh's OWN normals instead of the original surface's, only 45 edges
  have ends facing away from each other at all. The engine's count reads original-surface normals, and on a wall
  one edge thick those swing quickly near a rim.

**So about 1,260 of the armor's count are honest rim edges, 155 are unsettled, and 27 in five spots may be real.**
The count as it stands is not a measure of damage on a wall one edge thick. It stays useful on plates and on
635748. If it is ever used as a gate on thin shells it needs a third condition (the way round is long).

---

## 17. R4 done on the second build (2026-11-11, 10:37; engine c5fe86e; first build by Opus, the correction by Fable)

**First build (Opus, section 15 exactly; saved as `r4_2026-11-11/r4.patch`, report `R4_REPORT.md`).** Every
must-hold passed but one. 635748 went to 0 inside edges, the plates stayed 0, the bracket stayed 0. **The Goblin
Armor lost a quarter of its triangles** (70,334 to 52,838 with `--snap-side --short-slides`; limit 5 percent) and
its flagged count doubled. Opus stopped there and tried no fix, as ordered.

**Cause, measured (four one-ingredient probes on the armor, `r4_2026-11-11/probe/`, the probe build saved as
`probe_build.patch`):** not the limit (limit off: still 52,596), not the home direction drifting over five snaps
(frozen: still 52,870). It was the choice section 15 made "on purpose": letting each slide's tangent step read the
ORIGINAL surface's normal. On a wall one edge thick that normal swings quickly near a rim, so the "stay in the
surface" step pushed points the wrong way. With the working mesh's normal read instead (as before R4): 70,480
triangles. The fault was in section 15, not in the build.

**The corrected rule (this replaces the `vnormal_` bullet of section 15):** after the snap that follows slides 1
to 4, `vertex_normals(mesh_)` runs again, so the next slide's tangent step reads the WORKING mesh's normal, taken
at the snapped positions. After the fifth slide the snap's own normals stay, exactly as the closing snap left
them before R4. Everything else in section 15 stands.

**Results on the corrected build (`r4b_2026-11-11/`, the change as `r4_final.patch`; all must-holds PASS).**
SS = `--snap-side --short-slides`, ALL = those plus `--inside-guard`.
- Switch off: no switch, `--inside-report`, and guard + side are byte-identical to R3 (checksums and `cmp`).
- **635748: 0 inside edges at all three edges** (R3: 37 / 33 / 37), with `--short-slides` alone, SS and ALL (the
  three give the same file: nothing is rescued, nothing refused). 31,940 to 72,708 triangles, 2.5 to 7 s
  (R3: 1.4 to 4.2 s).
- **Plate ladder: 0 at every rung**, guard never fires. Rescues on the 0.2 plate 921 and 690 (R3: up to 2,665);
  the farthest a rescued point moves is 0.19 to 0.23 (R3: 1.3 to 2.1). The slides no longer throw points.
- Bracket: 0, 71,538 triangles (R3: 71,810), but 12.7 s against 5.9 s.
- Goblin Armor: 70,480 triangles (SS) and 70,478 (ALL), 3.4 s (R3: 1.6 s); flagged count 1,245 (R3: 1,425; see
  section 16 for what that count is worth on the armor). Guard refusals with ALL: 68 (R3: 323).
- Chibi 73,172 triangles, 38 flagged, same as before. Bucket 0, 72,332.
- Ball and capsule: nothing rescued, 0 inside, triangles within 0.5 percent of switch-off.
- The limit cuts short few moves on round shapes (ball 199, capsule 94, bucket 1,514) and many on flat faces
  (bracket 38,172; 635748 at the finer edge 114,756). The longest move asked for is still 3 to 4 units on the
  plates and 635748: the smoothing step WANTS to throw points far on flat faces; the limit and the snap now
  contain it. Why it wants to is not yet looked at.

**Where the gate of section 8 stands:** 0 inside edges on the plate at every rung, on 635748 and on the bracket,
with the runaway stopped. R5 (flip what is left) has nothing left to do on these shapes and is NOT needed now.

**Cost:** rebuild time roughly doubles (five snaps a round instead of one). Not tuned.

**Lesson, added to section 14's three:** (4) do not change which normal a step reads as a side effect of
another change; the first build changed two things at once (the snap, and the normal the slides read) and the
second one is what broke the armor.

**Next:** the engine's own `--s1-guard` (pass the three switches through `quadre_engine`), then the nine runaway
shapes by hand, then the 60-shape corpus with the switches off against on. A close-up of the armor's five spots
(section 16) is a separate small job.

---

## 18. The engine's own switch, `quadre_engine --s1-guard` (2026-11-11, 10:40, iMac, Fable; written before the code)

**Plain English.** So far the three rules only exist on the small rebuild program. The whole engine starts that
program itself, so it needs one switch of its own that turns all three on. Nothing else in the engine changes.

**The rule.**
- New option `quadre_engine --s1-guard`, off by default. When on, the three words
  `--inside-guard --snap-side --short-slides` are added to the end of the rebuild program's command, in BOTH
  places the engine starts it: the main rebuild (both attempts, the first edge and the 1.5 times retry) and the
  plain rebuild used by the features fallback (`run_s1_plain`).
- When on and the rebuild has ended, the engine copies the rebuild's own `rebuild:` line from the rebuild log
  (`<out>.s1.log`, the last line that starts with `rebuild:`) into its own output as `S1: rebuild: ...`, so the
  counts are in the engine's log. If the line is not found, it prints nothing and carries on.
- The JSON gains `"s1_guard": true|false` next to `"s1"`. No other field changes.
- The time limit for the rebuild (`--s1-cap`) is unchanged, although the guarded rebuild takes about twice as long.
- With the switch off, the commands the engine builds are exactly as at c5fe86e, and so is every file it writes,
  apart from the one new JSON field.

**Passes when.** Switch off: the four suite shapes through the whole engine give the same quad OBJ as at c5fe86e
(byte for byte). Switch on: the four suite shapes still END with status ok; 635748 through the whole engine gets
PAST the rebuild (at c5fe86e it fails there after 180 s). What comes after the rebuild on 635748 (the layout) is
recorded, not required: that is the quad stages' business.

**The numbers to watch, not pass lines:** on the four suite shapes, switch on against off: quads, the engine's
status and fallbacks, total seconds. On the fifteen shapes whose rebuild never ended: how many now get past the
rebuild, how many finish whole, and where the others stop.

---

## 19. The fifteen shapes, by hand, all three switches on (2026-11-11, about 10:50, iMac, Fable; engine c5fe86e)

The rebuild program alone, at the engine's own two edges, 60 s limit, on the shapes whose rebuild never ended
(`stage1_2026-11-10_probe_s1/instr/fourteen_edges.txt`). Script and table: `r4b_2026-11-11/fifteen/`
(`run_fifteen.sh`, `summary.txt`). On 2026-11-10 every one of these 28 runs was killed at 30 s.

- **End at both edges now:** 55922 (22.8 s and 8.1 s), 1536356 (17.4, 7.5), 42501 (26.7, 8.6), 462522 (29.3, 11.6),
  375245 (9.9, 4.1). With 635748 that is six.
- **End at the second (bigger) edge only:** 331045 (28.6 s) and 77917 (20.2 s). At the first edge both were still
  running at 60 s; whether they end before the engine's 90 s limit is not known yet.
- **Still not ending inside 60 s at either edge:** 501151, 129906, 236142, 472130, 76143, 274379, and 940414 (the
  1.2 million triangle input). Their memory stays small (14 to 130 MB), so the mesh is not growing: this is the
  "slow for other reasons" group that section 1 said this fix would not reach. Not looked at yet.
- **Inside edges in the finished meshes:** 0 on 55922, 331045, 1536356, 462522; 1 to 12 on 42501, 77917 and 375245
  (longest 0.37 to 0.91). Small, not zero: R5's flip may still have a job on real parts. Look at where they sit first.
- **It is slow.** 8 to 29 s where the suite shapes take 2 to 13 s, and the limit cuts short hundreds of thousands
  of moves (546,767 on 42501), with single moves of 4 to 9 units asked for. The smoothing step is fighting
  something on these flat-faced parts. That is the open question from section 17 again, and it is now the
  main cost.

---

## 20. `quadre_engine --s1-guard` done (2026-11-11, 11:42; engine 4f542b8; built by Opus from the work order, checked by Fable)

Section 18 built as written, one file, 16 lines. Report and outputs:
`/Volumes/BAYUS25_26/QUADRE_CORPUS/_runs/s1guard_2026-11-11/` (`S1GUARD_REPORT.md`, `s1guard.patch`). Fable read the
diff and reran the bucket with the switch off (quad OBJ byte-identical to the baseline).

- **Switch off:** the four suite shapes through the whole engine give byte-identical quad OBJs. The engine is
  repeatable run to run (checked on the Chibi).
- **Switch on, the suite: all four end ok.** Quads off / on: Chibi 6,024 / 5,602; bucket 5,110 / 5,702; bracket
  9,632 / 9,715; Goblin Armor 13,331 / 13,915. Total seconds: 11.8 / 13.2; 17.8 / 10.2; 16.2 / 23.9; 30.2 / 39.1.
  **The quad count moves by up to 12 percent** although the working meshes are almost the same size. Not yet
  explained (Opus guesses the count-fix step lands differently). No picture has been looked at: whether the
  results are better, the same or worse to the eye is NOT known.
- **635748 through the whole engine: finishes.** Rebuild 6.6 s at the first edge, 0 inside edges, then 10,678
  quads, status ok, 20 s. With the switch off it fails in the rebuild after 180 s.
- **The fourteen corpus shapes whose rebuild never ended** (940414 skipped), whole engine, switch on:
  - **8 finish whole:** 635748, 55922, 331045, 1536356, 77917, 42501, 375245, 501151 (20 to 261 s).
  - **2 get past the rebuild and fail after it:** 462522 and 129906, both with "collapse thalf error" after the
    features fallback. A new place to look; not the rebuild's fault as far as seen.
  - **4 still fail in the rebuild** (not done in 90 s, even with bigger triangles): 236142, 472130, 76143, 274379.
    The "slow for other reasons" group.
  - With the switch off all fourteen fail in the rebuild.
- 77917, 501151 and 129906 got further here than in section 19's by-hand runs: the engine allows 90 s and then
  retries at a bigger edge; the by-hand runs stopped at 60 s. 501151 and 129906 get through with inside edges
  left (65 and 279).
- Seven of the ten needed the features fallback (the hard-edge layout failed, the rebuild was run again without
  hard edges). That is the known hard-edge weakness, unchanged.

**The gate of section 6 and 8, where it stands:** runaway stopped; plates, bracket, 635748 at 0; the nine
same-mechanism shapes get through the rebuild (eight of the corpus ones listed above plus 635748 finish or get
past it). Still owed before anything is called done: **R6, the 60-shape corpus, switch off against on** (must
hold: no shape whole with the switch off fails with it on), and a look at pictures of the suite with the switch
on. The switch stays opt-in; making it a default is David's word.

**Open, in order of how much they matter:** (1) why smoothing asks for moves of several units on flat faces
(the cost: the guarded rebuild is 1.5 to 2.2 times slower, and slower still on flat-faced parts); (2) the suite's
quad count moving up to 12 percent; (3) the four slow shapes; (4) "collapse thalf error" on two; (5) the few
inside edges left on real parts (R5's flip); (6) the armor's five spots (section 16).

---

## 21. R6, first pass: 35 whole becomes 49, two shapes lost; one loss was a fault in the side rule, now fixed (2026-11-11, 13:25, iMac, Fable; engine 14b5e7e)

**The run.** The same 60 corpus shapes as yesterday's work order A, two at a time, 240 s a shape, `--form 0`, with
`--s1-guard` (engine 4f542b8), 12:28 to 13:15. Table: `s1guard_2026-11-11/corpus_on_table.txt`, outputs `corpus_on/`.
Against yesterday's switch-off table (`ab_harness/work/stage1_2026-11-10/corpus/rerun_today_table.txt`).

| | whole | timed out | failed |
|---|---|---|---|
| switch off (11/10) | 35 | 8 | 17 |
| switch on (first pass) | 49 | 5 | 6 |

- **Sixteen shapes gained** (no result before, whole now): 635748, 55922, 331045, 1536356, 77917, 42501, 462522,
  375245, 501151 (rebuild never ended before), 1514904 ("Orientation should be ccw order" before), and six that
  timed out before: 136635, 1382593, 67857, 73428, 87659, 90437.
- On the 33 shapes whole under both: the quad count is the same at the median (ratio 1.00, from 0.75 to 1.10),
  and the time is 1.27 times at the median (up to 3.6 times).
- **Two shapes lost. The gate ("no shape whole with the switch off fails with it on") was NOT met.**
  - **52137, a plain tetrahedron (4 triangles): whole in 29 s before, failed with the switch on.** The main rebuild
    was fine. The hard-edge layout failed, the engine rebuilt the surface WITHOUT hard edges (its normal
    fallback), and that plain rebuild never ended.
  - **271875: whole in 132 s before, killed at 240 s.** The guarded rebuild did not finish in 90 s at the first
    edge (it takes 36 s with the switch off), was retried bigger (43 s), and the rest ran out of time. A speed
    loss. It also ends with 146 inside edges.

**The tetrahedron's cause, reproduced by hand (`s1guard_2026-11-11/losses/`).** `--snap-side` alone hangs on it;
the other two switches alone are fine. A tetrahedron's faces meet at 70.5 degrees, so two neighbouring faces'
normals have a dot of -0.33, just under section 11's -0.3. With no creases kept, a point at an edge whose home
is face A may never land on face B. Points pile up along every edge and the cutting step grows the mesh past a
gigabyte. So the side rule was wrong for ANY sharp corner sharper than about 72 degrees whose crease is not
kept, not only this shape. (Section 11 argued the threshold from a box. A box is the easy case.)

**The correction, R6a (two commits, 5b20741 then 14b5e7e).** What separates "around a sharp corner" from "through
a thin plate" is where the point is when it is snapped. A point that slid past a sharp corner is in the AIR,
on the outer side of the face it is nearest to. A point that sank through a plate is INSIDE the solid.
- In the side-aware snap: if the nearest face fails the home-direction test but the point lies on that face's
  outer side (`dot(p - nearest, face normal) >= 0`), accept it. Otherwise the rule is as before.
- **Only when `--short-slides` is on.** With long slides a point can go right through a thin plate and come out
  the far side, in the air under it, and would then be accepted there: measured, the side rule alone on the 1.5
  plate went from 0 inside edges to 3,859. With short slides (at most half an edge) that cannot happen on any
  rung tested. So `--snap-side` alone is exactly as at 4f542b8, tetrahedron fault included; the three together
  (what `--s1-guard` uses) are fixed. The side rule is not safe to use alone on sharp shapes.

**Checked on 14b5e7e (`r6a_2026-11-11/`):** switches off byte-identical; guard + side identical to R3; the
tetrahedron ends in 1.2 s with all three (69,626 triangles; 69,338 with no switch); every plate rung 0; 635748
identical to this morning at all three edges; ball and capsule identical; bucket identical; bracket the same
triangles and 0, with rescues falling from 807 to 1 (those rescues were points at kept creases, never needed);
Chibi and Goblin Armor within 6 triangles of this morning.

**Second pass of the corpus on 14b5e7e:** `s1guard_2026-11-11/corpus_on2/`, table `corpus_on2_table.txt`. Results
in the next section.

---

## 22. R6, second pass on the fixed build: 47 whole; what is left is SPEED, and its cause is found (2026-11-11, 14:20, iMac, Fable; engine 14b5e7e)

Table `s1guard_2026-11-11/corpus_on2_table.txt`, outputs `corpus_on2/`, 13:26 to 14:13; comparison script
`s1guard_2026-11-11/compare.py <table> <table>`.

| | whole | timed out | failed |
|---|---|---|---|
| switch off (11/10) | 35 | 8 | 17 |
| switch on, first pass (4f542b8) | 49 | 5 | 6 |
| switch on, second pass (14b5e7e) | 47 | 7 | 6 |

- **The tetrahedron (52137) is back: whole, 43 s.** The R6a fix holds in the whole engine.
- **Fourteen gained against switch off** (the first pass's sixteen less 501151 and 67857, see below).
- **Two lost against switch off, both to the clock, so the gate is still NOT met:**
  - 271875 again (guarded rebuild over 90 s at the first edge; 36 s with the switch off).
  - 500118, new: rebuild 38 s with the switch off, 86 s in the first pass (just under the engine's 90 s limit,
    whole), over 90 s in the second pass, so the engine retried with bigger triangles, got a worse working mesh
    (189 inside edges) and the layout failed.
- **Two that were whole in the first pass timed out in the second:** 501151 (176 s then, over 240 s now) and 67857
  (96 s then; now its layout ran out its own 150 s). Both sit at the edge of a time limit. Between the passes the
  rebuild's own output on 67857 changed by one triangle.
- On the 33 whole under both: quads the same at the median (0.42 to 1.13: 255172 fell from 11,600 to 4,908 and
  40356 from 9,832 to 5,905, not yet looked at), time 1.22 times at the median, up to 3.4 times.
- **So the result flips with the clock on about five shapes.** Nothing more is to be learned from corpus counts
  until the rebuild is fast enough to stay clear of the 90 s limit.

**Where the time goes, measured (`sample` on the rebuild program; `s1guard_2026-11-11/losses/p*.sample.txt`).**
On 76143 (one of the four that never end, 88,542 input triangles): all of the time is in the nearest-face search
(`TriangleKdTree::nearest_recurse`), with the switches off and on alike. On 500118 it is in the sliding step, whose
cost is the same search. The search tree is PMP's: it cuts space in the middle of a box and puts a triangle that
straddles the cut into BOTH halves, and it stops dividing as soon as one half would hold every triangle. On CAD
shapes (long thin triangles, a few huge ones) that happens after a few levels, so the "tree" is a handful of
giant bins and every search walks thousands of triangles. On sculpts (small even triangles) it works well: the
suite takes 1 to 3 s.

**So one cause sits under three open items:** the four shapes that still never end, the guarded rebuild being 1.5 to
2.2 times slower (R4 asks about three times as many searches), and the corpus results that flip with the clock.
(The other suspect, smoothing asking for moves of several units on flat faces, is still unexplained, but it is
not where the time is.)

---

## 23. A fast nearest-face search, opt-in: `--fast-search` (2026-11-11, 14:25, iMac, Fable; written before the code)

**Plain English.** The rebuild asks one question millions of times: "which spot on the original surface is
closest to this point?" Today's index for answering it falls apart on CAD shapes. This step adds a second index
that gives the same answers and stays fast on any shape. It changes no rule.

**The rule.**
- A new class beside `TriangleKdTree`, same three questions (`nearest`, `nearest_side`, `face_normal`): a bounding
  box tree. Every triangle sits in exactly ONE leaf. Build: take the triangles' centres, split the group at the
  MEDIAN centre along the longest axis of the centres' box, stop at 8 triangles or fewer; every node stores the box
  around its triangles' corners. Search: go into the nearer child first; skip a node whose box is not closer than
  the best answer so far. In a leaf, the SAME point-to-triangle distance function the old tree uses.
- `nearest_side` is the same search that skips faces failing the side test (dot at or under -0.3), exactly as today.
- An answer replaces the best only when strictly closer. When two faces are equally close (a point exactly over a
  shared edge) the two indexes may name different faces; the nearest POINT is the same.
- Both indexes sit behind one small common interface; the class holds whichever was asked for.

**Stored values, by name:** `face_points_` and `face_normals_` are filled the same way in both. `kd_tree_` (the
member the rules call) becomes a pointer to the common interface; nothing that reads it changes.

**Guarantees rechecked:** no rule reads anything but the search's answer (point, distance, face), so sections 9, 13,
17 and 21 stand if the answers are the same. That is tested directly, not argued: a self-test compares the two
indexes on many points per shape.

**Switches.** `isotropic_remesh --fast-search` (off by default; with it off the program is exactly as at 14b5e7e).
A self-test `isotropic_remesh <in> --search-selftest N` that builds both indexes on the input, asks both the same
N points near the surface and N points anywhere in the shape's box (and the same for `nearest_side` with random
directions), and prints how many answers differ in distance by more than a millionth of the shape's diagonal, and
the two timings. The engine gets `quadre_engine --s1-fast` (adds `--fast-search` to both rebuild commands), kept
separate from `--s1-guard` so each can be measured.

**Passes when:** switch off, everything byte-identical to 14b5e7e. Self-test: 0 differing answers on the bracket,
the Goblin Armor, the tetrahedron, 500118 and 76143. With `--fast-search` and all three rules: every plate rung 0,
635748 0 at three edges, bracket 0 and within 2 percent of 71,538 triangles, Goblin Armor within 5 percent of
70,482, ball and capsule 0 and nothing rescued, the tetrahedron ends. Byte-identical output with the fast search
on is NOT required (ties), but triangle counts should sit within a percent.

**The numbers to watch:** seconds, against the same runs without it: 500118 and 271875 at their first edges
(86 s and over 90 s now), the fifteen by hand (section 19), the bracket (12 s).

---

## 24. Picked up 2026-11-24: the three leftovers of 11-12, and the finished bench with the guard on (iMac, Fable 5.2 plans and checks, Opus 5.5 runs; engine 7deb273, no code changed)

The 11-12 handoff left three things before the question of defaults goes to David: shape 76901 (the one loss
against switch off), pictures of the bench with the switches on, and shapes 255172 and 40356 (quad count "about
halved" with the guard on).

**24.1 255172 and 40356: closed from the logs, no new run.** The halving was in the run with the OLD search
(`s1guard_2026-11-11/corpus_on2`), and it was two different fallbacks, not the guard changing the sizes:
255172's layout failed with adaptive sizing ("q-face ring does not close") and fell back to one quad size
everywhere (4,908 quads); 40356's rebuild ran into the 90 s cap and was redone coarser (30,554 triangles in place
of about 72,000), so the sizing saw less curvature (5,905 quads). With the fast search (`fast_2026-11-11/corpus_on3`)
neither happens: 255172 gives 11,265 quads against 11,600 with the switches off, 40356 gives 9,770 against 9,832.

**24.2 76901: what the logs already say.** Switch off: whole in 50 s (6,890 quads, two passes). Guard and fast
search on (form 0): the rebuild is fine (2.2 s, 0 inside edges); then the hard-edge layout fails, adaptive sizing
fails ("Orientation should be ccw order"), the curvature field fails (same message), the smoothest field works and
gives **4,486 quads (90 percent of the ask), a finished first pass**; the engine then starts a second pass only to
correct the count and is killed at 240 s. The file times of the failed attempts put about two minutes in the third
failed attempt. Two things follow. (a) The shape was not lost to the guard or the search; a good result was in hand
and thrown away. (b) `--count-requantize` (stage 1) has no second pass. Under the stage 1 setting without the guard
this shape was whole in 76 s (7,037 quads, one pass). So the gate that matters is all four switches together, which
no corpus run has used. That run, with 76901 timed step by step, is
`QUADRE_ENGINE_ALL4_CORPUS_WORK_ORDER_2026-11-24.md`; its result is section 25.

**24.3 The finished bench, guard off against on** (`ab_harness/work/guardlook_2026-11-24/`, work order
`QUADRE_ENGINE_GUARDLOOK_WORK_ORDER_2026-11-24.md`, Opus's `REPORT.md`). Seven shapes through the scratch operator
(today's engine, finishing pass on, 5,000 asked, no symmetry), `--form 1 --count-requantize` on both sides, with and
without `--s1-guard --s1-fast`. All 14 whole. The five that have a 11-10 result are byte-identical to it with the
guard off (the path is unchanged and repeatable).

| shape | guard | quads | poles | loops | corners | detail lost | seconds |
|---|---|---|---|---|---|---|---|
| Chibi | off / on | 5,886 / 6,121 | 54 / 54 | 6.5 / 6.6 | 2.2 / 2.4 | 0.43 / 0.42 | 18.2 / 18.8 |
| bucket | off / on | 5,055 / 5,781 | 66 / 66 | 9.4 / 9.2 | 4.9 / 4.8 | 0.29 / 0.26 | 20.0 / 23.8 |
| first sculpt | off / on | 6,946 / 7,311 | 116 / 114 | 13.6 / 13.2 | 5.8 / 6.1 | 0.51 / 0.50 | 16.8 / 18.7 |
| alien tree | off / on | 6,409 / 6,543 | 132 / 134 | 11.7 / 11.8 | 5.6 / 5.6 | 0.50 / 0.48 | 18.5 / 19.6 |
| student B | off / on | 5,510 / 5,510 | 8 / 8 | 1.9 / 1.9 | 0.2 / 0.2 | 0.53 / 0.53 | 16.6 / 18.4 |
| bracket | off / on | 9,727 / 9,573 | 40 / 40 | 9.6 / 9.9 | 3.2 / 3.3 | 2.24 / 2.26 | 23.5 / 29.5 |
| Goblin Armor | off / on | 14,537 / 14,982 | 148 / 138 | 8.8 / 8.6 | 3.6 / 3.7 | 1.73 / 1.61 | 23.5 / 23.4 |

Read: level on every column. The rebuild itself costs 1 to 2 s more with the guard on. The bracket falls back from
the form term to today's field in both settings (known, hard-edged parts are on hold).

**The pictures (image protocol: one mesh per image at 1,600 px, the same window cut from each, Exoside's result in
the same framing; crops in `guardlook_2026-11-24/fable_crops/`).**
- Chibi, left eye socket: guard off and on have the same layout, pole for pole (five-way poles outside the two top
  corners and the lower right, three-way poles on the floor at the two left corners, one ring on the lip, the wall
  one band). On is a touch denser. Exoside, same window: four to five thin rings across the rim where the engine has
  two.
- Bucket, centre: the same pole cluster on the central nub, the same two poles on the lower edge, the same level
  rows over the dome, off and on.
- Goblin Armor, the dish: off and on both ring the rim once, make the wall one ring of tall quads, and put four
  three-way poles on the floor on a diagonal grid; the four five-way poles outside the rim sit in the same places.
  Exoside stacks six to eight thin rings down the wall.
- First sculpt, alien tree, student B, bracket: judged by the numbers only, no close-up made.

**Verdict on the bench: the guard and the fast search change nothing an eye or the ruler can find.** No blind sheet
was made for David: the two settings are twins, and ranking twins is not a use of his eye.

**24.4 The "unexplained" quad-count gap is the count fix, not the guard.** With the guard off and on the pass aims
at the same count (bucket 5,256 and 5,256; Chibi 5,926 and 5,927). What differs is where `--count-requantize` lands
after rounding: bucket 5,055 (96 percent of the aim) off, 5,781 (110 percent) on; the others land within 4 percent.
The correction tries three rescales and keeps the best; on the bucket the count jumps from 83 to 110 percent between
two of them and nothing closer is tried. A finer search between the two (bisection on the factor) is a small,
separate fix. Not done; listed as open.

**24.5 A number worth keeping: thin quads, five shapes.** Share of quads thinner than two to one, finished results:
Exoside 16.7 (Chibi), 7.2 (bucket), 17.9 (first sculpt), 17.4 (alien tree), 74.3 percent (Goblin Armor); the engine
0.0 to 1.2 on all of them. On 11-10 this was one shape, "a lead, not a law". It holds on every sculpt on the bench.

## 25. The gate, closed out (2026-11-24, 17:05)

The corpus with all four switches on, on the engine with the corrected fallback order (c15ae15): **55 whole of 60, 0
failed, 5 out of time.** Full record in `QUADRE_ENGINE_STAGE1_NOTES_2026-11-10.md`, section 14. Against the gate of
sections 21 and 22 (no shape whole with the switches off may be lost): **missed by one shape, 76901**, which finishes
in 201 s alone and runs out of the 240 s when the machine is shared. Its time goes into two failing attempts of about
80 s each on a ring-shaped part whose field is all but pole-free (section 14.4 there), not into the rebuild, which
takes 2 s and leaves 0 edges through the solid. The rebuild work of sections 8 to 23 is done as far as the corpus can
show. What is left is the layout's time on shapes it cannot lay out, a separate job.
