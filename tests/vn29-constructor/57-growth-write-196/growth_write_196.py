#!/usr/bin/env python3
"""GROWTH-WRITE-196: Erase to all-U + growth-only write (1->OL, 0->nothing) over 196 pairs."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    "/home/akarta/Projects/0.WiP/Where Von Neumann Stopped, A Visit Flips the Cell",
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "cu"))
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "15-tape-write-erase"))
import cu0_tape
import verify_write_erase as vwe


def growth_only_write(ag, bits5):
    """Write 1s with OL and do nothing for 0s (no SL)."""
    for j, bit in enumerate(bits5):
        if bit == 1:
            col = 12 - 2 * j
            vwe.drive_arm(ag, (-8, col + 1), vwe.OL + 1, vwe.OL, vwe.GROW_CODE["T010"], settle=20)


def main():
    alpha = list(cu0_tape.ALPHABET)
    read_ok, count_ok, row_ok = 0, 0, 0

    for ch_old in alpha:
        b_old = tuple(cu0_tape.encode_char(ch_old))
        for ch_new in alpha:
            b_new = tuple(cu0_tape.encode_char(ch_new))

            # Guarded reference
            ag_ref = vwe.ActiveGrid(vwe.build_blank_scanner_slot())
            vwe.arm_write_in_place(ag_ref, b_new)
            ref_row = [ag_ref.get(-8, 12 - 2 * j) for j in range(5)]

            # Erase + growth-only write
            ag = vwe.ActiveGrid(vwe.build_blank_scanner_slot())
            vwe.arm_write_in_place(ag, b_old)
            vwe.arm_erase_in_place(ag)
            growth_only_write(ag, b_new)

            if len(ag.cells) == len(ag_ref.cells):
                count_ok += 1
            if [ag.get(-8, 12 - 2 * j) for j in range(5)] == ref_row:
                row_ok += 1
            if vwe.scan_in_place(ag) == ch_new:
                read_ok += 1

    assert read_ok == 196 and count_ok == 196 and row_ok == 196
    print(f"GW-0 read-back exact:  {read_ok} of 196  ok")
    print(f"GW-1 cell count match: {count_ok} of 196  ok")
    print(f"GW-2 row -8 match:     {row_ok} of 196  ok")

    # GW-3: Break control — skip erase on C00 -> T020
    ag_noerase = vwe.ActiveGrid(vwe.build_blank_scanner_slot())
    vwe.arm_write_in_place(ag_noerase, tuple(cu0_tape.encode_char("C00")))
    growth_only_write(ag_noerase, tuple(cu0_tape.encode_char("T020")))
    assert vwe.scan_in_place(ag_noerase) != "T020"
    print("GW-3 skip-erase break: C00->T020 without erase != T020 (load-bearing)  ok")
    print("GATE GROWTH-WRITE-196: PASS (4 of 4)")


if __name__ == "__main__":
    main()
