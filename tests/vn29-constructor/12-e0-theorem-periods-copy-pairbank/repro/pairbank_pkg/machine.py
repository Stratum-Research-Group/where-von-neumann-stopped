"""machine.py -- a computing machine built from the verified ant gates.

Architecture: a k-stage accumulator. Stage i is a NAND unit -- the AND gate with a
fresh input on its second register, followed by the NOT gate -- stacked under the
stage above, so the running value flows down the chain through the shared register.

    v1 = NAND(a1, a2)                 stage 1: AND(a1,a2) then NOT
    vi = NAND(v(i-1), a(i+1))         stage i: AND(v, a) then NOT

So k stages take k+1 inputs and compute the NAND fold. One continuous ant enters the
top gate and walks the whole machine in a single pass; the final register holds the
result. Every number printed here comes from running the real ant on the real lattice.
"""
import itertools, json, sys, time
from antlib import *

PITCH = 33          # rows per stage: AND 22 tall, NOT 13 tall, one row shared


def stage_origin(k):
    return (k, PITCH * k)


def build_stages(k):
    gates = []
    for i in range(k):
        ox, oy = stage_origin(i)
        gates.append(place('AND', ox, oy, f'AND{i+1}'))
        gates.append(place('NOT', ox, oy + 21, f'NOT{i+1}'))
    return gates


def forbidden_for(gates):
    f = set()
    for P in gates:
        f |= P['body'] | set(P['in1']) | set(P['out'])
        if P['in2']:
            f |= set(P['in2'])
        f |= gate_free(P, (1, 1) if P['in2'] else (1,))
        f |= gate_free(P, (0, 0) if P['in2'] else (0,))
    return f


def reservations(gates):
    r = {}
    for P in gates:
        r[P['tag']] = {(P['exit'][0] + 1, P['exit'][1]),
                       (P['exit'][0] + 2, P['exit'][1]),
                       (P['entry'][0] - 1, P['entry'][1]),
                       (P['entry'][0] - 2, P['entry'][1])}
    return r


def route(gates, box=(-240, -140, 240, 700), clamp=3, reservations_on=True):
    """Corridor from each gate's exit to the next gate's entry, in visit order.

    Each corridor is confined to rows at or above its own target row, so it must go
    over the top of the stack rather than round the bottom. A corridor that goes round
    the bottom encircles the stage below it, and the next corridor, whose start lies
    inside that ring, then has nowhere to go.
    """
    base = forbidden_for(gates)
    resv = reservations(gates) if reservations_on else {}
    corrs = []
    for i in range(len(gates) - 1):
        a, b = gates[i], gates[i + 1]
        start = (a['exit'][0] + 1, a['exit'][1])
        extra = set()
        for tag, cells in resv.items():
            if tag not in (a['tag'], b['tag']):
                extra |= cells
        cbox = (box[0], box[1], box[2], b['entry'][1] + (clamp if clamp else 10 ** 6))
        res = bfs_corridor(start, b['entry'], base | extra, cbox)
        if res is None:
            return None, None, f"no corridor from {a['tag']} to {b['tag']}"
        corr, path = res
        corrs.append(corr)
        base |= path
    return corrs, base, None


def assemble(gates, corridors, reg_bits):
    """reg_bits maps (gate index, 'in1'/'in2') -> bit."""
    c = set()
    for P in gates:
        c |= P['body']
    for corr in corridors:
        c |= set(corr)
    for P in gates:
        for cell in P['out']:
            c.discard(cell)
    for (gi, reg), b in reg_bits.items():
        cells = gates[gi][reg]
        for cell in cells:
            if b:
                c.add(cell)
            else:
                c.discard(cell)
    return c


def run_circuit(gates, corridors, reg_bits, max_steps=400000):
    c = assemble(gates, corridors, reg_bits)
    last = gates[-1]
    r = run(c, gates[0]['entry'], E, (last['exit'], E), max_steps=max_steps)
    exit_steps, entry_steps = {}, {}
    for k, (cell, d) in enumerate(r['flips']):
        for i, P in enumerate(gates):
            if cell == P['exit'] and i not in exit_steps:
                exit_steps[i] = k + 1
            if cell == P['entry'] and i not in entry_steps:
                entry_steps[i] = k + 1
    st = dict.fromkeys(c, True)
    for cc, was in r['flips']:
        st[cc] = not was
    reads = {i: tuple(int(bool(st.get(cc, False))) for cc in P['out'])
             for i, P in enumerate(gates)}
    init = dict.fromkeys(c, True)
    changed = sum(1 for cell in set(c) | set(st) if bool(init.get(cell, False)) != bool(st.get(cell, False)))
    return dict(run=r, exit_steps=exit_steps, entry_steps=entry_steps, reads=reads, state=st,
                completed=r['stop_step'] is not None, cells=len(c), changed=changed)


def fold(bits):
    v = bits[0]
    for b in bits[1:]:
        v = 1 - (v & b)
    return v


def build(k, box=None, clamp=3, reservations_on=True):
    gates = build_stages(k)
    corrs, forb, err = route(gates, box or (-240, -140, 240, 700), clamp, reservations_on)
    return gates, corrs, err


def truth(k, box=None, clamp=3, reservations_on=True):
    gates, corrs, err = build(k, box, clamp, reservations_on)
    if err:
        raise SystemExit(err)
    rows = []
    for bits in itertools.product([0, 1], repeat=k + 1):
        rb = {(0, 'in1'): bits[0], (0, 'in2'): bits[1]}
        for i in range(1, k):
            rb[(2 * i, 'in2')] = bits[i + 1]
        r = run_circuit(gates, corrs, rb)
        last = len(gates) - 1
        rows.append(dict(bits=list(bits), got=r['reads'][last][0], want=fold(bits),
                         steps=r['run']['steps'], exit_steps=r['exit_steps'],
                         entry_steps=r['entry_steps'],
                         completed=r['completed'], cells=r['cells'], changed=r['changed']))
    return rows, gates, corrs


if __name__ == '__main__':
    k = int(sys.argv[1]) if len(sys.argv) > 1 else 3
    t = time.time()
    rows, gates, corrs = truth(k)
    ok = sum(1 for r in rows if r['got'] == r['want'])
    print(f"machine: {k} stages, {2*k} gates, {len(corrs)} corridors, "
          f"{sum(len(c) for c in corrs)} corridor cells, lattice {rows[0]['cells']} cells")
    for r in rows:
        print(f"  in={tuple(r['bits'])} out={r['got']} want={r['want']} "
              f"{'ok' if r['got']==r['want'] else 'WRONG'} steps={r['steps']}")
    print(f"  {ok}/{len(rows)} rows correct in {time.time()-t:.1f}s")
