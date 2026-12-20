# VALIDITY-DECODE-4BIT — built and measured, not fitted into the frame

2026-12-19, at b1f49f0. Companion to `validity_decode_4bit_gate.py`.

## What was asked

MULTI-OPCODE-TAPE fails on MULTI-OP-2 because there is no validity decode: the
word is read correctly and 1111 is accepted. The decode was to be built out of
sensitive cells: two samplers cascaded, three bits per sampler, three steps per
level, driven by real pulses, rejecting every word that is not one of the ten
CHAR_CODE values.

## The organ

`validity_decode_4bit_gate.py`, 82 cells, two sensitive cells (A and B). The bits and
the carries are driven by real pulses: one excited cell at the head of each line for
one step, nothing downstream set by hand.

- A samples b0 b1 b2, one bit per step. Its terminal is one of the eight
  routes of `_SENS_TREE`. A terminal carries a later pulse out along its own
  direction, but only if the pulse matches its class, so the carry is delivered
  by a confluent, which fires into either class. That confluent sits on A's
  east side, and a confluent cannot drive a cell that points at it, so the east
  route (group 000) is the one direction the organ cannot read.
- B samples (0, b3, 0), one bit per step, so both of B's terminals are
  ordinary and B's carry is the plain ordinary carry. B emits east for b3=0
  and south for b3=1.
- Veto. Groups 110 and 111 are illegal for either b3, so their routes are the
  veto on their own. Group 101 is legal for b3=0 and illegal for b3=1, so B's
  b3=0 pulse (ordinary) kills a cell on A's west wire before A's veto pulse
  arrives. Ordinary kills special; that is the gating primitive.

## Measured

`WVNS_REPO=<checkout> python3 tests/vn29-constructor/153-crossover/validity_decode_4bit_gate.py`

- 15 of 16 words exact: the six illegal words 1011, 1100, 1101, 1110, 1111
  are vetoed and the ten legal ones are not. The one miss is 0000, the east
  route the carry confluent blocks.
- The veto is shown doing its job, not just arriving: the last veto cell points
  at a trigger cell (18,-1) and kills it. Killed for 1011, 1100, 1101, 1110,
  1111; never touched for the ten legal words. For 111x the confluent emits
  into both wires, so a second pulse rebuilds the killed cell as T000, pointing
  away from the trigger; the kill stands.
- Veto pulse at the end of the line: step 30 (1011), 35 (1111), 46 (1100,
  1101), 51 (1110). Tree settles at step 3, step 4 for 000.
- 0000 is the only illegal word with b3=0, and the frame's readout gate (a
  coincidence of the strobe with b3) never fires an operation for it. In the
  frame the six illegal words are therefore all rejected: 1011, 1101, 1111 by
  the decode; 0000, 1100, 1110 by the readout gate, and 1100/1110 by the
  decode too.

## Why it is not in the frame

The frame cannot deliver four bits at one bit per step, and the reason is not
latency.

Measured on `reader_b3_routed.build_routed`, character T030, 400 steps:

- each store holds its bit as a one-cell-wide level line: column 6 (b0),
  24 (b1), 42 (b2), 60 (b3), all cells pointing up, fed from the store's b
  port at (12, COL0+13).
- scanning all ten characters for cells whose excitation tracks each bit
  exactly gives 14 candidates per bit, and for b0, b1 and b2 **not one of them
  points at a free cell**. The b ports of stores 0-2 at (12,5), (12,23) and
  (12,41) point east into the level lines at columns 6, 24, 42.
- b3 is the exception: its b port at (12,59) points east at (12,60), which is
  free, and that is the cell the existing readout gate already uses.

A negative control on the obvious fix: re-pointing the top cell of each level
line (3,6), (3,24), (3,42) east so the level can leave the band breaks the
reader. Measured over 400 steps: T030 0101 -> 0111, T020 0100 -> 0111,
C00 1010 -> 1111, T120 1000 -> 1111. The level line is the store's own feedback
path, not an output.

Why there is no way round it: a level can only be read by the one cell the
chain's end points at, and this machine has no level fan-out. A T cell has one
output direction, so it cannot feed a second reader, and the only fan-out
element, a confluent, turns a sustained input into a pulse train (C00 -> C01 ->
C10 -> emit -> C00, four steps; measured). Each bit therefore has exactly one
reader, and for b0, b1, b2 that reader is the reader's own leaf gate.

So the reader exposes exactly one of the four bit levels. (The gate's own
SELECTOR-GAP note says b1 can be routed out with a six-jog path; no such route
exists in the tree, and two bits would not decode four.) A 4-bit decode needs
four. A confluent tap on a level line does not work either: a confluent with a
sustained input oscillates (C00 -> C01 -> C10 -> emit -> C00, four steps), so
it would turn the store's level line into a pulse train and the store would
stop holding a level.

Latency is not the constraint: the stores latch by t=218-256 (measured: b1 at
218, b3 at 256 for T030) and the gate's pulser triggers at t=761 (measured in
the HEAD run), so a 30-51 step decode has hundreds of steps of headroom.

## What it would take

Either a reader relayout that re-points the three caged level lines out of the
band (and re-verifies the reader's 10/10 delivery, since the level line is the
store's own feedback path), or a separate serialiser: four staggered strobes
plus four gates, which still needs the four levels to gate against. Until one
of those exists, MULTI-OP-2 stays red: the organ exists, the frame cannot feed
it.

Measured at HEAD b1f49f0, `multi_opcode_tape_gate_ongrid.py`: 7,533 cells,
2 PASS, 1 FAIL, exit code 1.

## The latch bank (tried, not buildable)

Recommended route: leave the reader alone, give each bit a latch fed from the
leaf gates' 19-step pulses.

What works. The leaf gates do put a pulse on their output wire. Adding one tap
cell per gate at (2, cg-1), where cg is the leaf gate column, an addition that
touches no reader cell, gives:

    bit   tap        fires at   silent when the bit is 0
    b0    (2, -13)   167        yes
    b1    (2, 5)     186        yes
    b2    (2, 23)    205        yes
    b3    (2, 41)    224        yes

(measured on T030 0101, T020 0100, C00 1010, T110 0111, T120 1000). With the
four tap cells in place the reader still delivers 10 of 10 exact words over 400
steps, so the addition costs the reader nothing. Four bits
19 apart can be brought to one per step by delay alone: d0=133, d1=115, d2=97,
d3=77 put b0 b1 b2 at T, T+1, T+2 and b3 at T+1 for B, 422 cells of wire.

What does not work. The taps cannot be reached from outside the band. Flood
fill from outside the band, 4-connected, blocked by every reader cell, one tap
reachable in every build:

    band_dx    0     20     40     60     80    100
    tap       (2,7)  (2,-13)(2,-33)(2,-53)(2,-73)(2,-93)

and exactly one store-port target is reachable in each build: (12,60) at
band_dx=20, (12,40) at 40, (12,20) at 60, (12,0) at 80, (12,-20) at 100. The
two middle bits sit in closed compartments in every configuration.

The reason is geometric, not timing. The SO bus occupies row 0 from a point
west of the band to the last leaf gate, and the tape tap occupies column 80, so
the band has exactly two open sides: west of the bus's start and east of its
end. One bit can come out of each. Getting four out means either gaps in the
bus (which is a chain, so a gap breaks it) or a band layout whose leaf gates
each open to a gap, both reader changes that put the 10 of 10 at risk.

So: 0 cells added, 0 pulses of latency added, nothing in the reader changed,
and the gate is unchanged at 7,533 cells, 2 PASS, 1 FAIL, exit 1.

## Does collapsing the row-20 readout rail open the band?

No. Same flood fill, same box (rows -40..70, columns -340..180), blocked by
every remaining reader cell, counting a bit as reachable if either its leaf tap
(2, cg-1) or its store-port target (12, c0-dx+14) is in the outside region:

    band_dx    row 20 intact    row 20 deleted
    0          b0               b0
    20         b0, b3           b0, b3
    40         b0, b3           b0, b3
    60         b0, b3           b0, b3
    80         b0, b3           b0, b3
    100        b0, b3           b0, b3

Two bits either way, and the same two. Deleting row 20 does not help with other
rows either: at band_dx=20, dropping rows 14, 15, 16, 18 and 20 together still
leaves exactly b0 and b3.

The seal is not row 20. It is the store block (rows 10-13, thirteen columns
each) together with the level line (columns 6, 24, 42, rows 3-12) and the leaf
start wire (columns 8, 26, 44, rows 2-11): those three enclose each of the two
middle bits in a closed box. All three are the store's latch and its feedback,
so none of them can move without breaking the latch, which is the same result
as the re-pointing negative control above.

So collapsing the readout rail pays in cells (95 per character, the routed tape
back to 1,852,215) and buys no bits. The fork stands.
