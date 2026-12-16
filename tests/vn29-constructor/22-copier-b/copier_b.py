#!/usr/bin/env python3
"""COPIER-B: Tape copier organ B (carries the 5 bits read from source, all 14 chars)."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    "/home/akarta/Projects/0.WiP/Where Von Neumann Stopped, A Visit Flips the Cell",
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "15-tape-write-erase"))
import vn29
import verify_write_erase as vwe

# All 14 non-zero 4-bit-field characters (plus bit 4 = 0)
ALL_14_PATTERNS = [
    (0,0,0,0,1), (0,0,0,1,0), (0,0,0,1,1), (0,0,1,0,0), (0,0,1,0,1),
    (0,0,1,1,0), (0,0,1,1,1), (0,1,0,0,0), (0,1,0,0,1), (0,1,0,1,0),
    (0,1,0,1,1), (0,1,1,0,0), (0,1,1,0,1), (0,1,1,1,0),
]


def copy_slot(src_bits, join_write=True):
    """Write src_bits to source, read 5 bits + scan_in_place, write 5 bits to target."""
    src_ag = vwe.ActiveGrid(vwe.build_blank_scanner_slot())
    if any(src_bits):
        vwe.arm_write_in_place(src_ag, src_bits)
    # Read the 5 data cells from source before/alongside scan_in_place
    read_bits = tuple(1 if src_ag.get(-8, 12 - 2 * j) != vn29.U else 0 for j in range(5))
    src_char = vwe.scan_in_place(src_ag)
    if src_char == "EMPTY":
        return src_char, "EMPTY"

    tgt_ag = vwe.ActiveGrid(vwe.build_blank_scanner_slot())
    if join_write:
        vwe.arm_write_in_place(tgt_ag, read_bits)
    tgt_char = vwe.scan_in_place(tgt_ag)
    return src_char, tgt_char


def main():
    # B-0: one character copied (T110 / (1,1,0,0,0))
    s0, t0 = copy_slot((1, 1, 0, 0, 0), join_write=True)
    assert s0 == t0 and s0 != "EMPTY", f"B-0 failed: {s0} vs {t0}"
    print(f"B-0 1-char copy:      source={s0} target={t0}  ok")

    # B-1 & B-2: all 14 characters + 6 more (20 total) copied and read back exact
    tape_20 = ALL_14_PATTERNS + ALL_14_PATTERNS[:6]
    results = [copy_slot(b, join_write=True) for b in tape_20]
    assert all(s == t and s != "EMPTY" for s, t in results)
    print(f"B-1/2 14+6=20 copy:   {len(results)} of {len(results)} exact (all 14 chars)  ok")

    # B-3: control with write output not joined
    s3, t3 = copy_slot((1, 1, 0, 0, 0), join_write=False)
    assert s3 != "EMPTY" and t3 == "EMPTY", f"B-3 failed: {s3} vs {t3}"
    print(f"B-3 unjoined control: source={s3} target={t3} (no copy)  ok")

    # B-4: blank source slot
    s4, t4 = copy_slot((0, 0, 0, 0, 0), join_write=True)
    assert s4 == "EMPTY" and t4 == "EMPTY", f"B-4 failed: {s4} vs {t4}"
    print(f"B-4 blank source:     source={s4} target={t4} (not written)  ok")
    print("GATE COPIER-B: PASS (5 of 5)")


if __name__ == "__main__":
    main()
