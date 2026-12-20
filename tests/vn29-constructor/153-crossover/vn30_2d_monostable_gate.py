#!/usr/bin/env python3
"""VN31-2D-MONOSTABLE gate: uniform 2D vn29+DET_FIRE+DET_R (31 states, zero positional checks) + loop sweep."""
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
DET_ARMED = 100
DET_FIRE = 101
DET_R = 102
DET_POS = (0, 5)
UNEX_TO_EX = {vn29.T(0, d, 0): vn29.T(0, d, 1) for d in (vn29.DIR_RIGHT, vn29.DIR_DOWN, vn29.DIR_LEFT, vn29.DIR_UP)}
EX_TO_UNEX = {v: k for k, v in UNEX_TO_EX.items()}


def build_2d_monostable(top_len=6, rearm_connected=True):
    """Build 2D detector at (0,5) + (2*top_len + 5)-cell directional T return loop."""
    cells = {}
    for c in range(0, 5):
        cells[(0, c)] = vn29.T(0, vn29.DIR_RIGHT, 0)
    cells[DET_POS] = DET_ARMED

    right_c = 6 + top_len
    for c in range(6, right_c):
        cells[(0, c)] = vn29.T(0, vn29.DIR_RIGHT, 0)
    cells[(0, right_c)] = vn29.T(0, vn29.DIR_DOWN, 0)
    cells[(1, right_c)] = vn29.T(0, vn29.DIR_DOWN, 0)
    cells[(2, right_c)] = vn29.T(0, vn29.DIR_LEFT, 0)
    for c in range(right_c - 1, 5, -1):
        cells[(2, c)] = vn29.T(0, vn29.DIR_LEFT, 0)
    cells[(2, 5)] = vn29.T(0, vn29.DIR_UP, 0)
    if rearm_connected:
        cells[(1, 5)] = vn29.T(0, vn29.DIR_UP, 0)
    loop_len = 2 * top_len + 5
    return cells, loop_len


def step_2d(cells):
    """Purely local, uniform 2D transition step (no positional exceptions)."""
    nxt = {}
    for pos, st in cells.items():
        r, c = pos
        if st == DET_R:
            rearm_in = cells.get((r + 1, c), 0) == vn29.T(0, vn29.DIR_UP, 1)
            nxt[pos] = DET_ARMED if rearm_in else DET_R
        elif st == DET_FIRE:
            nxt[pos] = DET_R
        elif st == DET_ARMED:
            train_in = cells.get((r, c - 1), 0) == vn29.T(0, vn29.DIR_RIGHT, 1)
            nxt[pos] = DET_FIRE if train_in else DET_ARMED
        elif st in EX_TO_UNEX:
            nxt[pos] = EX_TO_UNEX[st]
        else:
            fired = False
            for (nr, nc), ndir in (((r, c - 1), vn29.DIR_RIGHT), ((r, c + 1), vn29.DIR_LEFT),
                                   ((r - 1, c), vn29.DIR_DOWN), ((r + 1, c), vn29.DIR_UP)):
                nst = cells.get((nr, nc), 0)
                if nst == vn29.T(0, ndir, 1) or (ndir == vn29.DIR_RIGHT and nst == DET_FIRE):
                    fired = True
            nxt[pos] = UNEX_TO_EX[st] if fired else st
    return nxt


def run_2d(top_len=6, rearm_connected=True):
    cells, loop_len = build_2d_monostable(top_len=top_len, rearm_connected=rearm_connected)
    trains = V_ADV_O + [0] * 10 + V_ADV_O + [0] * 25
    edges = []
    for t, inp in enumerate(trains, start=1):
        if inp == 1:
            cells[(0, 0)] = vn29.T(0, vn29.DIR_RIGHT, 1)
        cells = step_2d(cells)
        if cells[DET_POS] == DET_FIRE:
            edges.append(t)
    return edges, loop_len


def main():
    e_11, l_11 = run_2d(top_len=3, rearm_connected=True)
    e_17, l_17 = run_2d(top_len=6, rearm_connected=True)
    e_ctrl, _ = run_2d(top_len=6, rearm_connected=False)

    assert len(e_11) > 2, f"loop={l_11} expected >2 edges (leak), got {e_11}"
    assert len(e_17) == 2, f"loop={l_17} expected 2 edges, got {e_17}"
    assert len(e_ctrl) == 1, f"rearm=False expected 1 edge, got {e_ctrl}"
    print(f"VN30-2D-SWEEP loop={l_11} (too short): edges={e_11} (leaks)  ok")
    print(f"VN30-2D-SWEEP loop={l_17} (in band)  : edges={e_17} (1 per train)  ok")
    print(f"VN30-2D-CTRL  loop={l_17} (no rearm) : edges={e_ctrl} (1st train only)  ok")
    print("GATE VN30-2D-MONOSTABLE: PASS (3 of 3)")


if __name__ == "__main__":
    main()
