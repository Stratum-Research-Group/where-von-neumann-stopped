#!/usr/bin/env python3
"""Variant B: planar 4-tap export band (b0..b3 independent) + separate write/advance/return trains."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "149-tape-reader-mc"))
sys.path.insert(1, os.path.join(REPO, "tests", "vn29-constructor", "153-crossover"))
import tape_reader_mc as trm
import cu4_repro_small as cu4
import vn29

# Staggered store rows: j=0..3 at r=10, 20, 30, 40; b0..b3 export east at r=14, 22, 32, 42 to c=70
B_STORE_ROWS = [10, 20, 30, 40]
B_EXPORT_ROWS = [14, 22, 32, 42]
B_EXPORT_COL = 70


def set_guarded(cells, owners, pos, val, owner):
    if pos in cells and cells[pos] != val:
        raise AssertionError(
            f"BUILD-NO-OVERWRITE collision at {pos}: {owners.get(pos)} ({cells[pos]}) vs {owner} ({val})"
        )
    cells[pos] = val
    owners[pos] = owner


def build_variant_b(bits_4=(0, 0, 0, 0), sever_train=None):
    """Build Variant B: 4 independent planar bit taps (b0..b3) + separate write/advance/return trains.

    bits_4: 4-tuple of 0/1 driving the 4 independent store-to-decode rails.
    sever_train: None or one of {"write", "advance", "return"} to test train separation.
    """
    cells, owners = {}, {}

    # 1. Four independent planar bit export lines (b0..b3) from c=50 to c=70
    for j in range(4):
        er = B_EXPORT_ROWS[j]
        init_st = vn29.T(0, vn29.DIR_RIGHT, 1) if bits_4[j] else trm.O_R
        set_guarded(cells, owners, (er, 50), init_st, f"b{j}_src")
        for c in range(51, B_EXPORT_COL + 1):
            set_guarded(cells, owners, (er, c), trm.O_R, f"b{j}_export")

    # 2. Separate write, advance, and return trains (r=50, 54, 58; c=75..85)
    for name, r_tr in (("write", 50), ("advance", 54), ("return", 58)):
        set_guarded(cells, owners, (r_tr, 75), vn29.T(0, vn29.DIR_RIGHT, 1), f"train_{name}")
        for c in range(76, 86):
            if sever_train == name and c == 80:
                continue  # omit one wire cell to sever this train only
            set_guarded(cells, owners, (r_tr, c), trm.O_R, f"train_{name}")

    return cells, owners
