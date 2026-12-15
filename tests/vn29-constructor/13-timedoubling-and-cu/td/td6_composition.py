#!/usr/bin/env python3
"""TD-6  consistency past the reach of the dense oracle.

The dense stepper cannot go to 2^20 on a workstation.  This gate checks the
doubling stepper against itself: doubling once by 2^(m+1) must equal doubling
twice by 2^m, on two patterns, at every rung from 2^8 to 2^15.

What it proves: the recursion is self-consistent at step counts no dense run
can reach, so TD-1's agreement is not an accident of small numbers.

Run:  python3 td/td6_composition.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "lib"))

import corpus
import gate
import hashdouble


def main():
    gate.header("TD-6", "doubling once == doubling twice",
                "chapter 26, line 3699: the oracle relation is the dense stepper; past "
                "its reach the recursion has to be checked against itself")
    total = 0
    bad = 0
    for name in ("crossing", "fig12"):
        cells = corpus.PATTERNS[name]()
        for m in range(8, 16):
            once, _ = hashdouble.advance(cells, 1 << (m + 1))
            half, _ = hashdouble.advance(cells, 1 << m)
            twice, _ = hashdouble.advance(half, 1 << m)
            total += 1
            if once != twice:
                bad += 1
                print("  MISMATCH %s at 2^%d vs two halves" % (name, m + 1))
    checks = [("comparisons", total, total, True),
              ("comparisons that differ", 0, bad, bad == 0)]
    return gate.run("TD-6", checks,
                    "Step counts reached: 2^16 = 65,536, four rungs past the largest "
                    "dense run in TD-1.")


if __name__ == "__main__":
    sys.exit(main())
