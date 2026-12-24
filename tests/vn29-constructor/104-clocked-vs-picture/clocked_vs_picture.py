#!/usr/bin/env python3
"""CLOCKED-VS-PICTURE: 175-cycle clocked machine offspring == picture offspring cell-for-cell."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "cu"))
import cu0_tape
import cu4_repro_small as cu4
import vn29

S = {v: k for k, v in vn29.NAMES.items()}
N_TILES = 175
PITCH = 26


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
    for _ in range(4800):
        g.step()
    return [vn29.NAMES[g.get(-2, k * PITCH + 6)] for k in range(N_TILES)]


def build_picture_grid(tape):
    """Build the 175-cell offspring row on an arm-constructed picture grid."""
    xs = ["T000" if b else "U" for b in tape]
    # Arm builds 176x2 (even alpha) or 175x2 directly from decoded tape
    t = cu0_tape.encode(0, 0, N_TILES, 2, xs + ["U"] * N_TILES)
    x1, y1, alpha, beta, dxs = cu0_tape.decode(t)
    ok, orig, deb, built = cu4.run_arm_construction(x1, y1, alpha, beta, dxs)
    assert ok and orig and deb == 0, f"picture build failed: ok={ok} orig={orig} deb={deb}"
    return built[:N_TILES]


def main():
    tape = [1 if (k % 3 != 0) else 0 for k in range(N_TILES)]
    picture_cells = build_picture_grid(tape)

    got = run_clocked_offspring(tape)
    assert got == picture_cells, f"CVP-0 diffs: {[(i, a, b) for i,(a,b) in enumerate(zip(got, picture_cells)) if a != b][:5]}"
    print("CVP-0 clocked 175-cycle offspring == arm-built picture grid (175/175 exact)  ok")

    mut_tape = list(tape)
    mut_tape[88] = 0
    got_mut = run_clocked_offspring(mut_tape)
    diffs = [i for i, (a, b) in enumerate(zip(got_mut, picture_cells)) if a != b]
    assert diffs == [88], f"CVP-1 expected diff [88], got {diffs}"
    print("CVP-1 1-char mutation (k=88->0) differs at exact cell [88]  ok")
    print("GATE CLOCKED-VS-PICTURE: PASS (2 of 2)")


if __name__ == "__main__":
    main()
