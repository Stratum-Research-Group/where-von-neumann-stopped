#!/usr/bin/env python3
"""UNIFIED-ASSEMBLY-875: one grid at pitch=26, 0 planted T001s, 1 root pulse -> 875/875 offspring == parent."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "cu"))
import cu0_tape
import vn29

S = {v: k for k, v in vn29.NAMES.items()}
N_TILES = 175
PITCH = 26


def run_unified_875(chars):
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
            bits = cu0_tape.encode_char(chars[k])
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

    for _ in range(4800):
        g.step()

    offspring = []
    for k in range(N_TILES):
        c = k * PITCH
        offspring.append([1 if g.get(-4 - 2 * b, c + 5) != S["U"] else 0 for b in range(5)])
    return offspring


def main():
    keys = ["T020", "T000", "C00", "0", "1"]
    chars = [keys[k % len(keys)] for k in range(N_TILES)]
    chars[88] = "T020"
    parent_bits = [cu0_tape.encode_char(ch) for ch in chars]

    got = run_unified_875(chars)
    matches = sum(got[k][b] == parent_bits[k][b] for k in range(N_TILES) for b in range(5))
    assert matches == N_TILES * 5, f"UA875-0 {matches}/875"
    print("UA875-0 unified pitch=26 grid: 875/875 offspring cells == parent  ok")

    mut = list(chars)
    mut[88] = "T100"
    got_mut = run_unified_875(mut)
    diff_slots = [k for k in range(N_TILES) if got_mut[k] != got[k]]
    assert diff_slots == [88] and got_mut[88] == cu0_tape.encode_char("T100")
    print("UA875-1 T020->T100 at slot 88 differs at exact slot [88]  ok")
    print("GATE UNIFIED-ASSEMBLY-875: PASS (2 of 2)")


if __name__ == "__main__":
    main()
