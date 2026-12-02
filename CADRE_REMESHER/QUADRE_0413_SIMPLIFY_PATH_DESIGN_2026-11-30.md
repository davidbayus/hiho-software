# Quadre 0.4.13: ordinary sculpts go back to 0.4.7's simplify path (design, 2026-11-30, 2:10 PM)

Written by Fable 5.2 in David's main session on the iMac. David's word, about 2:07 PM: **"No if you found the
solution let's fix it"**. The finding and its evidence: the 14:04 block of `DR_BAYUS/SESSION_HANDOFF_2026-11-30_QUADRE.md`.

## David, the short version

- **What went wrong.** On 11-06 (0.4.8) I changed how Quadre simplifies a dense sculpt before the engine sees it,
  so that thin shells like the goblin armor stop breaking. The change applied to EVERY dense closed sculpt, not only
  thin shells. It gave the engine a slightly different copy of your Chibi, and at 1,500 quads the engine's draw on
  that copy is a broken face. You saw it today in one look.
- **The fix.** Thin shells keep the 11-06 path. Every other dense sculpt goes back to exactly what 0.4.7 did. One
  small change in one function.
- **What it means for students.** On an ordinary sculpt 0.4.13 gives the same quads as the Quadre they have now,
  at every count. Proven in a scratch copy on your class Chibi at six settings, byte for byte. They still gain:
  thin shells whole, results shaded smooth, tiny holes closed, the five bug fixes, the new checkbox.
- **What it gives up.** The 11-06 change had also moved your Chibi at 5,000 a little for the better on the ruler.
  That goes back to 0.4.7's result. And 0.4.7's own bad draw at 500 quads stays, because it is 0.4.7's.
- **What it does not fix.** How Quadre chooses among its four candidate layouts. That is the deeper weakness, it is
  in 0.4.7 too, and it needs its own design.

## The change

`quadre/operator.py`, `_make_decimated_copy`, the closed-shape branch. Today (0.4.8 to 0.4.13 build 2): one voxel
pass; if the copy is over the triangle budget, edge collapse down to it. 0.4.7: up to three voxel passes, each 1.5
times coarser than the last, until the copy is within the budget.

New rule: after the first voxel pass,
- a **thin shell** (the voxel had to be capped at half the wall) that is over its budget is collapsed, as today;
- **any other shape** that is over the budget gets up to two more voxel passes, each 1.5 times coarser, stopping as
  soon as it is within `MAX_INPUT_TRIS`. That is 0.4.7's loop, pass for pass.

Nothing else changes. Open shapes never took the voxel path and are untouched. A shape under the budget after the
first pass was already the same in both versions.

## Gates (nothing is offered to David until all hold, and the class's counts are judged as PICTURES)

1. **Box off = Quadre 0.4.7, file for file**, on every not-thin gate shape: the five bench sculpts, the lumpy ball,
   the class Chibi with X at 5,000 and 1,500 and without, the suite bucket. A difference must be explained by one
   of: tiny holes closed (0.4.11), a shape smaller than 2 units with symmetry (0.4.12), an open shape's borders.
2. **The class's own counts:** the class Chibi with X at ten typed counts from 500 to 3,000 (1,500 and 1,660
   among them): box off = 0.4.7's kept sweep files byte for byte; box ON judged in pictures of the face at every
   count, and by David's measure at the sockets.
3. **Thin shells unchanged:** the Goblin Armor with X = the 0.4.12 zip's file, byte for byte.
4. **The checkbox again, on the new base:** David's measure box off against on for every gate shape; no more folded
   quads; open borders unmoved; symmetric results exactly mirrored. The symmetry math and `test_child.py` again.
5. **Other sculpts at low counts** (first sculpt, alien tree, student C, bucket at 1,500 and 2,500): box off =
   0.4.7 byte for byte; box on in pictures.
6. The zip, and the student path in clean Blender 5.2 LTS and 5.3: fresh install, box off and on, and the upgrade
   from 0.4.7, where the second press must now give the SAME quad count as the first.

## What to hold

- This makes 0.4.13 no worse than 0.4.7 on ordinary dense sculpts by making it identical there. It does not make
  the engine's layouts reliable: 0.4.7's own failures (the class Chibi at 500) are kept with it.
- "Thin shell" is decided by the add-on's own test (twice the volume over the area, against the voxel). A sculpt
  that test calls thin stays on the 11-06 path and can still differ from 0.4.7. The gates report which path each
  shape took.
- Of the 60 corpus shapes only three are dense enough for Quadre to simplify them (t940414, t274379, t59333, each
  over 100,000 faces). Those three are run again, box off and on; the other 57 never reach the changed code.
