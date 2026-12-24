#!/usr/bin/env python3
"""BUS-TO-TILES-175: 1 root pulse -> 175 quiescent latches at pitch 26 (predicted 7 + 27*k)."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
import vn29

S = {v: k for k, v in vn29.NAMES.items()}
N_TILES = 175
PITCH = 26
PREDICTED = [7 + 27 * k for k in range(N_TILES)]


def run_bus_to_tiles(sever_col=None):
    g = vn29.Grid()
    tap_cols = {k * PITCH for k in range(N_TILES)}
    max_col = (N_TILES - 1) * PITCH
    for c in range(max_col + 1):
        if c == sever_col:
            continue
        if c in tap_cols:
            g.set(0, c, S["C00"])
            g.set(-1, c, S["T010"])
            # Quiescent 5-cell latch at (-2, c)..(-3, c+1) with output at (-2, c+2)
            g.set(-2, c, S["T000"])
            g.set(-2, c + 1, S["C00"])
            g.set(-3, c + 1, S["T020"])
            g.set(-3, c, S["T010"])
            g.set(-2, c + 2, S["T000"])
        else:
            g.set(0, c, S["T000"])

    # Verify 0 planted T001s anywhere in the grid
    assert all(v != S["T001"] for v in g.cells.values()), "planted T001 found"
    g.set(0, -1, S["T001"])  # single root pulse

    outputs = [(-2, k * PITCH + 2) for k in range(N_TILES)]
    fired = [None] * N_TILES
    t001 = S["T001"]
    for step in range(1, 4800):
        g.step()
        for k, pos in enumerate(outputs):
            if fired[k] is None and g.get(*pos) == t001:
                fired[k] = step
    return fired


def main():
    f0 = run_bus_to_tiles()
    assert f0 == PREDICTED, f"BTT-0 mismatch: {[(i,a,b) for i,(a,b) in enumerate(zip(f0, PREDICTED)) if a != b][:5]}"
    print(f"BTT-0 1 root pulse -> 175/175 quiescent latches fired at predicted 7+27*k ({f0[0]}..{f0[-1]})  ok")

    sever_col = 87 * PITCH + 13
    f1 = run_bus_to_tiles(sever_col=sever_col)
    assert f1[:88] == f0[:88], "BTT-1 upstream tiles altered"
    assert all(x is None for x in f1[88:]), "BTT-1 downstream tiles fired"
    print(f"BTT-1 midpoint sever (col {sever_col}) -> 0..87 exact, 88..174=None  ok")
    print("GATE BUS-TO-TILES-175: PASS (2 of 2)")


if __name__ == "__main__":
    main()
