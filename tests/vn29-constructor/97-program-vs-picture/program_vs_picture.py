#!/usr/bin/env python3
"""PROGRAM-VS-PICTURE: 3 tiles built by picture vs 3 tiles built by repeat(move+build) program."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "cu"))
import cu0_tape
import cu4_repro_small as cu4


def build_by_picture(tile_xs, count):
    """Build `count` adjacent 18x2 (36-cell) tiles as one alpha x beta picture."""
    xs = tile_xs * count
    t = cu0_tape.encode(0, 0, 18 * count, 2, xs)
    x1, y1, alpha, beta, dxs = cu0_tape.decode(t)
    origin_tip = {(0, 0): cu4.SR, (0, 1): cu4.SR, (1, 0): cu4.OR, (1, 1): cu4.OU}
    ag = cu4.ActiveGrid(dict(origin_tip))

    def h_adv():
        cu4.drive_arm(ag, cu4.S_PORT, cu4.SR + 1, cu4.SR, "11101101110000")
        cu4.drive_arm(ag, cu4.O_PORT, cu4.OR + 1, cu4.OR, "11000111011")

    def v_adv():
        cu4.drive_arm(ag, cu4.O_PORT, cu4.OR + 1, cu4.OR, "1100011001101011100")
        cu4.drive_arm(ag, cu4.S_PORT, cu4.SR + 1, cu4.SR, "1101111011")

    def h_ret(g, d):
        cu4.drive_arm(ag, cu4.O_PORT, cu4.OR + 1, cu4.OR, "11110")
        cu4.drive_arm(ag, cu4.S_PORT, cu4.SR + 1, cu4.SR, "11101110001")
        cu4.drive_arm(ag, cu4.O_PORT, cu4.OR + 1, cu4.OR, "110000110101" + cu4.GROW_CODE[d])
        cu4.drive_arm(ag, cu4.S_PORT, cu4.SR + 1, cu4.SR, "110111" + cu4.GROW_CODE[g])

    def v_ret(g, d):
        cu4.drive_arm(ag, cu4.O_PORT, cu4.OR + 1, cu4.OR, "110011101011011")
        cu4.drive_arm(ag, cu4.S_PORT, cu4.SR + 1, cu4.SR, "11100111011" + cu4.GROW_CODE[g])
        cu4.drive_arm(ag, cu4.O_PORT, cu4.OR + 1, cu4.OR, "1100011" + cu4.GROW_CODE[d])
        cu4.drive_arm(ag, cu4.S_PORT, cu4.SR + 1, cu4.SR, "11011")

    for _ in range(x1 + 2):
        h_adv()
    for _ in range(y1 + beta):
        v_adv()
    idx = 0
    for _ in range(beta // 2):
        for _ in range(alpha - 2):
            h_adv()
        for _ in range(2 + alpha - 1, 3, -1):
            h_ret(dxs[idx], dxs[idx + 1])
            idx += 2
        v_ret(dxs[idx], dxs[idx + 1])
        idx += 2
        v_ret(dxs[idx], dxs[idx + 1])
        idx += 2
    for _ in range(x1 + 2):
        h_ret("U", "U")
    return ag


def build_by_program(tile_xs, count, step_x=18):
    """Build `count` tiles by repeating (move + build) in a single arm pass."""
    origin_tip = {(0, 0): cu4.SR, (0, 1): cu4.SR, (1, 0): cu4.OR, (1, 1): cu4.OU}
    ag = cu4.ActiveGrid(dict(origin_tip))

    def h_adv():
        cu4.drive_arm(ag, cu4.S_PORT, cu4.SR + 1, cu4.SR, "11101101110000")
        cu4.drive_arm(ag, cu4.O_PORT, cu4.OR + 1, cu4.OR, "11000111011")

    def v_adv():
        cu4.drive_arm(ag, cu4.O_PORT, cu4.OR + 1, cu4.OR, "1100011001101011100")
        cu4.drive_arm(ag, cu4.S_PORT, cu4.SR + 1, cu4.SR, "1101111011")

    def h_ret(g, d):
        cu4.drive_arm(ag, cu4.O_PORT, cu4.OR + 1, cu4.OR, "11110")
        cu4.drive_arm(ag, cu4.S_PORT, cu4.SR + 1, cu4.SR, "11101110001")
        cu4.drive_arm(ag, cu4.O_PORT, cu4.OR + 1, cu4.OR, "110000110101" + cu4.GROW_CODE[d])
        cu4.drive_arm(ag, cu4.S_PORT, cu4.SR + 1, cu4.SR, "110111" + cu4.GROW_CODE[g])

    def v_ret(g, d):
        cu4.drive_arm(ag, cu4.O_PORT, cu4.OR + 1, cu4.OR, "110011101011011")
        cu4.drive_arm(ag, cu4.S_PORT, cu4.SR + 1, cu4.SR, "11100111011" + cu4.GROW_CODE[g])
        cu4.drive_arm(ag, cu4.O_PORT, cu4.OR + 1, cu4.OR, "1100011" + cu4.GROW_CODE[d])
        cu4.drive_arm(ag, cu4.S_PORT, cu4.SR + 1, cu4.SR, "11011")

    # Program: extend to corner, repeat(count): advance step_x, then retreat-write tile
    for _ in range(2):
        h_adv()
    for _ in range(2):
        v_adv()
    for k in range(count):
        n_adv = (step_x - 2) if k == 0 else step_x
        for _ in range(n_adv):
            h_adv()
    for k in range(count):
        if k < count - 1:
            for j in range(step_x):
                h_ret(tile_xs[2 * j], tile_xs[2 * j + 1])
        else:
            for j in range(step_x - 2):
                h_ret(tile_xs[2 * j], tile_xs[2 * j + 1])
            v_ret(tile_xs[2 * (step_x - 2)], tile_xs[2 * (step_x - 2) + 1])
            v_ret(tile_xs[2 * (step_x - 1)], tile_xs[2 * (step_x - 1) + 1])
    for _ in range(2):
        h_ret("U", "U")
    return ag


def main():
    tile_xs = (["T030", "T020", "T000", "T010"] * 9)[:36]
    ag_pic = build_by_picture(tile_xs, count=3)
    ag_prog = build_by_program(tile_xs, count=3, step_x=18)

    # PVP-0: exact cell-for-cell match (108 tile cells + 4 origin tip = 112 non-U)
    pic_nonzero = {k: v for k, v in ag_pic.cells.items() if v != cu4.U}
    prog_nonzero = {k: v for k, v in ag_prog.cells.items() if v != cu4.U}
    assert pic_nonzero == prog_nonzero and len(pic_nonzero) == 112, f"PVP-0 mismatch: {len(pic_nonzero)} vs {len(prog_nonzero)}"
    print(f"PVP-0 3x36-cell tiles picture vs program: {len(pic_nonzero)} cells (108 + 4 origin) identical  ok")

    # PVP-1: wrong count (2 vs 3 -> 76 vs 112 non-U, i.e. 72 vs 108 tile cells)
    ag_bad = build_by_program(tile_xs, count=2, step_x=18)
    bad_nonzero = {k: v for k, v in ag_bad.cells.items() if v != cu4.U}
    assert len(bad_nonzero) == 76 and bad_nonzero != pic_nonzero, "PVP-1 wrong count matched"
    print(f"PVP-1 wrong count (2 vs 3): {len(bad_nonzero)} (72+4) != {len(pic_nonzero)} (108+4) cells  ok")
    print("GATE PROGRAM-VS-PICTURE: PASS (2 of 2)")


if __name__ == "__main__":
    main()
