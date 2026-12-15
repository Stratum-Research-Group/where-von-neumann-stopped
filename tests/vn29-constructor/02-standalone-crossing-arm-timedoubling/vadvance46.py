#!/usr/bin/env python3
"""
vadvance46.py -- the constructing arm's vertical advance, Figure 46, book page 367.

Standalone: Python 3, standard library only, no other files needed.
Run:  python3 vadvance46.py   (takes a few seconds; it searches)

What it is
  Figure 46 of Burks (1966), three frames of the arm's head, transcribed at 600 dpi.
  The figure writes each pulse sequence as the string of quiescent states it produces,
  and p. 275 prints the sequence for every single state, so a string decodes by
  substitution: U = 1, right = 10000, up = 10001, left = 1001, down = 1010,
  special right = 1011, special up = 1100, special left = 1101, special down = 1110,
  confluent = 1111.

  Frame (a) is the start:  A1 U, B1 U, A2 special-right, B2 special-right, B3 ordinary-up
  Stage (b) is "U up left down up" into o or o'
  Stage (c) is "U special-right U special-right" into s or s'

  The two strings are two STAGES of one operation, not alternatives. That is forced:
  frame (c) shows three ordinary-up cells, and string (c) can produce only U and
  special-right, so it cannot make an ordinary-up cell at all. Stage (b) must run first.

What it tests
  Whether the two stages in order reproduce frame (c), cell by cell, first at the ports
  the figure labels, then over an exhaustive search of every feed point in a one-cell
  margin around the drawn block.

  PASS criterion per cell: the cell's state after the drive equals the state frame (c)
  prints. Reported per cell, not as a count, because which cell fails is the result.
"""
U = 0
DIR_RIGHT, DIR_UP, DIR_LEFT, DIR_DOWN = 0, 1, 2, 3

def T(u, a, e):
    return 1 + 8 * u + 2 * a + e

def C(e, ep):
    return 17 + 2 * e + ep

def S(i):
    return 21 + i

S_EPS, S_0, S_1, S_00, S_01, S_10, S_11, S_000 = (S(i) for i in range(8))

def is_T(s):
    return 1 <= s <= 16

def is_C(s):
    return 17 <= s <= 20

def is_S(s):
    return 21 <= s <= 28

def t_parts(s):
    v = s - 1
    return (v // 8, (v % 8) // 2, v % 2)

def c_parts(s):
    v = s - 17
    return (v // 2, v % 2)

NB_ORDER = (DIR_RIGHT, DIR_UP, DIR_LEFT, DIR_DOWN)
OPP = {0: 2, 2: 0, 1: 3, 3: 1}

_SENS_TREE = {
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
    """One cell's next state; nb = (east, north, west, south)."""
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
        return _SENS_TREE[self_state][bit]
    if is_T(self_state):
        u, a, e = t_parts(self_state)
        for i, n in enumerate(nb):
            if is_T(n):
                nu, na, ne = t_parts(n)
                if nu != u and ne == 1 and na == OPP[NB_ORDER[i]]:
                    return U
        for i, n in enumerate(nb):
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
    e, ep = c_parts(self_state)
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

class Grid:
    def __init__(self, cells=None):
        self.cells = dict(cells or {})
    def get(self, r, c):
        return self.cells.get((r, c), U)
    def set(self, r, c, s):
        if s == U:
            self.cells.pop((r, c), None)
        else:
            self.cells[(r, c)] = s
    def bbox(self):
        if not self.cells:
            return (0, 0, 0, 0)
        rs = [p[0] for p in self.cells]
        cs = [p[1] for p in self.cells]
        return (min(rs), max(rs), min(cs), max(cs))
    def step(self):
        r0, r1, c0, c1 = self.bbox()
        out = {}
        for r in range(r0 - 1, r1 + 2):
            for c in range(c0 - 1, c1 + 2):
                nb = (self.get(r, c + 1), self.get(r - 1, c),
                      self.get(r, c - 1), self.get(r + 1, c))
                ns = transition(self.get(r, c), nb)
                if ns != U:
                    out[(r, c)] = ns
        self.cells = out
        return self
    def run(self, n):
        for _ in range(n):
            self.step()
        return self


# ---------------------------------------------------------------- Figure 46
R, UP, L, DN = DIR_RIGHT, DIR_UP, DIR_LEFT, DIR_DOWN
COL = {"A": 0, "B": 1}

def cell_of(name):
    return (int(name[1]) - 1, COL[name[0]])

SR, OU, OL, ODN = T(1, R, 0), T(0, UP, 0), T(0, L, 0), T(0, DN, 0)

# frame (a), read cell by cell at 600 dpi
FRAME_A = {"A1": U, "B1": U, "A2": SR, "B2": SR, "B3": OU}
# frame (c), the state the operation must reach
FRAME_C = {"A1": SR, "B1": SR, "A2": OU, "B2": OU, "B3": OU}

TBL = {"U": "1", "right": "10000", "up": "10001", "left": "1001", "down": "1010",
       "sright": "1011", "sup": "1100", "sleft": "1101", "sdown": "1110", "C": "1111"}

def mk(syms):
    return "".join(TBL[s] for s in syms)

STAGE_B = mk(["U", "up", "left", "down", "up"])
STAGE_C = mk(["U", "sright", "U", "sright"])

def build():
    return Grid({cell_of(k): v for k, v in FRAME_A.items() if v != U})

def drive(g, port, on, off, seq, settle=16):
    for bit in seq:
        g.set(port[0], port[1], on if bit == "1" else off)
        g.step()
    for _ in range(settle):
        g.set(port[0], port[1], off)
        g.step()
    return g

def show(g):
    return " | ".join(" ".join("%-6s" % NAMES[g.get(r, c)] for c in range(2)) for r in (0, 1, 2))

def cells_report(g):
    out = []
    n = 0
    for k in ("A1", "B1", "A2", "B2", "B3"):
        got, want = g.get(*cell_of(k)), FRAME_C[k]
        ok = got == want
        n += ok
        out.append("      %s: %-6s want %-6s  %s" % (k, NAMES[got], NAMES[want], "PASS" if ok else "FAIL"))
    return n, out

PORT_STATES = []
for kind, u in (("ordinary", 0), ("special", 1)):
    for dname, d in (("right", R), ("up", UP), ("left", L), ("down", DN)):
        PORT_STATES.append(("%s-%s" % (kind, dname), T(u, d, 1), T(u, d, 0)))

def candidates():
    drawn = set(cell_of(k) for k in FRAME_A)
    return [(r, c) for r in range(-1, 4) for c in range(-1, 3)
            if (r, c) not in drawn
            and any((r + dr, c + dc) in drawn for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)))]

def staged(port_b, st_b, port_c, st_c):
    g = build()
    drive(g, port_b, st_b[0], st_b[1], STAGE_B)
    drive(g, port_c, st_c[0], st_c[1], STAGE_C)
    return g

def main():
    print("Figure 46, vertical advance, two stages driven in order")
    print()
    print("frame (a), the starting state: %s" % show(build()))
    print("frame (c), the target:         %-6s %-6s | %-6s %-6s | %-6s"
          % tuple(NAMES[FRAME_C[k]] for k in ("A1", "B1", "A2", "B2", "B3")))
    print()
    print("stage (b) = %s  into o or o'" % STAGE_B)
    print("stage (c) = %s  into s or s'" % STAGE_C)
    print()

    print("1. at the ports the figure labels: o below A2 at (2,0), s left of A2 at (1,-1)")
    g = staged((2, 0), (OU, T(0, UP, 0)), (1, -1), (SR, T(1, R, 0)))
    n, lines = cells_report(g)
    print("   after the drive: %s" % show(g))
    for l in lines:
        print(l)
    print("   score: %d of 5" % n)
    print()

    print("2. exhaustive search: every feed point in a one-cell margin around the drawn")
    print("   block, every direction, ordinary and special, one feed point per stage")
    cands = candidates()
    best = (0, None)
    for pos_b in cands:
        for nb, ob, fb in PORT_STATES:
            for pos_c in cands:
                for nc, oc, fc in PORT_STATES:
                    g = staged(pos_b, (ob, fb), pos_c, (oc, fc))
                    k, _ = cells_report(g)
                    if k > best[0]:
                        best = (k, (pos_b, nb, pos_c, nc))
    k, info = best
    print("   feed points tried: %d positions x %d port states, per stage, so %d pairs"
          % (len(cands), len(PORT_STATES), (len(cands) * len(PORT_STATES)) ** 2))
    print("   best score: %d of 5" % k)
    if info:
        print("   achieved by: stage (b) into %s at %s, stage (c) into %s at %s"
              % (info[1], info[0], info[3], info[2]))
        g = staged(info[0], dict((n, (o, f)) for n, o, f in PORT_STATES)[info[1]],
                   info[2], dict((n, (o, f)) for n, o, f in PORT_STATES)[info[3]])
        print("   after the drive: %s" % show(g))
        k2, lines = cells_report(g)
        for l in lines:
            print(l)
    print()
    print("overall: %s" % ("PASS" if k == 5 else "PARTIAL - reconstructed, not transcribed"))

if __name__ == "__main__":
    main()
