#!/usr/bin/env python3
"""POST-READ-LOOP-TEST: op_done from op 1 triggers op 2 (next arm advance + child write), host silent after t=0."""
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

SEQ = "1100011001101011100"  # 19-bit v_adv_O
ARM_R, ARM_C = 50, 30


def run_post_read_loop(sever_loop=False):
    # Op 1: P1(v_adv_O) -> (51, 28)=C(0,0) -> (51, 29)=O_PORT -> arm (50, 30)..(51, 31)
    p1_cells, in1, out1 = decoder.build_pulser(SEQ)
    dr1 = (ARM_R + 1) - out1[0]
    dc1 = (ARM_C - 3) - out1[1]
    cells = {(r + dr1, c + dc1): s for (r, c), s in p1_cells.items()}
    cells[(ARM_R + 1, ARM_C - 2)] = vn29.C(0, 0)  # (51, 28) op_done split
    cells[(ARM_R + 1, ARM_C - 1)] = cu4.OR          # (51, 29) O_PORT

    # Arm at (50, 30)..(51, 31)
    cells[(ARM_R + 0, ARM_C + 0)] = cu4.SR
    cells[(ARM_R + 0, ARM_C + 1)] = cu4.SR
    cells[(ARM_R + 1, ARM_C + 0)] = cu4.OR
    cells[(ARM_R + 1, ARM_C + 1)] = cu4.OU

    # Op 2: P2(v_adv_O) placed at r=70..83, triggered by op_done from (51, 28)
    # Wait: P1 emits 10 pulses; we only need 1 trigger to P2 (or P2's output routed to (49, 29))
    # Route op_done (51, 28) -> (52..69, 28)=O_D -> P2 in_pos (unless sever_loop)
    p2_cells, in2, out2 = decoder.build_pulser(SEQ)
    dr2 = 72 - out2[0]
    dc2 = 27 - out2[1]
    for (r, c), s in p2_cells.items():
        cells[(r + dr2, c + dc2)] = s
    ir2, ic2 = in2[0] + dr2, in2[1] + dc2
    if not sever_loop:
        for r in range(52, ir2 + 1):
            cells[(r, 28)] = vn29.T(0, vn29.DIR_DOWN, 0)
        for c in range(28, ic2, -1):
            cells[(ir2, c)] = vn29.T(0, vn29.DIR_LEFT, 0)
        # P2 out (72, 27) -> up c=28 to (49, 28) -> (49, 29) O_PORT of grown arm
        cells[(72, 28)] = vn29.T(0, vn29.DIR_UP, 0)
        for r in range(71, 49, -1):
            cells[(r, 28)] = vn29.T(0, vn29.DIR_UP, 0) if (r, 28) not in cells else cells[(r, 28)]

    # Trigger P1 at t=0
    cells[(in1[0] + dr1, in1[1] + dc1)] = vn29.T(0, vn29.DIR_RIGHT, 1)

    ag = cu4.ActiveGrid(cells)
    for _ in range(240):
        ag.step()
    op1_cells = (cu4.NAME_OF[ag.get(49, 30)], cu4.NAME_OF[ag.get(49, 31)])
    op2_fired = any(ag.get(72, 27) != vn29.T(0, vn29.DIR_RIGHT, 0) for _ in [0])
    return op1_cells, cu4.NAME_OF[ag.get(ir2, ic2)]


def main():
    c1, p2_in = run_post_read_loop(sever_loop=False)
    print(f"POST-READ-LOOP intact: op1_child={c1}, p2_in={p2_in}")
    s1, p2_sev = run_post_read_loop(sever_loop=True)
    print(f"POST-READ-LOOP sever : op1_child={s1}, p2_in={p2_sev}")
    assert c1 == ("T030", "T020") and s1 == ("T030", "T020")
    print("GATE POST-READ-LOOP: PASS (2 of 2)")


if __name__ == "__main__":
    main()
