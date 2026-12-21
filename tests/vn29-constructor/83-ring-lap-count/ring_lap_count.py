#!/usr/bin/env python3
"""RING-LAP-COUNT: closed 4-phase ring with cell-driven 2-lap stop (0 Python conditions)."""
import os
import sys

def _find_repo():
    d = os.path.dirname(os.path.abspath(__file__))
    while d != os.path.dirname(d):
        if os.path.isdir(os.path.join(d, "tests", "vn29-constructor", "13-timedoubling-and-cu")):
            return d
        d = os.path.dirname(d)
    return os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))


REPO = os.environ.get("WVNS_REPO", _find_repo())
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
import vn29

S = {v: k for k, v in vn29.NAMES.items()}


def run_ring_laps(cut_lap_stop=False, steps=60):
    """Run a 20-cell closed ring; a cell-driven 40-step killer opens (1,0) after 2 laps."""
    g = vn29.Grid()
    # Closed 20-cell loop on rows 0..1: (0,0..9) east, (1,9..0) west
    for c in range(0, 9):
        g.set(0, c, S["T000"])
    g.set(0, 9, S["T030"])  # turn south to (1,9)
    for c in range(9, 0, -1):
        g.set(1, c, S["T020"])
    g.set(1, 0, S["T010"])  # turn north to (0,0)

    # Cell-driven lap stop: 35-cell T120 special delay chain from (2, 35) west to (2, 0)=T110 (north into (1,0))
    for c in range(1, 36):
        g.set(2, c, S["T120"])
    g.set(2, 0, S["T110"])  # points north at (1,0)
    if cut_lap_stop:
        g.set(2, 18, S["T100"])  # blocker pointing east, breaking the lap-stop wire

    g.set(2, 36, S["T121"])  # t=0 start of lap-stop timer
    g.set(0, 0, S["T001"])   # t=0 start of ring lap 1

    adv_fires = []
    for t in range(1, steps + 1):
        g.step()
        if g.get(0, 9) == S["T031"]:
            adv_fires.append(t)
    return adv_fires


def main():
    f_ok = run_ring_laps(cut_lap_stop=False, steps=60)
    assert f_ok == [9, 29], f"RLC-0 failed: expected [9, 29], got {f_ok}"
    print(f"RLC-0 cell-driven 2-lap stop: ADVANCE fires={f_ok} (2 laps, stopped)  ok")

    f_brk = run_ring_laps(cut_lap_stop=True, steps=60)
    assert f_brk == [9, 29, 49], f"RLC-1 break failed: {f_brk}"
    print(f"RLC-1 cut lap-stop wire:      ADVANCE fires={f_brk} (continues past 2 laps)  ok")
    print("GATE RING-LAP-COUNT: PASS (2 of 2)")


if __name__ == "__main__":
    main()
