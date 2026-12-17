#!/usr/bin/env python3
"""TWO-BANK-TEST: Bank 1 captures Slot 1, Bank 2 captures Slot 2 simultaneously; clear Bank 1 and verify Bank 2 holds."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    "/home/akarta/Projects/0.WiP/Where Von Neumann Stopped, A Visit Flips the Cell",
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "149-tape-reader-mc"))
sys.path.insert(1, os.path.join(REPO, "tests", "vn29-constructor", "153-crossover"))
import tape_reader_mc as trm
import reader_b3_routed as rbr
import cu4_repro_small as cu4
import vn29
import pp1

COL0 = [12, 30, 48, -8]
R_BANK1 = [8, 8, 8, 20]
R_BANK2 = [58, 58, 58, 70]


def build_two_bank(tape_chars):
    cells = rbr.build_routed(tape_chars, attach_readout=False)
    n_chars = len(tape_chars)
    so_start = -133 - trm.CHAR_PITCH * (n_chars - 1)
    cells[(0, so_start)] = trm.O_R

    # Bank 2: exact r+50 copy of Bank 1's stores, so_bus_2, and H-tree
    # Fed from (16, 53)=C(0,0) -> (16, 54..100)=O_R -> (16..67, 101)=O_D -> (68, 101..36)=O_L -> (68, 35)=C(0,0)
    cells[(16, 53)] = vn29.C(0, 0)
    for c in range(54, 105):
        assert (16, c) not in cells, f"Collision at (16, {c})"
        cells[(16, c)] = trm.O_R
    for r in range(16, 68):
        assert (r, 105) not in cells, f"Collision at ({r}, 105)"
        cells[(r, 105)] = trm.O_D
    for c in range(105, 35, -1):
        assert (68, c) not in cells, f"Collision at (68, {c})"
        cells[(68, c)] = trm.O_L

    # Bank 2 H-tree (r+50)
    cells[(68, 35)] = vn29.C(0, 0)
    for c in range(18, 35):
        cells[(68, c)] = trm.O_L
    cells[(68, 17)] = trm.O_U
    cells[(67, 17)] = trm.O_U
    cells[(66, 17)] = vn29.C(0, 0)
    for c in range(9, 17):
        cells[(66, c)] = trm.O_L
    cells[(66, 8)] = vn29.C(0, 0)
    for r in range(53, 66):
        cells[(r, 8)] = trm.O_U
    for c in range(-11, 8):
        cells[(66, c)] = trm.O_L
    for r in range(53, 67):
        cells[(r, -12)] = trm.O_U
    for c in range(18, 26):
        cells[(66, c)] = trm.O_R
    for r in range(53, 67):
        cells[(r, 26)] = trm.O_U
    for c in range(36, 53):
        cells[(68, c)] = trm.O_R
    cells[(68, 53)] = trm.O_U
    cells[(67, 53)] = trm.O_U
    cells[(66, 53)] = trm.O_L
    for c in range(45, 53):
        cells[(66, c)] = trm.O_L
    for r in range(53, 67):
        cells[(r, 44)] = trm.O_U

    # Bank 2 stores + so_bus_2
    for j in range(4):
        c0 = COL0[j]
        rs = R_BANK2[j]
        for (r, c), s in pp1.build(c0).items():
            cells[(rs + r, c)] = s
        cells[(rs + 2, c0 - 1)] = trm.O_R
        cells[(rs + 0, c0 - 1)] = trm.O_R
        cg = c0 - 4
        if j < 3:
            cells[(50, cg)] = vn29.C(0, 0)
            cells[(51, cg)] = trm.O_D
            cells[(52, cg)] = vn29.C(0, 0)
            cells[(52, cg + 1)] = trm.O_R
            for r in range(52, rs + 2):
                cells[(r, cg + 2)] = trm.O_D
            cells[(rs + 2, cg + 2)] = trm.O_R
        else:
            cells[(50, cg)] = vn29.C(0, 0)
            cells[(51, cg)] = trm.O_L
            cells[(51, cg - 1)] = trm.O_L
            for r in range(51, 103):
                cells[(r, cg - 2)] = trm.O_D
            cells[(103, cg - 2)] = vn29.C(0, 0)
            cells[(104, cg - 2)] = trm.O_R
            for r in range(104, 70, -1):
                cells[(r, cg - 1)] = trm.O_U
            cells[(70, cg - 1)] = trm.O_R
            cells[(70, cg)] = vn29.C(0, 0)
            cells[(70, cg + 1)] = trm.O_R
            for r in range(70, rs + 2):
                cells[(r, cg + 2)] = trm.O_D
            cells[(rs + 2, cg + 2)] = trm.O_R

    gate_cols = {c0 - 4 for c0 in COL0}
    for c in range(so_start, 44):
        if c not in gate_cols:
            cells[(50, c)] = trm.O_R

    return cells, so_start


def read_bank(ag, r_bank):
    return [1 if pp1.excited(ag.get(r_bank[j] + 2, COL0[j] + 13)) else 0 for j in range(4)]


def clear_bank1(ag):
    for j in range(4):
        c0 = COL0[j]
        rs = R_BANK1[j]
        for (r, c), s in pp1.build(c0).items():
            ag.set(rs + r, c, s)


def main():
    # Path from (16, 53) to (68, 35) is 9+52+27 = 88 steps (+2 for C(0,0) = ~90 steps)
    # So Slot 2 strobe on so_bus_2 is around 96 + 90 = 186..187
    for tape, exp1, exp2 in [
        (["T030", "T120"], [1, 0, 0, 0], [0, 1, 0, 1]),
        (["T120", "T030"], [0, 1, 0, 1], [1, 0, 0, 0]),
    ]:
        cells, so_start = build_two_bank(tape)
        ag = cu4.ActiveGrid(cells)
        for t in range(1, 650):
            if t in (1, 2):
                ag.set(0, so_start, vn29.T(0, vn29.DIR_RIGHT, 1))
            if t in (264, 265):
                ag.set(50, so_start, vn29.T(0, vn29.DIR_RIGHT, 1))
            if t == 345:
                b1_pre = read_bank(ag, R_BANK1)
                clear_bank1(ag)
            ag.step()
        b1_post = read_bank(ag, R_BANK1)
        b2_post = read_bank(ag, R_BANK2)
        print(f"{tape}: B1_pre={b1_pre} (exp {exp1}), B1_post={b1_post}, B2_post={b2_post} (exp {exp2})")
        assert b1_pre == exp1 and b1_post == [0, 0, 0, 0] and b2_post == exp2
    print("GATE TWO-BANK: PASS (2 of 2)")


if __name__ == "__main__":
    main()
