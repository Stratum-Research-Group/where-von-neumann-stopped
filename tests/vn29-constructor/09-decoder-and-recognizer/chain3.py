"""Three stages of the chain: B1 armed by the clock, B2 armed by gate_2 = clock AND B1's b,
B3 armed by gate_3 = clock AND B2's b.

Geometry: 26x4 clock at gate column 15, the clock with the measured 10-cell turn-off margin.
Confluent at column 14, loop extending left to column -11, clock output at (10,15).
B1 at cols 0-13, B2 at 21-34, B3 at 42-55. Local gate offset is 15 at every stage:
GATE2 - (B1's right edge + 1) and GATE3 - B2C = 36 - 21 = 15.
gate_2 at (2,15), gate_3 at (2,36). Stage spacing is uniform: B2C - GATE2 = 6 and
B3C - GATE3 = 6.

Clock: 26x4 at rows 10-13, confluent at col 14, loop extending left to col -11, output at (10,15).
Distribution: one tap confluent at (5,15) splitting the clock pulse THREE ways:
  left along row 5 to column -1, then up into B1's a+ at (2,-1);
  up column 15 into gate_2's input 2 at (3,15);
  right along row 5 to column 36, then up into gate_3's input 2 at (3,36).
gate_2 at (2,15): input 1 from B1's b along row 2, input 2 from the clock, output along row 2 to
B2's a+ at (2,20). B2 sits at rows 0-3, columns 21-34. gate_3 at (2,36) takes B2's b and the
clock branch, and its output feeds B3's a+ at (2,41); B3 sits at columns 42-55.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vn29 import Grid, T, C, NAMES, DIR_RIGHT, DIR_UP, DIR_DOWN, DIR_LEFT
import pp1
R, UP, DN, L = DIR_RIGHT, DIR_UP, DIR_DOWN, DIR_LEFT
ROW0 = 10

def clock(w, h, x0):
    order = []
    for c in range(w): order.append((ROW0, x0 + c))
    for r in range(1, h): order.append((ROW0 + r, x0 + w - 1))
    for c in range(w - 2, -1, -1): order.append((ROW0 + h - 1, x0 + c))
    for r in range(h - 2, 0, -1): order.append((ROW0 + r, x0))
    order = order[w - 1:] + order[:w - 1]
    cells = {}
    for i, pos in enumerate(order):
        nxt = order[(i + 1) % len(order)]
        d = (R if nxt[1] - pos[1] == 1 else L if nxt[1] - pos[1] == -1
             else DN if nxt[0] - pos[0] == 1 else UP)
        cells[pos] = C(0, 0) if i == 0 else T(0, d, 0)
    cells[(ROW0 + 1, x0 - 1)] = T(0, R, 0)
    cells[(ROW0, x0 + w)] = T(0, R, 0)
    return cells

GATE2, B2C = 15, 21      # uniform spacing: B2C - GATE2 = 6
GATE3, B3C = 36, 42      # B3C - GATE3 = 6, GATE3 - B2C = 15 (uniform local offset)
def build():
    w, h = 26, 4
    x0 = GATE2 - 1 - (w - 1)          # confluent at col 14
    c = {}
    c.update(pp1.build(0))            # B1
    c.update(pp1.build(B2C))          # B2
    c.update(pp1.build(B3C))          # B3
    c.update(clock(w, h, x0))
    for col in range(14, GATE2):      # B1 b -> gate_2 input 1
        c[(2, col)] = T(0, R, 0)
    c[(2, GATE2)] = C(0, 0)           # gate_2
    for col in range(GATE2 + 1, B2C): # gate_2 output -> B2 a+
        c[(2, col)] = T(0, R, 0)
    c[(ROW0, GATE2)] = T(0, UP, 0)    # the clock output cell must point UP into the distribution
    # distribution: clock output (10,GATE2) up to (5,GATE2), tap confluent there
    for r in range(ROW0 - 1, 5, -1):
        c[(r, GATE2)] = T(0, UP, 0)
    c[(5, GATE2)] = C(0, 0)           # the tap
    for r in (4, 3):
        c[(r, GATE2)] = T(0, UP, 0)   # branch up into gate_2 input 2
    for col in range(-1, GATE2):      # branch left along row 5
        c[(5, col)] = T(0, L, 0)
    c[(5, -1)] = T(0, UP, 0)
    c[(4, -1)] = T(0, UP, 0)
    c[(3, -1)] = T(0, UP, 0)
    c[(2, -1)] = T(0, R, 0)           # B1 a+
    c[(0, -1)] = T(0, R, 0)           # B1 a-, not driven here
    c[(2, B2C - 1)] = T(0, R, 0)      # B2 a+
    c[(0, B2C - 1)] = T(0, R, 0)      # B2 a-
    # stage 3: B2's b -> gate_3 input 1, clock branch along row 5 -> gate_3 input 2
    for col in range(B2C + 14, GATE3):
        c[(2, col)] = T(0, R, 0)
    c[(2, GATE3)] = C(0, 0)
    for col in range(GATE3 + 1, B3C):
        c[(2, col)] = T(0, R, 0)
    for col in range(GATE2 + 1, GATE3):
        c[(5, col)] = T(0, R, 0)      # branch right along row 5
    c[(5, GATE3)] = T(0, UP, 0)
    c[(4, GATE3)] = T(0, UP, 0)
    c[(3, GATE3)] = T(0, UP, 0)
    c[(2, B3C - 1)] = T(0, R, 0)      # B3 a+
    c[(0, B3C - 1)] = T(0, R, 0)      # B3 a-
    return c

X0 = GATE2 - 1 - 25
def main(steps=700):
    g = Grid(build())
    armed = []
    for t in range(steps):
        g.set(ROW0 + 1, X0 - 1, T(0, R, 1) if t == 0 else T(0, R, 0))   # clock entry
        a1 = pp1.excited(g.get(2, 13))      # B1 b
        a2 = pp1.excited(g.get(2, B2C + 13))  # B2 b
        a3 = pp1.excited(g.get(2, B3C + 13))  # B3 b
        armed.append((t, a1, a2, a3))
        g.step()
    def first(idx):
        return next((t for t, a, b, c3 in armed if (a, b, c3)[idx - 1]), None)
    print("three-stage chain, 26x4 clock at gate column 15 (the measured-margin clock), gates %d and %d" % (GATE2, GATE3))
    for i, nm in ((1, "B1"), (2, "B2"), (3, "B3")):
        print("  %s armed first at t=%s" % (nm, first(i)))
    print("  b at the end: B1 %s, B2 %s, B3 %s" % (NAMES[g.get(2, 13)],
          NAMES[g.get(2, B2C + 13)], NAMES[g.get(2, B3C + 13)]))
    return first(1), first(2), first(3)

if __name__ == "__main__":
    main()
