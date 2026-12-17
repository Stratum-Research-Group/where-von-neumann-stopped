#!/usr/bin/env python3
"""HRET-CHANNEL-4: O_PORT h_ret prefix ('110000110101') + GROW_CODE[ch] for 4 chars == drive_arm."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    "/home/akarta/Projects/0.WiP/Where Von Neumann Stopped, A Visit Flips the Cell",
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "cu"))
import cu4_repro_small as cu4

PREFIX = "110000110101"


def run_hret_char(ch, sever_port=False):
    seq = PREFIX + cu4.GROW_CODE[ch]
    origin_tip = {(0, 0): cu4.SR, (0, 1): cu4.SR, (1, 0): cu4.OR, (1, 1): cu4.OU}

    ag_ref = cu4.ActiveGrid(dict(origin_tip))
    cu4.drive_arm(ag_ref, cu4.O_PORT, cu4.OR + 1, cu4.OR, seq)
    ref_tip = {k: ag_ref.get(*k) for k in origin_tip}

    ag = cu4.ActiveGrid(dict(origin_tip))
    ag.set(1, -1, cu4.U if sever_port else cu4.OR)
    for i, b in enumerate(seq):
        ag.set(1, -2 - i, cu4.OR + 1 if b == "1" else cu4.OR)
    for _ in range(len(seq) + 6):
        ag.step()
    got_tip = {k: ag.get(*k) for k in origin_tip}
    return got_tip, ref_tip, origin_tip


def main():
    for ch in ("T020", "T100", "T000", "C00"):
        got, ref, _ = run_hret_char(ch)
        assert got == ref, f"HC4-0 {ch} mismatch: {got} != {ref}"
        print(f"HC4-0 {ch:4s} (len={len(PREFIX + cu4.GROW_CODE[ch])}): {got} == drive_arm  ok")

    got_sev, ref_sev, orig = run_hret_char("T020", sever_port=True)
    assert got_sev == orig and got_sev != ref_sev, "HC4-1 severed port still drove"
    print("HC4-1 severed O_PORT -> origin_tip unchanged (!= drive_arm)  ok")
    print("GATE HRET-CHANNEL-4: PASS (5 of 5)")


if __name__ == "__main__":
    main()
