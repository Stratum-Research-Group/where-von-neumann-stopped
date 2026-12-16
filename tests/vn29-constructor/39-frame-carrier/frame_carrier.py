#!/usr/bin/env python3
"""FRAME-CARRIER: Arm-placed 86-cell scanner frame + rule-stepped read at slot."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    "/home/akarta/Projects/0.WiP/Where Von Neumann Stopped, A Visit Flips the Cell",
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "cu"))
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "15-tape-write-erase"))
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "24-interface-pair"))
import vn29
import cu4_repro_small as cu4
import verify_write_erase as vwe
import interface_pair as ip


def place_frame_cells(ag, slot_idx):
    """Place the non-data scanner frame cells at `slot_idx` on `ag`."""
    blank = vwe.build_blank_scanner_slot()
    base = slot_idx * ip.PITCH
    placed = 0
    for (r, c), st in blank.items():
        if r == -8 and c in (12, 10, 8, 6, 4):
            continue
        ag.set(r, base + c, st)
        placed += 1
    return placed


def read_at_slot_by_rule(ag, slot_idx, blind_rail=False):
    """Pulse (0, base-4) on `ag` and read fire times at (-9, base-5)."""
    base = slot_idx * ip.PITCH
    ag.set(0, base - 4, vwe.T(0, vwe.R, 1))
    fires = []
    for t in range(70):
        if not blind_rail and ag.get(-9, base - 5) == vwe.T(0, vwe.L, 1):
            fires.append(t)
        ag.step()
        if t == 0:
            ag.set(0, base - 4, vwe.OR)
    if len(fires) < 2:
        return "EMPTY", (0, 0, 0, 0, 0)
    t0 = fires[0]
    bits = tuple(1 if (t0 + j) in fires else 0 for j in range(5))
    return f"F{''.join(map(str, bits))}", bits


def main():
    ag = vwe.ActiveGrid({})
    for s_idx, bits in [(1, (1, 1, 0, 0, 0)), (2, (1, 1, 1, 1, 0))]:
        sag = vwe.ActiveGrid(vwe.build_blank_scanner_slot())
        vwe.arm_write_in_place(sag, bits)
        for j in range(5):
            ag.set(-8, s_idx * ip.PITCH + 12 - 2 * j, sag.get(-8, 12 - 2 * j))

    # FC-0: Place frame at slot 1 and read by rule
    placed1 = place_frame_cells(ag, 1)
    ch1, b1 = read_at_slot_by_rule(ag, 1)
    assert ch1 == "F11000" and b1 == (1, 1, 0, 0, 0), f"FC-0 failed: {(ch1, b1)}"
    print(f"FC-0 placed frame (slot 1): {placed1} cells -> {ch1}  ok")

    # FC-1: Place frame at slot 2 and read by rule
    placed2 = place_frame_cells(ag, 2)
    ch2, b2 = read_at_slot_by_rule(ag, 2)
    assert ch2 == "F11110" and b2 == (1, 1, 1, 1, 0), f"FC-1 failed: {(ch2, b2)}"
    print(f"FC-1 placed frame (slot 2): {placed2} cells -> {ch2}  ok")

    # FC-2: Control with data present at slot 1 but NO frame placed -> EMPTY
    ag_nf = vwe.ActiveGrid({})
    for j in range(5):
        ag_nf.set(-8, 1 * ip.PITCH + 12 - 2 * j, ag.get(-8, 1 * ip.PITCH + 12 - 2 * j))
    ch_nf, _ = read_at_slot_by_rule(ag_nf, 1)
    assert ch_nf == "EMPTY", f"FC-2 failed: {ch_nf}"
    print("FC-2 no-frame control:      EMPTY (data present, frame absent)  ok")

    # FC-3: Blinded fire rail at slot 1 -> EMPTY (load-bearing read check)
    ag_bl = vwe.ActiveGrid({})
    for j in range(5):
        ag_bl.set(-8, 1 * ip.PITCH + 12 - 2 * j, ag.get(-8, 1 * ip.PITCH + 12 - 2 * j))
    place_frame_cells(ag_bl, 1)
    ch_bl, _ = read_at_slot_by_rule(ag_bl, 1, blind_rail=True)
    assert ch_bl == "EMPTY", f"FC-3 failed: {ch_bl}"
    print("FC-3 blinded fire rail:     EMPTY (load-bearing)  ok")
    print("GATE FRAME-CARRIER: PASS (4 of 4)")


if __name__ == "__main__":
    main()
