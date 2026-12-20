# Step 3 handover: what is landed, what is measured, what a next run must not re-derive

Written 2026-12-20 15:58 SAST, at the end of the run that built the coincidence,
inhibit and train-merge organs. Branch `vn29-step3-opcode`, off `2a126da`.

## Landed

| commit | what | gate |
|---|---|---|
| `c3d7e87` | `opcode_coincidence_gate.py`, three-input AND from one confluent | 15 cells, only 1,1,1 fires at t=6 |
| `c3d7e87` | `opcode_inhibit_gate.py`, 0-bit inhibition by a special kill pulse | 17 cells, window kill launch t=0..3 |
| `1d8bb5c` | `opcode_train_merge.py`, three trains onto one arm port | 17 cells, merge behaviour and the one-step separation measured |
| `1aa28a4` | `opcode_slot_gate.py`, one slot assembled from the three organs | 17 cells, all eight (A,B,strobe) combinations, exactly 1,0,1 fires at t=10 |

All three replay clean on the independent rule in `replay_verifier.py`
(`--module <path>`, sparse engine): 0 mismatched reads.

## Measured numbers: do not re-derive these

- **Coincidence latency.** Inputs launched at t=0 with wires of 4 cells: output
  excited at t=6. Four steps of wire, two steps of confluent delay.
- **Inhibition window.** With 1,1,1 the kill inhibits when launched at t=0,1,2,3
  and fails from t=4. The budget is three steps before the fire.
- **Merge behaviour, and the separation it forces.** Two trains launched in the
  same step merge to three pulses out of six: an OR at one cell collapses
  simultaneous excitation, so this is how the merge behaves rather than a defect
  in it. One step of offset is enough for six clean pulses. That makes a one-step
  separation between slots a requirement the sequencer has to meet, not a
  tolerance it may drift inside.
- **Slot selection.** With the three organs assembled, all eight combinations of
  (A, B, strobe) were run and exactly one fires: A=1, B=0, strobe=1, arm excited
  at t=10. A B pulse inside the inhibition window destroys the output cell, so a
  code that needs B=0 cannot fire when B is 1.
- **Reader reachability (Step 2, still true).** From outside the store band,
  exactly one bit line is reachable per open side: b0 west of the bus and b3 east
  of the tap, at every band offset from 0 to 100, with row 20 present or deleted.
  The four bit levels are one-cell feedback lines (columns 6, 24, 42, 60) and
  re-pointing them breaks delivery: T030 reads 0101 becomes 0111, C00 1010
  becomes 1111.
- **Frame gate.** `multi_opcode_tape_gate_ongrid.py` at `66f83bc`: 2 PASS, 1 FAIL
  (validity decode absent), exit 1. Unchanged by the Step 3 organs, which are
  separate files.

## What Step 3 still needs

1. **Two more bit lines per slot out of the store band.** This is where the
   reader fork bites: under the current band only b0 and b3 are reachable, so two
   extra lines per slot cannot be routed without either a relayout or a decode
   that sits outside the frame. Not started, and the only item that needs the
   fork resolved.
2. **Three slots wired to the three trains.** The organs exist (`c3d7e87`,
   `1d8bb5c`) and one slot is assembled and passing (`1aa28a4`); wiring three
   slots to the three trains is the step that remains.
3. **The strobe.** The coincidence gate's third input is used as the strobe in
   the organ; how the frame's strobe reaches each slot's third input is not
   built.

## Steps 4, 5, 6: not started

- **Step 4, sequencer.** Needs the separation number above (one step) and the
  slot timing; nothing exists yet.
- **Step 5, writer.** Nothing exists.
- **Step 6, the child.** Nothing exists. It is the 6,329-cell child that houses
  its own arm, controller and RWEC; the 380-cell-per-character tape figure means
  the 4.0e14 projection must be redone on 380 before the run is sized.


## Numbers a Step 4 run inherits: do not recompute these

All of these are measured in this tree. The file that owns each is named, so a
successor can re-check one if it changes rather than re-deriving the lot.

**From the Step 3 organs** (`opcode_coincidence_gate.py`, `opcode_inhibit_gate.py`,
`opcode_train_merge.py`, `opcode_slot_gate.py`):

| number | value | what it constrains |
|---|---|---|
| coincidence latency | 6 steps with 4-cell wires (wire length + 2 for the confluent's double delay) | when a slot can fire after its bits are presented |
| inhibition window | kill launch t=0..3 for a fire at t=6; fails from t=4 | the sequencer must present a 0-bit's kill at least 3 steps before the coincidence fires |
| slot latency | arm probe excited at t=10 (4-cell A wire, 4-cell strobe, 4-cell arm) | slot-to-arm delay |
| slot separation | 1 step minimum; same-step trains merge 6 pulses into 3 | the sequencer's clock granularity: one step between slots, as a requirement |

**From the frame and the reader** (`multi_opcode_tape_gate_ongrid.py`,
`149-tape-reader-mc/tape_reader_mc.py`):

| number | value | source |
|---|---|---|
| readout rate | 95 steps per character, linear (R4: steps 217, 312, 407, 502 at k=0..3) | `tape_reader_mc.py` R4 |
| store latch rise, T030 | t=218 (b1), t=256 (b3) | Step 2 measurements |
| pulser trigger | t=761 | Step 2 measurements |
| veto end-of-line | 30, 35, 46, 51 steps by route (1011, 1111, 1100/1101, 1110) | `validity_decode_4bit_findings.md` |
| validity decode | 15 of 16 words exact; 6 of 6 illegal words rejected with the readout gate | `validity_decode_4bit_gate.py` |
| cells per character | 380 routed (285 standalone + 95 for the b3 route); 6499 characters = 2,469,620 cells routed | `build_routed` against `build_mc_and_store` |
| frame gate | 2 PASS, 1 FAIL (validity decode absent), exit 1 | `multi_opcode_tape_gate_ongrid.py` |

The 380 figure is the one the 4.0e14 projection must be redone on before the run
is sized; 285 is the standalone tape and understates the machine.

**From the rule itself** (so a sequencer does not re-derive primitives):

- A confluent is an AND with a two-step delay; ordinary transmission reception is
  disjunctive, so one cell with several aimed wires is an OR.
- An excited special transmission state destroys an ordinary cell it is aimed at:
  that is the kill, and it is the only inhibition primitive.
- The eight sensitized states advance on their own clock with no excitation
  arriving; 19 of the 29 states move with all four neighbours unexcited. A sparse
  simulation must treat every S state as live, which cost one wrong engine
  already.

## The fork, and which side each commit assumed

Every Step 3 commit assumes **no reader relayout**: the organs are built against
the reader as it stands and are separable from the band. If the fork goes the
other way, the organs themselves do not change; only how their inputs are routed
out of the store band does.

## Toolchain notes

- Lean 4.36.0 was installed with elan in this environment; the box had no Lean
  before. `154-lean-guarded-sim/` builds with `lake build`; `cross_check_rule.sh`
  compares the Lean rule with `vn29.py` over all 29^5 neighbourhoods, hash
  `4939036776235510387` on both sides.
- `replay_verifier.py --module PATH` re-runs a gate's `main()`, so a sweep writes
  into `results/` directories and dirties the tree. Run it in a throwaway worktree
  or check `git status` after.
