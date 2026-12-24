#!/usr/bin/env python3
"""HRET-LANE-MERGE-4: extended-arm h_ret for 4 chars -> 4 distinct written states at (1,2) == drive_arm."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "cu"))
import cu4_repro_small as cu4

PREFIX = "110000110101"


def run_hret_extended(ch, sever_port=False):
    origin_tip = {(0, 0): cu4.SR, (0, 1): cu4.SR, (1, 0): cu4.OR, (1, 1): cu4.OU}

    # Reference: drive_arm
    ag_ref = cu4.ActiveGrid(dict(origin_tip))
    cu4.drive_arm(ag_ref, cu4.S_PORT, cu4.SR + 1, cu4.SR, "11101101110000")
    cu4.drive_arm(ag_ref, cu4.O_PORT, cu4.OR + 1, cu4.OR, "11000111011")
    cu4.drive_arm(ag_ref, cu4.O_PORT, cu4.OR + 1, cu4.OR, "11110")
    cu4.drive_arm(ag_ref, cu4.S_PORT, cu4.SR + 1, cu4.SR, "11101110001")
    cu4.drive_arm(ag_ref, cu4.O_PORT, cu4.OR + 1, cu4.OR, PREFIX + cu4.GROW_CODE[ch])
    cu4.drive_arm(ag_ref, cu4.S_PORT, cu4.SR + 1, cu4.SR, "110111" + cu4.GROW_CODE["T000"])
    ref_cell = cu4.NAME_OF[ag_ref.get(1, 2)]

    # Lane-merge-fed O_PORT for h_ret's d_name word
    ag = cu4.ActiveGrid(dict(origin_tip))
    cu4.drive_arm(ag, cu4.S_PORT, cu4.SR + 1, cu4.SR, "11101101110000")
    cu4.drive_arm(ag, cu4.O_PORT, cu4.OR + 1, cu4.OR, "11000111011")
    cu4.drive_arm(ag, cu4.O_PORT, cu4.OR + 1, cu4.OR, "11110")
    cu4.drive_arm(ag, cu4.S_PORT, cu4.SR + 1, cu4.SR, "11101110001")

    seq = PREFIX + cu4.GROW_CODE[ch]
    ag.set(1, -1, cu4.U if sever_port else cu4.OR)
    for i, b in enumerate(seq):
        ag.set(1, -2 - i, cu4.OR + 1 if b == "1" else cu4.OR)
    for _ in range(len(seq) + 6):
        ag.step()
    cu4.drive_arm(ag, cu4.S_PORT, cu4.SR + 1, cu4.SR, "110111" + cu4.GROW_CODE["T000"])
    got_cell = cu4.NAME_OF[ag.get(1, 2)]
    return got_cell, ref_cell


def main():
    refs = {}
    for ch in ("T020", "T100", "T000", "C00"):
        got, ref = run_hret_extended(ch)
        assert got == ref, f"HC4-0 {ch} mismatch: {got} != {ref}"
        refs[ch] = ref
        print(f"HC4-0 {ch:4s}: (1,2)={got} == drive_arm ({ref})  ok")
    assert len(set(refs.values())) == 4, f"HC4-0 references not distinct: {refs}"
    print("HC4-0 4/4 pairwise distinct written bodies  ok")

    got_sev, ref_sev = run_hret_extended("T020", sever_port=True)
    assert got_sev != ref_sev, "HC4-1 severed port still wrote target"
    print(f"HC4-1 severed O_PORT -> (1,2)={got_sev} (!= {ref_sev})  ok")
    print("GATE HRET-CHANNEL-4: PASS (6 of 6)")


if __name__ == "__main__":
    main()
