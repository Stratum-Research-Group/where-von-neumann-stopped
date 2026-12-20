#!/usr/bin/env python3
"""VN30-2D-MONOSTABLE gate: 2D vn29+R (30 states) with local directional T return loop."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
sys.path.insert(1, os.path.join(REPO, "tests", "vn29-constructor", "153-crossover"))
import vn29
import arm_clock as clk

V_ADV_O = [int(b) for b in "1100011001101011100"]  # 19 ticks, 10 pulses
DET_ARMED, DET_FIRE, DET_R = 100, 101, 102          # 30th state R = DET_R (persistent latch)
DET_POS = (0, 5)
UNEX_TO_EX = {vn29.T(0, d, 0): vn29.T(0, d, 1) for d in (vn29.DIR_RIGHT, vn29.DIR_DOWN, vn29.DIR_LEFT, vn29.DIR_UP)}
EX_TO_UNEX = {v: k for k, v in UNEX_TO_EX.items()}


def build_2d_monostable(rearm_connected=True):
    """Build 2D detector at (0,5) + 18-cell directional T return loop to (1,5)."""
    cells = {}
    # Train input wire: (0,0..4) O_R
    for c in range(0, 5):
        cells[(0, c)] = vn29.T(0, vn29.DIR_RIGHT, 0)
    cells[DET_POS] = DET_ARMED

    # 18-cell directional T return loop: (0,6..12) R -> (1..2,12) D -> (2,11..5) L -> (1,5) U
    for c in range(6, 12):
        cells[(0, c)] = vn29.T(0, vn29.DIR_RIGHT, 0)
    cells[(0, 12)] = vn29.T(0, vn29.DIR_DOWN, 0)
    cells[(1, 12)] = vn29.T(0, vn29.DIR_DOWN, 0)
    cells[(2, 12)] = vn29.T(0, vn29.DIR_LEFT, 0)
    for c in range(11, 5, -1):
        cells[(2, c)] = vn29.T(0, vn29.DIR_LEFT, 0)
    cells[(2, 5)] = vn29.T(0, vn29.DIR_UP, 0)
    if rearm_connected:
        cells[(1, 5)] = vn29.T(0, vn29.DIR_UP, 0)
    return cells


def step_2d(cells):
    """Purely local 2D transition step (von Neumann neighbourhood)."""
    nxt = {}
    for pos, st in cells.items():
        r, c = pos
        if st in (DET_ARMED, DET_FIRE, DET_R):
            train_in = cells.get((r, c - 1), 0) == vn29.T(0, vn29.DIR_RIGHT, 1)
            rearm_in = cells.get((r + 1, c), 0) == vn29.T(0, vn29.DIR_UP, 1)
            if st == DET_ARMED:
                nxt[pos] = DET_FIRE if train_in else DET_ARMED
            elif st == DET_FIRE:
                nxt[pos] = DET_R
            else:  # DET_R (persistent latch, ignores train_in)
                nxt[pos] = DET_ARMED if rearm_in else DET_R
        else:
            if st in EX_TO_UNEX:
                nxt[pos] = EX_TO_UNEX[st]
            else:
                fired = False
                for (nr, nc), ndir in (((r, c - 1), vn29.DIR_RIGHT), ((r, c + 1), vn29.DIR_LEFT),
                                       ((r - 1, c), vn29.DIR_DOWN), ((r + 1, c), vn29.DIR_UP)):
                    nst = cells.get((nr, nc), 0)
                    if (nr, nc) == DET_POS and pos == (0, 6):
                        if nst == DET_FIRE:
                            fired = True
                    elif nst == vn29.T(0, ndir, 1):
                        fired = True
                nxt[pos] = UNEX_TO_EX[st] if fired else st
    return nxt


def run_2d(rearm_connected=True):
    cells = build_2d_monostable(rearm_connected=rearm_connected)
    trains = V_ADV_O + [0] * 10 + V_ADV_O + [0] * 25
    edges = []
    for t, inp in enumerate(trains, start=1):
        if inp == 1:
            cells[(0, 0)] = vn29.T(0, vn29.DIR_RIGHT, 1)
        cells = step_2d(cells)
        if cells[DET_POS] == DET_FIRE:
            edges.append(t)
    return edges


def main():
    e_ok = run_2d(rearm_connected=True)
    e_ctrl = run_2d(rearm_connected=False)

    assert len(e_ok) == 2, f"2D monostable expected 2 edges (1 per train), got {e_ok}"
    assert len(e_ctrl) == 1, f"2D control expected 1 edge (1st train only), got {e_ctrl}"
    print(f"VN30-2D-1 (local 18-cell return, rearm_connected=True) : edges={e_ok} (1 per train)  ok")
    print(f"VN30-2D-2 (local 18-cell return, rearm_connected=False): edges={e_ctrl} (1st train only)  ok")
    print("GATE VN30-2D-MONOSTABLE: PASS (2 of 2)")


if __name__ == "__main__":
    main()
