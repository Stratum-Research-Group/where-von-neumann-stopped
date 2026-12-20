#!/usr/bin/env python3
"""OPCODE-COINCIDENCE: the selection gate for one opcode slot, built from confluents.

WHY IT EXISTS
  MULTI-OPCODE-TAPE's third check fails because the frame has no validity decode
  and no opcode selection. This file is the first organ of the selection: a gate
  that fires only when two bit lines AND the strobe are excited at the same step.

WHAT THE PRIMITIVE IS
  The confluent C00 is the rule's conjunction. It fires when at least one
  ordinary transmission state is aimed at it and every aimed one is excited, so
  two aimed ordinary wires are a two-input AND and three are a three-input AND.
  It has the rule's double delay, and it emits into transmission cells that do
  not point at it.

GEOMETRY
  One confluent at (0,0). Three ordinary wires, all the same length, arrive on
  its east, north and west sides, each cell pointing at the confluent. The output
  cell sits south of it pointing south, away from it, so the confluent can drive
  it and does not count it as an input.

WHAT IS MEASURED
  All eight input combinations: only 1,1,1 fires. Then the controls: one input
  arriving late (staggered) must not fire, and each single input alone must not
  fire. Latency from the first pulse launch to the output excitation is printed.

NOT BUILT HERE
  Two more bit lines out of the store band, the trains, and the 0-slot inhibition
  organ. This file is the coincidence gate only, built against the organ as it
  stands; it assumes no reader relayout.

Run:  WVNS_REPO=<checkout> python3 tests/vn29-constructor/153-crossover/opcode_coincidence_gate.py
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


def O(d):
    return T(0, d, 0)


def X(d):
    return T(0, d, 1)


LEN = 4
CF = (0, 0)
# east wire runs from (0,1) out to (0,LEN), each cell pointing west at the confluent
WIRE_E = [(0, c) for c in range(1, LEN + 1)]
WIRE_N = [(-r, 0) for r in range(1, LEN + 1)]
WIRE_W = [(0, -c) for c in range(1, LEN + 1)]
FAR = {"E": (0, LEN), "N": (-LEN, 0), "W": (0, -LEN)}
DIRN = {"E": LEFT, "N": DN, "W": R}
OUT = (1, 0)


def build():
    cells = {CF: C(0, 0)}
    for p in WIRE_E:
        cells[p] = O(LEFT)
    for p in WIRE_N:
        cells[p] = O(DN)
    for p in WIRE_W:
        cells[p] = O(R)
    cells[OUT] = O(DN)
    return cells


def excited(s):
    return vn29.is_T(s) and vn29.t_parts(s)[2] == 1


def run(bits, stagger=(0, 0, 0), steps=60, cells=None):
    """Launch one pulse per wire whose bit is 1, at its own stagger step."""
    g = vn29.Grid(build() if cells is None else dict(cells))
    fires = []
    order = ("E", "N", "W")
    for t in range(steps):
        for i, k in enumerate(order):
            on = bits[i] and t == stagger[i]
            g.set(FAR[k][0], FAR[k][1], X(DIRN[k]) if on else O(DIRN[k]))
        if excited(g.get(*OUT)):
            fires.append(t)
        g.step()
    return fires, len(g.cells)


def main():
    print("inputs  launched at  fires  verdict")
    ok = True
    rows = []
    for i in range(8):
        bits = tuple((i >> (2 - j)) & 1 for j in range(3))
        fires, cells = run(bits)
        want = (bits == (1, 1, 1))
        good = bool(fires) == want
        ok = ok and good
        rows.append((bits, fires))
        print("%s  (0,0,0)      %-6s %s"
              % ("".join(str(b) for b in bits), fires[:3] if fires else "none",
                 "ok" if good else "MISS"))
    print("cells %d (one confluent, three wires of %d, one output cell)" % (cells, LEN))

    # controls: staggered arrival must not fire; single inputs must not fire
    fires_stag, _ = run((1, 1, 1), stagger=(0, 2, 4))
    print("control staggered 1,1,1 at (0,2,4): %s -> %s"
          % (fires_stag[:3] if fires_stag else "no fire",
             "ok" if not fires_stag else "MISS"))
    ok = ok and not fires_stag

    single_ok = True
    for i in range(3):
        bits = tuple(1 if j == i else 0 for j in range(3))
        fires, _ = run(bits)
        single_ok = single_ok and not fires
    print("control each single input alone: %s" % ("no fire on any, ok" if single_ok else "MISS"))
    ok = ok and single_ok

    # negative control: break the organ and the same input must not fire
    broken = build()
    broken.pop((-2, 0))
    fires_broken, _ = run((1, 1, 1), cells=broken)
    no_cf = build()
    no_cf[CF] = U
    fires_nocf, _ = run((1, 1, 1), cells=no_cf)
    print("control north wire cut: %s ; confluent removed: %s -> %s"
          % (fires_broken[:2] if fires_broken else "no fire",
             fires_nocf[:2] if fires_nocf else "no fire",
             "ok" if (not fires_broken and not fires_nocf) else "MISS"))
    ok = ok and not fires_broken and not fires_nocf

    # latency: first launch to first output excitation on 1,1,1
    fires, _ = run((1, 1, 1))
    lat = fires[0] if fires else None
    print("latency 1,1,1: launched at t=0, output excited at t=%s" % lat)
    print("GATE OPCODE-COINCIDENCE: %s (2-input AND is the confluent, strobe is the third)"
          % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
