#!/usr/bin/env python3
"""Item 1: is the reverse path (special to ordinary) tested, and what does the test say?

The theorem: let E0(t) be the set of cells holding an ordinary-capable excitation,
E0 = {T(0,a,1) for a in 0..3} union {C(0,1), C(1,0), C(1,1)}. If E0(t) is empty then
E0(t+1) is empty. The paper's note verified this on 300,000 random E0-free pairs plus
10,000 representative neighbourhoods. This does it exhaustively.

Run: python3 e0_check.py --pkg DIR
"""
import argparse, os, sys, time

ap = argparse.ArgumentParser()
ap.add_argument("--pkg", default=".")
a = ap.parse_args()
for c in [a.pkg, ".", "/downloads/vn/code"]:
    if os.path.isfile(os.path.join(c, "vn29.py")):
        sys.path.insert(0, c); break
else:
    sys.exit("cannot find vn29.py; pass --pkg DIR")
from vn29 import *

E0 = {T(0, d, 1) for d in range(4)} | {C(0, 1), C(1, 0), C(1, 1)}
free = [s for s in range(29) if s not in E0]
print("E0 = %s (%d states)" % ([NAMES[s] for s in sorted(E0)], len(E0)))
print("E0-free states: %d of 29" % len(free))
t0 = time.time(); bad = 0; n = 0
for st in free:
    for n0 in free:
        for n1 in free:
            for n2 in free:
                for n3 in free:
                    v = transition(st, (n0, n1, n2, n3)); n += 1
                    if v in E0:
                        bad += 1
                        if bad <= 8:
                            print("  COUNTEREXAMPLE self %s nb %s -> %s"
                                  % (NAMES[st], [NAMES[x] for x in (n0, n1, n2, n3)], NAMES[v]))
expected = len(free) ** 5
if n == 0:
    print("pairs checked: not checked, no E0-free state was drawn, so nothing ran")
else:
    print("pairs checked: %d of %d expected (self state and all four neighbours drawn from the %d E0-free states)" % (n, expected, len(free)))
print("results in E0: %d" % bad)
print("%.0f s" % (time.time() - t0))
print()
print("the other direction, ordinary to special, as the constructive witness:")
g = Grid({(0, 0): T(0, 0, 1), (0, 1): C(0, 0), (0, 2): T(1, 0, 0)})
for t in range(6):
    print("  t=%d %s" % (t, [(p, NAMES[s]) for p, s in sorted(g.cells.items())]))
    g.step()

sys.exit(2 if n == 0 else 0)
