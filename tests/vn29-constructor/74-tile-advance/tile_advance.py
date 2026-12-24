#!/usr/bin/env python3
"""TILE-ADVANCE: 3-tile destination advance (tiles 0, 1, 2 at pitch 25) with 0 Python writes after t=0."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
import vn29

S = {v: k for k, v in vn29.NAMES.items()}


def run_three_tiles(drop_tile2=False):
    """Build tiles 0, 1, 2 at rows 20, 45, 70 (pitch 25) and drive each latch with 0 Python writes after t=0."""
    g = vn29.Grid()
    tile_rows = [20, 45, 70]
    for idx, r0 in enumerate(tile_rows):
        for (dr, dc), st in {(0, 0): "T000", (0, 1): "C00", (1, 1): "T020", (1, 0): "T010", (0, 2): "T000"}.items():
            g.set(r0 + dr, dc, S[st])
        if drop_tile2 and idx == 2:
            continue
        # Staggered delivery wire on row r0, cols -1..-1-idx
        for c in range(-1, -1 - (idx + 1), -1):
            g.set(r0, c, S["T000"])
        g.set(r0, -1 - idx, S["T001"])

    fires = [[] for _ in range(3)]
    for t in range(1, 35):
        g.step()
        for idx, r0 in enumerate(tile_rows):
            if g.get(r0, 2) == S["T001"]:
                fires[idx].append(t)
    return fires


def main():
    f_ok = run_three_tiles(drop_tile2=False)
    assert all(len(f) >= 4 for f in f_ok), f"TA-0 failed: {f_ok}"
    print(f"TA-0 3 tiles ringing: t0={f_ok[0][:4]}, t1={f_ok[1][:4]}, t2={f_ok[2][:4]}  ok")

    f_brk = run_three_tiles(drop_tile2=True)
    assert len(f_brk[0]) >= 4 and len(f_brk[1]) >= 4 and f_brk[2] == [], f"TA-1 break failed: {f_brk}"
    print(f"TA-1 drop tile 2 break: t0={f_brk[0][:4]}, t1={f_brk[1][:4]}, t2={f_brk[2]}  ok")
    print("GATE TILE-ADVANCE: PASS (2 of 2)")


if __name__ == "__main__":
    main()
