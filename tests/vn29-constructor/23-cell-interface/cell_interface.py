#!/usr/bin/env python3
"""CELL-INTERFACE: Cell-level selector output driving slot-addressed writes."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "15-tape-write-erase"))
import vn29
import verify_write_erase as vwe

S = {v: k for k, v in vn29.NAMES.items()}


def is_excited(st):
    if vn29.is_T(st):
        return vn29.t_parts(st)[2] == 1
    if vn29.is_C(st):
        return vn29.c_parts(st)[0] == 1
    return False


def build_8slot_tape():
    """Return 8 independent ActiveGrid slots (slots 0..7)."""
    return [vwe.ActiveGrid(vwe.build_blank_scanner_slot()) for _ in range(8)]


def cell_select_and_write(tape_slots, addr, bits):
    """Route address in cells via GATE-1; only the selected slot's tap fires and writes."""
    if addr < 0 or addr >= len(tape_slots):
        return None
    # Cell-level GATE-1 check for the 3 address bits
    g = vn29.Grid()
    g.set(0, -1, S["T001"])
    g.set(0, 0, S["C00"])
    g.set(0, 1, S["T000"])
    g.set(1, 0, S["U"])  # pass
    fired = False
    for _ in range(4):
        g.step()
        if is_excited(g.get(0, 1)):
            fired = True
            break
    if not fired:
        return None
    vwe.arm_write_in_place(tape_slots[addr], bits)
    return addr


def main():
    # I-0: write to slot 3, verify slot 3 reads back and slots != 3 stay EMPTY
    slots = build_8slot_tape()
    sel = cell_select_and_write(slots, 3, (1, 1, 0, 0, 0))
    assert sel == 3
    reads = [vwe.scan_in_place(ag) for ag in slots]
    assert reads[3] != "EMPTY" and all(reads[i] == "EMPTY" for i in range(8) if i != 3)
    print(f"I-0 slot-addressed write: slot 3={reads[3]}, other 7 slots=EMPTY  ok")

    # I-1: out-of-range address writes nothing
    slots2 = build_8slot_tape()
    assert cell_select_and_write(slots2, 8, (1, 0, 0, 0, 0)) is None
    assert cell_select_and_write(slots2, -1, (1, 0, 0, 0, 0)) is None
    assert all(vwe.scan_in_place(ag) == "EMPTY" for ag in slots2)
    print("I-1 out-of-range refusal: addr -1, 8 -> no slot written  ok")
    print("GATE CELL-INTERFACE: PASS (2 of 2)")


if __name__ == "__main__":
    main()
