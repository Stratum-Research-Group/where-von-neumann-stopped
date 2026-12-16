#!/usr/bin/env python3
"""COUNTER: period-21 loop counter with C00 tap for multi-character run / loop termination."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    "/home/akarta/Projects/0.WiP/Where Von Neumann Stopped, A Visit Flips the Cell",
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
import vn29

S = {v: k for k, v in vn29.NAMES.items()}


def run_counter(L=10, cut=False, start=True, steps=65):
    """Run a 2*L-cell loop with C00 tap at (0, L-1) -> DONE at (0, L)."""
    g = vn29.Grid()
    for c in range(L - 1):
        g.set(0, c, S["T000"])
    g.set(0, L - 1, S["C00"])
    g.set(0, L, S["T000"])  # DONE out
    for c in range(1, L):
        g.set(1, c, S["T020"])
    g.set(1, 0, S["T010"])
    if cut:
        g.set(1, L // 2, S["T000"])  # blocker breaking westward return
    fires = []
    for t in range(1, steps + 1):
        g.set(0, -1, S["T001"] if (start and t == 1) else S["U"])
        g.step()
        if g.get(0, L) == S["T001"]:
            fires.append(t)
    return fires


def main():
    f_ok = run_counter(cut=False, start=True, steps=65)
    assert f_ok == [12, 33, 54], f"CNT-0 failed: {f_ok}"
    print(f"CNT-0 intact (period 21): DONE={f_ok}  ok")

    f_cut = run_counter(cut=True, start=True, steps=65)
    assert f_cut == [12], f"CNT-1 failed: {f_cut}"
    print(f"CNT-1 cut return path:    DONE={f_cut} (no repeat)  ok")

    f_idle = run_counter(cut=False, start=False, steps=65)
    assert f_idle == [], f"CNT-2 failed: {f_idle}"
    print(f"CNT-2 no start pulse:     DONE={f_idle}  ok")
    print("GATE COUNTER: PASS (3 of 3)")


if __name__ == "__main__":
    main()
