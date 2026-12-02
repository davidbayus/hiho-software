# QUADRE — automatic loop cuts on the finished mesh (design, 2026-10-04, laptop)

**Status:** harness prototype only (`ab_harness/exp_loopcut/`). Not in the add-on. David's go:
"loop cuts first, go ahead" (2026-10-04 morning), after the sizing-rule measurement
(`QUADRE_NEW_IDEAS_RESEARCH_2026-10-03.md` section 8).

## What it is for

David's blind picks say Exoside wins because its quads get thin where the shape tightens. The
measurement says how: a quad's length in one direction depends only on the bend along that direction,
`length = min(1, sqrt(10 / bend))`, neighbours within about 1.3 of each other, flat areas never grow.

A loop cut (Ctrl+R by hand) thins one strip of quads across its width and leaves its length alone,
adds no pole, and cannot fold the mesh. So the rule can be applied to a finished 0.4.7 mesh, with no
change to the engine.

## Steps

1. **Read the strips.** Every quad belongs to two strips (opposite edges joined). A strip's "rungs"
   are the edges a loop cut would split.
2. **Ask each rung what it wants.** Rung length divided by the rule's length at that spot (bend
   probed on the sculpt along the rung, same probe as the measurement). 1.5 or more = wants one cut,
   2.5 or more = two, up to three.
3. **Decide per strip.** A cut runs the whole strip, so a strip is cut only when most of its length
   asks (first setting: the median rung). This is the known weakness: a strip does not stop where the
   crease stops. Strips touching a triangle or n-gon are left alone. On symmetric shapes a strip and
   its mirror get the same answer.
4. **Cut.** Each quad becomes a small grid (cuts in its two strips), new points at even spacing.
5. **Even out.** A cut strip next to an uncut one is a size jump of 2, over the 1.3 limit. So every
   regular point slides along its two lines until the edges on either side are in the proportion the
   rule asks for there, with the rule's lengths first limited so neighbours differ by at most 1.3.
   Points snap to the sculpt after every round. Poles stay put. Points on open borders and on hard
   edges slide only along their own line. Centre-line points stay on the mirror plane.
6. **No strip is removed in this first version.** Exoside does not grow flat quads to pay for small
   ones; it adds quads. The count goes up and is reported.

## First measurement (before any picture)

How many strips are the good kind: of the strips that get cut, what share of their rungs asked for
it, and what share of all the asking is reached by the cuts made.

## How it is judged

Whole-shape blind sheets, A/B/C shuffled: Exoside, Quadre 0.4.7, loop cuts. David ranks. Eyes and
other areas not being worked on are checked before anything is shown. The suite ruler is run as a
safety check (corners, bent quads, detail lost must not get worse).

## Out of scope for the prototype

The operator, the panel, the typed count (a lower engine count plus cuts is the likely answer),
removing strips, moving poles.

## Result (2026-10-04, same morning): it does not work on 0.4.7's layouts

Built as designed: `ab_harness/exp_loopcut/loopcut.py` + `run.sh`. Ten shapes, on the saved 0.4.7 results.

**First measurement: the strips are the wrong kind.** A 5,000-quad mesh has only 33 to 166 strips, each
wandering over the whole shape (median 22 to 83 quads long, the longest several thousand).

| Shape | Strips | Cut | Edges asking for a cut | Share of the asking the cuts reach |
|---|---|---|---|---|
| Chibi | 95 | 5 | 11% | 16% |
| Bucket | 33 | 0 | 7% | 0 |
| Suzanne | 131 | 4 | 6% | 7% |
| Film head | 141 | 8 | 12% | 8% |
| Hand | 166 | 0 | 10% | 0 |
| First sculpt | 62 | 7 | 17% | 6% |
| Alien tree | 60 | 9 | 17% | 6% |
| Bracket | 97 | 0 | 1% | 0 |
| Student A | 84 | 7 | 26% | 5% |
| Student C | 163 | 0 | 7% | 0 |

Exoside's own meshes have the same kind of strips (19 to 337, just as long). So Exoside does not get
its thin rings from extra strips. It gets them by drawing its lines closer together where the shape
bends, on a layout whose loops already ring the tight features (eye, ear, mouth, neck).

**Second: sliding the lines (step 5) makes the mesh worse.** With the rule as the target, the lines
do move toward the tight spots, but 0.4.7's lines cross the eye rims and creases as a plain grid, so
squeezing them bows and zigzags them. Run to rest (160 rounds):

| | Loops off the form | Corners off square | Bent corners |
|---|---|---|---|
| Chibi, 0.4.7 | 9.4 | 5.2 | 0.08% |
| Chibi, loop-cut test | 13.7 | 12.0 | 4.63% |
| Film head, 0.4.7 | 14.7 | 7.1 | 0.68% |
| Film head, loop-cut test | 17.8 | 14.5 | 5.61% |

Pictures: `AB_2026-10-04/LOOPCUT_chibi.png`, `LOOPCUT_filmhead.png` (labelled, not blind; shown as
evidence of a failed test, not for ranking).

**What it says.** Size cannot be fixed after the fact. Size and layout are one problem: the loops
have to ring the tight features first, then they can be packed closer. That points at the two ideas
that change the layout: Rectangular Surface Parameterization (solves layout and size together), and
crease lines handed to the engine as features (puts a loop on the rim or crease, after which sliding
beside it would be clean). The loop-cut code stays in the harness; its sliding step may be useful
again once a layout has loops in the right places.
