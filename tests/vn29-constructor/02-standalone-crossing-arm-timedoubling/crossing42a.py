#!/usr/bin/env python3
"""
crossing42a.py -- von Neumann's crossing organ, Figure 42(a), book page 364.

Standalone: Python 3, standard library only, no other files needed.
Run:  python3 crossing42a.py

What it is
  Figure 42(a) of Burks (1966), "Theory of Self-Reproducing Automata", Part II,
  transcribed cell by cell at 600 dpi from the page image.  An 8 x 8 block,
  rows 1-8 and columns A-H.  Ports: a1 enters at the left of A4, b2 at the top
  of column D, a2 leaves at the bottom of column D, b1 leaves at the right of
  row 5.

What it tests
  A crossing organ exists so that two signals can cross without interacting.
  A pulse put in at a1 must reach b1, and a pulse put in at b2 must reach a2,
  each unchanged, whether or not the other is present.  So the test is not
  "what does it do" but "does each signal survive the other".

  PASS criterion, stated before the run: for each signal, the output train with
  both signals present must equal the output train with that signal alone, and
  must contain at least one pulse.  Both halves matter: a signal that never
  arrives trivially matches itself.

The transition rule
  Part II section 2.8.1, pp. 148-150, Figures 9 (p. 312) and 10 (p. 313).
  States: U; T_uae (u = 0 ordinary, 1 special; a = 0 right, 1 up, 2 left,
  3 down; e = excitation); C_ee' (confluent, two units of delay); and the
  eight sensitized states S_eps, S_0, S_1, S_00, S_01, S_10, S_11, S_000.
  Neighbour order used below is (east, north, west, south).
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

# ------------------------------------------------------------------ Fig 42(a)
# Transcribed at 600 dpi.  Tokens: rt/up/lf/dn ordinary right/up/left/down,
# eu an excited ordinary up, C a quiescent confluent, C10 and C01 confluents
# mid-delay, "." unexcitable (hatched in the figure).
GRID = [
    "C10  dn  rt  rt  C   lf  C10 dn",   # row 1  A..H
    "eu   C01 up  .   .   up  eu  C01",  # row 2
    "rt   rt  C   rt  rt  C   rt  dn",   # row 3
    "C    .   up  C10 dn  up  .   dn",   # row 4
    "dn   .   up  eu  C01 up  .   C",    # row 5
    "rt   rt  C   rt  rt  C   rt  up",   # row 6
    "C10  dn  up  .   .   up  C10 dn",   # row 7
    "eu   C01 up  C   rt  up  eu  C01",  # row 8
]
TOK = {"C10": C(1, 0), "C01": C(0, 1), "C": C(0, 0),
       "rt": T(0, DIR_RIGHT, 0), "up": T(0, DIR_UP, 0),
       "lf": T(0, DIR_LEFT, 0), "dn": T(0, DIR_DOWN, 0),
       "eu": T(0, DIR_UP, 1), ".": U}

def organ():
    cells = {}
    for r, row in enumerate(GRID):
        for c, tok in enumerate(row.split()):
            if TOK[tok] != U:
                cells[(r, c)] = TOK[tok]
    return cells

def excited(s):
    return (is_T(s) and t_parts(s)[2] == 1) or (is_C(s) and c_parts(s)[0] == 1)

STEPS = 40

def run(inject_a1=False, inject_b2=False):
    """Return the two output trains, sampled one per step at the two exit ports."""
    cells = organ()
    if inject_a1:
        cells[(3, -1)] = T(0, DIR_RIGHT, 1)   # ordinary pulse into the confluent at A4
    if inject_b2:
        cells[(-1, 3)] = T(0, DIR_DOWN, 1)    # ordinary pulse into the confluent at D1
    g = Grid(cells)
    b1, a2 = [], []
    for _ in range(STEPS):
        b1.append(excited(g.get(4, 7)))       # H5, the b1 exit
        a2.append(excited(g.get(7, 3)))       # D8, the a2 exit
        g.step()
    return b1, a2

def train(x):
    return "".join("1" if b else "0" for b in x)

def show(g):
    print("    " + " ".join("ABCDEFGH"))
    for r in range(8):
        print("  %d " % (r + 1) + " ".join("%-8s" % NAMES[g.get(r, c)] for c in range(8)))

def main():
    print("Figure 42(a), crossing organ, 8x8, %d live cells, %d steps" % (len(organ()), STEPS))
    print()
    print("the transcription:")
    g = Grid(organ())
    show(g)
    print()

    alone_a1 = run(inject_a1=True)
    alone_b2 = run(inject_b2=True)
    both = run(inject_a1=True, inject_b2=True)
    neither = run()

    print("output trains, one character per step, sampled at the exit ports")
    print("  %-26s b1 (a1 exit): %s" % ("a1 alone", train(alone_a1[0])))
    print("  %-26s a2 (b2 exit): %s" % ("", train(alone_a1[1])))
    print("  %-26s b1 (a1 exit): %s" % ("b2 alone", train(alone_b2[0])))
    print("  %-26s a2 (b2 exit): %s" % ("", train(alone_b2[1])))
    print("  %-26s b1 (a1 exit): %s" % ("both, in antiphase", train(both[0])))
    print("  %-26s a2 (b2 exit): %s" % ("", train(both[1])))
    print("  %-26s b1 (a1 exit): %s" % ("neither (control)", train(neither[0])))
    print("  %-26s a2 (b2 exit): %s" % ("", train(neither[1])))
    print()

    ok_a1 = (both[0] == alone_a1[0]) and ("1" in train(alone_a1[0]))
    ok_b2 = (both[1] == alone_b2[1]) and ("1" in train(alone_b2[1]))
    print("a1 -> b1 : %s  (arrived: %s, unchanged when b2 is also present: %s)"
          % ("PASS" if ok_a1 else "FAIL",
             "yes" if "1" in train(alone_a1[0]) else "no",
             "yes" if both[0] == alone_a1[0] else "no"))
    print("b2 -> a2 : %s  (arrived: %s, unchanged when a1 is also present: %s)"
          % ("PASS" if ok_b2 else "FAIL",
             "yes" if "1" in train(alone_b2[1]) else "no",
             "yes" if both[1] == alone_b2[1] else "no"))
    print()
    print("overall: %s" % ("PASS" if (ok_a1 and ok_b2) else "FAIL"))
    print()
    print("note on the initial state: this figure is drawn mid-operation. The block")
    print("already contains excited cells at t=0 (the C10s and the eu cells above),")
    print("so it is not initially quiescent and no printed resting state exists to")
    print("compare against. The test above is therefore a behavioural one - does each")
    print("signal cross intact - not a frame-for-frame comparison with the book.")

if __name__ == "__main__":
    main()
