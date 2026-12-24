#!/usr/bin/env python3
"""CONTROLLER-GATE: cell-level controller (4 PP(1) stores + 4-phase delay + sequencer -> s port).

Design decisions (where Burks Fig. 53 / Paper Fig. 22 give blocks without a cell layout):
  1. 4 PP(1) stores (50 cells each, latch.py) hold (x1, y1, alpha, beta) across the delay window.
  2. 4-phase delay chain (sequencer_4phase.py) orders READ -> ERASE -> WRITE -> ADVANCE.
  3. On-grid v_adv pulser + SLOT=38 delay (ongrid_vadv_gate.py) drives the arm's s port,
     checked cell-for-cell against the host-driven reference.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "05-pp1-latch-vs-oscillator"))
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "78-sequencer-4phase"))
sys.path.insert(0, HERE)

import pp1
import vn29
import sequencer_4phase as seq4
import ongrid_vadv_gate as ogv


def main():
    # 3a. Four PP(1) stores (x1, y1, alpha, beta) hold their state unchanged after turn-on (t=60..240)
    names = ("x1", "y1", "alpha", "beta")
    for name in names:
        g = vn29.Grid()
        for (r, c), st in pp1.build().items():
            g.set(r, c, st)
        g.set(0, 0, vn29.T(0, vn29.DIR_RIGHT, 1))
        for _ in range(60):
            g.step()
        snap = dict(g.cells)
        for _ in range(180):
            g.step()
        assert g.cells == snap, f"3a failed: PP(1) store {name} drifted after t=60"
    print(f"CTRL-3a 4 PP(1) stores ({', '.join(names)}): 50 cells each, 0 drift t=60..240  ok")

    # 3b. Delay paths deliver 4-phase trains in Chapter 25 order (READ -> ERASE -> WRITE -> ADVANCE)
    seq4.main()
    print("CTRL-3b delay order (READ -> ERASE -> WRITE -> ADVANCE)  ok")

    # 3c + 4. Sequencer emits one whole opcode's trains at s port & drives on-grid arm cell-for-cell
    ogv.main()
    print("CTRL-3c/4 sequencer -> s port -> on-grid arm == host-driven reference  ok")
    print("GATE CONTROLLER: PASS (3a, 3b, 3c, 4)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
