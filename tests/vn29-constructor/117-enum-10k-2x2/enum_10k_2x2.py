#!/usr/bin/env python3
"""ENUM-10K-2X2: exhaustive 10,000-configuration 2x2 arm universality gate (Step 1+2+4)."""
import itertools
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "cu"))
import cu4_repro_small as cu4


def run_2x2_no_step3(xs):
    origin_tip = {(0, 0): cu4.SR, (0, 1): cu4.SR, (1, 0): cu4.OR, (1, 1): cu4.OU}
    ag = cu4.ActiveGrid(dict(origin_tip))

    def h_adv():
        cu4.drive_arm(ag, cu4.S_PORT, cu4.SR + 1, cu4.SR, "11101101110000")
        cu4.drive_arm(ag, cu4.O_PORT, cu4.OR + 1, cu4.OR, "11000111011")

    def v_adv():
        cu4.drive_arm(ag, cu4.O_PORT, cu4.OR + 1, cu4.OR, "1100011001101011100")
        cu4.drive_arm(ag, cu4.S_PORT, cu4.SR + 1, cu4.SR, "1101111011")

    def h_ret(g, d):
        cu4.drive_arm(ag, cu4.O_PORT, cu4.OR + 1, cu4.OR, "11110")
        cu4.drive_arm(ag, cu4.S_PORT, cu4.SR + 1, cu4.SR, "11101110001")
        cu4.drive_arm(ag, cu4.O_PORT, cu4.OR + 1, cu4.OR, "110000110101" + cu4.GROW_CODE[d])
        cu4.drive_arm(ag, cu4.S_PORT, cu4.SR + 1, cu4.SR, "110111" + cu4.GROW_CODE[g])

    def v_ret(g, d):
        cu4.drive_arm(ag, cu4.O_PORT, cu4.OR + 1, cu4.OR, "110011101011011")
        cu4.drive_arm(ag, cu4.S_PORT, cu4.SR + 1, cu4.SR, "11100111011" + cu4.GROW_CODE[g])
        cu4.drive_arm(ag, cu4.O_PORT, cu4.OR + 1, cu4.OR, "1100011" + cu4.GROW_CODE[d])
        cu4.drive_arm(ag, cu4.S_PORT, cu4.SR + 1, cu4.SR, "11011")

    for _ in range(2):
        h_adv()
    for _ in range(2):
        v_adv()
    v_ret(xs[0], xs[1])
    v_ret(xs[2], xs[3])
    for _ in range(2):
        h_ret("U", "U")

    coords = [(-2, 2), (-2, 3), (-1, 2), (-1, 3)]
    built_ok = [cu4.NAME_OF[ag.get(*k)] for k in coords] == list(xs)
    origin_ok = all(ag.get(*k) == v for k, v in origin_tip.items())
    allowed = set(coords) | set(origin_tip.keys())
    debris = any(v != cu4.U and k not in allowed for k, v in ag.cells.items())
    return (not built_ok or not origin_ok), debris


def main():
    states = list(cu4.GROW_CODE.keys())
    total = wrong = debris = 0
    for xs in itertools.product(states, repeat=4):
        total += 1
        wi, di = run_2x2_no_step3(xs)
        wrong += wi
        debris += di
    assert total == 10000 and wrong == 0 and debris == 0, f"{total} {wrong} {debris}"
    print(f"ENUM10K-0 total={total} wrong={wrong} debris={debris}  ok")
    print("GATE ENUM-10K-2X2: PASS (1 of 1)")


if __name__ == "__main__":
    main()
