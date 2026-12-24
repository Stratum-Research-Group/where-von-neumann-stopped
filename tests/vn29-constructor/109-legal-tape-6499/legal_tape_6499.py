#!/usr/bin/env python3
"""LEGAL-TAPE-6499: legal 6,499-char tape (valid markers, starts/ends with '.') round-trips cu0_tape.decode."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "cu"))
import cu0_tape


def main():
    # 6,499 = 10 + 1 + 0 + 62 + 102 + 6324 -> x1=1, y1=0, alpha=62, beta=102
    xs = ["C00"] * (62 * 102)
    tape = cu0_tape.encode(1, 0, 62, 102, xs)
    assert len(tape) == 6499, f"LT6499-0 len={len(tape)}"
    assert tape[0] == "." and tape[-1] == ".", "LT6499-0 missing period markers"
    x1, y1, alpha, beta, dxs = cu0_tape.decode(tape)
    assert (x1, y1, alpha, beta, dxs) == (1, 0, 62, 102, xs)
    print("LT6499-0 legal 6,499-char tape round-trips cu0_tape.decode  ok")

    # LT6499-1: corrupt end marker -> decode must reject
    bad = list(tape)
    bad[-1] = "0"
    try:
        cu0_tape.decode(bad)
        raise AssertionError("LT6499-1 corrupted marker accepted")
    except ValueError:
        pass
    print("LT6499-1 corrupted end marker rejected with ValueError  ok")
    print("GATE LEGAL-TAPE-6499: PASS (2 of 2)")


if __name__ == "__main__":
    main()
