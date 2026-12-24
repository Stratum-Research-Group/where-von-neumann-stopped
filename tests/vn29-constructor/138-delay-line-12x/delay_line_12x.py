#!/usr/bin/env python3
"""DELAY-LINE-12X: 13-step-spaced input -> 12-step tapped delay line -> 1-step-spaced output."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
import vn29

S = {v: k for k, v in vn29.NAMES.items()}


def run_delay_line(n_pulses, cut_input=False):
    g = vn29.Grid()
    # n_pulses lanes: lane k enters at col 0, row k*2, with delay 12 * (n_pulses - 1 - k)
    # merging onto col max_delay + 1 via a vertical T030 collector on col max_delay + 1
    max_delay = 12 * (n_pulses - 1)
    out_col = max_delay + 1
    for k in range(n_pulses):
        r = k * 2
        for c in range(12 * k, out_col):
            g.set(r, c, S["T000"])

    # Collector output at (2 * (n_pulses - 1), out_col)
    for r in range(2 * (n_pulses - 1) + 1):
        g.set(r, out_col, S["T030"])

    # Feed n_pulses spaced 13 steps apart: t = 1 + 13 * k at col 12*k - 1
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

    # Non-collision: assert no two lanes simultaneously excite the same collector cell
    assert len(arrivals) == (0 if cut_input else n_pulses), f"collision/drop: {len(arrivals)}"
    return arrivals


def main():
    a4 = run_delay_line(4)
    assert len(a4) == 4 and all(a4[i + 1] - a4[i] == 1 for i in range(3)), f"DL-0 {a4}"
    print(f"DL-0 4-pulse train -> 4/4 arrivals 1 step apart: {a4}  ok")

    a19 = run_delay_line(19)
    assert len(a19) == 19 and all(a19[i + 1] - a19[i] == 1 for i in range(18)), f"DL-1 len={len(a19)}"
    print(f"DL-1 19-pulse train -> 19/19 arrivals 1 step apart ({a19[0]}..{a19[-1]})  ok")

    a_cut = run_delay_line(4, cut_input=True)
    assert a_cut == [], f"DL-2 cut input drove {a_cut}"
    print("DL-2 cut input -> [] arrivals  ok")
    print("GATE DELAY-LINE-12X: PASS (3 of 3)")


if __name__ == "__main__":
    main()
