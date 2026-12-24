# Figure 46, the vertical advance as printed: the divergence, measured

Record, 24 December 2026, at `242cafd`. There is no event-trace figure for this operation,
because the operation does not reach its printed frames from the ports the figure crops. This
is the run instead: the block, the printed string, the cells and the steps.

Script: `scripts/figures/vadv_divergence.py`. Command:
`python3 scripts/figures/vadv_divergence.py`. Run time under a second.

## The block and the string

Burks Fig. 46 as the stage-two package records it, five cells on three rows, with the three
ports the figure crops (chapter 24):

    frame (a)   A1 U        B1 U        A2 T100   B2 T100   B3 T010
    frame (b)   A1 T030 dn  B1 T020 lf  A2 T010   B2 T010   B3 T010
    frame (c)   A1 T100 sr  B1 T100 sr  A2 T010   B2 T010   B3 T010

    ports       s    (1,-1)  points right into A2
                s'/o (2, 0)  points right into the cell below A2
                o'   (3, 1)  points up into B3

The printed symbol string is five symbols, U up left down up, which in the book's growth
notation is 1 + 10001 + 1001 + 1010 + 10001 = 1100011001101010001, nineteen bits.

Controls: frame (a) with no stimulus holds 5 of 5 over 60 steps, and s'/o held quiescent for
nineteen steps leaves it at 5 of 5. The block is stable and nothing moves without a drive.

## Stage (b), the printed string into each printed port

| port | class | score | cells that miss |
| --- | --- | --- | --- |
| s | ordinary | 2 of 5 | A1 ends T020, frame draws T030; B1 ends U, frame draws T020; B2 ends T100, frame draws T010 |
| s | special | 1 of 5 | A1 U, B1 U, A2 T100, B2 T100 |
| s'/o | ordinary | 4 of 5 | A2 ends T000, frame draws T010 |
| s'/o | special | 0 of 5 | all five |
| o' | ordinary | 4 of 5 | A2 ends T000, frame draws T010 |
| o' | special | 0 of 5 | all five |

Driven into `s`, the port the chapter names, the string is two of five. The trace, one row per
step, is the divergence itself:

- A2 is killed by bit 1 and rebuilt through S_eps, S_0, S_00, S_000 to T010 at bit 6, which is
  the frame's state. It holds T010 to the settle.
- A1 is killed at bit 8 and rebuilt through S_eps, S_0, S_00 to **T020 at bit 11**, which is
  ordinary-left. The frame draws **T030**, special-down. The cell is built one state short in
  the class and one direction off.
- B1 **never leaves U**. The frame draws T020 there.
- B2 **never leaves T100**. The frame draws T010 there.
- B3 holds T010 throughout, which is the frame's state.

## Stage (c) from frame (b)

Every cell of frame (b) is ordinary, and under the rule an ordinary pulse does not kill an
ordinary cell, so no fixed-class feed through the three printed ports can move A1 or B1. The
run says the same, over both classes at all three ports:

| port | ordinary | special |
| --- | --- | --- |
| s | 3 of 5, A1 T030 and B1 T020 unmoved | 1 of 5 |
| s'/o | 3 of 5, A1 and B1 unmoved | 2 of 5, A1 and B1 unmoved, B3 T100 |
| o' | 3 of 5, A1 and B1 unmoved | 2 of 5, A1 and B1 unmoved, B3 T100 |

Best from the printed ports: 3 of 5. The 2 of 5 chapter 24 records for stage (c) is the
printed string into s'/o as special; the ceiling over all six port and class combinations is
3 of 5, and A1 and B1 are the cells that never move in any of them.

## The smallest change that reaches each frame

- **Stage (b).** Hold the printed string in s'/o and add one pulse into s. That reaches 5 of 5
  at all seven phases tried. The string in s'/o alone is 4 of 5, with A2 left at T000, so the
  pulse into s is what finishes A2; the string is not wrong, it is addressed to one port only.
- **Stage (c).** The feed has to enter outside the cropped three-port model: 1101111011 as a
  special pulse at (-1,0) pointing down, or at (0,-1) pointing right, both into A1. Either
  reaches 5 of 5, ending A1 T100, B1 T100, A2 T010, B2 T010, B3 T010. The same string as an
  ordinary pulse scores 3 of 5 with A1 and B1 unmoved, so the class is load-bearing and not a
  detail of the drive.

Both changes are changes of the drive and of the port model, not of the block. The five cells
of Fig. 46 are transcribed correctly; what the figure does not print is where the pulses enter.

## Why there is no figure

The event traces drawn for the horizontal advance (Fig. 45) and the horizontal retreat
(Fig. 47) both drive a printed block with a printed sequence and reach every printed frame.
This operation reaches 2 of 5 from the port the chapter names and cannot be moved from the
three cropped ports at all in stage (c). A trace of it would have to draw a drive that is not
in the figure, with a port that is not in the crop, and would then read as a reproduction of
the printed operation. It is not one. The record above is what the run supports.

What would make it drawable is a reading of the figure that prints the feed, or a stated
decision that the operation is the reconstructed two-stage form (kill and class completion
into o', then 1101111011 into s') that the retreat suite runs on the Fig. 44(c) stem, which
reaches 6 of 6 there. That decision is the paper's, not this record's.
