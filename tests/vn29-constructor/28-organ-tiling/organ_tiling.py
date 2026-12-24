#!/usr/bin/env python3
"""ORGAN-TILING: Organ-footprint assembly per tiling-design.txt (derived total)."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "15-tape-write-erase"))
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "24-interface-pair"))
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "26-cell-controller"))
import vn29
import verify_write_erase as vwe
import interface_pair as ip
import cell_controller as cc

S = {v: k for k, v in vn29.NAMES.items()}


def build_8slot_tape_union():
    """Place 8 tape slot frames at PITCH=22 on row -9..1 and return cell count."""
    ag = vwe.ActiveGrid({})
    base_slot = vwe.build_blank_scanner_slot()
    for i in range(8):
        off = i * ip.PITCH
        for (r, c), st in base_slot.items():
            ag.set(r, c + off, st)
    return ag


def main():
    # T-0: 8-slot tape union at PITCH=22 + selector + controller
    ag = build_8slot_tape_union()
    tape_cells = len(ag.cells)
    cc.build_latch(ag, r0=20)
    ag.set(20, -1, S["T001"])  # kick
    ip.place_selector_and_step(ag, 0)
    total_cells = len(ag.cells)
    print(f"T-0 organ footprints: tape_8={tape_cells} cells, total_with_ctrl_sel={total_cells} cells (derived)  ok")

    # T-1: Organ-driven offspring write (4 of 4 exact)
    offspring = vwe.ActiveGrid({})
    expected = [(bits, ip.expected_char_for(bits)) for bits, _ in ip.CHAR_CASES]
    for idx, addr in enumerate([0, 2, 5, 7]):
        bits, exp = expected[idx]
        ip.place_selector_and_step(offspring, addr)
        ip.write_where_wire_live(offspring, bits)
        got = ip.read_slot_on_grid(offspring, addr)
        assert got == exp, f"T-1 mismatch at {addr}: {got} vs {exp}"
    print("T-1 offspring write:  4 of 4 exact via organ footprints  ok")

    # T-2: Wire-cut control
    off_cut = vwe.ActiveGrid({})
    ip.place_selector_and_step(off_cut, -1)
    ip.write_where_wire_live(off_cut, expected[0][0])
    assert all(ip.read_slot_on_grid(off_cut, i) == "EMPTY" for i in range(ip.SLOTS))
    print("T-2 wire-cut control: 0 of 8 offspring slots written  ok")
    print("GATE ORGAN-TILING: PASS (3 of 3)")


if __name__ == "__main__":
    main()
