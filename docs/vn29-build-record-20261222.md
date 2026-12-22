# vn29 build record, 22 December 2026

Every gate below was re-run from a clean checkout of `4ad5e57` with `WVNS_REPO`
unset, on a machine that is not the one the session ran on. Where a number is
machine-dependent it says so.

## What is green

**The ring closes.** `two_char_ring_gate` passes 3 of 3: character 1 settles to
T000 at step 67, character 2's scan starts at 69 and settles to T010, on 319
cells. Both controls hold: cut the lap wire and character 2's scan goes to
nothing; leave the delay wire in place but disconnect the lap and character 2
still does not start. A second character now comes from a closed lap rather than
from a delay wire, which supersedes the 16 December record's "the ring is not
closed, so a second character comes from a delay wire rather than from a lap".

**The advance.** `two_char_advance` passes 3 of 3, including the tail stop in the
two-character grid at all four tail-stop states (T000 to T100, T020 to T110, T100
to T120, T120 to T130). `ring_lap_count` passes 2 of 2: ADVANCE fires at [9, 29]
over two laps, and at [9, 29, 49] with the lap-stop wire cut.

**The 630-cell budget.** `step3_stagger_gate` reproduces exactly: 630 cells, 30
aimed cross-wire edges with none unintended, 123 parallel adjacencies, A runs
47/47/47, B runs 44/30/20, taps 174/160/150, kills 175/161/151, margin 23 steps
(198 out less the last kill at 175). `step3_slot_from_band_gate` reproduces
exactly: band 117, routes 160, bridge 7, slot 16, total 300, and only (1,0,1)
fires, at t = 118.

**Assembly.** `fullscale_asm --self-test` passes 3 of 3, with F3 matching the grid
exactly at 2,097 cells.

**The ring gate is the design of record.** `two_char_ring_gate.py` is the one
that works, so it is the one that gets used. The older `two_char_advance.py`
still advances a second character with a delay wire (TCA-0 runs on it, TCA-1
cuts it); it is superseded and is left in place as a gate, not as the design.

**Both scripts run bare.** No `/home/akarta` path remains in `two_char_advance.py`
or `ring_lap_count.py`; both resolve the repo through `_find_repo()` and run with
`WVNS_REPO` unset.

## What is not green

**Nothing produced by this session's inline work is committed.** Two diagnostics
carry numbers that appear in commit messages or in claims, and neither has a
saved script:

- a `cProfile` of `rbr.build_routed` (50 characters, 200 steps): 0.319 s total,
  456,000 `dict.get` at 0.104 s, 76,000 `fast_trans` at 0.034 s, 76,000 `set.add`
  plus 60,800 `set.discard` at 0.024 s. Ran as `python3 -c`, never committed.
- a 100,000-step RSS stability check on `run_fullscale.py` at `4ad5e57`: RSS
  1,402.9 MB flat from step 25k to 100k, active 224, rate 692.64 us/step. Also
  `python3 -c`, never committed.

**The excited-cell dumps do not reproduce.** The dumps on `step3_stagger_gate.py`
at t = 117..120, t = 150 and 200, t = 0..150 and t = 200..300, and the
direct-path obstacle check, were run against intermediate uncommitted states.
They describe a tree that no longer exists.

**The 175-tile run was killed, not finished.** `scale_175_tiles.py` (task-10925)
was stopped by a server restart before it completed and captured no output.

**The session began on a dirty tree.** Modified or untracked at start and carried
across rebases by autostash: `cu0.json`, `cu2.json`, `cu3.json`, `cu4.json`,
`xor_edge.py`, `scale_175_tiles.py`, `fullscale.ckpt`, `fullscale.meta.json`,
`pilot_12k_60k*`, `readout_*_test.py`. Whatever those held is not in any commit.

## Numbers, and what each one is worth

Deterministic and reproduced here: 630, 300, 319 and 2,097 cells; 30 aimed edges;
123 parallel adjacencies; A 47/47/47 and B 44/30/20; taps 174/160/150; kills
175/161/151; margin 23; fires at t = 118; the four tail-stop transitions; the
ADVANCE fire lists [9, 29] and [9, 29, 49].

Machine-dependent, from the machine that ran the session, and not comparable
across boxes: rate, peak RSS and the projected wall clock. `run_fullscale.py
--smoke` at `4ad5e57` gives cells 34,590, tape_occupancy_per_char 285.0,
tape_pitch 95, peak_active 234 on both machines. The session recorded 731.65
us/step, 1,402.9 MB and a 48.78 h projection; the same command here gives 290.59
us/step, 20.6 MB and 19.37 h.

The 68x gap in peak RSS is too large to be hardware alone. Both runs are
`--smoke` at the same commit and `peak_rss_mb()` reads
`resource.getrusage(RUSAGE_SELF).ru_maxrss`, so either the two runs loaded
different state or one figure was taken from a different point in the run. Until
that is settled, the 48.78 h projection is a number from one machine, not a
property of the harness.

The 285-cell and 5-cell per-character builds are worse than the 5-cell tape on
every axis measured: 1,854,812 cells at 217,943.65 us/step against 34,590 at
731.65 us/step. The routed build is not a candidate.

## Open, in order

1. Explain the peak-RSS gap, or drop the projection from anything load-bearing.
2. Commit or discard the ten dirty-tree files; they are the only record of the
   excited-cell dumps.
3. The delay wire is still in the circuit. `two_char_ring_gate` proves it cannot
   start character 2 on its own, but it has not been removed.
4. Re-run the 175-tile growing arm; the killed run has no output.
5. The full-scale run is going. At 2.4e8 steps the only number that matters is
   whether it finishes on the checkpoint interval it claims.
