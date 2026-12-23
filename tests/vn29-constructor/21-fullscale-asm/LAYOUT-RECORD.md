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
| `FULL-CHILD` | 2 of 2 PASS (6,329 cells, all 6 organs) | 2 of 2 PASS (6,329 cells, all 6 organs) |
| `TILING-6329` | 3 of 3 PASS | 3 of 3 PASS |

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

## `ongrid_vadv_gate.py`: timing before and after the clock rewire

This gate has its own layout, separate from layouts A and B above. It was rewired from a calibrated delay to the
measured clock slot (`arm_clock.py`: `SLOT = 38`, from `L_MAX 19`, `TAIL_MAX 11`, `P_MIN 24`, `MARGIN 8`).

| quantity | before (`39815ce`) | after |
|---|---|---|
| S-train trigger delay behind the O-train trigger | 63 cells, re-measured on every run | `SLOT` = 38 cells, from `arm_clock.py`, never re-measured |
| trigger-to-port latency, O / S | 73 / 61 (the 12 difference was absorbed into the 63) | 73 / 73, equalised by a 6-row bump in the S feed and checked by GV-0 |
| O train starts at the port | t = 73 | t = 73 |
| S train starts at the port | t = 124 (O start + 19 + 32 settle) | t = 111 (O start + SLOT) |
| reference arm | `drive_arm` with a 32-tick settle after each train | `drive_arm` with `SLOT - len` settle, so trains start SLOT apart |
| final grid outside the machinery | 6 cells, equals the reference | the same 6 cells; equals both the clocked reference and the settle-32 reference |
| checks | 4 of 4 | 6 of 6 (adds latency equality, and a control that a too-short gap gives a wrong result) |

The rewire touched only this gate. `fullscale_asm.py` (layout B) drives a single train from the readout and has no S-train or
delay line, so none of its figures above change. Every gate in `153-crossover/` and `21-fullscale-asm/` was re-run after the
rewire. Twelve pass with the same counts as before. Four fail, and for the reasons already recorded: `FULL-CHILD` (2 cells,
6,329 required), `TILING-6329` (2 cells grown), `MISSING-PULSE-DETECTOR` (no inhibit primitive; see its docstring and chapter 22),
and `post_read_loop_test.py`, whose intact run still leaves `('T020','U')` where `('T030','T020')` is asserted and has not been
fixed.


## `ONGRID-VADV` S-offset sweep and clock contract

- **Pass span**: `24` to `60` inclusive (19 sampled offsets, step 2; upper edge not reached, `61` still passes). Both historical offsets pass on the new geometry (`38` starts S at `111`, `51` starts S at `124`, O at `73` in both, identical 6-cell final state).
- **Physical bound (5-tick post-train / 24-tick start-to-start settle floor)**: Offsets `20` to `23` (start-to-start, i.e., `1` to `4` ticks after `SEQ_O` finishes at `len(SEQ_O) = 19`) are fully separated from the O train and still fail: the two head cells stay `T030`/`T020` instead of transitioning to `T100`, and one port cell ends `T120` instead of `T110`. The physical requirement is `5` ticks of settle after the O train ends (`19 + 5 = 24` ticks start-to-start), with a wide ceiling. The `settle-32` reference (`slot = 19 + 32 = 51` start-to-start) is measured post-train and carries `27` ticks of conservative margin above the `5`-tick floor.
- **Clock contract vs physical bound**: `SLOT = 38` in `GV-1` is a clock contract inside the `[24, 60+]` pass band, not a tight physical bound. `GV-5` (`10` cells, S at `83` inside O `[73..89]`) is an overlap control; `GV-6` (`22` cells, separated, `< 24`) brackets the settle floor.
- **Run independence**: Deleting the per-run calibrated `63`-cell delay and fixing the offset by construction (`2 * S_PAD_H == padded - unpadded == O - S_unpadded == 12`) makes the gate passes independent of the run for the first time (earlier passes were partly by fit).

## Non-gate characterisation

- `missing_pulse_detector_gate.py` is a documented missing primitive (proven by `rule_monotonicity_gate.py`: no non-destructive single-cell inhibit exists in the rule set), not a gate failure.

## Structural Single-Bit Export (`b3` only; `MULTI-OP-2` & Step 3 blocked)

- **Constraint**: The store band (`pp1_0..3` at `r=10..15`, `start_1..3` at `c=8, 26, 44, r=2..12`, `so_chain` at `r=0`, `exit1_htree` at `c=-12, 6, 24, 42` and `r=24`) seals `b0 (c=5)`, `b1 (c=23)`, and `b2 (c=41)` on all four sides.
- **Failed route**: A second lateral tap in `r=2..15` cannot reach the east band edge (`c=60+`) without crossing `start_1..3` or relocating `pp1`.
- **Consequence**: The band exports `b3` (`1/4` bits) on-grid (`READER: 10/10 levels held, 1/4 delivered (b3); b0..b2 observed host-side`), so the machine distinguishes two opcodes on `b3` (`STEP4-SEQUENCER: PASS (2 of 2)`), while `MULTI-OP-2` (`c361cfd`) and Step 3 remain blocked at this layout family.

## Capability Limits Table

| Limit | Gate / Commit | Reason |
| --- | --- | --- |
| Single-bit export (`b3` only) | `MULTI-OP-2`, Step 3 (`c361cfd`, `ec882bf`) | `pp1_0..3`, `start_1..3`, `so_chain` (`r=0`), and `exit1_htree` (`r=24`) seal `b0..b2` on all four sides. |
| Coupled advance-and-write (`v_adv_O`) | `STEP5-WRITER` (`949027a`) | `fullscale_asm.py` wires one combined `v_adv_O` train (`T020` neither writes nor advances); standalone `WE-1..WE-4`/`CW-1` are not wired in. |

## Variant B Measurements (`9c867b9`..`f1be09f`)

Variant A (`320df19`) remains frozen with its two documented limits. Variant B adds 4 independent planar bit export lines (`r=14, 22, 32, 42` to `c=70`) and separate `write` / `advance` / `return` trains (`r=50, 54, 58`):

| Gate | Result | Scope |
| --- | --- | --- |
| `B-EXPORT-4` & `B-EXPORT-INDEPENDENT` | `PASS (19 of 19)` (`9c867b9`) | `16/16` `(b0..b3)` combinations read back without aliasing; `3/3` train-separation sever controls. |
| `B-NO-CROSSOVER` & `B-TRAIN-CAUSAL` | `PASS (4 of 4)` (`90eadb6`) | `117` cells, `11` disjoint routes, `0` crossovers; identical@`t=4`, `post_diff@t=10 == {(r_tr, 85)}`. |
| `B-DETERMINISM` | `PASS (2 of 2)` (`9629738`) | Two fresh `(1,0,1,0)` runs cell-for-cell identical across `50` steps; `(0,1,0,1)` differs. |
| `B-CHILD-6329` | `PASS (2 of 2)` (`f1be09f`) | Staged `[1528, 3928, 6329]` coordinate differential gated by `write` train (`sever_train='write'` -> `0`). |

## Result: Externally Clocked Sequence vs. Self-Driven Iteration (`vn29`)

- **Externally clocked sequence**: **Yes.** The `6,499`-character reader and `SLOT = 38` clocked schedule (`arm_clock_gate.py`, `ongrid_vadv_gate.py`) execute an externally clocked sequence of arbitrary length.
- **Self-driven iteration (`vn29`)**: **No.** Although `op_done` from the arm (`c=31`) has a planar route back to `in_pos (53, ic)` (`c=35 -> r=55 -> c=ic`), `op_done` is a multi-pulse train rather than a single end-of-cycle edge, and `rule_monotonicity_gate.py` proved `vn29` has no non-destructive single-cell inhibit to build a reusable edge / missing-pulse detector. Consequently, in `vn29` the constructor cannot feed its own completion back into its own start (`b_growth_ladder_gate.py` at `74ddb00`: `1x2` = `2` cells with `ActiveGrid.set` locked out).

## Full-Scale 5-Cell/Char Run (`run_fullscale.py`, `4ad5e57`)

- `build_grid(attach_tape=True)` starts at `34,590` cells (`2,095` constructor + `32,495` tape cells at `CHAR_PITCH=95`). During the `2.4e8`-step run (`fullscale.meta.json`), `live_cells` is `34,592` (`+2` cells written by the arm head at `(49, 30..31)`, `T030,T020`, settled by `t=1067`) and `offspring` is `62` (constant from `step=2,000,000` through `156,000,000`). Because `vn29` cannot self-iterate (`rule_monotonicity_gate.py`), spawning is bounded to that single one-shot write, fixing `live_cells` at `34,592` and steady-state `active=224` by construction rather than observation.
