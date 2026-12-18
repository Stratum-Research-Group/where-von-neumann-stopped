# Time doubling, then CU -- work package

The last two steps of the order of work in *Where Von Neumann Stopped*
(chapter 26, lines 3702-3708: "finish time doubling before anything assembled
is run"), packaged so they can be run on one workstation.

Built from `github.com/Stratum-Research-Group/where-von-neumann-stopped` at
`6d113f8`. Nothing here edits that repository or commits to it.

## Run

```
sh run_td.sh     # step 1, time doubling: 7 gates, about 25 s
sh run_cu.sh     # step 2, CU: 6 gates, about 1 s (3 are harnesses)
sh run_all.sh    # both, in order
```

Python 3.8 or later, standard library only, no network, nothing written outside
`results/`. Every gate prints expected against measured and one verdict line;
exit codes are 0 PASS, 1 FAIL, 3 NOT BUILT, 4 REFUSED.

## Read first

| file | what it is |
|---|---|
| `00-protocol.txt` | run settings, the ordering rule, the workstation budget, per-gate cost |
| `01-time-doubling.txt` | step 1: the paper's own statement of what it requires, the protocol, TD-0 to TD-6 with expected results |
| `02-cu.txt` | step 2: the gap, the pass condition, CU-0 to CU-5, and what CU takes from step 1 |

## The two steps

**Step 1, time doubling (7 gates, all runnable).** A recursive time-doubling
stepper (`lib/hashdouble.py`) tested against the paper's oracle, the dense
stepper, on a frozen corpus: 42 cell-for-cell comparisons, 0 differ. The two
obstructions chapter 26 names are tested structurally rather than asserted: the
branching factor never exceeds 13 and the recursion takes no parent argument.
Empty space collapses: the work counter moves 1.10x across a 64x gap range where
the dense stepper's wall time moves 10.7x. The 4.1-year figure becomes a
measured bound of about **5.5 days** for the paper's 4.0e14 cell-steps, with
the fastest rung at 0.0025 days (the gate prints its own number; it moves a
little between runs because the smallest rung is a 7 ms timing).

**Step 2, CU (6 gates: 5 runnable, 1 refused until the full-scale run).** The description tape
reproduces chapter 18's own numbers (20 characters, 100 cells, 0 of 25,600 tapes
wrong); the four printed steps of chapter 25 compile to a 25-operation schedule;
the arm's horizontal advance reproduces all 14 of chapter 24's state checks at
the paper's own step numbers and its final block. The controller and the small
reproduction pass (CU-3, CU-4, exit 0). The full reproduction runs the
reduced-scale end-to-end chain, 4 of 4, and refuses (exit 4) until the full-scale
run completes.

**The order is enforced in code.** CU-5, the only gate that would spend real
compute, refuses with exit code 4 unless `results/td5.json` exists, says PASS,
and its bound fits the 30-day budget.

## What is flagged, not decided

The paper states three things about time doubling -- the dense stepper is the
oracle, the two named obstructions must go, and it must be finished before any
large run -- and no acceptance threshold, no corpus, and no statement of whether
the memoising block stepper already in the repository counts. `01-time-doubling.txt`
section 2 lays out all four gaps and states which reading this package took and
that it is the package's reading, not the paper's. `02-cu.txt` section 5 does
the same for CU: what machine the pass condition is aimed at, the vertical
advance whose frames the paper does not print, and the ten X_ij bit codes.

## Layout

```
00-protocol.txt  01-time-doubling.txt  02-cu.txt
run_td.sh  run_cu.sh  run_all.sh
lib/vn29.py        the 29-state rule, unmodified from the repository at 6d113f8
lib/hashdouble.py  the recursive doubling stepper
lib/corpus.py      the frozen patterns
lib/gate.py        verdict shape and exit codes
td/td0..td6        step 1 gates
cu/cu0..cu5        step 2 gates; cu/controller.py implements the CU-3 controller
expected/          the reference digests TD-0 checks
results/           written at run time
```
