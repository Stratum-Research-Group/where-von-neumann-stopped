"""rendezvous.py -- one ant writes a value, a second ant reads it and carries it away."""
import itertools
from collections import deque
from antlib import *
import machine as M
import multiant as X
import multiant

OUT = []
def say(s=""):
    OUT.append(s); print(s, flush=True)

def part_a():
    say("="*78); say("PART A  arrival order, enumerated exhaustively"); say("="*78)
    say("  A visit always reads the cell and flips it, so the cell's state is the parity of")
    say("  the number of visits it has had. A reader recovers the value the writer left iff")
    say("  it is the writer's immediate successor. Every sequence of 2 to 4 visits:")
    say("")
    say("  visits  states after each visit  reader's read  value the writer left  recovered")
    rows = []
    for L in (2, 3, 4):
        for seq in itertools.product('wr', repeat=L):
            if 'w' not in seq or 'r' not in seq: continue
            cells = {}
            states, reads = [], []
            for who in seq:
                a = X.Ant(who, (0, 0), 1, max_steps=1)
                cells = X.run_multi(cells, [a], max_ticks=1)['cells']
                states.append(int(cells.get((0, 0), False)))
                if who == 'r': reads.append(a.reads[0][1])
            i = seq.index('r') if 'w' not in seq[:seq.index('r')] else None
            j = ''.join(seq).rindex('r')
            wrote_before = states[j-1] if j > 0 else 0
            got = reads[-1]
            ok = (got == wrote_before) and (j > 0) and seq[j-1] == 'w'
            rows.append(ok)
            say(f"  {''.join(seq):6s}  {''.join(map(str,states)):22s}  {int(got):13d}"
                f"  {wrote_before:21d}  {'yes' if ok else 'no'}")
    say("")
    say(f"  recovered exactly when the reader immediately follows its writer: {sum(rows)}/{len(rows)}")
    say("  A read is destructive, and any visit between the write and the read silently")
    say("  complements the value. So a rendezvous needs an arrival schedule, not just a route.")
def part_b():
    say(""); say("="*78); say("PART B  can a second ant reach a value at all?"); say("="*78)
    k = 2
    gates, corrs, err = M.build(k)
    forb = M.forbidden_for(gates)
    for c in corrs:
        forb |= set(c)
    box = (-240, -140, 240, 700)
    targets = []
    for i, P in enumerate(gates):
        for reg in ('in1', 'in2', 'out'):
            if P[reg]:
                targets.append((P['tag'], reg, P[reg][0]))
    reach = 0
    for tag, reg, cell in targets:
        if reg == 'in2' and tag.startswith('AND') and tag != 'AND1':
            pass
        # start one cell outside the target, walk in
        found = None
        for start, d in (((cell[0]-1, cell[1]), 1), ((cell[0]+1, cell[1]), 3),
                         ((cell[0], cell[1]-1), 2), ((cell[0], cell[1]+1), 0)):
            if start in forb or start in P_body(gates):
                continue
            # BFS over free cells from start to a cell adjacent to target
            seen = {start}
            q = deque([(start, 0)])
            while q:
                c, dist = q.popleft()
                if max(abs(c[0]-cell[0]), abs(c[1]-cell[1])) <= 1 and c != cell:
                    found = (start, d, dist)
                    break
                for dx, dy in STEP.values():
                    n = (c[0]+dx, c[1]+dy)
                    if n in seen or n in forb: continue
                    if not (box[0] <= n[0] <= box[2] and box[1] <= n[1] <= box[3]): continue
                    seen.add(n); q.append((n, dist+1))
            if found: break
        reach += bool(found)
        say(f"  {tag:6s} {reg:4s} {str(cell):10s} reachable from outside without crossing a "
            f"gate body or corridor: {'yes' if found else 'no'}")
    say("")
    say(f"  reachable register cells: {reach} of {len(targets)}")

def P_body(gates):
    s = set()
    for P in gates: s |= P['body']
    return s

def carrier_to(ch, state, target, start=None, target_heading=1, box=None):
    """route a carrier from outside to a register cell of a finished machine"""
    forb = set()
    for P in ch.gates:
        forb |= P['body']
        for reg in ('in1', 'in2', 'out'):
            if P[reg]:
                forb |= set(P[reg])
    forb.discard(target)
    box = box or (-240, -140, 240, 700)
    if start is None:
        start = (box[0] + 2, box[1] + 2)
    st = multiant.corridor_states(start, target, forb, box, target_heading)
    return st, start


def part_c():
    say(""); say("="*78)
    say("PART C  a carrier ant reads a register after the machine's pass"); say("="*78)
    say("  The value at AND1's output is consumed by NOT1 inside the machine's pass. A")
    say("  carrier that arrives after the pass reads the cell NOT1 left behind. If the gate")
    say("  read it once, the carrier sees the complement; the machine's own answer is")
    say("  untouched because the carrier comes after it.")
    say("")
    say("  inputs | AND1 value | machine out | carrier read | carrier sees | steps | cells")
    ch = X.Chain(2)
    target = ch.gates[0]['out'][0]
    ok_rows = 0
    for bits in itertools.product([0, 1], repeat=3):
        a = ch.ant('A', bits)
        r = X.run_multi(ch.cells(bits), [a])
        after = r['cells']
        v = bits[0] & bits[1]
        res, start = carrier_to(ch, after, target)
        if res is None:
            say(f"  {bits}  no route")
            continue
        cells = dict(after)
        cells.update(res)
        b = X.Ant('B', start, 1, None, max_steps=len(res) + 6)
        rr = X.run_multi(cells, [b])
        hit = [r for r in b.reads if r[0] == target]
        got = hit[0][1] if hit else None
        arrived = bool(hit)
        ok = arrived and int(got) == (1 - v)
        ok_rows += ok
        say(f"  {''.join(map(str,bits))}    {v}           {ch.read(after)[0]}"
            f"           {int(got) if arrived else 'miss'}            {int(got) if arrived else '-'}"
            f" (={1-v} comp) {b.steps:5d}  {len(res):4d}")
    say("")
    say(f"  rows where the carrier read exactly the complement of the AND value: {ok_rows}/8")
    say("  The complement is deterministic: the gate read the register first. A carrier")
    say("  arriving before the gate would read the value itself, not its complement.")


if __name__ == '__main__':
    part_a(); part_b(); part_c()
    open('rendezvous.log', 'w').write("\n".join(OUT) + "\n")
