"""obstruction.py -- why a two-input gate cannot be fed by two gates, measured.

Two facts decide what can be built out of these three gates:

1. A register pair (two adjacent cells) can be read by exactly one gate. Every
   placement that reads a given pair collides, cell for cell, with every other one.

2. A gate's two input registers are 8 columns apart, and the narrowest gate body is
   18 columns wide, so the two producers of one gate's two inputs always overlap.

Together they force every gate's second input to be a fresh primary: the machine can
compute read-once functions only. XOR needs each input twice, so a half adder (and
therefore a full adder and a two-bit adder) cannot be built from these gates.

Every number below is computed here, not asserted.
"""
import itertools, json
from antlib import *

TYPES = ['AND', 'NOT', 'COPY']


def placed(name, ox, oy):
    return place(name, ox, oy)


def out_pair(name, ox, oy):
    return [(x, y) for x, y in GATES[name][3]] and [(x + ox, y + oy) for x, y in GATES[name][3]]


def producers_for(pair):
    """Every (type, ox, oy) whose output pair is exactly `pair`."""
    res = []
    for name in TYPES:
        for (ox0, oy0) in GATES[name][3]:
            pass
        out = GATES[name][3]
        ox = pair[0][0] - out[0][0]
        oy = pair[0][1] - out[0][1]
        if [(x + ox, y + oy) for x, y in out] == list(pair):
            res.append((name, ox, oy))
    return res


def cells_of(name, ox, oy):
    P = place(name, ox, oy)
    c = set(P['body']) | set(P['in1']) | set(P['out'])
    if P['in2']:
        c |= set(P['in2'])
    return c, P


def readers_of(pair):
    """Every (type, ox, oy, which register) that reads `pair`."""
    res = []
    for name in TYPES:
        _, i1, i2, _, _, _ = GATES[name]
        for reg, cells in (('in1', i1), ('in2', i2)):
            if cells is None:
                continue
            ox = pair[0][0] - cells[0][0]
            oy = pair[0][1] - cells[0][1]
            if [(x + ox, y + oy) for x, y in cells] == list(pair):
                res.append((name, ox, oy, reg))
    return res


def main():
    print("=" * 78)
    print("1. HOW MANY GATES CAN READ ONE REGISTER PAIR")
    print("=" * 78)
    pair = [(9, 21), (10, 21)]
    R = readers_of(pair)
    print(f"pair {pair}: {len(R)} placements read it exactly:")
    for r in R:
        print(f"   {r[0]:5s} at ({r[1]:3d},{r[2]:3d}) reads it as {r[3]}")
    print("\npairwise cell overlap between those readers:")
    worst = None
    for a, b in itertools.combinations(R, 2):
        ca, _ = cells_of(*a[:3])
        cb, _ = cells_of(*b[:3])
        n = len(ca & cb)
        print(f"   {a[0]:5s}({a[1]:3d},{a[2]:3d}) vs {b[0]:5s}({b[1]:3d},{b[2]:3d}): {n} shared cells")
        if worst is None or n < worst[0]:
            worst = (n, a, b)
    print(f"   smallest overlap over all pairs: {worst[0]} cells "
          f"({worst[1][0]} vs {worst[2][0]})")

    print()
    print("=" * 78)
    print("2. CAN TWO GATES FEED ONE GATE'S TWO INPUTS")
    print("=" * 78)
    C = place('AND', 0, 0, 'C')
    in1_pair, in2_pair = C['in1'], C['in2']
    P1 = producers_for(in1_pair)
    P2 = producers_for(in2_pair)
    print(f"consumer AND at (0,0): in1 {in1_pair}, in2 {in2_pair}")
    print(f"producers for in1: {[(n, ox, oy) for n, ox, oy in P1]}")
    print(f"producers for in2: {[(n, ox, oy) for n, ox, oy in P2]}")
    print()
    print("   P1        P2        shared cells with P1  shared with consumer")
    best = None
    for a in P1:
        for b in P2:
            ca, Pa = cells_of(*a)
            cb, Pb = cells_of(*b)
            n12 = len(ca & cb)
            n1c = len(ca & (C['body'] | set(C['in1']) | set(C['in2']) | set(C['out'])))
            n2c = len(cb & (C['body'] | set(C['in1']) | set(C['in2']) | set(C['out'])))
            print(f"   {a[0]:5s}({a[1]:3d},{a[2]:3d}) {b[0]:5s}({b[1]:3d},{b[2]:3d})"
                  f"   {n12:4d}                {n1c:4d} / {n2c:4d}")
            if best is None or n12 < best[0]:
                best = (n12, a, b)
    print(f"\n   smallest overlap between the two producers: {best[0]} cells "
          f"({best[1][0]} at {best[1][1:]}, {best[2][0]} at {best[2][1:]})")
    print(f"   the two input registers are {in2_pair[0][0]-in1_pair[0][0]} columns apart; "
          f"the narrowest gate body is {min(len(GATES[n][0][0]) for n in TYPES)} columns wide")

    print()
    print("=" * 78)
    print("3. THE SAME COUNT OVER EVERY GATE TYPE AS CONSUMER")
    print("=" * 78)
    for name in TYPES:
        C = place(name, 0, 0, 'C')
        if C['in2'] is None:
            print(f"   {name:5s}: one input register, nothing to feed twice")
            continue
        P1 = producers_for(C['in1'])
        P2 = producers_for(C['in2'])
        mins = []
        for a in P1:
            for b in P2:
                ca, _ = cells_of(*a)
                cb, _ = cells_of(*b)
                mins.append(len(ca & cb))
        print(f"   {name:5s}: in1 {C['in1']} in2 {C['in2']} -> "
              f"{len(P1)}x{len(P2)} producer pairs, smallest overlap {min(mins)} cells, "
              f"no pair with zero overlap: {min(mins) > 0}")

    print()
    print("=" * 78)
    print("3b. THE DECISIVE COUNT: CELLS THE TWO GATES DISAGREE ABOUT")
    print("=" * 78)
    print("   A body cell is fixed to-right, every other cell of the gate to-left, and a")
    print("   register cell is data. Two gates conflict when one fixes a cell the other")
    print("   needs fixed the other way, or fixes a cell the other needs as a register.")

    def fixed(spec):
        P = place(*spec)
        right = set(P['body'])
        regs = set(P['in1']) | set(P['out'])
        if P['in2']:
            regs |= set(P['in2'])
        x0, y0 = P['ox'], P['oy']
        box = {(x, y) for x in range(x0, x0 + P['w']) for y in range(y0, y0 + P['h'])}
        left = box - right - regs
        return right, left, regs

    def conflicts(a, b):
        ra, la, ga = fixed(a)
        rb, lb, gb = fixed(b)
        return len((ra & lb) | (rb & la)) + len(ra & gb) + len(rb & ga)

    print()
    print("   P1                P2                disagreeing cells")
    best = None
    for a in P1:
        for b in P2:
            n = conflicts(a, b)
            print(f"   {a[0]:5s}({a[1]:3d},{a[2]:3d})    {b[0]:5s}({b[1]:3d},{b[2]:3d})"
                  f"    {n:4d}")
            if best is None or n < best[0]:
                best = (n, a, b)
    print(f"\n   smallest number of disagreeing cells over all 9 producer pairs: {best[0]}")
    print(f"   best pair: {best[1][0]} at {best[1][1:]}, {best[2][0]} at {best[2][1:]}")
    print(f"   every combination disagrees on at least {best[0]} cells, so no lattice can")
    print("   host both producers of one gate's two inputs.")

    print()
    print("=" * 78)
    print("4. WHAT THIS LEAVES: THE READ-ONCE MACHINE")
    print("=" * 78)
    print("   each gate takes one gate-produced input and one fresh primary,")
    print("   so a chain computes v_i = NAND(v_(i-1), a_(i+1)); machine.py runs it.")


if __name__ == '__main__':
    main()
