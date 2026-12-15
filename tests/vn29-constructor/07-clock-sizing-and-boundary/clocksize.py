"""Pick a clock size and watch the counter's output follow it.

    python3 clocksize.py <w> <h> [gcol]
    python3 clocksize.py --boundary

Prints the perimeter, the period (perimeter + 1), the d pulses with their gaps, whether the
gaps equal the period, and whether the size clears the turn-off inequality P >= L_ret + gcol + 9.

Layout: the block (PP(1)) sits at rows 0-3, columns 0-13. The clock loop sits below it with its
top row at row 10, its confluent at the top-right corner, and its b- output to the right of that
corner. The output runs right along row 10 to column gcol, then up column gcol to the gate's
lower input at (3,gcol). The gate is at (2,gcol) and d is its output at (2,gcol+1).
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vn29 import Grid, T, C, U, DIR_RIGHT, DIR_UP, DIR_DOWN, DIR_LEFT
import pp1

R, UP, DN, L = DIR_RIGHT, DIR_UP, DIR_DOWN, DIR_LEFT
ROW0 = 10

def clock(w, h, x0=0):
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
    cells[(ROW0 + 1, x0 - 1)] = T(0, R, 0)          # entry, one row below the top-left corner
    cells[(ROW0, x0 + w)] = T(0, R, 0)              # b- output, right of the confluent
    return cells

def build(w, h, gcol):
    c = {}
    c.update(pp1.build(0))
    x0 = gcol - w                                   # confluent pinned at col gcol-1
    c.update(clock(w, h, x0))
    for col in range(14, gcol):
        c[(2, col)] = T(0, R, 0)
    c[(2, gcol)] = C(0, 0)
    c[(2, gcol + 1)] = T(0, R, 0)
    c[(ROW0, gcol)] = T(0, UP, 0)                   # the output cell itself turns up
    for r in range(ROW0 - 1, 3, -1):
        c[(r, gcol)] = T(0, UP, 0)
    c[(3, gcol)] = T(0, UP, 0)
    return c

def run(w, h, gcol, steps=600, stop_at=None):
    g = Grid(build(w, h, gcol))
    d = []
    for t in range(steps):
        g.set(2, -1, T(0, R, 1) if t == 0 else T(0, R, 0))
        g.set(0, -1, T(0, R, 1) if (stop_at is not None and t == stop_at) else T(0, R, 0))
        g.set(ROW0 + 1, gcol - w - 1, T(0, R, 1) if t == 0 else T(0, R, 0))
        if pp1.excited(g.get(2, gcol + 1)): d.append(t)
        g.step()
    return d

def main(argv):
    if "--boundary" in argv:
        print("the turn-off boundary: a single step either side of it changes the pulse count")
        print("tested on the clock that is actually built, then on the legacy one")
        ok = True
        for (w, h, gcol), lo, hi in (((26, 4, 15), 186, 187), ((15, 4, 20), 139, 140)):
            a = run(w, h, gcol, steps=400, stop_at=lo)
            b = run(w, h, gcol, steps=400, stop_at=hi)
            print("  %dx%d gcol %d: stop %d -> d %s (%d pulses); stop %d -> d %s (%d pulses)"
                  % (w, h, gcol, lo, a[:5], len(a), hi, b[:5], len(b)))
            good = (len(b) == len(a) + 1)
            ok = ok and good
            print("    one step adds exactly one pulse: %s" % ("YES" if good else "NO"))
        print("RESULT: %s" % ("PASS" if ok else "FAIL"))
        return 0 if ok else 1
    nums = [a for a in argv[1:] if not a.startswith("-")]
    if len(nums) < 2:
        print(__doc__)
        return 2
    w, h = int(nums[0]), int(nums[1])
    gcol = int(nums[2]) if len(nums) > 2 else max(20, w + 5)
    per = 2 * (w + h) - 4
    period = per + 1
    d = run(w, h, gcol, steps=4 * period + 200)
    gaps = sorted(set(b - a for a, b in zip(d, d[1:])))
    need = 2 * gcol + 17                            # Lret = gcol + 8, Need = Lret + gcol + 9
    print("clock %dx%d   gate column %d" % (w, h, gcol))
    print("  perimeter %d, period %d" % (per, period))
    print("  d pulses %s" % d[:8])
    print("  %d pulses, gaps %s" % (len(d), gaps))
    follows = (gaps == [period])
    print("  d follows the period: %s" % ("YES" if follows else "NO"))
    print("  turn-off inequality: needs %d, period %d, margin %d cells -> %s"
          % (need, period, period - need, "clears it" if period >= need else "SHORT"))
    ok = follows and period >= need
    print("RESULT: %s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1

if __name__ == "__main__":
    sys.exit(main(sys.argv))
