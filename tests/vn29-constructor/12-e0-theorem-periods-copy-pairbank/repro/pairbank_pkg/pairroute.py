"""pairroute.py -- can two carriers be routed to one register, and can a bank be built?

Three measurements, all on the real lattice with the real ant.

1. Reachability. For every register cell and arrival heading, is there an ant-legal
   route from outside the lattice to the cell? The route has to end on the cell one
   step behind the heading, so the approach cell is part of the question.

2. A corridor is a parity device. Every cell on it is flipped by a traversal, so a
   second ant walking the same corridor turns the other way at the first cell and never
   arrives. Two carriers therefore need two disjoint corridors.

3. Disjointness. A corridor from the edge of the box to a register inside the machine is
   a staircase, and a staircase blocks: it is corner-connected, so nothing can pass
   between its cells. The first corridor may seal the register off from the outside.

Then the bank: the largest set of registers that can each be served by one corridor at
the same time, run as one sweep, with cells, ants, steps and reads.
"""
import itertools, json
from antlib import *
import multiant as X
import pairlib as L

OUT = []
def say(s=""):
    OUT.append(s); print(s, flush=True)

X0, X1 = L.BOX[0], L.BOX[2]
Y0, Y1 = L.BOX[1], L.BOX[3]
PERIM = []
for x in range(X0 + 2, X1 - 1, 40):
    PERIM += [((x, Y0 + 2), E), ((x, Y1 - 2), W)]
for y in range(Y0 + 2, Y1 - 1, 40):
    PERIM += [((X0 + 2, y), E), ((X1 - 2, y), W)]
# the ant-legal graph splits by (x + y + heading) mod 2, so a start can only reach
# arrivals of its own parity. Both parities have to be offered or a whole class of
# arrival headings looks unreachable when it is only unreachable from odd starts.
for (x, y), d in list(PERIM):
    PERIM.append(((x + 1, y), d))
say_par = sorted({(p[0][0] + p[0][1] + p[1]) % 2 for p in PERIM})


def pool(c, forb, headings):
    """every corridor found to this register, keyed by (start, heading)"""
    out = {}
    for h in headings:
        for s, sh in PERIM:
            st = X.corridor_states(s, c, forb, L.BOX, target_heading=h, start_heading=sh)
            if st is not None:
                out[(s, sh, h)] = st
    return out


def main():
    ch, base = L.base_machine(2, (0, 0, 0))
    bodies, regs = L.bodies_regs(ch)
    tg = L.targets(ch)
    say("=" * 78)
    say("ROUTING TWO CARRIERS TO ONE REGISTER, AND THE REGISTER BANK")
    say("=" * 78)
    say(f"  {len(PERIM)} starting points around the edge of the box {L.BOX}, "
        f"parity classes {say_par}")

    # ---------------------------------------------------------- 1 reachability
    say(""); say("-" * 78)
    say("1. REACHABILITY BY ARRIVAL HEADING")
    say("-" * 78)
    say("  register     headings with a free approach   reachable   routes   shortest")
    pools = {}
    for c, lab in tg:
        free = [h for h in (N, E, S, W) if L.launch(c, h, bodies, regs)]
        p = pool(c, (bodies | regs) - {c}, free)
        pools[c] = p
        heads = sorted({k[2] for k in p}, key=lambda h: DIRNAME[h])
        best = min((len(v) for v in p.values()), default=0)
        say(f"  {str(c):11s}  {','.join(DIRNAME[h] for h in free) or '-':32s} "
            f"{len(p):9d}  {len(heads):7d}  {best}")
    say("")
    n_free = sum(len([h for h in (N, E, S, W) if L.launch(c, h, bodies, regs)]) for c, _ in tg)
    say(f"  (register, heading) pairs with a free approach cell: {n_free} of {4*len(tg)}")
    say(f"  (register, heading, start) routes found: {sum(len(p) for p in pools.values())}")
    say(f"  arrival headings that are actually reachable, summed over registers: "
        f"{sum(len({k[2] for k in p}) for p in pools.values())}")

    # -------------------------------------------------- 2 a corridor is a parity device
    say(""); say("-" * 78)
    say("2. TWO ANTS ON ONE CORRIDOR: THE ROUTE IS A PARITY DEVICE")
    say("-" * 78)
    say("  A traversal flips every cell it visits, and the corridor's states are what turn")
    say("  the ant, so a second ant on the same route reads the flipped corridor.")
    say("")
    say("  register  heading  corridor  ant1 arrived  ant2 arrived  ant2 first wrong cell")
    same_ok = trials = 0
    for c, lab in tg:
        ks = list(pools[c])[:2]
        for k in ks:
            s, sh, h = k
            st = pools[c][k]
            cells = dict(base)
            cells.update(st)
            cells[c] = False
            a1 = X.Ant('A', s, sh, None, max_steps=len(st) + 50)
            X.run_multi(cells, [a1])
            arr1 = any(r[0] == c for r in a1.reads)
            cells2 = dict(cells)
            for cc, was in a1.flips:
                cells2[cc] = not was
            a2 = X.Ant('B', s, sh, None, max_steps=len(st) + 50)
            X.run_multi(cells2, [a2])
            arr2 = any(r[0] == c for r in a2.reads)
            wrong = '-'
            if not arr2:
                for i, (cell, state, hin) in enumerate(a2.reads):
                    if i < len(a1.reads) and cell == a1.reads[i][0] and state != a1.reads[i][1]:
                        wrong = f"step {i+1} {cell}"
                        break
            same_ok += arr2
            trials += 1
            say(f"  {str(c):9s} {DIRNAME[h]}        {len(st):6d}    {str(arr1):11s}  "
                f"{str(arr2):11s}  {wrong}")
    say("")
    say(f"  a second ant on the same corridor arrived: {same_ok} of {trials}")

    # -------------------------------------------------- 3 two disjoint corridors
    say(""); say("-" * 78)
    say("3. TWO DISJOINT CORRIDORS TO ONE REGISTER")
    say("-" * 78)
    say("  Every route found in part 1 is compared with every other route to the same")
    say("  register; the question is whether any two are cell-disjoint.")
    say("")
    say("  register   routes  disjoint pairs  shortest disjoint pair")
    n_two = 0
    for c, lab in tg:
        ks = list(pools[c])
        best = None
        pairs = 0
        for i in range(len(ks)):
            for j in range(i + 1, len(ks)):
                a, b = pools[c][ks[i]], pools[c][ks[j]]
                if set(a) & set(b):
                    continue
                pairs += 1
                t = len(a) + len(b)
                if best is None or t < best:
                    best = t
        n_two += pairs > 0
        say(f"  {str(c):10s} {len(ks):7d}  {pairs:14d}  {best if best else '-'}")
    say("")
    say(f"  registers with two disjoint corridors: {n_two} of {len(tg)}")

    # -------------------------------------------------- 4 the bank
    say(""); say("-" * 78)
    say("4. THE REGISTER BANK: ONE CARRIER PER REGISTER, DISJOINT ROUTES")
    say("-" * 78)
    say("  Greedy over every (register, start, heading) route, shortest first, each kept")
    say("  only if its corridor touches no corridor already kept. Then one ant per")
    say("  register, run as one sweep.")
    cand = []
    for c, lab in tg:
        for k, st in pools[c].items():
            cand.append((len(st), c, lab, k, st))
    cand.sort(key=lambda t: t[0])
    kept, used = [], set()
    for ln, c, lab, k, st in cand:
        if c in {x[0] for x in kept}:
            continue
        if set(st) & used:
            continue
        kept.append((c, lab, k, st))
        used |= set(st)
    say("")
    say("  register     labels                      heading  corridor  start")
    for c, lab, k, st in kept:
        s, sh, h = k
        say(f"  {str(c):11s}  {', '.join(lab):27s} {DIRNAME[h]}        {len(st):6d}  {s}")
    say("")
    say(f"  registers in the bank: {len(kept)} of {len(tg)}")
    cells = dict(base)
    for c, lab, k, st in kept:
        cells.update(st)
    ants = [X.Ant(f'B{i}', k[0], k[1], None, max_steps=len(st) + 60)
            for i, (c, lab, k, st) in enumerate(kept)]
    X.run_multi(cells, ants)
    ok = esc = 0
    say("")
    say("  register   value held  carrier read  first step free  left the bodies  steps")
    for (c, lab, k, st), a in zip(kept, ants):
        r = L.analyse(a, c, bodies, regs)
        v = int(bool(base.get(c, False)))
        ok += r.get('read') == v
        sf = int(r.get('first_step') is not None
                 and r['first_step'] not in bodies and r['first_step'] not in regs)
        esc += sf
        say(f"  {str(c):10s} {v:11d}  {str(r.get('read','-')):13s} {sf:16d}  "
            f"{str(r.get('left_open')):15s} {r.get('steps')}")
    say("")
    say(f"  bank reads correct: {ok} of {len(kept)}")
    say(f"  carriers whose first step after the turn was free: {esc} of {len(kept)}")
    say("  (a free first step is the static carry verdict; getting away needs a route out,")
    say("   and the register bank has none, which is section 3.)")
    say(f"  bank cost: {len(kept)} ants, {sum(len(k[3]) for k in kept)} corridor cells, "
        f"{sum(a.steps for a in ants)} carrier steps")

    # -------------------------------------------------- 5 the pair bank
    say(""); say("-" * 78)
    say("5. THE PAIR BANK: TWO CARRIERS PER REGISTER")
    say("-" * 78)
    say("  One pair per register, both corridors disjoint from every other corridor in the")
    say("  bank. Ant 1 of every pair steps at tick 0, ant 2 at tick 1.")
    say("")
    pairs = {}
    for c, lab in tg:
        ks = list(pools[c])
        best = None
        for i in range(len(ks)):
            for j in range(i + 1, len(ks)):
                a, b = pools[c][ks[i]], pools[c][ks[j]]
                if set(a) & set(b):
                    continue
                t = len(a) + len(b)
                if best is None or t < best[0]:
                    best = (t, ks[i], ks[j])
        if best:
            pairs[c] = best
    say("  register     two disjoint routes  total cells")
    for c, lab in tg:
        if c in pairs:
            t, k1, k2 = pairs[c]
            say(f"  {str(c):11s}  {DIRNAME[k1[2]]}/{DIRNAME[k2[2]]} from {k1[0]} and {k2[0]}"
                f"      {t}")
        else:
            say(f"  {str(c):11s}  none")
    kept2, used2 = [], set()
    for c, lab in sorted(pairs.items(), key=lambda kv: kv[1][0]):
        t, k1, k2 = lab
        a, b = pools[c][k1], pools[c][k2]
        if (set(a) | set(b)) & used2:
            continue
        kept2.append((c, k1, k2, a, b))
        used2 |= set(a) | set(b)
    say("")
    say(f"  registers in the pair bank: {len(kept2)} of {len(tg)}")
    cells2 = dict(base)
    for c, k1, k2, a, b in kept2:
        cells2.update(a)
        cells2.update(b)
    ants1, ants2 = [], []
    for i, (c, k1, k2, a, b) in enumerate(kept2):
        ants1.append(X.Ant(f'P{i}a', k1[0], k1[1], None, max_steps=len(a) + 60))
        ants2.append(X.Ant(f'P{i}b', k2[0], k2[1], None, max_steps=len(b) + 60))
    allants = ants1 + ants2
    n1 = len(ants1)
    def order(t):
        if t == 0:
            return list(range(n1))
        return list(range(len(allants)))
    X.run_multi(cells2, allants, order=order)
    say("")
    say("  register   value  read1 read2  first steps  identifies  carriers")
    good = ident = 0
    for (c, k1, k2, a, b), x1, x2 in zip(kept2, ants1, ants2):
        r1, r2 = L.analyse(x1, c, bodies, regs), L.analyse(x2, c, bodies, regs)
        v = int(bool(base.get(c, False)))
        sf1 = int(r1.get('first_step') is not None
                  and r1['first_step'] not in bodies and r1['first_step'] not in regs)
        sf2 = int(r2.get('first_step') is not None
                  and r2['first_step'] not in bodies and r2['first_step'] not in regs)
        good += (r1.get('read') == v and r2.get('read') == 1 - v)
        ident += (sf1 + sf2) in (0, 2)
        say(f"  {str(c):10s} {v:6d}  {r1.get('read','-')}     {r2.get('read','-')}     "
            f"({sf1},{sf2})        {'yes' if (sf1+sf2) in (0,2) else 'no ':3s}       {sf1+sf2}")
    say("")
    say(f"  reads correct: {good} of {len(kept2)}")
    say(f"  pair identified the value by carrier count: {ident} of {len(kept2)}")
    say(f"  pair bank cost: {len(allants)} ants, {sum(len(a)+len(b) for c,k1,k2,a,b in kept2)} "
        f"corridor cells, {sum(x.steps for x in allants)} carrier steps")

    say("")
    say("  A corridor is a parity device, so an ant that wanders over another route breaks")
    say("  it. Cells of each pair's own two corridors that a DIFFERENT pair's ant flipped:")
    say("")
    say("  register   own corridor cells  flipped by another pair's ant")
    for i, (c, k1, k2, a, b) in enumerate(kept2):
        own = set(a) | set(b)
        hit = 0
        for j, other in enumerate(allants):
            if j // max(n1, 1) == i:
                continue
            hit += len({cc for cc, _ in other.flips} & own)
        say(f"  {str(c):10s} {len(own):19d}  {hit:32d}")

    say("")
    say("  The same bank with each pair run on its own, all four corridors installed:")
    ok2 = 0
    for (c, k1, k2, a, b) in kept2:
        cells3 = dict(base)
        for _, _, _, aa, bb in kept2:
            cells3.update(aa)
            cells3.update(bb)
        y1 = X.Ant('S1', k1[0], k1[1], None, max_steps=len(a) + 60)
        y2 = X.Ant('S2', k2[0], k2[1], None, max_steps=len(b) + 60)
        X.run_multi(cells3, [y1, y2], order=lambda t: ([0] if t == 0 else [0, 1]))
        r1, r2 = L.analyse(y1, c, bodies, regs), L.analyse(y2, c, bodies, regs)
        v = int(bool(base.get(c, False)))
        good2 = r1.get('read') == v and r2.get('read') == 1 - v
        ok2 += good2
        say(f"    {str(c):10s} value {v}  reads ({r1.get('read','-')},{r2.get('read','-')})"
            f"  {'correct' if good2 else 'wrong'}")
    say(f"  pairs correct when run alone: {ok2} of {len(kept2)}")

    open('pairroute.log', 'w').write("\n".join(OUT) + "\n")


if __name__ == '__main__':
    main()
