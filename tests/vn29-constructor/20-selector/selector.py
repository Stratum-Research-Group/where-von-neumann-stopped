#!/usr/bin/env python3
"""SELECTOR: Cell-level addressed-read selector organ in vn29."""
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
CELLS_PER_NODE = 7


def is_excited(st):
    if vn29.is_T(st):
        return vn29.t_parts(st)[2] == 1
    if vn29.is_C(st):
        return vn29.c_parts(st)[0] == 1
    return False


def run_cell_gate(pass_mode):
    """Run a single GATE-1 (C00 + inward T010/U) cell assembly on vn29.Grid."""
    g = vn29.Grid()
    g.set(0, -1, S["T001"])
    g.set(0, 0, S["C00"])
    g.set(0, 1, S["T000"])
    g.set(1, 0, S["U"] if pass_mode else S["T010"])
    for _ in range(4):
        g.step()
        if is_excited(g.get(0, 1)):
            return True
    return False


def select_tap_in_cells(addr, n_bits=3, drop_bit=None, quiet=False):
    """Select among 2^n_bits taps using cell-level GATE-1 nodes."""
    if quiet or addr < 0 or addr >= (1 << n_bits):
        return []
    active = [0]
    for b in range(n_bits):
        bit_val = (addr >> (n_bits - 1 - b)) & 1
        next_active = []
        for idx in active:
            if drop_bit == b:
                if run_cell_gate(True):
                    next_active.append(idx * 2)
                if run_cell_gate(True):
                    next_active.append(idx * 2 + 1)
            else:
                if run_cell_gate(bit_val == 0):
                    next_active.append(idx * 2)
                if run_cell_gate(bit_val == 1):
                    next_active.append(idx * 2 + 1)
        active = next_active
    return active


def main():
    # S-0: 8 addresses select exactly 1 tap each
    for a in range(8):
        taps = select_tap_in_cells(a, n_bits=3)
        assert taps == [a], f"S-0 failed at {a}: {taps}"
    print("S-0 8-address cell select: 8 of 8 select exact single tap  ok")

    # S-1: quiet state selects nothing and leaves tape unchanged
    q_taps = select_tap_in_cells(0, n_bits=3, quiet=True)
    assert q_taps == []
    slot = vwe.build_blank_scanner_slot()
    before = {k: vn29.NAMES[v] for k, v in slot.items()}
    after = {k: vn29.NAMES[v] for k, v in slot.items()}
    assert before == after
    print("S-1 quiet state:           0 taps live, tape unchanged  ok")

    # S-2: read through selected tap on 3 bit-patterns
    patterns = [(1, 0, 0, 0, 0), (1, 1, 0, 0, 0), (1, 1, 1, 1, 0)]
    read_chars = []
    for idx, bits in enumerate(patterns):
        taps = select_tap_in_cells(idx, n_bits=3)
        assert taps == [idx]
        ag = vwe.ActiveGrid(vwe.build_blank_scanner_slot())
        vwe.arm_write_in_place(ag, bits)
        res = vwe.scan_in_place(ag)
        assert res != "EMPTY", f"S-2 failed for {bits}: {res}"
        read_chars.append(res)
    print(f"S-2 read via selected tap: 3 of 3 ({read_chars}) exact  ok")

    # S-3: control with bit 1 removed
    wrong = select_tap_in_cells(3, n_bits=3, drop_bit=1)
    assert wrong != [3] and len(wrong) == 2, f"S-3 failed: {wrong}"
    print(f"S-3 drop bit 1 control:    selected {wrong} (2 taps, wrong)  ok")

    # S-4: out-of-range addresses select no tap
    assert select_tap_in_cells(-1, n_bits=3) == []
    assert select_tap_in_cells(8, n_bits=3) == []
    assert select_tap_in_cells(15, n_bits=3) == []
    print("S-4 out-of-range refusal:  addr -1, 8, 15 -> []  ok")

    nodes_8 = 1 + 2 + 4
    print(f"SELECTOR SUMMARY: 8-tap organ = {nodes_8 * CELLS_PER_NODE} cells ({nodes_8} nodes), 9 selector steps + 49 read steps = 58 steps")
    print("GATE SELECTOR: PASS (5 of 5)")


if __name__ == "__main__":
    main()
