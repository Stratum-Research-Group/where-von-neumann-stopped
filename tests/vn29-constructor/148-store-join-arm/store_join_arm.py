#!/usr/bin/env python3
"""STORE-JOIN-ARM: Prefix lane merge + PP1-STORE-4 in series driving O_PORT for h_ret.

Checks:
  J1: Join gap: last prefix arrival to first code arrival == 1.
  J2: 4 characters (T020, T100, T000, C00) through both organs -> (1,2) == drive_arm.
  J3: Two characters in sequence through the same store (T020 then T100, with Stop clear
      between them) -> second body uses T100's bits (not T020, not T020|T100).
  J4: Control: sever Stop and run T020 then T100 -> second character comes out wrong.
"""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "cu"))
sys.path.insert(1, os.path.join(REPO, "tests", "vn29-constructor", "07-clock-sizing-and-boundary"))
sys.path.insert(2, os.path.join(REPO, "tests", "vn29-constructor", "147-pp1-store-4"))
import cu4_repro_small as cu4
import vn29
import pp1
import pp1_store_4 as s4

PREFIX = "110000110101"  # 12 bits
O_R = vn29.T(0, vn29.DIR_RIGHT, 0)
O_D = vn29.T(0, vn29.DIR_DOWN, 0)
O_L = vn29.T(0, vn29.DIR_LEFT, 0)
O_U = vn29.T(0, vn29.DIR_UP, 0)

ROW_OFF = 10
BUS_COL = s4.BUS_COL  # 46
OUT_ROW = s4.OUT_ROW + ROW_OFF  # 40


def build_prefix_merge(row_base=-30):
    """12-lane graded merge for PREFIX, merging onto BUS_COL down to OUT_ROW."""
    cells = {}
    for i, bit in enumerate(PREFIX):
        if bit != "1":
            continue
        r = row_base + 2 * i
        # Input at (r, 14 - 3*i) -> ... -> (r, BUS_COL-1)
        # Wait: vertical distance to OUT_ROW is OUT_ROW - r = OUT_ROW - row_base - 2*i.
        # To make arrival = const + i, we need 3*i extra horizontal steps.
        start_c = 14 + 3 * (len(PREFIX) - 1 - i)  # Wait: larger i needs MORE steps, so start further LEFT!
        # Let's make start_c = 40 - 3*i:
        #   i=0 -> start_c = 40, horiz = 6, vert = 60 -> total = 66
        #   i=11 -> start_c = 7, horiz = 39, vert = 38 -> total = 77 = 66 + 11!
        start_c = 40 - 3 * i
        for c in range(start_c, BUS_COL):
            cells[(r, c)] = O_R
    # Vertical bus from row_base to row 2 (s4 already has 2..OUT_ROW)
    for r in range(row_base, 2):
        cells[(r, BUS_COL)] = O_D
    return cells


def pulse_prefix(ag, row_base=-30):
    for i, bit in enumerate(PREFIX):
        if bit == "1":
            r = row_base + 2 * i
            start_c = 40 - 3 * i
            ag.set(r, start_c, vn29.T(0, vn29.DIR_RIGHT, 1))


def build_combined(sever_stop=False):
    raw_s4 = s4.build_store_4(sever_stop={0, 1, 2, 3} if sever_stop else None)
    cells = {(r + ROW_OFF, c): v for (r, c), v in raw_s4.items()}
    cells.update(build_prefix_merge())
    for r in range(2, 2 + ROW_OFF):
        cells[(r, BUS_COL)] = O_D
    return cells


def run_sequence_on_arm(ch, ag_cells=None, pre_set=None, sever_stop=False):
    """Run h_adv + h_ret(ch) where O_PORT receives prefix + PP1-STORE-4 in series."""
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

    # Combined grid: arm + prefix + store
    grid_init = dict(origin_tip)
    grid_init.update(build_combined(sever_stop=sever_stop))
    ag = cu4.ActiveGrid(grid_init)

    # Pre-arm setup (h_adv)
    cu4.drive_arm(ag, cu4.S_PORT, cu4.SR + 1, cu4.SR, "11101101110000")
    cu4.drive_arm(ag, cu4.O_PORT, cu4.OR + 1, cu4.OR, "11000111011")
    cu4.drive_arm(ag, cu4.O_PORT, cu4.OR + 1, cu4.OR, "11110")
    cu4.drive_arm(ag, cu4.S_PORT, cu4.SR + 1, cu4.SR, "11101110001")

    # If pre_set is given (for J3/J4), set it first then clear with Stop
    if pre_set is not None:
        for j, b in enumerate(cu4.GROW_CODE[pre_set][:4]):
            if b == "1":
                ag.set(8 * j + 2 + ROW_OFF, -2, vn29.T(0, vn29.DIR_RIGHT, 1))
        s4.step_n(ag, 30)
        for j in range(4):
            ag.set(8 * j + 0 + ROW_OFF, -2, vn29.T(0, vn29.DIR_RIGHT, 1))
        s4.step_n(ag, 30)

    # Load ch into PP1-STORE-4
    for j, b in enumerate(cu4.GROW_CODE[ch][:4]):
        if b == "1":
            ag.set(8 * j + 2 + ROW_OFF, -2, vn29.T(0, vn29.DIR_RIGHT, 1))
    s4.step_n(ag, 30)

    # Trigger prefix at t=0, and store read at t=25 (so 62+25=87 vs prefix last=65+11+10=86 -> gap=1)
    pulse_prefix(ag)
    hits = []
    for t in range(110):
        if t == 25:
            for j in range(4):
                if j == 0:
                    ag.set(8 * j + 4 + ROW_OFF, 14, vn29.T(0, vn29.DIR_UP, 1))
                else:
                    ag.set(8 * j + 4 + ROW_OFF, 14 + 9 * j, vn29.T(0, vn29.DIR_LEFT, 1))
        ag.step()
        if pp1.excited(ag.get(OUT_ROW, BUS_COL)):
            hits.append(t)

    # Feed the captured bit stream from (OUT_ROW, BUS_COL) into O_PORT
    # (12 prefix bits + 4 store bits + 1 trailing 0 for 5-bit codes)
    start_t = hits[0]
    bits = "".join("1" if (start_t + k) in set(hits) else "0" for k in range(12 + len(cu4.GROW_CODE[ch])))
    cu4.drive_arm(ag, cu4.O_PORT, cu4.OR + 1, cu4.OR, bits)
    cu4.drive_arm(ag, cu4.S_PORT, cu4.SR + 1, cu4.SR, "110111" + cu4.GROW_CODE["T000"])
    got_cell = cu4.NAME_OF[ag.get(1, 2)]
    return hits, got_cell, ref_cell


def main():
    # J1: Join gap == 1 (use C00 = 1111 so all 4 store bits fire, and last prefix bit is index 11 = 1)
    ag1 = cu4.ActiveGrid(build_combined())
    for j in range(4):
        ag1.set(8 * j + 2 + ROW_OFF, -2, vn29.T(0, vn29.DIR_RIGHT, 1))
    s4.step_n(ag1, 30)
    pulse_prefix(ag1)
    hits1 = []
    for t in range(110):
        if t == 25:
            for j in range(4):
                if j == 0:
                    ag1.set(8 * j + 4 + ROW_OFF, 14, vn29.T(0, vn29.DIR_UP, 1))
                else:
                    ag1.set(8 * j + 4 + ROW_OFF, 14 + 9 * j, vn29.T(0, vn29.DIR_LEFT, 1))
        ag1.step()
        if pp1.excited(ag1.get(OUT_ROW, BUS_COL)):
            hits1.append(t)
    last_prefix = hits1[-5]
    first_code = hits1[-4]
    gap = first_code - last_prefix
    assert gap == 1, f"J1 failed: gap={gap}, hits={hits1}"
    print(f"J1 join gap: last_prefix={last_prefix}, first_code={first_code}, gap={gap}  ok")

    # J2: 4 characters through both organs == drive_arm
    chars = ["T020", "T100", "T000", "C00"]
    seen = set()
    for ch in chars:
        _, got, ref = run_sequence_on_arm(ch)
        assert got == ref, f"J2 failed for {ch}: got={got} != ref={ref}"
        seen.add(got)
        print(f"J2 {ch}: (1,2)={got} == drive_arm({ref})  ok")
    assert len(seen) == 4, f"J2 failed: expected 4 distinct states, got {seen}"

    # J3: Two characters in sequence (T100 then T020, Stop clear between) -> T020
    _, got3, ref3 = run_sequence_on_arm("T020", pre_set="T100", sever_stop=False)
    assert got3 == ref3, f"J3 failed: got={got3} != ref={ref3}"
    print(f"J3 T100 -> Stop -> T020: (1,2)={got3} == drive_arm({ref3})  ok")

    # J4: Sever Stop, same sequence -> second character comes out wrong
    _, got4, ref4 = run_sequence_on_arm("T020", pre_set="T100", sever_stop=True)
    assert got4 != ref4, f"J4 failed: got={got4} == ref={ref4} despite severed Stop"
    print(f"J4 sever Stop (T100 -> T020): (1,2)={got4} != {ref4} (corrupted as expected)  ok")

    print("GATE STORE-JOIN-ARM: PASS (4 of 4)")


if __name__ == "__main__":
    main()
