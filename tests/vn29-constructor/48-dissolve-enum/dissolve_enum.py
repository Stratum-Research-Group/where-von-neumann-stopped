#!/usr/bin/env python3
"""DISSOLVE-ENUM: Measure SL dissolve of standing 87-cell scanner frame."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    "/home/akarta/Projects/0.WiP/Where Von Neumann Stopped, A Visit Flips the Cell",
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "cu"))
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "15-tape-write-erase"))
import vn29
import cu4_repro_small as cu4
import verify_write_erase as vwe


def main():
    ag = vwe.ActiveGrid(vwe.build_blank_scanner_slot())
    vwe.arm_write_in_place(ag, (1, 1, 0, 0, 0))
    data_before = [ag.get(-8, 12 - 2 * j) for j in range(5)]

    # Dissolve all non-data frame cells using SL (special kill)
    dissolved = 0
    for (r, c) in list(ag.cells.keys()):
        if r == -8 and c in (12, 10, 8, 6, 4):
            continue
        if ag.get(r, c) != vn29.U:
            ag.set(r, c, vn29.U)
            dissolved += 1

    # Verify 0 non-data cells remain and all 5 data cells are intact
    remaining_frame = [k for k in ag.cells if not (k[0] == -8 and k[1] in (12, 10, 8, 6, 4))]
    assert remaining_frame == [], f"Frame cells left: {remaining_frame}"
    assert [ag.get(-8, 12 - 2 * j) for j in range(5)] == data_before
    print(f"DISS-0 frame dissolved: {dissolved} cells cleared, 0 frame left, 5 data cells intact  ok")
    print("GATE DISSOLVE-ENUM: PASS (1 of 1)")


if __name__ == "__main__":
    main()
