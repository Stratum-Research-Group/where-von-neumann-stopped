#!/usr/bin/env python3
"""STEP3-INJECTION: falsifiable starting-stimulus injection gate with negative control.

Prediction (written before running):
  Body B = ["U", "U", "T000", "T000"] at (-2,2), (-2,3), (-1,2), (-1,3),
  built cleanly by Step 1+2+4 (0 debris, origin tip intact).
  - INJ-0 (positive): injecting a single excitation pulse at (-1, 2) propagates
    east through (-1, 3) and writes/excites (-1, 4) != U within 10 steps.
  - INJ-1 (negative control): injecting the same pulse at neighbouring cell
    (-2, 2) leaves (-1, 4) == U over the same 10 steps.
"""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "cu"))
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
import cu4_repro_small as cu4
import vn29


def build_body_no_step3(xs):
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
    assert [cu4.NAME_OF[ag.get(*k)] for k in coords] == list(xs), "body mismatch"
    assert all(ag.get(*k) == v for k, v in origin_tip.items()), "origin_tip damaged"
    allowed = set(coords) | set(origin_tip.keys())
    assert not any(v != cu4.U and k not in allowed for k, v in ag.cells.items()), "build debris"
    return ag


def main():
    xs = ["U", "U", "T000", "T000"]

    # INJ-0: inject at (-1, 2) -> (-1, 4) transitions U -> T000 within 10 steps
    ag_pos = build_body_no_step3(xs)
    assert ag_pos.get(-1, 4) == cu4.U, "INJ-0: (-1, 4) must be U before injection"
    t001 = next(k for k, v in vn29.NAMES.items() if v == "T001")
    ag_pos.set(-1, 2, t001)
    wrote_step = None
    for t in range(1, 11):
        ag_pos.step()
        if ag_pos.get(-1, 4) != cu4.U and wrote_step is None:
            wrote_step = t
    assert wrote_step is not None, "INJ-0: (-1, 4) stayed U after injection at (-1, 2)"
    print(f"INJ-0 inject (-1,2) -> (-1,4): U->{cu4.NAME_OF[ag_pos.get(-1, 4)]} at step {wrote_step}  ok")

    # INJ-1: negative control — inject at neighbouring (-2, 2) -> (-1, 4) stays U
    ag_neg = build_body_no_step3(xs)
    ag_neg.set(-2, 2, t001)
    for _ in range(10):
        ag_neg.step()
    assert ag_neg.get(-1, 4) == cu4.U, f"INJ-1: (-1, 4) became {cu4.NAME_OF[ag_neg.get(-1, 4)]}"
    print("INJ-1 negative control (-2,2) -> (-1,4)=U  ok")

    # INJ-2: body-dependence control — blank (all-U) body, same injection at (-1, 2) -> (-1, 4) stays U
    ag_blank = build_body_no_step3(["U", "U", "U", "U"])
    assert ag_blank.get(-1, 4) == cu4.U
    ag_blank.set(-1, 2, t001)
    for _ in range(10):
        ag_blank.step()
    assert ag_blank.get(-1, 4) == cu4.U, f"INJ-2: blank body wrote (-1, 4)={cu4.NAME_OF[ag_blank.get(-1, 4)]}"
    print("INJ-2 body-dependence control (all-U body) -> (-1,4)=U  ok")
    print("GATE STEP3-INJECTION: PASS (3 of 3)")


if __name__ == "__main__":
    main()
