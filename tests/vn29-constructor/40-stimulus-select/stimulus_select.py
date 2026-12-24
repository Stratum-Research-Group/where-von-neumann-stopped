#!/usr/bin/env python3
"""STIMULUS-SELECT: Arm-grown quiescent T000 driven to T001 by stimulus -> selector tap."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "cu"))
import vn29
import cu4_repro_small as cu4

S = {v: k for k, v in vn29.NAMES.items()}


def main():
    # SS-0: Grow quiescent T000 at (0, 3) via arm, then drive with single T001 stimulus
    ag = cu4.ActiveGrid({})
    cu4.drive_arm(ag, (0, 2), cu4.OR + 1, cu4.OR, cu4.GROW_CODE["T000"], settle=20)
    assert ag.get(0, 3) == S["T000"]
    ag.set(0, 4, S["C00"])
    ag.set(0, 5, S["T000"])  # tap
    ag.set(1, 4, S["U"])     # open blocker

    ag.set(0, 2, S["T001"])  # single stimulus
    entry_states, tap_fires = [], []
    for t in range(1, 7):
        ag.step()
        entry_states.append(vn29.NAMES[ag.get(0, 3)])
        if ag.get(0, 5) == S["T001"]:
            tap_fires.append(t)
    assert entry_states[0] == "T001" and entry_states[1] == "T000" and tap_fires == [4]
    print(f"SS-0 arm-grown T000->T001: entry={entry_states[:3]}, tap={tap_fires}  ok")

    # SS-1: Blocked (T010) -> 0 tap fires
    ag_blk = cu4.ActiveGrid({})
    cu4.drive_arm(ag_blk, (0, 2), cu4.OR + 1, cu4.OR, cu4.GROW_CODE["T000"], settle=20)
    ag_blk.set(0, 4, S["C00"])
    ag_blk.set(0, 5, S["T000"])
    ag_blk.set(1, 4, S["T010"])
    ag_blk.set(0, 2, S["T001"])
    blk_fires = []
    for t in range(1, 7):
        ag_blk.step()
        if ag_blk.get(0, 5) == S["T001"]:
            blk_fires.append(t)
    assert blk_fires == []
    print("SS-1 blocked (T010):       tap=[] (0 fires)  ok")

    # SS-2: Period-5 latch re-excites selector tap repeatedly
    g = vn29.Grid()
    for (r, c), st in {
        (0, 0): "T000", (0, 1): "C00", (1, 1): "T020", (1, 0): "T010", (0, 2): "T000",
        (0, 3): "C00", (0, 4): "T000", (1, 3): "U",
    }.items():
        g.set(r, c, S[st])
    g.set(0, -1, S["T001"])
    latch_taps = [t for t in range(1, 20) if (g.step() or True) and g.get(0, 4) == S["T001"]]
    assert latch_taps == [7, 12, 17]
    print(f"SS-2 period-5 re-excite:   tap={latch_taps}  ok")
    print("GATE STIMULUS-SELECT: PASS (3 of 3)")


if __name__ == "__main__":
    main()
