# vn29 build record, 16 December 2026

Where the constructor stands after one evening of gating, what is measured, what is not, and the rules the day produced. Every claim below was traced against the repo at the commit named, not taken from a print line.

## Measured and green

Register organ. Sets from a single drive of five contiguous excitations at the port, holds after the driver stops, clears on a spacing-5 train, reads from one cell at (0,2) as 0/1/5, branches only on HOLD. The latch signature is T001 C11 T021 T011. Five contiguous excitations set it; four only part-set it; a single gap of 2 costs one extra pulse.

Sequencer. Four latches in a chain, READ at 5, ERASE at 10, WRITE at 15, ADVANCE at 20. Full held signature asserted at every step of a static window, order strictly increasing, and the break deletes a middle latch so downstream stops while upstream keeps firing. Commit 976f23b.

Read side. Positional scan proven: tape bit cell to rail to wire to offspring, nothing written by Python. Character map settled for all fourteen characters and constant over a long window, so the map is a real settled encoding rather than a phase sample.

Stopper and tail stop, commit 73df5eb. All fourteen characters write a non-U readout. Cutting the stopper splits only character 0. Cutting the tail stop kills only T000, T020, T100 and T120.

Two characters on one grid, commit 1422cd6. Character 1 settles to T000 at t=73, character 2's scan starts at t=78, character 2 settles to T010 and holds to t=400. Both values were predicted in advance by the independent character map. Cutting the delay wire leaves character 1's history identical step for step and takes character 2's scan to None.

## Not measured, or not what the name says

The two-character grid is two complete readers, 106 cells each, sharing zero cells. Nothing bridges them. So the advance is a timer that starts a second reader, and 175 characters would need 175 copies, about 18,550 cells before anything else.

That grid has no tail stop, so T000, T020, T100 and T120 read U there. The two-character claim covers ten of the fourteen.

ERASE and WRITE are not yet wired to real organs inside the sequencer. The ring is not closed: the second character comes from a delay wire, not a lap.

FULLSCALE-ASM does not reproduce and the full-scale run is blocked on the sequencer.

Tape scaffolding: 74 of every 89 cells a character are replicated. The stage-two premise that the readout rail could be dropped is dead, because the scan reads the rail cell itself.

## Rules the day produced

A gate that cannot fail on the empty machine is not a gate. Five of them were built today: one_char_transcribe, moving_arm, fullscale at b2a561d, sequencer_4phase as a 13-cell wire, and two_char_advance as two separate grids. Each looked green.

Start from the structure that already measures green and add one element to it. Every fix that worked today came from that.

Assert settled states over a window, never at one step. A period-5 ring passed a single-sample check as a settled state.

A break must remove the phase, not the phase and the wire together, or it cannot separate "the organ did it" from "the connection was there".

A latch measures spacing, not pulse count. A wave always delivers a leading gap, so a latch fed from a wave rings and never holds. Five contiguous pulses set a register and a gap of 2 costs an extra pulse.

The scan is character-independent, fourteen cells whatever the bits say. So the advance wants a fixed delay from the scan start, not a counter of the wave, because the wave's pulse count varies from three to five by character.
