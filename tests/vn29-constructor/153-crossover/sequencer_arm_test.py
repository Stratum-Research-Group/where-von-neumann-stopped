#!/usr/bin/env python3
"""SEQUENCER-ARM-TEST: On-grid Pulser P(seq) drives 4-cell arm with zero host intervention after t=0."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    "/home/akarta/Projects/0.WiP/Where Von Neumann Stopped, A Visit Flips the Cell",
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "cu"))
sys.path.insert(1, os.path.join(REPO, "tests", "vn29-constructor", "09-decoder-and-recognizer"))
import cu4_repro_small as cu4
import vn29
import decoder

SEQ = "1100011001101011100"  # 19-bit v_adv_O sequence (arm_growth_at_pos.py)
ARM_R, ARM_C = 50, 10


def run_sequencer_arm(sever=False):
    p_cells, in_pos, out_pos = decoder.build_pulser(SEQ)
    # Shift pulser so out_pos lands at (51, 8) -> (51, 9) O_PORT
    dr = (ARM_R + 1) - out_pos[0]
    dc = (ARM_C - 2) - out_pos[1]
    cells = {}
    for (r, c), s in p_cells.items():
        cells[(r + dr, c + dc)] = s
    # Connect out_pos (51, 8) -> O_PORT (51, 9)
    if sever:
        cells.pop((ARM_R + 1, ARM_C - 2), None)
    else:
        cells[(ARM_R + 1, ARM_C - 1)] = cu4.OR
    # Place 4-cell arm at (50, 10)..(51, 11)
    cells[(ARM_R + 0, ARM_C + 0)] = cu4.SR
    cells[(ARM_R + 0, ARM_C + 1)] = cu4.SR
    cells[(ARM_R + 1, ARM_C + 0)] = cu4.OR
    cells[(ARM_R + 1, ARM_C + 1)] = cu4.OU
    # Seed single trigger pulse at t=0 on in_pos
    ir, ic = in_pos[0] + dr, in_pos[1] + dc
    cells[(ir, ic)] = vn29.T(0, vn29.DIR_RIGHT, 1)

    ag = cu4.ActiveGrid(cells)
    for _ in range(150):
        ag.step()
    return cu4.NAME_OF[ag.get(ARM_R - 1, ARM_C)], cu4.NAME_OF[ag.get(ARM_R - 1, ARM_C + 1)]


def main():
    c0, c1 = run_sequencer_arm(sever=False)
    print(f"SEQ-ARM intact: (49,10)={c0}, (49,11)={c1}")
    s0, s1 = run_sequencer_arm(sever=True)
    print(f"SEQ-ARM sever : (49,10)={s0}, (49,11)={s1}")
    assert c0 == "T030" and c1 == "T020", f"Intact sequencer failed: ({c0}, {c1})"
    assert s0 == "U" and s1 == "U", f"Severed sequencer still wrote child: ({s0}, {s1})"
    print("GATE SEQUENCER-ARM: PASS (2 of 2)")


if __name__ == "__main__":
    main()
