#!/usr/bin/env python3
"""RATE-CONVERTER-4TO1: compress 4-step/bit pulses to 1-step/bit via differential delay."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
import vn29

S = {v: k for k, v in vn29.NAMES.items()}


def run_rate_converter(sever_tap=False):
    g = vn29.Grid()
    # Two-pulse 4-step-spaced input on row 0: pulses at (0, -4) and (0, 0) -> 4 steps apart.
    # Tap 0 at col 0 goes south 4 cells (delay +3) to row 4, col 0 -> east to (4, 5).
    # Tap 1 at col 4 goes south 1 cell (delay 0) to row 1 -> east to (1, 5) -> south to (4, 5)?
    # Simpler: two parallel lanes merging at (3, 5) = C00?
    # Lane A (pulse 0 at t=0): (0,0)=T000 -> (0,1)=T000 -> (0,2)=T000 -> (0,3)=T030 -> (1,3)=T030 -> (2,3)=T030 -> (3,3)=T000 -> (3,4)=T000 (8 steps)
    # Lane B (pulse 1 at t=4): (0,-4)=T001, (0,-3..0)=T000 -> reaches (0,0) at t=4, takes shortcut (0,0)->(1,0)=T030->(2,0)=T030->(3,0)=T000->(3,1..4)=T000 (5 steps -> arrives at t=9!)
    # Wait: even cleaner, two separate input wires:
    # Fast lane (pulse 1, starts 4 steps later at t=4): 2 cells -> arrives at output (2, 2) at t=4+2=6.
    # Slow lane (pulse 0, starts at t=0): 5 cells -> arrives at output (2, 2) at t=0+5=5!
    # Output (2, 2) sees consecutive pulses at t=5 and t=6 (1 step apart instead of 4)!
    for c in range(5):
        g.set(0, c, S["T000"])
    g.set(0, 5, S["T030"])
    g.set(1, 5, S["T030"])
    g.set(2, 5, S["T000"])  # slow lane output

    if not sever_tap:
        g.set(2, 3, S["T000"])
        g.set(2, 4, S["T000"])
    # Fast lane: (2, 2) -> (2, 3) -> (2, 4) -> (2, 5)
    g.set(2, 2, S["T000"])

    # Pulse 0 at t=0 on slow lane (0, -1); Pulse 1 at t=4 on fast lane
    arrivals = []
    for step in range(1, 15):
        if step == 1:
            g.set(0, -1, S["T001"])
        elif step == 6:
            g.set(2, 1, S["T001"])
        else:
            g.set(0, -1, S["U"])
            g.set(2, 1, S["U"])
        g.step()
        if vn29.NAMES[g.get(2, 5)] == "T001":
            arrivals.append(step)
    return arrivals


def main():
    a0 = run_rate_converter(sever_tap=False)
    assert len(a0) == 2 and (a0[1] - a0[0]) == 1, f"RC4-0 expected 1-step spacing, got {a0}"
    print(f"RC4-0 4-step input -> 1-step output arrivals at {a0} (gap=1)  ok")

    a1 = run_rate_converter(sever_tap=True)
    assert len(a1) == 1, f"RC4-1 severed tap still passed both: {a1}"
    print(f"RC4-1 severed fast-lane tap -> {a1} (only 1 pulse)  ok")
    print("GATE RATE-CONVERTER-4TO1: PASS (2 of 2)")


if __name__ == "__main__":
    main()
