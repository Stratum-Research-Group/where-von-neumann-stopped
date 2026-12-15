# CU Controller & Cell-Level Tape Reader Design (`OURS`, Reconstruction)

Closes Roadmap §3.2 (`15 December 2026`): explicit design choices, rejected alternatives, and cell-level 29-state realization for `cu/controller.py` (`CU-3`).

## 1. Provenance & Boundary
- **Book specification (`HIS`):**
  - Tape format (`cu0_tape.py`, Burks pp. 280–281): 14-character alphabet, 5 cells per character (`t0 = 1` marker + 4 non-zero data bits), unary `n + 1` encoding for `x1, y1, alpha, beta`, layout `. , x1 , y1 , alpha , beta , X_ij... .`.
  - Construction algorithm (`cu1_schedule.py`, Burks pp. 275–276, 283–285): 4 steps, `beta / 2` two-row passes, `alpha - 2` horizontal advances/retreats by skipping two tallies.
  - Static-dynamic conversion (`Fig. 53`, pp. 282–283): 4 `PP(1)` stores (`PP_1..PP_4`) + conversion decoders + strobe delays.
  - State organs (`Fig. 43`): dual-latch `SO` stores.
- **Reconstructed (`OURS`, where the book is schematic or silent):**
  1. **Controller state & tape-to-op decode:** Four unary `PP(1)` tally stores (`STORE_X1`, `STORE_Y1`, `STORE_ALPHA`, `STORE_BETA`) loaded during `PHASE_READ` (`FIRST_SEEN` `SO` latch strips the `+1` unary bias), followed by non-destructive frontier-cursor iteration across `PHASE_EXEC` steps `1..4`. *Alternative rejected:* binary arithmetic subtractors (not in Burks's unary design).
  2. **Four `PP(1)` stores & derived delays (`Fig. 53`):** Four `49`-cell `PP(1)` blocks (`pp1.py`) at column pitch `18` (`xk = 18*k`), strobe bus on row `-2` (`19` steps/stage via `C00` taps), collector bus on row `7` (`18` steps/stage), giving exact `1`-bit/step serial output `t1 t2 t3 t4` at `t0 + 68..71` (`16 / 16` 4-bit patterns verified). *Alternative rejected:* 16 separate `SO` organs (Burks p. 282 notes `Fig. 53` requires less apparatus).
  3. **Arm completion handshake:** Synchronous busy/done handshake polling `arm_busy` after each emitted opcode rather than assuming fixed step counts; a stalled arm raises `RuntimeError` instead of hanging. *Alternative rejected:* open-loop fixed-delay blind emission.
  4. **The `alpha < 2` case:** `cu1_schedule.py` emits `alpha - 2` operations (`[]` when `alpha < 2` in Python, negative in the prose). The cell-level frontier cursor starting at `STORE_ALPHA[2]` naturally sees `STORE_ALPHA[2] == OFF` and emits `0` `H_ADV` / `0` `H_RET_GD` operations, matching `cu1_schedule.compile_tape` (`0 / 256` mismatches across `(0..3)^4`), while `Controller.run_strict()` explicitly refuses `alpha < 2` when strict validation is requested. *Alternative rejected:* clamping `alpha` silently to `2` (would alter `alpha` in the `beta / 2` loop count).
  5. **Clocking & cell-level tape reader (`Figs. 31–37`):** Self-marking `C00` + `T000` scanner on row `0` interrogates `5`-cell physical tape `L` on row `-8` (`T010` for `1`, `U` for `0`) non-destructively via `C00` taps (`0` sensitization of `U`), returning `1 t1 t2 t3 t4 1` on row `-9` in `O(k)` linear round-trip time (`20 / 20` characters verified in `0.10 s` on `ActiveGrid`).
