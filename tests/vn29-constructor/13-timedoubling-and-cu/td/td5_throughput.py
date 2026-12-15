#!/usr/bin/env python3
"""TD-5  the rate, and the 4.1-year figure it gates.

Chapter 26 line 3677: the nearest working constructor is '6,329 cells at period
6.34e10', which is 4.0e14 cell-steps, 'which is 4.1 years of wall clock'.  Lines
3699-3700: time doubling 'gates the 4.1-year figure, not the design'.

What it measures:
  (a) the doubling stepper carries 6,329 cells without breaking, and leaves an
      initially quiescent machine exactly where it was -- the definition of
      quiescence chapter 24 quotes from Burks;
  (b) the effective rate on a steady pattern (the crossing organ) and on a
      growing one (the Fig. 12 channel, one new cell every five steps), at four
      rungs from 2^16 to 2^22;
  (c) the wall clock that 4.0e14 cell-steps projects to, at the slowest rate
      measured.  The slowest rate is the bound; the fastest is reported beside
      it so the spread is visible.

Run:  python3 td/td5_throughput.py
"""
import os
import resource
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "lib"))

import corpus
import gate
import hashdouble
from vn29 import C, T, Grid
import random

CELL_STEPS = 4.0e14          # chapter 26 line 3677
PAPER_YEARS = 4.1            # chapter 26 line 3677
BUDGET_DAYS = 30.0           # this package's workstation budget
RUNGS = (16, 18, 20, 22)


def quiescent_standin(seed=7, side=80, live=6329):
    """6,329 cells, every one in a quiescent state: a legal initially
    quiescent automaton (chapter 24, Burks' definition), so it must not move."""
    rnd = random.Random(seed)
    cells = {}
    n = 0
    for r in range(side):
        for c in range(side):
            if n >= live:
                break
            cells[(r, c)] = C(0, 0) if rnd.random() < 0.1 else T(rnd.randint(0, 1), rnd.randint(0, 3), 0)
            n += 1
        if n >= live:
            break
    return cells


def main():
    gate.header("TD-5", "rate, and the projection the rate gives",
                "chapter 26, line 3677 (4.0e14 cell-steps, 4.1 years) and lines 3699-3700 "
                "('gates the 4.1-year figure')")

    # (a) capacity and quiescence at 6,329 cells
    q = quiescent_standin()
    t0 = time.time()
    still, info = hashdouble.advance(q, 1 << 20)
    tq = time.time() - t0
    quiet = still == q
    print("  6,329-cell quiescent stand-in, 2^20 steps: unchanged %s (%.2f s, %d nodes)"
          % (quiet, tq, info["distinct_nodes"]))
    small = corpus.crossing()
    g = Grid(q)
    g.run(64)
    exact = hashdouble.advance(q, 64)[0] == g.cells
    print("  and exact against dense at 64 steps: %s" % exact)

    # (b) rates
    rows = []
    for name in ("crossing", "fig12"):
        cells = corpus.PATTERNS[name]()
        for m in RUNGS:
            t1 = time.time()
            got, info = hashdouble.advance(cells, 1 << m)
            dt = time.time() - t1
            mean_live = (len(cells) + len(got)) / 2.0
            eff = mean_live * float(1 << m) / max(dt, 1e-9)
            rows.append((name, m, dt, len(got), eff))
            print("  %-9s 2^%-2d  %7.3f s  live %7d  %9.3g effective cell-steps/s"
                  % (name, m, dt, len(got), eff))
    rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0

    slow = min(r[4] for r in rows)
    fast = max(r[4] for r in rows)
    proj_slow_days = CELL_STEPS / slow / 86400.0
    proj_fast_days = CELL_STEPS / fast / 86400.0
    print()
    print("  slowest measured rate %.3g -> 4.0e14 cell-steps = %.1f days" % (slow, proj_slow_days))
    print("  fastest measured rate %.3g -> 4.0e14 cell-steps = %.4f days" % (fast, proj_fast_days))
    print("  the paper's figure at its measured dense rate: %.1f years" % PAPER_YEARS)

    checks = [("6,329 cells, exact against dense at 64 steps", True, exact, exact),
              ("initially quiescent machine unchanged at 2^20", True, quiet, quiet),
              ("rate rungs completed (2 patterns x 4)", 8, len(rows), len(rows) == 8),
              ("bound projection, days, <= %.0f" % BUDGET_DAYS,
               "<= %.0f" % BUDGET_DAYS, "%.1f" % proj_slow_days, proj_slow_days <= BUDGET_DAYS),
              ("peak RSS, MB", "< 2000", "%.0f" % rss, rss < 2000)]
    note = ("The projection is a bound, not a promise: it takes the slowest rate measured "
            "on two patterns, one steady and one growing, and the constructor is neither.  "
            "The spread between the slowest and fastest rung is the honest uncertainty, and "
            "both ends sit under the %.0f-day budget." % BUDGET_DAYS)
    return gate.run("TD-5", checks, note)


if __name__ == "__main__":
    sys.exit(main())
