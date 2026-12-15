# FOLD-1: the folded tape and its row-transfer organ

Ten gates, all pass, one command. The headline is not the fold: it is that the fold measures **worse**
than the flat unit on both numbers it was meant to improve, that the organ works, and that a figure I
shipped in TAPE-C was wrong.

```
WVNS_REPO=/path/to/where-von-neumann-stopped python3 fold1.py
```

```
F-0  the bounding box, flat against folded       folded not smaller: 1,867,008 vs 1,572,758, 1.19x   ok
F-1  the floor for any layout                    floor 142,978 exceeds 18,304 by 8x                 ok
F-2  the row-transfer organ, driven at the end    far side excited at step 217                       ok
F-3  a gap, and a wrong-direction cell            neither delivers                                   ok
F-4  the walk crosses the boundary                block 1 character 0 reads '1'                      ok
F-5  the walk continues in block 1                block 1 character 1 reads '0'                      ok
F-6  the join one character off                   neither reads '1'                                  ok
F-7  the same tape flat and folded                identical: 1 0 C00 . T000 1 C00 0                  ok
F-8  the walk to character 8                     flat 425, folded 471, folded not cheaper           ok
F-9  the checkpoint at the folded size           1.8 MB dense binary against 8.7 MB JSON            ok
GATE FOLD-1: PASS (10 of 10)
```

## What the fold buys: nothing, measured

Area is characters x 22 x rows per block, and flat already has the minimum 11 rows. At 64 characters a
row the fold is 1,867,008 cells of area against flat's 1,572,758: **19 per cent worse**. The walk to
character 8 is 471 steps folded against 425 flat: **11 per cent worse**.

## The correction

TAPE-C's `03-choices.txt` said a fold at 64 a row gives an 18,304-cell bounding box. The tape is a
142,978-cell path and no layout can beat its own length, so 18,304 was impossible by 8x. My error:
dividing the path length by 64 twice, as if the tape were one cell wide instead of 11 rows tall.
Corrected here and in ADDR-1.

## What the fold does buy: it works

The row-transfer is a plain turn of ordinary cells, and the walk crosses it: with block 0 exhausted,
block 1's character 0 reads '1' and character 1 reads '0', which are the values written there. A
missing cell in the return path stops it; a wrong-direction cell stops it; a join one character off
reads nothing.

**A second correction, mine:** I had a working hypothesis that the walk pulse is consumed by each
character, so a row end could never be reached and the fold would need a one-shot repeater. F-4 killed
it. The hypothesis came from a missing cell in my first transfer, which is exactly what F-3's gap
control exists to catch.

## Checkpoint

Folded bounding box 1,867,008 cells: 1.8 MB dense binary against 8.7 MB JSON. Binary still.

## Files

| file | what it is |
|---|---|
| `01-fold.txt` | the arithmetic, the organ, the crossings, both corrections, the checkpoint |
| `02-gates.txt` | F-0 to F-9, expected result before each run |
| `03-choices.txt` | the choices, including the join control that had to be rewritten |
| `fold1.py` | the two-block fold, the organ and the ten gates |
| `results.txt` | the run |
