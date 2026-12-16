#!/usr/bin/env python3
"""COUNTER: terminating N-step linear counter (fires DONE once at terminal count, then stops)."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    "/home/akarta/Projects/0.WiP/Where Von Neumann Stopped, A Visit Flips the Cell",
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
import vn29

S = {v: k for k, v in vn29.NAMES.items()}


def run_counter(N=20, cut=False, start=True, steps=65):
    """Run a terminating N-cell linear counter -> DONE at (0, N-1); fires once and stops."""
    g = vn29.Grid()
    for c in range(N):
        g.set(0, c, S["T000"])
    if cut:
        g.set(0, N // 2, S["T020"])  # blocker mid-chain
    fires = []
    for t in range(1, steps + 1):
        g.set(0, -1, S["T001"] if (start and t == 1) else S["U"])
        g.step()
        if g.get(0, N - 1) == S["T001"]:
            fires.append(t)
    return fires


def main():
    f_ok = run_counter(N=20, cut=False, start=True, steps=65)
    assert f_ok == [20], f"CNT-0 failed: {f_ok}"
    print(f"CNT-0 intact (terminates): DONE={f_ok}  ok")

    f_cut = run_counter(N=20, cut=True, start=True, steps=65)
    assert f_cut == [], f"CNT-1 failed: {f_cut}"
    print(f"CNT-1 cut chain:           DONE={f_cut}  ok")

    f_idle = run_counter(N=20, cut=False, start=False, steps=65)
    assert f_idle == [], f"CNT-2 failed: {f_idle}"
    print(f"CNT-2 no start pulse:      DONE={f_idle}  ok")
    print("GATE COUNTER: PASS (3 of 3)")


if __name__ == "__main__":
    main()
