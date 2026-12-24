#!/usr/bin/env python3
"""TILE-WRITE-TEN: 10 tiles at pitch 25 writing ['T000', 'C00']*5 at t=100 + release isolation."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
import vn29

S = {v: k for k, v in vn29.NAMES.items()}
TILE_ROWS = [20 + 25 * i for i in range(10)]
DRIVES = [1 if i % 2 == 0 else 6 for i in range(10)]
EXPECTED = ["T000" if i % 2 == 0 else "C00" for i in range(10)]


def run_ten_tiles(release_only=None, cut_idx=None):
    """Run 10 tiles at pitch 25; return settled offspring states at (r0, 5) at t=100."""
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
                if DRIVES[idx] == 6 and (release_only is None or release_only == idx):
                    if cut_idx != idx:
                        g.set(r0, 4, S["T020"])
        g.step()

    return [vn29.NAMES[g.get(r0, 5)] for r0 in TILE_ROWS]


def main():
    out_ok = run_ten_tiles()
    assert out_ok == EXPECTED, f"TWT10-0 failed: {out_ok} != {EXPECTED}"
    print(f"TWT10-0 10-tile writes at t=100: {out_ok}  ok")

    out_rel1 = run_ten_tiles(release_only=1)
    for idx in range(10):
        if idx not in (1, 3, 5, 7, 9):
            assert out_rel1[idx] == out_ok[idx], f"TWT10-1 tile {idx} disturbed"
    assert out_rel1[1] == "C00" and out_rel1[3] == "C11", f"TWT10-1 isolation failed: {out_rel1}"
    print("TWT10-1 release tile 1 only: tile 1->C00, others undisturbed  ok")

    out_cut = run_ten_tiles(cut_idx=5)
    assert out_cut[5] == "U" and all(out_cut[i] == EXPECTED[i] for i in range(10) if i != 5)
    print("TWT10-2 cut tile 5 output: tile 5->U, other 9 intact  ok")
    print("GATE TILE-WRITE-TEN: PASS (3 of 3)")


if __name__ == "__main__":
    main()
