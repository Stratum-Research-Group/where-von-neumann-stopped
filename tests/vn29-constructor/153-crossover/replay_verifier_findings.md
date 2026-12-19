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
| READER delivery, routed + standalone, 10 characters | 20 | 995 | 0 | 80 | 0 |
| TAPE-READER-MC (149) | 16 | 1,602 | 0 | 5,800 | 0 |
| DECODER-ROM-10 (130) | 121 | 332 | 6,447 | 1,738 | 0 |
| SHARED-LANE-MERGE (143) | 22 | 186 | 3,852 | 11,655 | 0 |

269 runs, 46,591 reads checked, 0 mismatched.

`REPLAY-VERIFIER: PASS (0 mismatched reads)`.

Every value these gates read during their runs is reproduced from the arrangement
and the schedule alone. Their steppers, drivers and readers are therefore not
load-bearing for the results they report.

## The sparse engine

The dense step recomputes every occupied cell and its neighbours. The reader
delivery sweep is 20 runs of 400 steps on ~1,000 cells, and the tape is bigger
still, so a full-dict step is minutes per sweep.

`SparseWorld` is the same rule over a candidate set derived from this file's own
rule: a cell can change only if it, or one of its four neighbours, holds an
excited transmission state (T with e=1) or an excited confluent (C with e=1 or
e'=1, the second delay of the double delay). Everything else keeps its state and
is not recomputed. No quiescent-state list is imported from a gate.

`--cross N` replays the first N recordings of a gate on the other engine and
compares every read value, so the sparse step is checked against the dense one
rather than assumed equal to it. Cross-checks run: 38 recordings on the first
four gates, 4 on the reader sweep, 14 in the full-suite run. 0 disagreements.

What the sparse engine cannot represent: a cell that changes with no hot cell
within one step of it. The rule as written here has no such transition, so the
candidate set is exact for it, but if the rule ever gained one the sparse step
would miss it silently. The cross-check is the guard, and it only covers the
recordings it is asked to cover.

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
7. Eight gates are adapted. The tree holds 167 gate files; the rest have no
   adapter and are not replayed here.

## Run

```
WVNS_REPO=<checkout> python3 tests/vn29-constructor/153-crossover/replay_verifier.py --check-rule
WVNS_REPO=<checkout> python3 tests/vn29-constructor/153-crossover/replay_verifier.py --gate organ
```
