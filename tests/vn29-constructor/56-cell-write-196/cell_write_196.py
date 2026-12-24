#!/usr/bin/env python3
"""CELL-WRITE-196: All 14x14=196 ordered overwrites exact (50/196 OR-only -> 196/196 with SL)."""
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


def main():
    alpha = list(cu0_tape.ALPHABET)
    exact = 0
    or_only_exact = 0
    for ch_old in alpha:
        b_old = tuple(cu0_tape.encode_char(ch_old))
        for ch_new in alpha:
            b_new = tuple(cu0_tape.encode_char(ch_new))
            # OR-only count (class-0 port without SL)
            if all(b_new[j] >= b_old[j] for j in range(5)):
                or_only_exact += 1
            # Full per-bit write (SL on 1->0, OL on 0->1)
            ag = vwe.ActiveGrid(vwe.build_blank_scanner_slot())
            vwe.arm_write_in_place(ag, b_old)
            vwe.arm_write_in_place(ag, b_new)
            got = vwe.scan_in_place(ag)
            if got == ch_new:
                exact += 1

    assert or_only_exact == 50 and exact == 196, f"Failed: or={or_only_exact}, exact={exact}"
    print(f"CW-0 OR-only baseline:  {or_only_exact} of 196 exact  ok")
    print(f"CW-1 full 196 overwrite:{exact} of 196 exact  ok")
    print("GATE CELL-WRITE-196: PASS (2 of 2)")


if __name__ == "__main__":
    main()
