"""carry.py -- the carry ant: one value read by a gate and by a carry ant, and a value
handed from one machine to the next so that two machines compose.

The carry-ant-lattice: several ants on one lattice, where a carry ant ferries a value
from a register of one machine to a primary input register of another. The carry ant
reads by stepping on a cell (its turn is the bit) and writes by stepping on a cell an
odd or even number of times.
"""
import itertools
from antlib import *
import machine as M
import multiant as X

OUT = []
def say(s=""):
    OUT.append(s); print(s, flush=True)

BOX1 = (-240, -140, 700, 700)
DX2 = 800


def forbidden_of(chains, keep=()):
    f = set()
    for ch in chains:
        for P in ch.gates:
            f |= P['body']
            for reg in ('in1', 'in2', 'out'):
                if P[reg]:
                    f |= set(P[reg])
    for k in keep:
        f.discard(k)
    return f


def approach(ch1, r, start=(-238, -138)):
    forb = forbidden_of([ch1], keep=(r,) + tuple(c for c in ch1.gates[0]['out']))
    return X.corridor_states(start, r, forb, BOX1, target_heading=2)


def handoff_routes(ch1, ch2, r, d):
    """two routes out of r, one per value of the bit the carry ant just read"""
    keep = (r, d) + tuple(ch1.gates[0]['out']) + tuple(ch2.gates[0]['in1'])
    forb = forbidden_of([ch1, ch2], keep=keep)
    one = X.corridor_states(r, d, forb, BOX1, target_heading=1, start_heading=1)   # s=0 -> left from S -> E
    two = X.corridor_states(r, d, forb, BOX1, target_heading=1, start_heading=3)   # s=1 -> right from S -> W
    return one, two


def loop_route(ch2, d, forb):
    """second visit to d: from the cell the ant reaches after its first visit at d"""
    h = LEFT[1]          # d holds 0 on arrival heading E, so the ant turns left (N)
    nxt = (d[0], d[1] - 1)
    return X.corridor_states(nxt, d, forb, BOX1, target_heading=1, start_heading=h)


def run_row(ch1, ch2, app, one, two, loop, bits):
    a = ch1.ant('A', bits[:3])
    r1 = X.run_multi(ch1.cells(bits[:3]), [a])
    s1 = r1['cells']
    r = ch1.gates[0]['out'][0]
    d = ch2.gates[0]['in1'][0]
    s = bool(s1.get(r, False))            # what the carry ant will read at r
    cells = dict(s1)
    cells.update(app)
    cells.pop(r, None)
    route = one if s == 0 else two
    cells.update(route)
    cells.pop(d, None)
    if s == 1:
        cells.update(loop)
        cells.pop(d, None)
    b = X.Ant('B', (-238, -138), 1, None,
              max_steps=len(app) + len(route) + (len(loop) if s == 1 else 0) + 20)
    r2 = X.run_multi(cells, [b])
    final = r2['cells']
    written = bool(final.get(d, False))
    c = ch2.ant('C', (written,) + bits[3:])
    r3 = X.run_multi(ch2.cells((written,) + bits[3:]), [c])
    return dict(v_and=int(s1.get(r, False)), carried=int(s), written=int(written),
                out=ch2.read(r3['cells'])[0], steps=a.steps + b.steps + c.steps,
                bsteps=b.steps)


def fold(bits):
    v = bits[0]
    for x in bits[1:]:
        v = 1 - (v & x)
    return v


def main():
    ch1 = X.Chain(2)
    ch2 = X.Chain(2, DX2, 0)
    r = ch1.gates[0]['out'][0]
    d = ch2.gates[0]['in1'][0]
    app = approach(ch1, r)
    one, two = handoff_routes(ch1, ch2, r, d)
    forb = forbidden_of([ch1, ch2], keep=(r, d) + tuple(ch1.gates[0]['out']) + tuple(ch2.gates[0]['in1']))
    loop = loop_route(ch2, d, forb)
    say("=" * 78)
    say("THE CARRY ANT: one value, two consumers, and a handoff between machines")
    say("=" * 78)
    say(f"  register read by the gate and by the carry ant: {r}")
    say(f"  destination primary input of machine 2:          {d}")
    say(f"  approach route {len(app)} cells, handoff route s=0 {len(one)} cells, "
        f"s=1 {len(two)} cells, second-visit loop {len(loop) if loop else 'none'} cells")
    say("")
    ok = 0
    tot = 0
    mono = {}
    rows, _, _ = M.truth(4)
    for rw in rows:
        mono[tuple(rw['bits'])] = rw['steps']
    say("  inputs | AND val | carry reads | written | machine2 out | want | total steps | mono k=4")
    for bits in itertools.product([0, 1], repeat=5):
        res = run_row(ch1, ch2, app, one, two, loop, bits)
        want = fold(bits)
        good = res['out'] == want
        ok += good
        tot += 1
        say(f"  {''.join(map(str,bits))}  |    {1-res['carried']}     |      {res['carried']}"
            f"      |    {res['written']}    |      {res['out']}       |  {want}   |"
            f"    {res['steps']:6d}    |  {mono[bits]:6d}")
    say("")
    say(f"  rows correct: {ok}/{tot}")
    say(f"  two chained k=2 machines with a carry ant: {sum(run_row(ch1,ch2,app,one,two,loop,b)['steps'] for b in itertools.product([0,1],repeat=5))} ant-steps over all 32 rows")
    say(f"  one monolithic k=4 machine, same 32 rows:  {sum(mono.values())} ant-steps")
    open('carry.log', 'w').write("\n".join(OUT) + "\n")


if __name__ == '__main__':
    main()
