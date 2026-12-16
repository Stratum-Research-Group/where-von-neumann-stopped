#!/usr/bin/env python3
"""G-ADVANCE: two-step arm advance writes two offspring cells with 0 Python writes after t=0."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    "/home/akarta/Projects/0.WiP/Where Von Neumann Stopped, A Visit Flips the Cell",
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
import vn29

S = {v: k for k, v in vn29.NAMES.items()}


def run_two_advances(second_advance=True):
    """Write (-20, -5) and (-20, -4) via two arm advances; 0 Python writes after t=0."""
    g = vn29.Grid()
    # Arm row -19: (-19, -5)=T010 (writes (-20, -5)), (-19, -4)=T010 (writes (-20, -4))
    g.set(-19, -5, S["T010"])
    g.set(-19, -4, S["T010"])

    # Delivery pulses at t=0: (-18, -5)=T011 (1st write)
    g.set(-18, -5, S["T011"])
    # Second advance pulse at (-18, -4) via a 10-cell T010 delay chain from (-8, -4)
    if second_advance:
        for r in range(-8, -19, -1):
            g.set(r, -4, S["T010"])
        g.set(-8, -4, S["T011"])

    for _ in range(25):
        g.step()

    return vn29.NAMES[g.get(-20, -5)], vn29.NAMES[g.get(-20, -4)]


def main():
    c1, c2 = run_two_advances(second_advance=True)
    assert c1 == "T000" and c2 == "T000", f"G-ADVANCE failed: c1={c1}, c2={c2}"
    print(f"GA-0 two advances: (-20,-5)={c1}, (-20,-4)={c2} (0 Python writes after t=0)  ok")

    b1, b2 = run_two_advances(second_advance=False)
    assert b1 == "T000" and b2 == "U", f"GA-1 break failed: b1={b1}, b2={b2}"
    print(f"GA-1 no second advance break: (-20,-5)={b1}, (-20,-4)={b2}  ok")
    print("GATE G-ADVANCE: PASS (2 of 2)")


if __name__ == "__main__":
    main()
