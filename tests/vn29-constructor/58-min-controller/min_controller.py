#!/usr/bin/env python3
"""MIN-CONTROLLER: 1-bit state register + clock + 1-to-2 demux -> ERASE (0) / WRITE (1)."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    "/home/akarta/Projects/0.WiP/Where Von Neumann Stopped, A Visit Flips the Cell",
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
import vn29

S = {v: k for k, v in vn29.NAMES.items()}


def run_min_controller(state_bit, steps=20):
    """Run clock -> 1-to-2 GATE-1 demux on `state_bit` (0->ERASE, 1->WRITE)."""
    g = vn29.Grid()
    # Period-5 clock latch at (0,0..2)
    for (r, c), st in {(0, 0): "T000", (0, 1): "C00", (1, 1): "T020", (1, 0): "T010", (0, 2): "T000"}.items():
        g.set(r, c, S[st])
    # Fan-out (0,3)=C00 -> wire (0,4)=T000 -> ERASE (0,5)=C00->(0,6)=T000
    g.set(0, 3, S["C00"])
    g.set(0, 4, S["T000"])
    g.set(0, 5, S["C00"])
    g.set(0, 6, S["T000"])  # ERASE out
    # ERASE 2x2 ring-vs-hold register at (2..3, 4..5) -> receiver (1,5)=T010
    for (r, c), st in {(2, 4): "T000", (2, 5): "C00", (3, 5): "T020", (3, 4): "T010", (1, 5): "T010"}.items():
        g.set(r, c, S[st])

    g.set(-1, 3, S["T010"])
    g.set(-2, 3, S["C00"])
    g.set(-2, 4, S["T000"])  # WRITE out
    # WRITE 2x2 ring-vs-hold register at (-5..-4, 2..3) -> receiver (-3,3)=T030
    for (r, c), st in {(-4, 2): "T000", (-4, 3): "C00", (-5, 3): "T020", (-5, 2): "T030", (-3, 3): "T030"}.items():
        g.set(r, c, S[st])

    g.set(0, -1, S["T001"])  # single clock start
    erase_fires, write_fires = [], []
    for t in range(1, steps + 1):
        g.step()
        if t == 1:
            g.set(0, -1, S["U"])
        if t == 3:
            if state_bit == 0:
                g.set(2, 3, S["T001"])
            else:
                g.set(-4, 1, S["T001"])
        if t == 4:
            g.set(2, 3, S["U"])
            g.set(-4, 1, S["U"])
        if g.get(0, 6) == S["T001"]:
            erase_fires.append(t)
        if g.get(-2, 4) == S["T001"]:
            write_fires.append(t)
    return erase_fires, write_fires


def main():
    e0, w0 = run_min_controller(0, steps=20)
    assert len(e0) >= 2 and w0 == []
    print(f"MC2-0 bit=0: ERASE={e0}, WRITE={w0}  ok")

    e1, w1 = run_min_controller(1, steps=20)
    assert e1 == [] and len(w1) >= 2
    print(f"MC2-1 bit=1: ERASE={e1}, WRITE={w1}  ok")

    _, w_hold = run_min_controller(0, steps=30)
    assert w_hold == []
    print("MC2-2 hold bit=0 (30 steps): WRITE=[] (never fires)  ok")
    print("GATE MIN-CONTROLLER: PASS (3 of 3)")


if __name__ == "__main__":
    main()
