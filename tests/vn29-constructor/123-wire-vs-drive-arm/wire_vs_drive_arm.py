#!/usr/bin/env python3
"""WIRE-VS-DRIVE-ARM: 1 pulse over a CA wire reproduces drive_arm(..., '1') cell-for-cell."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "cu"))
import cu4_repro_small as cu4


def main():
    origin_tip = {(0, 0): cu4.SR, (0, 1): cu4.SR, (1, 0): cu4.OR, (1, 1): cu4.OU}

    # Reference: drive_arm 1 pulse ("1") on O_PORT
    ag_ref = cu4.ActiveGrid(dict(origin_tip))
    cu4.drive_arm(ag_ref, cu4.O_PORT, cu4.OR + 1, cu4.OR, "1")
    ref_tip = {k: ag_ref.get(*k) for k in origin_tip}

    # Wire: 1 pulse arrives at O_PORT (1, -1) from (1, -2) = T001
    ag_wire = cu4.ActiveGrid(dict(origin_tip))
    ag_wire.set(1, -1, cu4.OR)      # O_PORT wire cell
    ag_wire.set(1, -2, cu4.OR + 1)  # single trigger pulse
    for _ in range(7):
        ag_wire.step()
    wire_tip = {k: ag_wire.get(*k) for k in origin_tip}

    assert wire_tip == ref_tip, f"WVDA-0 mismatch: wire={wire_tip} vs ref={ref_tip}"
    print("WVDA-0 1-pulse CA wire == drive_arm(..., '1') cell-for-cell on origin_tip  ok")

    # WVDA-1: sever wire cell (1, -1) -> origin_tip unchanged (!= ref_tip)
    ag_sev = cu4.ActiveGrid(dict(origin_tip))
    ag_sev.set(1, -1, cu4.U)
    ag_sev.set(1, -2, cu4.OR + 1)
    for _ in range(7):
        ag_sev.step()
    sev_tip = {k: ag_sev.get(*k) for k in origin_tip}
    assert sev_tip == origin_tip and sev_tip != ref_tip, "WVDA-1 severed wire still drove port"
    print("WVDA-1 severed wire -> origin_tip unchanged (!= drive_arm)  ok")
    print("GATE WIRE-VS-DRIVE-ARM: PASS (2 of 2)")


if __name__ == "__main__":
    main()
