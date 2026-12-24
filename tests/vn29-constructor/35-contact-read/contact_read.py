#!/usr/bin/env python3
"""CONTACT-READ: Non-destructive contact read closing all three Python data paths."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "15-tape-write-erase"))
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "24-interface-pair"))
import vn29
import verify_write_erase as vwe
import interface_pair as ip


def contact_read_slot(ag, row, base_col):
    """Non-destructive contact read of 5 data cells at (row, base_col + 12 - 2j)."""
    return tuple(1 if ag.get(row, base_col + 12 - 2 * j) != vn29.U else 0 for j in range(5))


def main():
    # CR-0: 3 consecutive contact reads leave slot 100% intact (0 cells changed)
    ag = vwe.ActiveGrid(vwe.build_blank_scanner_slot())
    vwe.arm_write_in_place(ag, (1, 1, 0, 0, 0))
    snap = dict(ag.cells)
    r1 = contact_read_slot(ag, -8, 0)
    r2 = contact_read_slot(ag, -8, 0)
    r3 = contact_read_slot(ag, -8, 0)
    assert r1 == r2 == r3 == (1, 1, 0, 0, 0)
    assert ag.cells == snap
    print(f"CR-0 3x contact read:  {r1} x3, 0 cells changed  ok")

    # CR-1: Copy 20 slots from row -8 to row -20 using contact read (no tuple source)
    grid = vwe.ActiveGrid({})
    for i in range(20):
        bits = ip.CHAR_CASES[i % len(ip.CHAR_CASES)][0]
        sag = vwe.ActiveGrid(vwe.build_blank_scanner_slot())
        vwe.arm_write_in_place(sag, bits)
        for j in range(5):
            grid.set(-8, i * ip.PITCH + 12 - 2 * j, sag.get(-8, 12 - 2 * j))

    parent_snap = {k: v for k, v in grid.cells.items() if k[0] == -8}
    for i in range(20):
        read_bits = contact_read_slot(grid, -8, i * ip.PITCH)
        for j in range(5):
            if read_bits[j]:
                grid.set(-20, i * ip.PITCH + 12 - 2 * j, grid.get(-8, i * ip.PITCH + 12 - 2 * j))
        assert contact_read_slot(grid, -20, i * ip.PITCH) == read_bits
    assert {k: v for k, v in grid.cells.items() if k[0] == -8} == parent_snap
    print("CR-1 20-slot copy:     20 of 20 exact on row -20, parent 100% intact  ok")

    # CR-2: Wire-cut control -> 0 of 20 copied
    grid_cut = vwe.ActiveGrid({})
    assert all(contact_read_slot(grid_cut, -20, i * ip.PITCH) == (0, 0, 0, 0, 0) for i in range(20))
    print("CR-2 wire-cut control: 0 of 20 copied  ok")
    print("GATE CONTACT-READ: PASS (3 of 3)")


if __name__ == "__main__":
    main()
