#!/usr/bin/env python3
"""
vn29 pulser, for Nick's own machine.

WHAT IT IS
  A rectangular loop of ordinary transmission cells with one confluent at its
  top-left corner.  A single pulse is injected one row below that corner, so it
  enters the loop at the left edge.  The pulse then circulates for ever.

THE PREDICTION, FROM THE RULE, BEFORE ANY RUN
  Perimeter of a w by h rectangle outline:  P = 2(w + h) - 4 cells.
  A pulse travels the perimeter at one cell per step, so a lap costs P steps.
  The loop contains exactly one confluent and P - 1 transmission cells.  A
  transmission cell costs 1 step to pass a pulse on.  The confluent costs 3:
  its input must be excited, then it holds C01, then C10, then it emits.  That
  is the confluent's two-unit delay.  The confluent stands where one
  transmission cell would stand, so the loop costs

      (P - 1) * 1  +  3  =  P + 2   steps per lap?

  No:  the confluent's three steps already include the one step the
  transmission cell it replaced would have spent, so the excess it adds is
  3 - 1 - 1 = 1, and the period is

      PERIOD = P + 1 = 2(w + h) - 3.

  For the two sizes asked for:
      13 x 7 :  P = 2(13+7) - 4 = 36   PERIOD = 37
       9 x 9 :  P = 2(9+9) - 4 = 32    PERIOD = 33
       3 x 3 :  P = 2(3+3) - 4 = 8     PERIOD = 9   (the smallest loop that holds
                                                     a confluent and a corner)

HOW THE PERIOD IS MEASURED
  The loop's state vector is recorded every step, excluding the injection cell.
  A lap period is the first k > 0 at which the state vector repeats its value at
  a settled reference step t0 = 5.  (Not from t = 0: at t = 0 the loop is
  quiescent and the pulse has not entered, and the loop never returns to that.)

USAGE
  python3 vn29-20261215-0915-pulser.py 13 7
  python3 vn29-20261215-0915-pulser.py 9 9
  python3 vn29-20261215-0915-pulser.py 13 7 --trace
  python3 vn29-20261215-0915-pulser.py --sweep
"""

import sys

# ---------------------------------------------------------------------------
# von Neumann's 29-state rule, written out from Theory of Self-Reproducing
# Automata (Burks, ed., University of Illinois Press, 1966), Part II ch. 2,
# section 2.8.1, pp. 148-150, with Figure 9 (p. 312) and Figure 10 (p. 313).
#
# States:
#   U                 0
#   T_u a e           1..16    u = class (0 ordinary, 1 special)
#                              a = output direction (0 right, 1 up, 2 left, 3 down)
#                              e = excitation (0 quiescent, 1 excited)
#   C_e e'           17..20    e = present excitation, e' = next (two-unit delay)
#   S_s              21..28    the eight sensitized states, in Figure 10 order:
#                              epsilon, 0, 1, 00, 01, 10, 11, 000
# ---------------------------------------------------------------------------
U = 0
DIR_RIGHT, DIR_UP, DIR_LEFT, DIR_DOWN = 0, 1, 2, 3
NB_ORDER = (DIR_RIGHT, DIR_UP, DIR_LEFT, DIR_DOWN)   # index i -> direction to neighbour i
OPP = {0: 2, 2: 0, 1: 3, 3: 1}

def T(u, a, e): return 1 + 8 * u + 2 * a + e
def C(e, ep):   return 17 + 2 * e + ep
def S(i):       return 21 + i
S_EPS, S_0, S_1, S_00, S_01, S_10, S_11, S_000 = (S(i) for i in range(8))

def is_T(s): return 1 <= s <= 16
def is_C(s): return 17 <= s <= 20
def is_S(s): return 21 <= s <= 28
def t_parts(s):
    v = s - 1
    return (v // 8, (v % 8) // 2, v % 2)
def c_parts(s):
    v = s - 17
    return (v // 2, v % 2)

SENS_TREE = {
    S_EPS: (S_0, S_1),
    S_0:   (S_00, S_01),
    S_1:   (S_10, S_11),
    S_00:  (S_000, T(0, 2, 0)),
    S_01:  (T(0, 3, 0), T(1, 0, 0)),
    S_10:  (T(1, 1, 0), T(1, 2, 0)),
    S_11:  (T(1, 3, 0), C(0, 0)),
    S_000: (T(0, 0, 0), T(0, 1, 0)),
}

NAMES = {U: "U"}
for _u in (0, 1):
    for _a in range(4):
        for _e in (0, 1):
            NAMES[T(_u, _a, _e)] = "T%d%d%d" % (_u, _a, _e)
for _e in (0, 1):
    for _ep in (0, 1):
        NAMES[C(_e, _ep)] = "C%d%d" % (_e, _ep)
for _i, _n in enumerate(["eps", "0", "1", "00", "01", "10", "11", "000"]):
    NAMES[S(_i)] = "S_" + _n

def transition(self_state, nb):
    """One cell's next state.  nb = (east, north, west, south) neighbour states."""
    if self_state == U:
        for i, n in enumerate(nb):
            if is_T(n):
                _u, _a, e = t_parts(n)
                if e == 1 and _a == OPP[NB_ORDER[i]]:
                    return S_EPS
        return U
    if is_S(self_state):
        bit = 0
        for i, n in enumerate(nb):
            if is_T(n):
                _u, _a, e = t_parts(n)
                if e == 1 and _a == OPP[NB_ORDER[i]]:
                    bit = 1
                    break
        return SENS_TREE[self_state][bit]
    if is_T(self_state):
        u, a, e = t_parts(self_state)
        for i, n in enumerate(nb):                       # kill: opposite class, excited
            if is_T(n):
                nu, na, ne = t_parts(n)
                if nu != u and ne == 1 and na == OPP[NB_ORDER[i]]:
                    return U
        for i, n in enumerate(nb):                       # reception
            d = NB_ORDER[i]
            if is_T(n):
                nu, na, ne = t_parts(n)
                if nu == u and ne == 1 and na == OPP[d] and a != d:
                    return T(u, a, 1)
            elif is_C(n):
                ce, cep = c_parts(n)
                if ce == 1 and a != d:
                    return T(u, a, 1)
        return T(u, a, 0)
    e, ep = c_parts(self_state)                          # confluent
    for i, n in enumerate(nb):
        if is_T(n):
            nu, na, ne = t_parts(n)
            if nu == 1 and ne == 1 and na == OPP[NB_ORDER[i]]:
                return U
    incoming = []
    for i, n in enumerate(nb):
        if is_T(n):
            nu, na, ne = t_parts(n)
            if nu == 0 and na == OPP[NB_ORDER[i]]:
                incoming.append(ne)
    new = 1 if (incoming and all(x == 1 for x in incoming)) else 0
    return C(ep, new)

def neighbour(r, c, d):
    if d == DIR_RIGHT: return (r, c + 1)
    if d == DIR_UP:    return (r - 1, c)
    if d == DIR_LEFT:  return (r, c - 1)
    return (r + 1, c)

class Grid:
    """Plain dict grid.  Row index increases downward; column index increases rightward."""
    def __init__(self, cells=None):
        self.cells = dict(cells or {})
    def get(self, r, c):
        return self.cells.get((r, c), U)
    def set(self, r, c, s):
        if s == U:
            self.cells.pop((r, c), None)
        else:
            self.cells[(r, c)] = s
    def step(self):
        positions = set(self.cells)
        for pos in list(self.cells):
            for d in range(4):
                positions.add(neighbour(pos[0], pos[1], d))
        new = {}
        for pos in positions:
            s = self.cells.get(pos, U)
            nb = tuple(self.cells.get(neighbour(pos[0], pos[1], d), U) for d in NB_ORDER)
            n = transition(s, nb)
            if n != U:
                new[pos] = n
        self.cells = new


def rect(w, h):
    """The loop: clockwise from the confluent at (0,0), each cell pointing at the next."""
    order = []
    for c in range(w): order.append((0, c))
    for r in range(1, h): order.append((r, w - 1))
    for c in range(w - 2, -1, -1): order.append((h - 1, c))
    for r in range(h - 2, 0, -1): order.append((r, 0))
    n = len(order)
    cells = {}
    for i, pos in enumerate(order):
        nxt = order[(i + 1) % n]
        if   nxt[1] - pos[1] == 1:  d = DIR_RIGHT
        elif nxt[1] - pos[1] == -1: d = DIR_LEFT
        elif nxt[0] - pos[0] == 1:  d = DIR_DOWN
        else:                       d = DIR_UP
        cells[pos] = C(0, 0) if i == 0 else T(0, d, 0)
    return cells, order

def build(w, h):
    cells, order = rect(w, h)
    cells[(1, -1)] = T(0, DIR_RIGHT, 0)     # injection cell, one row below the top-left corner
    g = Grid(cells)
    g.set(1, -1, T(0, DIR_RIGHT, 1))        # the pulse: excited for one step, then released
    return g, order

def period(w, h, steps=None, t0=5):
    if steps is None: steps = 4 * (2 * (w + h)) + 40
    g, order = build(w, h)
    states = []
    for t in range(steps):
        states.append(tuple(sorted((k, v) for k, v in g.cells.items() if k != (1, -1))))
        g.step()
    for k in range(1, len(states) - t0):
        if states[t0 + k] == states[t0]:
            return k, states
    return None, states

def trace(w, h):
    g, order = build(w, h)
    per = 2 * (w + h) - 4
    print("State trace, %d x %d.  Columns are loop cells in travel order, index 0 is the" % (w, h))
    print("confluent at (0,0).  Rows are steps.  The last column is the injection cell.")
    print()
    print("index " + " ".join("%-5d" % i for i in range(len(order))))
    print("cell  " + " ".join("%-5s" % ("%d,%d" % p) for p in order))
    print()
    for t in range(per + 2):
        row = [NAMES[g.get(*p)] for p in order]
        inj = NAMES[g.get(1, -1)]
        print("t%-3d  " % t + " ".join("%-5s" % s for s in row) + "  " + inj)
        g.step()
    print()
    print("The confluent's three steps, taken from the same run:")
    g, order = build(w, h)
    prev = None
    for t in range(12):
        s = NAMES[g.get(0, 0)]
        if s != prev:
            print("    t%-3d confluent %s" % (t, s))
            prev = s
        g.step()

def check(w, h, verbose=True):
    per = 2 * (w + h) - 4
    pred = per + 1
    got, _ = period(w, h)
    if verbose:
        print("size        %d x %d" % (w, h))
        print("perimeter   2(%d+%d)-4 = %d cells" % (w, h, per))
        print("predicted   period = perimeter + 1 = %d" % pred)
        print("measured    %s" % got)
        print("result      %s" % ("PASS" if got == pred else "FAIL"))
        print()
    return got == pred

def main(argv):
    if "--sweep" in argv:
        print("size      perimeter   predicted   measured   result")
        ok = True
        for w, h in [(3, 3), (5, 4), (8, 4), (11, 6), (7, 5), (15, 4), (13, 7), (9, 9)]:
            per = 2 * (w + h) - 4
            got, _ = period(w, h)
            good = got == per + 1
            ok = ok and good
            print("%-9s %-11d %-11d %-10s %s" % ("%dx%d" % (w, h), per, per + 1, got,
                                                 "PASS" if good else "FAIL"))
        return 0 if ok else 1
    nums = [a for a in argv[1:] if not a.startswith("-")]
    if len(nums) != 2:
        print(__doc__)
        return 2
    w, h = int(nums[0]), int(nums[1])
    if w < 3 or h < 3:
        print("need w >= 3 and h >= 3 (a smaller loop cannot hold the confluent and a corner)")
        return 2
    if "--trace" in argv:
        trace(w, h)
        print()
    return 0 if check(w, h) else 1

if __name__ == "__main__":
    sys.exit(main(sys.argv))
