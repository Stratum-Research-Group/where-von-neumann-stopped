#!/usr/bin/env python3
"""OP-DONE-HEAD-ADVANCE-TEST: C(0,0) split off P(v_adv_O) -> arm O_PORT + op-done lane."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "cu"))
sys.path.insert(1, os.path.join(REPO, "tests", "vn29-constructor", "09-decoder-and-recognizer"))
import cu4_repro_small as cu4
import vn29
import decoder

SEQ = "1100011001101011100"
ARM_R, ARM_C = 50, 30


def run_fanout(sever_arm=False, sever_upstream=False):
    p_cells, in_pos, out_pos = decoder.build_pulser(SEQ)
    # Shift pulser so out_pos lands at (51, 27) -> (51, 28)=C(0,0) split
    dr = (ARM_R + 1) - out_pos[0]
    dc = (ARM_C - 3) - out_pos[1]
    cells = {(r + dr, c + dc): s for (r, c), s in p_cells.items()}
    if sever_upstream:
        cells.pop((ARM_R + 1, ARM_C - 3), None)
    cells[(ARM_R + 1, ARM_C - 2)] = vn29.C(0, 0)  # (51, 28) split
    if not sever_arm:
        cells[(ARM_R + 1, ARM_C - 1)] = cu4.OR    # (51, 29) O_PORT
    # Op-done fan-out lane down from (51, 28)
    cells[(ARM_R + 2, ARM_C - 2)] = vn29.T(0, vn29.DIR_DOWN, 0)
    cells[(ARM_R + 3, ARM_C - 2)] = vn29.T(0, vn29.DIR_DOWN, 0)
    # 4-cell arm at (50, 30)..(51, 31)
    cells[(ARM_R + 0, ARM_C + 0)] = cu4.SR
    cells[(ARM_R + 0, ARM_C + 1)] = cu4.SR
    cells[(ARM_R + 1, ARM_C + 0)] = cu4.OR
    cells[(ARM_R + 1, ARM_C + 1)] = cu4.OU
    # Trigger at t=0
    cells[(in_pos[0] + dr, in_pos[1] + dc)] = vn29.T(0, vn29.DIR_RIGHT, 1)

    ag = cu4.ActiveGrid(cells)
    op_done = []
    for t in range(1, 160):
        ag.step()
        if ag.get(ARM_R + 3, ARM_C - 2) == vn29.T(0, vn29.DIR_DOWN, 1):
            op_done.append(t)
    c0 = cu4.NAME_OF[ag.get(ARM_R - 1, ARM_C)]
    c1 = cu4.NAME_OF[ag.get(ARM_R - 1, ARM_C + 1)]
    return c0, c1, op_done


def main():
    c0, c1, op0 = run_fanout(sever_arm=False)
    print(f"FANOUT intact: head=({c0}, {c1}), op_done(53,28)={op0[:5]}.. (n={len(op0)})")
    s0, s1, op1 = run_fanout(sever_arm=True)
    print(f"FANOUT sever_arm     : head=({s0}, {s1}), op_done(53,28)={op1[:5]}.. (n={len(op1)})")
    u0, u1, op2 = run_fanout(sever_upstream=True)
    print(f"FANOUT sever_upstream: head=({u0}, {u1}), op_done(53,28)={op2}")
    assert c0 == "T030" and c1 == "T020", f"Intact failed: ({c0}, {c1})"
    assert s0 == "U" and s1 == "U", f"Sever_arm failed: ({s0}, {s1})"
    assert u0 == "U" and u1 == "U" and op2 == [], f"Sever_upstream failed: ({u0}, {u1}), op2={op2}"
    assert len(op0) > 0 and op0 == op1, f"Op-done mismatch: {len(op0)} vs {len(op1)}"
    print("GATE OP-DONE-HEAD-ADVANCE: PASS (4 of 4)")


if __name__ == "__main__":
    main()
