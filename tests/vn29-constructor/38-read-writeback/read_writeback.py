#!/usr/bin/env python3
"""READ-WRITEBACK (Option 2): In-place scan_in_place + arm_write_in_place + neighbour check."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "15-tape-write-erase"))
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "24-interface-pair"))
import verify_write_erase as vwe
import interface_pair as ip


def restore_frame_in_place(ag):
    """Restore scanner frame cells on `ag` in place without touching row -8 data cells."""
    blank = vwe.build_blank_scanner_slot()
    for (r, c), st in blank.items():
        if r != -8:
            ag.set(r, c, st)


def read_with_writeback_inplace(ag, bits):
    """Destructive scan_in_place, step grid, restore frame in place, arm_write_in_place."""
    val = vwe.scan_in_place(ag)
    ag.step()
    restore_frame_in_place(ag)
    vwe.arm_write_in_place(ag, bits)
    return val


def main():
    bits_t020 = (1, 1, 0, 0, 0)
    bits_1 = (1, 0, 0, 0, 0)

    # WB-0: 3 consecutive in-place read+writeback cycles on the SAME ActiveGrid
    ag = vwe.ActiveGrid(vwe.build_blank_scanner_slot())
    vwe.arm_write_in_place(ag, bits_t020)
    v1 = read_with_writeback_inplace(ag, bits_t020)
    v2 = read_with_writeback_inplace(ag, bits_t020)
    v3 = read_with_writeback_inplace(ag, bits_t020)
    assert v1 == v2 == v3 == "T020", f"WB-0 failed: {(v1, v2, v3)}"
    print(f"WB-0 3x in-place writeback: {v1}, {v2}, {v3} (same ActiveGrid)  ok")

    # WB-1: Control without write-back -> 2nd read returns EMPTY
    ag_ctrl = vwe.ActiveGrid(vwe.build_blank_scanner_slot())
    vwe.arm_write_in_place(ag_ctrl, bits_t020)
    c1 = vwe.scan_in_place(ag_ctrl)
    c2 = vwe.scan_in_place(ag_ctrl)
    assert c1 == "T020" and c2 == "EMPTY", f"WB-1 failed: {(c1, c2)}"
    print(f"WB-1 no-writeback ctrl:     read1={c1}, read2={c2}  ok")

    # WB-2: Cleared-bit overwrite (C00 (1,1,1,1,0) -> T020 (1,1,0,0,0)) via arm_write_in_place SL
    bits_c00 = (1, 1, 1, 1, 0)
    restore_frame_in_place(ag)
    vwe.arm_write_in_place(ag, bits_c00)
    assert vwe.scan_in_place(ag) == "C00"
    restore_frame_in_place(ag)
    vwe.arm_write_in_place(ag, bits_t020)
    got_t020 = vwe.scan_in_place(ag)
    assert got_t020 == "T020", f"WB-2 failed: {got_t020}"
    print(f"WB-2 cleared-bit SL:        C00 -> {got_t020} (bits 2,3 cleared by SL)  ok")

    # WB-3: Neighbour isolation (3 slots at PITCH=22, writeback slot 1, slots 0 & 2 intact)
    nb_ag = vwe.ActiveGrid({})
    for s_idx, b in enumerate([bits_1, bits_t020, bits_1]):
        sag = vwe.ActiveGrid(vwe.build_blank_scanner_slot())
        vwe.arm_write_in_place(sag, b)
        for j in range(5):
            nb_ag.set(-8, s_idx * ip.PITCH + 12 - 2 * j, sag.get(-8, 12 - 2 * j))
    s0_before = [nb_ag.get(-8, 12 - 2 * j) for j in range(5)]
    s2_before = [nb_ag.get(-8, 2 * ip.PITCH + 12 - 2 * j) for j in range(5)]
    # Read+writeback slot 1
    assert ip.read_slot_on_grid(nb_ag, 1) == "T020"
    assert [nb_ag.get(-8, 12 - 2 * j) for j in range(5)] == s0_before
    assert [nb_ag.get(-8, 2 * ip.PITCH + 12 - 2 * j) for j in range(5)] == s2_before
    print("WB-3 neighbour isolation:   slots 0 and 2 unchanged  ok")
    print("GATE READ-WRITEBACK: PASS (4 of 4)")


if __name__ == "__main__":
    main()
