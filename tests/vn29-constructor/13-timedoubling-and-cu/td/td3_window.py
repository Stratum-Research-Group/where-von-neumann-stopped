#!/usr/bin/env python3
"""TD-3  the first formulation that blew up: a window that grows with the
number of doublings.

Chapter 26 lines 3694-3695: 'A sliding-window recursion needs a window that grows
with the number of doublings, so the sub-problem count is exponential.'

What it proves: the recursion in lib/hashdouble.py does not do that.  A node's
transition is computed from 13 nodes one level below it and nothing above it,
so the number of nodes computed at level k-1 is at most 13 times the number
computed at level k, at every level.  A growing window would show a branching
factor that climbs with the doubling count.

Run:  python3 td/td3_window.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "lib"))

import corpus
import gate
import hashdouble


def main():
    gate.header("TD-3", "no growing window",
                "chapter 26, lines 3694-3695: 'a window that grows with the number of "
                "doublings, so the sub-problem count is exponential'")
    cells = corpus.crossing()
    t = hashdouble.Quadtree()
    prev = None
    ratios = []
    worst_branch = 0
    for m in range(9, 17):
        t.res_misses = 0
        t.misses_by_level = {}
        t.advance(cells, m)
        misses = t.res_misses
        if prev:
            ratios.append(misses / float(prev))
        prev = misses
        levels = sorted(t.misses_by_level, reverse=True)
        branch = max(t.misses_by_level[a] / float(max(t.misses_by_level[b], 1))
                     for a, b in zip(levels, levels[1:]))
        worst_branch = max(worst_branch, branch)
        print("  2^%-3d  res computed %5d  branching at the worst level %.2f  levels %s"
              % (m, misses, branch, sorted(t.misses_by_level)))
    worst_ratio = max(ratios)
    checks = [("branching factor, every level, <= 13", "<= 13", "%.2f" % worst_branch, worst_branch <= 13),
              ("res computed, growth per doubling, <= 1.5", "<= 1.5", "%.2f" % worst_ratio, worst_ratio <= 1.5)]
    return gate.run("TD-3", checks,
                    "Branching is misses at level k-1 over misses at level k.  A window "
                    "that grew with the doubling count would push this above 13 and "
                    "climb with m; 13 is the fixed cost of the 3x3-overlap recursion.")


if __name__ == "__main__":
    sys.exit(main())
