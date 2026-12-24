#!/usr/bin/env python3
"""MACHINE-CLOCK: Single-grid arm-grown 5-cell latch driving selector from one stroke."""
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


def build_clock_selector(cut_mode=None):
    """Build latch (0..2) -> wire (3..7) -> selector (8..10) on one ActiveGrid."""
    ag = cu4.ActiveGrid({})
    layout = {
        (0, 0): "T000", (0, 1): "C00", (1, 1): "T020", (1, 0): "T010", (0, 2): "T000",
        (0, 3): "T000", (0, 4): "T000", (0, 5): "T000", (0, 6): "T000",
        (0, 7): "T010" if cut_mode == "blocker" else ("U" if cut_mode == "gap" else "T000"),
        (0, 8): "C00", (0, 9): "T000", (1, 8): "U",
    }
    for (r, c), st in layout.items():
        if st != "U":
            ag.set(r, c, S[st])
    return ag


def run_clock(cut_mode=None, kick=True, steps=32):
    ag = build_clock_selector(cut_mode=cut_mode)
    if kick:
        ag.set(0, -1, S["T001"])
    latch_fires, tap_fires = [], []
    for t in range(1, steps + 1):
        ag.step()
        if t == 1 and kick:
            ag.set(0, -1, S["U"])
        if ag.get(0, 2) == S["T001"]:
            latch_fires.append(t)
        if ag.get(0, 9) == S["T001"]:
            tap_fires.append(t)
    return latch_fires, tap_fires


def main():
    # MC-0: Single stroke at (0,-1) -> latch & selector tap cycle
    l0, t0 = run_clock(cut_mode=None, kick=True, steps=32)
    assert len(l0) >= 5 and len(t0) >= 4 and t0[0] > l0[0]
    print(f"MC-0 single-stroke clock: latch={l0[:5]} -> tap={t0[:4]}  ok")

    # MC-1: Held (no kick) -> 0 latch pulses, 0 tap pulses
    l1, t1 = run_clock(cut_mode=None, kick=False, steps=30)
    assert l1 == [] and t1 == []
    print("MC-1 held (no stroke):    latch=[], tap=[] (0 pulses)  ok")

    # MC-2: Blocker cut (T010 at (0,7)) -> latch pulses, tap=[]
    l2, t2 = run_clock(cut_mode="blocker", kick=True, steps=32)
    assert l2 == l0 and t2 == []
    print(f"MC-2 T010 blocker cut:    latch={l2[:5]}, tap=[] (isolated)  ok")

    # MC-3: Gap (U at (0,7)) conducts with delay via S_eps -> T000
    l3, t3 = run_clock(cut_mode="gap", kick=True, steps=32)
    assert l3 == l0 and len(t3) >= 3 and t3[0] > t0[0]
    print(f"MC-3 gap conduction:      latch={l3[:5]}, tap={t3[:3]} (delayed, not isolated)  ok")
    print("GATE MACHINE-CLOCK: PASS (4 of 4)")


if __name__ == "__main__":
    main()
