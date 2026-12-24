#!/usr/bin/env python3
"""GROWTH-WRITE-196: Erase to all-U + growth-only write (1->OL, 0->nothing) over 196 pairs."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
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


def run_196(do_erase=True):
    alpha = list(cu0_tape.ALPHABET)
    read_ok, count_ok, row_ok = 0, 0, 0
    for ch_old in alpha:
        b_old = tuple(cu0_tape.encode_char(ch_old))
        for ch_new in alpha:
            b_new = tuple(cu0_tape.encode_char(ch_new))

            ag_ref = vwe.ActiveGrid(vwe.build_blank_scanner_slot())
            vwe.arm_write_in_place(ag_ref, b_new)
            ref_row = [ag_ref.get(-8, c) for c in range(-6, 19)]

            ag = vwe.ActiveGrid(vwe.build_blank_scanner_slot())
            vwe.arm_write_in_place(ag, b_old)
            if do_erase:
                vwe.arm_erase_in_place(ag)
            growth_only_write(ag, b_new)

            if len(ag.cells) == len(ag_ref.cells):
                count_ok += 1
            if [ag.get(-8, c) for c in range(-6, 19)] == ref_row:
                row_ok += 1
            try:
                if vwe.scan_in_place(ag) == ch_new:
                    read_ok += 1
            except (KeyError, ValueError):
                pass
    return read_ok, count_ok, row_ok


def main():
    read_ok, count_ok, row_ok = run_196(do_erase=True)
    assert read_ok == 196, f"GW-0 failed: {read_ok}/196"
    assert count_ok == 196, f"GW-1 failed: {count_ok}/196"
    assert row_ok == 196, f"GW-2 failed: {row_ok}/196"
    print(f"GW-0 read-back exact:  {read_ok} of 196  ok")
    print(f"GW-1 cell count match: {count_ok} of 196  ok")
    print(f"GW-2 full row -8 match:{row_ok} of 196  ok")

    # GW-3: Break control — skip erase across all 196 pairs -> gate goes red
    r_no, _, _ = run_196(do_erase=False)
    assert r_no < 196, f"GW-3 failed: {r_no}/196"
    print(f"GW-3 skip-erase break: {r_no} of 196 (gate red without erase)  ok")
    print("GATE GROWTH-WRITE-196: PASS (4 of 4)")


if __name__ == "__main__":
    main()
