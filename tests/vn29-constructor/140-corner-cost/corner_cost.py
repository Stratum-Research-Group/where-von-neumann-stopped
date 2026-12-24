#!/usr/bin/env python3
"""CORNER-COST: measure 90-degree turn step cost vs equal-length straight run."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
import vn29

S = {v: k for k, v in vn29.NAMES.items()}


def measure_straight():
    g = vn29.Grid()
    for c in range(6):
        g.set(0, c, S["T000"])
    g.set(0, -1, S["T001"])
    for step in range(1, 20):
        g.step()
        if vn29.NAMES[g.get(0, 5)] == "T001":
            return step
    return None


def measure_corner():
    g = vn29.Grid()
    for c in range(3):
        g.set(0, c, S["T000"])
    g.set(0, 3, S["T030"])  # 90-degree turn south
    g.set(1, 3, S["T030"])
    g.set(2, 3, S["T030"])
    g.set(0, -1, S["T001"])
    for step in range(1, 20):
        g.step()
        if vn29.NAMES[g.get(2, 3)] == "T031":
            return step
    return None


def main():
    s = measure_straight()
    t = measure_corner()
    assert s is not None and t is not None, f"missed: straight={s}, corner={t}"
    diff = t - s
    print(f"CORNER-0 6-cell straight={s}, 6-cell 90-deg turn={t}, corner_overhead={diff} steps  ok")
    print("GATE CORNER-COST: PASS (1 of 1)")


if __name__ == "__main__":
    main()
