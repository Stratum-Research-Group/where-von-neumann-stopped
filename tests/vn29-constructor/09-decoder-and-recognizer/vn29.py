"""
vn29.py -- von Neumann's 29-state cellular automaton, 1966.

Source of the transition rule: John von Neumann, "Theory of Self-Reproducing
Automata", edited and completed by Arthur W. Burks, University of Illinois
Press, 1966.  Part II, chapter 2 ("A System of 29 States with a General
Transition Rule"), section 2.8.1 "Rigorous description of the states and of
the transition rule", pp. 148-150, together with the verbal restatement in
section 2.8.2, pp. 150-151, and Figures 9 ("The 29 states and their
transition rule", p. 312) and 10 ("Succession of states in the direct
process", p. 313).  Worked examples from section 2.8.3, pp. 152-155.

Nothing here is taken from a secondary summary of the rule.

State encoding (29 states):
    U                       0
    T_ua e    u,a,e in 0/1  1 .. 16     u = class (0 ordinary, 1 special)
                                        a = output direction (0 right,
                                            1 up, 2 left, 3 down)
                                        e = excitation (0 quiescent,
                                            1 excited)
    C_e e'    e,e' in 0/1   17 .. 20    e  = present excitation
                                        e' = next excitation (double delay)
    S_s       s in S.1      21 .. 28    eight sensitized states

The eight sensitized states are the list (S.1) of section 2.8.1, namely
    epsilon, 0, 1, 00, 01, 10, 11, 000
in the order drawn in Figure 10.  List (S.2) of the same section
    0000, 0001, 001, 010, 011, 100, 101, 110, 111
are NOT sensitized states: they are identified with the nine quiescent
states T_000, T_010, T_020, T_030, T_100, T_110, T_120, T_130, C_00 in that
order (list (S.3)), which is exactly the terminal fan of the Figure 10 tree.
"""

# ---------------------------------------------------------------- states
U = 0

DIR_RIGHT, DIR_UP, DIR_LEFT, DIR_DOWN = 0, 1, 2, 3

def T(u, a, e):
    return 1 + 8 * u + 2 * a + e

def C(e, ep):
    return 17 + 2 * e + ep

S_NAMES = ["eps", "0", "1", "00", "01", "10", "11", "000"]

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

# neighbour order used everywhere in this module: (east, north, west, south)
NB_ORDER = (DIR_RIGHT, DIR_UP, DIR_LEFT, DIR_DOWN)   # index i -> direction
OPP = {0: 2, 2: 0, 1: 3, 3: 1}

# Figure 10: successor of each sensitized state on an arriving bit.
# 0 = no excited transmission state directed at the cell, 1 = at least one.
_SENS_TREE = {
    S_EPS: (S_0, S_1),
    S_0:   (S_00, S_01),
    S_1:   (S_10, S_11),
    S_00:  (S_000, T(0, 2, 0)),   # S_001  -> T_020
    S_01:  (T(0, 3, 0), T(1, 0, 0)),   # S_010 -> T_030 ; S_011 -> T_100
    S_10:  (T(1, 1, 0), T(1, 2, 0)),   # S_100 -> T_110 ; S_101 -> T_120
    S_11:  (T(1, 3, 0), C(0, 0)),      # S_110 -> T_130 ; S_111 -> C_00
    S_000: (T(0, 0, 0), T(0, 1, 0)),   # S_0000 -> T_000 ; S_0001 -> T_010
}

NAMES = {U: "U"}
for _u in (0, 1):
    for _a in range(4):
        for _e in (0, 1):
            NAMES[T(_u, _a, _e)] = "T%d%d%d" % (_u, _a, _e)
for _e in (0, 1):
    for _ep in (0, 1):
        NAMES[C(_e, _ep)] = "C%d%d" % (_e, _ep)
for _i, _n in enumerate(S_NAMES):
    NAMES[S(_i)] = "S_" + _n


def transition(self_state, nb):
    """One cell's next state.

    nb = (east, north, west, south) neighbour states, matching NB_ORDER.
    This is the whole of section 2.8.1 / Figure 9, written out case by case.
    """
    # ---- unexcitable state -------------------------------------------
    if self_state == U:
        # (T.3): a U cell with any excited transmission state directed at it
        # becomes S_epsilon (the first edge of the Figure 10 tree).
        for i, n in enumerate(nb):
            if is_T(n):
                _u, _a, e = t_parts(n)
                if e == 1 and _a == OPP[NB_ORDER[i]]:
                    return S_EPS
        return U

    # ---- sensitized states -------------------------------------------
    if is_S(self_state):
        # (T.4) / section 2.8.2: S_s -> S_s1 if some excited transmission
        # state (of either class) is directed at the cell, S_s0 otherwise.
        bit = 0
        for i, n in enumerate(nb):
            if is_T(n):
                _u, _a, e = t_parts(n)
                if e == 1 and _a == OPP[NB_ORDER[i]]:
                    bit = 1
                    break
        return _SENS_TREE[self_state][bit]

    # ---- transmission states -----------------------------------------
    if is_T(self_state):
        u, a, e = t_parts(self_state)
        # kill: any excited transmission state of the opposite class directed
        # at this cell transfers it to U; killing dominates reception.
        for i, n in enumerate(nb):
            if is_T(n):
                nu, na, ne = t_parts(n)
                if nu != u and ne == 1 and na == OPP[NB_ORDER[i]]:
                    return U
        # reception: disjunctively from transmission states of the same class
        # directed at this cell (and not itself directed at them), and from
        # excited confluent states that are not in this cell's output
        # direction.
        for i, n in enumerate(nb):
            d = NB_ORDER[i]
            if is_T(n):
                nu, na, ne = t_parts(n)
                if nu == u and ne == 1 and na == OPP[d] and a != d:
                    return T(u, a, 1)
            elif is_C(n):
                # the confluent emits to transmission states "not directed
                # toward it": this cell points at the confluent iff its own
                # output direction is the direction the confluent lies in.
                ce, cep = c_parts(n)
                if ce == 1 and a != d:
                    return T(u, a, 1)
        return T(u, a, 0)

    # ---- confluent states --------------------------------------------
    e, ep = c_parts(self_state)
    # kill by an excited special transmission state directed at the cell
    for i, n in enumerate(nb):
        if is_T(n):
            nu, na, ne = t_parts(n)
            if nu == 1 and ne == 1 and na == OPP[NB_ORDER[i]]:
                return U
    # conjunction: over the ordinary transmission states directed at the
    # cell; excitation needs at least one such neighbour and all of them
    # excited.  Two units of delay, hence C_{e'}{new}.
    incoming = []
    for i, n in enumerate(nb):
        if is_T(n):
            nu, na, ne = t_parts(n)
            if nu == 0 and na == OPP[NB_ORDER[i]]:
                incoming.append(ne)
    new = 1 if (incoming and all(x == 1 for x in incoming)) else 0
    return C(ep, new)


# ---------------------------------------------------------------- dense grid
class Grid:
    """Reference simulator: dense dict of (row, col) -> state, U elsewhere."""

    def __init__(self, cells=None):
        self.cells = dict(cells or {})

    def copy(self):
        return Grid(self.cells)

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


# -------------------------------------------------- memoising block stepper
class BlockSim:
    """Hashlife-style memoising stepper.

    The plane is cut into B x B blocks.  Every distinct block content is
    interned to an integer id, and the transition of a block is memoised on
    the canonical ids of its 3x3 block neighbourhood.  Two neighbourhoods
    that are identical as patterns therefore cost one computation, however
    far apart they sit, and the memo survives across steps.  That is the
    hashlife idea (canonical regions, cached transitions) without its
    time-doubling recursion; see notes.md for what that costs.
    """

    def __init__(self, cells=None, B=8):
        self.B = B
        self.blocks = {}
        self._intern = {}
        self._unintern = []
        self._memo = {}
        self._empty = self.intern(tuple([U] * (B * B)))
        self.hits = 0
        self.misses = 0
        for (r, c), s in (cells or {}).items():
            if s != U:
                self.set(r, c, s)

    def intern(self, tup):
        i = self._intern.get(tup)
        if i is None:
            i = len(self._unintern)
            self._intern[tup] = i
            self._unintern.append(tup)
        return i

    def get(self, r, c):
        B = self.B
        b = self.blocks.get((r // B, c // B))
        if b is None:
            return U
        return self._unintern[b][(r % B) * B + (c % B)]

    def set(self, r, c, s):
        B = self.B
        key = (r // B, c // B)
        old = self.blocks.get(key, self._empty)
        lst = list(self._unintern[old])
        lst[(r % B) * B + (c % B)] = s
        self.blocks[key] = self.intern(tuple(lst))

    def cells(self):
        out = {}
        B = self.B
        for (br, bc), bid in self.blocks.items():
            tup = self._unintern[bid]
            for i, s in enumerate(tup):
                if s != U:
                    out[(br * B + i // B, bc * B + i % B)] = s
        return out

    def _block_window(self, br, bc):
        B = self.B
        ids = []
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                ids.append(self.blocks.get((br + dr, bc + dc), self._empty))
        return tuple(ids)

    def _compute(self, ids):
        """Simulate one step of the 3B x 3B region, return centre block id."""
        B = self.B
        W = 3 * B
        grid = [[U] * (W + 2) for _ in range(W + 2)]
        for k, bid in enumerate(ids):
            br, bc = divmod(k, 3)
            tup = self._unintern[bid]
            for i, s in enumerate(tup):
                if s:
                    grid[br * B + i // B + 1][bc * B + i % B + 1] = s
        out = [U] * (B * B)
        for r in range(B):
            for c in range(B):
                rr, cc = r + B + 1, c + B + 1
                nb = (grid[rr][cc + 1], grid[rr - 1][cc],
                      grid[rr][cc - 1], grid[rr + 1][cc])
                out[r * B + c] = transition(grid[rr][cc], nb)
        return self.intern(tuple(out))

    def step(self):
        B = self.B
        if not self.blocks:
            return self
        brs = [k[0] for k in self.blocks]
        bcs = [k[1] for k in self.blocks]
        new = {}
        for br in range(min(brs) - 1, max(brs) + 2):
            for bc in range(min(bcs) - 1, max(bcs) + 2):
                key = self._block_window(br, bc)
                got = self._memo.get(key)
                if got is None:
                    self.misses += 1
                    got = self._compute(key)
                    self._memo[key] = got
                else:
                    self.hits += 1
                if got != self._empty:
                    new[(br, bc)] = got
        self.blocks = new
        return self

    def run(self, n):
        for _ in range(n):
            self.step()
        return self

    def to_grid(self):
        return Grid(self.cells())


# ---------------------------------------------------------------- utilities
def from_ascii(rows, legend):
    """legend maps a single character to a state."""
    g = Grid()
    for r, line in enumerate(rows):
        for c, ch in enumerate(line):
            if ch in legend:
                g.set(r, c, legend[ch])
    return g


def to_ascii(g):
    r0, r1, c0, c1 = g.bbox()
    out = []
    for r in range(r0, r1 + 1):
        row = []
        for c in range(c0, c1 + 1):
            s = g.get(r, c)
            row.append(CHAR.get(s, "?"))
        out.append("".join(row))
    return "\n".join(out)


CHAR = {U: "."}
CHAR.update({T(0, 0, 0): ">", T(0, 1, 0): "^", T(0, 2, 0): "<", T(0, 3, 0): "v",
             T(0, 0, 1): "R", T(0, 1, 1): "U", T(0, 2, 1): "L", T(0, 3, 1): "D",
             T(1, 0, 0): ")", T(1, 1, 0): "A", T(1, 2, 0): "(", T(1, 3, 0): "V",
             T(1, 0, 1): "r", T(1, 1, 1): "u", T(1, 2, 1): "l", T(1, 3, 1): "d",
             C(0, 0): "c", C(0, 1): "b", C(1, 0): "a", C(1, 1): "C"})
for _i, _ch in enumerate("e01234567"):
    CHAR[S(_i)] = _ch
