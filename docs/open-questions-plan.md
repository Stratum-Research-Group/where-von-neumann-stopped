# Open Questions Plan (Chapter 35)

Split by what each of the five Chapter 35 open questions needs (`cbc473a`):

## A. Compute Batteries (for Nick's machine)
1. **Slow re-entry tail exponent at large `k`**:
   - Runnable program: `tests/langton-ant/k6-100m-sampler/onset_k6_sample.py` (or full `k >= 16384` sweep writing JSON under `tests/langton-ant/open-problems/results/`).
   - Pass condition: power-law tail exponent $\alpha$ measured with 95% CI excluding flat/exponential; inconclusive if $< 100$ slow-tail samples.
2. **Six-colour rule space ($24^6 = 191,102,976$ rules)**:
   - Runnable program: sharded C/Python census in the shape of `tests/langton-ant/open-problems/code/` writing `results/six_colour_census.json`.
   - Pass condition: all `191,102,976` rules visited (`0` unvisited) with exact highway/bounded/open counts; inconclusive if any shard is incomplete.

## B. The `1.88` Cells per Required Period (Argument)
- **What is measured**: Chapter 34 measures `1.88` cells/period across loop sizes.
- **Derivation / assumption**: A 1-cell-wide conductor advances `1` cell/tick, so a `P`-tick period requires a `P`-cell loop (`1.0` cells/period) plus `0.88` cells/period for the detector/monostable overhead; the `0.88` factor is an empirical layout overhead from the 2D turn/return geometry, not a lower bound derived from the transition rule alone.

## C. Vertical Advance Printed Sequence (Burks Fig. 46)
- **Needs**: Burks page images for Fig. 46 (`p. 275–277`).
- **What to look for**: Whether the feed outside the cropped port in Fig. 46 has a printed pulse string, and whether `A2` is ordinary or special-up in the original plate.

## D. Highway Conjecture (Permanence from an Arbitrary Start)
- **What this tree's runs say**: `checker/chk.py gate` (`ch9.chaining-rule`) and `tests/langton-ant/open-problems/code/verify_all_open_items.py` verify the `(x+y) - heading` parity invariant and finite-board/random-cloud onset statistics.
- **What they do not say**: They do not prove permanence from an arbitrary finite initial configuration (the general highway conjecture remains open in the literature).
