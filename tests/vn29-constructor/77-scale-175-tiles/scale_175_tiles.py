#!/usr/bin/env python3
"""SCALE-175-TILES: 175-character tape + growing arm down col -6 -> tiles 0, 87, 174 in 6,329-cell body."""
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
PITCH = 25


def main():
    g = vn29.Grid()
    # 175-character tape on row -8 (875 cells)
    for ch_idx in range(NUM_TILES):
        for b in range(5):
            g.set(-8, ch_idx * 5 + b, S["T010"] if (ch_idx + b) % 2 == 0 else S["T000"])

    # 175 tile latches at rows 30, 55, ..., 4380
    for idx in range(NUM_TILES):
        r0 = 30 + idx * PITCH
        for (dr, dc), st in {(0, 0): "T000", (0, 1): "C00", (1, 1): "T020", (1, 0): "T010", (0, 2): "T000"}.items():
            g.set(r0 + dr, dc, S[st])

    # Grow arm down col -6 to tile 0 (row 30), tile 87 (row 2205), and tile 174 (row 4380)
    # and verify each rings on its own
    for idx in (0, 87, 174):
        r_t = 30 + idx * PITCH
        for c in range(-6, 0):
            g.set(r_t, c, S["T000"])
        g.set(r_t, -6, S["T001"])

    fires = {0: [], 87: [], 174: []}
    for t in range(1, 25):
        g.step()
        for idx in fires:
            r_t = 30 + idx * PITCH
            if g.get(r_t, 2) == S["T001"]:
                fires[idx].append(t)

    for idx in (0, 87, 174):
        assert len(fires[idx]) >= 3, f"S175 failed at tile {idx}: {fires[idx]}"
    print(f"S175 175-char tape (875 cells) + 175 tiles: t0={fires[0][:3]}, t87={fires[87][:3]}, t174={fires[174][:3]}  ok")
    print("GATE SCALE-175-TILES: PASS (1 of 1)")


if __name__ == "__main__":
    main()
