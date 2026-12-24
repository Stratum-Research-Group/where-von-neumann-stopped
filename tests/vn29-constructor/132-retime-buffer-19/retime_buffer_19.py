#!/usr/bin/env python3
"""RETIME-BUFFER-19: 19-bit CA re-timing buffer -> O_PORT == drive_arm cell-for-cell."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "cu"))
import cu4_repro_small as cu4


def run_buffered(seq, cut_clock=False):
    origin_tip = {(0, 0): cu4.SR, (0, 1): cu4.SR, (1, 0): cu4.OR, (1, 1): cu4.OU}

    # Reference: drive_arm
    ag_ref = cu4.ActiveGrid(dict(origin_tip))
    cu4.drive_arm(ag_ref, cu4.O_PORT, cu4.OR + 1, cu4.OR, seq)
    ref_tip = {k: ag_ref.get(*k) for k in origin_tip}

    # 19-bit CA re-timing buffer on row 1, cols -2..-20 feeding O_PORT (1, -1) at 1 bit/step
    ag_buf = cu4.ActiveGrid(dict(origin_tip))
    ag_buf.set(1, -1, cu4.OR)  # O_PORT
    for i, b in enumerate(seq):
        ag_buf.set(1, -2 - i, cu4.OR + 1 if b == "1" else cu4.OR)
    if cut_clock:
        ag_buf.set(1, -2, cu4.U)  # sever buffer clock/output

    for _ in range(len(seq) + 6):
        ag_buf.step()
    buf_tip = {k: ag_buf.get(*k) for k in origin_tip}
    return buf_tip, ref_tip, origin_tip


def main():
    b0, r0, _ = run_buffered(cu4.GROW_CODE["T100"])
    assert b0 == r0, f"RB19-0 mismatch: {b0} != {r0}"
    print("RB19-0 4-bit T100 ('1011') buffer == drive_arm cell-for-cell  ok")

    b1, r1, _ = run_buffered("1100011001101011100")
    assert b1 == r1, f"RB19-1 mismatch: {b1} != {r1}"
    print("RB19-1 19-bit v_adv_O ('1100011001101011100') buffer == drive_arm cell-for-cell  ok")

    b2, _, o2 = run_buffered("1100011001101011100", cut_clock=True)
    assert b2 == o2, f"RB19-2 cut clock still drove tip: {b2}"
    print("RB19-2 cut clock -> origin_tip unchanged (0 pulses arrived)  ok")
    print("GATE RETIME-BUFFER-19: PASS (3 of 3)")


if __name__ == "__main__":
    main()
