# Step 3 handover: what is landed, what is measured, what a next run must not re-derive

Written 2026-12-20 15:58 SAST, at the end of the run that built the coincidence,
inhibit and train-merge organs. Branch `vn29-step3-opcode`, off `2a126da`.

## Landed

| commit | what | gate |
|---|---|---|
| `c3d7e87` | `opcode_coincidence_gate.py`, three-input AND from one confluent | 15 cells, only 1,1,1 fires at t=6 |
| `c3d7e87` | `opcode_inhibit_gate.py`, 0-bit inhibition by a special kill pulse | 17 cells, window kill launch t=0..3 |
| `1d8bb5c` | `opcode_train_merge.py`, three trains onto one arm port | 17 cells, collision measured |

All three replay clean on the independent rule in `replay_verifier.py`
(`--module <path>`, sparse engine): 0 mismatched reads.

## Measured numbers: do not re-derive these

- **Coincidence latency.** Inputs launched at t=0 with wires of 4 cells: output
  excited at t=6. Four steps of wire, two steps of confluent delay.
- **Inhibition window.** With 1,1,1 the kill inhibits when launched at t=0,1,2,3
  and fails from t=4. The budget is three steps before the fire.
- **Train collision.** Two trains launched in the same step merge to three pulses
  out of six: the OR collapses simultaneous excitation. One step of offset is
  enough for six clean pulses. A sequencer must separate slots by at least one
  step.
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
   that sits outside the frame. Not started.
2. **Three coincidence gates wired per slot** to the trains: the organ exists
   (`c3d7e87`), the wiring does not.
3. **The strobe.** The coincidence gate's third input is used as the strobe in the
   organ; how the frame's strobe reaches it is not built.

## Steps 4, 5, 6: not started

- **Step 4, sequencer.** Needs the separation number above (one step) and the
  slot timing; nothing exists yet.
- **Step 5, writer.** Nothing exists.
- **Step 6, the child.** Nothing exists. It is the 6,329-cell child that houses
  its own arm, controller and RWEC; the 380-cell-per-character tape figure means
  the 4.0e14 projection must be redone on 380 before the run is sized.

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
