#!/usr/bin/env python3
"""CHAR-READER-14: 5-cell physical tape slot -> 14-character alphabet via 29-state reader."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "cu"))
import cu0_tape
import cu4_repro_small as cu4


def main():
    alphabet = ["0", "1", ".", ","] + list(cu4.GROW_CODE.keys())
    assert len(alphabet) == 14, f"expected 14 chars, got {len(alphabet)}"

    got = cu4.read_physical_tape(alphabet)
    assert got == alphabet, f"CR14-0 mismatch: {[(a, b) for a, b in zip(got, alphabet) if a != b]}"
    print(f"CR14-0 14/14 characters read from 5-cell physical tape slots  ok")

    # CR14-1: changing 1 character in the physical tape changes only that slot
    mut = list(alphabet)
    mut[0] = "T120" if mut[0] != "T120" else "T000"
    got_mut = cu4.read_physical_tape(mut)
    diffs = [i for i, (a, b) in enumerate(zip(got_mut, alphabet)) if a != b]
    assert diffs == [0], f"CR14-1 expected diff [0], got {diffs}"
    print("CR14-1 1-slot mutation changes only slot 0  ok")
    print("GATE CHAR-READER-14: PASS (2 of 2)")


if __name__ == "__main__":
    main()
