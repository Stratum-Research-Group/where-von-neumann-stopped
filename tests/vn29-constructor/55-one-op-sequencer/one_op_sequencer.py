#!/usr/bin/env python3
"""ONE-OP-SEQUENCER: 3-phase READ -> ERASE -> WRITE sequence on one slot."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "15-tape-write-erase"))
import verify_write_erase as vwe


def restore_frame(ag):
    blank = vwe.build_blank_scanner_slot()
    for (r, c), st in blank.items():
        if r != -8:
            ag.set(r, c, st)


def main():
    bits_c00 = (1, 1, 1, 1, 0)
    bits_t020 = (1, 1, 0, 0, 0)

    # SEQ-0: READ (C00) -> ERASE (EMPTY) -> WRITE (T020)
    ag = vwe.ActiveGrid(vwe.build_blank_scanner_slot())
    vwe.arm_write_in_place(ag, bits_c00)
    r1 = vwe.scan_in_place(ag)
    assert r1 == "C00"

    restore_frame(ag)
    vwe.arm_erase_in_place(ag)
    r2 = vwe.scan_in_place(ag)
    assert r2 == "EMPTY"

    restore_frame(ag)
    vwe.arm_write_in_place(ag, bits_t020)
    r3 = vwe.scan_in_place(ag)
    assert r3 == "T020"
    print(f"SEQ-0 READ->ERASE->WRITE: {r1} -> {r2} -> {r3}  ok")

    # SEQ-1: Cut WRITE phase -> stays EMPTY
    ag_cut = vwe.ActiveGrid(vwe.build_blank_scanner_slot())
    vwe.arm_write_in_place(ag_cut, bits_c00)
    vwe.arm_erase_in_place(ag_cut)
    assert vwe.scan_in_place(ag_cut) == "EMPTY"
    print("SEQ-1 cut WRITE control:  stays EMPTY  ok")
    print("GATE ONE-OP-SEQUENCER: PASS (2 of 2)")


if __name__ == "__main__":
    main()
