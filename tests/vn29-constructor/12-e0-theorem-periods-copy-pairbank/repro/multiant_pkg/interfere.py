"""interfere.py -- do two ants on one lattice interfere only where they share a cell?

Part A: two copies of the verified k=2 NAND-fold machine, far apart on one lattice,
        two ants, five interleavings. Does each reproduce the single-ant result exactly?
Part B: one machine, then a probe ant that walks into the trail the first ant left.
        Does the probe read the first ant's write, and is the difference predicted?
Part C: two ants on the same cell in the same tick. What does the tick order decide?
"""
import itertools, random
from antlib import *
import machine as M
import multiant as X

OUT = []
def say(s=""):
    OUT.append(s)
    print(s, flush=True)

K = 2
DX = 400
REF = {}

def single_rows():
    ch = X.Chain(K)
    for bits in itertools.product([0, 1], repeat=K + 1):
        c = ch.cells(bits)
        a = ch.ant('a', bits)
        r = X.run_multi(c, [a])
        REF[bits] = dict(steps=a.steps, read=ch.read(r['cells']), cells=len(c), flips=len(a.flips))
    return REF

def part_a():
    say("=" * 78)
    say("PART A  two machines on one lattice, two ants, five interleavings")
    say("=" * 78)
    A = X.Chain(K)
    B = X.Chain(K, DX, 0)
    orders = [('round robin', X.round_robin(2)), ('A then B', 'burst')]
    # B first, then A
    def b_then_a(t):
        return [1, 0]
    orders.append(('B then A', b_then_a))
    for seed in (7, 11, 23):
        orders.append((f'random seed {seed}', X.random_order(2, seed)))
    say(f"  reference single-ant runs, k={K}: " +
        "  ".join(f"{''.join(map(str,b))}:{REF[b]['steps']}st" for b in sorted(REF)))
    say("")
    say("  bits   single steps  |  two-ant steps per ant / rows matching / ticks")
    bad = 0
    for bits in itertools.product([0, 1], repeat=K + 1):
        row = [f"  {''.join(map(str,bits))}   {REF[bits]['steps']:6d}      |"]
        for name, order in orders:
            if order == 'burst':
                order = X.burst(2)
            cells = dict.fromkeys(A.cells(bits) | B.cells(bits), True)
            a1 = A.ant('A', bits)
            a2 = B.ant('B', bits)
            if isinstance(order, X.burst):
                order = X.round_robin(2)
                cellsA = A.cells(bits)
                r = X.run_multi(cellsA, [a1])
                cells = dict(r['cells']); cells.update(dict.fromkeys(B.cells(bits), True))
                a2 = B.ant('B', bits)
                r2 = X.run_multi(cells, [a2])
                r = dict(cells=r2['cells'], ticks=a1.steps + a2.steps)
            else:
                r = X.run_multi(cells, [a1, a2], order)
            gotA, gotB = A.read(r['cells']), B.read(r['cells'])
            ok = (a1.steps == REF[bits]['steps'] and a2.steps == REF[bits]['steps']
                  and gotA == REF[bits]['read'] and gotB == REF[bits]['read'])
            bad += (not ok)
            row.append(f" {a1.steps}/{a2.steps}{'ok' if ok else 'BAD'}/{r['ticks']}")
        say("".join(row))
    say("")
    say(f"  configurations that failed to reproduce the single-ant result: {bad}")
    # throughput
    st = [REF[b]['steps'] for b in REF]
    say(f"  one machine: mean {sum(st)/len(st):.1f} ant-steps; two machines run as two ants")
    say(f"  take max of the pair instead of the sum: speedup {2.0:.2f}x exactly, because")
    say(f"  disjoint ants never wait on each other. Sequential total for all 8 rows {sum(st)} steps.")
    return bad

def part_b():
    say("")
    say("=" * 78)
    say("PART B  a probe ant walks into the first ant's trail")
    say("=" * 78)
    ch = X.Chain(K)
    bits = (0, 0, 0)
    a = ch.ant('A', bits)
    r = X.run_multi(ch.cells(bits), [a])
    after = r['cells']
    # probe: starts west of the machine, walks east into a cell A wrote
    trail = [c for c, _ in a.flips]
    say(f"  ant A: {a.steps} steps, {len(trail)} distinct cells written, final read {ch.read(after)}")
    say("")
    say("  probe cell (first cell A wrote) | fresh turn | after-A turn | A's state | predicted")
    agree = 0
    checked = 0
    for c in trail[:6] + trail[len(trail)//2:len(trail)//2+6]:
        st_after = bool(after.get(c, False))
        # probe starts on c heading east, one step only: the turn it takes is the bit
        p_fresh = X.Ant('p', c, 1)
        X.run_multi({}, [p_fresh], max_ticks=1)
        p_after = X.Ant('p', c, 1)
        X.run_multi(after, [p_after], max_ticks=1)
        pred = 'right' if st_after else 'left'
        got = 'right' if p_after.reads[0][1] else 'left'
        checked += 1
        agree += (got == pred)
        say(f"  {str(c):14s}  {DIRNAME[p_fresh.d]:11s}  {DIRNAME[p_after.d]:12s}  "
            f"{int(st_after)}         {pred} -> {got}")
    say("")
    say(f"  probes whose turn matched the state ant A left: {agree}/{checked}")
    # a longer probe: does the trail change its whole route?
    p0 = X.Ant('p', (-20, 8), 1, max_steps=200)
    X.run_multi({}, [p0])
    p1 = X.Ant('p', (-20, 8), 1, max_steps=200)
    X.run_multi(after, [p1])
    n = min(len(p0.path), len(p1.path))
    div = next((i for i in range(n) if p0.path[i] != p1.path[i]), None)
    say(f"  free-running probe from (-20,8): 200 steps on empty lattice vs on A's trail")
    say(f"    first divergence at step {div} cell {p0.path[div][0] if div else None}")
    say(f"    fresh ends at {p0.path[-1]}, on trail ends at {p1.path[-1]}"
        f" ({'same' if p0.path[-1] == p1.path[-1] else 'different'})")

def part_c():
    say("")
    say("=" * 78)
    say("PART C  two ants on one cell in the same tick: what the tick order decides")
    say("=" * 78)
    say("  ants are independent walkers and the model has no collision rule, so the only")
    say("  thing that decides the outcome is who is processed first in a tick.")
    for order_name, order in (('A then B', lambda t: [0, 1]), ('B then A', lambda t: [1, 0])):
        cells = {}
        A = X.Ant('A', (0, 0), 1, max_steps=1)
        B = X.Ant('B', (0, 0), 3, max_steps=1)
        X.run_multi(cells, [A, B], order)
        say(f"  {order_name}: A read {int(A.reads[0][1])} turned {DIRNAME[A.d]} -> {A.path[-1]}, "
            f"B read {int(B.reads[0][1])} turned {DIRNAME[B.d]} -> {B.path[-1]}, cell now {int(cells.get((0,0),False))}")
    say("  both orders leave the cell in the same state (two flips) and send the two ants")
    say("  different ways, so the cell's history cannot tell you which happened.")

if __name__ == '__main__':
    single_rows()
    bad = part_a()
    part_b()
    part_c()
    open('interfere.log', 'w').write("\n".join(OUT) + "\n")
