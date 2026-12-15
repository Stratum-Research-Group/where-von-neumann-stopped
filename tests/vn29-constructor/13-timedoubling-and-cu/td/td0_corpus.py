#!/usr/bin/env python3
"""TD-0  the frozen corpus and the oracle digests.

What it proves: the dense stepper, the patterns and the serialisation this
package was built against are the ones on your machine.  Every later gate
compares against these digests, so if TD-0 fails nothing after it means
anything.

Run:  python3 td/td0_corpus.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "lib"))

import corpus
import gate
from vn29 import Grid

STEPS = [0, 1, 2, 4, 8, 16, 32, 64, 128, 256]
NAMES = ["crossing", "fig12", "arm45", "random16"]


def digests():
    out = []
    for name in NAMES:
        cells = corpus.PATTERNS[name]()
        g = Grid(cells)
        t = 0
        for s in STEPS:
            while t < s:
                g.step()
                t += 1
            out.append("%s %d %d %s" % (name, s, len(g.cells), corpus.digest(g.cells)))
    return out


def main():
    gate.header("TD-0", "frozen corpus and oracle digests",
                "chapter 26, 'The compute, measured': both engines benchmarked on the "
                "Fig. 12 channel; the dense stepper is the oracle (lines 3699-3700)")
    got = digests()
    path = os.path.join(os.path.dirname(HERE), "expected", "td0-digests.txt")
    with open(path) as fh:
        want = [ln.strip() for ln in fh if ln.strip()]
    checks = [("corpus entries digested", len(want), len(got), len(want) == len(got))]
    bad = [(w, g) for w, g in zip(want, got) if w != g]
    checks.append(("digests matching the shipped reference", 0, len(bad), not bad))
    for w, g in bad[:5]:
        print("  first mismatch: want %r got %r" % (w, g))
    return gate.run("TD-0", checks,
                    "The digests cover %d patterns x %d step counts = %d entries."
                    % (len(NAMES), len(STEPS), len(want)))


if __name__ == "__main__":
    sys.exit(main())
