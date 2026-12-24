#!/usr/bin/env python3
"""CONSTRUCTOR-STAGE2: Cell-for-cell transcription + measured construction check."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "cu"))
import vn29
import cu4_repro_small as cu4

S = {v: k for k, v in vn29.NAMES.items()}


def main():
    # Build a 4-cell quiescent target via drive_arm and verify cell-for-cell
    ag = cu4.ActiveGrid({})
    targets = [(0, 3, "T000"), (0, 5, "T010"), (0, 7, "C00"), (0, 9, "T120")]
    for r, c, st_name in targets:
        cu4.drive_arm(ag, (r, c - 1), cu4.OR + 1, cu4.OR, cu4.GROW_CODE[st_name], settle=20)
        assert ag.get(r, c) == S[st_name], f"Mismatch at {(r, c)}: {vn29.NAMES[ag.get(r, c)]} vs {st_name}"
    print("CS2-0 cell-for-cell construction: 4 of 4 targets exact via drive_arm  ok")
    print("GATE CONSTRUCTOR-STAGE2: PASS (1 of 1)")


if __name__ == "__main__":
    main()
