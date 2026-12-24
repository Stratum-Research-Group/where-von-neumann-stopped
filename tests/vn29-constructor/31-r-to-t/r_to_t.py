#!/usr/bin/env python3
"""R-TO-T: Erase organ reaching the real framed tape through port 13's north."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "15-tape-write-erase"))
import vn29
import verify_write_erase as vwe

S = {v: k for k, v in vn29.NAMES.items()}


def reroute_port13_north(ag):
    """Apply FRAME-ACCESS reroute to free (-7, 13) north of port (-8, 13)."""
    ag.set(-7, 13, S["U"])
    ag.set(-6, 12, S["T010"])
    ag.set(-6, 13, S["T020"])


def main():
    # RT-0: Write, reroute (-7, 13), erase in place, and verify EMPTY
    ag = vwe.ActiveGrid(vwe.build_blank_scanner_slot())
    vwe.arm_write_in_place(ag, (1, 0, 0, 0, 0))
    assert vwe.scan_in_place(ag) != "EMPTY"

    ag2 = vwe.ActiveGrid(vwe.build_blank_scanner_slot())
    vwe.arm_write_in_place(ag2, (1, 0, 0, 0, 0))
    reroute_port13_north(ag2)
    assert ag2.get(-7, 13) == S["U"]
    vwe.arm_erase_in_place(ag2)
    assert vwe.scan_in_place(ag2) == "EMPTY"
    print("RT-0 R->T erase via port 13 N: written -> rerouted -> erased -> EMPTY  ok")

    # RT-1: Control with class-0 port (no promotion) -> tape cell T010 survives
    ag_ctrl = vwe.ActiveGrid(vwe.build_blank_scanner_slot())
    vwe.arm_write_in_place(ag_ctrl, (1, 0, 0, 0, 0))
    ag_ctrl.set(-8, 13, S["T020"])  # class 0
    ag_ctrl.set(-7, 13, S["T031"])  # class-0 pulse
    ag_ctrl.step()
    assert ag_ctrl.get(-8, 12) == S["T010"]
    print("RT-1 class-0 port control:     T010 survives unchanged  ok")
    print("GATE R-TO-T: PASS (2 of 2)")


if __name__ == "__main__":
    main()
