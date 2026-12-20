#!/usr/bin/env python3
"""OPCODE-INHIBIT: the 0-bit inhibition organ for an opcode slot.

WHY IT EXISTS
  An opcode slot must fire on "bit A = 1 and bit B = 1 and strobe = 1" and must
  not fire when a bit that has to be 0 is 1. The coincidence gate handles the
  first; this file is the second, the inhibition.

WHAT THE PRIMITIVE IS
  An excited *special* transmission state destroys an ordinary transmission state
  it is aimed at, whatever else is happening. So a special pulse delivered to the
  coincidence gate's output cell before the confluent fires destroys the cell, and
  the gate cannot fire even with all three inputs satisfied. The confluent can
  only excite an existing transmission cell, so a destroyed output stays quiet.

GEOMETRY
  The three-input coincidence gate, with a special kill wire of north-pointing
  cells at (2,0), (3,0), (4,0). A pulse launched at (4,0) walks to (2,0), which is
  aimed at the output cell (1,0).

WHAT IS MEASURED
  All eight input combinations with the inhibit line quiet: only 1,1,1 fires, at
  t=6. Then 1,1,1 with the kill launched at t = 0..9: the window of kill launch
  times that still inhibit is printed. That window is the timing budget the
  sequencer has to meet, measured rather than assumed.

NOT BUILT HERE
  The trains and the strobe wiring. Built against the organ as it stands; assumes
  no reader relayout.

Run:  WVNS_REPO=<checkout> python3 tests/vn29-constructor/153-crossover/opcode_inhibit_gate.py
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
WIRE_E = [(0, c) for c in range(1, LEN + 1)]
WIRE_N = [(-r, 0) for r in range(1, LEN + 1)]
WIRE_W = [(0, -c) for c in range(1, LEN + 1)]
FAR = {"E": (0, LEN), "N": (-LEN, 0), "W": (0, -LEN)}
DIRN = {"E": LEFT, "N": DN, "W": R}
OUT = (1, 0)
KILL_WIRE = [(2, 0), (3, 0), (4, 0)]
KILL_FAR = (4, 0)


def O(d):
    return T(0, d, 0)


def X(d):
    return T(0, d, 1)


def SX(d):
    return T(1, d, 1)


def SO(d):
    return T(1, d, 0)


def build():
    cells = {CF: C(0, 0)}
    for p in WIRE_E:
        cells[p] = O(LEFT)
    for p in WIRE_N:
        cells[p] = O(DN)
    for p in WIRE_W:
        cells[p] = O(R)
    cells[OUT] = O(DN)
    for p in KILL_WIRE:
        cells[p] = SO(UP)
    return cells


def excited(s):
    return vn29.is_T(s) and vn29.t_parts(s)[2] == 1


def run(bits, kill_at=None, steps=60):
    g = vn29.Grid(build())
    fires = []
    order = ("E", "N", "W")
    for t in range(steps):
        for i, k in enumerate(order):
            g.set(FAR[k][0], FAR[k][1], X(DIRN[k]) if (bits[i] and t == 0) else O(DIRN[k]))
        on_kill = kill_at is not None and t == kill_at
        g.set(KILL_FAR[0], KILL_FAR[1], SX(UP) if on_kill else SO(UP))
        if excited(g.get(*OUT)):
            fires.append(t)
        g.step()
    return fires


def main():
    ok = True
    print("inputs  fires with inhibit quiet  verdict")
    for i in range(8):
        bits = tuple((i >> (2 - j)) & 1 for j in range(3))
        fires = run(bits)
        want = (bits == (1, 1, 1))
        good = bool(fires) == want
        ok = ok and good
        print("%s  %-24s %s" % ("".join(str(b) for b in bits),
                                fires[:2] if fires else "none", "ok" if good else "MISS"))

    base = run((1, 1, 1))
    fire_at = base[0]
    print("coincidence fires at t=%d with the inhibit line quiet" % fire_at)

    window = []
    for k in range(0, 10):
        fires = run((1, 1, 1), kill_at=k)
        if not fires:
            window.append(k)
        print("  kill launched at t=%d -> %s" % (k, "inhibited" if not fires else "FIRED at %s" % fires[:2]))
    ok = ok and bool(window) and window == list(range(window[0], window[-1] + 1))
    print("inhibition window: kill launch t=%s (latest %s, %d steps before the fire)"
          % (window, window[-1] if window else "none", fire_at - window[-1] if window else 0))
    print("cells %d (coincidence organ plus a three-cell special kill wire)" % len(build()))
    print("GATE OPCODE-INHIBIT: %s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
