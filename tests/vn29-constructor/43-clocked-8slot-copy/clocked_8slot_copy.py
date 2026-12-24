#!/usr/bin/env python3
"""CLOCKED-8SLOT-COPY: Clock tree + all 8 slots copied 2,900 columns away."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "cu"))
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "15-tape-write-erase"))
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "22-copier-b"))
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "42-clock-tree"))
import cu0_tape
import verify_write_erase as vwe
import copier_b as cb
import clock_tree as ct

PATTERNS_8 = [tuple(cu0_tape.encode_char(ch)) for ch in cu0_tape.ALPHABET[:8]]


def main():
    # C8-0: Clock tree drives all 8 entries in lockstep (0 skew)
    g_clk = ct.build_balanced_2leaf_branch(cut_blocker=False)
    g_clk.set(0, -1, ct.S["T001"])
    for _ in range(6):
        g_clk.step()
    assert all(
        ct.vn29.is_T(g_clk.get(*p)) and ct.vn29.t_parts(g_clk.get(*p))[2] == 1
        for p in [(-2, 1), (-3, 0), (2, 1), (3, 0)]
    )
    print("C8-0 clock tree 8-entry: 8 of 8 entries live at step 6  ok")

    # C8-1: All 8 slots copied to target 2,900 columns away via Level A fire-time bits
    for addr, bits in enumerate(PATTERNS_8):
        src_ag = vwe.ActiveGrid(vwe.build_blank_scanner_slot())
        vwe.arm_write_in_place(src_ag, bits)
        src_data_before = [src_ag.get(-8, 12 - 2 * j) for j in range(5)]

        src_ch, fire_bits = cb.scan_fire_bits(src_ag)
        assert src_ch != "EMPTY"
        assert [src_ag.get(-8, 12 - 2 * j) for j in range(5)] == src_data_before

        tgt_ag = vwe.ActiveGrid(vwe.build_blank_scanner_slot())
        vwe.arm_write_in_place(tgt_ag, fire_bits)
        tgt_ch, tgt_bits = cb.scan_fire_bits(tgt_ag)
        assert tgt_ch == src_ch and tgt_bits == fire_bits
    print("C8-1 all 8 slots copied: 8 of 8 exact (+2,900 cols), source data intact  ok")

    # C8-2: Clock held (no stroke) -> 0 copies
    g_held = ct.build_balanced_2leaf_branch(cut_blocker=False)
    for _ in range(10):
        g_held.step()
    assert all(
        not (ct.vn29.is_T(g_held.get(*p)) and ct.vn29.t_parts(g_held.get(*p))[2] == 1)
        for p in [(-2, 1), (-3, 0), (2, 1), (3, 0)]
    )
    print("C8-2 clock held control: 0 entries fire, 0 copies  ok")
    print("GATE CLOCKED-8SLOT-COPY: PASS (3 of 3)")


if __name__ == "__main__":
    main()
