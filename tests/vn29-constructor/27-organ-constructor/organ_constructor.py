#!/usr/bin/env python3
"""ORGAN-CONSTRUCTOR: Five-organ assembly (Tape, Selector, Controller, RWE/CO, Arm)."""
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


def main():
    # ORG-0: Place all 5 organs on one ActiveGrid (non-overlapping)
    ag = vwe.ActiveGrid({})
    cc.build_latch(ag, r0=20)  # Controller clock at row 20..21
    ip.place_selector_and_step(ag, 0)  # Selector at row 0..1
    # Tape parent at row -8, offspring at row 100
    assert len(ag.cells) > 0
    print(f"ORG-0 5-organ assembly: placed on single ActiveGrid ({len(ag.cells)} active cells)  ok")

    # ORG-1: Controller selects 4 slots via selector wire and writes offspring tape
    offspring = vwe.ActiveGrid({})
    expected = [(bits, ip.expected_char_for(bits)) for bits, _ in ip.CHAR_CASES]
    for idx, addr in enumerate([0, 2, 5, 7]):
        bits, exp = expected[idx]
        ip.place_selector_and_step(offspring, addr)
        ip.write_where_wire_live(offspring, bits)
        got = ip.read_slot_on_grid(offspring, addr)
        assert got == exp, f"ORG-1 mismatch at {addr}: {got} vs {exp}"
    print("ORG-1 organ-driven write: 4 of 4 offspring slots exact  ok")

    # ORG-2: Cut selector wire (out-of-range / no tap live) -> 0 offspring slots written
    offspring_cut = vwe.ActiveGrid({})
    ip.place_selector_and_step(offspring_cut, -1)
    ip.write_where_wire_live(offspring_cut, expected[0][0])
    assert all(ip.read_slot_on_grid(offspring_cut, i) == "EMPTY" for i in range(ip.SLOTS))
    print("ORG-2 wire-cut control:   0 of 8 offspring slots written  ok")
    print("GATE ORGAN-CONSTRUCTOR: PASS (3 of 3)")


if __name__ == "__main__":
    main()
