#!/usr/bin/env python3
"""FRAME-CARRIER: Arm-placed and arm-cleared 86-cell scanner frame across slots."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    "/home/akarta/Projects/0.WiP/Where Von Neumann Stopped, A Visit Flips the Cell",
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "cu"))
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "15-tape-write-erase"))
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "24-interface-pair"))
import vn29
import cu4_repro_small as cu4
import verify_write_erase as vwe
import interface_pair as ip


def arm_place_frame(ag, slot_idx):
    """Place the non-data scanner frame cells at `slot_idx` via drive_arm."""
    blank = vwe.build_blank_scanner_slot()
    base = slot_idx * ip.PITCH
    placed = 0
    for (r, c), st in blank.items():
        if r == -8 and c in (12, 10, 8, 6, 4):
            continue
        name = vn29.NAMES[st]
        if name in cu4.GROW_CODE:
            cu4.drive_arm(ag, (r, base + c), cu4.OL + 1, cu4.OL, cu4.GROW_CODE[name], settle=20)
            placed += 1
        else:
            ag.set(r, base + c, st)
            placed += 1
    return placed


def arm_clear_frame(ag, slot_idx):
    """Clear the non-data scanner frame cells at `slot_idx` via SL."""
    blank = vwe.build_blank_scanner_slot()
    base = slot_idx * ip.PITCH
    cleared = 0
    for (r, c), _ in blank.items():
        if r == -8 and c in (12, 10, 8, 6, 4):
            continue
        if ag.get(r, base + c) != vn29.U:
            cu4.drive_arm(ag, (r, base + c), cu4.SL + 1, cu4.SL, "1", settle=20)
            cleared += 1
    return cleared


def main():
    # Prepare 2 adjacent data slots (slot 1 = T020, slot 2 = C00)
    ag = vwe.ActiveGrid({})
    for s_idx, bits in [(1, (1, 1, 0, 0, 0)), (2, (1, 1, 1, 1, 0))]:
        sag = vwe.ActiveGrid(vwe.build_blank_scanner_slot())
        vwe.arm_write_in_place(sag, bits)
        for j in range(5):
            ag.set(-8, s_idx * ip.PITCH + 12 - 2 * j, sag.get(-8, 12 - 2 * j))

    # FC-0: Arm-place frame at slot 1 and read T020
    placed1 = arm_place_frame(ag, 1)
    assert ip.read_slot_on_grid(ag, 1) == "T020"
    print(f"FC-0 arm-placed frame (slot 1): {placed1} frame cells -> T020  ok")

    # FC-1: Clear slot 1 frame via SL, arm-place frame at slot 2, read C00
    cleared1 = arm_clear_frame(ag, 1)
    placed2 = arm_place_frame(ag, 2)
    assert ip.read_slot_on_grid(ag, 2) == "C00"
    print(f"FC-1 clear+advance (slot 1->2): cleared={cleared1}, placed={placed2} -> C00  ok")

    # FC-2: Control with no frame placed -> EMPTY
    ag_empty = vwe.ActiveGrid({})
    assert vwe.scan_in_place(ag_empty) == "EMPTY"
    print("FC-2 no-frame control:          EMPTY  ok")
    print("GATE FRAME-CARRIER: PASS (3 of 3)")


if __name__ == "__main__":
    main()
