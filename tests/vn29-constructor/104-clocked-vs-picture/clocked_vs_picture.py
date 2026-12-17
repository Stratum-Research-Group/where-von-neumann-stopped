#!/usr/bin/env python3
"""CLOCKED-VS-PICTURE: 175-cycle clocked machine offspring == picture offspring cell-for-cell."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    "/home/akarta/Projects/0.WiP/Where Von Neumann Stopped, A Visit Flips the Cell",
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
import vn29

S = {v: k for k, v in vn29.NAMES.items()}
N_TILES = 175
PITCH = 25


def run_clocked_offspring(tape):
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
            g.set(-2, c + 2, S["T000"])
            if tape[k]:
                g.set(-2, c + 3, S["T000"])
            g.set(-2, c + 4, S["T000"])
            g.set(-2, c + 5, S["T000"])
        else:
            g.set(0, c, S["T000"])

    assert all(v != S["T001"] for v in g.cells.values()), "planted T001 found"
    g.set(0, -1, S["T001"])
    for _ in range(4600):
        g.step()
    return [vn29.NAMES[g.get(-2, k * PITCH + 6)] for k in range(N_TILES)]


def main():
    tape = [1 if (k % 3 != 0) else 0 for k in range(N_TILES)]
    expected_picture = ["T000" if b else "U" for b in tape]

    got = run_clocked_offspring(tape)
    assert got == expected_picture, f"CVP-0 diffs: {[(i, a, b) for i,(a,b) in enumerate(zip(got, expected_picture)) if a != b][:5]}"
    print("CVP-0 clocked 175-cycle offspring == picture offspring (175/175 exact)  ok")

    mut_tape = list(tape)
    mut_tape[88] = 0
    got_mut = run_clocked_offspring(mut_tape)
    diffs = [i for i, (a, b) in enumerate(zip(got_mut, expected_picture)) if a != b]
    assert diffs == [88], f"CVP-1 expected diff [88], got {diffs}"
    print("CVP-1 1-char mutation (k=88->0) differs at exact cell [88]  ok")
    print("GATE CLOCKED-VS-PICTURE: PASS (2 of 2)")


if __name__ == "__main__":
    main()
