# Figure sources

Each script is self-contained: it runs the operation from the rule it names, prints the numbers
the figure rests on, and, where there is a figure, writes the PNG into `paper/figs/`. The
constructor scripts run the 29-state rule in the `vn29.py` they import; the ant scripts run
Langton's rule as chapter 7 states it, in `checker/lib/ant.py`. The two records print only.

| script | figure | operation |
| --- | --- | --- |
| `arch_programme.py` | `paper/figs/fig-arch-programme.png` | the programme in one page: six blocks with their chapter ranges and the dependencies the text states, shaded by whose work each part is (structure of the paper) |
| `arch_states.py` | `paper/figs/fig-arch-states.png` | the two state spaces: Langton's two colours and its turn, von Neumann's quiescent, ordinary, special and confluent states, with the direction count and the state count printed from `vn29.py` rather than written as constants (chapters 1 and 2) |
| `arch_machine.py` | `paper/figs/fig-arch-machine.png` | the machine of Part II: eight blocks with their chapters and the counts line naming its route, fan-out on chapter 14 and the Cross on 11 (chapters 8 to 14) |
| `arch_tapes.py` | `paper/figs/fig-arch-tapes.png` | the three candidate tapes, what each holds and what its read costs, with the comparison between the tree's designed restore pass and the highway's self-restore labelled on its arc (chapters 17, 18 and 20) |
| `arch_constructor.py` | `paper/figs/fig-arch-constructor.png` | the constructor of Part IV: CU, the tape it reads, the five operations, the secondary and the arm head, every block carrying its chapter (chapters 18 and 22 to 26) |
| `cu_blocks.py` | `paper/figs/fig-17-cu-blocks.png` | CU as the book gives it, a block diagram of four PP(1) stores and the delay paths with every arrow leaving a block, and no count (chapters 25 and 26; Burks pp.281-285) |
| `ant_transition_frames.py` | `paper/figs/vn-ant-transition-frames.png` | the same run at 9,900 and 12,000: the transient, then the road, with the last two periods of the ant's path drawn (chapter 7) |
| `ant_step_frames.py` | `paper/figs/vn-ant-step-frames.png` | Langton's ant, steps 0 to 7, one panel per step, with the cell flipped in each step marked both ways (chapter 7) |
| `ant_forty_steps.py` | `paper/figs/vn-ant-forty-steps.png` | the same run, steps 0 to 40, one panel every five steps, nothing marked because a sample five steps apart has no single flipped cell to point at (chapter 7) |
| `ant_highway_readset.py` | `paper/figs/vn-ant-highway-readset.png` | the highway after 20,000 steps with the cells read in one 104-step period outlined, 41 cells at that phase (chapter 7; counts as chapter 20) |
| `colour_ladder.py` | `paper/figs/fig-21-colour-ladder.png` | the largest onset at each colour count, read from certificates.json and the five onset histograms in the tree and asserted against each other and the caption: 9,978, 11,386, 43,264, 119,673, 233,232 for k = 1 to 5 (chapters 4 and 33) |
| `onset_hist.py` | `paper/figs/fig-20-onset-hist.png` | counts against onset for k = 1 to 5 from the five exhaustive censuses, each checked to add up to the whole space and to end at the caption's largest onset (chapter 4) |
| `clear_bus.py` | `paper/figs/fig23-clear-bus.png` | the three-stage counter, chain4_measure.build3(26, 4, 0) run for 760 steps, every number the step that cell is first excited; prints and asserts the caption's numbers: 50 live cells per block, gates at (2,15), (2,36), (2,57), the clock's 58 cells and period 57, d4 at 254, 368, 482, the first pulse's window 29 to 80 (chapter 8) |
| `clock_organ.py` | `paper/figs/fig-19-clock-organ.png` | the Fig. 42(b) four-cell clock drawn and run: every cell period 2, the trains 101010 and 010101 in antiphase, as the caption states (chapter 23) |
| `nand_chain.py` | `paper/figs/fig-16-nand-chain.png` | the NAND chain of chapter 9, assembled and run by calling `chain_verify.py`'s own code from the tree's `antmachine.zip`: the drawn AND at the origin, a 48-cell 92-step corridor wrapping the left side, the drawn NOT entered from the west, one continuous ant, and chapter 9's four rows 292, 292, 300 and 364 printed by the run (chapter 9); the second, cheaper-corridor circuit at 553, 553, 561 and 441 is printed beside it from `verified_open_items_2_to_7.json` and is text, not the drawing |
| `crossing_organ.py` | `paper/figs/fig-20-crossing-organ.png` | the Fig. 42(a) transcription as one complete frame, every cell outlined, with a cell-scale inset: 56 live cells, 10 excited in the transcription's own state, a1 reaching b1, b2 never reaching a2, and D8's internal in-degree 0 (chapter 23) |
| `arm_head.py` | `paper/figs/fig-18-arm-head.png` | the two arm-head forms of Fig. 44 transcribed cell for cell, with their ports marked: 44(b) a 5 by 2 block fed at s and o from the left, 44(c) a 2 by 5 block fed at s' and o' from below, both checked quiescent with no drift over 40 steps; the annotation records chapter 24's correction to the earlier reading of 45(b) (chapter 24) |
| `ant_exit_spiral.py` | `paper/figs/vn-ant-exit-spiral.png` | one run from a 50 per cent cloud of half-width 8, seed 20261214, at seven steps from 137 to 2597, with the flipped cell marked both ways (chapter 7; lag as chapter 32) |
| `arm_advance_trace.py` | `paper/figs/vn-arm-advance-event-trace.png` | the arm's horizontal advance, 11101101110000 into s (Burks p. 274; chapter 24) |
| `retreat_trace.py` | `paper/figs/vn-retreat-event-trace.png` | the arm's horizontal retreat with gamma and delta, four printed stages (Burks p. 275; chapter 24) |
| `vertical_retreat_trace.py` | `paper/figs/vn-vertical-retreat-event-trace.png` | the arm's vertical retreat with gamma and delta, four stages reconstructed to p. 277's length of 47 (Burks p. 277; chapter 24) |
| `cu_emitter_trace.py` | `paper/figs/vn-cu-emitter-event-trace.png` | the control unit's emitter driving the arm: the 19-bit v_adv opcode carried in a pulser, one seed pulse, no host writes after t = 0 (chapter 37) |
| `phase_ring_staircase.py` | `paper/figs/vn-phase-ring-staircase.png` | the eight-phase one-hot ring that clocks the ROM: a staircase, one row per ring cell, not an event trace (chapter 37) |
| `handshake_trace.py` | `paper/figs/vn-handshake-event-trace.png` | the handshake: one emitted train split to the arm port and the op-done lane, and the lane carries it with the arm severed (chapter 37) |
| `halt_trace.py` | `paper/figs/vn-halt-event-trace.png` | the halt: PP(1) stopped at t = 60, nineteen pulses of tail, quiescent at t = 82, against the same machine with no stop (chapter 37) |
| `vadv_divergence.py` | none, see `docs/fig46-vertical-advance-divergence.md` | the vertical advance as printed (Burks Fig. 46; chapter 24): 2 of 5 from the printed port, so a record and not a trace |
| `injection_divergence.py` | none, see `docs/fig49-injection-divergence.md` | the starting-stimulus injection (Burks Fig. 49; chapter 24): the mixed-class reading delivers no pulse, so a record and not a trace |

## The paper's orientation

Every figure is drawn in the paper's lattice coordinates: x increases east, to the right, and y
increases north, upward. That is chapter 1's convention, it is how every constructor figure here
is drawn, and `scripts/build_ant_walk.py` says so in as many words when it places the reader's
board on the page. A coordinate pair in the prose therefore maps to the page the same way in every
figure: a drift of (-2,-2) is two cells west and two cells south, left and down on the page.

Run any of them from the repo root:

```bash
python3 scripts/figures/arch_programme.py
python3 scripts/figures/arch_states.py
python3 scripts/figures/arch_machine.py
python3 scripts/figures/arch_tapes.py
python3 scripts/figures/arch_constructor.py
python3 scripts/figures/cu_blocks.py
python3 scripts/figures/ant_transition_frames.py
python3 scripts/figures/ant_step_frames.py
python3 scripts/figures/ant_forty_steps.py
python3 scripts/figures/ant_highway_readset.py
python3 scripts/figures/ant_exit_spiral.py
python3 scripts/figures/crossing_organ.py
python3 scripts/figures/nand_chain.py
python3 scripts/figures/colour_ladder.py
python3 scripts/figures/onset_hist.py
python3 scripts/figures/clear_bus.py
python3 scripts/figures/clock_organ.py
python3 scripts/figures/arm_head.py
python3 scripts/figures/arm_advance_trace.py
python3 scripts/figures/retreat_trace.py
python3 scripts/figures/vertical_retreat_trace.py
python3 scripts/figures/cu_emitter_trace.py
python3 scripts/figures/phase_ring_staircase.py
python3 scripts/figures/handshake_trace.py
python3 scripts/figures/halt_trace.py
python3 scripts/figures/vadv_divergence.py
python3 scripts/figures/injection_divergence.py
```

Each prints the numbers the figure rests on, so a mismatch shows up in the console as well
as in the image.

**The ring rule.** A flip to white is drawn as a red ring, and a ring can show red on only three
of its four edges: the ant's blue box is drawn at zorder 6 over the ring at zorder 5, so it covers
the ring on the edge the two cells share. Three of four is a complete ring, and the checks read it
that way.

The figures are reproducible under the pinned toolchain in `scripts/figures/requirements.txt`,
matplotlib 3.10.9, numpy 2.2.6 and pillow 12.3.0, which is what the committed PNGs were drawn with.
A different matplotlib rasterises the grid differently and moves every panel edge with it; each
script refuses to draw under another version rather than claim a reproduction it cannot make, and
the checks report the moved grid correctly instead of masking it.

## Checking a figure on another machine

Each script's check reads its own PNG back and compares the cells with the run, and that check is
meant to pass on any machine. Byte identity of the PNG is not: matplotlib writes its own version
into a tEXt chunk, so the same drawing under a different matplotlib differs in the header even
when every pixel matches. Compare decoded pixels instead, by loading both images, comparing the
RGBA arrays and reporting the count of differing pixels; byte identity is a same-machine check and
is what the figure commits here rely on.

## How a cell is read

The five ant checks (`ant_step_frames`, `ant_forty_steps`, `ant_transition_frames`,
`ant_highway_readset`, `ant_exit_spiral`) read their own PNG back by geometry, not by a colour
average over a patch. Each cell is read twice: its middle, and each of its four edges. A filled
mark fills the middle; a ring is a line along the edges, so a ringed cell has an empty middle and
red (or blue) on three of its four edges, not four, because the ant's box is drawn over the ring
on the edge the two cells share. Three of four is a ring. A ring's line is centred on the cell's
boundary, so each edge strip reaches a pixel past the boundary, and an edge counts only when the
line runs along its full length: a neighbouring cell's ring touching a corner is not an edge.
Colours are read by hue, so a blended edge pixel still counts and no palette value is assumed.

When a check reads a grid of drawn cells, the axes run half a cell past the outermost cells on
every side, not a whole one. A frame computed with a whole-cell margin drifts, and the drift is
worst at the far corner: it has produced 3 wrong cells and then 93 on the same figure. Read the
frame as box + 0.5 * cell, and check the corner cells first, because they show the drift.

A check that takes its expected value from the same source as the value it is checking verifies
nothing. This is the third time that defect has been found in this repository, after the Lean gate
and the challenge suite, and it is why every check here reads the drawn image and nothing else: the
run's answer and the image's answer are compared, never assumed to be the same.

Each of the five also runs three broken cases on every run, in memory, on the image it has just
drawn: one cell's fill erased, one ring erased, and one cell's colour moved to the wrong value.
Each broken case must be caught and named at the cell that was changed, so a check whose failure
path has never been exercised cannot pass quietly.

## What the ablation means

For each effect the script runs the stage again with only its first *k* bits and finds the
smallest *k* at which the cell holds the state the printed frame shows. That *k* is the bit
the connector starts from. It is a prefix test, not a single-bit flip: it establishes that
the effect does not happen without that bit, given the bits before it.

Readings the figures depend on:

- **The advance** runs on arm3.py's `FRAME_A`, the Fig. 45(a) transcription. Three of its
  four effects are gated by their bit; B2 to U is timed by its bit rather than gated, since
  without it the cell still clears one step later.
- **The retreat** runs on Fig. 47(a) at the 1200-dpi reading: three cells in row 1, two in
  row 2, the row-two block offset one column right, so its cells sit under B1 and C1. The
  row offset is what the figure carries and what the earlier aligned reading lost.
- **The emitter** is `SEQUENCER-ARM` from `tests/vn29-constructor/153-crossover/`. Its pattern is
  a ROM: the pulser carries the opcode sequence, so the same nineteen bits are the drive and
  the program. Three of its four effects are gated by a bit and the fourth is not. `(50,11)` to T010 is
  gated by bit 6, `(49,11)` to T020 by bit 10, `(49,10)` to T030 by bit 13; `(50,10)` to T110 is
  gated by nothing, since every one of the nineteen flips loses it while a seventeen-bit prefix
  still lands it, so it is timed by the train's tail and the figure says so. The delay after a
  bit is the pulser's own and not a fixed gate delay: the pattern is two steps faster to start
  for every bit it does not carry, which the script prints as a table.
- **The handshake** is `OP-DONE-HEAD-ADVANCE` from the same directory. Its claim is a wiring
  claim, so its ablation is the two severs rather than prefix truncation: the op-done lane
  carries all ten pulses at the same steps with the arm severed, and none with the split's
  input cut. That is what makes "done" a tap on the emission and not a report from the arm.
- **The halt** is `HALT` from `tests/vn29-constructor/153-crossover/`. Its dependency is the
  stop, and the measured surprise is that the tail does not depend on when the stop lands:
  stopping at any of t = 20, 30, 40, 50, 60, 70, 80, 90 or 100 gives nineteen pulses and
  quiescence twenty-two steps later, every time. The figure draws the stop at t = 60 and the
  script prints the sweep, so the caption's "wherever it arrives" is a measurement and not a
  turn of phrase.
- **The exit and the spiral** run on the cloud the caption's seed names: the 17 by 17 square of
  half-width 8, cells taken in x-major order, a cell black where `random.Random(20261214).random()`
  falls below 0.5, which gives 156 black cells. The generator the old PNG came from is not in the
  repository, so the convention was recovered rather than read: with that cloud and chapter 7's
  rule, the old figure's step-137 panel reproduces exactly, 157 cells with the ant on the same
  cell. The script prints the cloud size, so a different reading of the seed shows up there.
- **The vertical retreat** runs on Fig. 44(c)'s vertical stem: A2 special-up, as the figure
  draws the left column, and stage (c)'s two arrows read as special. The earlier 600-dpi
  reading, A2 ordinary and the same arrows read as single, leaves A1 and B1 unmoved and
  scores 1 of 5 at frame (c); the script prints both. Its four stages are a reconstruction,
  not a printed sequence: the book gives only their length, 47, which is what the figure
  carries for gamma = C00 (4 bits) and delta = T000 (5 bits).

## The schematics: one palette, one meaning

The six block diagrams (Figures 1, 3, 7, 11, 14 and 22) are drawn by scripts like every other figure
here, from a block list in the script. Two rules hold for all of them, and `blockfig.py` enforces
both so the seventh schematic inherits them.

**Colour says whose work a block is, and nothing else.** Blue is von Neumann's material, tan is this
work's, pink is what stays open, and grey is Langton's rule, which is neither. Every figure that
colours a block carries its own small legend, because a key that lives in one figure is not a key.
A figure that needs a second distinction, such as Figure 22's stores against its delays, carries it
in the label or the shape and never in a second meaning for the same colour: the stores and the
delays are both the book's, so both are blue.

**A label is checked against the block list, not against itself.** Each figure holds its blocks as
records, the drawing reads only those records, and after drawing, every label is read back out of the
PNG and compared, as a bitmap rendered through the same path, with the string the record holds. A
label that drifts from the list fails the way a wrong cell fails a cell read. The check also reads
each block's fill and border from the image and refuses a label that reaches its border, and each
label is fitted to its box before drawing, so nothing can overflow by construction. Four broken
cases run on every run: a fill in another kind's colour, a label on its border, a label string the
list does not hold, and an arrow's line erased along its path.

**An arrow is checked too, because it is the one element the first three checks did not read.** Every
arrow's start point must lie on a block's edge, its end on a block's edge, and the ink along the
path between them must be continuous. An arrow may not start on another arrow's head or line, even
where that point is also on a block's edge: a connector that grows out of another connector's head
reads as one thing and is two. That case is tested on every run, because a rule the check quietly
does not enforce is worse than no rule.: the check walks the drawn path, which is a straight line or
matplotlib's own arc, and fails an arrow that starts in blank space or that is broken. Figure 22 had
two arrows that began level with the CU box but outside its footprint, which reads tidier than the
hand-drawn version and is still a connector from nowhere; the check is what caught it.

## The one figure that is not an event trace

`phase_ring_staircase.py` breaks the form on purpose. Every other figure here carries a bit
strip on the time axis because its operation has a drive, a sequence of bits, and the figure's
job is to say which bit delivers which effect. The ring has no such drive: it is seeded once,
and its claim is an order over cells, one hot cell at every tick and the eight taps in a strict
rotation. A strip would be decoration carrying nothing, so that figure is a staircase, one row
per ring cell with a marker at each tick it is hot, and the two-hot control on its own greyed
row. The deviation is a decision, not an inconsistency, and the caption says which form it is.

## Operations with no figure

Where the printed block does not reach its printed frames, the deliverable is the run and not
a drawing, because a trace would have to show a drive the figure does not print:

- **The vertical advance (Fig. 46).** 2 of 5 driven into the port chapter 24 names, and stage
  (c) cannot be reached from the three cropped ports at all. `docs/fig46-vertical-advance-divergence.md`
  has the cells, the steps and the smallest change of the drive that reaches each frame.
- **The starting-stimulus injection (Fig. 49).** The mixed-class reading delivers no pulse and
  leaves the tip at T120. Two class-consistent drives each deliver one pulse and restore the
  tip, so what fails is the class reading and not the block. `docs/fig49-injection-divergence.md`
  has both and the trace of the failing one.
