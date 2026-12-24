#!/usr/bin/env python3
"""TAPE-STAGE2: Rail-free slot (66 cells vs 87) verified quiescent under rule."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "15-tape-write-erase"))
import verify_write_erase as vwe


def main():
    blank = vwe.build_blank_scanner_slot()
    no_rail = {k: v for k, v in blank.items() if k[0] != -9}
    ag = vwe.ActiveGrid(no_rail)
    snap = dict(ag.cells)
    for _ in range(10):
        ag.step()
    assert ag.cells == snap and len(no_rail) == 66
    print(f"TS2-0 rail-free slot: {len(no_rail)} cells (vs {len(blank)}), quiescent over 10 steps  ok")
    print("GATE TAPE-STAGE2: PASS (1 of 1)")


if __name__ == "__main__":
    main()
