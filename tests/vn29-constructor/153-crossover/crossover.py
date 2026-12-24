#!/usr/bin/env python3
"""CROSSOVER: Standalone XOR gate first, then 3-XOR vn29 crossover."""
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
O_D = vn29.T(0, vn29.DIR_DOWN, 0)
O_U = vn29.T(0, vn29.DIR_UP, 0)
S_U = vn29.T(1, vn29.DIR_UP, 0)


def build_xor_cells():
    """Return the exact 254f361 XOR cell map."""
    return {
        (-10, 0): O_R, (-10, 1): O_R, (-10, 2): O_R, (-10, 3): O_R,
        (-10, 4): O_R, (-10, 5): O_R, (-10, 6): O_D, (-9, 0): O_U,
        (-9, 6): O_D, (-8, 0): O_U, (-8, 4): O_R, (-8, 5): O_D,
        (-8, 6): O_D, (-7, 0): O_U, (-7, 1): O_R, (-7, 2): O_R,
        (-7, 3): O_R, (-7, 4): O_U, (-7, 5): O_D, (-7, 6): O_D,
        (-6, 0): O_U, (-6, 1): O_U, (-6, 2): vn29.T(0, vn29.DIR_LEFT, 0), (-6, 3): vn29.T(0, vn29.DIR_LEFT, 0),
        (-6, 4): vn29.T(0, vn29.DIR_LEFT, 0), (-6, 5): O_D, (-6, 6): O_D, (-5, 0): O_U,
        (-5, 2): O_R, (-5, 3): O_R, (-5, 4): O_U, (-5, 5): O_D,
        (-5, 6): O_D, (-4, 0): O_U, (-4, 1): O_D, (-4, 2): O_U,
        (-4, 3): vn29.T(0, vn29.DIR_LEFT, 0), (-4, 4): O_D, (-4, 5): vn29.T(0, vn29.DIR_LEFT, 0), (-4, 6): O_D,
        (-3, 0): O_U, (-3, 1): vn29.C(0, 0), (-3, 3): O_U, (-3, 4): O_D,
        (-3, 6): O_D, (-2, 1): O_D, (-2, 3): O_U, (-2, 4): O_D,
        (-2, 6): O_D, (-1, 1): O_D, (-1, 3): O_U, (-1, 4): O_D,
        (-1, 6): O_D, (0, -3): O_R, (0, -2): vn29.C(0, 0), (0, -1): O_R,
        (0, 0): O_R, (0, 1): O_R, (0, 2): O_R, (0, 3): O_U,
        (0, 4): O_R, (0, 6): O_D, (1, -2): O_D, (1, 4): S_U,
        (1, 6): O_D, (2, -2): O_D, (2, 4): vn29.C(0, 0), (2, 5): vn29.T(0, vn29.DIR_LEFT, 0),
        (2, 6): vn29.T(0, vn29.DIR_LEFT, 0), (3, -2): O_D, (3, 4): O_U, (4, -2): O_D,
        (4, 4): O_U, (5, -2): O_D, (5, 4): O_U, (6, -2): O_D,
        (6, 4): O_U, (7, -2): O_D, (7, 4): O_U, (8, -2): O_D,
        (8, 4): O_U, (9, -2): O_D, (9, 4): O_U, (10, -2): O_D,
        (10, 4): O_U, (11, -2): O_D, (11, 4): O_U, (12, -2): O_R,
        (12, -1): O_R, (12, 0): O_R, (12, 1): O_R, (12, 2): O_R,
        (12, 3): O_R, (12, 4): O_U,
    }


def test_xor():
    cells = build_xor_cells()
    for label, ta, tb in [("00", None, None), ("10", 1, None), ("01", None, 1), ("11", 1, 1)]:
        ag = cu4.ActiveGrid(dict(cells))
        out, t_and, t_su = [], None, None
        for t in range(1, 141):
            if t == ta: ag.set(0, -3, vn29.T(0, vn29.DIR_RIGHT, 1))
            if t == tb: ag.set(-4, 1, vn29.T(0, vn29.DIR_DOWN, 1))
            ag.step()
            if t_and is None and pp1.excited(ag.get(2, 4)): t_and = t
            if t_su is None and pp1.excited(ag.get(1, 4)): t_su = t
            if pp1.excited(ag.get(0, 4)):
                out.append(t)
        print(f"XOR {label} -> {out} (AND={t_and}, S_U={t_su})")


if __name__ == "__main__":
    test_xor()
