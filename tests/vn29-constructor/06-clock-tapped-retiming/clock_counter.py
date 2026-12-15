"""The clock-tapped counter, and the retiming test.

Architecture (section Q3):
  clock: ordinary periodic loop, one pulse per period out of its b- output  -> gate input 2
  block: latched PP(1), b held high while on                               -> gate input 1
  gate:  two-input confluent, output a single shaped pulse                 -> d

If the period of d follows the clock, the period is inherited and the design holds. If d keeps
a period of about 6 when the clock is changed, the machine is an oscillator.

Clock geometry: confluent at the top-right corner, b- output to its right, then a line along
row 10 to column 20 and up column 20 to the gate's lower input at (3,20).
"""
import sys
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from vn29 import *
import pp1
R, UP, DN, L = 0, 1, 3, 2

def clock(w, h, row0):
    order = []
    for c in range(w): order.append((row0, c))
    for r in range(1, h): order.append((row0 + r, w - 1))
    for c in range(w - 2, -1, -1): order.append((row0 + h - 1, c))
    for r in range(h - 2, 0, -1): order.append((row0 + r, 0))
    order = order[w - 1:] + order[:w - 1]          # confluent at the top-right corner
    cells = {}
    for i, pos in enumerate(order):
        nxt = order[(i + 1) % len(order)]
        d = (R if nxt[1] - pos[1] == 1 else L if nxt[1] - pos[1] == -1
             else DN if nxt[0] - pos[0] == 1 else UP)
        cells[pos] = C(0, 0) if i == 0 else T(0, d, 0)
    cells[(row0 + 1, -1)] = T(0, R, 0)             # entry, one row below the top-left corner
    cells[(row0, w)] = T(0, R, 0)                  # b- output, right of the confluent
    return cells, order

def build(w=15, h=4, row0=10, gcol=20):
    c = {}
    c.update(pp1.build(0))                          # the block, rows 0-3, cols 0-13
    cl, order = clock(w, h, row0)
    c.update(cl)
    for col in range(14, gcol):                     # block b -> gate input 1
        c[(2, col)] = T(0, R, 0)
    c[(2, gcol)] = C(0, 0)                          # the gate
    c[(2, gcol + 1)] = T(0, R, 0)                   # d, the gate's output
    for col in range(w + 1, gcol):                  # clock output along its row
        c[(row0, col)] = T(0, R, 0)
    c[(row0, gcol)] = T(0, UP, 0)                   # then up to the gate's lower input
    for r in range(row0 - 1, 3, -1):
        c[(r, gcol)] = T(0, UP, 0)
    c[(3, gcol)] = T(0, UP, 0)                      # gate input 2
    return c

def main(w=15, h=4, steps=400, label=""):
    cells = build(w, h)
    g = Grid(dict(cells))
    row0 = 10
    d = []
    for t in range(steps):
        g.set(2, -1, T(0, R, 1) if t == 0 else T(0, R, 0))     # block a+ once
        g.set(0, -1, T(0, R, 0))
        g.set(row0 + 1, -1, T(0, R, 1) if t == 0 else T(0, R, 0))   # clock entry once
        if pp1.excited(g.get(2, 21)): d.append(t)
        g.step()
    gaps = sorted(set(b - a for a, b in zip(d, d[1:])))
    per = 2 * (w + h) - 4 + 1
    print("%s clock %dx%d, period %d" % (label, w, h, per))
    print("   d pulses at %s" % d[:8])
    print("   %d pulses, gaps %s" % (len(d), gaps))
    return d, gaps, per

def check():
    dA, gA, pA = main(15, 4, label="A")
    print()
    dB, gB, pB = main(8, 4, label="B")
    print()
    ok = (gA == [35] and len(dA) == 11 and gB == [21] and len(dB) == 18
          and dA[:4] == [33, 68, 103, 138] and dB[:4] == [33, 54, 75, 96])
    print("d follows the clock: %s" % ("YES" if ok else "NO"))
    print("RESULT: %s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1

if __name__ == "__main__":
    sys.exit(check())
