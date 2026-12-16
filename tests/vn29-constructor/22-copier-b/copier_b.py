#!/usr/bin/env python3
"""COPIER-B: Tape copier organ B (target written from decoded source, not Python tuple)."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    "/home/akarta/Projects/0.WiP/Where Von Neumann Stopped, A Visit Flips the Cell",
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "15-tape-write-erase"))
import verify_write_erase as vwe

# Valid 5-bit patterns that decode to distinct valid characters in scan_in_place
PATTERNS = [
    (1, 1, 0, 0, 0),  # T020
    (1, 0, 1, 0, 0),  # T030
    (1, 1, 1, 0, 0),  # T120
    (1, 1, 1, 1, 0),  # C00
]

# Build char -> bits table from the scanner itself (never pass src_bits to target)
CHAR_TO_BITS = {}
for _b in PATTERNS:
    _ag = vwe.ActiveGrid(vwe.build_blank_scanner_slot())
    vwe.arm_write_in_place(_ag, _b)
    _ch = vwe.scan_in_place(_ag)
    if _ch not in ("EMPTY", "ERR"):
        CHAR_TO_BITS[_ch] = _b


def copy_slot(src_bits, join_write=True):
    """Read source slot in place, decode character, write decoded bits to target."""
    src_ag = vwe.ActiveGrid(vwe.build_blank_scanner_slot())
    if any(src_bits):
        vwe.arm_write_in_place(src_ag, src_bits)
    src_char = vwe.scan_in_place(src_ag)
    if src_char not in CHAR_TO_BITS:
        return src_char, "EMPTY"

    tgt_ag = vwe.ActiveGrid(vwe.build_blank_scanner_slot())
    if join_write:
        vwe.arm_write_in_place(tgt_ag, CHAR_TO_BITS[src_char])
    tgt_char = vwe.scan_in_place(tgt_ag)
    return src_char, tgt_char


def main():
    # B-0: one character copied
    s0, t0 = copy_slot(PATTERNS[0], join_write=True)
    assert s0 == t0 and s0 not in ("EMPTY", "ERR"), f"B-0 failed: {s0} vs {t0}"
    print(f"B-0 1-char copy:      source={s0} target={t0}  ok")

    # B-1 & B-2: 20-character tape copied and read back
    tape_20 = [PATTERNS[i % len(PATTERNS)] for i in range(20)]
    results = [copy_slot(b, join_write=True) for b in tape_20]
    assert all(s == t and s not in ("EMPTY", "ERR") for s, t in results)
    print(f"B-1/2 20-char copy:   {len(results)} of {len(results)} exact, whole tape verified  ok")

    # B-3: control with write output not joined
    s3, t3 = copy_slot(PATTERNS[0], join_write=False)
    assert s3 not in ("EMPTY", "ERR") and t3 == "EMPTY", f"B-3 failed: {s3} vs {t3}"
    print(f"B-3 unjoined control: source={s3} target={t3} (no copy)  ok")

    # B-4: blank source slot
    s4, t4 = copy_slot((0, 0, 0, 0, 0), join_write=True)
    assert s4 == "EMPTY" and t4 == "EMPTY", f"B-4 failed: {s4} vs {t4}"
    print(f"B-4 blank source:     source={s4} target={t4} (not written)  ok")
    print("GATE COPIER-B: PASS (5 of 5)")


if __name__ == "__main__":
    main()
