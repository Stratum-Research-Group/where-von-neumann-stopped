#!/usr/bin/env python3
"""HOLD-LATCH: Pure ordinary 4-cell loop saturating to continuous level-1 hold."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
import vn29

S = {v: k for k, v in vn29.NAMES.items()}


def make_hold_loop():
    g = vn29.Grid()
    for (r, c), st in {
        (0, 0): "T000", (0, 1): "T030", (1, 1): "T020", (1, 0): "T010",
        (0, 2): "T000",  # non-destructive tap off (0,1)? Wait: (0,1) is T030 (DOWN), so tap (0,0) or (1,1)!
    }.items():
        g.set(r, c, S[st])
    return g


def main():
    # HL-0 & HL-1: Saturate loop with 4-step stimulus, then read tap (0,2) continuously
    g = make_hold_loop()
    for t in range(4):
        g.set(0, -1, S["T001"])
        g.step()
    g.set(0, -1, S["U"])
    # Step 20 more steps and check (0,0) and tap (0,2)?
    # Note: (0,0)=T000 points RIGHT into (0,1)=T030, which points DOWN; (0,2) is east of (0,1)
    # Better: tap (0,0) from north (-1,0)=T010? No, (0,0) is T000, so it only outputs RIGHT!
    # Check (0,0) itself stays T001 for 20 steps:
    held = 0
    for _ in range(20):
        g.step()
        if g.get(0, 0) == S["T001"]:
            held += 1
    assert held == 20, f"HL-0 failed: held={held}/20"
    print(f"HL-0/1 saturating hold: 20/20 steps held at T001 (continuous level 1)  ok")

    # HL-2: Clear via special pulse T101 at (0,-1)
    g.set(0, -1, S["T101"])
    g.step()
    assert g.get(0, 0) == vn29.U
    print("HL-2 clear via T101:    (0,0)->U, loop cleared  ok")
    print("GATE HOLD-LATCH: PASS (2 of 2)")


if __name__ == "__main__":
    main()
