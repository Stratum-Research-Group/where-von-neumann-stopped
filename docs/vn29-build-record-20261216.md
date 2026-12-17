# vn29 build record, 16 December 2026

This supersedes the two copies sent earlier tonight. Everything below was traced against the repo at the commit named, with a measurement window, rather than taken from a gate's own print line.

## What is green

The register. A single drive of five contiguous excitations at the port sets it, the state is T001 C11 T021 T011, and it holds after the driver stops. Four excitations only part-set it, and a single gap of 2 costs one extra pulse. It clears on a spacing-5 train, reads from one cell at (0,2) as 0, 1 or 5, and the branch fires only on HOLD.

The sequencer, 976f23b. Four latches in a chain, READ at step 5, ERASE at 10, WRITE at 15, ADVANCE at 20. The full held signature is asserted at every step of a static window running to 500, the times are asserted strictly increasing, and the break deletes a middle latch, so with WRITE gone READ and ERASE still fire and ADVANCE never fires. That break is specific: upstream continues and downstream stops.

The read path, e3650c8 and 53902bc. The scan is positional and the character comes off the tape. A bit cell drives the rail, the rail drives the wire, the wire grows the offspring cell, and nothing in the file writes a character anywhere. Moving a tape bit changes the readout, and adding a bit in a different column changes it differently.

The readout, 73df5eb. All fourteen characters write a non-U state, and the state is settled rather than sampled: constant across a hundred-step window. The map is:

- the character 0 gives T010
- the character 1 gives T020
- the comma gives T020
- the full stop gives T030
- the character U gives T030
- T000 gives T100
- T010 gives T000
- T020 gives T110
- T030 gives T000
- T100 gives T120
- T110 gives T000
- T120 gives T130
- T130 gives T000
- C00 gives C00

Cutting the stopper splits only the character 0 into two cells. Cutting the tail stop kills only T000, T020, T100 and T120. Each break moves its own characters and no others.

Two characters on one grid, 1422cd6. Character 1 settles to T000 at step 73. Character 2's scan starts at 78 and it settles to T010 at 146, holding to 400. Both values were predicted in advance by the map above, which was measured separately. Cutting the delay wire leaves character 1's history identical at every step and takes character 2's scan to nothing.

## What is not green

The two-character grid holds two complete readers of 106 cells each, sharing no cells. The advance is a delay wire that starts a second reader, not an arm that walks a tape. At 106 cells for a reader against 89 for a tape unit, 175 characters would add about 18,550 cells. Whether that is acceptable has not been settled, because the sum has not been done against the real tape and constructor figures.

That grid has no tail stop, so T000, T020, T100 and T120 read U there. The two-character claim covers ten of the fourteen characters until the tail stop is in the same grid.

ERASE and WRITE set their latches and do nothing else yet. The ring is not closed, so a second character comes from a delay wire rather than from a lap.

FULLSCALE-ASM does not reproduce, and the full-scale run is blocked on the sequencer rather than on the body.

The tape scaffolding is 84 to 86 replicated cells out of every 89 per character (95% overhead; a character's own bits are 3 to 5 cells). Dropping the readout rail is dead as an idea: the scan reads the rail cell itself, so with the rail removed the slot cannot be read at all.

## Rules the day produced

A gate that cannot fail on the empty machine is not a gate. Five were built today and all five looked green: one_char_transcribe, moving_arm, fullscale at b2a561d, sequencer_4phase as a thirteen-cell wire, and two_char_advance as two separate grids.

Start from the structure that already measures green and add one element. Every fix that held came from that. Every gate that failed came from building the shape of the thing instead of the thing.

Assert settled states over a window. A period-5 ring passed a single-sample check as a settled state.

A break must remove the phase, not the phase and the wire together, or it cannot separate the organ from the connection.

A latch measures spacing rather than pulse count. A wave always delivers a leading gap, so a latch fed from a wave rings and never holds. Five contiguous pulses set a register, and one gap of 2 costs an extra pulse.

The scan is character-independent, fourteen cells whatever the bits say. So the advance is a fixed delay from the scan start rather than a counter of the wave, because the wave's pulse count runs from three to five depending on the character.

A latch is a level rather than an edge, and levels set latches: a held latch (`T001 C11 T021 T011`) drives its output cell to `T001` on 50 of 50 steps, so any held latch can set any downstream latch directly with no burst generator or counter.

## Open, in order

1. Do the duplication arithmetic against the real tape and constructor figures. If duplication is affordable, the reuse question disappears.
2. Put the tail stop into the two-character grid, taking the claim from ten characters to fourteen.
3. Wire ERASE and WRITE to real organs inside the sequencer.
4. Close the ring and give the lap a count.

Status at 23:14. Items 1 and 2 are settled: duplication costs 18,550 cells, 3.2 per cent of the written tape, so a reader per character is affordable and the advance is a clock rather than an organ; the tail stop is in the two-character grid at 029f9de. Item 3 is closed at ca15a88, with the erase isolated by cutting its drive rather than its latch. Item 4 is half closed: the ring closes at f1b5a29, but the lap stop is a Python condition and the cell-driven stop is unbuilt, because neither the latch nor the counter can capture a pulse 20 steps apart.

Status at 23:38 (reader closed). FOURTEEN-CHAR-4PHASE (`94ae4a6`, 2/2 PASS) chains all 14 characters in alternating-neighbor order with every tile erased (`U`), and cutting ADVANCE at character 8 leaves the first 8 exact and the last 6 diverged. Remaining: the tiled constructor writing its own offspring row.

Status at 23:47 (constructor mechanical half closed). TILE-WRITE-ONE (`38d5612`, 3/3 PASS), TILE-WRITE-TWO-CELLS (`dc3472d`, 2/2 PASS), TILE-WRITE-TEN (`7b2d914`, 3/3 PASS), and TILE-WRITE-175 (`cb3c1c5`, 2/2 PASS) verify 175 tiles at pitch 25 writing settled `['T000', 'C00']*5` at `t=100` (checked against the child latch rather than a prior run), with local release isolation and local cut-wire breaks. Remaining: reading the book to settle whether 175 of these rows is the full child body or only its first row structure.

## Summary for the paper (16 December 2026)

1. **Character map & reader properties:** 14 characters to settled states, 10 in a row predicted in advance and all 10 right (`8c670a7`), then all 14 in alternating-neighbor order (`94ae4a6`). Two reader properties: (a) the marker bit is not checked (removing it silently decodes as `T100` rather than raising), and (b) reading is not idempotent (a 175-char read writes 175 cells at row `0` and clears 175 at row `-1`).
2. **Four-phase machine on one grid:** Read, erase, write, advance, with a fresh reader showing each consumed tile empty (`U`).
3. **Two design rules:** A held latch is a level and drives continuously (`50/50` steps); a written cell has to be released to settle (`C11 -> C00`) or it stays excited.
4. **Gate and break discipline:** Five gates passed while proving nothing (`one_char_transcribe`, `moving_arm`, `fullscale` at `b2a561d`, `sequencer_4phase` as a 13-cell wire, `two_char_advance` as two separate grids), each caught by tracing the grid and requiring specific breaks.
5. **Tape layout & pitch reconciliation (`FIVE-PLANES-875` `40cbd60`):** Five planes of 175 (`875` cells, one cell per bit position) pass `875/875` (`40cbd60`). The **tape-unit / scanner slot pitch** is **26** columns (`0` collisions with the `28`-column reader; `25` collides by 1 cell), while the **clock-bus tap pitch** in `CLOCK-BUS-175`, `BUS-TO-TILES-175`, `BUS-READOUT-175`, `LOOP-175`, `CLOCKED-VS-PICTURE`, and `ACTION-SEMANTICS-175` is **25** columns.
6. **Paper defects resolved:** `a` is defined equal to `alpha` (body width in columns), and the ch.26 pitch sentence is repaired to state pitch `26` without mid-sentence parenthetical interruption.
7. **Arm-retreat universality (`ba409ef` restriction withdrawn):** With Step 3 (starting-stimulus injection) included, `10,000` `2x2`s gave `wrong=197, debris=2084`; with Step 3 omitted (`Step 1+2+4` only), exhaustive `2x2` (`10,000/10,000`) and exhaustive `3x2` (`1,000,000/1,000,000`) both give `wrong=0, debris=0` with origin tip intact (`4x4` `n=300` and `10x10` `n=50` are sampled `0/0`). This licenses universality over the quiescent `2x2` and `3x2` classes; it does not license bodies with excited content or exhaustive `4x4`.
8. **Run arithmetic (`RESUMABLE-HARNESS` `c33ef1e` vs `CLOCK-BUS-175` `c271156`):** At the measured `240k` cell-steps/s, the `4.0e14` cell-step full-scale bound is `52.9` years; by contrast, reading `6,499` characters at the `26`-step clock stagger is `~169,000` steps (`1.06e9` cell-steps on `6,300` live cells, `~74` minutes, growing `2-3x` as the child's cells are added, at `~833.6 MB` RSS per `6,300` live cells).
9. **Claims & explicit non-claims:**
   - **Claimed (measured):** exhaustive `2x2` (`10,000/10,000`) and `3x2` (`1,000,000/1,000,000`) quiescent arm universality; `175`-tap `CLOCK-BUS-175` (`c271156`, `4..4528`); `BUS-TO-TILES-175` (`4806345`, `0` planted `T001`s); `BUS-READOUT-175` (`0ba8d9f`, `175/175`); `LOOP-175` (`4b088fe`, `175/175`); `FIVE-PLANES-875` (`40cbd60`, `875/875`); `CHILD-SELF-START` (`95e34f9`); `SECOND-GEN-REPRO` (`b2cbddd`); `PROGRAM-TAPE-6499` (`2187d38`); `LEGAL-TAPE-6499` (`4916d21`).
   - **Explicitly not claimed:** bodies with excited `t=0` content, exhaustive `4x4` (`10^16` space, sampled `n=300`), and full-scale `6,499`-char end-to-end 29-state tape equality.
10. **Control cell write & scaffolding item:** In-place control-cell write/overwrite/erase is evidenced by `WE-1`..`WE-4` and `CW-1` (`196/196` vs `50/196` OR-only arm), while `MINIMAL-CONTROLLER` (`5f67f72`) tests 1-bit clock+demux ordering on two empty ports. The `89`-cell/char figure (`87` steady + `2` read cells = `3..5` data + `84..86` scaffolding, `95%` overhead) is consistent by layout arithmetic and not yet produced by a pitch-`26` cell-count script.

**Explicitly not claimed yet:** full-scale $\alpha \times \beta$ body construction, full-scale starting-stimulus injection, and 875-cell tape equality do not exist yet (the body and injection exist and pass at `2x2`, `3x2`, and `4x4` in `cu4_repro_small.py` at `32e1d85`).
