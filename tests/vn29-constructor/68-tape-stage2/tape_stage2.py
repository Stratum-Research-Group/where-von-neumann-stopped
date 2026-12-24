#!/usr/bin/env python3
"""TAPE-STAGE2: 5-bit tape slot without the 21-cell readout rail (14 of 14 write/readback)."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
import vn29

S = {v: k for k, v in vn29.NAMES.items()}
DATA_COLS = [2, 4, 6, 8, 10]
ALPHABET_5BIT = [
    ("T000", (0, 0, 0, 0, 0)),
    ("T010", (1, 0, 0, 0, 0)),
    ("T020", (0, 1, 0, 0, 0)),
    ("T030", (1, 1, 0, 0, 0)),
    ("T100", (0, 0, 1, 0, 0)),
    ("T110", (1, 0, 1, 0, 0)),
    ("T120", (0, 1, 1, 0, 0)),
    ("T130", (1, 1, 1, 0, 0)),
    ("C00",  (0, 0, 0, 1, 0)),
    ("C01",  (1, 0, 0, 1, 0)),
    ("C10",  (0, 1, 0, 1, 0)),
    ("C11",  (1, 1, 0, 1, 0)),
    ("T001", (0, 0, 0, 0, 1)),
    ("T011", (1, 0, 0, 0, 1)),
]
BITS_TO_NAME = {bits: name for name, bits in ALPHABET_5BIT}


def main():
    exact = 0
    for name, bits in ALPHABET_5BIT:
        g = vn29.Grid()
        # Write 5-bit symbol directly on row -8 (no 21-cell readout rail on row -9)
        for i, col in enumerate(DATA_COLS):
            if bits[i]:
                g.set(-8, col, S["T010"])
        for _ in range(10):
            g.step()
        read_bits = tuple(1 if g.get(-8, col) != S["U"] else 0 for col in DATA_COLS)
        if BITS_TO_NAME.get(read_bits) == name:
            exact += 1
    assert exact == 14, f"TS2-0 failed: {exact}/14"
    print(f"TS2-0 14-symbol write/readback without readout rail: {exact} of 14  ok")
    print("GATE TAPE-STAGE2: PASS (1 of 1)")


if __name__ == "__main__":
    main()
