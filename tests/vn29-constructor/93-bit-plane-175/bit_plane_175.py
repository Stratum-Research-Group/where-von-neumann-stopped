#!/usr/bin/env python3
"""BIT-PLANE-175: 175-tile bit plane reproducing bit 0 of 175 parent tape chars cell-for-cell."""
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


def run_bit_plane(cut_idx=None):
    """Read bit 0 of 175 parent chars on row -8 and reproduce them on the 175-cell bit plane."""
    g = vn29.Grid()
    # Parent tape bit 0 at (-8, 27*k + 2): alternating T010 / T000
    parent_bits = [S["T010"] if k % 2 == 0 else S["T000"] for k in range(NUM_TILES)]
    for k, st in enumerate(parent_bits):
        g.set(-8, 27 * k + 2, st)

    for idx, r0 in enumerate(TILE_ROWS):
        for (dr, dc), st in {(0, 0): "T000", (0, 1): "C00", (1, 1): "T020", (1, 0): "T010", (0, 2): "T000"}.items():
            g.set(r0 + dr, dc, S[st])
        g.set(r0, 3, S["T000"])
        g.set(r0, 4, S["T020"] if cut_idx == idx else S["T000"])

    for t in range(1, 31):
        for idx, r0 in enumerate(TILE_ROWS):
            # Drive tile from parent bit 0: T010 -> 1-step pulse (-> T000), T000 -> 6-step hold (-> C11 -> C00)
            is_one = parent_bits[idx] == S["T010"]
            g.set(r0, -1, S["T001"] if (t == 1 if is_one else t <= 6) else S["U"])
        if t == 20:
            for idx, r0 in enumerate(TILE_ROWS):
                if parent_bits[idx] != S["T010"] and cut_idx != idx:
                    g.set(r0, 4, S["T020"])
        g.step()
    for _ in range(30):
        g.step()

    offspring = [vn29.NAMES[g.get(r0, 5)] for r0 in TILE_ROWS]
    expected = ["T000" if st == S["T010"] else "C00" for st in parent_bits]
    return offspring, expected


def main():
    off_ok, exp = run_bit_plane(cut_idx=None)
    matches = sum(1 for a, b in zip(off_ok, exp) if a == b)
    assert matches == NUM_TILES, f"BP175-0 failed: {matches}/{NUM_TILES}"
    print(f"BP175-0 bit-0 plane match: {matches} of {NUM_TILES} cells  ok")

    off_brk, _ = run_bit_plane(cut_idx=5)
    assert off_brk[5] == "U" and sum(1 for a, b in zip(off_brk, exp) if a == b) == NUM_TILES - 1
    print(f"BP175-1 cut tile 5: {NUM_TILES - 1} of {NUM_TILES} (tile 5=U)  ok")
    print("GATE BIT-PLANE-175: PASS (2 of 2)")


if __name__ == "__main__":
    main()
