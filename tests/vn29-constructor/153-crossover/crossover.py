#!/usr/bin/env python3
"""CROSSOVER: Standalone XOR gate first, then 3-XOR vn29 crossover."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    "/home/akarta/Projects/0.WiP/Where Von Neumann Stopped, A Visit Flips the Cell",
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


def test_xor():
    # A at (0,0)=O_R -> (0,1)=O_R (OR) -> (0,2)=O_R -> (0,3)=O_R (out)
    # B at (-1,1)=O_D -> (0,1)=O_R (OR)
    # AND: A also splits down at (0,0)=C(0,0)? Use (0,-1)=O_R -> (0,0)=C(0,0) -> (0,1)=O_R and (1,0)=O_D
    # B at (-2,1)=O_D -> (-1,1)=C(0,0) -> (0,1)=O_R and (-1,2)=O_R -> ...
    # Simpler: A at (0,-1)=O_R -> (0,0)=C(0,0) (splits to (0,1)=O_R and (1,0)=O_D -> (2,0)=O_R -> (2,1)=O_R -> (2,2)=C(0,0))
    # B at (-2,2)=O_D -> (-1,2)=C(0,0) (splits to (-1,1)=O_L -> (0,1)=O_R? and (0,2)? no, (1,2)=O_D -> (2,2)=C(0,0))
    # Let's test A(0,-1) + B(-2,1) with OR at (0,1) and AND at (2,2) -> S_U at (1,2) killing (0,2):
    cells = {
        (0, -1): O_R, (0, 0): vn29.C(0, 0), (0, 1): O_R, (0, 2): O_R, (0, 3): O_R,
        (1, 0): O_D, (2, 0): O_R, (2, 1): O_R, (2, 2): vn29.C(0, 0),
        (-2, 1): O_D, (-1, 1): vn29.C(0, 0),
        (-1, 2): O_R, (-1, 3): O_D, (0, 3): O_R,  # wait: (0,3) is out! Put B's AND branch at c=4 -> (2,4) -> (2,2)?
    }
    # Cleanest: A at (0,0)=O_R, B at (-1,1)=O_D, OR at (0,1)=O_R -> (0,2)=O_R -> (0,3)=O_R
    # No, let's just test:
    cells = {
        (0, -1): O_R, (0, 0): vn29.C(0, 0), (0, 1): O_R, (0, 2): O_R, (0, 3): O_R,
        (1, 0): O_D, (2, 0): O_R, (2, 1): O_R, (2, 2): vn29.C(0, 0),
        (-2, 1): O_D, (-1, 1): vn29.C(0, 0),
        (-1, 2): O_D, (1, 2): S_U,
    }
    # Wait: (-1,2)=O_D points into (0,2)=O_R! We want B's AND branch to go to (2,2) without touching (0,2).
    # A(0,-1) -> (0,0)=C(0,0) -> AND: (1,0)->(4,0)->(4,4)->(3,4)->(2,4)=C(0,0) (11 steps)
    # B(-2,1) -> (-1,1)=C(0,0) -> AND: (-1,2..6)->(2,6)->(2,5)->(2,4)=C(0,0) (11 steps)
    # OR: (0,1)->(0,2)->(0,3)->(-3,3)->(-3,10)->(0,10)->(0,4)? Simpler: (0,1) -> down? No, (0,4) is killed by (1,4)=S_U at t=14!
    cells = {
        # OR path: (0,1) -> (-4,1) -> (-4,4) -> (0,4) -> (0,5) (13 steps to (0,4))
        (0, -1): O_R, (0, 0): vn29.C(0, 0),
        (0, 1): O_U, (-1, 1): vn29.C(0, 0),
        # Wait: (-1,1) is B's splitter! Put OR detour at c=2: (0,1)=O_R -> (0,2)=O_U -> (-4,2)..(-4,4)->(0,4)->(0,5)
    }
    cells = {
        (0, -1): O_R, (0, 0): vn29.C(0, 0), (0, 1): O_R, (0, 2): O_R,
        (0, 3): O_U, (-1, 3): O_U, (-2, 3): O_U, (-3, 3): O_U, (-4, 3): O_U, (-5, 3): O_U, (-6, 3): O_U, (-7, 3): O_U,
        (-8, 3): O_R, (-8, 4): O_D, (-7, 4): O_D, (-6, 4): O_D, (-5, 4): O_D, (-4, 4): O_D, (-3, 4): O_D, (-2, 4): O_D, (-1, 4): O_D, (0, 4): O_R, (0, 5): O_R,
        # A's AND path (11 steps to (2,4)): (1,0)->(2,0)->(3,0)->(4,0)->(4,1)->(4,2)->(4,3)->(4,4)->(3,4)->(2,4)
        (1, 0): O_D, (2, 0): O_D, (3, 0): O_D, (4, 0): O_R, (4, 1): O_R, (4, 2): O_R, (4, 3): O_R, (4, 4): O_U, (3, 4): O_U,
        (2, 4): vn29.C(0, 0),
        # B's AND path (11 steps to (2,4)): (-2,1)->(-1,1)=C(0,0)->(0,1) for OR, and (-1,2)? No, (-1,2) is O_U!
        # Put B's AND path left at (-1,0)? No, (0,0) is A! Put B at (-2,1)->(-1,1)=C(0,0) -> (-1,0)=O_L? No, (0,-1) is A!
        # Put B's splitter at (-3,1)=C(0,0), (-2,1)=O_D -> (-1,1)=O_D -> (0,1)=O_R!
        (-4, 1): O_D, (-3, 1): vn29.C(0, 0), (-2, 1): O_D, (-1, 1): O_D,
        (-3, 2): O_R, (-3, 3): O_R,  # wait: (-3,2) is O_U! Put B's AND path at r=-5: (-3,1) -> (-3,0) -> (-5,0) -> (-5,6) -> (2,6) -> (2,4)!
    }
    cells = {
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
