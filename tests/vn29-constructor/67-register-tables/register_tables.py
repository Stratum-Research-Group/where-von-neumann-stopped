#!/usr/bin/env python3
"""REGISTER-TABLES: verify Table A (set threshold k=1..7) on constructed 2x2 register (T000,C00,T020,T010)."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
import vn29

S = {v: k for k, v in vn29.NAMES.items()}


def run_set_threshold(k, steps=15):
    """Drive constructed 2x2 register (T000,C00,T020,T010) at (0,-1) for `k` contiguous steps."""
    g = vn29.Grid()
    for (r, c), st in {(0, 0): "T000", (0, 1): "C00", (1, 1): "T020", (1, 0): "T010"}.items():
        g.set(r, c, S[st])
    for t in range(1, steps + 1):
        g.set(0, -1, S["T001"] if t <= k else S["U"])
        g.step()
    return tuple(vn29.NAMES[g.get(r, c)] for r, c in [(0, 0), (0, 1), (1, 1), (1, 0)])


def main():
    # k=0 control: stays quiescent
    r0 = run_set_threshold(0)
    assert r0 == ("T000", "C00", "T020", "T010"), f"k=0 failed: {r0}"
    print(f"RT-0 k=0 (control): {r0}  ok")

    # k=1..4: not latched
    for k in range(1, 5):
        rk = run_set_threshold(k)
        assert rk != ("T001", "C11", "T021", "T011"), f"k={k} should not latch: {rk}"
    print("RT-1 k=1..4: none latched  ok")

    # k=5..7: latched at HOLD
    for k in (5, 6, 7):
        rk = run_set_threshold(k)
        assert rk == ("T001", "C11", "T021", "T011"), f"k={k} failed to latch: {rk}"
    print("RT-2 k=5..7: all latched ('T001', 'C11', 'T021', 'T011')  ok")
    print("GATE REGISTER-TABLES: PASS (3 of 3)")


if __name__ == "__main__":
    main()
