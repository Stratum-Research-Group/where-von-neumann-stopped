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

### The first sparse step was wrong, and the cross-check caught it

The candidate set above is incomplete, and the first version of this file said
the opposite: it claimed the rule has no transition that changes a cell with no
hot neighbour. That is false. The S states advance on their own clock. The
zero-bit chain from `S_eps` is

```
('S',0) -> ('S',1) -> ('S',3) -> ('S',7) -> T000
```

and the other four S states advance on the same clock into their own terminals:
`('S',2) -> ('S',5)`, `('S',4) -> T030`, `('S',5) -> T110`, `('S',6) -> T130`.
All eight move with every one of the four neighbours unexcited. Nothing has to
be hot for an S cell to change. The sparse step therefore froze every S cell, and
its early return (`if not hot: return`) stopped the whole step whenever the only
live cells were S.

Found by running the full suite with `--cross 56` rather than the narrower
cross-checks recorded above: 188 recordings replayed on both engines, 17
disagreements, first at the organ's `S_eps` priming and at frame T030 read
10277 (`S_eps` vs `U`). The dense engine was right in every case; the
mismatched-read count against the gates stayed 0 because the gates were replayed
on the dense engine.

Fixed by making `S` states unconditionally hot, so they are always in the
candidate set. Re-run at the same coverage: 188 recordings, 0 disagreements,
269 runs, 46,591 reads, 0 mismatched.

The lesson is the one the cross-check exists for: 38 + 4 + 14 recordings was
not enough coverage to reach the case, and a claim that a transition does not
exist is not evidence that it does not exist. Enumerating the rule settles it.

### The enumeration, corrected

An earlier draft of this section said the four S states change unexcited and
nothing else does. Both halves were wrong. Enumerating all 29 states against
four unexcited neighbours gives 19 that move:

| group | states | what they do |
|---|---|---|
| excited transmissions | 8, T with e=1 | decay to their own quiescent state |
| confluents | 3, C(0,1), C(1,0), C(1,1) | advance one step of the double delay |
| sensitized | 8, every S state | advance on their own clock, as above |

The ten that do not move are the eight quiescent transmissions (T with e=0), C(0,0)
and U. Every one of the 19 movers is hot, which is what makes the candidate set
complete rather than merely wider.

The other half of the argument is a pair enumeration: over all 29 x 29 pairs and
all four neighbour slots, a non-hot cell is never changed by a non-hot neighbour
(841 pairs, 0 changes). With S unconditional, a cell outside the candidate set
therefore cannot change.

Re-verified after the fix, every recording of every adapted gate on both engines:
269 recordings, 0 disagreements, 269 runs, 46,591 reads, 0 mismatched.

What the sparse engine still cannot represent: a cell that changes with no hot
cell within one step of it. `S` is now covered explicitly; any future state that
gains such a transition would be missed silently, and only `--cross` would catch
it. That is why `--cross` belongs in the full-suite run and not in a spot check.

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
7. 118 gate files replay clean: 111 through the `GATE_FILES` registry and
   `--all`, 7 through named adapters. 111 files produced no recording at all,
   and 44 did not finish inside a per-gate budget. See the sweep below.


## The sweep: which gates replay

Every `.py` under `tests/vn29-constructor` (269 files) was run through the generic
adapter with a per-gate time budget. Results:

| outcome | files |
|---|---|
| replay clean, 0 mismatched reads | 118 |
| no recording at all (arrangement built outside `Grid`/`ActiveGrid`, or `main()` needs arguments) | 111 |
| did not finish inside the budget | 44 |
| mismatched reads | 0 |

`--all` replays the 111 registry entries in one run: 1,762 runs, 190,866 reads,
0 mismatched, 43 s on the sparse engine.

### Seven false mismatches, from a recorder defect

The first sweep reported seven gates with mismatched reads (arm7, arm8, arm13,
arm16, arm17, arm18, crossing42a). All seven were the recorder, not the gates.
The recording proxy snapshotted the arrangement at the first write or step, so a
gate that builds a grid and only ever reads it (the `show(Grid(FRAME_A))` style)
was replayed from an empty grid and every read came back `U`. The proxy now
snapshots at the first event of any kind. All seven then replay at 0 mismatched.

That is the second defect this file has found in itself, and both were found by
widening coverage rather than by reading the code.

### The 44 that did not finish

These are gates whose `main()` builds large grids or runs long walks. They are
named in the sweep output rather than forced: a gate that cannot be replayed
inside a budget is reported as uncovered, not approximated.


### Side effect: replaying a gate re-runs its main

`--module` and `--all` call the gate's own `main()`, so anything that main writes
is written again. Several gates write into `results/` directories, and a sweep
leaves the working tree dirty (`13-timedoubling-and-cu/results/cu*.json`,
`15-tape-write-erase/results/`, `16-rwe-co-rwec/results/`). The replay is read-only
with respect to the grid, not with respect to the filesystem: check `git status`
after a sweep, or run it in a throwaway worktree.

## Run

```
WVNS_REPO=<checkout> python3 tests/vn29-constructor/153-crossover/replay_verifier.py --check-rule
WVNS_REPO=<checkout> python3 tests/vn29-constructor/153-crossover/replay_verifier.py --gate organ
```
