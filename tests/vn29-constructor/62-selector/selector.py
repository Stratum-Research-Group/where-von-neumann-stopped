#!/usr/bin/env python3
"""SELECTOR: 4-slot tape selector on a shared bus with 2x2 ring-vs-hold address registers."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
import vn29

S = {v: k for k, v in vn29.NAMES.items()}
SLOT_COLS = [2, 7, 12, 17]


def run_selector(addr, cut_slot2=False, steps=35):
    """Drive shared bus; open `addr` slot via 6-step hold, keep others closed via out-of-phase 1-step ring."""
    g = vn29.Grid()
    for (r, c), st in {(0, -3): "T000", (0, -2): "C00", (1, -2): "T020", (1, -3): "T010", (0, -1): "T000"}.items():
        g.set(r, c, S[st])
    for c in range(0, 18):
        g.set(0, c, S["T000"])
    for k, sc in enumerate(SLOT_COLS):
        g.set(0, sc, S["C00"])
        g.set(-1, sc, S["T010"])
        g.set(-2, sc, S["C00"])
        g.set(-3, sc, S["T010"])
        g.set(-2, sc + 1, S["T020"])
        if k == addr:
            # Selected slot: 2x2 register in saturated HOLD state
            g.set(-2, sc + 2, S["C11"])
            g.set(-3, sc + 2, S["T001"])
            g.set(-3, sc + 3, S["T031"])
            g.set(-2, sc + 3, S["T021"])
        else:
            # Unselected slots: 2x2 register in quiescent/ring state
            g.set(-2, sc + 2, S["C00"])
            g.set(-3, sc + 2, S["T000"])
            g.set(-3, sc + 3, S["T030"])
            g.set(-2, sc + 3, S["T020"])
    if cut_slot2:
        g.set(0, 11, S["T020"])  # blocker on bus before slot 2

    fires = [[] for _ in range(4)]
    for t in range(1, steps + 1):
        # Stepping loop drives ONLY the shared bus clock; no Python addr logic
        g.set(0, -4, S["T001"] if t == 1 else S["U"])
        g.step()
        for k, sc in enumerate(SLOT_COLS):
            if g.get(-3, sc) == S["T011"]:
                fires[k].append(t)
    return fires


def main():
    for a in range(4):
        fires = run_selector(a)
        assert len(fires[a]) >= 2, f"SEL-{a} selected slot did not fire: {fires}"
        for k in range(4):
            if k != a:
                assert fires[k] == [], f"SEL-{a} unselected slot {k} fired: {fires}"
        print(f"SEL-{a} addr={a}: slot[{a}]={fires[a]}, others=[]  ok")

    fires_cut = run_selector(2, cut_slot2=True)
    assert fires_cut[2] == [], f"SEL-4 cut failed: {fires_cut}"
    fires_cut_0 = run_selector(0, cut_slot2=True)
    fires_cut_1 = run_selector(1, cut_slot2=True)
    assert len(fires_cut_0[0]) >= 2 and len(fires_cut_1[1]) >= 2, (
        f"SEL-4 upstream slots stopped firing: slot0={fires_cut_0[0]}, slot1={fires_cut_1[1]}"
    )
    print(f"SEL-4 cut bus before slot 2: slot[2]=[], slot[0]={fires_cut_0[0]}, slot[1]={fires_cut_1[1]}  ok")
    print("GATE SELECTOR: PASS (5 of 5)")


if __name__ == "__main__":
    main()
