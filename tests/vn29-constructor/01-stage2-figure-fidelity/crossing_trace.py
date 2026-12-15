"""Where does the b2 pulse actually go?  Trace of the crossing organ with one injection."""
import sys
sys.path.insert(0, "/downloads/vn/code")
from vn29 import *
R, UP, L, DN = 0, 1, 2, 3
from crossing import organ, excited

def trace(inject, steps=34):
    cells = organ()
    if inject == "a1":
        cells[(3, -1)] = T(0, R, 1)
    else:
        cells[(-1, 3)] = T(0, DN, 1)
    g = Grid(cells)
    print("injection at %s" % inject)
    for t in range(steps):
        live = sorted((r, c) for (r, c), s in g.cells.items() if excited(s))
        if live:
            print("  t=%2d excited at %s" % (t, live))
        g.step()

if __name__ == "__main__":
    trace("a1")
    print()
    trace("b2")
