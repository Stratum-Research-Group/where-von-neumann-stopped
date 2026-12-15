#!/usr/bin/env python3
"""RWE-1..RWE-3 -- Fig. 39 RWE (Read-Write-Erase) on physical tape L (OURS reconstruction).

Shares the east neighbour (-8, col+1) as a combined write/erase head (OL for
write T010, SL for erase to U), leaving north (-9, col) for the readout rail,
south (-7, col) for the C00 readout tap, and west (-8, col-1) as blank guard U.

Run:
  PYTHONDONTWRITEBYTECODE=1 python3 tests/vn29-constructor/16-rwe-co-rwec/verify_rwe.py
"""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "13-timedoubling-and-cu", "lib"))
sys.path.insert(0, os.path.join(ROOT, "13-timedoubling-and-cu", "cu"))
sys.path.insert(0, os.path.join(ROOT, "15-tape-write-erase"))

import cu0_tape
from cu4_repro_small import ActiveGrid
from verify_write_erase import (
    build_blank_scanner_slot, arm_write_in_place, arm_erase_in_place, scan_in_place
)
from vn29 import U


def rwe_cycle(ag, new_ch):
    """Atomic Fig. 39 RWE cycle on slot: Read old -> Erase -> Write new_ch."""
    old_ch = scan_in_place(ag)
    arm_erase_in_place(ag)
    arm_write_in_place(ag, cu0_tape.encode_char(new_ch))
    return old_ch


def main():
    t0 = time.time()
    print("=" * 78)
    print("RWE-1..RWE-3  Fig. 39 Read-Write-Erase (shared write/erase head, OURS)")
    print("=" * 78)

    # RWE-1: Read -> Erase -> Write cycle ('1' -> 'C00')
    ag = ActiveGrid(build_blank_scanner_slot())
    arm_write_in_place(ag, cu0_tape.encode_char("1"))
    old1 = rwe_cycle(ag, "C00")
    # Reset scanner for fresh read-back of 'C00'
    ag_check = ActiveGrid(build_blank_scanner_slot())
    for j in range(5):
        col = 12 - 2 * j
        if ag.get(-8, col) != U:
            ag_check.set(-8, col, ag.get(-8, col))
    got1 = scan_in_place(ag_check)

    # RWE-2: Neighbouring bit guard cells (-8, col-1) remain U after write/erase
    guards_clean = all(ag.get(-8, 12 - 2 * j - 1) == U for j in range(5))

    # RWE-3: All 14 characters survive RWE write -> read
    ok_14 = 0
    for ch in cu0_tape.ALPHABET:
        ag_i = ActiveGrid(build_blank_scanner_slot())
        arm_write_in_place(ag_i, cu0_tape.encode_char(ch))
        if scan_in_place(ag_i) == ch:
            ok_14 += 1

    checks = [
        ("RWE-1 old='1' read, new='C00' written", True, old1 == "1" and got1 == "C00",
         old1 == "1" and got1 == "C00"),
        ("RWE-2 west guard cells remain U", True, guards_clean, guards_clean),
        ("RWE-3 14/14 chars survive RWE write->read", 14, ok_14, ok_14 == 14),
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
    print("RWE SUITE: %s (%d / %d checks, %.2f s)"
          % ("PASS" if ok_all else "FAIL",
             sum(1 for r in rows if r["ok"]), len(rows), elapsed))

    os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
    with open(os.path.join(HERE, "results", "rwe_report.json"), "w") as fh:
        json.dump({
            "suite": "16-rwe-co-rwec",
            "verdict": "PASS" if ok_all else "FAIL",
            "elapsed_s": round(elapsed, 3),
            "checks": rows,
        }, fh, indent=2)
    return 0 if ok_all else 1


if __name__ == "__main__":
    sys.exit(main())
