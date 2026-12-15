#!/usr/bin/env python3
"""TD-1  the doubling stepper against the dense oracle, cell for cell.

What it proves: the recursive transition function returns exactly what the
dense stepper returns, for every step count the dense stepper can still reach
on a workstation.

Run:  python3 td/td1_exact.py
"""
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "lib"))

import corpus
import gate
import hashdouble
from vn29 import Grid

# Dense is usable while the live box stays small.  Chapter 23's Fig. 12
# configuration grows a channel at one new cell every five steps, so its box
# grows without bound and dense is capped one rung lower for it.
CAP = {"crossing": 12, "arm45": 12, "random16": 12, "fig12": 11}


def box(cells):
    rs = [p[0] for p in cells]
    cs = [p[1] for p in cells]
    return max(max(rs) - min(rs) + 1, max(cs) - min(cs) + 1)


def first_m(cells):
    """Smallest m whose centre window 2^(m+1) holds the starting pattern."""
    m = 0
    while (1 << (m + 1)) < box(cells):
        m += 1
    return max(2, m)


def main():
    gate.header("TD-1", "doubling stepper == dense stepper, cell for cell",
                "chapter 26, 'Time doubling': 'bounded engineering with the dense stepper "
                "as an oracle' (lines 3699-3700)")
    total = 0
    bad = 0
    slowest = 0.0
    rungs = {}
    for name in ("crossing", "arm45", "random16", "fig12"):
        cells = corpus.PATTERNS[name]()
        m0 = first_m(cells)
        rungs[name] = "%d..%d" % (m0, CAP[name])
        for m in range(m0, CAP[name] + 1):
            n = 1 << m
            t0 = time.time()
            g = Grid(cells)
            g.run(n)
            t1 = time.time()
            slowest = max(slowest, t1 - t0)
            got, _ = hashdouble.advance(cells, n)
            total += 1
            if got != g.cells:
                bad += 1
                diff = set(g.cells.items()) ^ set(got.items())
                print("  MISMATCH %s at 2^%d: %d cells differ, e.g. %s"
                      % (name, m, len(diff), sorted(diff)[:4]))
    checks = [("comparisons against the dense oracle", total, total, True),
              ("comparisons that differ", 0, bad, bad == 0)]
    return gate.run("TD-1", checks,
                    "Step counts per pattern (log2): %s.  Largest single dense run: %.1f s."
                    % (rungs, slowest))


if __name__ == "__main__":
    sys.exit(main())
