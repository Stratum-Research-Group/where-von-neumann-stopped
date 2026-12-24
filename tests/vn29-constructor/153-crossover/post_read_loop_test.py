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
import arm_clock as clk

SLOT = clk.SLOT
OP1_SEQ = "1100011001101011100"  # v_adv_O (19-bit)
OP2_SEQ = "11101101110000"       # h_adv   (14-bit, different opcode)


def run_two_char_loop(tape, sever_loop=False):
    op1_res = None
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

    # Op 2: P2(h_adv) -> (49, 29)=O_PORT of grown arm at (49, 30..31), placed at r=48..50 above P1
    p2_cells, in2, out2 = decoder.build_pulser(OP2_SEQ)
    dr2, dc2 = 48 - out2[0], 27 - out2[1]
    for (r, c), s in p2_cells.items():
        cells[(r + dr2, c + dc2)] = s
    ir2, ic2 = in2[0] + dr2, in2[1] + dc2
    if not sever_loop:
        cells[(48, 28)] = vn29.T(0, vn29.DIR_DOWN, 0)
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
    t_p1 = None
    t_p2 = None
    p2_lat = 3 + 30  # wire (48,28)->(49,28)->(49,29) + pulser latency (30)
    for t in range(1, 900):
        if t in (1, 2, 97, 98):
            ag.set(0, so_start, vn29.T(0, vn29.DIR_RIGHT, 1))
        if t == 340:
            ag.set(24, 7, vn29.T(0, vn29.DIR_UP, 1))
        if t_p1 is not None and t == t_p1 + SLOT:
            op1_res = (cu4.NAME_OF[ag.get(49, 30)], cu4.NAME_OF[ag.get(49, 31)])
        if t_p1 is not None and t == t_p1 + SLOT - p2_lat and not sever_loop:
            ag.set(ir2, ic2, vn29.T(0, vn29.DIR_RIGHT, 1))
        ag.step()
        if t_p1 is None and ag.get(51, 29) != cu4.OR:
            t_p1 = t
        if not sever_loop and t_p2 is None and ag.get(49, 29) != cu4.OR:
            t_p2 = t
    op2_res = cu4.NAME_OF.get(ag.get(49, 31), f"state_{ag.get(49, 31)}")
    return op1_res, op2_res, t_p1, t_p2


def main():
    c_intact, op2_intact, t_p1, t_p2 = run_two_char_loop(["T120", "T030"], sever_loop=False)
    dt = None if t_p1 is None or t_p2 is None else t_p2 - t_p1
    print(f"POST-READ-LOOP intact: t_p1={t_p1}, t_p2={t_p2} (dt={dt}, SLOT={SLOT}), op1={c_intact}, op2_tip={op2_intact}")
    c_sev, op2_sev, _, t_p2_sev = run_two_char_loop(["T120", "T030"], sever_loop=True)
    print(f"POST-READ-LOOP sever : op1={c_sev}, op2_tip={op2_sev}, t_p2={t_p2_sev}")
    # The run's own verdict first: a crash in the subtraction above tells you nothing about the
    # loop, so a run that produced no timing says so and fails on that.
    assert dt is not None, (
        "the run produced no timing (t_p1=%s, t_p2=%s): op1=%s, op2_tip=%s, so the arm never "
        "reached op1's port or the second opcode never landed" % (t_p1, t_p2, c_intact, op2_intact))
    assert c_intact == ("T030", "T020"), f"op1 failed: {c_intact}"
    assert dt == SLOT, f"op2 did not land at SLOT={SLOT} after op1: dt={dt}"
    assert op2_intact != op2_sev and t_p2_sev is None, (
        f"sever control failed: intact={op2_intact}, sever={op2_sev}, t_p2_sev={t_p2_sev}"
    )
    print("GATE POST-READ-LOOP: PASS (3 of 3)")


if __name__ == "__main__":
    main()
