#!/usr/bin/env python3
"""OPCODE-SLOT: one opcode slot, selecting on two bits and a strobe, with the 0-bit inhibit.

WHY IT EXISTS
  Steps 3's organs exist separately: a coincidence gate, a 0-bit inhibit, and an
  OR merge. This file assembles them into one slot and measures the whole slot on
  all eight inputs. The slot selects the opcode "bit A = 1, bit B = 0, strobe = 1".

GEOMETRY
  Confluent at (0,0). Bit A arrives on an east wire pointing at it, the strobe on
  a north wire pointing at it, so the confluent is the two-input AND of A and the
  strobe. Its output cell (1,0) points east, away from the confluent, and drives
  the arm wire (1,1..4). Bit B is required to be 0: its wire is special class and
  runs (2,0), (3,0), (4,0) pointing north, so a B pulse reaches (2,0) and destroys
  the output cell before the confluent fires, which is the inhibition window
  measured in opcode_inhibit_gate.py.

WHAT IS MEASURED
  All eight combinations of (A, B, strobe), each launched at t=0. Exactly one
  fires: 1,0,1. Cells, latency and the arm probe step are printed.

ASSUMES
  No reader relayout: the slot takes its bits from wires, not from the store band.
  Routing the bits out of the band is the open item in STEP3-HANDOVER.md.

Run:  WVNS_REPO=<checkout> python3 tests/vn29-constructor/153-crossover/opcode_slot_gate.py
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
CF = (0, 0)
A_WIRE = [(0, c) for c in range(1, LEN + 1)]
A_FAR = (0, LEN)
STROBE_WIRE = [(-r, 0) for r in range(1, LEN + 1)]
STROBE_FAR = (-LEN, 0)
OUT = (1, 0)
ARM = [(1, c) for c in range(1, LEN + 1)]
ARM_PROBE = (1, LEN)
B_WIRE = [(2, 0), (3, 0), (4, 0)]
B_FAR = (4, 0)

WANT = (1, 0, 1)  # bit A = 1, bit B = 0, strobe = 1


def O(d):
    return T(0, d, 0)


def X(d):
    return T(0, d, 1)


def SX(d):
    return T(1, d, 1)


def SO(d):
    return T(1, d, 0)


def build():
    cells = {CF: C(0, 0), OUT: O(R)}
    for p in A_WIRE:
        cells[p] = O(LEFT)
    for p in STROBE_WIRE:
        cells[p] = O(DN)
    for p in ARM:
        cells[p] = O(R)
    for p in B_WIRE:
        cells[p] = SO(UP)
    return cells


def excited(s):
    return vn29.is_T(s) and vn29.t_parts(s)[2] == 1


def run(bits, steps=80):
    a, b, strobe = bits
    g = vn29.Grid(build())
    fires = []
    for t in range(steps):
        g.set(A_FAR[0], A_FAR[1], X(LEFT) if (a and t == 0) else O(LEFT))
        g.set(STROBE_FAR[0], STROBE_FAR[1], X(DN) if (strobe and t == 0) else O(DN))
        g.set(B_FAR[0], B_FAR[1], SX(UP) if (b and t == 0) else SO(UP))
        if excited(g.get(*ARM_PROBE)):
            fires.append(t)
        g.step()
    return fires


def main():
    ok = True
    print("A B strobe  arm fires  verdict")
    for i in range(8):
        bits = tuple((i >> (2 - j)) & 1 for j in range(3))
        fires = run(bits)
        want = bits == WANT
        good = bool(fires) == want
        ok = ok and good
        print("%d %d %d       %-10s %s" % (bits[0], bits[1], bits[2],
                                           fires[:3] if fires else "none",
                                           "ok" if good else "MISS"))
    fires = run(WANT)
    print("latency for the selected opcode: arm excited at t=%s" % (fires[0] if fires else None))
    print("cells %d" % len(build()))
    print("GATE OPCODE-SLOT: %s (selects A=1, B=0, strobe=1; B=1 inhibits)" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
