"""Does PP(1) recover after a clean stop?

Drive a+ once at t=0, stop once at t=60, run to t=200, compare every block cell against the
initial state. Expected: 0 of 50 block cells differ, and exactly one cell built outside the
block, at (2,14) beyond the unterminated b, U to C00.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vn29 import Grid, T, U, NAMES, DIR_RIGHT
import pp1

A_PLUS, A_MINUS, B = (2, -1), (0, -1), (2, 13)

def main(stop_at=60, steps=200):
    init = pp1.build(0)
    g = Grid(dict(init))
    bp = []
    for t in range(steps):
        g.set(A_PLUS[0], A_PLUS[1], T(0, DIR_RIGHT, 1) if t == 0 else T(0, DIR_RIGHT, 0))
        g.set(A_MINUS[0], A_MINUS[1], T(0, DIR_RIGHT, 1) if t == stop_at else T(0, DIR_RIGHT, 0))
        if pp1.excited(g.get(*B)): bp.append(t)
        g.step()
    DRIVEN = {A_PLUS, A_MINUS}
    diffs, outside = [], []
    for p in set(init) | set(g.cells):
        a, b = init.get(p, U), g.cells.get(p, U)
        if a != b and p not in DRIVEN:
            (diffs if p in init else outside).append((p, NAMES[a], NAMES[b]))
    print("b pulses %d, first t+%s, last t+%s" % (len(bp), bp[0] if bp else None, bp[-1] if bp else None))
    print("block cells differing at t=%d: %d of %d" % (steps, len(diffs), len(init)))
    for p, a, b in sorted(diffs): print("    %-8s %s -> %s" % (str(p), a, b))
    print("cells built outside the block: %d" % len(outside))
    for p, a, b in sorted(outside): print("    %-8s %s -> %s" % (str(p), a, b))
    ok = (len(diffs) == 0 and len(outside) == 1 and outside[0][0] == (2, 14)
          and outside[0][2] == "C00" and len(bp) == 60 and bp[-1] == 79)
    print("RESULT: %s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1

if __name__ == "__main__":
    sys.exit(main())
