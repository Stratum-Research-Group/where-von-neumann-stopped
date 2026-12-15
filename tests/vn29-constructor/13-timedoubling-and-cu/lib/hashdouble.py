"""hashdouble.py -- a recursive time-doubling stepper for the 29-state rule.

The recursion is the standard quadtree one: a node at level k covers 2^k x 2^k
cells, and res(n) returns the level-(k-1) node that is the centre 2^(k-1) square
of n after 2^(k-2) steps.  A level-k res costs 13 res calls at level k-1 and no
region larger than the node itself is ever materialised, so the working set is
the node's own 4x4 grandchild grid and nothing above it.

Nothing here takes a parent as an argument: res() reads only the node it is
handed.  That is the point of the module -- the two formulations chapter 26
records as blowing up are (a) a window that grows with the number of doublings
and (b) a node that needs its parent for context.  Both are testable
structurally, and td3/t4 test them.
"""
from vn29 import U, transition


class Quadtree(object):
    def __init__(self):
        # id -> (level, a, b, c, d)   for level >= 1
        # id -> state                 for level 0
        self.store = []
        self.index = {}
        self.res_memo = {}
        self.step_memo = {}
        self.res_calls = 0          # res() invocations, memo hits included
        self.res_misses = 0         # res() computations actually done
        self.max_res_calls_per_node = 0
        self.misses_by_level = {}
        self.empty_ids = {}
        self.leaf_ids = {}

    # ---------------------------------------------------------- interning
    def leaf(self, state):
        i = self.leaf_ids.get(state)
        if i is None:
            i = len(self.store)
            self.store.append(("leaf", state))
            self.leaf_ids[state] = i
        return i

    def node(self, level, a, b, c, d):
        key = (level, a, b, c, d)
        i = self.index.get(key)
        if i is None:
            i = len(self.store)
            self.store.append(key)
            self.index[key] = i
        return i

    def empty(self, level):
        i = self.empty_ids.get(level)
        if i is None:
            if level == 0:
                i = self.leaf(U)
            else:
                e = self.empty(level - 1)
                i = self.node(level, e, e, e, e)
            self.empty_ids[level] = i
        return i

    def level(self, nid):
        e = self.store[nid]
        return 0 if e[0] == "leaf" else e[0]

    def parts(self, nid):
        e = self.store[nid]
        if e[0] == "leaf":
            return None
        return e[1], e[2], e[3], e[4]

    # ------------------------------------------------------------ build
    def from_cells(self, cells, level, off_r, off_c):
        """Place cells {(r,c): state} into a level-`level` node whose cell
        (0,0) sits at grid coordinate (off_r, off_c).  Cells outside the node
        are dropped.  Sub-boxes with no live cell collapse to the empty node,
        so the cost is O(live cells * level) and empty padding is free."""
        if not cells:
            return self.empty(level)
        rs = [p[0] for p in cells]
        cs = [p[1] for p in cells]
        bbox = (min(rs) + off_r, max(rs) + off_r, min(cs) + off_c, max(cs) + off_c)
        return self._build(cells, level, 0, 0, off_r, off_c, bbox)

    def _build(self, cells, level, r0, c0, off_r, off_c, bbox):
        br0, br1, bc0, bc1 = bbox
        if (r0 > br1 or r0 + (1 << level) - 1 < br0
                or c0 > bc1 or c0 + (1 << level) - 1 < bc0):
            return self.empty(level)
        if level == 0:
            return self.leaf(cells.get((r0 - off_r, c0 - off_c), U))
        h = 1 << (level - 1)
        return self.node(level,
                         self._build(cells, level - 1, r0, c0, off_r, off_c, bbox),
                         self._build(cells, level - 1, r0, c0 + h, off_r, off_c, bbox),
                         self._build(cells, level - 1, r0 + h, c0, off_r, off_c, bbox),
                         self._build(cells, level - 1, r0 + h, c0 + h, off_r, off_c, bbox))

    # ------------------------------------------------------------ read
    def to_cells(self, nid, r0=0, c0=0, out=None):
        """Cells of node `nid` as {(r,c): state}, node (0,0) at (r0, c0)."""
        if out is None:
            out = {}
        e = self.store[nid]
        if e[0] == "leaf":
            if e[1] != U:
                out[(r0, c0)] = e[1]
            return out
        level = e[0]
        if nid == self.empty(level):
            return out
        h = 1 << (level - 1)
        self.to_cells(e[1], r0, c0, out)
        self.to_cells(e[2], r0, c0 + h, out)
        self.to_cells(e[3], r0 + h, c0, out)
        self.to_cells(e[4], r0 + h, c0 + h, out)
        return out

    # ------------------------------------------------------------ res
    def res(self, nid):
        """Centre 2^(k-1) square of a level-k node after 2^(k-2) steps.

        Returns a level-(k-1) node, or None when k < 2.
        """
        k = self.level(nid)
        if k < 2:
            return None
        got = self.res_memo.get(nid)
        if got is not None:
            return got
        self.res_calls += 1
        self.res_misses += 1
        self.misses_by_level[k] = self.misses_by_level.get(k, 0) + 1
        e = self.store[nid]
        if e[0] == "leaf":
            raise AssertionError("leaf at level >= 2")
        if nid == self.empty(k):
            out = self.empty(k - 1)
            self.res_memo[nid] = out
            return out
        if k == 2:
            out = self._res2(nid)
            self.res_memo[nid] = out
            return out
        a, b, c, d = e[1], e[2], e[3], e[4]
        # grandchild grid, 4 x 4 at level k-2
        g = [[None] * 4 for _ in range(4)]
        for (src, rows, cols) in ((a, (0, 1), (0, 1)), (b, (0, 1), (2, 3)),
                                  (c, (2, 3), (0, 1)), (d, (2, 3), (2, 3))):
            p = self.parts(src)
            g[rows[0]][cols[0]] = p[0]
            g[rows[0]][cols[1]] = p[1]
            g[rows[1]][cols[0]] = p[2]
            g[rows[1]][cols[1]] = p[3]
        calls_before = self.res_calls
        # 9 overlapping level-(k-1) nodes -> their centres after 2^(k-3) steps
        C = [[None] * 3 for _ in range(3)]
        for i in range(3):
            for j in range(3):
                gnode = self.node(k - 1, g[i][j], g[i][j + 1],
                                  g[i + 1][j], g[i + 1][j + 1])
                C[i][j] = self.res(gnode)
        # four level-(k-1) nodes from the 3x3 of centres
        A = self.node(k - 1, C[0][0], C[0][1], C[1][0], C[1][1])
        B = self.node(k - 1, C[0][1], C[0][2], C[1][1], C[1][2])
        D = self.node(k - 1, C[1][0], C[1][1], C[2][0], C[2][1])
        E = self.node(k - 1, C[1][1], C[1][2], C[2][1], C[2][2])
        out = self.node(k - 1, self.res(A), self.res(B), self.res(D), self.res(E))
        n = self.res_calls - calls_before
        if n > self.max_res_calls_per_node:
            self.max_res_calls_per_node = n
        self.res_memo[nid] = out
        return out

    def _res2(self, nid):
        """Level 2 (4x4) -> centre 2x2 after one step."""
        a, b, c, d = self.parts(nid)
        cells = self.to_cells(nid)
        out = []
        for (r, cc) in ((1, 1), (1, 2), (2, 1), (2, 2)):
            nb = (cells.get((r, cc + 1), U), cells.get((r - 1, cc), U),
                  cells.get((r, cc - 1), U), cells.get((r + 1, cc), U))
            out.append(transition(cells.get((r, cc), U), nb))
        return self.node(1, self.leaf(out[0]), self.leaf(out[1]),
                         self.leaf(out[2]), self.leaf(out[3]))

    def center(self, nid):
        """Spatial centre 2^(k-1) square of a level-k node (k >= 2), 0 steps."""
        k = self.level(nid)
        if nid == self.empty(k):
            return self.empty(k - 1)
        a, b, c, d = self.parts(nid)
        return self.node(k - 1,
                         self.parts(a)[3], self.parts(b)[2],
                         self.parts(c)[1], self.parts(d)[0])

    def res_step(self, nid, m):
        """Centre 2^(k-1) square of a level-k node after 2^m steps (k >= m + 2, m >= 0).

        When k == m + 2 this is res(nid). When k > m + 2 (large live boxes or
        boundary light-cone padding), it advances the nine overlapping 2^(k-1)
        subsquares by 2^m steps and extracts their spatial centres without a
        second temporal half-step (9 recursive calls, no parent argument).
        """
        k = self.level(nid)
        if k < m + 2:
            raise ValueError("level %d < m + 2 (%d)" % (k, m + 2))
        if k == m + 2:
            return self.res(nid)
        key = (nid, m)
        got = self.step_memo.get(key)
        if got is not None:
            return got
        if nid == self.empty(k):
            out = self.empty(k - 1)
            self.step_memo[key] = out
            return out
        self.res_calls += 1
        self.res_misses += 1
        self.misses_by_level[k] = self.misses_by_level.get(k, 0) + 1
        e = self.store[nid]
        a, b, c, d = e[1], e[2], e[3], e[4]
        g = [[None] * 4 for _ in range(4)]
        for (src, rows, cols) in ((a, (0, 1), (0, 1)), (b, (0, 1), (2, 3)),
                                  (c, (2, 3), (0, 1)), (d, (2, 3), (2, 3))):
            p = self.parts(src)
            g[rows[0]][cols[0]] = p[0]
            g[rows[0]][cols[1]] = p[1]
            g[rows[1]][cols[0]] = p[2]
            g[rows[1]][cols[1]] = p[3]
        calls_before = self.res_calls
        C = [[None] * 3 for _ in range(3)]
        for i in range(3):
            for j in range(3):
                gnode = self.node(k - 1, g[i][j], g[i][j + 1],
                                  g[i + 1][j], g[i + 1][j + 1])
                C[i][j] = self.res_step(gnode, m)
        A = self.node(k - 1, C[0][0], C[0][1], C[1][0], C[1][1])
        B = self.node(k - 1, C[0][1], C[0][2], C[1][1], C[1][2])
        D = self.node(k - 1, C[1][0], C[1][1], C[2][0], C[2][1])
        E = self.node(k - 1, C[1][1], C[1][2], C[2][1], C[2][2])
        out = self.node(k - 1, self.center(A), self.center(B),
                        self.center(D), self.center(E))
        n = self.res_calls - calls_before
        if n > self.max_res_calls_per_node:
            self.max_res_calls_per_node = n
        self.step_memo[key] = out
        return out

    # ------------------------------------------------------------ advance
    def advance(self, cells, m):
        """Advance `cells` by 2^m steps.  Returns (cells_out, info).

        Sizes the root level K >= m + 2 so the 2^(K-1) centre window holds the
        initial bounding box plus the full 2^m light-cone margin on all four
        sides; empty padding collapses to canonical empty nodes at O(K) cost.
        """
        if m < 0:
            raise ValueError("m must be >= 0")
        if m == 0:
            return self.advance_small(cells), {}
        if not cells:
            return {}, {}
        steps = 1 << m
        rs = [p[0] for p in cells]
        cs = [p[1] for p in cells]
        r0, r1, c0, c1 = min(rs), max(rs), min(cs), max(cs)
        box_r = r1 - r0 + 1
        box_c = c1 - c0 + 1
        need_r = box_r + 2 * steps
        need_c = box_c + 2 * steps
        K = m + 2
        while (1 << (K - 1)) < max(need_r, need_c):
            K += 1
        start = 1 << (K - 2)                 # centre window starts here
        w = 1 << (K - 1)                     # centre window width
        pad_r = (w - box_r) // 2
        pad_c = (w - box_c) // 2
        off_r = start + pad_r - r0
        off_c = start + pad_c - c0
        root = self.from_cells(cells, K, off_r, off_c)
        out_node = self.res_step(root, m)
        # out_node is the centre 2^(K-1) square of the root, i.e. root rows
        # and columns [2^(K-2), 3*2^(K-2))
        raw = self.to_cells(out_node, 0, 0)
        shift_r = off_r - start
        shift_c = off_c - start
        res = {(r - shift_r, c - shift_c): s for (r, c), s in raw.items()}
        info = {"level": K, "res_misses": self.res_misses,
                "distinct_nodes": len(self.store)}
        return res, info

    def advance_steps(self, cells, steps):
        """Advance `cells` by any non-negative integer `steps` via binary decomposition."""
        if steps < 0:
            raise ValueError("steps must be >= 0")
        cur = dict(cells)
        m = 0
        rem = steps
        while rem > 0 and cur:
            if rem & 1:
                cur, _ = self.advance(cur, m)
            rem >>= 1
            m += 1
        return cur, {"res_misses": self.res_misses, "distinct_nodes": len(self.store)}

    def advance_small(self, cells):
        """One dense step, used for m = 0 and for the base cases."""
        if not cells:
            return {}
        rs = [p[0] for p in cells]
        cs = [p[1] for p in cells]
        r0, r1, c0, c1 = min(rs), max(rs), min(cs), max(cs)
        get = lambda r, c: cells.get((r, c), U)
        out = {}
        for r in range(r0 - 1, r1 + 2):
            for c in range(c0 - 1, c1 + 2):
                nb = (get(r, c + 1), get(r - 1, c), get(r, c - 1), get(r + 1, c))
                s = transition(get(r, c), nb)
                if s != U:
                    out[(r, c)] = s
        return out


def advance(cells, steps):
    """Advance by `steps` (power of two, or arbitrary non-negative integer via advance_any)."""
    if steps == 0:
        return dict(cells), {"res_misses": 0, "distinct_nodes": 0}
    m = steps.bit_length() - 1
    t = Quadtree()
    if steps == (1 << m):
        return t.advance(cells, m)
    return t.advance_steps(cells, steps)
