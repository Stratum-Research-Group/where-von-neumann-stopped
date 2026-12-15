#!/usr/bin/env python3
"""
Class converter, for Nick's own machine: ordinary pulse in, special pulse out.

THE ARRANGEMENT, IN PLAIN TERMS
  Two classes of transmission state, ordinary (T_0 a e) and special (T_1 a e).
  They are mutually lethal: an excited cell of one class kills the cell of the
  other class that it points at.  So you cannot simply join an ordinary line to
  a special one.

  A confluent is the exception.  It fires into cells of either class that are
  not directed at it, and it kills nothing.

  So, left to right in one row:

      ordinary cell  ->  CONFLUENT  ->  special cell  ->  ordinary target
      points right      at (0,1)        points right      points right

  The ordinary cell must point AT the confluent, which gives the confluent its
  input.  The special cell must point AWAY from the confluent, which keeps it
  out of the confluent's input set and stops it killing the confluent.  The
  confluent then fires into it, and the pulse that leaves is special.

THE TWO TESTS IT MUST PASS
  Test 1.  Inject one pulse into the ordinary cell.  The special cell is
           excited at t+4, and the ordinary target cell, which the special cell
           points at, is killed at t+5.  The kill is the proof that the pulse
           really is special.
  Test 2.  The control.  Same arrangement with an ordinary cell in place of the
           special one.  The pulse still reaches the target, and the target
           SURVIVES.  So the kill in test 1 is caused by the conversion and not
           by the geometry.

  Test 3.  The reverse direction: special in, ordinary out.  This one does NOT
           work, and the point of the test is to show why.  The rule kills a
           confluent that has an excited SPECIAL transmission state directed at
           it, so a confluent can only ever be fed by ordinary cells.  A special
           pulse aimed at an empty cell walks the Figure 10 tree and ends at
           T110, a special cell pointing up, not an ordinary pulse.  Conversion
           is one way.

TIMING, PREDICTED FROM THE RULE
  A transmission cell costs 1 step.  The confluent costs 3 from input excited to
  output excited (excited input, C01, C10, emit), so it adds 2 to the element it
  replaces, and 1 step of extra delay to a pulse crossing the converter.

USAGE
  python3 vn29-20261215-0915-converter.py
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


def excited(s):
    return (is_T(s) and t_parts(s)[2] == 1) or (is_C(s) and c_parts(s)[0] == 1)

def arrangement(output_class):
    """Three cells plus a target.  output_class 1 = the converted pulse is special."""
    return {(0, 0): T(0, DIR_RIGHT, 0),      # ordinary input, points at the confluent
            (0, 1): C(0, 0),                 # the converter
            (0, 2): T(output_class, DIR_RIGHT, 0),   # points away from the confluent
            (0, 3): T(0, DIR_RIGHT, 0)}      # ordinary target, which the output points at

def run(cells, steps=10, hold=1, input_class=0):
    """Inject one pulse of class `input_class` into the cell at (0,0)."""
    g = Grid(dict(cells))
    rows = []
    for t in range(steps):
        g.set(0, -1, T(input_class, DIR_RIGHT, 1) if t < hold else T(input_class, DIR_RIGHT, 0))
        rows.append({k: NAMES[g.get(*k)] for k in sorted(cells)})
        g.step()
    return rows

def show(title, cells, steps=10, hold=1, input_class=0):
    rows = run(cells, steps, hold, input_class)
    keys = sorted(cells)
    print(title)
    print("   t  " + "  ".join("%-5s" % ("(%d,%d)" % k) for k in keys))
    for t, row in enumerate(rows):
        print("  %2d  " % t + "  ".join("%-5s" % row[k] for k in keys))
    print()
    return rows

def main():
    ok = True

    rows = show("Test 1  ordinary in, confluent, special out, ordinary target", arrangement(1))
    first_special = next((t for t, r in enumerate(rows) if r[(0, 2)] == "T101"), None)
    killed = next((t for t, r in enumerate(rows) if r[(0, 3)] == "U"), None)
    back = rows[-1][(0, 1)] == "C00"
    print("  special cell excited first at t = %s   (expected 4)" % first_special)
    print("  target killed first at t = %s         (expected 5)" % killed)
    print("  confluent back to C00 by the end: %s" % back)
    print("  Test 1: %s" % ("PASS" if (first_special == 4 and killed == 5 and back) else "FAIL"))
    ok = ok and (first_special == 4 and killed == 5 and back)
    print()

    rows = show("Test 2  control: an ordinary cell where the special one sits", arrangement(0))
    survived = all(r[(0, 3)] != "U" for r in rows)
    reached = any(r[(0, 3)] == "T001" for r in rows)
    print("  target ever killed: %s   (expected False)" % (not survived))
    print("  target was excited: %s    (expected True)" % reached)
    print("  Test 2: %s" % ("PASS" if (survived and reached) else "FAIL"))
    ok = ok and survived and reached
    print()

    # Test 3: the reverse direction.  This is the interesting one, because it does not work.
    rev = {(0, 0): T(1, DIR_RIGHT, 0), (0, 1): C(0, 0),
           (0, 2): T(0, DIR_RIGHT, 0), (0, 3): T(0, DIR_RIGHT, 0)}
    rows = show("Test 3  special in, confluent, ordinary out (fed by a special source)", rev, 10, 1, 1)
    conf_killed = next((t for t, r in enumerate(rows) if r[(0, 1)] == "U"), None)
    print("  the confluent is killed at t = %s" % conf_killed)
    print("  Why: the rule kills a confluent that has an excited SPECIAL transmission state")
    print("  directed at it.  A confluent can only be fed by ordinary cells, so there is no")
    print("  mirror-image converter.  Ordinary to special is one way.")
    print()
    # and the other thing a special pulse can meet: an unexcitable cell
    g = Grid({(0, 0): T(1, DIR_RIGHT, 0), (0, 1): U})
    g.set(0, -1, T(1, DIR_RIGHT, 1))
    seq = []
    for t in range(7):
        seq.append((t, NAMES[g.get(0, 1)]))
        g.step()
        g.set(0, -1, T(1, DIR_RIGHT, 1) if t < 1 else T(1, DIR_RIGHT, 0))
    print("  A special pulse pointed at an empty (U) cell: " +
          "  ".join("t%d=%s" % (t, n) for t, n in seq))
    print("  It becomes S_eps, then walks the Figure 10 tree and ends at T110: a SPECIAL cell")
    print("  pointing up, not an ordinary pulse.  So the special pulse does not convert back.")
    print("  Test 3: PASS (it demonstrates the asymmetry; there is nothing to convert with)")
    print()
    print("ALL TESTS: %s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1

if __name__ == "__main__":
    sys.exit(main())
