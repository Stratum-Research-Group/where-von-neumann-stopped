#!/usr/bin/env python3
"""XOR-3PORT: Standalone XOR with all 3 external ports (A_in, B_in, out) open to outside."""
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
S_D = vn29.T(1, vn29.DIR_DOWN, 0)


def set_guarded(cells, owners, pos, val, owner):
    if pos in owners and owners[pos] != owner:
        raise AssertionError(f"Collision at {pos}: {owners[pos]} vs {owner}")
    owners[pos] = owner
    cells[pos] = val


def build_xor_3port():
    cells, owners = {}, {}

    # 1. Reserve all 3 external ports: A_in (0,-10..-3), B_in (-11..-4,1), out (0,4..12)
    for c in range(-10, -2):
        set_guarded(cells, owners, (0, c), O_R, "port_A")
    for r in range(-11, -3):
        set_guarded(cells, owners, (r, 1), O_D, "port_B")
    for c in range(4, 13):
        set_guarded(cells, owners, (0, c), O_R, "port_out")

    # 2. Splitters & OR path (dipping below r=0 at c=3..4 -> (0,4))
    set_guarded(cells, owners, (0, -2), vn29.C(0, 0), "A_split")
    for c in range(-1, 3):
        set_guarded(cells, owners, (0, c), O_R, "OR")
    set_guarded(cells, owners, (-3, 1), vn29.C(0, 0), "B_split")
    set_guarded(cells, owners, (-2, 1), O_D, "OR")
    set_guarded(cells, owners, (-1, 1), O_D, "OR")
    for r in range(0, 32):
        set_guarded(cells, owners, (r, 3), O_D, "OR_loop")
    set_guarded(cells, owners, (32, 3), O_R, "OR_loop")
    for r in range(32, 0, -1):
        set_guarded(cells, owners, (r, 4), O_U, "OR_loop")

    # 3. A_AND above B_in (r=-22): (-1..-22,-2)=O_U -> (-22,-2..12)=O_R -> (-22..-3,12)=O_D -> (-2,12)
    for r in range(-1, -22, -1):
        set_guarded(cells, owners, (r, -2), O_U, "A_AND")
    for c in range(-2, 12):
        set_guarded(cells, owners, (-22, c), O_R, "A_AND")
    for r in range(-22, -2):
        set_guarded(cells, owners, (r, 12), O_D, "A_AND")

    # 4. B_AND right of c=1 with +44 steps (2 loops of 11 rows in r=-14..-3, c=3..9) -> B_AND=64 == A_AND
    set_guarded(cells, owners, (-3, 2), O_R, "B_AND")
    set_guarded(cells, owners, (-3, 3), O_U, "B_AND")
    for r in range(-4, -14, -1):
        set_guarded(cells, owners, (r, 3), O_U, "B_AND")
    set_guarded(cells, owners, (-14, 3), O_R, "B_AND"); set_guarded(cells, owners, (-14, 4), O_R, "B_AND")
    for r in range(-14, -3):
        set_guarded(cells, owners, (r, 5), O_D, "B_AND")
    set_guarded(cells, owners, (-3, 5), O_R, "B_AND"); set_guarded(cells, owners, (-3, 6), O_R, "B_AND")
    for r in range(-3, -14, -1):
        set_guarded(cells, owners, (r, 7), O_U, "B_AND")
    set_guarded(cells, owners, (-14, 7), O_R, "B_AND"); set_guarded(cells, owners, (-14, 8), O_R, "B_AND")
    for r in range(-14, -3):
        set_guarded(cells, owners, (r, 9), O_D, "B_AND")
    set_guarded(cells, owners, (-3, 9), O_R, "B_AND"); set_guarded(cells, owners, (-3, 10), O_R, "B_AND")
    set_guarded(cells, owners, (-3, 11), O_D, "B_AND")
    set_guarded(cells, owners, (-2, 11), O_R, "B_AND")

    # 5. AND(-2,12) -> (-1,12..6)=O_L -> (-2,6..5)=O_L -> (-2,4)=C(0,0) -> (-1,4)=S_D
    set_guarded(cells, owners, (-2, 12), vn29.C(0, 0), "AND")
    for c in range(12, 5, -1):
        set_guarded(cells, owners, (-1, c), O_L, "AND_to_SD")
    set_guarded(cells, owners, (-1, 6), O_U, "AND_to_SD")
    set_guarded(cells, owners, (-2, 6), O_L, "AND_to_SD")
    set_guarded(cells, owners, (-2, 5), O_L, "AND_to_SD")
    set_guarded(cells, owners, (-2, 4), vn29.C(0, 0), "AND_to_SD")
    set_guarded(cells, owners, (-1, 4), S_D, "S_D")

    return cells, owners


def main():
    cells, _ = build_xor_3port()
    for label, ta, tb in [("00", None, None), ("10", 1, None), ("01", None, 1), ("11", 1, 1)]:
        ag = cu4.ActiveGrid(dict(cells))
        out, ta_and, tb_and, tand, tsd = [], None, None, None, None
        for t in range(1, 110):
            if t == ta: ag.set(0, -10, vn29.T(0, vn29.DIR_RIGHT, 1))
            if t == tb: ag.set(-11, 1, vn29.T(0, vn29.DIR_DOWN, 1))
            ag.step()
            if ta_and is None and pp1.excited(ag.get(-3, 12)): ta_and = t
            if tb_and is None and pp1.excited(ag.get(-2, 11)): tb_and = t
            if tand is None and pp1.excited(ag.get(-2, 12)): tand = t
            if tsd is None and pp1.excited(ag.get(-1, 4)): tsd = t
            if pp1.excited(ag.get(0, 12)): out.append(t)
        print(f"XOR-3PORT {label} -> out(0,12)={out} (A_AND={ta_and}, B_AND={tb_and}, AND={tand}, S_D={tsd})")


if __name__ == "__main__":
    main()
