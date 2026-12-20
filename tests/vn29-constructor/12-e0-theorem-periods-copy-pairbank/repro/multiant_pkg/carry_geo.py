"""carry_geo.py -- why the handoff does not close on the drawn gates: the register a
gate writes is a cul-de-sac for a second ant.

The carry ant can reach a register from outside and read it (rendezvous.py, part C,
8 of 8 rows). It cannot then leave: the ant's turn at the cell is fixed by the bit it
reads, and at a register that sits between two gate bodies both turns point into a body.
So the read works and the carry away does not, at that register.
"""
from antlib import RIGHT, LEFT, STEP, DIRNAME
import multiant as X
import machine as M
import rendezvous as R

OUT = []
def say(s=""):
    OUT.append(s); print(s, flush=True)


def main():
    ch = X.Chain(2)
    forb = R.forbidden_of if hasattr(R, 'forbidden_of') else None
    f = set()
    for P in ch.gates:
        f |= P['body']
        for reg in ('in1', 'in2', 'out'):
            if P[reg]:
                f |= set(P[reg])
    say("=" * 78)
    say("THE REGISTER A GATE WRITES IS A CUL-DE-SAC")
    say("=" * 78)
    say("  gate   register cell  reachable from outside  exit for bit 0  exit for bit 1")
    for P in ch.gates:
        for reg in ('in1', 'in2', 'out'):
            if not P[reg]:
                continue
            cell = P[reg][0]
            keep = set(f)
            keep.discard(cell)
            ok = any(X.corridor_states((-238, -138), cell, keep, (-240, -140, 240, 700),
                                       target_heading=h) is not None for h in (0, 1, 2, 3))
            exits = []
            for bit in (0, 1):
                # best case: arrive with the heading that makes this bit turn to a free cell
                free = []
                for h_in in (0, 1, 2, 3):
                    h_after = RIGHT[h_in] if bit else LEFT[h_in]
                    dx, dy = STEP[h_after]
                    nxt = (cell[0] + dx, cell[1] + dy)
                    if nxt not in f:
                        free.append(DIRNAME[h_after])
                exits.append("/".join(free) if free else "none")
            say(f"  {P['tag']:6s} {str(cell):13s}  {'yes' if ok else 'no':21s}  "
                f"{exits[0]:14s}  {exits[1]}")
    say("")
    say("  A register with no free exit for either value cannot hand a value on. The carry")
    say("  ant can read it and is then trapped between the two gate bodies.")
    open('carry_geo.log', 'w').write("\n".join(OUT) + "\n")


if __name__ == '__main__':
    main()
