# Figure sources

Two scripts, each self-contained: it runs the operation from the 29-state rule in
`tests/vn29-constructor/01-stage2-figure-fidelity/vn29.py`, prints the prefix-truncation
ablation that backs every connector in the figure, and writes the PNG into `paper/figs/`.

| script | figure | operation |
| --- | --- | --- |
| `arm_advance_trace.py` | `paper/figs/vn-arm-advance-event-trace.png` | the arm's horizontal advance, 11101101110000 into s (Burks p. 274; chapter 24) |
| `retreat_trace.py` | `paper/figs/vn-retreat-event-trace.png` | the arm's horizontal retreat with gamma and delta, four printed stages (Burks p. 275; chapter 24) |

Run either from the repo root:

```bash
python3 scripts/figures/arm_advance_trace.py
python3 scripts/figures/retreat_trace.py
```

Both print the numbers the figures rest on, so a mismatch shows up in the console as well
as in the image.

## What the ablation means

For each effect the script runs the stage again with only its first *k* bits and finds the
smallest *k* at which the cell holds the state the printed frame shows. That *k* is the bit
the connector starts from. It is a prefix test, not a single-bit flip: it establishes that
the effect does not happen without that bit, given the bits before it.

Two readings the figures depend on:

- **The advance** runs on arm3.py's `FRAME_A`, the Fig. 45(a) transcription. Three of its
  four effects are gated by their bit; B2 to U is timed by its bit rather than gated, since
  without it the cell still clears one step later.
- **The retreat** runs on Fig. 47(a) at the 1200-dpi reading: three cells in row 1, two in
  row 2, the row-two block offset one column right, so its cells sit under B1 and C1. The
  row offset is what the figure carries and what the earlier aligned reading lost.
