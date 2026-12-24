#!/usr/bin/env python3
"""ERASE-ORGAN-5BIT: cell-driven 5-bit erase organ (no Python cell-state guard)."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
import vn29

S = {v: k for k, v in vn29.NAMES.items()}
U = S["U"]

# 5 data columns of a tape character on row -8 (spaced by 3 so 3-cell organs are disjoint)
DATA_COLS = [2, 5, 8, 11, 14]


def erase_5bit_by_organ(initial_states):
    """Place 5 independent erase organs (CTRL, CONF, PORT) and stroke CTRL once; no Python cell guard."""
    g = vn29.Grid()
    for i, col in enumerate(DATA_COLS):
        g.set(-8, col, S[initial_states[i]])
        # Erase organ: PORT at (-8, col+1) -> T120 (points west at (-8, col))
        # CONF at (-7, col+1) -> C00, CTRL at (-7, col+2) -> T020 (points west at CONF)
        g.set(-8, col + 1, S["T120"])
        g.set(-7, col + 1, S["C00"])
        g.set(-7, col + 2, S["T020"])

    # Stroke all 5 CTRL cells for 1 step (no ag.get guard)
    for col in DATA_COLS:
        g.set(-7, col + 2, S["T021"])
    g.step()
    for _ in range(49):
        g.step()
    return [vn29.NAMES[g.get(-8, col)] for col in DATA_COLS]


def main():
    # EO5-0: populated 5-bit character -> all U
    res_pop = erase_5bit_by_organ(["T010", "T010", "T000", "T010", "T000"])
    assert res_pop == ["U"] * 5, f"EO5-0 failed: {res_pop}"
    print(f"EO5-0 populated -> {res_pop}  ok")

    # EO5-1: debris slot (T000 in 0-bit positions) -> all U
    res_deb = erase_5bit_by_organ(["T000", "T010", "T000", "T000", "T010"])
    assert res_deb == ["U"] * 5, f"EO5-1 failed: {res_deb}"
    print(f"EO5-1 debris    -> {res_deb}  ok")

    # EO5-2: no stroke -> data cells survive untouched
    g = vn29.Grid()
    init = ["T010", "T000", "T010", "T000", "T010"]
    for i, col in enumerate(DATA_COLS):
        g.set(-8, col, S[init[i]])
        g.set(-8, col + 1, S["T120"])
        g.set(-7, col + 1, S["C00"])
        g.set(-7, col + 2, S["T020"])
    for _ in range(50):
        g.step()
    res_idle = [vn29.NAMES[g.get(-8, col)] for col in DATA_COLS]
    assert res_idle == init, f"EO5-2 failed: {res_idle}"
    print(f"EO5-2 no stroke -> {res_idle} (untouched)  ok")
    print("GATE ERASE-ORGAN-5BIT: PASS (3 of 3)")


if __name__ == "__main__":
    main()
