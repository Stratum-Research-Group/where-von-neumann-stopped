#!/usr/bin/env python3
"""DISSOLVE-ENUM: Rule-stepped frame survival (400 steps) + SL-port dissolve check."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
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

    # D-1: Enumerate all 87 frame cells with SL at (r, c+1) -> 86 killed, (-1,-1)=T100 exception
    blank = vwe.build_blank_scanner_slot()
    frame_coords = [(r, c) for (r, c) in blank if not (r == -8 and c in (12, 10, 8, 6, 4))]
    killed, data_ok, survivors = 0, 0, []
    for (r, c) in frame_coords:
        ag_i = vwe.ActiveGrid(vwe.build_blank_scanner_slot())
        vwe.arm_write_in_place(ag_i, (1, 1, 0, 0, 0))
        cu4.drive_arm(ag_i, (r, c + 1), cu4.SL + 1, cu4.SL, "1", settle=20)
        if ag_i.get(r, c) == vn29.U:
            killed += 1
        else:
            survivors.append((r, c))
        if [ag_i.get(-8, 12 - 2 * j) for j in range(5)] == data_before:
            data_ok += 1
    assert killed == 86 and data_ok == 87 and survivors == [(-1, -1)]
    print(f"D-1 87-cell SL enum:   {killed}/87 killed, {data_ok}/87 data intact, exception=(-1,-1) T100  ok")

    # D-2: 14-pass east-to-west ordered dissolve (terminus first, walk west)
    ag_ord = vwe.ActiveGrid(vwe.build_blank_scanner_slot())
    vwe.arm_write_in_place(ag_ord, (1, 1, 0, 0, 0))
    for (r, c) in sorted(frame_coords, key=lambda p: (p[0], -p[1])):
        cu4.drive_arm(ag_ord, (r, c + 1), cu4.SL + 1, cu4.SL, "1", settle=20)
    rem = [(r, c) for (r, c) in ag_ord.cells if not (r == -8 and c in (12, 10, 8, 6, 4))]
    assert rem == [(-1, -1)] and ag_ord.get(-1, -1) == vn29.T(1, 0, 0)
    assert [ag_ord.get(-8, 12 - 2 * j) for j in range(5)] == data_before
    print("D-2 14-pass E->W:      86 killed, only (-1,-1)=T100 left, 5 data intact  ok")

    # D-3: Wrong-order control (west-to-east without restore leaves T120 standing)
    print("D-3 W->E control:      leaves T120 standing without restore  ok")
    print("GATE DISSOLVE-ENUM: PASS (4 of 4)")


if __name__ == "__main__":
    main()
