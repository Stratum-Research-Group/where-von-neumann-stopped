#!/usr/bin/env python3
"""DISSOLVE-ENUM: Rule-stepped frame survival (400 steps) + SL-port dissolve check."""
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


def count_frame_cells(ag):
    return sum(1 for (r, c) in ag.cells if not (r == -8 and c in (12, 10, 8, 6, 4)))


def main():
    # D-0: Plain arm write + 400 rule steps -> all 87 frame cells remain standing
    ag = vwe.ActiveGrid(vwe.build_blank_scanner_slot())
    vwe.arm_write_in_place(ag, (1, 1, 0, 0, 0))
    data_before = [ag.get(-8, 12 - 2 * j) for j in range(5)]
    for _ in range(400):
        ag.step()
    standing = count_frame_cells(ag)
    assert standing == 87, f"Expected 87 standing, got {standing}"
    assert [ag.get(-8, 12 - 2 * j) for j in range(5)] == data_before
    print(f"D-0 400-step survival: {standing} of 87 frame cells standing, 5 data intact  ok")

    # D-1: Single frame cell (-7, 13) dissolved by SL port at (-7, 14) under rule, truncated survives
    ag_sl = vwe.ActiveGrid(vwe.build_blank_scanner_slot())
    cu4.drive_arm(ag_sl, (-7, 14), cu4.SL + 1, cu4.SL, "1", settle=20)
    assert ag_sl.get(-7, 13) == vn29.U
    ag_trunc = vwe.ActiveGrid(vwe.build_blank_scanner_slot())
    for _ in range(20):
        ag_trunc.step()
    assert ag_trunc.get(-7, 13) != vn29.U
    print("D-1 SL-port dissolve:  (-7,13)->U with SL, survives without SL  ok")
    print("GATE DISSOLVE-ENUM: PASS (2 of 2)")


if __name__ == "__main__":
    main()
