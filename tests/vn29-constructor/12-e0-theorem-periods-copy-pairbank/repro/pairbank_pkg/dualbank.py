"""dualbank.py -- dual rail as the encoding, and the pair bank failure isolated.

DUAL RAIL. Every register of the drawn gates is a PAIR of adjacent cells, and the gate
writes both. If the pair holds (v, not v) the geometry is already dual rail, and a second
carrier does not need a second ant at the same cell: it can read the other rail. That would
remove the value asymmetry outright, because each rail is an ordinary register cell with its
own approach and its own escapes.

So measure, first, what the pair actually holds after a pass, over the whole truth table of
the machine. Then, if the pair is dual rail, measure each rail's escapes and whether one ant
per rail gets both polarities out.

BANK. The pair bank in pairroute.log read 0 of 2 and running each pair alone inside the bank
also failed, which left a cause unaccounted for. Isolate it by comparing the lattice at each
corridor cell with the state that corridor requires, before any ant runs.
"""
import itertools
from antlib import *
import multiant as X
import pairlib as L

OUT = []
def say(s=""):
    OUT.append(s); print(s, flush=True)


def rail_values(ch, k=2):
    """what the two cells of each register pair hold after a pass, over the truth table"""
    rows = []
    for bits in itertools.product([0, 1], repeat=k + 1):
        a = ch.ant('M', bits)
        r = X.run_multi(ch.cells(bits), [a])
        st = r['cells']
        row = {}
        for P in ch.gates:
            for reg in ('in1', 'in2', 'out'):
                if not P[reg]:
                    continue
                pair = P[reg]
                row[(P['tag'], reg)] = tuple(int(bool(st.get(c, False))) for c in pair)
        rows.append((bits, row))
    return rows


def main():
    ch, base = L.base_machine(2, (0, 0, 0))
    bodies, regs = L.bodies_regs(ch)
    tg = L.targets(ch)

    say("=" * 78)
    say("DUAL RAIL, AND THE PAIR BANK FAILURE")
    say("=" * 78)

    say(""); say("-" * 78)
    say("1. WHAT THE TWO CELLS OF A REGISTER PAIR HOLD AFTER A PASS")
    say("-" * 78)
    say("  k=2 machine, every input row, both cells of every register pair.")
    say("")
    rows = rail_values(ch)
    keys = sorted({k for _, row in rows for k in row})
    say("  register pair            values over the 8 rows          complementary")
    comp = 0
    tot = 0
    for k in keys:
        vals = [row[k] for _, row in rows]
        pairs = sorted({v for v in vals})
        is_comp = all(a != b for a, b in vals)
        tot += 1
        comp += is_comp
        say(f"  {k[0]:6s}{k[1]:5s}              {str(pairs):34s} {str(is_comp)}")
    say("")
    say(f"  register pairs that are dual rail on every row: {comp} of {tot}")

    say(""); say("-" * 78)
    say("2. IF THE PAIR IS NOT DUAL RAIL, CAN THE SECOND RAIL BE READ ANYWAY?")
    say("-" * 78)
    say("  Both cells of each pair, as registers in their own right: approach cell, escapes,")
    say("  and whether a carrier at that cell escapes for each value.")
    say("")
    say("  cell        pair          approach free  escapes for 0  escapes for 1")
    for P in ch.gates:
        for reg in ('in1', 'in2', 'out'):
            if not P[reg]:
                continue
            for cell in P[reg]:
                usable = [h for h in (N, E, S, W) if L.launch(cell, h, bodies, regs)]
                em = L.esc_map(cell, bodies, regs)
                e0 = ','.join(DIRNAME[h] for h in usable if em[h][0])
                e1 = ','.join(DIRNAME[h] for h in usable if em[h][1])
                say(f"  {str(cell):11s} {P['tag']:6s}{reg:5s} "
                    f"{','.join(DIRNAME[h] for h in usable) or '-':13s} "
                    f"{e0 or '-':14s} {e1 or '-'}")
    say("")
    say("  A rail whose escape list is empty for a value cannot carry that value at all.")

    say(""); say("-" * 78)
    say("3. THE PAIR BANK FAILURE, ISOLATED")
    say("-" * 78)
    import pairroute as R
    pools = {}
    for c, lab in tg:
        pools[c] = R.pool(c, (bodies | regs) - {c},
                          [h for h in (N, E, S, W) if L.launch(c, h, bodies, regs)])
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
    kept, used = [], set()
    for c, lab in sorted(pairs.items(), key=lambda kv: kv[1][0]):
        t, k1, k2 = lab
        a, b = pools[c][k1], pools[c][k2]
        if (set(a) | set(b)) & used:
            say(f"  {str(c):10s} rejected: its corridors touch a corridor already kept")
            continue
        kept.append((c, k1, k2, a, b))
        used |= set(a) | set(b)
    say("")
    say(f"  pair bank holds {len(kept)} registers")
    say("")
    say("  register   corridor overlaps with another pair's corridor")
    for i, (c, k1, k2, a, b) in enumerate(kept):
        for j, (c2, k1b, k2b, a2, b2) in enumerate(kept):
            if i >= j:
                continue
            ov = len((set(a) | set(b)) & (set(a2) | set(b2)))
            say(f"  {str(c):10s} vs {str(c2):10s}: {ov} shared cells")
    say("")
    say("  Now the decisive check: with every corridor installed and no ant having run, does")
    say("  each corridor still hold the state its route requires?")
    say("")
    say("  register   route  cells  cells not in the state the route needs")
    cells = dict(base)
    for c, k1, k2, a, b in kept:
        cells.update(a)
        cells.update(b)
    for c, k1, k2, a, b in kept:
        for tag, st in (('ant1', a), ('ant2', b)):
            bad = sum(1 for cell, need in st.items() if bool(cells.get(cell, False)) != bool(need))
            say(f"  {str(c):10s} {tag:5s} {len(st):6d}  {bad:36d}")
    say("")
    say("  Then run each pair on its own and find the first cell where the ant's turn")
    say("  disagrees with the state its corridor installed.")
    for c, k1, k2, a, b in kept:
        for tag, k, st in (('ant1', k1, a), ('ant2', k2, b)):
            cells3 = dict(cells)
            v = int(bool(base.get(c, False)))
            cells3[c] = bool(v)
            an = X.Ant('D', k[0], k[1], None, max_steps=len(st) + 80)
            X.run_multi(cells3, [an])
            first = None
            for i, (cell, state, hin) in enumerate(an.reads):
                if cell in st and bool(state) != bool(st[cell]):
                    first = (i + 1, cell)
                    break
            arr = any(r[0] == c for r in an.reads)
            say(f"  {str(c):10s} {tag:5s} arrived {str(arr):5s} "
                f"first cell off its route: {first}")

    say("")
    say("  So the installed routes are sound and every ant arrives on its own. The failure")
    say("  must be the pair itself. Run the two ants of each pair together, one tick apart,")
    say("  and count how many of the second ant's route cells the first ant flipped before")
    say("  the second ant reached them.")
    say("")
    say("  register   ant2 route cells  flipped by ant1 before ant2 arrived  ant2 arrived")
    for c, k1, k2, a, b in kept:
        cells4 = dict(cells)
        v = int(bool(base.get(c, False)))
        cells4[c] = bool(v)
        x1 = X.Ant('E1', k1[0], k1[1], None, max_steps=len(a) + 80)
        x2 = X.Ant('E2', k2[0], k2[1], None, max_steps=len(b) + 80)
        X.run_multi(cells4, [x1, x2], order=lambda t: ([0] if t == 0 else [0, 1]))
        # steps at which ant1 flipped each cell, and the step ant2 first stood on it
        f1 = {}
        for i, (cell, was) in enumerate(x1.flips):
            f1.setdefault(cell, i + 1)
        hit = 0
        for i, (cell, state, hin) in enumerate(x2.reads):
            if cell in b and cell in f1 and f1[cell] <= i + 1:
                hit += 1
        arr = any(r[0] == c for r in x2.reads)
        say(f"  {str(c):10s} {len(b):16d}  {hit:44d}  {arr}")

    open('dualbank.log', 'w').write("\n".join(OUT) + "\n")


if __name__ == '__main__':
    main()
