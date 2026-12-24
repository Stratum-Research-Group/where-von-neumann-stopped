#!/usr/bin/env python3
"""TRAIN-VS-DRIVE-ARM: multi-pulse train ('1011') over CA wire == drive_arm cell-for-cell."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "cu"))
import cu4_repro_small as cu4


def check_train(seq, tag):
    origin_tip = {(0, 0): cu4.SR, (0, 1): cu4.SR, (1, 0): cu4.OR, (1, 1): cu4.OU}

    # Reference: drive_arm with full train
    ag_ref = cu4.ActiveGrid(dict(origin_tip))
    cu4.drive_arm(ag_ref, cu4.O_PORT, cu4.OR + 1, cu4.OR, seq)
    ref_tip = {k: ag_ref.get(*k) for k in origin_tip}

    # Wire: feed the same train into O_PORT (1, -1) via CA wire
    ag_wire = cu4.ActiveGrid(dict(origin_tip))
    ag_wire.set(1, -1, cu4.OR)  # O_PORT wire cell
    for i, b in enumerate(seq):
        ag_wire.set(1, -2 - i, cu4.OR + 1 if b == "1" else cu4.OR)
    for _ in range(len(seq) + 6):
        ag_wire.step()
    wire_tip = {k: ag_wire.get(*k) for k in origin_tip}

    assert wire_tip == ref_tip, f"{tag} mismatch: wire={wire_tip} vs ref={ref_tip}"
    print(f"{tag} train '{seq}' (len={len(seq)}) over CA wire == drive_arm cell-for-cell  ok")
    return origin_tip, ref_tip


def main():
    check_train(cu4.GROW_CODE["T100"], "TVDA-0a")
    origin_tip, ref_tip = check_train("1100011001101011100", "TVDA-0b")  # 19-step v_adv_O

    # TVDA-1: sever O_PORT wire (1, -1) -> origin_tip unchanged
    seq = cu4.GROW_CODE["T100"]
    ag_sev = cu4.ActiveGrid(dict(origin_tip))
    ag_sev.set(1, -1, cu4.U)
    for i, b in enumerate(seq):
        ag_sev.set(1, -2 - i, cu4.OR + 1 if b == "1" else cu4.OR)
    for _ in range(len(seq) + 6):
        ag_sev.step()
    sev_tip = {k: ag_sev.get(*k) for k in origin_tip}
    assert sev_tip == origin_tip, "TVDA-1 severed wire still drove port"
    print("TVDA-1 severed wire -> origin_tip unchanged (!= drive_arm)  ok")
    print("GATE TRAIN-VS-DRIVE-ARM: PASS (3 of 3)")


if __name__ == "__main__":
    main()
