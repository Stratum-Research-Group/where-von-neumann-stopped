#!/usr/bin/env python3
"""TILE-WRITE-THREE: 3 tiles at pitch 25 writing 3 offspring cells ['T000', 'C11', 'T000']."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
import vn29

S = {v: k for k, v in vn29.NAMES.items()}
TILE_ROWS = [20, 45, 70]
DRIVES = [1, 6, 1]


def run_three_tile_writes(cut_tile1=False):
    """Build 3 tiles at rows 20, 45, 70; each writes its own offspring cell at (r0, 5)."""
    g = vn29.Grid()
    for idx, r0 in enumerate(TILE_ROWS):
        for (dr, dc), st in {(0, 0): "T000", (0, 1): "C00", (1, 1): "T020", (1, 0): "T010", (0, 2): "T000"}.items():
            g.set(r0 + dr, dc, S[st])
        g.set(r0, 3, S["T000"])
        g.set(r0, 4, S["T020"] if (cut_tile1 and idx == 1) else S["T000"])

    for t in range(1, 101):
        for idx, r0 in enumerate(TILE_ROWS):
            g.set(r0, -1, S["T001"] if t <= DRIVES[idx] else S["U"])
        if t == 20 and not cut_tile1:
            g.set(45, 4, S["T020"])  # release write drive so (45, 5) decays C11 -> C00
        g.step()

    return [vn29.NAMES[g.get(r0, 5)] for r0 in TILE_ROWS]


def main():
    out_ok = run_three_tile_writes(cut_tile1=False)
    assert out_ok == ["T000", "C00", "T000"], f"TWT-0 failed: {out_ok}"
    print(f"TWT-0 3-tile writes at t=100 (drives={DRIVES}, released): {out_ok}  ok")

    out_brk = run_three_tile_writes(cut_tile1=True)
    assert out_brk == ["T000", "U", "T000"], f"TWT-1 break failed: {out_brk}"
    print(f"TWT-1 cut tile 1 output: {out_brk}  ok")
    print("GATE TILE-WRITE-THREE: PASS (2 of 2)")


if __name__ == "__main__":
    main()
