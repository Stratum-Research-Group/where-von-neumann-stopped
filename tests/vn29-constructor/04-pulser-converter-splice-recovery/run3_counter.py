"""Two PP(1) blocks in series: does block1's b start block2?

Block1 at columns 0-12, block2 at 18-30, a four-cell ordinary wire from block1's b at (2,13)
to block2's a+ at (2,17). Block1's a+ is driven once at t=0.

Expected: block1 b first at t+20 and continuous; the wire at block2's a+ first at t+24;
block2 b first at t+44 and continuous.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vn29 import Grid, T, DIR_RIGHT
import pp1

def main(steps=200):
    cells = {}
    cells.update(pp1.build(0)); cells.update(pp1.build(18))
    for col in (14, 15, 16, 17):
        cells[(2, col)] = T(0, DIR_RIGHT, 0)
    g = Grid(dict(cells))
    b1, b2, wire = [], [], []
    for t in range(steps):
        g.set(2, -1, T(0, DIR_RIGHT, 1) if t == 0 else T(0, DIR_RIGHT, 0))
        g.set(0, -1, T(0, DIR_RIGHT, 0))
        b1.append(pp1.excited(g.get(2, 13)))
        b2.append(pp1.excited(g.get(2, 31)))
        wire.append(pp1.excited(g.get(2, 17)))
        g.step()
    def first(x): return next((i for i, v in enumerate(x) if v), None)
    print("block1 b first at t+%s, continuous: %s" % (first(b1), all(b1[first(b1):])))
    print("wire at block2 a+ first at t+%s" % first(wire))
    print("block2 b first at t+%s, continuous: %s" % (first(b2), all(b2[first(b2):])))
    ok = first(b1) == 20 and first(wire) == 24 and first(b2) == 44
    print("RESULT: %s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1

if __name__ == "__main__":
    sys.exit(main())
