#!/usr/bin/env python3
"""MIN-CONTROLLER: 1-bit 2x2 register (1-step ring vs 6-step hold) + clock + demux -> WRITE."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    "/home/akarta/Projects/0.WiP/Where Von Neumann Stopped, A Visit Flips the Cell",
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
import vn29

S = {v: k for k, v in vn29.NAMES.items()}


def run_min_controller(drive_width, steps=20):
    """Drive single 2x2 register with `drive_width` steps (1=ring, 6=hold); return WRITE fire steps."""
    g = vn29.Grid()
    # Period-5 clock at (0,0..2) -> (0,3)=C00 -> (-1,3)=T010 -> (-2,3)=C00 -> (-2,4)=T000 (WRITE out)
    for (r, c), st in {(0, 0): "T000", (0, 1): "C00", (1, 1): "T020", (1, 0): "T010", (0, 2): "T000"}.items():
        g.set(r, c, S[st])
    g.set(0, 3, S["C00"])
    g.set(-1, 3, S["T010"])
    g.set(-2, 3, S["C00"])
    g.set(-2, 4, S["T000"])  # WRITE out

    # Single 2x2 ring-vs-hold register at (-5..-4, 2..3) -> receiver (-3,3)=T030
    for (r, c), st in {(-4, 2): "T000", (-4, 3): "C00", (-5, 3): "T020", (-5, 2): "T030", (-3, 3): "T030"}.items():
        g.set(r, c, S[st])

    write_fires = []
    for t in range(1, steps + 1):
        g.set(0, -1, S["T001"] if t == 1 else S["U"])
        g.set(-4, 1, S["T001"] if t <= drive_width else S["U"])
        g.step()
        if g.get(-2, 4) == S["T001"]:
            write_fires.append(t)
    return write_fires


def main():
    w_ring = run_min_controller(1, steps=20)
    assert w_ring == []
    print(f"MC2-0 drive=1 (ring): WRITE={w_ring}  ok")

    w_hold = run_min_controller(6, steps=20)
    assert len(w_hold) >= 2
    print(f"MC2-1 drive=6 (hold): WRITE={w_hold}  ok")

    w_ring_30 = run_min_controller(1, steps=30)
    assert w_ring_30 == []
    print("MC2-2 hold ring (30 steps): WRITE=[] (never fires)  ok")

    # MC2-3: start ringing (drive=1), flip to hold via completion burst at t=11..15
    g = vn29.Grid()
    for (r, c), st in {(0, 0): "T000", (0, 1): "C00", (1, 1): "T020", (1, 0): "T010", (0, 2): "T000"}.items():
        g.set(r, c, S[st])
    g.set(0, 3, S["C00"])
    g.set(-1, 3, S["T010"])
    g.set(-2, 3, S["C00"])
    g.set(-2, 4, S["T000"])
    for (r, c), st in {(-4, 2): "T000", (-4, 3): "C00", (-5, 3): "T020", (-5, 2): "T030", (-3, 3): "T030"}.items():
        g.set(r, c, S[st])
    w_flip = []
    for t in range(1, 36):
        g.set(0, -1, S["T001"] if t == 1 else S["U"])
        g.set(-4, 1, S["T001"] if (t == 1 or 11 <= t <= 15) else S["U"])
        g.step()
        if g.get(-2, 4) == S["T001"]:
            w_flip.append(t)
    assert w_flip == [20, 25, 30, 35], f"expected [20,25,30,35], got {w_flip}"
    print(f"MC2-3 flip ring->hold at t=11..15: WRITE={w_flip}  ok")
    print("GATE MIN-CONTROLLER: PASS (4 of 4)")


if __name__ == "__main__":
    main()
