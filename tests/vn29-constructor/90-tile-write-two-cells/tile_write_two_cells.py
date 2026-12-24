#!/usr/bin/env python3
"""TILE-WRITE-TWO-CELLS: one 36-cell tile writes two offspring cells ['T000', 'C00'] at t=100."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
import vn29

S = {v: k for k, v in vn29.NAMES.items()}


def run_two_cells(cut_second=False):
    """One 36-cell tile writes (20,5)=T000 then (21,5)=C00 (re-armed per cell), settled at t=100."""
    g = vn29.Grid()
    for (dr, dc), st in {(0, 0): "T000", (0, 1): "C00", (1, 1): "T020", (1, 0): "T010", (0, 2): "T000"}.items():
        g.set(20 + dr, dc, S[st])
    # Cell 1 wire: (20, 3..4) -> (20, 5)
    g.set(20, 3, S["T000"])
    g.set(20, 4, S["T000"])
    # Cell 2 wire: (21, 2..4) -> (21, 5)
    g.set(21, 2, S["T000"])
    g.set(21, 3, S["T000"])
    g.set(21, 4, S["T020"] if cut_second else S["T000"])

    for t in range(1, 101):
        # Cell 1: 1-step pulse at t=1; Cell 2: 6-step drive at t=21..26, released at t=40
        g.set(20, -1, S["T001"] if t == 1 else S["U"])
        g.set(21, 1, S["T001"] if 21 <= t <= 26 else S["T020"])
        if t == 40 and not cut_second:
            g.set(21, 4, S["T020"])
        g.step()
    return vn29.NAMES[g.get(20, 5)], vn29.NAMES[g.get(21, 5)]


def main():
    c1, c2 = run_two_cells(cut_second=False)
    assert (c1, c2) == ("T000", "C00"), f"TW2-0 failed: {(c1, c2)}"
    print(f"TW2-0 one tile -> 2 cells at t=100: (20,5)={c1}, (21,5)={c2}  ok")

    b1, b2 = run_two_cells(cut_second=True)
    assert (b1, b2) == ("T000", "U"), f"TW2-1 break failed: {(b1, b2)}"
    print(f"TW2-1 cut cell 2 wire: (20,5)={b1}, (21,5)={b2}  ok")
    print("GATE TILE-WRITE-TWO-CELLS: PASS (2 of 2)")


if __name__ == "__main__":
    main()
