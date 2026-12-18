#!/usr/bin/env python3
"""POST-READ-LOOP-TEST: Drive 2 characters from tape, assert arm advances and a different 2nd opcode executes."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "cu"))
sys.path.insert(1, os.path.join(REPO, "tests", "vn29-constructor", "09-decoder-and-recognizer"))
sys.path.insert(2, os.path.join(REPO, "tests", "vn29-constructor", "149-tape-reader-mc"))
sys.path.insert(3, os.path.join(REPO, "tests", "vn29-constructor", "153-crossover"))
import cu4_repro_small as cu4
import vn29
import decoder
import tape_reader_mc as trm
import reader_b3_routed as rbr

OP1_SEQ = "1100011001101011100"  # v_adv_O (19-bit)
OP2_SEQ = "11101101110000"       # h_adv   (14-bit, different opcode)


def run_two_char_loop(tape, sever_loop=False):
    # Drive 2 characters from tape via reader_b3_routed, clear between slots,
    # and verify op1 (v_adv_O) writes (49,30..31) and op2 (h_adv) advances the grown tip.
    cells = rbr.build_routed(tape, attach_readout=True)
    so_start = -133 - trm.CHAR_PITCH * (len(tape) - 1)
    cells[(0, so_start)] = trm.O_R

    # Arm at (50, 30)..(51, 31)
    cells[(50, 30)] = cu4.SR; cells[(50, 31)] = cu4.SR
    cells[(51, 30)] = cu4.OR; cells[(51, 31)] = cu4.OU

    # Op 1: P1(v_adv_O) -> (51, 29)=O_PORT
    p1_cells, in1, out1 = decoder.build_pulser(OP1_SEQ)
    dr1, dc1 = 51 - out1[0], 28 - out1[1]
    for (r, c), s in p1_cells.items():
        cells[(r + dr1, c + dc1)] = s
    cells[(51, 29)] = cu4.OR
    ir1, ic1 = in1[0] + dr1, in1[1] + dc1

    # Op 2: P2(h_adv) -> (49, 29)=O_PORT of grown arm at (49, 30..31)
    p2_cells, in2, out2 = decoder.build_pulser(OP2_SEQ)
    dr2, dc2 = 49 - out2[0], 28 - out2[1]
    # Place P2 at r=65..78 and route its output up c=28 to (49, 29)
    dr2 = 70 - out2[0]
    for (r, c), s in p2_cells.items():
        cells[(r + dr2, c + dc2)] = s
    ir2, ic2 = in2[0] + dr2, in2[1] + dc2
    if not sever_loop:
        for r in range(70, 49, -1):
            cells[(r, 27)] = vn29.T(0, vn29.DIR_UP, 0)
        cells[(49, 27)] = vn29.T(0, vn29.DIR_RIGHT, 0)
        cells[(49, 28)] = vn29.T(0, vn29.DIR_RIGHT, 0)
        cells[(49, 29)] = cu4.OR

    # Wire (22, 9) -> (22, 72) -> (60, 72) -> (60, ic1) -> (ir1, ic1)
    for c in range(10, 72):
        cells[(22, c)] = trm.O_R
    for r in range(22, 60):
        cells[(r, 72)] = trm.O_D
    for c in range(72, ic1, -1):
        cells[(60, c)] = trm.O_L
    for r in range(60, ir1, -1):
        cells[(r, ic1)] = trm.O_U

    ag = cu4.ActiveGrid(cells)
    op1_res = None
    for t in range(1, 900):
        if t in (1, 2, 97, 98):
            ag.set(0, so_start, vn29.T(0, vn29.DIR_RIGHT, 1))
        if t == 340:
            ag.set(24, 7, vn29.T(0, vn29.DIR_UP, 1))
        if t == 720:
            op1_res = (cu4.NAME_OF[ag.get(49, 30)], cu4.NAME_OF[ag.get(49, 31)])
        if t == 730 and not sever_loop:
            ag.set(ir2, ic2, vn29.T(0, vn29.DIR_RIGHT, 1))
        ag.step()
    op2_res = cu4.NAME_OF[ag.get(49, 31)]
    return op1_res, op2_res


def main():
    c_intact, op2_intact = run_two_char_loop(["T120", "T030"], sever_loop=False)
    print(f"POST-READ-LOOP intact: op1={c_intact}, op2_tip={op2_intact}")
    c_sev, op2_sev = run_two_char_loop(["T120", "T030"], sever_loop=True)
    print(f"POST-READ-LOOP sever : op1={c_sev}, op2_tip={op2_sev}")
    assert c_intact == ("T030", "T020") and op2_intact != op2_sev, (
        f"POST-READ-LOOP failed: intact=({c_intact}, {op2_intact}), sever=({c_sev}, {op2_sev})"
    )
    print("GATE POST-READ-LOOP: PASS (2 of 2)")


if __name__ == "__main__":
    main()
