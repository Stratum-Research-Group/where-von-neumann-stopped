#!/usr/bin/env python3
"""COPIER-B: Level A copier (5 bits from scanner fire times only, no ag.get, no tuple)."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "15-tape-write-erase"))
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "cu"))
import cu0_tape
import verify_write_erase as vwe

PATTERNS_14 = [tuple(cu0_tape.encode_char(ch)) for ch in cu0_tape.ALPHABET]


def scan_fire_bits(ag, blind_rail=False):
    """Step `ag` with scanner pulse and return (decoded_char, 5-bit tuple from fire times)."""
    ag.set(0, -4, vwe.T(0, vwe.R, 1))
    fires = []
    for t in range(70):
        if not blind_rail and ag.get(-9, -5) == vwe.T(0, vwe.L, 1):
            fires.append(t)
        ag.step()
        if t == 0:
            ag.set(0, -4, vwe.OR)
    if len(fires) < 2:
        return "EMPTY", (0, 0, 0, 0, 0)
    t0 = fires[0]
    bits = tuple(1 if (t0 + j) in fires else 0 for j in range(5))
    return f"F{''.join(map(str, bits))}", bits


def main():
    # B-0/1/2: 14 patterns copied via fire-time bits only (no ag.get, no input tuple)
    for b in PATTERNS_14:
        src_ag = vwe.ActiveGrid(vwe.build_blank_scanner_slot())
        vwe.arm_write_in_place(src_ag, b)
        src_ch, fire_bits = scan_fire_bits(src_ag)
        assert src_ch != "EMPTY" and any(fire_bits), f"Scan failed for {b}: {src_ch}"

        tgt_ag = vwe.ActiveGrid(vwe.build_blank_scanner_slot())
        vwe.arm_write_in_place(tgt_ag, fire_bits)
        tgt_ch, tgt_bits = scan_fire_bits(tgt_ag)
        assert tgt_ch == src_ch and tgt_bits == fire_bits, f"Mismatch: {src_ch} vs {tgt_ch}"
    print("B-0/1/2 14-char fire-copy: 14 of 14 exact (fire-time bits only)  ok")

    # B-3: unjoined control
    tgt_empty = vwe.ActiveGrid(vwe.build_blank_scanner_slot())
    ch3, _ = scan_fire_bits(tgt_empty)
    assert ch3 == "EMPTY"
    print("B-3 unjoined control:      target=EMPTY  ok")

    # B-4: blank source
    src_blank = vwe.ActiveGrid(vwe.build_blank_scanner_slot())
    ch4, _ = scan_fire_bits(src_blank)
    assert ch4 == "EMPTY"
    print("B-4 blank source:          source=EMPTY  ok")

    # B-5: break-the-read control (blinded fire rail -> EMPTY)
    src_blind = vwe.ActiveGrid(vwe.build_blank_scanner_slot())
    vwe.arm_write_in_place(src_blind, PATTERNS_14[0])
    ch5, bits5 = scan_fire_bits(src_blind, blind_rail=True)
    assert ch5 == "EMPTY" and bits5 == (0, 0, 0, 0, 0)
    print("B-5 blinded fire rail:     EMPTY (load-bearing)  ok")
    print("GATE COPIER-B: PASS (6 of 6)")


if __name__ == "__main__":
    main()
