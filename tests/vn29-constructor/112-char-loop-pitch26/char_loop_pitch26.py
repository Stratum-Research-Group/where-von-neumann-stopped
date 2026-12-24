#!/usr/bin/env python3
"""CHAR-LOOP-PITCH26: unified pitch=26 175-char (875-cell) read-act loop on one grid."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
import vn29

S = {v: k for k, v in vn29.NAMES.items()}
N_TILES = 175
PITCH = 26

CHAR_BITS = {
    "T020": [1, 0, 0, 1, 0],
    "T100": [1, 0, 1, 0, 0],
    "T000": [1, 0, 0, 0, 1],
    "C00":  [1, 1, 0, 0, 0],
    "0":    [1, 0, 1, 1, 0],
    "1":    [1, 1, 1, 0, 0],
}


def run_char_loop_26(chars):
    g = vn29.Grid()
    tap_cols = {k * PITCH: k for k in range(N_TILES)}
    max_col = (N_TILES - 1) * PITCH
    for c in range(max_col + 1):
        if c in tap_cols:
            k = tap_cols[c]
            g.set(0, c, S["C00"])
            g.set(-1, c, S["T010"])
            g.set(-2, c, S["T000"])
            g.set(-2, c + 1, S["C00"])
            g.set(-3, c + 1, S["T020"])
            g.set(-3, c, S["T010"])
            g.set(-2, c + 2, S["T010"])
            g.set(-3, c + 2, S["T010"])
            # Route 5 bit-lanes in parallel at rows -4..-8, cols c+3..c+5
            bits = CHAR_BITS[chars[k]]
            for b in range(5):
                r = -4 - 2 * b
                g.set(r, c + 2, S["C00"] if b < 4 else S["T000"])
                if b < 4:
                    g.set(r - 1, c + 2, S["T010"])
                if bits[b]:
                    g.set(r, c + 3, S["T000"])
                g.set(r, c + 4, S["T000"])
        else:
            g.set(0, c, S["T000"])

    assert all(v != S["T001"] for v in g.cells.values()), "planted T001 found"
    g.set(0, -1, S["T001"])

    for _ in range(4750):
        g.step()

    out = []
    for k in range(N_TILES):
        c = k * PITCH
        out.append([1 if g.get(-4 - 2 * b, c + 5) != S["U"] else 0 for b in range(5)])
    return out


def main():
    keys = ["T020", "T000", "C00", "0", "1"]
    chars = [keys[k % len(keys)] for k in range(N_TILES)]
    chars[88] = "T020"
    expected = [CHAR_BITS[ch] for ch in chars]

    got = run_char_loop_26(chars)
    matches = sum(got[k][b] == expected[k][b] for k in range(N_TILES) for b in range(5))
    assert matches == N_TILES * 5, f"CLP26-0 {matches}/875"
    print(f"CLP26-0 pitch=26 175-char (875-cell) read-act loop: {matches}/875  ok")

    mut = list(chars)
    mut[88] = "T100"
    got_mut = run_char_loop_26(mut)
    diff_slots = [k for k in range(N_TILES) if got_mut[k] != got[k]]
    assert diff_slots == [88] and got_mut[88] == CHAR_BITS["T100"], f"CLP26-1 diffs={diff_slots}"
    print("CLP26-1 T020->T100 at slot 88 differs at exact slot [88]  ok")
    print("GATE CHAR-LOOP-PITCH26: PASS (2 of 2)")


if __name__ == "__main__":
    main()
