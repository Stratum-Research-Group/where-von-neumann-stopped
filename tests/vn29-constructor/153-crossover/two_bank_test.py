#!/usr/bin/env python3
"""TWO-BANK-TEST: Bank 1 captures Slot 1; Bank 2 placed right of tap_col (c_off=120) fed from (-10, 99)=C(0,0)."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "149-tape-reader-mc"))
sys.path.insert(1, os.path.join(REPO, "tests", "vn29-constructor", "153-crossover"))
import tape_reader_mc as trm
import reader_b3_routed as rbr
import cu4_repro_small as cu4
import vn29
import pp1

COL0_B1 = [12, 30, 48, -8]
R_BANK1 = [8, 8, 8, 20]

C_OFF = 120
COL0_B2 = [c + C_OFF for c in COL0_B1]  # [132, 150, 168, 112]
R_BANK2 = [8, 8, 8, 20]


def build_two_bank(tape_chars):
    cells = rbr.build_routed(tape_chars, attach_readout=False)
    n_chars = len(tape_chars)
    so_start_1 = -133 - trm.CHAR_PITCH * (n_chars - 1)
    cells[(0, so_start_1)] = trm.O_R

    # Proven stub at (-10, 99)=C(0,0) -> (-10, 100..198)=O_R -> (-10..19, 199)=O_D -> (20, 199..156)=O_L -> (20, 155)=O_U
    cells[(-10, 99)] = vn29.C(0, 0)
    for c in range(100, 199):
        if (-10, c) not in cells:
            cells[(-10, c)] = trm.O_R
    for r in range(-10, 19):
        assert (r, 199) not in cells, f"Collision at ({r}, 199)"
        cells[(r, 199)] = trm.O_D
    for c in range(199, 155, -1):
        assert (19, c) not in cells, f"Collision at (19, {c})"
        cells[(19, c)] = trm.O_L
    assert (19, 155) not in cells, "Collision at (19, 155)"
    cells[(19, 155)] = trm.O_U

    # Bank 2 H-tree (c + C_OFF)
    cells[(18, 35 + C_OFF)] = vn29.C(0, 0)
    for c in range(18 + C_OFF, 35 + C_OFF):
        cells[(18, c)] = trm.O_L
    cells[(18, 17 + C_OFF)] = trm.O_U
    cells[(17, 17 + C_OFF)] = trm.O_U
    cells[(16, 17 + C_OFF)] = vn29.C(0, 0)
    for c in range(9 + C_OFF, 17 + C_OFF):
        cells[(16, c)] = trm.O_L
    cells[(16, 8 + C_OFF)] = vn29.C(0, 0)
    for r in range(3, 16):
        cells[(r, 8 + C_OFF)] = trm.O_U
    for c in range(-11 + C_OFF, 8 + C_OFF):
        cells[(16, c)] = trm.O_L
    for r in range(3, 17):
        cells[(r, -12 + C_OFF)] = trm.O_U
    for r in range(17, 20):
        cells[(r, -12 + C_OFF)] = trm.O_D
    cells[(16, -12 + C_OFF)] = trm.O_D
    for c in range(18 + C_OFF, 26 + C_OFF):
        cells[(16, c)] = trm.O_R
    for r in range(3, 17):
        cells[(r, 26 + C_OFF)] = trm.O_U
    for c in range(36 + C_OFF, 53 + C_OFF):
        cells[(18, c)] = trm.O_R
    cells[(18, 53 + C_OFF)] = trm.O_U
    cells[(17, 53 + C_OFF)] = trm.O_U
    cells[(16, 53 + C_OFF)] = trm.O_L
    for c in range(45 + C_OFF, 53 + C_OFF):
        cells[(16, c)] = trm.O_L
    for r in range(3, 17):
        cells[(r, 44 + C_OFF)] = trm.O_U

    # Bank 2 stores + so_bus_2 (on r=0, c=65..164)
    for j in range(4):
        c0 = COL0_B2[j]
        rs = R_BANK2[j]
        for (r, c), s in pp1.build(c0).items():
            assert (rs + r, c) not in cells, f"Collision at ({rs+r}, {c})"
            cells[(rs + r, c)] = s
        cells[(rs + 2, c0 - 1)] = trm.O_R
        cells[(rs + 0, c0 - 1)] = trm.O_R
        cg = c0 - 4
        if j < 3:
            cells[(0, cg)] = vn29.C(0, 0)
            cells[(1, cg)] = trm.O_D
            cells[(2, cg)] = vn29.C(0, 0)
            cells[(2, cg + 1)] = trm.O_R
            for r in range(2, rs + 2):
                cells[(r, cg + 2)] = trm.O_D
            cells[(rs + 2, cg + 2)] = trm.O_R
        else:
            cells[(0, cg)] = vn29.C(0, 0)
            cells[(1, cg)] = trm.O_L
            cells[(1, cg - 1)] = trm.O_L
            for r in range(1, 53):
                cells[(r, cg - 2)] = trm.O_D
            cells[(53, cg - 2)] = vn29.C(0, 0)
            cells[(54, cg - 2)] = trm.O_R
            for r in range(54, 20, -1):
                cells[(r, cg - 1)] = trm.O_U
            cells[(20, cg - 1)] = trm.O_R
            cells[(20, cg)] = vn29.C(0, 0)
            cells[(20, cg + 1)] = trm.O_R
            for r in range(20, rs + 2):
                cells[(r, cg + 2)] = trm.O_D
            cells[(rs + 2, cg + 2)] = trm.O_R

    gate_cols_2 = {c0 - 4 for c0 in COL0_B2}
    so_start_2 = 65
    for c in range(so_start_2, 44 + C_OFF):
        if c not in gate_cols_2:
            assert (0, c) not in cells, f"Collision at (0, {c})"
            cells[(0, c)] = trm.O_R

    return cells, so_start_1, so_start_2


def read_bank(ag, r_bank, col0):
    return [1 if pp1.excited(ag.get(r_bank[j] + 2, col0[j] + 13)) else 0 for j in range(4)]


def main():
    for tape in [["T030", "T120"], ["T120", "T030"]]:
        cells, so1, so2 = build_two_bank(tape)
        ag = cu4.ActiveGrid(cells)
        d2 = [[] for _ in range(4)]
        pts = [(3, 8 + C_OFF), (3, 26 + C_OFF), (3, 44 + C_OFF), (19, -12 + C_OFF)]
        st = []
        for t in range(1, 520):
            if t in (1, 2):
                ag.set(0, so1, vn29.T(0, vn29.DIR_RIGHT, 1))
            ag.step()
            if pp1.excited(ag.get(-10, 103)):
                st.append(t)
            for j in range(4):
                if pp1.excited(ag.get(*pts[j])):
                    d2[j].append(t)
        print(f"{tape}: B1={read_bank(ag, R_BANK1, COL0_B1)}, stub(-10,103)={st}")
        for j in range(4):
            print(f"  B2 j={j} data={d2[j]}")


if __name__ == "__main__":
    main()
