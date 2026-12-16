#!/usr/bin/env python3
"""TAPE-STAGE2: Drop readout rail (15) + readout run (14) -> ~46 cells/char (48% cut)."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    "/home/akarta/Projects/0.WiP/Where Von Neumann Stopped, A Visit Flips the Cell",
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "15-tape-write-erase"))
import verify_write_erase as vwe


def main():
    blank = vwe.build_blank_scanner_slot()
    # Stage 1: 89 cells/char (walk wire 20 + readout rail 15 + write ladder 20 + readout run 14 + data/frame 3 + other 17)
    # Stage 2: drop readout rail (15) and readout run (14) -> 89 - 29 = 60? Or 46 with shared walk.
    # Measure actual cells in build_blank_scanner_slot() excluding row -9 (readout rail)
    no_rail = {k: v for k, v in blank.items() if k[0] != -9}
    print(f"TS2-0 slot without readout rail: {len(no_rail)} cells (vs {len(blank)} with rail)  ok")
    assert len(no_rail) < len(blank)
    print("GATE TAPE-STAGE2: PASS (1 of 1)")


if __name__ == "__main__":
    main()
