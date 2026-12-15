# Verification & Reproduction Suites (`tests/`)

Every measurement, algebraic theorem check, C campaign, and cell-level 29-state organ instantiation in *Where Von Neumann Stopped: A Visit Flips the Cell* is organized here under two directories, each pairing the unmodified source scripts (`src/` or package root) with our verified reproduction outputs (`repro/` or `results/`).

---

## 1. Langton's Ant Campaigns (`tests/langton-ant/`)

| Directory | Paper Chapters | Description & Key Verified Numbers |
|---|---|---|
| [`clearance-campaign/`](./langton-ant/clearance-campaign/) | Ch. 21, 32 | `5,340` corridor runs + `1,260` open-plane controls (`antsim.c`); power-law clearance limit `17.73` cells (`95%` CI `[16.72, 18.30]`, RMS `0.52`), slope `1.879` cells/period, weakest 2-pair threshold `9.61` |
| [`lag-and-certificate/`](./langton-ant/lag-and-certificate/) | Ch. 20, 32 | `1,911`-job lag & 20-period read-pattern certificate campaign (`antx.c`); `819 / 820` size-study certificate passes, `0 / 500` forced no-highway false positives, `0 / 270` detector false positives |
| [`extra-battery-and-cloud/`](./langton-ant/extra-battery-and-cloud/) | Ch. 29, 30, 31 | `1,850`-run pre-registered `T1–T10` battery (`ant.c`, `3.74B` completed steps) + `5` billion-step infinite-cloud runs (`antwave.c`: `4B` steps at `p=0.50` + `4 x 1B` steps, `-1` onset on all five) |
| [`k6-100m-sampler/`](./langton-ant/k6-100m-sampler/) | Ch. 27, 28, 33 | Fast C sampler (`onset_s.c` + `k6_runner.py`) & P2-guarded Python reference (`onset_k6_sample.py`) for all `500 / 500` chunks (`100,000,000` draws) on the $6 \times 6$ two-colour box. Raw chunks unpack byte-for-byte from [`../../data/k6_100M_compressed/`](../../data/k6_100M_compressed/) |
| [`onset-run-figures/`](./langton-ant/onset-run-figures/) | Ch. 4, 27, 28, 33 | Third-issue `export_run_pngs.py` (`eb6d06d9...`): renders `29` exhaustive census histograms, the `100,000,000`-draw $k=6$ sample (`273,547` largest draw), and all `19` board-size sweep rungs (`1x1` to `10000x1000000`) with `INDEX.txt` |

---

## 2. Von Neumann 29-State Cellular Automaton (`tests/vn29-constructor/`)

| Directory | Paper Chapters / Figures | Description & Key Verified Numbers |
|---|---|---|
| [`01-stage2-figure-fidelity/`](./vn29-constructor/01-stage2-figure-fidelity/) | Ch. 1–3, 22–25 | Core 29-state simulator (`vn29.py`), direct-process Fig. 12 (`8 / 8` frames), arm heads Fig. 44(b,c), horizontal advance Fig. 45, vertical advance Fig. 46 (`arm*.py`), retreat Fig. 47, crossing organ (`crossing.py`) |
| [`02-standalone-crossing-arm-timedoubling/`](./vn29-constructor/02-standalone-crossing-arm-timedoubling/) | Ch. 23, 24, 26 | Standalone zero-dependency checks: `crossing42a.py`, `vadvance46.py`, and memoising block stepper `timedoubling.py` (`16.4x` speedup at `4,000` steps, exact grid match) |
| [`03-pulser-and-class-converter/`](./vn29-constructor/03-pulser-and-class-converter/) | Ch. 2, 23 | Closed-loop periodic pulser (`P = 2(w+h) - 3`, verified at `13x7 -> 37` and `9x9 -> 33`) and one-way `ordinary -> special` class converter (`+1` step latency via `C00 -> T100`) |
| [`04-pulser-converter-splice-recovery/`](./vn29-constructor/04-pulser-converter-splice-recovery/) | Ch. 2, 23 | Blind pulser checks (`17x5 -> 41`, `12x9 -> 39`), Figure 10 tree `1`-pulse -> `T000` test, two `PP(1)` blocks in series (`t+20`, wire `t+24`, `t+44`), and clean stop/restart recovery |
| [`05-pp1-latch-vs-oscillator/`](./vn29-constructor/05-pp1-latch-vs-oscillator/) | Ch. 23 | `latch.py`: proves `PP(1)`'s start-stop body settles to a constant `1` latch (`45` cells constant `0`, `5` cells constant `1`, `0` oscillating after `t=60`) |
| [`06-clock-tapped-retiming/`](./vn29-constructor/06-clock-tapped-retiming/) | Ch. 23 | `clock_counter.py`: proves gate output `d` inherits the external clock loop period (`35` on `15x4`, `21` on `8x4`) rather than generating an internal period |
| [`07-clock-sizing-and-boundary/`](./vn29-constructor/07-clock-sizing-and-boundary/) | Ch. 23 | `clocksize.py`: single-gate turn-off margin equation (`26x4` at gate col `15` -> `P=57`, need `47`, margin `+10`; step-exact `3` vs `4` pulse boundary at `t=186` vs `187`) |
| [`08-n-stage-counter-sizing-law/`](./vn29-constructor/08-n-stage-counter-sizing-law/) | Ch. 23 (Fig. 15) | `chain4_measure.py`: multi-stage thermometer counter + row `-2` clear bus (`73x4`, `P=151` reads `0,1,2,3,0,1,2,3,0` with all `G3 = C00`), establishing the exact $N$-stage period law $P_{\text{read}}(N) = L_{\text{fwd}}(N) + L_{\text{ret}}(N) + 20$ (`54` at $N=1$, `44N+9` for $N \ge 2$) |
| [`09-decoder-and-recognizer/`](./vn29-constructor/09-decoder-and-recognizer/) | Ch. 23 (Figs. 15–16, 21–22, 26) | `decoder.py` (`f305c5a6...`): Pulser `P(bits)` exhaustive over `{0,1}^5`, monotone Decoder `D(code)` exact over fixed-weight antichains ($n=2..5$), 1-port Recognizer `R(code)` Fig. 26 (`|R| - |D| = 64 + 8n + z`) exact over all $\{0,1\}^n$ + sliding streams, and 2-port `R_framed(code)` |
| [`10-parametric-organs-channel-disc-fig23/`](./vn29-constructor/10-parametric-organs-channel-disc-fig23/) | Ch. 23, 34 (Figs. 23–25, 27–30) | Closes all remaining parametric organs: `coded_channel.py` (Figs. 27–30 multi-drop bus, `0` special cells, crossed 2D outputs, Fig. 30 silence gap $g \ge n-1$), `discriminator.py` (Fig. 25 `1` vs `10101`, `99` cells), and `counter_fig23_ordinary.py` (Figs. 23–24 $m$-return counter from pure ordinary loops + `1` stop converter/loop at $m=3$ and $m=14$) |
| [`11-arm46-and-crossing42a-probes/`](./vn29-constructor/11-arm46-and-crossing42a-probes/) | Ch. 23, 24 (Figs. 42a, 46) | `probe01_arm46_schedule.py` (reaches `5/5` on Fig. 46 frame `(b)` in `1,142 / 7,770` two-port schedules and `5/5` on frame `(c)` via `1101111011` as special into `(-1,0)` or `(0,-1)`, while confirming `46,620` cropped-port runs top out at `3/5`) and `probe02_crossing_phase.py` (background-cancelled difference field on Fig. 42a) |
| [`12-e0-theorem-periods-copy-pairbank/`](./vn29-constructor/12-e0-theorem-periods-copy-pairbank/) | Ch. 2, 14, 15, 23 | `e0_check.py` (exhaustive $E_0$-closure proof over all `22^5 = 5,153,632` $E_0$-free 5-tuples: `0` outputs in $E_0$), `counter_periods.py` (counter readout independent of $P \bmod 5$ across $P=141..157$), `copy_two_registers.py` + `5,000,000`-walk C search (`0` single-walk two-register Copy bodies in $24 \times 48$), and equal-length 2-register pair-bank verification (`4/4` rows on `3` disjoint banks) |
