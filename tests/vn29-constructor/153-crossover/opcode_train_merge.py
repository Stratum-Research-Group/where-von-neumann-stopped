#!/usr/bin/env python3
"""OPCODE-TRAIN-MERGE: three opcode trains onto one arm port, with the collision measured.

WHY IT EXISTS
  A slot selects one of three opcodes. Each selection must drive the arm, so the
  three triggers have to merge onto one port. The frame gate lists "three trains
  with OR-ed triggers" as missing; this file builds the merge and measures when
  it is clean and when it is not.

WHAT THE PRIMITIVE IS
  Reception at a transmission cell is disjunctive: the cell is excited when any
  same-class excited transmission state is aimed at it and the cell does not point
  that way. So one ordinary cell with three ordinary wires aimed at it, from three
  sides other than its own output side, is a three-input OR.

GEOMETRY
  Merge cell at (0,0) pointing east. North wire (-1..-4, 0) pointing south, west
  wire (0,-1..-4) pointing east, south wire (1..4, 0) pointing north. Output wire
  (0,1..4) pointing east. A pulse launched at a wire's far end walks to the merge
  cell and leaves east.

WHAT IS MEASURED
  1. Every subset of the three inputs, one pulse each: one pulse out for any
     non-empty subset, none for the empty one.
  2. A three-pulse train on one input: three pulses out.
  3. Two three-pulse trains on two inputs, launched together: the output pattern,
     which is the collision.
  4. The same two trains with the second delayed by k steps, k = 1..12: the
     smallest k that gives six clean pulses out. That is the separation a
     sequencer has to provide between slots, measured.

Run:  WVNS_REPO=<checkout> python3 tests/vn29-constructor/153-crossover/opcode_train_merge.py
"""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "01-stage2-figure-fidelity"))
import vn29

U, T, C = vn29.U, vn29.T, vn29.C
R, UP, LEFT, DN = vn29.DIR_RIGHT, vn29.DIR_UP, vn29.DIR_LEFT, vn29.DIR_DOWN

LEN = 4
MERGE = (0, 0)
WIRES = {
    "N": ([(-r, 0) for r in range(1, LEN + 1)], (-LEN, 0), DN),
    "W": ([(0, -c) for c in range(1, LEN + 1)], (0, -LEN), R),
    "S": ([(r, 0) for r in range(1, LEN + 1)], (LEN, 0), UP),
}
OUT_WIRE = [(0, c) for c in range(1, LEN + 1)]
PROBE = (0, LEN)


def O(d):
    return T(0, d, 0)


def X(d):
    return T(0, d, 1)


def build():
    cells = {MERGE: O(R)}
    for k, (cells_of_wire, far, d) in WIRES.items():
        for p in cells_of_wire:
            cells[p] = O(d)
    for p in OUT_WIRE:
        cells[p] = O(R)
    return cells


def excited(s):
    return vn29.is_T(s) and vn29.t_parts(s)[2] == 1


def run(pulses, steps=80):
    """pulses: dict wire -> list of launch steps. Returns the probe fire steps."""
    g = vn29.Grid(build())
    fires = []
    for t in range(steps):
        for k, (cells_of_wire, far, d) in WIRES.items():
            on = t in pulses.get(k, ())
            g.set(far[0], far[1], X(d) if on else O(d))
        if excited(g.get(*PROBE)):
            fires.append(t)
        g.step()
    return fires


def main():
    ok = True
    print("inputs  probe fires  verdict")
    keys = ["N", "W", "S"]
    for i in range(8):
        sel = [keys[j] for j in range(3) if (i >> (2 - j)) & 1]
        pulses = {k: [0] for k in sel}
        fires = run(pulses)
        want = 1 if sel else 0
        good = len(fires) == want
        ok = ok and good
        print("%-7s %-12s %s" % ("".join(sel) or "-", fires[:4] if fires else "none",
                                 "ok" if good else "MISS"))

    one = run({"N": [0, 2, 4]})
    print("three-pulse train on N at t=0,2,4: %s -> %s"
          % (one, "ok" if len(one) == 3 else "MISS"))
    ok = ok and len(one) == 3

    both = run({"N": [0, 2, 4], "W": [0, 2, 4]})
    print("two trains launched together on N and W: %s (%d pulses out, want 6)"
          % (both, len(both)))
    clean = None
    for k in range(1, 13):
        f = run({"N": [0, 2, 4], "W": [k, k + 2, k + 4]})
        if len(f) == 6:
            clean = k
            print("  separation k=%2d: %s (6 clean)" % (k, f))
            break
        print("  separation k=%2d: %s (%d)" % (k, f, len(f)))
    print("minimum separation for six clean pulses: %s" % (clean if clean else "none up to 12"))
    ok = ok and clean is not None

    print("cells %d (merge cell, three input wires of %d, output wire of %d)"
          % (len(build()), LEN, LEN))
    print("GATE OPCODE-TRAIN-MERGE: %s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
