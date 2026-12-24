#!/usr/bin/env python3
"""FRAME-CARRIER: 87-cell scanner frame, placed by host or grown by rule, + rule-stepped read at slot.

FC-0..FC-3 take the frame from build_blank_scanner_slot and place every one of its 87
cells with a host ag.set. FC-4..FC-6 grow the same 87 cells from a 4-cell origin tip with
the arm construction in cu4_repro_small, no host set after the seed, and then read a symbol
off the grown frame."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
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


DR, DC = 3, -8           # scanner frame (r, c) = constructor grid (r + DR, c + DC)
GX1, GY1 = 0, 0          # constructor origin offsets
GALPHA, GBETA = 25, 14   # frame spans 25 columns and 11 rows; beta even and padded so
                         # the arm's trailing cell lands on a spare row, not a frame row


def growth_order():
    """(row, col) of each constructor-array entry, in the order run_arm_construction consumes it."""
    order = []
    for p in range(GBETA // 2):
        r_top = -(GY1 + GBETA) + 2 * p
        r_bot = r_top + 1
        for col in range(GX1 + 2 + GALPHA - 1, GX1 + 3, -1):
            order.append((r_top, col))
            order.append((r_bot, col))
        order.append((r_top, GX1 + 2))
        order.append((r_top, GX1 + 3))
        order.append((r_bot, GX1 + 2))
        order.append((r_bot, GX1 + 3))
    return order


def growth_code(frame):
    """State-name array the arm construction consumes to build `frame`."""
    return [cu4.NAME_OF[frame.get((br + DR, bc + DC), vn29.U)] for (br, bc) in growth_order()]


def grow_frame(frame):
    """Grow `frame` from the 4-cell origin tip by rule, no host set after the seed."""
    built_ok, origin_ok, debris, _, ag = cu4.run_arm_construction(
        GX1, GY1, GALPHA, GBETA, growth_code(frame), return_grid=True)
    return ag, built_ok, origin_ok, debris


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
    # FC-4: Grow the frame from a 4-cell origin tip by rule, then compare cell for cell
    frame = vwe.build_blank_scanner_slot()
    fr = [r for (r, _) in frame]
    fc = [c for (_, c) in frame]
    box = {(r, c) for r in range(min(fr), max(fr) + 1) for c in range(min(fc), max(fc) + 1)}
    ag_grow, built_ok, origin_ok, debris = grow_frame(frame)
    grown_all = {}
    for (br, bc) in growth_order():
        st = ag_grow.get(br, bc)
        if st != vn29.U:
            grown_all[(br + DR, bc + DC)] = st
    grown = {k: v for k, v in grown_all.items() if k in box}
    outside = {k: v for k, v in grown_all.items() if k not in box}
    assert built_ok and origin_ok and debris == 0, (built_ok, origin_ok, debris)
    assert grown == frame, (
        f"FC-4 failed: {len(grown)} grown vs {len(frame)} expected, "
        f"missing={sorted(set(frame) - set(grown))}, extra={sorted(set(grown) - set(frame))}, "
        f"wrong={[(k, grown[k], frame[k]) for k in sorted(set(grown) & set(frame)) if grown[k] != frame[k]]}")
    print(f"FC-4 grown by rule:         {len(grown)} of {len(frame)} cells match, debris 0, "
          f"{len(outside)} arm cell outside the frame box  ok")

    # FC-5: Read a symbol off the grown frame -> same result as the handed-in frame
    ag_read = vwe.ActiveGrid(dict(grown))
    vwe.arm_write_in_place(ag_read, (1, 1, 0, 0, 0))
    ch_g, b_g = read_at_slot_by_rule(ag_read, 0)
    assert ch_g == "F11000" and b_g == (1, 1, 0, 0, 0), f"FC-5 failed: {(ch_g, b_g)}"
    print(f"FC-5 read off grown frame:  {ch_g}  ok")

    # FC-6: Control - same construction with the frame code withheld -> nothing grown, read EMPTY
    ag_empty, built_ok_e, origin_ok_e, debris_e = grow_frame({})
    empty_grown = {}
    for (br, bc) in growth_order():
        st = ag_empty.get(br, bc)
        if st != vn29.U:
            empty_grown[(br + DR, bc + DC)] = st
    empty_in_box = {k: v for k, v in empty_grown.items() if k in box}
    assert built_ok_e and origin_ok_e and debris_e == 0, (built_ok_e, origin_ok_e, debris_e)
    assert empty_in_box == {}, (
        f"FC-6 failed: {len(empty_in_box)} frame cells grown with the code withheld")
    ag_ctrl = vwe.ActiveGrid(dict(empty_in_box))
    vwe.arm_write_in_place(ag_ctrl, (1, 1, 0, 0, 0))
    ch_c, _ = read_at_slot_by_rule(ag_ctrl, 0)
    assert ch_c == "EMPTY", f"FC-6 failed: {ch_c}"
    print("FC-6 code withheld:         0 frame cells grown, read EMPTY  ok")
    print("GATE FRAME-CARRIER: PASS (7 of 7)")


if __name__ == "__main__":
    main()
