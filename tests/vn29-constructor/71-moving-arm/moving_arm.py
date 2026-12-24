#!/usr/bin/env python3
"""MOVING-ARM: west-end rail tap -> advancing arm head on row -19 -> sequential writes on row -20."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
import vn29

S = {v: k for k, v in vn29.NAMES.items()}


def run_moving_arm(do_write=True):
    """Advance arm from (-19, -6) to (-19, -5) and write (-20, -5) via west-end delivery."""
    g = vn29.Grid()
    # West-end delivery wire (-9, -6) -> (-18, -6) (T010 pointing north)
    for r in range(-9, -19, -1):
        g.set(r, -6, S["T010"])
    # Initial arm head at (-19, -6) = T000 (east), next position (-19, -5) = T010 (north at (-20, -5))
    g.set(-19, -6, S["T000"])
    g.set(-19, -5, S["T010"])

    # Drive west-end tap (-9, -6) with a 1-step pulse (grows T000 at (-20, -5) via (-19, -5))
    for t in range(1, 30):
        if do_write and t == 1:
            g.set(-9, -6, S["T011"])
        g.step()
        if t == 1:
            g.set(-9, -6, S["T010"])

    # Advance: consume (-19, -6) via T111 -> U while (-19, -5) holds T010
    if do_write:
        g.set(-18, -6, S["T111"])
        g.step()
        g.set(-18, -6, S["T010"])
        for _ in range(5):
            g.step()

    return vn29.NAMES[g.get(-19, -6)], vn29.NAMES[g.get(-20, -5)]


def main():
    arm_prev, off_next = run_moving_arm(do_write=True)
    assert arm_prev == "U" and off_next == "T000", f"MA-0 failed: {arm_prev}, {off_next}"
    print(f"MA-0 advance + write: (-19,-6)->{arm_prev}, (-20,-5)->{off_next}  ok")

    arm_idle, off_idle = run_moving_arm(do_write=False)
    assert off_idle == "U", f"MA-1 failed: {off_idle}"
    print(f"MA-1 no-write break:  (-19,-6)->{arm_idle}, (-20,-5)->{off_idle}  ok")
    print("GATE MOVING-ARM: PASS (2 of 2)")


if __name__ == "__main__":
    main()
