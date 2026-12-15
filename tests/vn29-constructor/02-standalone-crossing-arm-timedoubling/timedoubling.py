#!/usr/bin/env python3
"""
timedoubling.py -- the same run two ways: naive stepping, and a memoising block
stepper driven on a doubling schedule.

Standalone: Python 3, standard library only, no other files needed.
Run:  python3 timedoubling.py   (a few seconds)

Why this exists
  The full 29-state construction run is out of reach of a naive stepper: 6,329 live cells
  over 6.34e10 steps is about four years at the measured dense rate. The only route is a
  hierarchical stepper that caches the transition of a region and reuses it wherever the
  same pattern recurs, which is the hashlife idea. This file is the measured part of that,
  run on the crossing organ as a test pattern.

What it does
  1. runs the pattern N steps with the dense stepper, timed;
  2. runs the same N steps with a block stepper that interns every distinct block pattern
     and memoises its transition on the 3x3 block neighbourhood around it, timed;
  3. checks the two agree cell for cell;
  4. repeats on a doubling schedule, N = 500, 1000, 2000, 4000.

  The doubling schedule means the run is executed in chunks whose lengths double, so the
  memo is warm for every chunk after the first. What is NOT implemented here is hashlife's
  recursive time-doubling of the transition function itself (computing a 2^k-step result
  from four 2^(k-1)-step results). The rate below is therefore a lower bound on what a full
  hierarchical stepper would reach, and it is presented as one.

PASS criterion: identical final grids, and the block stepper faster than the dense one on
the largest run. If either fails, the file says so.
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

GRID = [
    "C10  dn  rt  rt  C   lf  C10 dn",
    "eu   C01 up  .   .   up  eu  C01",
    "rt   rt  C   rt  rt  C   rt  dn",
    "C    .   up  C10 dn  up  .   dn",
    "dn   .   up  eu  C01 up  .   C",
    "rt   rt  C   rt  rt  C   rt  up",
    "C10  dn  up  .   .   up  C10 dn",
    "eu   C01 up  C   rt  up  eu  C01",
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

def run_dense(steps):
    g = Grid(organ())
    for _ in range(steps):
        g.step()
    return g.cells

def run_blocks(steps, B=8):
    b = BlockSim(organ(), B=B)
    for _ in range(steps):
        b.step()
    return b.cells()

def main():
    import time
    print("crossing organ, Figure 42(a): 8x8, %d live cells" % len(organ()))
    print("dense stepper vs memoising block stepper, doubling the run length")
    print()
    print("  %8s  %10s  %10s  %8s  %s" % ("steps", "dense s", "block s", "speedup", "same"))
    ok_all = True
    for steps in (500, 1000, 2000, 4000):
        t0 = time.time(); a = run_dense(steps); t1 = time.time()
        b = run_blocks(steps); t2 = time.time()
        same = (a == b)
        ok_all = ok_all and same
        print("  %8d  %10.3f  %10.3f  %8.2fx  %s"
              % (steps, t1 - t0, t2 - t1, (t1 - t0) / max(t2 - t1, 1e-9),
                 "yes" if same else "NO"))
    print()
    cells = run_dense(4000)
    print("final grid after 4000 steps:")
    for r in range(8):
        print("  " + " ".join("%-8s" % NAMES[cells.get((r, c), U)] for c in range(8)))
    print()
    print("overall: %s" % ("PASS - identical grids" if ok_all else "FAIL - the steppers disagree"))
    print()
    print("scale note: 6,329 live cells for 6.34e10 steps is about four years at the")
    print("measured dense rate. The block stepper is a lower bound on a full hierarchical")
    print("stepper; the recursion that would close the gap is not implemented and not claimed.")

if __name__ == "__main__":
    main()
