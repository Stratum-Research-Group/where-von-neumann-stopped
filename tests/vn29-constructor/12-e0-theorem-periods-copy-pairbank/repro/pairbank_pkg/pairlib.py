"""pairlib.py -- shared machinery for the two-ant register read.

A carry ant arrives at a register cell from a free cell one step behind it, reads the
cell, and either steps out into a free cell or steps into a gate body. The static
condition (addendum 1): at arrival heading h holding bit v the ant turns RIGHT if v
else LEFT, and the step after the turn is perpendicular to h, so v escapes iff that one
cell is free of body and of live registers.

Two ways to put an ant at a register are used here.

  full corridor   X.corridor_states from outside the lattice to the cell (pairroute.py)
  local launch    the ant is placed on the approach cell p = cell - STEP[h] with the
                  heading and cell state that turn it into the cell. That is the exact
                  state an ant is in at the last cell of any corridor, so it isolates
                  the read from the route. pairread.py validates the two against each
                  other on the registers where a corridor exists.

Everything here runs the real ant on the real lattice.
"""
from antlib import *
import machine as M
import multiant as X

BOX = (-60, -40, 90, 160)
STARTS = {1: ((-58, -38), E), 2: ((88, -38), W), 3: ((-58, 158), E), 4: ((88, 158), W)}


def base_machine(k=2, bits=(0, 0, 0)):
    """the k=2 machine, routed, run for one input row; returns the post-pass lattice"""
    ch = X.Chain(k)
    a = ch.ant('M', bits)
    r = X.run_multi(ch.cells(bits), [a])
    return ch, r['cells']


def targets(ch):
    """distinct register cells, each with the (gate, register) labels that use it"""
    labels, order = {}, []
    for P in ch.gates:
        for reg in ('in1', 'in2', 'out'):
            if not P[reg]:
                continue
            c = P[reg][0]
            if c not in labels:
                labels[c] = []
                order.append(c)
            labels[c].append(f"{P['tag']}.{reg}")
    return [(c, labels[c]) for c in order]


def bodies_regs(ch):
    bodies, regs = set(), set()
    for P in ch.gates:
        bodies |= P['body']
        for reg in ('in1', 'in2', 'out'):
            if P[reg]:
                regs |= set(P[reg])
    return bodies, regs


def esc_map(cell, bodies, regs):
    """for each arrival heading, which of the two bits steps into a free cell"""
    em = {}
    for h in (N, E, S, W):
        row = []
        for b in (0, 1):
            ha = RIGHT[h] if b else LEFT[h]
            dx, dy = STEP[ha]
            nxt = (cell[0] + dx, cell[1] + dy)
            row.append(1 if (nxt not in bodies and nxt not in regs) else 0)
        em[h] = row
    return em


def launch(cell, h, bodies, regs):
    """place an ant one step behind `cell` so that its next move enters on heading h.
    p = cell - STEP[h]; at p the ant turns into h, so p must be a to-right cell and the
    ant must arrive at p heading LEFT[h]."""
    dx, dy = STEP[h]
    p = (cell[0] - dx, cell[1] - dy)
    if p in bodies or p in regs:
        return None
    return p, LEFT[h]


def analyse(a, cell, bodies, regs, settle=100):
    """what the ant did at the register"""
    visits = [i for i, r in enumerate(a.reads) if r[0] == cell]
    if not visits:
        return dict(arrived=False, steps=a.steps)
    i = visits[0]
    read = int(a.reads[i][1])
    pos = a.path[i + 1] if i + 1 < len(a.path) else None
    out = dict(arrived=True, read=read, heading_in=a.reads[i][2],
               heading_out=(pos[2] if pos else None),
               first_step=(pos[0], pos[1]) if pos else None,
               revisits=len(visits) - 1, steps=a.steps, left_open=False,
               steps_to_open=None, cells_visited=len({(x, y) for x, y, _ in a.path}),
               end=(a.path[-1][0], a.path[-1][1]))
    if pos is None:
        return out
    j = i + 1
    while j < len(a.path) and ((a.path[j][0], a.path[j][1]) in bodies
                               or (a.path[j][0], a.path[j][1]) in regs):
        j += 1
    if j < len(a.path):
        k = j
        clean = True
        while k < len(a.path) and k < j + settle:
            if (a.path[k][0], a.path[k][1]) in bodies or (a.path[k][0], a.path[k][1]) in regs:
                clean = False
                break
            k += 1
        if clean:
            out['left_open'] = True
            out['steps_to_open'] = j - (i + 1)
    return out


def run_at(cells, p, d, cell, budget, bodies, regs):
    """one carry ant from p heading d; returns the analysis and the ant"""
    a = X.Ant('C', p, d, None, max_steps=budget)
    X.run_multi(cells, [a])
    return analyse(a, cell, bodies, regs), a
