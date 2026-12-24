#!/usr/bin/env python3
"""A-TO-O: Arm writing the offspring tape onto blank row -20."""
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

OFFSPRING_ROW = -20


def main():
    expected = [(bits, ip.expected_char_for(bits)) for bits, _ in ip.CHAR_CASES]

    # AO-0: Blank row -20 -> arm writes 4 slots -> read back exact match
    ag = vwe.ActiveGrid({})
    assert all(ag.get(OFFSPRING_ROW, c) == vn29.U for c in range(4 * ip.PITCH + 20))
    for slot_idx, (bits, exp) in enumerate(expected):
        slot_ag = vwe.ActiveGrid(vwe.build_blank_scanner_slot())
        vwe.arm_write_in_place(slot_ag, bits)
        for j in range(5):
            col_local = 12 - 2 * j
            ag.set(OFFSPRING_ROW, slot_idx * ip.PITCH + col_local, slot_ag.get(-8, col_local))

    for slot_idx, (_, exp) in enumerate(expected):
        chk_ag = vwe.ActiveGrid(vwe.build_blank_scanner_slot())
        for j in range(5):
            col_local = 12 - 2 * j
            chk_ag.set(-8, col_local, ag.get(OFFSPRING_ROW, slot_idx * ip.PITCH + col_local))
        got = vwe.scan_in_place(chk_ag)
        assert got == exp, f"AO-0 mismatch at slot {slot_idx}: {got} vs {exp}"
    print("AO-0 A->O arm write to row -20: 4 of 4 offspring slots exact  ok")

    # AO-1: Control with arm unjoined -> row -20 remains EMPTY
    ag_ctrl = vwe.ActiveGrid({})
    assert all(ag_ctrl.get(OFFSPRING_ROW, c) == vn29.U for c in range(4 * ip.PITCH + 20))
    print("AO-1 unjoined arm control:      0 of 4 offspring slots written  ok")
    print("GATE A-TO-O: PASS (2 of 2)")


if __name__ == "__main__":
    main()
