# The captions against the runs: what each figure claims and what settles it

The rule for this pass, and it is the author's: every caption claim is tested against a run or a
printed number, never against a reading of the drawing and never against a search's negative.
Anything that can only be settled by looking at the drawing is marked as a reading on its face.
Anything that cannot be settled at all is listed as untestable rather than passed.

The method is mechanical first. Every caption in `paper/where-von-neumann-stopped.md` was parsed,
its numbers extracted with chapter references and figure numbers stripped, and each number looked
for in the output of the script that draws that figure. What survives that filter is either a number
the script does not print or a number that belongs to a chapter or a result file, and each of those
was then read against its source by hand.

Twenty-eight figures. Twenty-five have a generator. Three do not, and those three are untestable
here, not passing.

## Status, figure by figure

| figure | how its numbers are settled | status |
|---|---|---|
| 1 the programme | chapter ranges only, no measurement; blocks and arrows now checked by `arch_programme.py` | tested by construction |
| 2 first eight steps | `ant_step_frames.py` measures the flips and reads all eight panels back | tested by run |
| 3 the state spaces | counts printed from `vn29.py`; `arch_states.py` asserts 4 directions and 29 states | tested by run |
| 4 the colour ladder | `colour_ladder.py` reads the census files and asserts 9,978, 11,386, 43,264, 119,673, 233,232 | tested by run |
| 5 forty steps | `ant_forty_steps.py` measures the longest run (four, and three at step 40); 9,978 is the ladder's, 9,977 is chapter 27's printed onset | tested by run and printed number |
| 6 transient and road | `ant_transition_frames.py` measures both paths and the shift between them | tested by run |
| 7 the machine | `arch_machine.py` checks blocks and arrows; the counts are chapter 8's and chapter 9's | tested by printed number |
| 8 AND | `gate_grids.py` draws it from `antlib.GATES`, checks its own cells, and compares every cell against the committed digitisation; the 4 cells that differ are settled by a run, below | direction reproducible, 4 cells corrected |
| 9 NOT | same, and the same 4-cell pattern, settled by the same run | direction reproducible, 4 cells corrected |
| 10 the chain | `nand_chain.py` runs the chain and prints 292/292/300/364; it now also prints the entry (0,5), the corridor from (28,5), the NOT entry (0,27) and the output (9,33),(10,33), which the caption states | tested by run |
| 11 the tapes | `arch_tapes.py` checks blocks and arrows; the claims are chapter 17's and 20's | tested by construction and printed number |
| 12 tree against merge | no generator: the colour and merge packages are not in the tree | untestable, blocked |
| 13 the highway read set | `ant_highway_readset.py` asserts 41 cells, the 38 to 53 range, the drift, 58/46 turns and the 10-cell swept extent normal to the drift at all 104 phases, and reads 8,649 cells back | tested by run |
| 14 the constructor | `arch_constructor.py` checks blocks and arrows; every block carries its chapter | tested by construction |
| 15 the clear bus | `clear_bus.py` prints the gates at (2,15), (2,36), (2,57), the clock's 58 cells and period 57, d4 at 254/368/482 and the 29 to 80 window | tested by run |
| 16 the clock organ | `clock_organ.py` runs the organ and prints both trains | tested by run |
| 17 the crossing organ | `crossing_organ.py` draws the transcription and reads 56 cells back | tested by run |
| 18 the advance | `arm_advance_trace.py` prints the trace and ablates each connector | tested by run |
| 19 the arm head | `arm_head.py` imports the transcription's own quiescence check and now prints each block's shape, 5 by 2 and 2 by 5, which the caption states | tested by run |
| 20 vertical retreat | `vertical_retreat_trace.py` prints the 47-bit drive and the four stages | tested by run |
| 21 the retreat | `retreat_trace.py` prints the trace and ablates every connector | tested by run |
| 22 CU as the book gives it | `cu_blocks.py` checks blocks and arrows; the figure shows no count | tested by construction |
| 23 the onset histogram | `onset_hist.py` checks each census adds up and ends at the caption's largest onset | tested by run |
| 24 the exit spiral | `ant_exit_spiral.py` measures the first step outside the square (49) and the 156-cell cloud; the seed is in the script | tested by run, seed by reading the script |
| 25 the emitter | `cu_emitter_trace.py` prints the four landings and the prefix truncations | tested by run |
| 26 the phase ring | `phase_ring_staircase.py` prints the ring, the taps and the lap length | tested by run |
| 27 the handshake | `handshake_trace.py` prints both lanes and the severed-arm control | tested by run |
| 28 the halt | `halt_trace.py` prints the tail, the quiescent step and the no-stop control | tested by run |

## Gaps found, and what each needs

**Figure 13's swept width: measured, and the caption is right.** The caption says "the swept width is
10.000000 cells at every phase". The script projects each phase's read set on the drift-normal axis,
x+y where the drift is (-2,+2), and takes the extent as the difference between the largest and the
smallest projection: 10 at every one of the 104 phases, printed and asserted, with 10 / root 2 =
7.071068 the band width chapter 21 states. The first attempt at this measured the read set's bounding
box in x and in y instead, got 8, 7 and 6, and called the caption unbacked; the caption was right and
the quantity was wrong.

**Figures 8 and 9: what the generator establishes, and what it does not.** `scripts/figures/gate_grids.py`
draws both gates from `antlib.GATES` in the committed figures' palette, to-left blue and to-right tan,
with grey where the committed figure has a hatched break, the same title and the same legend. It
reads its own PNG back cell for cell and every cell matches the library. It then reads the committed
digitisation, kept at `tests/vn29-constructor/01-stage2-figure-fidelity/gate_transcriptions/`, and
compares every cell: 616 cells for the AND and 234 for the NOT, of which 14 and 5 are hatched.

What that establishes: the direction colouring is reproducible from the library and checked against
the digitisation. What it does not: the hatched breaks and the 600 dpi are provenance with no artifact
in the tree, and the captions keep that claim on the author's word.

What it found, and what settles it: four cells per gate differ, the output register's cells, rows 20
and 21 at columns 9 and 10 in the AND and rows 11 and 12 in the NOT, the same swap of blue and tan in
both. The script builds the digitisation's reading and runs it beside the library's: the library's AND
computes in 124, 124, 132 and 224 steps, the digitisation's never exits on 11; the library's NOT
computes in 76 and 48, the digitisation's reads (0,0) for input 0 at 144. So the digitisation misread
the register and the figure draws the corrected body, with the reference copies keeping the
digitisation as it was. The captions' phrase "coloured by the arrow direction the digitiser recorded"
is true of the drawing except at those eight cells, and the author's clause for that is what closes
it.

**Figure 10's corridor shape.** The caption says the corridor wraps the left side and threads the
empty cells around the second gate. The run settles its size (48 cells, 92 steps) and its endpoints,
and the figure draws it; the phrase about which cells it threads is a description of the drawn path
and is not something the script asserts. Marked as a reading, and it is the kind of reading the
figure itself carries.

**Figures 8, 9 and 12.** No generator, no package in the tree. Their captions' numbers, 2002, 600 dpi,
and the six tree counts against the six merge counts, cannot be tested here at all. They are recorded
as blocked in `docs/open-items.md` and are not passed by this audit.

**Figure 24's seed.** The seed is a constant in the script and the caption names it. It is settled by
reading the script, not by a run printing it, which is a weaker footing than the rest of that caption;
the step and the cloud's cell count are printed and asserted.

## What this audit does not claim

It does not check any caption against the book. A caption can agree with this paper's own run and
still misdescribe Burks, and that check needs the page images, which is a different pass. It also
does not test prose claims that carry no number: those are readings by nature and the ones that
matter are marked as readings on the figures themselves, the crossing organ and the arm head being
the two that already say so in their captions.
