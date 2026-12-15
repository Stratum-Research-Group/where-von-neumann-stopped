#!/usr/bin/env python3
"""TD-2  the empty space the offspring grows into collapses.

What it proves: the paper's reason for time doubling.  Chapter 26 lines 3678-3679:
'time doubling collapses exactly the empty space the offspring grows into, and
that is where most of the work goes.'  Two copies of the crossing organ are
separated by a gap G.  The live content is constant; only the gap grows.  A
stepper that pays for area slows down with G; one that collapses empty space
does not, and its work counter does not move at all.

The work counter is the number of distinct nodes the run builds and computes.
It is deterministic, so the central check is exact rather than a timing.

Run:  python3 td/td2_empty.py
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

GAPS = [8, 64, 256, 512]
STEPS = 1024


def main():
    gate.header("TD-2", "empty-space collapse",
                "chapter 26, lines 3678-3679: 'time doubling collapses exactly the empty "
                "space the offspring grows into'")
    base = corpus.crossing()
    rows = []
    for gap in GAPS:
        cells = dict(base)
        cells.update(corpus.translate(base, 0, 8 + gap))
        t0 = time.time()
        dense = Grid(cells)
        dense.run(STEPS)
        td = time.time() - t0
        t1 = time.time()
        got, info = hashdouble.advance(cells, STEPS)
        th = time.time() - t1
        rows.append((gap, len(cells), td, th, got == dense.cells, info["distinct_nodes"]))
        print("  gap %4d  live %3d  dense %7.3f s  doubling %7.4f s  nodes %d  same %s"
              % (gap, len(cells), td, th, info["distinct_nodes"], got == dense.cells))
    exact = sum(1 for r in rows if r[4])
    nodes = [r[5] for r in rows]
    th = [r[3] for r in rows]
    td = [r[2] for r in rows]
    ratio_n = max(nodes) / float(min(nodes))
    ratio_d = max(td) / max(min(td), 1e-9)
    speed = td[-1] / max(th[-1], 1e-9)
    checks = [("doubling == dense at every gap", len(rows), exact, exact == len(rows)),
              ("work counter across a 64x gap range, ratio <= 1.5", "<= 1.5", "%.2f" % ratio_n, ratio_n <= 1.5),
              ("dense wall time over the same range, ratio >= 5", ">= 5", "%.1f" % ratio_d, ratio_d >= 5),
              ("doubling faster than dense at the widest gap", ">= 10x", "%.0fx" % speed, speed >= 10)]
    return gate.run("TD-2", checks,
                    "The work counter is the node count, so the collapse is not a timing claim: an "
                    "area-paying stepper would move it by about 4000x across this gap range.  "
                    "The 5x and 10x factors on the wall clock are this package's "
                    "thresholds; the paper states the collapse and prints no ratio.")


if __name__ == "__main__":
    sys.exit(main())
