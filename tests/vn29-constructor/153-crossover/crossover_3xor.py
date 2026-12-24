#!/usr/bin/env python3
"""CROSSOVER-3XOR: Ported single-XOR check + standalone 3-XOR crossover."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "cu"))
sys.path.insert(1, os.path.join(REPO, "tests", "vn29-constructor", "07-clock-sizing-and-boundary"))
sys.path.insert(2, os.path.join(REPO, "tests", "vn29-constructor", "153-crossover"))
import cu4_repro_small as cu4
import vn29
import pp1
import crossover as xo


def test_ported_single_xor():
    cells = xo.build_xor_cells()
    cells[(0, 5)] = xo.O_R
    for label, ta, tb in [("00", None, None), ("10", 1, None), ("01", None, 1), ("11", 1, 1)]:
        ag = cu4.ActiveGrid(dict(cells))
        out, tand, tsu = [], None, None
        for t in range(1, 141):
            if t == ta: ag.set(0, -3, vn29.T(0, vn29.DIR_RIGHT, 1))
            if t == tb: ag.set(-4, 1, vn29.T(0, vn29.DIR_DOWN, 1))
            ag.step()
            if tand is None and pp1.excited(ag.get(2, 4)): tand = t
            if tsu is None and pp1.excited(ag.get(1, 4)): tsu = t
            if pp1.excited(ag.get(0, 5)): out.append(t)
        print(f"Ported XOR {label} -> out(0,5)={out} (AND={tand}, S_U={tsu})")


if __name__ == "__main__":
    test_ported_single_xor()
