# QUADRE — crease lines handed to the engine (design, 2026-10-04, laptop)

**Status:** design only. No code. David: "write the design for crease lines, go ahead" (2026-10-04),
after two tests the same day ended without a win (`QUADRE_LOOP_CUTS_DESIGN_2026-10-04.md`, and
section 9 of `QUADRE_NEW_IDEAS_RESEARCH_2026-10-03.md`). Baseline is 0.4.7.

## 1. What it is for

David's markup of the blind picks (Phase 1 doc, 5.7): on the bucket Exoside lays an edge loop exactly
along the crease, and its neighbours run parallel to it. Around the Chibi's eye sockets and the film
head's eye, ear and mouth its loops circle the feature. Quadre's lines cross those places as a plain
grid.

Today's two tests both said the same thing: quad size cannot be fixed until the loops circle the
tight features. This change is the cheapest way to get a loop onto a feature with the engine we have.

It does **not** make quads smaller in tight spots by itself. It gives a later sizing step something
clean to work beside.

## 2. What we already know (measured, do not re-derive)

- The engine puts its points exactly on any line it is given (within a hundredth of a quad edge).
- Lines reach the engine as a list of marked edges on the mesh it is handed. Today that list holds:
  open borders, edges the student marked sharp, seams, material borders, face-set borders, and, only
  when the shape was **not** simplified first, every edge sharper than 35 degrees.
- On a simplified sculpt the 35-degree test is switched off (0.3.9). The simplified copy is covered in
  short false creases, and the engine bent the flow around every one: 112 poles on the Chibi with
  them, 48 without. **Short fragments are poison. Only long, continuous lines may go in.**
- Quadre's flow map already pins itself to marked lines, and the finishing pass already keeps points
  on them (0.4.4). Nothing new is needed after the engine.
- Every marked line raises the lowest quad count the engine can reach.
- Bend is already measurable on the original sculpt at quad scale (`ab_harness/size_rule.py`, the
  probe used for the sizing rule): degrees turned per even-quad edge, in any direction.

## 3. The change

A crease finder that reads the **original sculpt**, keeps only long clear lines, and marks them on
the copy handed to the engine. One new file, `quadre/crease.py`, called from the operator just before
the existing "mark sharp edges" step. Simplified shapes only at first; un-simplified shapes keep the
35-degree test they have today.

### Step A. Find where the surface folds

At each point of the copy handed to the engine, read the bend of the original sculpt in its two main
directions. A point is a crease candidate when:

- the stronger bend is at least 60 degrees per even-quad edge (the "very tight" row of the sizing
  table), and
- it is at least three times the bend the other way (a fold, not the tip of a ball).

### Step B. Thin the candidates to a line

A fold is a band several points wide. Keep only the points where the bend is strongest across the
fold. Join neighbours along the fold into chains.

### Step C. Keep only real lines

- A chain shorter than eight quad edges is dropped, unless it closes into a ring of at least four.
- A chain that wanders (turns back on itself within two quad edges) is dropped.
- A chain within one quad edge of an open border or of an already marked line is dropped.
- If the kept chains add up to more than a set length (first value: 15% of all edge length at the
  typed count), the weakest are dropped until they fit. This protects the typed Quad Count.
- With symmetry on, chains are found on the half the engine sees. A chain that ends within half a
  quad edge of the mirror plane is extended to it.

### Step D. Put the line on the mesh

For each kept chain, find the run of existing edges on the copy that follows it most closely, slide
those points onto the chain (each moves less than half of one of that copy's small triangles), and
mark the edges sharp. From here the existing code takes over unchanged.

### What the student sees

Nothing new in the panel. The finish message gains one phrase when lines were found, for example
"5,104 faces (you asked for 5,000), 3 crease lines kept".

## 4. Tests, in this order, each one a stop point

1. **Does the engine honour a hand-placed line on a simplified sculpt?** Harness only. Mark the
   bucket's crease by hand on the simplified copy and run 0.4.7. Pass: a loop on the crease, pole
   count not up. If this fails, the design stops here and nothing is built.
2. **Are the found lines the right lines?** Harness only, no engine. Run Steps A to C on all eleven
   shapes and draw the kept lines in colour on each sculpt, one sheet per shape. **David looks and
   says which lines he would want a loop on, which are wrong, and which are missing.** His eye sets
   the thresholds. Nothing goes to the engine before this.
3. **Bucket and Chibi through the real operator.** Whole-shape pictures next to Exoside and 0.4.7.
   Eyes and other untouched areas checked first.
4. **All eleven shapes.** Suite ruler before and after (poles, corners, bent quads and detail lost
   must not get worse on the mean), then whole-shape blind sheets, shuffled, David ranks.

Then, as its own change with its own test: the sliding step from the loop-cut test, used only on
rings that run beside a kept crease line, to pack them closer by the measured sizing rule.

## 5. What can go wrong

| Risk | Guard |
|---|---|
| The finder fires on sculpt noise (the old 35-degree failure) | Bend is read at quad scale, not triangle scale; Step C length rule; test 2 before any engine run |
| More poles: each line end inside the shape forces the flow to turn | Prefer rings and border-to-border lines; count line ends in test 2; drop a chain if both ends are loose and it is under twelve quad edges |
| The typed count is overshot | Step C length cap; the existing count retry |
| The four-layout draw hides the effect on one shape | Judge on the eleven-shape mean and the blind sheets, never one shape |
| Soft forms get nothing (the film head's chin dimple is under the 60-degree line) | Accepted. This change is for clear creases. Soft forms wait for a sizing step |
| Slower | The bend probe costs about a second per shape in the harness; measure in the operator |

## 6. Out of scope

Smaller quads in tight spots (the follow-up above); any change to the engine binaries; the 35-degree
test on un-simplified shapes; Windows (still unobserved).

## 7. David's answers (2026-10-04): "yes add it, picture sheets, go ahead with test 1"

1. **Lines he draws himself survive the simplify step: added to this design.** A seam, a marked sharp
   edge or a face-set border on a dense sculpt is read off the original before it is simplified, kept
   as a chain of points, and put on the simplified copy by Step D, the same way a found crease is.
   Hand-drawn lines skip Steps A to C (no bend test, no length rule: he asked for that line), but they
   do count toward the Step C length cap, and they win over a found line that runs within one quad
   edge of them. Tested after test 3, on the Chibi, with a seam drawn round one eye socket.
2. **Test 2 is shown as picture sheets,** one per shape, found lines in colour on the sculpt.

## 8. Test 1 result (2026-10-04): PASS. The engine honours a marked line on a simplified sculpt

Tools: `ab_harness/exp_crease/` (README, `crease_test.py`, `on_line.py`). The line was not placed by hand:
a first cut of the finder (Steps A to D) picked it, which also gave the first reading of the thresholds.
Bucket, Quad Count 5,000, real operator from a scratch copy of 0.4.7 with a three-line hook.

| Run | Fold points | Lines kept (quad edges long) | Edges lying on each line | Poles | Faces | Corners off square |
|---|---|---|---|---|---|---|
| 0.4.7, no lines | | | 0% / 0% / 0% | 91 | 4,909 | 6.8 |
| threshold 60, ratio 3 (the design's guess) | 257 | none | | | 4,909 | |
| threshold 40, ratio 2 | 493 | 9.0, 8.5, 8.4 | 28% / 88% / 86% | 86 | 5,245 | 8.2 |
| threshold 30, ratio 2 | 854 | 10.2, 9.0, 8.5 | 89% / 29% / 87% | 88 | 5,050 | 7.8 |
| threshold 20, ratio 2 | 1,582 | 23.5, 10.2, 8.5 | 58% / 78% / 76% | 89 | 5,039 | 7.9 |

- **Pass:** with a line marked, result edges sit exactly on it along most of its length (none do
  without it), and the pole count did not go up (91 to 86, 88, 89).
- **The 60-degree guess was far too strict** for a soft sculpt: no line at all on the bucket. The long
  valley across the middle only appears as one line (23.5 quad edges) at 20. Thresholds are for test 2
  and David's eye.
- **Not clean yet:** in each run one line is only 28% to 58% covered (cause not looked at: the
  engine's own rebuild may drop part of a marked run, or the finishing pass's rule that ignores lines
  under four quad edges may be cutting in); corners off square went from 6.8 to about 8; the lines the
  finder keeps are short. The finder costs about 5 seconds on this shape.
- Picture: `AB_2026-10-04/CREASE_test1_bucket.png` (labelled).

Next: test 2, the found lines drawn on all eleven sculpts for David to judge.

## 9. Test 2 sheets built (2026-10-04, about noon): waiting on David's eye

Tool: `ab_harness/exp_crease/find_lines.py` (finder only, no engine; reads each shape's saved reference
surface, draws the kept lines in red on it, three views). Sheets: `AB_2026-10-04/CREASE_LINES/LINES_<code>.png`,
eleven shapes, two columns each: GENTLE (threshold 20) and STRICT (threshold 60), ratio 2, minimum length 8
quad edges. About one minute and under 600 MB per shape.

**Two fixes to the finder on the way (so test 1's line counts were from a broken finder; its verdict,
that the engine honours a marked line, stands):**

1. It stopped at the first strongly bent point that was not a fold (a rounded tip), so it kept only a
   few lines. On the Chibi: 2 chains before, 30 after.
2. It marked lines running down arms and legs. A tube bends the same all the way round and is not a
   fold. New check (Step A): the bend on the line must be at least 1.5 times the bend one quad edge to
   either side. On the Chibi this left eye-socket rims, the neck ring, the crotch, hand and foot ends.

| Shape | Lines, gentle | Lines, strict |
|---|---|---|
| B01 Chibi | 11 | 11 |
| B02 bucket | 18 | 7 |
| B03 Suzanne | 18 | 12 |
| B04 film head | 33 | 25 |
| B05 hand | 5 | 2 |
| B06 first sculpt | 44 | 34 |
| B07 alien tree | 34 | 21 |
| B08 bracket | 6 | 7 |
| B09 student A | 30 | 24 |
| B10 student B | 14 | 10 |
| B11 student C | 14 | 13 |

What I see before he looks (mine, not his verdict): the Chibi and bucket lines are the ones he pointed
at on 10-03; the film head gets forehead wrinkles, eye bags, lip line and ear rims, many of them
loose-ended lines rather than rings, which is the pole risk in section 5; the bracket would use its
hard edges in the add-on, not this finder. The Step C length cap is not applied in these sheets.

## 10. David on test 2, and test 3 result (2026-10-04, early afternoon)

**David on the sheets: "gentle seems better imo."** So threshold 20, ratio 2. He did not mark any line as
wrong or missing.

**Two more finder fixes, both found by running it inside the operator (test 2 ran on the reference surfaces
and did not show them):**

1. On the simplified copy the finder followed a fold only along the copy's own grid edges and lost it
   as soon as the fold ran at an angle (bucket: 2 lines in the operator against 18 on the reference). It
   now steps to points up to two edges away. Bucket: 15 lines.
2. With symmetry on it sized its ruler from the whole typed count on half the shape. It now uses the
   count the engine is asked for.

**Test 3, real operator from the scratch copy, Quad Count 5,000 (Chibi with X symmetry):**

| | Faces | Poles | Loops off the form | Corners off square | Bent corners | Detail lost | Worst spot |
|---|---|---|---|---|---|---|---|
| Bucket, 0.4.7 | 4,909 | 91 | 10.3 | 6.8 | 0.10% | 0.32 | 3.8 |
| Bucket, with fold lines | 5,222 | 83 | 8.8 | 8.2 | 0.07% | 0.28 | 3.1 |
| Bucket, Exoside | 4,657 | 68 | 12.3 | 9.6 | 0.14% | 0.31 | 2.4 |
| Chibi, 0.4.7 | 5,074 | 64 | 9.4 | 5.2 | 0.08% | 0.57 | 14.0 |
| Chibi, with fold lines | 5,000 | 68 | 9.4 | 6.4 | 0.49% | 0.52 | 10.4 |
| Chibi, Exoside | 5,956 | 79 | 7.0 | 7.2 | 0.40% | 0.27 | 3.7 |

- **Chibi, the thing this was for:** the eye sockets are now ringed by loops that run round the rim,
  where 0.4.7 ran a plain grid through them, and a loop sits on the neck. Seen in
  `AB_2026-10-04/CREASE_test3_chibi.png` (labelled).
- **Cost:** corners a little less square on both shapes (still squarer than Exoside), and bent corners
  on the Chibi up from 0.08% to 0.49% (Exoside 0.40%).
- **Lines marked but not honoured:** on the bucket only about 4 of 15 lines ended with edges on them
  for most of their length (94%, 90%, 72%, 55%); seven are under 10%. On the Chibi all seven are at
  44% or more, two at 96% and 99%. Not yet looked at: marked runs with gaps (two chain points not
  joined by an edge), lines too close together, or the engine's rebuild dropping them. This is the
  next thing to chase.
- Pictures: `AB_2026-10-04/CREASE_test3_bucket.png`, `CREASE_test3_chibi.png`.

Still to do before test 4: the Step C rules that are not built yet (length cap, wandering chains,
lines near a border or the mirror plane), and the dropped lines above.

## 11. The dropped lines, chased (2026-10-04 afternoon). David on test 3: "yes its better"

**Cause found.** The lines are lost inside the engine's first step, its own rebuild of the surface.
Checked on the bucket by reading the engine's line list straight after that step: a marked line is
still in the list only where the copy is really folded along it. Lines whose marked edges fold by
about 24 degrees or more (mean) survived; lines under about 23 degrees were gone or nearly gone
before any quad was drawn. Gaps in the marked runs were not the cause (0 to 3 missing steps per line).

**Tried and dropped: deepening the fold on the copy** (`QCREASE_PINCH`), so the engine would keep the
line. Much worse: the engine's own 35-degree test then fires all along the pinch (bucket: 91 poles to
247 and 465, no line honoured). Left in the code switched off, with the reason.

**Tried: adding the lines after the first step** (`QCREASE_AFTER=1`, `crease_test.inject`): each line is
laid on the engine's rebuilt triangles (nearest points joined by short edge paths, slid onto the line
unless that would flip a triangle) and added to its line list, so nothing can drop it. The flow maps,
the tracer and the finishing pass all read that list afterwards.

| | Lines with a loop on most of their length | Poles | Loops off the form | Corners off square | Bent corners |
|---|---|---|---|---|---|
| Bucket, 0.4.7 | | 91 | 10.3 | 6.8 | 0.10% |
| Bucket, lines marked before step 1 | 4 of 15 | 83 | 8.8 | 8.2 | 0.07% |
| Bucket, lines added after step 1 | 12 of 15 | 111 | 11.1 | 9.7 | 0.41% |
| Chibi, 0.4.7 | | 64 | 9.4 | 5.2 | 0.08% |
| Chibi, lines marked before step 1 | 7 of 7 partly, 2 fully | 68 | 9.4 | 6.4 | 0.49% |
| Chibi, lines added after step 1 | 6 of 7 partly | 80 | 10.2 | 6.8 | 0.57% |

**What it says.** Adding the lines afterwards does make the engine honour the soft ones, and the
result is worse on every count: more poles, loops further off the form, less square. On the Chibi it
puts a knot of poles on the forehead above each eye. So forcing every found line in is wrong. The
engine dropping softly folded lines before step 1 was acting as a filter, and the better result
(the one David called better) is the one where only the clearly folded lines got through.

**So:** keep the "before step 1" route. Do not chase the dropped lines further. The honest reading
of "gentle" is then: gentle finds them, the engine keeps the ones folded by about 24 degrees or more.
Better to make that filter ours than to leave it to the engine: Step C gains a rule, "a line is kept
only if the copy folds by at least N degrees along it", N to be set on the eleven shapes, so the
finish message and the pictures agree with what the engine will do.

Pictures (labelled, four columns): `AB_2026-10-04/CREASE_test3b_bucket.png`, `CREASE_test3b_chibi.png`.

**Next:** the Step C rules still not built (fold-angle rule above, length cap, lines near a border or
the mirror plane, wandering chains), then test 4 on all eleven shapes: ruler, then blind sheets.

## 12. Step C rules built, and test 4 (2026-10-04 afternoon). David: "i agree, go ahead"

**Rules now in `exp_crease/crease_test.py` (the "before step 1" route):**

- nothing within one quad edge of an open border (the mirror plane is not a border);
- a line that stops within one and a half quad edges of the mirror plane is carried on to it;
- a line that turns back on itself is dropped ("wanders");
- a line is kept only if the copy folds by at least 24 degrees along it (`QCREASE_MINFOLD`), which
  is where the engine's own rebuild was dropping them (section 11);
- kept lines may not add up to more than 15% of all edge length at the typed count (never reached
  on these shapes).

With the rules, on the two test 3 shapes: Chibi 4 lines kept of 7, poles 64 to 56 (0.4.7 to lines),
loops 9.4 to 8.0, eye sockets still ringed; bucket 7 kept of 15, poles 91 to 72.

**Test 4, ruler.** Nine dense shapes through the real operator from the scratch copy, one at a time
(inputs rebuilt from the private key; the saved `.json` symmetry verdicts kept). Suzanne and the
bracket are not simplified by the add-on, so this change does not touch them. Student B kept no
line (all seven too softly folded) and is the same mesh as 0.4.7.

| Shape | Lines kept / found | Poles 0.4.7 / lines / Exoside | Loops off the form | Corners off square | Bent corners % | Detail lost |
|---|---|---|---|---|---|---|
| Chibi | 4 / 7 | 64 / 56 / 79 | 9.4 / 8.0 / 7.0 | 5.2 / 5.8 / 7.2 | 0.08 / 0.11 / 0.40 | 0.57 / 0.48 / 0.27 |
| Bucket | 7 / 15 | 91 / 72 / 68 | 10.2 / 11.1 / 12.2 | 6.8 / 6.9 / 9.6 | 0.10 / 0.07 / 0.14 | 0.33 / 0.29 / 0.31 |
| Film head | 10 / 14 | 96 / 182 / 138 | 14.7 / 14.8 / 12.0 | 7.1 / 9.2 / 7.6 | 0.68 / 2.06 / 0.41 | 0.94 / 0.64 / 0.37 |
| Hand | 3 / 6 | 38 / 36 / 40 | 8.1 / 6.3 / 5.1 | 5.5 / 6.2 / 5.3 | 0.05 / 0.04 / 0.02 | 0.45 / 0.38 / 0.27 |
| First sculpt | 27 / 50 | 265 / 267 / 330 | 14.4 / 14.2 / 12.9 | 7.6 / 9.9 / 9.1 | 0.24 / 0.94 / 0.56 | 0.62 / 0.64 / 0.38 |
| Alien tree | 19 / 35 | 172 / 174 / 240 | 14.1 / 13.7 / 11.7 | 8.4 / 8.3 / 8.4 | 0.52 / 0.61 / 0.36 | 0.71 / 0.66 / 0.40 |
| Student A | 53 / 65 | 251 / 359 / 603 | 16.9 / 17.5 / 16.3 | 8.2 / 9.7 / 10.1 | 0.41 / 1.08 / 1.53 | 2.34 / 2.02 / 0.77 |
| Student C | 4 / 9 | 104 / 106 / 228 | 9.7 / 9.6 / 7.9 | 7.8 / 5.5 / 7.1 | 0.27 / 0.39 / 0.31 | 0.70 / 0.65 / 0.41 |
| **Mean of 8** | | **135 / 157 / 216** | **12.2 / 11.9 / 10.7** | **7.1 / 7.7 / 8.1** | **0.29 / 0.66 / 0.47** | **0.83 / 0.72 / 0.40** |

**By the design's own pass rule (section 4, test 4: poles, corners, bent quads and detail lost must not
get worse on the mean) this does NOT pass.** Loops and detail improve a little on the mean; poles,
corners and bent corners get worse. It splits by shape: few clear lines (Chibi, hand, bucket, student
C) is better or level; many lines (film head 10, first sculpt 27, student A 53) is worse, and the film
head is the worst case (poles 96 to 182, bent corners 0.68% to 2.06%).

**Blind sheets for David:** `AB_2026-10-04/BLIND_CREASE/BLIND_<code>.png`, eight shapes, Exoside / 0.4.7 /
fold lines shuffled as A / B / C; key `BLIND_CREASE_KEY.json` (not to be opened before he ranks).

**Reading before his ranking (mine):** the gain is real where a shape has a handful of clear folds,
and the harm comes with the number of lines. The next rule to try is therefore a small limit on how
many lines a shape may keep (strongest and longest first, rings before loose-ended lines), not a new
threshold.
