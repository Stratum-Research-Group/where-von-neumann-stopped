#!/usr/bin/env python3
"""SUPPLIED-ARM-GROWTH: with 19-bit buffer -> 2 new cells == drive_arm; without buffer -> 0 new cells."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "cu"))
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "120-rom-14"))
import cu4_repro_small as cu4
import rom_14
import vn29

S = {v: k for k, v in vn29.NAMES.items()}


def main():
    seq = "1100011001101011100"  # v_adv_O
    ag_ref = cu4.ActiveGrid({(0, 0): cu4.SR, (0, 1): cu4.SR, (1, 0): cu4.OR, (1, 1): cu4.OU})
    cu4.drive_arm(ag_ref, cu4.O_PORT, cu4.OR + 1, cu4.OR, seq)
    ref_new = {k: v for k, v in ag_ref.cells.items() if k[0] < 0 and v != cu4.U}

    # SAG-0: with 19-bit re-timing buffer -> exact 2 new cells == drive_arm
    ag_buf = cu4.ActiveGrid({(0, 0): cu4.SR, (0, 1): cu4.SR, (1, 0): cu4.OR, (1, 1): cu4.OU})
    ag_buf.set(1, -1, cu4.OR)
    for i, b in enumerate(seq):
        ag_buf.set(1, -2 - i, cu4.OR + 1 if b == "1" else cu4.OR)
    for _ in range(len(seq) + 6):
        ag_buf.step()
    got_buf = {k: v for k, v in ag_buf.cells.items() if k[0] < 0 and v != cu4.U}
    assert got_buf == ref_new, f"SAG-0 mismatch: {got_buf} != {ref_new}"
    print(f"SAG-0 with 19-bit buffer -> {len(got_buf)} new cells == drive_arm cell-for-cell  ok")

    # SAG-1: without buffer (rom_14 directly to O_PORT) -> 0 new cells grown
    ag_nobuf = cu4.ActiveGrid({(0, 0): cu4.SR, (0, 1): cu4.SR, (1, 0): cu4.OR, (1, 1): cu4.OU})
    g_rom, _, span = rom_14.build_rom_grid(seq)
    for (r, c), v in g_rom.cells.items():
        ag_nobuf.set(r - 10, c, v)
    ag_nobuf.set(-9, -1, S["T030"])
    for r in range(-8, 1):
        ag_nobuf.set(r, -1, S["T030"])
    ag_nobuf.set(1, -1, cu4.OR)
    for _ in range(3 * span + 30):
        ag_nobuf.step()
    got_nobuf = {k: v for k, v in ag_nobuf.cells.items() if k in ref_new and v != cu4.U}
    assert got_nobuf == {}, f"SAG-1 unbuffered ROM grew {got_nobuf}"
    print("SAG-1 without buffer (rom_14 direct) -> 0 new cells grown  ok")
    print("GATE SUPPLIED-ARM-GROWTH: PASS (2 of 2)")


if __name__ == "__main__":
    main()
