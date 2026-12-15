"""Clear-bus return length for the three-stage counter, and the clock it forces.

Geometry: a w x h clock at gate column 15, confluent at column 14, loop extending left
into negative columns. B1 at columns 0-13, B2 at 21-34, B3 at 42-55, so every stage has
local gate offset 15. gate_2 at (2,15), gate_3 at (2,36), gate_4 at (2,57), d4 at (2,58).
The clear bus runs from d4 up column 58 to row -2, left to column -1, with confluent taps
at (-2,41) into B3's a- and (-2,20) into B2's a-, and drops to B1's a- at (0,-1). The
row-5 clock distribution needs a confluent tap at (5,36) to carry on to gate_4, which
costs gate_3's input 2 one step.

L_ret is measured the way the single-block number was: excitation at the gate's output
cell minus excitation at B1's a-. Every number in the package README is printed here.
Exits non-zero if an assertion fails.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vn29 import Grid, T, C, NAMES, DIR_RIGHT, DIR_UP, DIR_DOWN, DIR_LEFT
import pp1

R, UP, DN, L = DIR_RIGHT, DIR_UP, DIR_DOWN, DIR_LEFT
ROW0 = 10
GATE2, B2C, GATE3, B3C = 15, 21, 36, 42
GATE4 = B3C + 15                      # 57
TAP = 5                               # the distribution row
D = (ROW0, GATE2)                     # the clock output cell
G4OUT = (2, GATE4 + 1)                # d4
A1 = (0, -1)                          # B1's a-, last on the bus
G3CELLS = [(2, 12), (2, B2C + 12), (2, B3C + 12)]   # the blocks' internal G3 cells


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
    cells[(ROW0 + 1, x0 - 1)] = T(0, R, 0)     # the entry cell
    cells[(ROW0, x0 + w)] = T(0, R, 0)         # the output cell, turned up in build3
    return cells


def distribution(c, clock_col, stops):
    """Row-5 branch from the clock tap to each gate's input 2. A stop that is not the
    last becomes a confluent tap so the branch can carry on past it."""
    for r in range(ROW0 - 1, TAP, -1):
        c[(r, clock_col)] = T(0, UP, 0)
    c[(TAP, clock_col)] = C(0, 0)
    for r in (TAP - 1, TAP - 2):
        c[(r, clock_col)] = T(0, UP, 0)
    for k, col in enumerate(stops):
        prev = clock_col if k == 0 else stops[k - 1]
        for cc in range(prev + 1, col):
            c[(TAP, cc)] = T(0, R, 0)
        c[(TAP, col)] = C(0, 0) if k < len(stops) - 1 else T(0, UP, 0)
        for r in (TAP - 1, TAP - 2):
            c[(r, col)] = T(0, UP, 0)


def bus(c, out_col, extra=0, tap_cols=(), taps=True):
    """The clear bus: gate output up to row -(2+extra), left to column -1, down into
    each a-. Each extra row adds two cells, one on the rise and one on the drop."""
    busrow = -2 - extra
    c[(2, out_col)] = T(0, UP, 0)
    for r in range(1, busrow, -1):
        c[(r, out_col)] = T(0, UP, 0)
    c[(busrow, out_col)] = T(0, L, 0)
    for col in range(out_col - 1, -1, -1):
        c[(busrow, col)] = T(0, L, 0)
    if taps:
        for col in tap_cols:
            c[(busrow, col)] = C(0, 0)
            for r in range(busrow + 1, 0):
                c[(r, col)] = T(0, DN, 0)
    c[(busrow, -1)] = T(0, DN, 0)
    for r in range(busrow + 1, 0):
        c[(r, -1)] = T(0, DN, 0)


def build3(w, h, extra=0, taps=True):
    c = {}
    c.update(pp1.build(0)); c.update(pp1.build(B2C)); c.update(pp1.build(B3C))
    c.update(clock(w, h, GATE2 - 1 - (w - 1)))
    for col in range(14, GATE2): c[(2, col)] = T(0, R, 0)
    c[(2, GATE2)] = C(0, 0)
    for col in range(GATE2 + 1, B2C): c[(2, col)] = T(0, R, 0)
    c[(ROW0, GATE2)] = T(0, UP, 0)
    for col in range(B2C + 14, GATE3): c[(2, col)] = T(0, R, 0)
    c[(2, GATE3)] = C(0, 0)
    for col in range(GATE3 + 1, B3C): c[(2, col)] = T(0, R, 0)
    for col in range(B3C + 14, GATE4): c[(2, col)] = T(0, R, 0)
    c[(2, GATE4)] = C(0, 0)
    distribution(c, GATE2, [GATE3, GATE4])
    for cc in range(-1, GATE2): c[(TAP, cc)] = T(0, L, 0)
    c[(TAP, -1)] = T(0, UP, 0)
    for r in (TAP - 1, TAP - 2): c[(r, -1)] = T(0, UP, 0)
    c[(2, -1)] = T(0, R, 0)
    for col in (B2C - 1, B3C - 1):
        c[(2, col)] = T(0, R, 0)
    for col in (-1, B2C - 1, B3C - 1):
        c[(0, col)] = T(0, R, 0)       # the a- ports
    bus(c, GATE4 + 1, extra, [B3C - 1, B2C - 1], taps)
    return c


def sweep(w, h, extra=0, steps=700, taps=True):
    """Run the chain. Returns clock pulses, d4 times, B1 a- times, the armed-set read at
    each pulse, and the three G3 states at each pulse."""
    g = Grid(build3(w, h, extra, taps)); x0 = GATE2 - 1 - (w - 1)
    d, g4, a1, prev = [], [], [], {"d": False, "g4": False, "a1": False}
    arm, g3 = [], []
    for t in range(steps):
        g.set(ROW0 + 1, x0 - 1, T(0, R, 1) if t == 0 else T(0, R, 0))
        for k, pos, lst in (("d", D, d), ("g4", G4OUT, g4), ("a1", A1, a1)):
            e = pp1.excited(g.get(*pos))
            if e and not prev[k]: lst.append(t)
            prev[k] = e
        arm.append(sum((pp1.excited(g.get(2, 13)),
                        pp1.excited(g.get(2, B2C + 13)),
                        pp1.excited(g.get(2, B3C + 13)))))
        g3.append(tuple(NAMES[g.get(*pos)] for pos in G3CELLS))
        g.step()
    return d, g4, a1, [arm[t] for t in d], [g3[t] for t in d]


def main():
    ok = True

    print("== L_ret, 26x4, with and without the two taps")
    for taps in (False, True):
        d, g4, a1, reads, g3 = sweep(26, 4, 0, 700, taps)
        print("   taps=%-5s g4 out %s  a1- %s  L_ret %d"
              % (taps, g4[:2], a1[:2], a1[0] - g4[0]))

    print()
    print("== the 26x4 cannot carry it: P=57")
    d, g4, a1, reads, g3 = sweep(26, 4, 0, 700)
    print("   d %s" % d[:6])
    print("   pulse-boundary reads %s   <- the failure" % reads[:9])
    print("   g4 out %s  a1- %s  L_ret %d" % (g4[:3], a1[:3], a1[0] - g4[0]))
    print("   the clear reaches B1 at %d: %d steps after pulse 5 at %d, %d after pulse 6 at %d"
          % (a1[0], a1[0] - d[4], d[4], a1[0] - d[5], d[5]))

    print()
    print("== swept sizes: P - L_ret must reach 74")
    print("   %-9s %-4s %-5s %-6s %-8s %-30s %s" %
          ("size", "P", "extra", "L_ret", "P-L_ret", "reads", "G3 at the first zero"))
    for w, h, extra in ((64, 4, 0), (65, 4, 0), (67, 4, 0), (68, 4, 0), (66, 6, 0),
                        (70, 4, 0), (73, 4, 0), (75, 4, 0), (73, 4, 5), (73, 4, 6)):
        P = 2 * w + 2 * h - 3
        steps = (w + 3) + 5 * P + 60
        d, g4, a1, reads, g3 = sweep(w, h, extra, steps)
        L_ret = a1[0] - g4[0]
        zi = next((i for i, r in enumerate(reads) if i > 3 and r == 0), None)
        print("   %-9s %-4d %-5d %-6d %-8d %-30s %s"
              % ("%dx%d" % (w, h), P, extra, L_ret, P - L_ret, reads[:6],
                 g3[zi] if zi is not None else "no zero read"))

    print()
    print("== two cycles at 73x4, P=151, the size being built")
    w, h, P = 73, 4, 151
    d, g4, a1, reads, g3 = sweep(w, h, 0, (w + h + 1) + 8 * P + 80)
    want = [0, 1, 2, 3, 0, 1, 2, 3, 0]
    zeros = [i for i, r in enumerate(reads) if i > 3 and r == 0]
    print("   d %s" % d[:9])
    print("   reads %s" % reads[:9])
    print("   L_ret %d  P-L_ret %d" % (a1[0] - g4[0], P - (a1[0] - g4[0])))
    for i in zeros:
        print("   zero at pulse %d (t=%d): G3 %s" % (i + 1, d[i], g3[i]))
    if reads[:9] != want:
        print("   FAIL reads %s != %s" % (reads[:9], want)); ok = False
    if len(zeros) != 2:
        print("   FAIL expected two zero boundaries after the ramp, got %s" % zeros); ok = False
    if [g3[i] for i in zeros] != [("C00", "C00", "C00")] * 2:
        print("   FAIL G3 at the zero boundaries %s" % [g3[i] for i in zeros]); ok = False
    if not ok:
        print("   one or more assertions failed"); sys.exit(1)
    print("   PASS: two cycles, and all three G3 cells at C00 at both zero boundaries")

    print()
    print("== the ten cells are spent by lengthening the bus, measured")
    for extra in (5, 6):
        d, g4, a1, reads, g3 = sweep(73, 4, extra, (73 + 3) + 5 * 151 + 60)
        zi = next((i for i, r in enumerate(reads) if i > 3 and r == 0), None)
        print("   73x4 extra=%d L_ret=%d P-L_ret=%d reads %s  G3 %s"
              % (extra, a1[0] - g4[0], 151 - (a1[0] - g4[0]), reads[:6],
                 g3[zi] if zi is not None else "-"))
    print()
    print("all assertions passed")


if __name__ == "__main__":
    main()
