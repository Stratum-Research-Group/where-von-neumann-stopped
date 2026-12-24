#!/usr/bin/env python3
"""XOR-EDGE: Single XOR with reserved right-edge port (0,4..12) clear of A_AND and B_AND."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "cu"))
sys.path.insert(1, os.path.join(REPO, "tests", "vn29-constructor", "07-clock-sizing-and-boundary"))
import cu4_repro_small as cu4
import vn29
import pp1

O_R = vn29.T(0, vn29.DIR_RIGHT, 0)
O_L = vn29.T(0, vn29.DIR_LEFT, 0)
O_D = vn29.T(0, vn29.DIR_DOWN, 0)
O_U = vn29.T(0, vn29.DIR_UP, 0)
S_U = vn29.T(1, vn29.DIR_UP, 0)


def build_xor_edge():
    cells = {}
    # 1. Reserve right-edge port (0,4) and external wire (0,5..12)
    for c in range(4, 13):
        cells[(0, c)] = O_R

    # 2. A input & OR path: (0,-3) -> (0,-2)=C(0,0) -> (0,-1..3) -> +41-step loop above r=0 (c=3..4, r=-24..0) -> (0,4)
    cells[(0, -3)] = O_R
    cells[(0, -2)] = vn29.C(0, 0)
    for c in range(-1, 3):
        cells[(0, c)] = O_R
    # Loop up c=3 to r=-20 (40 steps) + 1? Wait: up 20, right 1, down 20 = 42 steps (even), so dt=+2 (t_or=50 -> out=58, still in [0..2]!).
    for r in range(0, -25, -1):
        cells[(r, 3)] = O_U
    cells[(-25, 3)] = O_R
    for r in range(-25, 0):
        cells[(r, 4)] = O_D

    # 3. B input & OR merge: (-4,1) -> (-3,1)=C(0,0) -> (-2,1), (-1,1) -> (0,1)
    cells[(-4, 1)] = O_D
    cells[(-3, 1)] = vn29.C(0, 0)
    cells[(-2, 1)] = O_D
    cells[(-1, 1)] = O_D

    # 4. A_AND: r=13 -> A_AND=53 == B_AND
    for r in range(1, 13):
        cells[(r, -2)] = O_D
    cells[(13, -2)] = O_R; cells[(13, -1)] = O_R
    for r in range(13, 2, -1):
        cells[(r, 0)] = O_U
    cells[(2, 0)] = O_R; cells[(2, 1)] = O_R
    for r in range(2, 13):
        cells[(r, 2)] = O_D
    cells[(13, 2)] = O_R; cells[(13, 3)] = O_R
    for r in range(13, 2, -1):
        cells[(r, 4)] = O_U
    cells[(2, 4)] = vn29.C(0, 0)
    cells[(1, 4)] = S_U

    # 5. B_AND: r=16 (2 rows below A_AND r=14) -> B_AND=53
    for c in range(0, -5, -1):
        cells[(-3, c)] = O_L
    for r in range(-3, 16):
        cells[(r, -5)] = O_D
    for c in range(-5, 6):
        cells[(16, c)] = O_R
    for r in range(16, 2, -1):
        cells[(r, 6)] = O_U
    cells[(2, 6)] = O_L
    cells[(2, 5)] = O_L

    return cells


def main():
    cells = build_xor_edge()
    for label, ta, tb in [("00", None, None), ("10", 1, None), ("01", None, 1), ("11", 1, 1)]:
        ag = cu4.ActiveGrid(dict(cells))
        out, ta34, tb25, tand, tsu = [], None, None, None, None
        for t in range(1, 80):
            if t == ta: ag.set(0, -3, vn29.T(0, vn29.DIR_RIGHT, 1))
            if t == tb: ag.set(-4, 1, vn29.T(0, vn29.DIR_DOWN, 1))
            ag.step()
            if ta34 is None and pp1.excited(ag.get(3, 4)): ta34 = t
            if tb25 is None and pp1.excited(ag.get(2, 5)): tb25 = t
            if tand is None and pp1.excited(ag.get(2, 4)): tand = t
            if tsu is None and pp1.excited(ag.get(1, 4)): tsu = t
            if pp1.excited(ag.get(0, 12)): out.append(t)
        print(f"XOR-EDGE {label} -> out(0,12)={out} (A_AND={ta34}, B_AND={tb25}, AND={tand}, S_U={tsu})")


if __name__ == "__main__":
    main()
