# Seven Open-Problems Suite (`wvns-open` / `wvns-open2` + Exhaustive Closure Extensions)

Reproduces and closes/bounds the seven open items from `paper/where-von-neumann-stopped.md`
(originally delivered as `wvns-open-20261215-1956.zip` and `wvns-open2-20261215-2000.zip`,
then verified and extended across all seven items).

## Summary of Verified Outcomes

| # | Chapter & Item | Final Status | Key Verified Numbers |
|---|---|---|---|
| 1 | Ch. 4 — `k = 5` rule space (`3,200,000` rules) | **[measured]** (both protocols exhaustive) | **$3 \times 3$ torus (`k5census_exact.c`, `censored = 0`):** all `3,200,000` rules terminated below `70,312,500`; max first-repeat `7,803,260` (period `7,803,260`, transient `0`) at rule `227,519`; max transient `538` (period `403,472`) at rule `1,014,819`; `18,288` rules (`0.5715%`) exceed `500,000`. **Unbounded plane (`k5census_openplane.c`, 12,000 steps):** all `3,200,000` rules run (`0.250000` non-interacting, `0.780268` settled, `0.078832` highway [`252,264` rules], median `76` cells, median radius `11`, `0.672320` fixed colour). |
| 2 | Ch. 8 — `Duplicate` gate & `Copy` `148` reconciliation | **[measured]** (all 4 pairs reconciled) | `gatekit/gate.py` clipped at `y < 0` (`23` steps on Copy `10`, `17` on Duplicate `10`). On the unbounded plane (`antlib.py`), input `10` steps once onto `(9,-1)` (`min_y = -1`), loops back into the body, and computes cleanly: **Copy** gives `108, 108, 148, 144` (exact match to Ch. 8); **Duplicate** (`24 x 15` closed at row 13, `69` cells at entry `(2,6)` E / `70` cells with arrow-masked `(0,6)` restored at `(0,6)` E) duplicates left cell onto both outputs `(13,14),(14,14)` and `(19,14),(20,14)` in `92, 92, 120, 116` (`96, 96, 124, 120` from `(0,6)` E). Three white strips are 2-cell register ports; row 13 is the dashed break row. |
| 3 | Ch. 9 — Right-to-left `NOT` gate | **[measured]** (redrawn 29-col body + connected NAND) | Mirrored+colour-inverted `NOT` has `18` standalone computing entries (`9` with odd `(xe - x1) + (ye - r)`, e.g. `(16,6)` N in `45`/`73` steps for inputs `0`/`1` when output starts in inverted resting `11`), **but `0 / 18` are reachable from `AND`'s exit `(28,5)` E** because all `9` odd-offset entries have N/S (even) heading while all `9` E/W (odd) entries have even `(xe + ye)`, violating `(X + Y) mod 2 == heading mod 2` under the `+(2,21)` shift. A redrawn **29-column right-to-left `NOT`** (`results/r2l_not_wide29_body.txt`, `36` cells, entry `(28,6)` W, offset `25` odd, global `(28,27)` W legal at `AND`'s exit column `28`) computes `NOT` in `385, 385, 73, 173` steps and chains directly under `AND` via a pure vertical `44`-step (`23`-cell) descent with `0` columns of horizontal wrap (`553, 553, 561, 441` total NAND steps across `00, 01, 10, 11`). |
| 4 | Ch. 11 — Sideways tape gate | **[bound]** (`5,000,000` walks + drawn mechanism) | Drawn `Copy` writes `0 / 12` horizontal two-cell positions on row `0` and never revisits row `0` after step `26`. Exhaustive DFS walk enumeration (`search_sideways_copy.c`, `5,000,000` walks in `24 x 48`, entry `(0,5)` E, input `(8,0),(9,0)`, chaining offset `-3` odd): `0` walks exit the right boundary East in box mode, `0` copy the left bit across all 4 pairs, and `0` open-plane walks produce a non-overlapping tileable sideways gate (`max_body_x < x_out - 8`). |
| 5 | Ch. 16 — Spare-layer 3D staircase | **[measured]** (all 4 rows closed: `126, 126, 134, 226`) | Yaw sign fixed by `AND` truth table: drawn cells (`1`) turn right, empty plane (`0`) turns left (`124, 124, 132, 224` vs `54, 54, 54, 54` reversed). Two-cell layer-1 staircase `(29,3,1)=1, (29,4,1)=0` carries the ant from ramp top `(29,3,1)` E (`up = +z`) to `(30,4,1)` E. With dashed break row `20` closed on the translated `AND` (omitted in `wvns-open2`, which gave `390 + 2 = 392` on `11`), **all four rows compute `AND` in `126, 126, 134, 226` steps** (`124, 124, 132, 224 + 2`) with `0` reads of ramp cell `(28,3,1)`. |
| 6 | Ch. 21 — Boarding residual across `k` | **[measured]** (`6,600` corridor runs) | At weakest detection (`2` consecutive period pairs = `3` periods), `x50 - 10.0` falls monotonically across all `7` sizes: `5.07` (`k=8`), `3.79` (`k=16`), `2.77` (`k=32`), `1.73` (`k=64`), `1.20` (`k=128`), `0.70` (`k=256`), `0.57` (`k=512`), fitting `17.27 * k^-0.555` (and identifying Ch. 21's `"2.8 cells at k = 8"` as the `k = 32` rung `2.77`). |
| 7 | Ch. 32 — Fast-mode mixing weight | **[measured]** (`330` lag runs + `1,050`-run pool) | `P(lag <= 50,000)` is `0.283 [0.210, 0.370]` at `k=4,096` (`n=120`), `0.269 [0.206, 0.342]` at `k=8,192` (`n=160`), `0.280 [0.175, 0.417]` at `k=16,384` (`n=50`), pooling to **`0.276` (`95%` Wilson CI `[0.230, 0.326]`, `n=330`)** — and **`0.267` (`[0.241, 0.294]`, `n=1,050`)** across all `9` sizes `k = 256..16,384`. |

## Reproducing Everything

```bash
# Items 2, 3, 4 (drawn Copy), 5, 6, 7 — end-to-end verification with assertions:
python3 tests/langton-ant/open-problems/code/verify_all_open_items.py

# Item 3 standalone harness check on the redrawn 29-column right-to-left NOT gate:
python3 tests/langton-ant/open-problems/code/gate_harness.py \
  --body tests/langton-ant/open-problems/results/r2l_not_wide29_body.txt \
  --entry 28,6 --heading W --in 9,0,10,0 --out 9,12,10,12

# Item 4 — 5,000,000-walk sideways Copy enumeration (~15 s):
gcc -O3 -o /tmp/search_sideways_copy tests/langton-ant/open-problems/code/search_sideways_copy.c
/tmp/search_sideways_copy 60 5000000

# Item 1 — exhaustive 3,200,000-rule k = 5 censuses:
# (a) Unbounded 2D lattice, 12,000 steps/rule (~57 s on 12 threads):
gcc -O3 -fopenmp -o /tmp/k5census_openplane tests/langton-ant/open-problems/code/k5census_openplane.c
/tmp/k5census_openplane 12

# (b) 3x3 torus, uncapped exact cycle finder with 70,312,500-state table, censored = 0 (~7 min on 6 threads):
gcc -O3 -fopenmp -o /tmp/k5census_exact tests/langton-ant/open-problems/code/k5census_exact.c
/tmp/k5census_exact --cap 0 --threads 6
```
