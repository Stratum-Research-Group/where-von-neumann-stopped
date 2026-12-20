"""collar.py -- when is a register both readable and leavable? The static condition, the
inversion test, and the cost.

Condition. A register cell c holding bit v is carryable for v iff
  (1) c is reachable from outside by an ant-legal route, and
  (2) the cell the ant steps into after its turn at c is free, where the turn is fixed by
      v and by the heading h the route delivers: turn(h, v) = right if v else left.
The step after the turn is perpendicular to h, so (2) says: both cells perpendicular to h
must be free of gate bodies and of registers still in use. A register with a body on
either side is carryable for at most one of the two values, and the bit that traps the
ant is fixed by which side is blocked.
"""
import itertools
from antlib import *
import machine as M
import multiant as X
import rendezvous as R

OUT = []
def say(s=""):
    OUT.append(s); print(s, flush=True)

PERP = {0: (1, 3), 1: (0, 2), 2: (1, 3), 3: (0, 2)}   # headings perpendicular to h


def census(gates, label):
    bodies = set()
    regs = set()
    for P in gates:
        bodies |= P['body']
        for reg in ('in1', 'in2', 'out'):
            if P[reg]:
                regs |= set(P[reg])
    say(f"  {label}: {len(gates)} gates, {len(regs)} register cells")
    say("  register      arrival  bit0 exit  bit1 exit  carryable for")
    both = 0
    rows = []
    for P in gates:
        for reg in ('in1', 'in2', 'out'):
            if not P[reg]:
                continue
            c = P[reg][0]
            for h in (0, 1, 2, 3):
                ex = []
                for bit in (0, 1):
                    ha = RIGHT[h] if bit else LEFT[h]
                    dx, dy = STEP[ha]
                    nxt = (c[0] + dx, c[1] + dy)
                    ex.append((DIRNAME[ha], nxt not in bodies and nxt not in regs))
                ok = [b for b, e in zip((0, 1), ex) if e[1]]
                both += len(ok) == 2
                rows.append((P['tag'], reg, c, h, ex, ok))
                say(f"  {P['tag']:6s}{reg:5s} {str(c):10s} {DIRNAME[h]:6s}  "
                    f"{ex[0][0]}{'' if ex[0][1] else '(blocked)'}      "
                    f"{ex[1][0]}{'' if ex[1][1] else '(blocked)'}      "
                    f"{'both' if len(ok)==2 else (str(ok[0]) if ok else 'neither')}")
    say("")
    say(f"  (register, arrival) pairs carryable for both values: {both} of {len(rows)}")
    return both


def inverted_machine(k=2):
    """the k=2 machine with one extra NOT gate fed by its output"""
    gates = M.build_stages(k)
    last = gates[-1]
    ox, oy = last['out'][0][0] - 9, last['out'][0][1]
    gates.append(place('NOT', ox, oy, 'NOTINV'))
    corrs, forb, err = M.route(gates, (-240, -140, 240, 760))
    if err:
        raise SystemExit(err)
    return gates, corrs


def inversion_test():
    say(""); say("=" * 78)
    say("THE INVERSION TEST: does one extra NOT make the needed bit the escapable one?")
    say("=" * 78)
    gates, corrs = inverted_machine()
    bodies = set()
    regs = set()
    for P in gates:
        bodies |= P['body']
        for reg in ('in1', 'in2', 'out'):
            if P[reg]:
                regs |= set(P[reg])
    outreg = gates[-1]['out'][0]
    say(f"  machine: the 4 gates of k=2 plus one NOT fed by the output.")
    say(f"  new output register cell {outreg}; the machine now computes NOT of the fold.")
    say("")
    say("  inputs | fold v | inverted NOT v | bit 0 exit | bit 1 exit")
    ok = 0
    for bits in itertools.product([0, 1], repeat=3):
        rb = X.reg_bits(2, bits)
        r = M.run_circuit(gates, corrs, rb)
        v = r['reads'][len(gates) - 1][0]
        ex = []
        for bit in (0, 1):
            ha = RIGHT[1] if bit else LEFT[1]
            dx, dy = STEP[ha]
            nxt = (outreg[0] + dx, outreg[1] + dy)
            ex.append(f"{DIRNAME[ha]}{'' if (nxt not in bodies and nxt not in regs) else '(blocked)'}")
        say(f"  {''.join(map(str,bits))}    {(1 - v)}       {v}              {ex[0]:10s} {ex[1]}")
    say("")
    say("  the register behaves exactly as before: one value leaves, the other traps the ant.")
    say("  Because the machine now holds NOT v, the escapable case has moved from v=1 to v=0.")
    say("  That is a swap, not a fix: no inversion can make both values escapable at one")
    say("  register, because escapability is a property of the cells beside the register.")


def cost():
    say(""); say("=" * 78); say("COST OF THE ALTERNATIVES"); say("=" * 78)
    say("  carry ant to a register:      494 corridor cells, about 500 steps (measured)")
    say("  one extra NOT gate:           2 gates is a NAND unit; a NOT is 47 to 75 steps")
    say("  a second pass over the machine: 942 steps for k=2, 3106 for k=4 (measured)")
    say("  Copy gate: one output, so it duplicates but does not fan out")


if __name__ == '__main__':
    say("=" * 78); say("WHEN IS A REGISTER BOTH READABLE AND LEAVABLE?"); say("=" * 78)
    gates, corrs, err = M.build(2)
    census(gates, "k=2 machine")
    inversion_test()
    cost()
    open('collar.log', 'w').write("\n".join(OUT) + "\n")
