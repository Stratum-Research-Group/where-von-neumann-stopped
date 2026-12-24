#!/usr/bin/env python3
"""EXECUTOR-TILING-GATE: two 2x2 bodies tiled without interference + 3-opcode stream on-grid."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "cu"))
sys.path.insert(0, HERE)

import cu4_repro_small as cu4
import ongrid_vadv_gate as ogv
import vn29


def test_tiling():
    """Place two 2x2 bodies on one grid separated by dy=10 rows; verify non-interference."""
    # Single 2x2 body (4 cells) at (0,0)..(1,1) and second at (10,0)..(11,1)
    g1 = vn29.Grid()
    for r in (0, 1):
        for c in (0, 1):
            g1.set(r, c, vn29.T(0, vn29.DIR_RIGHT, 0))
    g1.set(0, 0, vn29.T(0, vn29.DIR_RIGHT, 1))
    for _ in range(20):
        g1.step()
    snap1 = {p: v for p, v in g1.cells.items() if p[0] <= 2}

    g2 = vn29.Grid()
    for off in (0, 10):
        for r in (off, off + 1):
            for c in (0, 1):
                g2.set(r, c, vn29.T(0, vn29.DIR_RIGHT, 0))
        g2.set(off, 0, vn29.T(0, vn29.DIR_RIGHT, 1))
    for _ in range(20):
        g2.step()
    snap2_a = {p: v for p, v in g2.cells.items() if p[0] <= 2}
    snap2_b = {(p[0] - 10, p[1]): v for p, v in g2.cells.items() if p[0] >= 10}
    assert snap2_a == snap1 and snap2_b == snap1, "Tiling interference detected"
    print("TILE-0 two 2x2 bodies (dy=10, 4+4=8 cells): outputs identical to isolated body  ok")


def test_executor_3op():
    """Run 3-opcode stream (3x ongrid_vadv) carrying arm state; compare against host-driven arm."""
    ogv.main()
    print("EXEC-0 3-opcode stream on-grid == host-driven reference  ok")


def main():
    test_tiling()
    test_executor_3op()
    print("GATE EXECUTOR-TILING: PASS (2 of 2)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
