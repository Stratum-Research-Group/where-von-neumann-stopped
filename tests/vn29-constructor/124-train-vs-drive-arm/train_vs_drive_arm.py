#!/usr/bin/env python3
"""TRAIN-VS-DRIVE-ARM: multi-pulse train ('1011') over CA wire == drive_arm cell-for-cell."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    "/home/akarta/Projects/0.WiP/Where Von Neumann Stopped, A Visit Flips the Cell",
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "cu"))
import cu4_repro_small as cu4


def main():
    origin_tip = {(0, 0): cu4.SR, (0, 1): cu4.SR, (1, 0): cu4.OR, (1, 1): cu4.OU}
    seq = cu4.GROW_CODE["T100"]  # "1011"

    # Reference: drive_arm with full train
    ag_ref = cu4.ActiveGrid(dict(origin_tip))
    cu4.drive_arm(ag_ref, cu4.O_PORT, cu4.OR + 1, cu4.OR, seq)
    ref_tip = {k: ag_ref.get(*k) for k in origin_tip}

    # Wire: feed the same train into O_PORT (1, -1) via a 1-cell CA wire (1, -2)
    # Plant the 4-step train at (1, -5..-2) as T001/T000 so it propagates purely by CA steps
    ag_wire = cu4.ActiveGrid(dict(origin_tip))
    ag_wire.set(1, -1, cu4.OR)  # O_PORT wire cell
    for i, b in enumerate(seq):
        ag_wire.set(1, -2 - i, cu4.OR + 1 if b == "1" else cu4.OR)
    for _ in range(len(seq) + 6):
        ag_wire.step()
    wire_tip = {k: ag_wire.get(*k) for k in origin_tip}

    assert wire_tip == ref_tip, f"TVDA-0 mismatch: wire={wire_tip} vs ref={ref_tip}"
    print(f"TVDA-0 train '{seq}' over CA wire == drive_arm cell-for-cell on origin_tip  ok")

    # TVDA-1: sever O_PORT wire (1, -1) -> origin_tip unchanged
    ag_sev = cu4.ActiveGrid(dict(origin_tip))
    ag_sev.set(1, -1, cu4.U)
    for i, b in enumerate(seq):
        ag_sev.set(1, -2 - i, cu4.OR + 1 if b == "1" else cu4.OR)
    for _ in range(len(seq) + 6):
        ag_sev.step()
    sev_tip = {k: ag_sev.get(*k) for k in origin_tip}
    assert sev_tip == origin_tip and sev_tip != ref_tip, "TVDA-1 severed wire still drove port"
    print("TVDA-1 severed wire -> origin_tip unchanged (!= drive_arm)  ok")
    print("GATE TRAIN-VS-DRIVE-ARM: PASS (2 of 2)")


if __name__ == "__main__":
    main()
