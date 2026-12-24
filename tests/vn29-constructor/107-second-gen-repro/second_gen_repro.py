#!/usr/bin/env python3
"""SECOND-GEN-REPRO: parent -> child -> grandchild, grandchild tape == child tape == parent tape."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "cu"))
import cu0_tape
import cu4_repro_small as cu4


def main():
    xs = ["T030", "T020", "T000", "T010"]
    parent_tape = cu0_tape.encode(0, 0, 2, 2, xs)

    # Gen 1: parent builds child from decoded parent_tape
    p_read = cu4.read_physical_tape(parent_tape)
    x1, y1, a1, b1, xs1 = cu0_tape.decode(p_read)
    ok1, orig1, deb1, built1 = cu4.run_arm_construction(x1, y1, a1, b1, xs1)
    assert ok1 and orig1 and deb1 == 0
    child_tape = cu0_tape.encode(x1, y1, a1, b1, built1)
    assert child_tape == parent_tape

    # Gen 2: child builds grandchild from decoded child_tape
    c_read = cu4.read_physical_tape(child_tape)
    x2, y2, a2, b2, xs2 = cu0_tape.decode(c_read)
    ok2, orig2, deb2, built2 = cu4.run_arm_construction(x2, y2, a2, b2, xs2)
    assert ok2 and orig2 and deb2 == 0
    grandchild_tape = cu0_tape.encode(x2, y2, a2, b2, built2)
    assert grandchild_tape == child_tape == parent_tape
    print("SGR-0 grandchild tape == child tape == parent tape (18 chars)  ok")

    # Negative control: 1-cell mutation in child_tape propagates to grandchild_tape
    mut_xs = list(built1)
    mut_xs[3] = "T120"
    mut_child_tape = cu0_tape.encode(x1, y1, a1, b1, mut_xs)
    mx, my, ma, mb, mxs = cu0_tape.decode(cu4.read_physical_tape(mut_child_tape))
    _, _, _, mut_built = cu4.run_arm_construction(mx, my, ma, mb, mxs)
    mut_grandchild_tape = cu0_tape.encode(mx, my, ma, mb, mut_built)
    assert mut_grandchild_tape != parent_tape
    print("SGR-1 1-cell mutation in child -> grandchild != parent  ok")
    print("GATE SECOND-GEN-REPRO: PASS (2 of 2)")


if __name__ == "__main__":
    main()
