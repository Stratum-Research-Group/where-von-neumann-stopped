# Suite 14 — Retreats of Figures 47 & 48, `gamma`/`delta` Substitution, and Full 4-Step Arm Closure

Closes Roadmap §3.1 (`15 December 2026`): cell-for-cell transcription, method-note adjudication, exhaustive `10 × 10 = 100` $(\gamma, \delta)$ quiescent-state substitution on both retreats, and end-to-end execution of Chapter 25's four-step construction algorithm from fixed origin ports.

## Reproduction (One Command, ~1.4 s)

```bash
PYTHONDONTWRITEBYTECODE=1 python3 tests/vn29-constructor/14-retreats-and-arm-closure/verify_retreats.py
```

Writes machine-readable verification output to `results/retreats_report.json` and exits `0` iff all `19 / 19` pre-declared checks pass.

## Findings & Provenance (`HIS` vs. `OURS`)

1. **Figure 47 — Horizontal Retreat with Construction of $\gamma$ and $\delta$ (Burks p. 368, p. 275):**
   - **Why earlier isolated 5-cell runs stalled after stage `(b)`:** Stage `(b)` (`11110` into `o'`) succeeded (`5 / 5`) once row 2 was staggered under `B1, C1`, but cropping `A2 = (1, 0) = T000` off the `3 × 2` slice of Fig. 44(b) removed the rear ordinary cell needed to rebuild `B2` after stage `(c)` (`3 / 5`), and `arm17.py` had omitted the two inner `U` kill bits in stage `(d)` (`U right U down U delta` = `110000110101` + `code(delta)`, matching `arm7.py` line 10).
   - **Full 6-cell horizontal arm tip (`A1=B1=C1=T100`, `A2=B2=T000`, `C2=T010`, provenance `HIS`):** Driven strictly from the left stem ports `s = (0, -1)` and `o = (1, -1)` with the four printed strings — `(b)` `11110` into `o`, `(c)` `11101110001` into `s`, `(d)` `110000110101 + code(delta)` into `o`, `(e)` `110111 + code(gamma)` into `s` (`1101111111` for $\gamma = C_{00}$, reproducing p. 275 byte-for-byte) — matches `6 / 6` cells at every intermediate frame `(b)..(e)` and constructs `(C1, C2) = (gamma, delta)` while retreating the head one column left across **`100 / 100` ordered quiescent pairs** (`40`-step quiescent check: `100 / 100`).
   - **Blank (`U`) substitution note:** Because every stage precedes $\gamma$ or $\delta$ with a kill bit `U = 1` that reduces the target cell to `U`, constructing the quiescent state `U` itself emits zero additional sensitizing pulses (`code(U) = ""`), whereas `code(T000..C00)` emits the 4- or 5-bit p. 275 growth string.

2. **Figure 48 — Vertical Retreat with Construction of $\gamma$ and $\delta$ (Burks p. 369, p. 277):**
   - **Disagreement & Method-Note Adjudication (`HIS` frames + `OURS` 600-dpi single-vs-double arrow adjudication):** In Fig. 44(c), the vertical stem's left column is *special-up* (`A2 = T110`) and its right column is *ordinary-up* (`B2 = B3 = T010`). Reading `A2` and stage `(c)`'s two arrows at 600 dpi as single (ordinary) arrows (`U ord-up U ord-left U gamma`) leaves `A1, B1` unreachable (`2 / 5`), because an ordinary cell cannot kill `A1 = B1 = T100`. Reading `A2 = T110` (as in Fig. 44c) and stage `(c)`'s two arrows as double (special) arrows (`U sup U sleft U gamma` = `11100111011 + code(gamma)`) passes **`5 / 5` on all four frames `(b)..(e)`** and **`100 / 100` ordered $(\gamma, \delta)$ pairs** via both horizontal stem `s = (1, -1)` and vertical stem `s' = (3, 0)`.
   - **Independent check against p. 277's prose length `47`:** The four stages have base length `15 + 11 + 7 + 5 = 38` bits ($\gamma = \delta = U$), giving `46` bits for two 4-bit states, **`47` bits** for one 4-bit and one 5-bit state (matching p. 277's printed `47`), and `48` bits for two 5-bit states.

3. **Figures 46 & 49 Reconciled on the Continuous Origin-Fed Arm (`RET-3`, `RET-4`):**
   - **Fig. 46 on Fig. 44(c)'s vertical stem (`OURS` stage-b kill+class completion):** Restoring the missing kill bit before `A2`'s rebuild to special-up (`1100011001101011100` into `o/o'`, then `1101111011` into `s/s'`) turns the corner from a horizontal stem and advances the vertical stem north `6 / 6` cells onto Fig. 48(a) / Fig. 44(c) solely from the stem's own `s` and `o` ports (no external side injection required).
   - **Fig. 49 starting-stimulus injection (p. 370):** The literal mixed-class 600-dpi reading fails (`0` exit pulses, tip left `T120`); matching the stimulus class (`110001` into `o`, `1` into `o`, `11011` into `s` for an ordinary secondary entry; `11100` into `o`, `1` into `s`, `11011` into `o` for a special secondary entry) delivers `1` clean starting pulse at `e` into `(x1 + 1/2, y1 + 1/2)` and restores the arm tip `100%`.
   - **Full 4-step end-to-end run (`RET-4`):** Driving only the fixed origin ports `s = (0, -1)` and `o = (1, -1)` of a 4-cell origin arm tip builds a `16`-cell `4 × 4` secondary clock loop at `(1, 1, 4, 4)` (`16 / 16` cells exact), injects its starting stimulus, and withdraws back to the 4-cell origin with **`0` debris cells** anywhere in the plane while the constructed secondary oscillates autonomously at its exact period `P = 13`.
