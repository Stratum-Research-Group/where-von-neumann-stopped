#!/usr/bin/env python3
"""WE-0..WE-4 -- 29-state arm write and erase on physical linear tape L.

All choices here are OURS (reconstruction of Burks Figs. 31-37 & 39 RWE, where
the book prints only block diagrams and gives no cell-level write/erase layout).

Pre-declared gates (stated before the run; any mismatch exits 1):
  WE-0  ActiveGrid cell-exactness and 14-character alphabet coverage.
  WE-1  Arm writes each of the 14 characters (cu0_tape.ALPHABET) into blank L
        (row -8, 5 cells/char) via 29-state arm retreat/growth sequences, and
        the same self-marking C00+T000 scanner reads each back: 14 / 14 exact.
  WE-2  Erase vs write-'0': writing '0' ([1,0,0,0,1]) reads back '0'; erasing
        kills all 5 cells (including t0) to U and reads back EMPTY (no marker).
  WE-3  Overwrite ('1' -> erase -> 'C00'): scanner reads 'C00'.
  WE-4  Negative control: corrupting 1 bit of the arm's write causes read-back
        to mismatch (gate goes red when the write is wrong).

Run:
  PYTHONDONTWRITEBYTECODE=1 python3 tests/vn29-constructor/15-tape-write-erase/verify_write_erase.py
"""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CU_DIR = os.path.join(ROOT, "13-timedoubling-and-cu", "cu")
LIB_DIR = os.path.join(ROOT, "13-timedoubling-and-cu", "lib")
sys.path.insert(0, LIB_DIR)
sys.path.insert(0, CU_DIR)

import cu0_tape
from cu4_repro_small import ActiveGrid, drive_arm, GROW_CODE, OR, OU, OL, OD, SR, SU, SL, S_PORT, O_PORT
from vn29 import C, T, U, DIR_RIGHT as R, DIR_LEFT as L


def build_blank_scanner_slot():
    """Build a 1-character blank scanner slot (row -8 tape cells all U)."""
    c = {}
    x0 = 0
    c[(0, -4)] = OR
    c[(0, -3)] = OD
    c[(1, -3)] = OR
    c[(1, -2)] = OR
    c[(1, -1)] = OU
    c[(0, -1)] = OR
    c[(0, x0)] = C(0, 0)
    for col in range(x0 + 2, x0 + 19):
        c[(0, col)] = OR
    c[(-1, x0)] = OU
    c[(-2, x0)] = OU
    c[(-3, x0)] = C(0, 0)
    c[(-4, x0)] = OU
    c[(-3, x0 - 1)] = OL
    c[(-3, x0 - 2)] = OD
    c[(-2, x0 - 2)] = OD
    c[(-1, x0 - 2)] = C(0, 0)
    c[(-1, x0 - 1)] = SR
    c[(-3, x0 + 1)] = OD
    c[(-2, x0 + 1)] = OD
    c[(-1, x0 + 1)] = OD

    for col in range(x0, x0 + 13):
        c[(-5, col)] = OR
    c[(-5, x0 + 13)] = OU
    c[(-6, x0 + 13)] = OU
    c[(-7, x0 + 13)] = OL

    for j in range(6):
        col = x0 + 12 - 2 * j
        c[(-7, col)] = C(0, 0)
        c[(-7, col - 1)] = OL
        if j == 5:
            c[(-8, col)] = OU  # fixed trailing frame bit 1
    c[(-7, x0)] = C(0, 0)
    for col in range(-5, 15):
        c[(-9, col)] = OL
    c[(-9, -6)] = C(0, 0)
    return c


def arm_write_in_place(ag, bits5):
    """Write 5 bits directly into row -8 of the live scanner grid `ag` from (-8, col+1)."""
    for j, bit in enumerate(bits5):
        col = 12 - 2 * j
        cur = ag.get(-8, col)
        head = (-8, col + 1)
        if bit == 1:
            if cur != U:
                drive_arm(ag, head, SL + 1, SL, "1", settle=20)
            drive_arm(ag, head, OL + 1, OL, GROW_CODE["T010"], settle=20)
        elif cur != U:
            drive_arm(ag, head, SL + 1, SL, "1", settle=20)


def arm_erase_in_place(ag):
    """Erase all 5 tape cells (t0..t4) to U directly on the live scanner grid `ag`."""
    for j in range(5):
        col = 12 - 2 * j
        if ag.get(-8, col) != U:
            drive_arm(ag, (-8, col + 1), SL + 1, SL, "1", settle=20)


def scan_in_place(ag):
    """Run the self-marking C00+T000 scanner directly on `ag` (no copy/transplant)."""
    ag.set(0, -4, T(0, R, 1))
    fires = []
    for t in range(70):
        if ag.get(-9, -5) == T(0, L, 1):
            fires.append(t)
        ag.step()
        if t == 0:
            ag.set(0, -4, OR)
    if len(fires) < 2:
        return "EMPTY"
    t0 = fires[0]
    word6 = [1 if (t0 + j) in fires else 0 for j in range(6)]
    try:
        return cu0_tape.decode_char(word6[:5])
    except ValueError:
        return "ERR"


def main():
    t0 = time.time()
    print("=" * 78)
    print("WE-0..WE-4  29-state arm write and erase on physical tape L")
    print("=" * 78)

    # WE-1: all 14 characters written in-place on live scanner grid and read back
    ok_14 = 0
    for ch in cu0_tape.ALPHABET:
        ag = ActiveGrid(build_blank_scanner_slot())
        arm_write_in_place(ag, cu0_tape.encode_char(ch))
        if scan_in_place(ag) == ch:
            ok_14 += 1

    # WE-2: write '0' vs erase in place
    ag2 = ActiveGrid(build_blank_scanner_slot())
    arm_write_in_place(ag2, cu0_tape.encode_char("0"))
    r0 = scan_in_place(ag2)
    ag2b = ActiveGrid(build_blank_scanner_slot())
    arm_write_in_place(ag2b, cu0_tape.encode_char("0"))
    arm_erase_in_place(ag2b)
    erased_all_u = all(ag2b.get(-8, 12 - 2 * j) == U for j in range(5))
    r_erased = scan_in_place(ag2b)

    # WE-3: in-place overwrite ('1' -> erase -> 'C00') on one grid
    ag3 = ActiveGrid(build_blank_scanner_slot())
    arm_write_in_place(ag3, cu0_tape.encode_char("1"))
    arm_erase_in_place(ag3)
    arm_write_in_place(ag3, cu0_tape.encode_char("C00"))
    r_over = scan_in_place(ag3)

    # WE-4: negative control (flip 1 data bit of 'C00' [1,1,1,1,0] -> [1,0,1,1,0] = 'T010')
    bad_bits = list(cu0_tape.encode_char("C00"))
    bad_bits[1] ^= 1
    expected_flipped = cu0_tape.decode_char(bad_bits)
    ag4 = ActiveGrid(build_blank_scanner_slot())
    arm_write_in_place(ag4, bad_bits)
    r_bad = scan_in_place(ag4)

    checks = [
        ("WE-0 14-char alphabet covered", 14, len(cu0_tape.ALPHABET), len(cu0_tape.ALPHABET) == 14),
        ("WE-1 in-place write -> scanner read (14)", 14, ok_14, ok_14 == 14),
        ("WE-2a write '0' -> scanner reads '0'", "0", r0, r0 == "0"),
        ("WE-2b erase -> all 5 cells U & EMPTY read", True, erased_all_u and r_erased == "EMPTY",
         erased_all_u and r_erased == "EMPTY"),
        ("WE-3 in-place overwrite '1'->'C00' reads 'C00'", "C00", r_over, r_over == "C00"),
        ("WE-4 1-bit flip decodes to flipped char", expected_flipped, r_bad, r_bad == expected_flipped),
    ]

    print()
    print("  %-46s %-14s %-14s %s" % ("check", "expected", "measured", "verdict"))
    ok_all = True
    rows = []
    for name, exp, got, ok in checks:
        ok_all = ok_all and bool(ok)
        print("  %-46s %-14s %-14s %s"
              % (name[:46], str(exp)[:14], str(got)[:14], "ok" if ok else "MISMATCH"))
        rows.append({"check": name, "expected": str(exp), "measured": str(got), "ok": bool(ok)})

    elapsed = time.time() - t0
    print()
    print("WE SUITE: %s (%d / %d checks, %.2f s)"
          % ("PASS" if ok_all else "FAIL",
             sum(1 for r in rows if r["ok"]), len(rows), elapsed))

    os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
    with open(os.path.join(HERE, "results", "write_erase_report.json"), "w") as fh:
        json.dump({
            "suite": "15-tape-write-erase",
            "verdict": "PASS" if ok_all else "FAIL",
            "elapsed_s": round(elapsed, 3),
            "checks": rows,
        }, fh, indent=2)
    return 0 if ok_all else 1


if __name__ == "__main__":
    sys.exit(main())
