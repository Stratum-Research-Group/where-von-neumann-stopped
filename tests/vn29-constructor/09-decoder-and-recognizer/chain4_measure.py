"""Measurement harness for the clear-bus return length.

Same geometry as chain3.py, plus gate_4 and the row -2 clear bus.
L_ret is measured the same way the single-block number was: excited at the
gate's output cell minus excited at the last a- (B1's, at (0,-1)).
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vn29 import Grid, T, C, NAMES, DIR_RIGHT, DIR_UP, DIR_DOWN, DIR_LEFT
import pp1
R, UP, DN, L = DIR_RIGHT, DIR_UP, DIR_DOWN, DIR_LEFT
ROW0 = 10
GATE2, B2C, GATE3, B3C = 15, 21, 36, 42
GATE4 = B3C + 15                      # 57
TAP = 5                               # distribution row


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


def distribution(c, clock_col, stops):
    """Row-5 branch from the clock tap at (5,clock_col) to each stop column."""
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


def bus(c, out_col, extra, tap_cols):
    """Clear bus: gate output -> up to row -(2+extra) -> left -> down into each a-."""
    busrow = -2 - extra
    c[(2, out_col)] = T(0, UP, 0)
    for r in range(1, busrow, -1):
        c[(r, out_col)] = T(0, UP, 0)
    c[(busrow, out_col)] = T(0, L, 0)
    for col in range(out_col - 1, -1, -1):
        c[(busrow, col)] = T(0, L, 0)
    for col in tap_cols:
        c[(busrow, col)] = C(0, 0)
        for r in range(busrow + 1, 0):
            c[(r, col)] = T(0, DN, 0)
    c[(busrow, -1)] = T(0, DN, 0)
    for r in range(busrow + 1, 0):
        c[(r, -1)] = T(0, DN, 0)


def build1(w, h, extra=0):
    """Single block: clock + B1 + gate at 15 + return from the gate output."""
    c = {}
    c.update(pp1.build(0))
    c.update(clock(w, h, GATE2 - 1 - (w - 1)))
    c[(2, GATE2 - 1)] = T(0, R, 0)
    c[(2, GATE2)] = C(0, 0)
    c[(ROW0, GATE2)] = T(0, UP, 0)
    distribution(c, GATE2, [])
    for cc in range(-1, GATE2):
        c[(TAP, cc)] = T(0, L, 0)
    c[(TAP, -1)] = T(0, UP, 0)
    for r in (TAP - 1, TAP - 2):
        c[(r, -1)] = T(0, UP, 0)
    c[(2, -1)] = T(0, R, 0)
    c[(0, -1)] = T(0, R, 0)
    bus(c, GATE2 + 1, extra, [])
    return c


def build3(w, h, extra=0):
    c = {}
    c.update(pp1.build(0)); c.update(pp1.build(B2C)); c.update(pp1.build(B3C))
    c.update(clock(w, h, GATE2 - 1 - (w - 1)))
    # B1 b -> gate_2, gate_2 -> B2 a+
    for col in range(14, GATE2): c[(2, col)] = T(0, R, 0)
    c[(2, GATE2)] = C(0, 0)
    for col in range(GATE2 + 1, B2C): c[(2, col)] = T(0, R, 0)
    c[(ROW0, GATE2)] = T(0, UP, 0)
    # B2 b -> gate_3, gate_3 -> B3 a+
    for col in range(B2C + 14, GATE3): c[(2, col)] = T(0, R, 0)
    c[(2, GATE3)] = C(0, 0)
    for col in range(GATE3 + 1, B3C): c[(2, col)] = T(0, R, 0)
    # B3 b -> gate_4
    for col in range(B3C + 14, GATE4): c[(2, col)] = T(0, R, 0)
    c[(2, GATE4)] = C(0, 0)
    # distribution: tap 15 -> gate_2, tap 36 -> gate_3, end 57 -> gate_4
    distribution(c, GATE2, [GATE3, GATE4])
    # arming branches to a+ of B1
    for cc in range(-1, GATE2): c[(TAP, cc)] = T(0, L, 0)
    c[(TAP, -1)] = T(0, UP, 0)
    for r in (TAP - 1, TAP - 2): c[(r, -1)] = T(0, UP, 0)
    c[(2, -1)] = T(0, R, 0); c[(0, -1)] = T(0, R, 0)
    c[(2, B2C - 1)] = T(0, R, 0); c[(0, B2C - 1)] = T(0, R, 0)
    c[(2, B3C - 1)] = T(0, R, 0); c[(0, B3C - 1)] = T(0, R, 0)
    bus(c, GATE4 + 1, extra, [B3C - 1, B2C - 1])
    return c


def run(cells, w, h, steps, watch, name):
    g = Grid(cells)
    x0 = GATE2 - 1 - (w - 1)
    log = {k: [] for k in watch}
    prev = {k: False for k in watch}
    armed = []
    for t in range(steps):
        g.set(ROW0 + 1, x0 - 1, T(0, R, 1) if t == 0 else T(0, R, 0))
        for k, pos in watch.items():
            e = pp1.excited(g.get(*pos))
            if e and not prev[k]:
                log[k].append(t)
            prev[k] = e
        armed.append((t, pp1.excited(g.get(2, 13)),
                      pp1.excited(g.get(2, B2C + 13)),
                      pp1.excited(g.get(2, B3C + 13))))
        g.step()
    print("== %s  (w=%d h=%d, P=%d)" % (name, w, h, 2 * w + 2 * h - 3))
    for k in watch:
        print("   %-10s %s" % (k, log[k][:14]))
    # armed-set transitions
    seq = []
    for t, a, b, cc in armed:
        n = a + b + cc
        if not seq or seq[-1][1] != n:
            seq.append((t, n))
    print("   armed-set transitions:", seq[:14])
    return log, seq




# ---------------------------------------------------------------- measurements
def sweep(w, h, extra, steps):
    """Run the chain and return (pulse times, armed-set read at each pulse)."""
    g = Grid(build3(w, h, extra)); x0 = GATE2 - 1 - (w - 1)
    d, g4, a1, prev = [], [], [], {"d": False, "g4": False, "a1": False}
    arm = []
    for t in range(steps):
        g.set(ROW0 + 1, x0 - 1, T(0, R, 1) if t == 0 else T(0, R, 0))
        for k, pos, lst in (("d", (ROW0, GATE2), d), ("g4", (2, GATE4 + 1), g4),
                            ("a1", (0, -1), a1)):
            e = pp1.excited(g.get(*pos))
            if e and not prev[k]: lst.append(t)
            prev[k] = e
        arm.append((t, pp1.excited(g.get(2, 13)), pp1.excited(g.get(2, B2C + 13)),
                    pp1.excited(g.get(2, B3C + 13))))
        g.step()
    reads = [[sum(r) for tt, *r in arm if tt == t0][0] for t0 in d]
    return d, g4, a1, reads

def main():
    print("clear-bus return length and the clock it forces")
    d, g4, a1, reads = sweep(26, 4, 0, 700)
    print("  26x4 P=57: d %s" % d[:6])
    print("             g4 out %s  a1- %s  L_ret %d" % (g4[:3], a1[:3], a1[0] - g4[0]))
    print("             pulse-boundary reads %s" % reads[:9])
    print("  P - L_ret must be >= 74 (measured switch):")
    for w, h, extra in ((68, 4, 0), (68, 4, 1), (69, 4, 1), (69, 4, 2),
                        (73, 4, 5), (73, 4, 6)):
        P = 2 * w + 2 * h - 3
        d, g4, a1, reads = sweep(w, h, extra, 76 + 5 * P + 80)
        print("    %dx%d P=%d extra=%d L_ret=%d P-L_ret=%d reads %s"
              % (w, h, P, extra, a1[0] - g4[0], P - (a1[0] - g4[0]), reads[:6]))

if __name__ == "__main__":
    main()
