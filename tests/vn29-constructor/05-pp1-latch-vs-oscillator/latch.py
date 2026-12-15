"""Is PP(1) a latch or an oscillator?

Drive a+ once at t=0, run 240 steps, and classify all 50 cells of the block: constant 0,
constant 1, or changed at some step. A latch has no cell that changes. An oscillator has at
least one, and that would mean the block has a period of its own.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vn29 import Grid, T, DIR_RIGHT, NAMES
import pp1

def main(steps=240):
    cells = pp1.build(0)
    g = Grid(dict(cells))
    trains = {p: [] for p in cells}
    for t in range(steps):
        g.set(2, -1, T(0, DIR_RIGHT, 1) if t == 0 else T(0, DIR_RIGHT, 0))
        g.set(0, -1, T(0, DIR_RIGHT, 0))
        for p in cells:
            trains[p].append(1 if pp1.excited(g.get(*p)) else 0)
        g.step()
    SETTLED = 60          # the block turns on over about 20 steps; classify after that
    zero, one, changing, transient = [], [], [], []
    for p, tr in trains.items():
        st = tr[SETTLED:]
        if any(x != tr[0] for x in tr[:SETTLED]): transient.append(p)
        if all(x == 0 for x in st): zero.append(p)
        elif all(x == 1 for x in st): one.append(p)
        else:
            first = next(i for i, x in enumerate(st) if x != st[0])
            changing.append((p, SETTLED + first))
    print("PP(1), 50 cells, %d steps, a+ driven once at t=0" % steps)
    print("  turn-on transient: %d cells changed at some step before t=%d" % (len(transient), SETTLED))
    print("  after t=%d, constant 0: %d cells" % (SETTLED, len(zero)))
    print("  after t=%d, constant 1: %d cells  %s" % (SETTLED, len(one), sorted(one)))
    print("  after t=%d, still changing: %d cells" % (SETTLED, len(changing)))
    for p, t in sorted(changing):
        print("      %-8s first changed at step %d" % (str(p), t))
    print()
    ok = (len(zero) == 45 and len(one) == 5 and not changing
          and sorted(one) == [(2, 11), (2, 12), (2, 13), (3, 11), (3, 12)])
    print("VERDICT: %s" % ("LATCH - after turn-on, no cell of the block changes" if ok else
                           "NOT A PURE LATCH - a cell keeps changing, so the block has a period"))
    print("RESULT: %s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1

if __name__ == "__main__":
    sys.exit(main())
