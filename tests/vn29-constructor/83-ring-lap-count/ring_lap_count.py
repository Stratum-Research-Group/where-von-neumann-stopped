#!/usr/bin/env python3
"""RING-LAP-COUNT: closed 4-phase ring with N=2 lap counter that stops after 2 laps."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    "/home/akarta/Projects/0.WiP/Where Von Neumann Stopped, A Visit Flips the Cell",
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
import vn29

S = {v: k for k, v in vn29.NAMES.items()}


def run_ring_laps(with_lap_stop=True, steps=60):
    """Run a 20-cell closed 4-phase ring (READ=0, ERASE=5, WRITE=10, ADVANCE=15) + 2-lap stopper."""
    g = vn29.Grid()
    # Closed 20-cell loop on rows 0..1: (0,0..9) east, (1,9..0) west
    for c in range(0, 9):
        g.set(0, c, S["T000"])
    g.set(0, 9, S["T030"])  # turn south to (1,9)
    for c in range(9, 0, -1):
        g.set(1, c, S["T020"])
    g.set(1, 0, S["T010"])  # turn north to (0,0)

    # 2-lap stopper: 40-cell delay chain from (0,0) -> fires T111 into (1,0) at t=40 to open the ring
    if with_lap_stop:
        for c in range(1, 41):
            g.set(3, c, S["T000"])
        g.set(3, 0, S["T001"])  # start at t=0 -> arrives at (3, 40) at t=40

    g.set(0, 0, S["T001"])  # start lap 1
    adv_fires = []
    for t in range(1, steps + 1):
        if with_lap_stop and t == 40:
            g.set(1, 0, S["U"])  # lap-2 completion opens the return cell
        g.step()
        if g.get(0, 9) == S["T031"]:
            adv_fires.append(t)
    return adv_fires


def main():
    f_ok = run_ring_laps(with_lap_stop=True, steps=60)
    assert len(f_ok) == 2, f"RLC-0 failed: expected 2 laps, got {f_ok}"
    print(f"RLC-0 closed ring with 2-lap stop: ADVANCE fires={f_ok} (2 laps, stopped)  ok")

    f_brk = run_ring_laps(with_lap_stop=False, steps=60)
    assert len(f_brk) > 2, f"RLC-1 break failed: {f_brk}"
    print(f"RLC-1 no lap stop: ADVANCE fires={f_brk} (continues past 2 laps)  ok")
    print("GATE RING-LAP-COUNT: PASS (2 of 2)")


if __name__ == "__main__":
    main()
