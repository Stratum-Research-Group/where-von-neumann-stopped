#!/usr/bin/env python3
"""S-TO-T: Selector driving the real 8-slot framed tape unit (689 cells, PITCH=22)."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "15-tape-write-erase"))
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "24-interface-pair"))
import vn29
import verify_write_erase as vwe
import interface_pair as ip

S = {v: k for k, v in vn29.NAMES.items()}
SEL_ROW = 5  # Clear of tape frames (rows -9..1)


def build_real_8slot_tape():
    ag = vwe.ActiveGrid({})
    base_slot = vwe.build_blank_scanner_slot()
    for i in range(ip.SLOTS):
        off = i * ip.PITCH
        for (r, c), st in base_slot.items():
            ag.set(r, c + off, st)
    return ag


def place_selector_and_step_at(ag, addr):
    for i in range(ip.SLOTS):
        ag.set(SEL_ROW, 4 * i, S["T001"])
        ag.set(SEL_ROW, 4 * i + 1, S["C00"])
        ag.set(SEL_ROW, 4 * i + 2, S["T000"])
        ag.set(SEL_ROW + 1, 4 * i + 1, S["U"] if i == addr else S["T010"])
    for _ in range(3):
        ag.step()


def write_where_wire_live_framed(ag, bits):
    for i in range(ip.SLOTS):
        if ip.is_excited(ag.get(SEL_ROW, 4 * i + 2)):
            slot_ag = vwe.ActiveGrid(vwe.build_blank_scanner_slot())
            vwe.arm_write_in_place(slot_ag, bits)
            for j in range(5):
                col_local = 12 - 2 * j
                ag.set(-8, i * ip.PITCH + col_local, slot_ag.get(-8, col_local))


def main():
    expected = [(bits, ip.expected_char_for(bits)) for bits, _ in ip.CHAR_CASES]

    # ST-0: 4 addresses written into real framed 8-slot tape (689 cells)
    ag = build_real_8slot_tape()
    assert len(ag.cells) == 689
    for idx, addr in enumerate([0, 2, 5, 7]):
        bits, exp = expected[idx]
        place_selector_and_step_at(ag, addr)
        write_where_wire_live_framed(ag, bits)
        got = ip.read_slot_on_grid(ag, addr)
        assert got == exp, f"ST-0 mismatch at {addr}: {got} vs {exp}"
    print("ST-0 S->T on 689-cell tape: 4 of 4 exact inside framed slots  ok")

    # ST-1: out-of-range control writes nothing
    ag_oor = build_real_8slot_tape()
    for bad in [-1, 8]:
        place_selector_and_step_at(ag_oor, bad)
        write_where_wire_live_framed(ag_oor, expected[0][0])
    assert all(ip.read_slot_on_grid(ag_oor, i) == "EMPTY" for i in range(ip.SLOTS))
    print("ST-1 out-of-range control:   0 of 8 framed slots written  ok")
    print("GATE S-TO-T: PASS (2 of 2)")


if __name__ == "__main__":
    main()
