#!/usr/bin/env python3
"""DUAL-PORT-LANE-MERGE: O_PORT + S_PORT lane merges on one grid driving h_ret(g, d) == drive_arm."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "cu"))
import cu4_repro_small as cu4


def run_dual(g_name, d_name, sever_o=False, sever_s=False):
    origin_tip = {(0, 0): cu4.SR, (0, 1): cu4.SR, (1, 0): cu4.OR, (1, 1): cu4.OU}

    # Reference: drive_arm
    ag_ref = cu4.ActiveGrid(dict(origin_tip))
    cu4.drive_arm(ag_ref, cu4.S_PORT, cu4.SR + 1, cu4.SR, "11101101110000")
    cu4.drive_arm(ag_ref, cu4.O_PORT, cu4.OR + 1, cu4.OR, "11000111011")
    cu4.drive_arm(ag_ref, cu4.O_PORT, cu4.OR + 1, cu4.OR, "11110")
    cu4.drive_arm(ag_ref, cu4.S_PORT, cu4.SR + 1, cu4.SR, "11101110001")
    cu4.drive_arm(ag_ref, cu4.O_PORT, cu4.OR + 1, cu4.OR, "110000110101" + cu4.GROW_CODE[d_name])
    cu4.drive_arm(ag_ref, cu4.S_PORT, cu4.SR + 1, cu4.SR, "110111" + cu4.GROW_CODE[g_name])
    ref = (cu4.NAME_OF[ag_ref.get(0, 2)], cu4.NAME_OF[ag_ref.get(1, 2)])

    # Dual-port lane-merge-fed on one grid
    ag = cu4.ActiveGrid(dict(origin_tip))
    cu4.drive_arm(ag, cu4.S_PORT, cu4.SR + 1, cu4.SR, "11101101110000")
    cu4.drive_arm(ag, cu4.O_PORT, cu4.OR + 1, cu4.OR, "11000111011")
    cu4.drive_arm(ag, cu4.O_PORT, cu4.OR + 1, cu4.OR, "11110")
    cu4.drive_arm(ag, cu4.S_PORT, cu4.SR + 1, cu4.SR, "11101110001")

    seq_o = "110000110101" + cu4.GROW_CODE[d_name]
    ag.set(1, -1, cu4.U if sever_o else cu4.OR)
    for i, b in enumerate(seq_o):
        ag.set(1, -2 - i, cu4.OR + 1 if b == "1" else cu4.OR)
    for _ in range(len(seq_o) + 6):
        ag.step()

    seq_s = "110111" + cu4.GROW_CODE[g_name]
    ag.set(0, -1, cu4.U if sever_s else cu4.SR)
    for i, b in enumerate(seq_s):
        ag.set(0, -2 - i, cu4.SR + 1 if b == "1" else cu4.SR)
    for _ in range(len(seq_s) + 6):
        ag.step()

    got = (cu4.NAME_OF[ag.get(0, 2)], cu4.NAME_OF[ag.get(1, 2)])
    return got, ref


def main():
    for g_name, d_name in (("T000", "T020"), ("C00", "T100")):
        got, ref = run_dual(g_name, d_name)
        assert got == ref == (g_name, d_name), f"DPC-0 ({g_name},{d_name}): {got} != {ref}"
        print(f"DPC-0 h_ret({g_name},{d_name}) dual-port: (0,2)={got[0]}, (1,2)={got[1]} == drive_arm  ok")

    got_so, _ = run_dual("T000", "T020", sever_o=True)
    assert got_so[1] != "T020", f"DPC-1 sever O_PORT still wrote T020: {got_so}"
    print(f"DPC-1 sever O_PORT -> {got_so} ((1,2) != T020)  ok")

    got_ss, _ = run_dual("T000", "T020", sever_s=True)
    assert got_ss[0] != "T000" and got_ss[1] == "T020", f"DPC-2 sever S_PORT: {got_ss}"
    print(f"DPC-2 sever S_PORT -> {got_ss} ((0,2) != T000, (1,2) == T020)  ok")
    print("GATE DUAL-PORT-CHANNEL: PASS (4 of 4)")


if __name__ == "__main__":
    main()
