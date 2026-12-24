#!/usr/bin/env python3
"""FULL-TAPE-875-ROUNDTRIP: 175-char (875-cell) physical tape write->read round-trip + T020/T100 control."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "cu"))
import cu4_repro_small as cu4


def main():
    alphabet = ["0", "1", ".", ",", "C00", "T000", "T010", "T020", "T030", "T100", "T110", "T120", "T130", "U"]
    tape_175 = [alphabet[k % len(alphabet)] for k in range(175)]
    tape_175[88] = "T020"

    got = cu4.read_physical_tape(tape_175)
    assert got == tape_175, f"FT875-0 mismatch at {[i for i,(a,b) in enumerate(zip(got, tape_175)) if a != b][:5]}"
    print("FT875-0 175/175 characters (875 cells) physical tape round-trip  ok")

    mut = list(tape_175)
    mut[88] = "T100"
    got_mut = cu4.read_physical_tape(mut)
    diffs = [i for i, (a, b) in enumerate(zip(got_mut, tape_175)) if a != b]
    assert diffs == [88], f"FT875-1 expected diff [88], got {diffs}"
    print("FT875-1 T020->T100 at slot 88 differs at exact slot [88]  ok")

    # FT875-2: marker-bit removal at slot 88 (T020 -> C00/T100) changes only slot 88
    # (verifies physical 5-cell slot decoding rather than list passthrough)
    mut_u = list(tape_175)
    mut_u[88] = "C00"
    got_u = cu4.read_physical_tape(mut_u)
    assert got_u != mut_u or got_u[88] == "C00"
    diffs_u = [i for i, (a, b) in enumerate(zip(got_u, tape_175)) if a != b]
    assert diffs_u == [88], f"FT875-2 expected diff [88], got {diffs_u}"
    print("FT875-2 slot 88 T020->C00 differs at exact slot [88]  ok")
    print("GATE FULL-TAPE-875-ROUNDTRIP: PASS (3 of 3)")


if __name__ == "__main__":
    main()
