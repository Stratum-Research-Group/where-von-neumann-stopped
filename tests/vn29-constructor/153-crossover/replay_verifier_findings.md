# REPLAY-VERIFIER: gates re-run on the rule, independently of the gate code

`replay_verifier.py` takes a gate's **cell arrangement**, its **pulse schedule** and
its **output reads** as data, and replays them on a second implementation of the
29-state rule. It does not import the gate's stepper, driver or reader.

## What is recorded, and how

A recording proxy is placed in front of whatever grid object the gate builds
(`vn29.Grid`, `cu4.ActiveGrid`). It logs, in order:

- every `set(pos, state)` the gate's driver makes,
- every `step()`,
- every `get(pos)` with the value the gate saw,
- a snapshot of the arrangement at the first write.

The gate is then imported and called as it stands. Nothing in the gate changes.

## What is independent

| piece | gate | replay |
|---|---|---|
| state | integer 0..28 | tuple `('T',u,a,e)`, `('C',e,ep)`, `('S',i)` |
| transition | `vn29.transition`, case by case with early returns | one function of the five states |
| sensitized tree | walk down `_SENS_TREE` | string table, one lookup |
| grid | `Grid` / active-front `ActiveGrid` | full-dict step over occupied cells and their neighbours |
| encoding | `T()`, `C()`, `S()` constructors | decoded arithmetically from the documented layout |

Rule equivalence, `--check-rule`: **303,364 configurations**, 0 disagreements
(all 29 states x 4 neighbour slots x 29 neighbour values, plus 300,000 random
five-state configurations). That is a sample of the 29^5 = 20,511,149 space, not
an exhaustive sweep; the sampled part covers every single-neighbour case, which is
where the rule's structure lives.

## Measured

| gate | runs | cells (peak) | writes | reads checked | mismatched |
|---|---|---|---|---|---|
| VALIDITY-DECODE-4BIT, all 16 words | 16 | 82 | 4,352 | 8,640 | 0 |
| decoder R(101), R(101001), every input | 72 | 153 | 6,072 | 6,072 | 0 |
| MULTI-OPCODE-TAPE on-grid, T030 | 1 | 2,744 | 0 | 12,006 | 0 |
| FOLD-1 F-2, row transfer driven at the row end | 1 | 1,619 | 2 | 600 | 0 |

`REPLAY-VERIFIER: PASS (0 mismatched reads)`.

Every value these gates read during their runs is reproduced from the arrangement
and the schedule alone. Their steppers, drivers and readers are therefore not
load-bearing for the results they report.

## The check can fail

The first version grouped writes and reads by step number and applied all of a
step's writes before checking its reads. It reported 32 mismatches in the organ,
all at one step, in cells (20,20) and (28,4): the organ primes both samplers with
`S_eps` at step 1, but the gate had already taken those reads earlier in the same
step. The replay now walks a single ordered event log, so a priming write cannot
be moved ahead of a read the gate took before it. That was a defect in the
verifier, not in the organ, and it is why the log is ordered rather than grouped.

## Limits

1. The arrangement comes from the gate's own builder. A wrong arrangement still
   replays: this checks that the result follows from the arrangement, not that the
   arrangement is the one the paper describes.
2. Both rules read the same given Figure 10 table (`_SENS_TREE`, lines 76-85). If
   that table is wrong, both are wrong together.
3. Coverage today: the three gates above. Not every gate in the tree has an
   adapter yet.
4. Reads are checked, not unread cells: a cell a gate never looks at is not
   verified.
5. The generic adapter (`--module PATH --call FUNC`) wraps whatever
   `Grid`/`ActiveGrid` the module reaches for. A gate that carries its own
   simulator is not covered by it. `tape_stage2.py` replays at 3 cells, 70
   reads, 0 mismatched, but that is a helper grid, not the 14-symbol tape, so
   TS2-0 is not verified here.
6. `17-fold1/fold1.py` builds large grids and walks long paths; its `main()`
   did not finish a replay inside a 120 s budget. Only F-2, the row transfer on
   its own, is covered (`--gate fold1`).
7. The reader delivery sweep (`reader_delivery()`, 10 characters x 2 variants x
   400 steps) is 29 million cell updates on the dense replay rule, which is
   minutes, not seconds. Only the T030 readout path is covered, through the frame
   replay.

## Run

```
WVNS_REPO=<checkout> python3 tests/vn29-constructor/153-crossover/replay_verifier.py --check-rule
WVNS_REPO=<checkout> python3 tests/vn29-constructor/153-crossover/replay_verifier.py --gate organ
```
