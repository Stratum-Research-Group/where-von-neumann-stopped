#!/usr/bin/env python3
"""LATCH-SELECTOR: 5-cell C00 latch driving a GATE-1 selector tap directly in cells."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
import vn29

S = {v: k for k, v in vn29.NAMES.items()}


def is_excited(st):
    if vn29.is_T(st):
        return vn29.t_parts(st)[2] == 1
    if vn29.is_C(st):
        return vn29.c_parts(st)[0] == 1
    return False


def run_latch_to_selector(blocker_state, steps=20):
    g = vn29.Grid()
    # 5-cell C00 latch
    for (r, c), st in {
        (0, 0): "T000", (0, 1): "C00", (1, 1): "T020", (1, 0): "T010", (0, 2): "T000"
    }.items():
        g.set(r, c, S[st])
    # Selector node directly coupled to latch output (0, 2)
    g.set(0, 3, S["C00"])
    g.set(0, 4, S["T000"])  # selector tap
    g.set(1, 3, S[blocker_state])  # U = open, T010 = blocked

    g.set(0, -1, S["T001"])  # single kick
    latch_fires, tap_fires = [], []
    for t in range(1, steps + 1):
        g.step()
        if is_excited(g.get(0, 2)):
            latch_fires.append(t)
        if is_excited(g.get(0, 4)):
            tap_fires.append(t)
    return latch_fires, tap_fires


def main():
    # LS-0: open blocker (U) -> latch drives selector tap repeatedly
    l_open, t_open = run_latch_to_selector("U", steps=20)
    assert len(l_open) >= 3 and len(t_open) >= 3, f"LS-0 failed: {l_open}, {t_open}"
    print(f"LS-0 open blocker (U):     latch={l_open} -> tap={t_open}  ok")

    # LS-1: blocked (T010) -> latch keeps oscillating, 0 pulses reach tap
    l_blk, t_blk = run_latch_to_selector("T010", steps=20)
    assert l_blk == l_open and t_blk == [], f"LS-1 failed: {l_blk}, {t_blk}"
    print(f"LS-1 blocked (T010):       latch={l_blk} -> tap={t_blk} (0 pulses)  ok")
    print("GATE LATCH-SELECTOR: PASS (2 of 2)")


if __name__ == "__main__":
    main()
