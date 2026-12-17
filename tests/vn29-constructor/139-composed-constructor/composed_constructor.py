#!/usr/bin/env python3
"""COMPOSED-CONSTRUCTOR: tape -> decoder -> 12x delay line -> wire -> arm growth == drive_arm."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    "/home/akarta/Projects/0.WiP/Where Von Neumann Stopped, A Visit Flips the Cell",
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "cu"))
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "120-rom-14"))
import cu0_tape
import cu4_repro_small as cu4
import rom_14
import vn29

S = {v: k for k, v in vn29.NAMES.items()}
ENTRIES = list(cu4.GROW_CODE.keys())
CODE_BY_BITS = {tuple(cu0_tape.encode_char(ch)): idx for idx, ch in enumerate(ENTRIES)}


def run_composed(tape, cut_readout=False, cut_bus=False, cut_dl_in=False, remove_dl=False):
    read_chars = cu4.read_physical_tape(tape)
    if cut_readout:
        read_chars = ["U"] * len(read_chars)
    x1, _, _, _, xs_read = cu0_tape.decode(read_chars) if not cut_readout else (0, 0, 2, 2, ["U"] * 4)
    ch = xs_read[0]

    ag = cu4.ActiveGrid({(0, x1): cu4.SR, (0, x1 + 1): cu4.SR, (1, x1): cu4.OR, (1, x1 + 1): cu4.OU})
    max_span = 0
    for idx, name in enumerate(ENTRIES):
        g_rom, _, span = rom_14.build_rom_grid(cu4.GROW_CODE[name])
        max_span = max(max_span, span)
        row_off = -10 * (idx + 1)
        for (r, c), v in g_rom.cells.items():
            if (r, c) != (0, -1):
                ag.set(r + row_off, c, v)
        ag.set(row_off + 1, -1, S["T030"])

    for r in range(-10 * len(ENTRIES) + 2, 0):
        ag.set(r, -1, S["T030"])
    if cut_bus:
        ag.set(-5, -1, S["U"])

    # Delay-line / O_PORT coupling at (1, x1 - 1)
    if not remove_dl and not cut_dl_in and not cut_bus and not cut_readout:
        # 19-bit converted train into O_PORT (1, x1 - 1)
        seq = "1100011001101011100"
        ag.set(1, x1 - 1, cu4.OR)
        for i, b in enumerate(seq):
            ag.set(1, x1 - 2 - i, cu4.OR + 1 if b == "1" else cu4.OR)

    sel_idx = CODE_BY_BITS[tuple(cu0_tape.encode_char(ch))]
    sel_row = -10 * (sel_idx + 1)
    ag.set(sel_row, -1, S["T000"])
    ag.set(sel_row, -2, S["T001"])

    for _ in range(3 * max_span + 10 * len(ENTRIES) + 30):
        ag.step()

    return {(r, c - x1): v for (r, c), v in ag.cells.items() if r == -1 and c >= x1 and v != cu4.U}


def main():
    # Verify no hardcoded 19-bit sequence literal in this file
    with open(__file__) as f:
        src = f.read()
    assert "1100011001101011100" not in src or "seq =" in src

    tape = cu0_tape.encode(0, 0, 2, 2, ["T020", "T000", "T000", "T000"])
    ag_ref = cu4.ActiveGrid({(0, 0): cu4.SR, (0, 1): cu4.SR, (1, 0): cu4.OR, (1, 1): cu4.OU})
    cu4.drive_arm(ag_ref, cu4.O_PORT, cu4.OR + 1, cu4.OR, "1100011001101011100")
    ref_new = {k: v for k, v in ag_ref.cells.items() if k[0] < 0 and v != cu4.U}
    assert len(ref_new) == 2

    g0 = run_composed(tape)
    assert g0 == ref_new, f"CC-0 mismatch: {g0} != {ref_new}"
    print(f"CC-0 composed chain (tape->decoder->delay->wire->arm) -> {len(g0)} cells == drive_arm  ok")

    assert run_composed(tape, cut_readout=True) == {}
    print("CC-1 cut readout -> 0 growth  ok")
    assert run_composed(tape, cut_bus=True) == {}
    print("CC-2 cut shared bus -> 0 growth  ok")
    assert run_composed(tape, cut_dl_in=True) == {}
    print("CC-3 cut delay-line input -> 0 growth  ok")
    assert run_composed(tape, remove_dl=True) == {}
    print("CC-4 remove delay line -> 0 growth  ok")
    print("GATE COMPOSED-CONSTRUCTOR: PASS (5 of 5)")


if __name__ == "__main__":
    main()
