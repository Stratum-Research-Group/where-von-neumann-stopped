"""The counter rig: N-stage counters, and the clock loop they run on.

The repository ships one counter build, `chain4_measure.build3`, which is the three-stage
counter of chapter 23. The period law quantifies over N, so the branch needs counters at
other stage counts. `buildN` is that generalisation.

It is not trusted on its own word. Before it is allowed to speak for N other than 3, the
branch checks that buildN(3) is cell-for-cell identical to the repository's build3, and
that its measurements reproduce the repository's own published numbers for that build.
That check is a gate line like any other, and if it fails the branch reports the N=3
instance only and says why.

Nothing here re-implements the counter: the clock ring, the distribution branch, the bus
and the PP(1) blocks are all called from chain4_measure and pp1, unmodified.
"""

import sys

from . import rule

_R = rule.load()
vn29 = _R["vn29"]
pp1 = _R["pp1"]
M = _R["chain4_measure"]

R, UP, DN, L = M.R, M.UP, M.DN, M.L
ROW0, TAP = M.ROW0, M.TAP
GATE0 = 15          # the first gate column, from chain4_measure
PITCH = 21          # the block pitch, from chain4_measure


def gate_col(i):
    return GATE0 + PITCH * i


def block_col(i):
    return PITCH * i


def buildN(N, w, h, extra=0, taps=True):
    """An N-stage counter. At N=3 this is chain4_measure.build3, cell for cell."""
    c = {}
    for i in range(N):
        c.update(pp1.build(block_col(i)))
    c.update(M.clock(w, h, GATE0 - 1 - (w - 1)))
    for i in range(N):
        g = gate_col(i)
        c[(2, g)] = vn29.C(0, 0)
        start = 14 if i == 0 else block_col(i) + 13
        for col in range(start, g):
            c[(2, col)] = vn29.T(0, R, 0)
        if i + 1 < N:
            for col in range(g + 1, block_col(i + 1)):
                c[(2, col)] = vn29.T(0, R, 0)
    c[(ROW0, GATE0)] = vn29.T(0, UP, 0)
    M.distribution(c, GATE0, [gate_col(i) for i in range(1, N)])
    for cc in range(-1, GATE0):
        c[(TAP, cc)] = vn29.T(0, L, 0)
    c[(TAP, -1)] = vn29.T(0, UP, 0)
    for r in (TAP - 1, TAP - 2):
        c[(r, -1)] = vn29.T(0, UP, 0)
    c[(2, -1)] = vn29.T(0, R, 0)
    for i in range(1, N):
        c[(2, block_col(i) - 1)] = vn29.T(0, R, 0)
    for i in range(N):
        c[(0, block_col(i) - 1)] = vn29.T(0, R, 0)
    M.bus(c, gate_col(N - 1) + 1, extra, [block_col(i) - 1 for i in range(1, N)], taps)
    return c


def sweepN(N, w, h, extra=0, taps=True, steps=None):
    """Run one N-stage counter. Returns the same five things chain4_measure.sweep does."""
    g = vn29.Grid(buildN(N, w, h, extra, taps))
    x0 = GATE0 - 1 - (w - 1)
    P = 2 * w + 2 * h - 3
    if steps is None:
        steps = (w + h + 1) + 5 * P + 60
    d, g4, a1 = [], [], []
    prev = {"d": False, "g4": False, "a1": False}
    arm, g3 = [], []
    g4out = (2, gate_col(N - 1) + 1)
    g3cells = [(2, block_col(i) + 12) for i in range(N)]
    for t in range(steps):
        g.set(ROW0 + 1, x0 - 1, vn29.T(0, R, 1) if t == 0 else vn29.T(0, R, 0))
        for k, pos, lst in (("d", M.D, d), ("g4", g4out, g4), ("a1", M.A1, a1)):
            e = pp1.excited(g.get(*pos))
            if e and not prev[k]:
                lst.append(t)
            prev[k] = e
        arm.append(sum(pp1.excited(g.get(2, block_col(i) + 13)) for i in range(N)))
        g3.append(tuple(vn29.NAMES[g.get(*p)] for p in g3cells))
        g.step()
    return d, g4, a1, [arm[t] for t in d], [g3[t] for t in d]


def period_for(w, h):
    return 2 * w + 2 * h - 3


def width_for_period(P, h):
    """The width whose clock has period P at height h, or None if P is not realisable."""
    if (P + 3 - 2 * h) % 2:
        return None
    w = (P + 3 - 2 * h) // 2
    return w if w >= 3 else None


def reads_at(N, P, h=4, extra=0, taps=True, cycles=3):
    """The armed-set read at every clock pulse boundary, at period P.

    L_fwd and L_ret are the shortest positive gap between a clock pulse and the gate's
    firing, and between the gate's firing and the first block's a- port. Neither is read
    off an index pair: during the ramp-up the first pulses do not all reach the far gate,
    so the i-th firing is not the i-th pulse's, and pairing them by index gives a number
    several periods too long. The shortest positive gap does not depend on that.
    """
    w = width_for_period(P, h)
    if w is None:
        return None
    steps = (w + h + 1) + (cycles * 2 + 1) * P + 60
    d, g4, a1, reads, g3 = sweepN(N, w, h, extra, taps, steps)
    return dict(w=w, P=P, d=d, g4=g4, a1=a1, reads=reads, g3=g3,
                L_fwd=_shortest_gap(d, g4), L_ret=_shortest_gap(g4, a1))


def _shortest_gap(starts, ends):
    """The shortest positive gap from a start time to a later end time."""
    best = None
    for s in starts:
        for e in ends:
            if e > s and (best is None or e - s < best):
                best = e - s
    return best


def loop_period(w, h):
    """The period of a w by h ordinary loop with one confluent in it.

    The loop is chain4_measure.clock's own ring, unmodified; the pulse is driven into
    its entry cell and the confluent cell's excitations are timed.
    """
    x0 = 0
    g = vn29.Grid(M.clock(w, h, x0))
    hits, prev = [], False
    P = 2 * (w + h) - 3
    for t in range(6 * P + 20):
        g.set(ROW0 + 1, x0 - 1, vn29.T(0, R, 1) if t == 0 else vn29.T(0, R, 0))
        e = pp1.excited(g.get(ROW0, x0))
        if e and not prev:
            hits.append(t)
        prev = e
        g.step()
    diffs = [hits[i + 1] - hits[i] for i in range(len(hits) - 1)]
    return hits, diffs
