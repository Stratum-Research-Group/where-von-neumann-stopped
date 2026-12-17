#!/usr/bin/env python3
"""SERPENTINE-BRIDGE: folded 12-step delay line (0-cost corners) -> 1-step-apart at O_PORT."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    "/home/akarta/Projects/0.WiP/Where Von Neumann Stopped, A Visit Flips the Cell",
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
import vn29

S = {v: k for k, v in vn29.NAMES.items()}


def run_serpentine(n_pulses, cut_input=False):
    g = vn29.Grid()
    # Folded serpentine: each lane k (0..n_pulses-1) has 6 cols east + 6 cols west = 12*k*1
    # i.e. lane k starts at col 12*k on row k*2, goes east to out_col = 12*(n_pulses-1)+1
    # and merges onto vertical T030 collector at out_col, exiting at (2*(n_pulses-1), out_col).
    max_delay = 12 * (n_pulses - 1)
    out_col = max_delay + 1
    for k in range(n_pulses):
        r = k * 2
        for c in range(12 * k, out_col):
            g.set(r, c, S["T000"])
    for r in range(2 * (n_pulses - 1) + 1):
        g.set(r, out_col, S["T030"])

    arrivals = []
    feed_steps = {1 + 13 * k: k for k in range(n_pulses)}
    total_steps = 1 + 13 * (n_pulses - 1) + max_delay + 2 * n_pulses + 5
    for step in range(1, total_steps + 1):
        for k in range(n_pulses):
            g.set(k * 2, 12 * k - 1, S["U"])
        if not cut_input and step in feed_steps:
            k = feed_steps[step]
            g.set(k * 2, 12 * k - 1, S["T001"])
        g.step()
        if vn29.NAMES[g.get(2 * (n_pulses - 1), out_col)] == "T031":
            arrivals.append(step)

    assert len(arrivals) == (0 if cut_input else n_pulses), f"collision/drop: {len(arrivals)}"
    return arrivals


def main():
    a4 = run_serpentine(4)
    assert len(a4) == 4 and all(a4[i + 1] - a4[i] == 1 for i in range(3)), f"SB-0 {a4}"
    print(f"SB-0 4-pulse serpentine -> 4/4 arrivals 1 step apart: {a4}  ok")

    a19 = run_serpentine(19)
    assert len(a19) == 19 and all(a19[i + 1] - a19[i] == 1 for i in range(18)), f"SB-1 {len(a19)}"
    print(f"SB-1 19-pulse serpentine -> 19/19 arrivals 1 step apart ({a19[0]}..{a19[-1]})  ok")

    a_cut = run_serpentine(4, cut_input=True)
    assert a_cut == [], f"SB-2 cut input drove {a_cut}"
    print("SB-2 cut input -> [] arrivals  ok")
    print("GATE SERPENTINE-BRIDGE: PASS (3 of 3)")


if __name__ == "__main__":
    main()
