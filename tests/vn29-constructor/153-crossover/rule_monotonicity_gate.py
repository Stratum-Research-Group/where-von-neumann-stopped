#!/usr/bin/env python3
"""RULE-MONOTONICITY-GATE: in the 29-state rule, is there any non-destructive inhibition?

Exhaustive over every transmission/confluent cell state (20) and every neighbourhood drawn from
{inert (U / sensitised), the 20 T and C states} on four sides (21^4), and over every way of raising one
neighbour's excitation bit 0 -> 1 (7,408,800 pairs). A pair is a violation if the cell was excited next step
before the raise and is not after it.

Result (18 Dec, `python3 rule_monotonicity_gate.py`, ~30 s): every violation is a kill (the cell becomes U):
  special -> ordinary transmission, special -> confluent, ordinary -> special transmission.
  There is NO case in which an extra excited neighbour makes a surviving cell stop being excited.

Scope, stated so it is not over-read: this concerns the effect of EXCITED neighbours on one cell for one step.
It does not cover (a) suppression by a quiescent confluent input (a confluent is an AND over the ordinary cells
pointing at it, so an unexcited input blocks it, which is how a level source gates a pulse), (b) changes of
direction or of which cells point where, or (c) the U / sensitised construction path, which is destructive anyway.
"""
import itertools
import os
import sys
import time

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "01-stage2-figure-fidelity"))
import vn29

U = vn29.U


def exc(s):
    return (vn29.is_T(s) and vn29.t_parts(s)[2] == 1) or (vn29.is_C(s) and vn29.c_parts(s)[0] == 1)


def raised(s):
    if vn29.is_T(s):
        u, a, e = vn29.t_parts(s)
        return vn29.T(u, a, 1) if e == 0 else None
    if vn29.is_C(s):
        e, ep = vn29.c_parts(s)
        return vn29.C(1, ep) if e == 0 else None
    return None


def main():
    nbs = [U] + list(range(1, 21))
    checked, kills, survivors, kinds = 0, 0, 0, {}
    t0 = time.time()
    for self_s in range(1, 21):
        for nb in itertools.product(nbs, repeat=4):
            base = vn29.transition(self_s, nb)
            if not exc(base):
                # cannot lose excitation it does not have; still count the pair for the total
                pass
            for i, n in enumerate(nb):
                r = raised(n)
                if r is None:
                    continue
                checked += 1
                if not exc(base):
                    continue
                new = vn29.transition(self_s, nb[:i] + (r,) + nb[i + 1:])
                if exc(new):
                    continue
                if new == U:
                    kills += 1
                    key = (vn29.NAMES[self_s][:2], vn29.NAMES[n][:2])
                    kinds[key] = kinds.get(key, 0) + 1
                else:
                    survivors += 1
    print(f"RM-1 checked {checked:,} (neighbourhood, excitation 0->1) pairs in {time.time() - t0:.0f}s")
    print(f"RM-2 excitation lost with the cell destroyed (kill): {kills:,}, by (cell class, raised neighbour class): {sorted(kinds)}")
    assert checked == 7_408_800, f"enumeration changed: {checked}"
    assert survivors == 0, f"found {survivors} non-destructive suppressions"
    assert kills > 0, "no kills found: the check is not seeing the kill rule"
    print("RM-3 cases where a surviving cell is switched off by an extra excited neighbour: 0  ok")
    print("GATE RULE-MONOTONICITY: PASS (3 of 3)  [only kills suppress; there is no non-destructive inhibit]")


if __name__ == "__main__":
    main()
