#!/usr/bin/env python3
"""COUNTER: terminating N-step linear counter (fires DONE once at terminal count, then stops)."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
import vn29

S = {v: k for k, v in vn29.NAMES.items()}


def run_counter(N=20, cut=False, start=True, steps=65):
    """Run a terminating N-cell linear counter -> DONE at (0, N-1), terminated by (0, N)=T020."""
    g = vn29.Grid()
    for c in range(N):
        g.set(0, c, S["T000"])
    g.set(0, N, S["T020"])  # terminator cell: absorbs pulse, prevents growth into (0, N+1)
    if cut:
        g.set(0, N // 2, S["T020"])  # blocker mid-chain
    fires = []
    for t in range(1, steps + 1):
        g.set(0, -1, S["T001"] if (start and t == 1) else S["U"])
        g.step()
        if g.get(0, N - 1) == S["T001"]:
            fires.append(t)
    return fires, (vn29.NAMES[g.get(0, N)], vn29.NAMES[g.get(0, N + 1)])


def main():
    f_ok, end_cells = run_counter(N=20, cut=False, start=True, steps=65)
    assert f_ok == [20] and end_cells == ("T020", "U"), f"CNT-0 failed: {f_ok}, end_cells={end_cells}"
    print(f"CNT-0 intact (terminates, (0,N)=T020, (0,N+1)=U): DONE={f_ok}  ok")

    f_cut, _ = run_counter(N=20, cut=True, start=True, steps=65)
    assert f_cut == [], f"CNT-1 failed: {f_cut}"
    print(f"CNT-1 cut chain:           DONE={f_cut}  ok")

    f_idle, _ = run_counter(N=20, cut=False, start=False, steps=65)
    assert f_idle == [], f"CNT-2 failed: {f_idle}"
    print(f"CNT-2 no start pulse:      DONE={f_idle}  ok")
    print("GATE COUNTER: PASS (3 of 3)")


if __name__ == "__main__":
    main()
