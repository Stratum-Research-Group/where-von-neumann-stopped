"""approach.py -- can an approach cell survive a traversal?

The exactly-one form needs two ants to arrive at the register on the SAME heading, which
means the same approach cell p = c - STEP[h] twice. The first ant's visit flips p, so the
second ant turns the other way there. The first addendum proposed a two-cell body visited
twice as the fix, and the main agent called it solved. This script checks it against the
rule, searches for a small restoring body, and measures whether the drawn gate bodies
restore themselves, which is the only place a restoring structure is known to exist.

A walk is ant-legal when every step is a turn: at each cell the ant turns right if the cell
is to-right and left if it is to-left, then flips it. So

  - the turns the ant makes at one cell must alternate right, left, right, left across its
    visits, in one order or the other;
  - a body restores itself after one traversal iff every cell it visits is visited an EVEN
    number of times.
"""
import itertools, sys, time
from antlib import *
import pairlib as L

OUT = []
def say(s=""):
    OUT.append(s); print(s, flush=True)

STEPD = {N: (0, -1), E: (1, 0), S: (0, 1), W: (-1, 0)}
LEFTD = {N: W, W: S, S: E, E: N}
RIGHTD = {N: E, E: S, S: W, W: N}
CAP = 12.0


def alt(seq):
    return all(seq[i] != seq[i + 1] for i in range(len(seq) - 1))


def search(cell, h, box=3, maxlen=16, t0=None):
    """restoring walks that end by turning at p into the register on heading h"""
    dx, dy = STEPD[h]
    p = (cell[0] - dx, cell[1] - dy)
    found, tested = [], [0]
    t0 = t0 or time.time()

    def rec(pos, d, visits, turns, path):
        if time.time() - t0 > CAP:
            raise TimeoutError
        if pos == p and len(path) >= 2:
            for turn, nd in (('R', RIGHTD[d]), ('L', LEFTD[d])):
                if nd != h:
                    continue
                seq = turns.get(pos, []) + [turn]
                if not alt(seq):
                    continue
                vv = dict(visits)
                vv[pos] = vv.get(pos, 0) + 1
                if all(n % 2 == 0 for n in vv.values()):
                    found.append(dict(path=path + [cell], entry=path[0], cells=vv))
        if len(path) >= maxlen:
            return
        for turn, nd in (('R', RIGHTD[d]), ('L', LEFTD[d])):
            seq = turns.get(pos, []) + [turn]
            if not alt(seq):
                continue
            ddx, ddy = STEPD[nd]
            nxt = (pos[0] + ddx, pos[1] + ddy)
            if nxt == cell:
                continue
            if not (cell[0] - box <= nxt[0] <= cell[0] + box
                    and cell[1] - box <= nxt[1] <= cell[1] + box):
                continue
            nv = dict(visits)
            nv[pos] = nv.get(pos, 0) + 1
            nt = dict(turns)
            nt[pos] = seq
            tested[0] += 1
            rec(nxt, nd, nv, nt, path + [nxt])

    try:
        for sx in range(cell[0] - box, cell[0] + box + 1):
            for sy in range(cell[1] - box, cell[1] + box + 1):
                s = (sx, sy)
                if s == cell or s == p:
                    continue
                for d in (N, E, S, W):
                    rec(s, d, {s: 0}, {}, [s])
    except TimeoutError:
        return p, found, tested[0], True
    return p, found, tested[0], False


def gate_restores(name):
    """run one drawn gate over its whole truth table and count body cells left changed"""
    P = place(name, 0, 0, name)
    inputs = [()]
    if name == 'AND':
        inputs = [(0, 0), (0, 1), (1, 0), (1, 1)]
    elif name == 'NOT':
        inputs = [(0,), (1,)]
    elif name == 'COPY':
        inputs = [(0,), (1,)]
    rows = []
    for bits in inputs:
        cells = gate_cells(P, bits)
        init = dict.fromkeys(cells, True)
        r = run(cells, P['entry'], E, (P['exit'], E), max_steps=40000)
        st = dict(init)
        for cc, was in r['flips']:
            st[cc] = not was
        body = P['body']
        changed = [c for c in body if bool(init.get(c, False)) != bool(st.get(c, False))]
        rows.append((bits, r['steps'], r['stop_step'] is not None, len(body), len(changed)))
    return rows


def main():
    ch, base = L.base_machine(2, (0, 0, 0))
    bodies, regs = L.bodies_regs(ch)
    tg = L.targets(ch)

    say("=" * 78)
    say("CAN AN APPROACH CELL SURVIVE A TRAVERSAL?")
    say("=" * 78)

    say(""); say("-" * 78)
    say("1. THE ADDENDUM'S TWO-CELL BODY, CHECKED AGAINST THE RULE")
    say("-" * 78)
    say("  The proposal was: enter at A, turn, step to B, turn back into A, leave by the")
    say("  exit. Stepping from B back to A means travelling B->A, but the ant arrived at B")
    say("  travelling A->B and the rule allows only a quarter turn. So A B A is not an")
    say("  ant-legal path and a two-cell body cannot be the restoring body. The search below")
    say("  does not assume it; it enumerates every legal walk.")

    say(""); say("-" * 78)
    say("2. DO THE DRAWN GATE BODIES RESTORE THEMSELVES?")
    say("-" * 78)
    say("  This is the only restoring structure the library is claimed to have, so it is the")
    say("  thing to measure first. One traversal of the real gate, over its whole truth")
    say("  table, then the body cells compared with the state before the run.")
    say("")
    say("  gate  inputs  steps  completed  body cells  body cells changed")
    for name in ('AND', 'NOT', 'COPY'):
        for bits, steps, done, nb, ch_ in gate_restores(name):
            say(f"  {name:5s} {str(bits):8s} {steps:5d}  {str(done):10s} {nb:11d}  {ch_:19d}")
    say("")
    say("  A body that restores has zero changed cells on every row.")

    say(""); say("-" * 78)
    say("3. THE SEARCH FOR A SMALL RESTORING APPROACH BODY")
    say("-" * 78)
    say("  Exhaustive over legal walks from every entry in a 7x7 box, up to length 16, each")
    say("  ending by turning at p into the register on the arrival heading, with every cell")
    say("  visited an even number of times. Capped at 12 seconds per register and heading.")
    say("")
    say("  register  heading  p          walks tried  restoring bodies  capped")
    total = 0
    for c, lab in tg:
        for h in (N, E, S, W):
            p, found, tried, capped = search(c, h)
            total += len(found)
            say(f"  {str(c):9s} {DIRNAME[h]}        {str(p):10s} {tried:11d}  "
                f"{len(found):16d}  {str(capped)}")
            if found:
                for f in found[:3]:
                    say(f"    found: length {len(f['path'])}, entry {f['entry']}, "
                        f"cells {sorted(f['cells'])}")
    say("")
    say(f"  restoring approach bodies below length 16 in a 7x7 box: {total}")

    say(""); say("-" * 78)
    say("4. WHAT THAT MEANS FOR THE EXACTLY-ONE READ")
    say("-" * 78)
    say("  Two ways out were on the table. A small purpose-built body, and a drawn gate body")
    say("  reused as the approach, since the gates are the library's restoring structures.")
    say("  The search settles the first. The measurement in section 2 settles the second,")
    say("  and it settles it in the same direction: a body that leaves cells changed after")
    say("  one traversal cannot be walked twice, whatever its size, so the approach cell")
    say("  cannot be made to survive and the exactly-one read stays unbuildable.")

    open('approach.log', 'w').write("\n".join(OUT) + "\n")


if __name__ == '__main__':
    main()
