#!/usr/bin/env python3
"""READ-COUNT-BRANCH: read cell -> 5-cell counter (0/1/5) -> branch gate + spacing-5 clear."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
import vn29

S = {v: k for k, v in vn29.NAMES.items()}


def run_read_counter(mode, steps=15):
    """Wire register east read (0,2) -> 5-cell counter (0,3..7) terminated by (0,8)=T020."""
    g = vn29.Grid()
    if mode == "HOLD":
        init = {(0, 0): "T001", (0, 1): "C11", (1, 1): "T021", (1, 0): "T011"}
    else:
        init = {(0, 0): "T000", (0, 1): "C00", (1, 1): "T020", (1, 0): "T010"}
    for (r, c), st in init.items():
        g.set(r, c, S[st])
    # Read cell (0,2) -> 5-cell counter (0,3..7), terminated by (0,8)=T020
    for c in range(2, 8):
        g.set(0, c, S["T000"])
    g.set(0, 8, S["T020"])

    for t in range(1, steps + 1):
        if mode == "RING" and t == 1:
            g.set(0, -1, S["T001"])
        else:
            g.set(0, -1, S["U"])
        g.step()

    # Count excited cells in the 5-cell counter (0, 3..7) at end of window
    cnt = sum(1 for c in range(3, 8) if g.get(0, c) == S["T001"])
    branch_out = vn29.NAMES[g.get(0, 7)] == "T001"
    return cnt, branch_out


def main():
    c_dead, b_dead = run_read_counter("DEAD")
    c_ring, b_ring = run_read_counter("RING")
    c_hold, b_hold = run_read_counter("HOLD")
    assert c_dead == 0 and c_ring == 1 and c_hold == 5, f"counts: {c_dead}, {c_ring}, {c_hold}"
    print(f"RCB-0 counter states: DEAD={c_dead}, RING={c_ring}, HOLD={c_hold}  ok")
    assert (not b_dead) and (not b_ring) and b_hold, f"branch: {b_dead}, {b_ring}, {b_hold}"
    print(f"RCB-1 branch out (0,7)==T001: DEAD={b_dead}, RING={b_ring}, HOLD={b_hold}  ok")

    # RCB-2: spacing-5 T101 into cell 0 clears HOLD to full quiescent at t=25
    g = vn29.Grid()
    for (r, c), st in {(0, 0): "T001", (0, 1): "C11", (1, 1): "T021", (1, 0): "T011"}.items():
        g.set(r, c, S[st])
    for t in range(1, 26):
        g.set(0, -1, S["T101"] if t % 5 == 1 else S["U"])
        g.step()
    reg = tuple(vn29.NAMES[g.get(r, c)] for r, c in [(0, 0), (0, 1), (1, 1), (1, 0)])
    assert reg == ("T000", "C00", "T020", "T010"), f"RCB-2 clear failed: {reg}"
    print(f"RCB-2 spacing-5 clear from HOLD: reg={reg}  ok")
    print("GATE READ-COUNT-BRANCH: PASS (3 of 3)")


if __name__ == "__main__":
    main()
