# Counter divisibility, the six-size run

Source: email message `1a2885739f50ca63`, 18 December 2026, `wvns-eleven-20261218.zip`,
item 2. Committed unchanged.

`scripts/item02_counter_fig23_noassert.py` is `counter_fig23_ordinary.py` (two directories up)
with its single `assert P % 5 == 0` removed and nothing else changed. `scripts/item02_counter_period_test.py`
is the driver: it builds the Figs. 23-24 counter from ordinary loops at every loop size the builder
supports, sweeps the responder delay, and reports the responses at d, the returns at c, the pulses at
b and whether every cell is back to its initial state.

    python3 scripts/item02_counter_period_test.py --pkg <repo>/tests/vn29-constructor/10-parametric-organs-channel-disc-fig23 --steps 4000 --delays 10,20,30,40,60 --cycles 2

`results/item02_cycles2_full.txt` is that run over two cycles at five delays. Multiples of five
(2x2 P=5, 5x4 P=15, 15x4 P=35) give d = 6, c = 6, b = 2 and no dirty cell at every delay;
non-multiples (3x3 P=9, 3x4 P=11, 4x4 P=13) give d and c of 4 to 6, b of 1 to 2 and 3 to 12 dirty
cells, at every delay. `results/item02_cycles1.json` is the one-cycle run at delays 20 and 40.

SHA-256: `item02_counter_period_test.py` 87a18878b30d132711e3609dd2c2ae315ccd1a4f1a37b2e56ac698f898ab482e,
`item02_counter_fig23_noassert.py` 9fac2e94cd55ca6a3e48ca524bc8e6e16bc8b794bb8d97c2d81af75f3f0797fd.
