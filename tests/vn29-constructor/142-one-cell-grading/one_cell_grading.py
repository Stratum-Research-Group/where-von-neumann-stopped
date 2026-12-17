#!/usr/bin/env python3
"""ONE-CELL-GRADING: 2 lanes 2 rows apart differing by 1 cell -> 1-step-apart merge, 0 leakage."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    "/home/akarta/Projects/0.WiP/Where Von Neumann Stopped, A Visit Flips the Cell",
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
import vn29

S = {v: k for k, v in vn29.NAMES.items()}


def run_grading(cut_lane1=False):
    g = vn29.Grid()
    # Lane 0 on row 0: cols 0..5 (6 cells) -> collector at col 6
    for c in range(0, 6):
        g.set(0, c, S["T000"])
    # Lane 1 on row 2 (2 rows apart, row 1 empty): cols -1..5 (7 cells) -> collector at col 6
    for c in range(-1, 6):
        g.set(2, c, S["T000"])
    if cut_lane1:
        g.set(2, 3, S["U"])

    # Vertical collector on col 6: rows 0..2
    for r in range(3):
        g.set(r, 6, S["T030"])

    # Simultaneous 1-step trigger into lane 0 (0, -1) and lane 1 (2, -2)
    g.set(0, -1, S["T001"])
    g.set(2, -2, S["T001"])

    arrivals = []
    leakage = False
    for step in range(1, 15):
        g.step()
        if vn29.NAMES[g.get(2, 6)] == "T031":
            arrivals.append(step)
        if any(g.get(1, c) != S["U"] for c in range(-2, 6)):
            leakage = True
    return arrivals, leakage


def main():
    a0, leak0 = run_grading(cut_lane1=False)
    assert not leak0, "OCG-0 leakage into row 1"
    assert len(a0) == 2 and a0[1] - a0[0] == 1, f"OCG-0 expected 1-step gap, got {a0}"
    print(f"OCG-0 1-cell-graded lanes (2 rows apart): arrivals={a0} (gap=1), leakage={leak0}  ok")

    a1, leak1 = run_grading(cut_lane1=True)
    assert not leak1 and len(a1) == 1, f"OCG-1 {a1}"
    print(f"OCG-1 cut lane 1 -> {a1} (1 pulse), leakage={leak1}  ok")
    print("GATE ONE-CELL-GRADING: PASS (2 of 2)")


if __name__ == "__main__":
    main()
