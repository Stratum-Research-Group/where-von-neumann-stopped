#!/usr/bin/env python3
"""REGISTER-CONSTRUCT: build the 2x2 ring-vs-hold register from U via vn29 construction pulses."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
import vn29

S = {v: k for k, v in vn29.NAMES.items()}

# vn29 4-bit construction sequences (after initial 1-step excitation -> S_eps):
# T000: 0,0,0,0  | T020: 0,1,0,0 | T030: 0,1,1,0 | C00: 1,0,0,0
BUILD_SEQS = {
    (0, 0): (0, 0, 0, 0),  # T000
    (1, 0): (0, 0, 0, 1),  # T010 (north into (0,0))
    (1, 1): (0, 0, 1, 0),  # T020 (west into (1,0))
    (0, 1): (1, 1, 1, 0),  # C00
}


def construct_register():
    """Grow all 4 cells of the 2x2 register from U using construction-arm pulses."""
    g = vn29.Grid()
    # Arm head at (r, -1) for row 0 and row 1? Build each cell from an adjacent U-facing arm
    # (0,0) from (0,-1), (1,0) from (1,-1), (1,1) from (2,1), (0,1) from (-1,1)
    arms = {
        (0, 0): ((0, -1), "T000", "T001"),
        (1, 0): ((1, -1), "T000", "T001"),
        (1, 1): ((2, 1),  "T010", "T011"),
        (0, 1): ((-1, 1), "T030", "T031"),
    }
    for target, seq in BUILD_SEQS.items():
        (ar, ac), q_st, e_st = arms[target]
        g.set(ar, ac, S[e_st])
        g.step()  # U -> S_eps
        for bit in seq:
            g.set(ar, ac, S[e_st if bit else q_st])
            g.step()
        g.set(ar, ac, S["U"])
    return g


def main():
    g = construct_register()
    reg = tuple(vn29.NAMES[g.get(r, c)] for r, c in [(0, 0), (0, 1), (1, 1), (1, 0)])
    assert reg == ("T000", "C00", "T020", "T010"), f"RC-0 failed: {reg}"
    print(f"RC-0 constructed from U: reg={reg}  ok")

    # RC-1: 1-step drive -> RING
    g1 = construct_register()
    traj1 = []
    for t in range(1, 11):
        g1.set(0, -1, S["T001"] if t == 1 else S["U"])
        g1.step()
        traj1.append(tuple(vn29.NAMES[g1.get(r, c)] for r, c in [(0, 0), (0, 1), (1, 1), (1, 0)]))
    assert len(set(traj1[-5:])) == 5, f"RC-1 ring failed: {traj1[-5:]}"
    print(f"RC-1 1-step drive -> RING (5 distinct states)  ok")

    # RC-2: 6-step drive -> HOLD
    g6 = construct_register()
    for t in range(1, 11):
        g6.set(0, -1, S["T001"] if t <= 6 else S["U"])
        g6.step()
    reg6 = tuple(vn29.NAMES[g6.get(r, c)] for r, c in [(0, 0), (0, 1), (1, 1), (1, 0)])
    assert reg6 == ("T001", "C11", "T021", "T011"), f"RC-2 hold failed: {reg6}"
    print(f"RC-2 6-step drive -> HOLD {reg6}  ok")
    print("GATE REGISTER-CONSTRUCT: PASS (3 of 3)")


if __name__ == "__main__":
    main()
