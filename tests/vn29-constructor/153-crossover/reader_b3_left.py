#!/usr/bin/env python3
"""READER-B3-LEFT: Place j=3 (b3) store at c0=-6 (cg=-10) on the arm side of exit1_tap."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "149-tape-reader-mc"))
import tape_reader_mc as trm
import cu4_repro_small as cu4
import vn29
import pp1

COL0_LEFT = [12, 30, 48, -6]


def build_mc_and_store_b3left(tape_chars, sever_advance=False):
    cells = {}
    owners = {}
    for j in range(4):
        c0 = COL0_LEFT[j]
        for (r, c), s in pp1.build(c0).items():
            cells[(trm.R_STORE + r, c)] = s
        cells[(trm.R_STORE + 2, c0 - 1)] = trm.O_R
        cells[(trm.R_STORE + 0, c0 - 1)] = trm.O_R
        cg = c0 - 4  # 8, 26, 44, -10
        if j < 3:
            trm.set_wire(cells, owners, (0, cg), vn29.C(0, 0), f"so_chain_{j}")
            trm.set_wire(cells, owners, (1, cg), trm.O_D, f"so_chain_{j}")
        else:
            trm.set_wire(cells, owners, (0, cg), vn29.C(0, 0), "so_chain_3")
            trm.set_wire(cells, owners, (1, cg), trm.O_L, "so_delay_3")
            trm.set_wire(cells, owners, (1, cg - 1), trm.O_L, "so_delay_3")
            for r in range(1, 47):
                trm.set_wire(cells, owners, (r, cg - 2), trm.O_D, "so_delay_3")
            trm.set_wire(cells, owners, (47, cg - 2), vn29.C(0, 0), "so_delay_3")
            for r in range(47, 2, -1):
                trm.set_wire(cells, owners, (r, cg - 1), trm.O_U, "so_delay_3")
            trm.set_wire(cells, owners, (2, cg - 1), trm.O_R, "so_delay_3")
        trm.set_wire(cells, owners, (2, cg), vn29.C(0, 0), f"so_gate_{j}")
        trm.set_wire(cells, owners, (2, cg + 1), trm.O_R, f"start_{j}")
        for r in range(2, trm.R_STORE + 2):
            trm.set_wire(cells, owners, (r, cg + 2), trm.O_D, f"start_{j}")
        trm.set_wire(cells, owners, (trm.R_STORE + 2, cg + 2), trm.O_R, f"start_{j}")

    n_chars = len(tape_chars)
    tap_col = 80 + trm.CHAR_PITCH * (n_chars - 1)
    for c in range(0, tap_col + 1):
        if sever_advance and c == trm.CHAR_PITCH:
            continue
        cells[(trm.R_TAPE, c)] = trm.O_R
    for k, ch in enumerate(tape_chars):
        base = trm.CHAR_PITCH * k
        for j, b in enumerate(trm.CHAR_CODE[ch]):
            if b == "1":
                cells[(trm.R_TAPE, base + 57 - 19 * j)] = vn29.T(0, vn29.DIR_RIGHT, 1)

    cells[(trm.R_TAPE, tap_col)] = trm.O_D
    for r in range(trm.R_TAPE + 1, 20):
        trm.set_wire(cells, owners, (r, tap_col), trm.O_D, "exit1_tap")
    for c in range(36, tap_col + 1):
        trm.set_wire(cells, owners, (20, c), trm.O_L, "exit1_tap")
    trm.set_wire(cells, owners, (20, 35), trm.O_U, "exit1_tap")
    trm.set_wire(cells, owners, (19, 35), trm.O_U, "exit1_tap")

    # H-tree: (18, 35) -> (18, 17) and (18, 53)
    # Left side: (16, 17) -> (16, 8) [j=0], and from (16, 8) -> (16, -10) -> (3, -10) [j=3]
    trm.set_wire(cells, owners, (18, 35), vn29.C(0, 0), "exit1_htree")
    for c in range(18, 35):
        trm.set_wire(cells, owners, (18, c), trm.O_L, "exit1_htree")
    trm.set_wire(cells, owners, (18, 17), trm.O_U, "exit1_htree")
    trm.set_wire(cells, owners, (17, 17), trm.O_U, "exit1_htree")
    trm.set_wire(cells, owners, (16, 17), vn29.C(0, 0), "exit1_htree")
    for c in range(9, 17):
        trm.set_wire(cells, owners, (16, c), trm.O_L, "exit1_htree")
    trm.set_wire(cells, owners, (16, 8), vn29.C(0, 0), "exit1_htree")
    for c in range(-9, 8):
        trm.set_wire(cells, owners, (16, c), trm.O_L, "exit1_htree")
    for r in range(3, 17):
        trm.set_wire(cells, owners, (r, -10), trm.O_U, "exit1_htree")
    for c in range(18, 26):
        trm.set_wire(cells, owners, (16, c), trm.O_R, "exit1_htree")
    for r in range(3, 16):
        trm.set_wire(cells, owners, (r, 8), trm.O_U, "exit1_htree")
    for r in range(3, 17):
        trm.set_wire(cells, owners, (r, 26), trm.O_U, "exit1_htree")

    # Right side: (18, 36..53) -> (16, 53) -> (16, 44) [j=2] only
    for c in range(36, 53):
        trm.set_wire(cells, owners, (18, c), trm.O_R, "exit1_htree")
    trm.set_wire(cells, owners, (18, 53), trm.O_U, "exit1_htree")
    trm.set_wire(cells, owners, (17, 53), trm.O_U, "exit1_htree")
    trm.set_wire(cells, owners, (16, 53), trm.O_L, "exit1_htree")
    for c in range(45, 53):
        trm.set_wire(cells, owners, (16, c), trm.O_L, "exit1_htree")
    for r in range(3, 17):
        trm.set_wire(cells, owners, (r, 44), trm.O_U, "exit1_htree")

    gate_cols = {c0 - 4 for c0 in COL0_LEFT}
    so_start = -133 - trm.CHAR_PITCH * (n_chars - 1)
    for c in range(so_start, 44):
        if c not in gate_cols:
            trm.set_wire(cells, owners, (0, c), trm.O_R, "so_bus")
    cells[(0, so_start)] = vn29.T(0, vn29.DIR_RIGHT, 1)

    return cells


def read_store_bits_left(ag):
    return [1 if pp1.excited(ag.get(trm.R_STORE + 2, COL0_LEFT[j] + 13)) else 0 for j in range(4)]


def main():
    for ch, exp in [("T030", [0, 1, 0, 1]), ("T020", [0, 1, 0, 0])]:
        ag = cu4.ActiveGrid(build_mc_and_store_b3left([ch]))
        for _ in range(270):
            ag.step()
        got = read_store_bits_left(ag)
        print(f"{ch} -> held={got} (expected {exp})")
        assert got == exp, f"{ch}: {got} != {exp}"
    print("GATE READER-B3-LEFT: PASS")


if __name__ == "__main__":
    main()
