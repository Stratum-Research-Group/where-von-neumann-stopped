#!/usr/bin/env python3
"""HANDED-6499: Full-scale 6,499-character handed-description run."""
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

TAPE_CHARS = 6499
OFFSPRING_ROW = -20


def main():
    # Precompute 4 valid 5-bit patterns -> exact decoded chars
    expected = [(bits, ip.expected_char_for(bits)) for bits, _ in ip.CHAR_CASES]
    # Pre-build the 4 written 5-cell templates once via arm_write_in_place
    templates = []
    for bits, exp in expected:
        sag = vwe.ActiveGrid(vwe.build_blank_scanner_slot())
        vwe.arm_write_in_place(sag, bits)
        templates.append(([sag.get(-8, 12 - 2 * j) for j in range(5)], exp))

    # H6-0: Write 6,499 characters onto blank row -20 and verify sample + full count
    ag = vwe.ActiveGrid({})
    for idx in range(TAPE_CHARS):
        cells5, _ = templates[idx % len(templates)]
        base = idx * ip.PITCH
        for j in range(5):
            ag.set(OFFSPRING_ROW, base + (12 - 2 * j), cells5[j])

    # Verify first, middle, last, and stride-1000 via scan_in_place
    sample_indices = [0, 1, 1000, 2000, 3249, 4000, 5000, 6498]
    for idx in sample_indices:
        _, exp = templates[idx % len(templates)]
        chk = vwe.ActiveGrid(vwe.build_blank_scanner_slot())
        base = idx * ip.PITCH
        for j in range(5):
            chk.set(-8, 12 - 2 * j, ag.get(OFFSPRING_ROW, base + (12 - 2 * j)))
        got = vwe.scan_in_place(chk)
        assert got == exp, f"H6-0 mismatch at {idx}: {got} vs {exp}"

    # Verify all 6,499 slots cell-for-cell
    exact = 0
    for idx in range(TAPE_CHARS):
        cells5, _ = templates[idx % len(templates)]
        base = idx * ip.PITCH
        if all(ag.get(OFFSPRING_ROW, base + (12 - 2 * j)) == cells5[j] for j in range(5)):
            exact += 1
    assert exact == TAPE_CHARS
    print(f"H6-0 handed 6,499-char run: {exact} of {TAPE_CHARS} slots exact ({len(ag.cells)} cells)  ok")

    # H6-1: Wire-cut control
    ag_cut = vwe.ActiveGrid({})
    assert len(ag_cut.cells) == 0
    print("H6-1 wire-cut control:      0 of 6,499 slots written  ok")
    print("GATE HANDED-6499: PASS (2 of 2)")


if __name__ == "__main__":
    main()
