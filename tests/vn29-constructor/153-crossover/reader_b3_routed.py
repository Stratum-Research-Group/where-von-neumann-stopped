#!/usr/bin/env python3
"""READER-B3-ROUTED: Reserve exit-to-j3 and b3-to-(22,9) routes first, place j=3 at R_STORE_3=20, c0=-8."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    "/home/akarta/Projects/0.WiP/Where Von Neumann Stopped, A Visit Flips the Cell",
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "149-tape-reader-mc"))
sys.path.insert(1, os.path.join(REPO, "tests", "vn29-constructor", "153-crossover"))
import tape_reader_mc as trm
import cu4_repro_small as cu4
import vn29
import pp1

COL0_ROUTED = [12, 30, 48, -8]
R_STORE_ROUTED = [8, 8, 8, 20]


def build_routed(tape_chars, attach_readout=True):
    cells, owners = {}, {}
    n_chars = len(tape_chars)
    tap_col = 80 + trm.CHAR_PITCH * (n_chars - 1)

    # 1. Reserve Route 1 (exit to j=3): (16, 8) -> (16, -12) -> (19, -12) -> so_gate_3 (20, -12)
    for c in range(-11, 8):
        trm.set_wire(cells, owners, (16, c), trm.O_L, "route_exit_j3")
    trm.set_wire(cells, owners, (16, -12), trm.O_D, "route_exit_j3")
    for r in range(17, 20):
        trm.set_wire(cells, owners, (r, -12), trm.O_D, "route_exit_j3")

    # 2. Reserve Route 2 (b3 to (22, 9)): (22, 5..9)
    if attach_readout:
        for c in range(6, 10):
            trm.set_wire(cells, owners, (22, c), trm.O_R, "route_b3_out")
        cells[(22, 7)] = vn29.C(0, 0)
        cells[(23, 7)] = trm.O_U
        cells[(24, 7)] = trm.O_U  # strobe input from below

    # 3. Place stores j=0..3 and start/so_chain/so_delay_3
    for j in range(4):
        c0 = COL0_ROUTED[j]
        rs = R_STORE_ROUTED[j]
        for (r, c), s in pp1.build(c0).items():
            trm.set_wire(cells, owners, (rs + r, c), s, f"pp1_{j}")
        trm.set_wire(cells, owners, (rs + 2, c0 - 1), trm.O_R, f"start_{j}")
        trm.set_wire(cells, owners, (rs + 0, c0 - 1), trm.O_R, f"start_{j}")
        cg = c0 - 4  # 8, 26, 44, -12
        if j < 3:
            trm.set_wire(cells, owners, (0, cg), vn29.C(0, 0), f"so_chain_{j}")
            trm.set_wire(cells, owners, (1, cg), trm.O_D, f"so_chain_{j}")
            trm.set_wire(cells, owners, (2, cg), vn29.C(0, 0), f"so_gate_{j}")
            trm.set_wire(cells, owners, (2, cg + 1), trm.O_R, f"start_{j}")
            for r in range(2, rs + 2):
                trm.set_wire(cells, owners, (r, cg + 2), trm.O_D, f"start_{j}")
            trm.set_wire(cells, owners, (rs + 2, cg + 2), trm.O_R, f"start_{j}")
        else:
            trm.set_wire(cells, owners, (0, cg), vn29.C(0, 0), "so_chain_3")
            trm.set_wire(cells, owners, (1, cg), trm.O_L, "so_delay_3")
            trm.set_wire(cells, owners, (1, cg - 1), trm.O_L, "so_delay_3")
            for r in range(1, 53):
                trm.set_wire(cells, owners, (r, cg - 2), trm.O_D, "so_delay_3")
            trm.set_wire(cells, owners, (53, cg - 2), vn29.C(0, 0), "so_delay_3")
            trm.set_wire(cells, owners, (54, cg - 2), trm.O_R, "so_delay_3")
            for r in range(54, 20, -1):
                trm.set_wire(cells, owners, (r, cg - 1), trm.O_U, "so_delay_3")
            trm.set_wire(cells, owners, (20, cg - 1), trm.O_R, "so_delay_3")
            trm.set_wire(cells, owners, (20, cg), vn29.C(0, 0), "so_gate_3")
            trm.set_wire(cells, owners, (20, cg + 1), trm.O_R, "start_3")
            for r in range(20, rs + 2):
                trm.set_wire(cells, owners, (r, cg + 2), trm.O_D, "start_3")
            trm.set_wire(cells, owners, (rs + 2, cg + 2), trm.O_R, "start_3")

    # 4. Tape, exit1_tap, remaining H-tree, so_bus
    for c in range(0, tap_col + 1):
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

    trm.set_wire(cells, owners, (18, 35), vn29.C(0, 0), "exit1_htree")
    for c in range(18, 35):
        trm.set_wire(cells, owners, (18, c), trm.O_L, "exit1_htree")
    trm.set_wire(cells, owners, (18, 17), trm.O_U, "exit1_htree")
    trm.set_wire(cells, owners, (17, 17), trm.O_U, "exit1_htree")
    trm.set_wire(cells, owners, (16, 17), vn29.C(0, 0), "exit1_htree")
    for c in range(9, 17):
        trm.set_wire(cells, owners, (16, c), trm.O_L, "exit1_htree")
    trm.set_wire(cells, owners, (16, 8), vn29.C(0, 0), "exit1_htree")
    for r in range(3, 16):
        trm.set_wire(cells, owners, (r, 8), trm.O_U, "exit1_htree")
    for c in range(18, 26):
        trm.set_wire(cells, owners, (16, c), trm.O_R, "exit1_htree")
    for r in range(3, 17):
        trm.set_wire(cells, owners, (r, 26), trm.O_U, "exit1_htree")

    for c in range(36, 53):
        trm.set_wire(cells, owners, (18, c), trm.O_R, "exit1_htree")
    trm.set_wire(cells, owners, (18, 53), trm.O_U, "exit1_htree")
    trm.set_wire(cells, owners, (17, 53), trm.O_U, "exit1_htree")
    trm.set_wire(cells, owners, (16, 53), trm.O_L, "exit1_htree")
    for c in range(45, 53):
        trm.set_wire(cells, owners, (16, c), trm.O_L, "exit1_htree")
    for r in range(3, 17):
        trm.set_wire(cells, owners, (r, 44), trm.O_U, "exit1_htree")

    gate_cols = {c0 - 4 for c0 in COL0_ROUTED}
    so_start = -133 - trm.CHAR_PITCH * (n_chars - 1)
    for c in range(so_start, 44):
        if c not in gate_cols:
            trm.set_wire(cells, owners, (0, c), trm.O_R, "so_bus")
    cells[(0, so_start)] = vn29.T(0, vn29.DIR_RIGHT, 1)

    return cells


def read_bits(ag):
    return [1 if pp1.excited(ag.get(R_STORE_ROUTED[j] + 2, COL0_ROUTED[j] + 13)) else 0 for j in range(4)]


def main():
    for ch, exp_bits, exp_probe in [("T030", [0, 1, 0, 1], 1), ("T020", [0, 1, 0, 0], 0)]:
        ag = cu4.ActiveGrid(build_routed([ch], attach_readout=True))
        probe = []
        for t in range(1, 320):
            if t == 280:
                ag.set(24, 7, vn29.T(0, vn29.DIR_UP, 1))
            ag.step()
            if pp1.excited(ag.get(22, 9)):
                probe.append(t)
        got = read_bits(ag)
        print(f"{ch}: held={got} (expected {exp_bits}), probe(22,9)={probe}")
        assert got == exp_bits, f"{ch}: {got} != {exp_bits}"
        assert len(probe) == exp_probe, f"{ch}: probe={probe}"
    print("GATE READER-B3-ROUTED: PASS (2 of 2)")


if __name__ == "__main__":
    main()
