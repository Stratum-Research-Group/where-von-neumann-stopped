#!/usr/bin/env python3
"""ONE-CELL-GRADING: 2, 4, and 19 lanes (2 rows apart) -> 1-step-apart arrivals, 0 leakage."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
import vn29

S = {v: k for k, v in vn29.NAMES.items()}


def run_n_lanes(n_lanes, cut_lane=None):
    g = vn29.Grid()
    # Lane k on row 2*k has vertical distance 2*(n_lanes - 1 - k) to output (2*(n_lanes-1), out_col).
    # Give lane k horizontal length 1 + 3*k so total = 2*n_lanes - 1 + k (lane 0 arrives 1st, k last).
    out_col = 1 + 3 * (n_lanes - 1) + 1
    for k in range(n_lanes):
        r = 2 * k
        start_c = out_col - (1 + 3 * k)
        for c in range(start_c, out_col):
            g.set(r, c, S["T000"])
        if cut_lane == k:
            g.set(r, out_col - 1, S["U"])
            g.set(r, out_col - 2, S["U"])
        g.set(r, start_c - 1, S["T001"])

    for r in range(2 * (n_lanes - 1) + 1):
        g.set(r, out_col, S["T030"])

    arrivals = []
    leakage = False
    max_steps = 2 * n_lanes + n_lanes + 10
    for step in range(1, max_steps + 1):
        g.step()
        if vn29.NAMES[g.get(2 * (n_lanes - 1), out_col)] == "T031":
            arrivals.append(step)
        for k in range(n_lanes - 1):
            if any(g.get(2 * k + 1, c) != S["U"] for c in range(0, out_col)):
                leakage = True
    return arrivals, leakage


def main():
    for n in (2, 4, 19):
        arr, leak = run_n_lanes(n)
        assert not leak, f"OCG-{n} leakage"
        assert len(arr) == n and all(arr[i + 1] - arr[i] == 1 for i in range(n - 1)), f"OCG-{n} {arr}"
        print(f"OCG-{n:2d} {n:2d}/19-max lanes: {len(arr)}/{n} arrivals 1 step apart ({arr[0]}..{arr[-1]}), leakage={leak}  ok")

    arr_cut, leak_cut = run_n_lanes(4, cut_lane=1)
    assert not leak_cut and len(arr_cut) == 3, f"OCG-cut {arr_cut}"
    print(f"OCG-cut cut lane 1 of 4 -> {arr_cut} (3 pulses), leakage={leak_cut}  ok")
    print("GATE ONE-CELL-GRADING: PASS (4 of 4)")


if __name__ == "__main__":
    main()
