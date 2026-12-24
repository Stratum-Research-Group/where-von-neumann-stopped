#!/usr/bin/env python3
"""TILE-WRITE-175: 175 tiles at pitch 25, asserting first 10 against child latch + cut break."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
import vn29

S = {v: k for k, v in vn29.NAMES.items()}
NUM_TILES = 175
TILE_ROWS = [20 + 25 * i for i in range(NUM_TILES)]
DRIVES = [1 if i % 2 == 0 else 6 for i in range(NUM_TILES)]
EXPECTED_10 = ["T000" if i % 2 == 0 else "C00" for i in range(10)]


def run_175_tiles(cut_idx=None):
    """Run 175 tiles at pitch 25; return settled states for the first 10 tiles at t=100."""
    g = vn29.Grid()
    for idx, r0 in enumerate(TILE_ROWS):
        for (dr, dc), st in {(0, 0): "T000", (0, 1): "C00", (1, 1): "T020", (1, 0): "T010", (0, 2): "T000"}.items():
            g.set(r0 + dr, dc, S[st])
        g.set(r0, 3, S["T000"])
        g.set(r0, 4, S["T020"] if cut_idx == idx else S["T000"])

    for t in range(1, 101):
        for idx, r0 in enumerate(TILE_ROWS):
            g.set(r0, -1, S["T001"] if t <= DRIVES[idx] else S["U"])
        if t == 20:
            for idx, r0 in enumerate(TILE_ROWS):
                if DRIVES[idx] == 6 and cut_idx != idx:
                    g.set(r0, 4, S["T020"])
        g.step()

    return [vn29.NAMES[g.get(TILE_ROWS[i], 5)] for i in range(10)]


def main():
    out_ok = run_175_tiles(cut_idx=None)
    assert out_ok == EXPECTED_10, f"TW175-0 failed: {out_ok} != {EXPECTED_10}"
    print(f"TW175-0 175 tiles (first 10 at t=100): {out_ok}  ok")

    out_cut = run_175_tiles(cut_idx=5)
    assert out_cut[5] == "U" and all(out_cut[i] == EXPECTED_10[i] for i in range(10) if i != 5)
    print("TW175-1 cut tile 5 output: tile 5->U, other 9 intact  ok")
    print("GATE TILE-WRITE-175: PASS (2 of 2)")


if __name__ == "__main__":
    main()
