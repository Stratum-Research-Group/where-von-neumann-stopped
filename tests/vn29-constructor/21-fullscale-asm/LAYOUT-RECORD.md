# Layout record: `fullscale_asm.py`, layout A vs layout B

Both layouts stay on the record. Numbers belong to the layout they were measured on, not to the machine.

- **Layout A** is `cf77519` (also `HEAD` before `c73f369`): the sequencer pulser's terminal confluent lands on the
  port cell `(51,29)` and is silently overwritten by a plain wire cell. The 6.65-hour run used this layout.
- **Layout B** is `c73f369`: the pulser is placed one column left so its terminal confluent survives, and every
  placement in `build_single_grid` goes through `set_guarded`, which raises on any overwrite of a different cell.

Measured with `measure_layout.py` (900 steps, `T030` unless noted). Layout A figures were taken from the tree at
`e9068d3`, whose layout is identical to `cf77519`.

| quantity | A (`cf77519`) | B (`c73f369`) |
|---|---|---|
| cells at t=0 | 1,528 | 1,530 |
| cells after 900 steps (`T030`) | 1,530 | 1,532 |
| head cells `(49,30)`,`(49,31)` after (`T030`) | T030, T020 | T030, T020 |
| first tick `(49,30)` / `(49,31)` non-`U` (`T030`) | 692 / 687 | 695 / 690 |
| peak active set (`T030`), tick | 28 at t=680 | 29 at t=684 |
| active at t=900 (`T030`) | 19 | 19 |
| head cells after (`T020`) | U, U | U, U |
| peak active set (`T020`), tick | 16 at t=204 | 16 at t=204 |

Gate results (pass counts) on each layout:

| gate | A (`cf77519`) | B (`c73f369`) |
|---|---|---|
| `ASM-HEAD-ADVANCE` (`fullscale_asm.py --self-test`) | 3 of 3, kill/resume exact at 1,530 cells | 3 of 3, kill/resume exact at 1,532 cells |
| `CU5-HEAD-ADVANCE-CHAIN` | 4 of 4 | 4 of 4 |
| `OP-DONE-HEAD-ADVANCE` | 4 of 4 (own layout, independent of this builder) | 4 of 4 (unchanged) |
| `BUILD-NO-OVERWRITE` | not applicable: the layout is rejected by it (BN-3) | 4 of 4 |
| `FULL-CHILD` | red: 2 newly written cells, 6,329 required | red: 2 newly written cells, 6,329 required |
| `TILING-6329` | red: 2 cells grown, 6,329 required | red: 2 cells grown, 6,329 required |

Not re-measured on layout B: the 6.65-hour run (710,000,000 steps, peak active 28, 566,948 cells). Those figures stay
pinned to layout A. A layout-B run would not be a repeat of it.

Notes for a later reader:
- Measured by diffing the two builds' cell sets: the sequencer is translated one column left. 94 cells exist only in A,
  96 only in B (net +2 cells at t=0, 1,528 to 1,530), and 39 positions hold a different value in B. At `(51,28)` the
  cell changes from a plain wire to the pulser's terminal confluent.
- The head-advance timing moved by +3 steps (687/692 to 690/695). That is consistent with the restored confluent
  (a confluent costs 3 steps against 1 for a wire cell, per `03-pulser-and-class-converter`) plus one extra cell on the
  readout run, but the two contributions were not separately measured.
- The head cells are the arm's head advancing one row after a single `v_adv` train. They are not offspring.
