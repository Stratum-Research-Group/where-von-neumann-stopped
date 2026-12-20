"""antlib.py -- gate library, corridor router and circuit runner for Langton's ant gates.

Rule (Gajardo-Moreira-Goles naming): a cell in the to-left state turns the ant left,
a cell in the to-right state turns it right; the cell then flips; the ant steps forward.
Cells are stored as a set of to-right cells. Everything else is to-left.

Gate bodies are transcribed from the preprint (Figures 6 and 8) as ASCII, '#' = to-right.
Registers are two adjacent cells; the gate reads the LEFT cell of each input pair and
writes BOTH cells of its output pair.
"""
from collections import deque, Counter

N, E, S, W = 0, 1, 2, 3
STEP = {N: (0, -1), E: (1, 0), S: (0, 1), W: (-1, 0)}
LEFT = {N: W, W: S, S: E, E: N}
RIGHT = {N: E, E: S, S: W, W: N}
DIRNAME = {N: 'N', E: 'E', S: 'S', W: 'W'}

AND = [
    "............................",
    ".....####....####...........",
    "....#.###...#.###...........",
    "....##....#.##....#.........",
    "....#......##.....#.........",
    "####..#.......#..#.........#",
    "......#.......#.#.........#.",
    "......#.......#.#........#..",
    "......#.####..#.#........#..",
    "......#.#..#..#.#........#..",
    ".......#.#.#...#.#.......#..",
    ".....##..##.###..####....#..",
    ".....#.....#.........#...#..",
    ".....#......#......#.#...#..",
    ".....#.......#....#..###.#..",
    ".....#........####......##..",
    ".....###..............#.##..",
    "........#..###########..##..",
    ".........##.................",
    ".........##.................",
    ".........##.................",
    "............................",
]
NOT = [
    "..................",
    "......####........",
    ".....#.###........",
    "....#.#....#......",
    "....##......###...",
    "....#..........#..",
    "####..#......#.#.#",
    ".......#....#..##.",
    "........#..#......",
    ".........##.......",
    ".........##.......",
    ".........##.......",
    "..................",
]
COPY = [
    "......................",
    ".....####.............",
    "....#.###.............",
    "....##....#...........",
    "....#.....#...........",
    "####..#...#..........#",
    "......#...#.........#.",
    "......#..#.........#..",
    "......#.#..........#..",
    "......#.#..........#..",
    ".......#.#.........#..",
    ".....##..##........#..",
    ".....#.....#.......#..",
    ".....#......#......#..",
    ".....#.......#####.#..",
    ".....#............##..",
    ".....###........#.##..",
    "........#..#####..##..",
    ".........##...........",
    ".........##...........",
    ".........##...........",
    "......................",
]

# name -> (rows, in1 pair, in2 pair or None, out pair, entry cell, exit cell)
GATES = {
    'AND':  (AND,  [(8, 0), (9, 0)],  [(16, 0), (17, 0)], [(9, 21), (10, 21)], (0, 5), (27, 5)),
    'NOT':  (NOT,  [(9, 0), (10, 0)], None,               [(9, 12), (10, 12)], (0, 6), (17, 6)),
    'COPY': (COPY, [(8, 0), (9, 0)],  None,               [(9, 21), (10, 21)], (0, 5), (21, 5)),
}


def body_cells(rows, ox=0, oy=0):
    return {(x + ox, y + oy) for y, row in enumerate(rows)
            for x, ch in enumerate(row) if ch == '#'}


def place(name, ox=0, oy=0, tag=None):
    rows, i1, i2, out, entry, exitc = GATES[name]
    w, h = len(rows[0]), len(rows)
    return dict(name=name, tag=tag or name, ox=ox, oy=oy, w=w, h=h, rows=rows,
                body=body_cells(rows, ox, oy),
                in1=[(x + ox, y + oy) for x, y in i1],
                in2=[(x + ox, y + oy) for x, y in i2] if i2 else None,
                out=[(x + ox, y + oy) for x, y in out],
                entry=(entry[0] + ox, entry[1] + oy),
                exit=(exitc[0] + ox, exitc[1] + oy))


def gate_cells(P, bits):
    """Body plus register values. bits = tuple in the order (in1, in2)."""
    c = set(P['body'])
    for reg, b in zip((P['in1'], P['in2']), bits):
        if reg is None:
            continue
        for cell in reg:
            if b:
                c.add(cell)
            else:
                c.discard(cell)
    for cell in P['out']:
        c.discard(cell)          # all output cells start to-left (false)
    return c


def run(cells, start, heading, stop=None, max_steps=200000, box=None):
    """One ant. stop = (cell, heading): stop when at cell with that post-turn heading."""
    c = dict.fromkeys(cells, True)
    x, y = start
    d = heading
    path = [(x, y, d)]
    flips = []
    stop_step = None
    for step in range(1, max_steps + 1):
        st = c.get((x, y), False)
        d = RIGHT[d] if st else LEFT[d]
        c[(x, y)] = not st
        flips.append(((x, y), st))
        if stop is not None and (x, y) == stop[0] and d == stop[1]:
            stop_step = len(flips)
            break
        dx, dy = STEP[d]
        x, y = x + dx, y + dy
        path.append((x, y, d))
        if box and not (box[0] <= x <= box[2] and box[1] <= y <= box[3]):
            break
    return dict(steps=len(flips), path=path, flips=flips, cells=c,
                end=(x, y, d), stop_step=stop_step)


def bfs_corridor(start, target, forbidden, box, retries=12, target_heading=E):
    """Shortest ant-legal path from `start` (cell just past a gate's exit) to `target`
    (the next gate's entry) arriving with target_heading. Every move is a turn, so each
    visited cell's state is fixed by the direction of the turn: right turn -> to-right,
    left turn -> to-left. Returns (corridor cells, path cells) or None."""
    def ok(c):
        return box[0] <= c[0] <= box[2] and box[1] <= c[1] <= box[3] and c not in forbidden
    extra = set()
    for _ in range(retries):
        st0 = (start, E)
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
        if not dup:
            corr = set()
            for i in range(len(path) - 1):
                (x, y), d = path[i]
                nd = path[i + 1][1]
                if nd == (d + 1) % 4:
                    corr.add((x, y))
                else:
                    corr.discard((x, y))
            return corr, set(cells)
        extra |= set(dup)
        forbidden = forbidden | extra
    return None


def gate_free(P, bits=(0,)):
    """Cells a gate's own run visits (its footprint), for forbidding corridors."""
    c = gate_cells(P, bits)
    r = run(c, P['entry'], E, (P['exit'], E), max_steps=40000)
    return {cc for cc, _ in r['flips']}


def assemble(gates, corridors, input_bits, trail_boxes=None):
    """Build the lattice: every body, every corridor, registers set. input_bits maps
    gate index -> tuple of bits for its own input registers (only the first gate's
    usually). Returns the cell set."""
    c = set()
    for P in gates:
        c |= P['body']
    for corr in corridors:
        c |= set(corr)
    for P in gates:
        for cell in P['out']:
            c.discard(cell)
    for i, bits in input_bits.items():
        P = gates[i]
        for reg, b in zip((P['in1'], P['in2']), bits):
            if reg is None:
                continue
            for cell in reg:
                if b:
                    c.add(cell)
                else:
                    c.discard(cell)
    return c


def run_circuit(gates, corridors, input_bits, max_steps=400000):
    """One continuous ant from the first gate's entry to the last gate's exit.
    Returns the run plus the step at which each gate's exit is crossed."""
    c = assemble(gates, corridors, input_bits)
    last = gates[-1]
    r = run(c, gates[0]['entry'], E, (last['exit'], E), max_steps=max_steps)
    # when was each gate's exit crossed?
    exit_steps = {}
    for k, (cell, d) in enumerate(r['flips']):
        for i, P in enumerate(gates):
            if cell == P['exit'] and i not in exit_steps:
                exit_steps[i] = k + 1
    st = dict.fromkeys(c, True)
    for cc, was in r['flips']:
        st[cc] = not was
    reads = {i: tuple(int(bool(st.get(cc, False))) for cc in P['out'])
             for i, P in enumerate(gates)}
    return dict(run=r, exit_steps=exit_steps, reads=reads, state=st,
                completed=r['stop_step'] is not None, cells=len(c))
