"""multiant.py -- several ants on one shared lattice.

The single-ant rule from antlib is unchanged: read the cell you stand on, turn right
if it is to-right and left if it is to-left, flip it, step forward. With n ants the
lattice is one shared dict of cell states, so ants interact only by writing cells
another ant later reads. There is no collision rule in the model: two ants may stand
on the same cell, and the tick order decides who reads what.
"""
from antlib import STEP, LEFT, RIGHT, place, run
import machine as M


class Ant:
    __slots__ = ('name', 'x', 'y', 'd', 'stop', 'steps', 'path', 'flips', 'reads', 'done', 'max_steps')

    def __init__(self, name, start, heading, stop=None, max_steps=400000):
        self.name = name
        self.x, self.y = start
        self.d = heading
        self.stop = stop
        self.steps = 0
        self.path = [(self.x, self.y, self.d)]
        self.flips = []
        self.reads = []          # (cell, state_read, heading_in)
        self.done = False
        self.max_steps = max_steps

    def step(self, cells):
        if self.done:
            return False
        c = (self.x, self.y)
        s = bool(cells.get(c, False))
        self.reads.append((c, s, self.d))
        self.d = RIGHT[self.d] if s else LEFT[self.d]
        cells[c] = not s
        self.flips.append((c, s))
        self.steps += 1
        if self.stop is not None and c == self.stop[0] and self.d == self.stop[1]:
            self.done = True
            return False
        dx, dy = STEP[self.d]
        self.x += dx
        self.y += dy
        self.path.append((self.x, self.y, self.d))
        if self.steps >= self.max_steps:
            self.done = True
        return True


def round_robin(n):
    return lambda t: list(range(n))


class burst:
    """one ant runs to completion before the next starts"""
    def __init__(self, n):
        self.n = n
        self.i = 0
    def __call__(self, t):
        return [self.i] if self.i < self.n else []
    def advance(self, ants):
        while self.i < self.n and ants[self.i].done:
            self.i += 1


def random_order(n, seed):
    import random
    rng = random.Random(seed)
    def order(t):
        o = list(range(n))
        rng.shuffle(o)
        return o
    return order


def as_dict(cells):
    if isinstance(cells, dict):
        return dict(cells)
    return dict.fromkeys(cells, True)


def run_multi(cells, ants, order=None, max_ticks=2000000):
    cells = as_dict(cells)
    order = order or round_robin(len(ants))
    tick = 0
    while any(not a.done for a in ants) and tick < max_ticks:
        for i in order(tick):
            if i < len(ants):
                ants[i].step(cells)
        tick += 1
        if all(a.done for a in ants):
            break
    return dict(cells=cells, ticks=tick)


def reg_bits(k, bits, gate_offset=0):
    """register bits for a k-stage chain, gate index offset for a shifted copy"""
    rb = {(gate_offset + 0, 'in1'): bits[0], (gate_offset + 0, 'in2'): bits[1]}
    for i in range(1, k):
        rb[(gate_offset + 2 * i, 'in2')] = bits[i + 1]
    return rb


class Chain:
    """a routed k-stage NAND-fold machine, optionally shifted, built once"""

    def __init__(self, k, dx=0, dy=0, clamp=3):
        self.k = k
        self.dx, self.dy = dx, dy
        gates = [place(P['name'], P['ox'] + dx, P['oy'] + dy, P['tag']) for P in M.build_stages(k)]
        box = (-240 + dx, -140 + dy, 240 + dx, 700 + dy)
        corrs, forb, err = M.route(gates, box, clamp)
        if err:
            raise SystemExit(f"chain k={k} dx={dx}: {err}")
        self.gates = gates
        self.corrs = corrs
        self.entry = gates[0]['entry']
        self.exit = gates[-1]['exit']

    def cells(self, bits, regs=None):
        rb = reg_bits(self.k, bits) if regs is None else regs
        c = set()
        for P in self.gates:
            c |= P['body']
        for corr in self.corrs:
            c |= set(corr)
        for P in self.gates:
            for cell in P['out']:
                c.discard(cell)
        for (gi, reg), b in rb.items():
            for cell in self.gates[gi][reg]:
                if b:
                    c.add(cell)
                else:
                    c.discard(cell)
        return c

    def ant(self, name, bits, regs=None):
        return Ant(name, self.entry, 1, (self.exit, 1))

    def read(self, state):
        P = self.gates[-1]
        return tuple(int(bool(state.get(c, False))) for c in P['out'])


def state_of(flips):
    st = {}
    for c, was in flips:
        st[c] = not was
    return st


def corridor_states(start, target, forbidden, box, target_heading=1, retries=12, start_heading=1):
    """BFS an ant-legal route and return {cell: state} for every cell except the target.

    Unlike antlib.bfs_corridor this returns the state each path cell must be in, so the
    route can be installed over a lattice that already has state (a finished machine's
    trail), where merely adding to-right cells would not be enough."""
    from collections import deque, Counter
    extra = set()
    for _ in range(retries):
        def ok(c):
            return (box[0] <= c[0] <= box[2] and box[1] <= c[1] <= box[3]
                    and c not in forbidden and c not in extra)
        st0 = (start, start_heading)
        prev = {st0: None}
        q = deque([st0])
        found = None
        while q:
            st = q.popleft()
            (x, y), d = st
            if (x, y) == target and d == target_heading:
                found = st
                break
            for nd in ((d + 1) % 4, (d - 1) % 4):
                dx, dy = STEP[nd]
                nc = (x + dx, y + dy)
                if nc != target and not ok(nc):
                    continue
                nst = (nc, nd)
                if nst in prev:
                    continue
                prev[nst] = st
                q.append(nst)
        if found is None:
            return None
        path = []
        st = found
        while st is not None:
            path.append(st)
            st = prev[st]
        path.reverse()
        cells = [c for c, _ in path]
        dup = [c for c, n in Counter(cells).items() if n > 1]
        if dup:
            extra |= set(dup)
            continue
        states = {}
        for i in range(len(path) - 1):
            (x, y), d = path[i]
            nd = path[i + 1][1]
            states[(x, y)] = (nd == (d + 1) % 4)
        return states
    return None
