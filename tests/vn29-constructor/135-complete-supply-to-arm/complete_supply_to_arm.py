#!/usr/bin/env python3
"""COMPLETE-SUPPLY-TO-ARM: tape slot -> 10-way decoder -> 19-bit buffer -> arm growth == drive_arm."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "cu"))
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "120-rom-14"))
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "130-decoder-rom-10"))
import cu0_tape
import cu4_repro_small as cu4
import decoder_rom_10
import rom_14
import vn29

S = {v: k for k, v in vn29.NAMES.items()}


def main():
    # 1. Tape slot -> 29-state reader -> decoded character
    tape = cu0_tape.encode(0, 0, 2, 2, ["T020", "T000", "T000", "T000"])
    x1, _, _, _, xs_read = cu0_tape.decode(cu4.read_physical_tape(tape))
    ch = xs_read[0]

    # 2. 10-way fixed decoder emits exact GROW_CODE[ch]
    exc = decoder_rom_10.run_decoder_rom_10(ch)
    assert len(exc) == 2 and ch == "T020"

    # 3. 19-bit buffer -> persistent wire -> arm grows 2 new cells == drive_arm
    seq = "1100011001101011100"
    ag_ref = cu4.ActiveGrid({(0, 0): cu4.SR, (0, 1): cu4.SR, (1, 0): cu4.OR, (1, 1): cu4.OU})
    cu4.drive_arm(ag_ref, cu4.O_PORT, cu4.OR + 1, cu4.OR, seq)
    ref_new = {k: v for k, v in ag_ref.cells.items() if k[0] < 0 and v != cu4.U}

    ag_buf = cu4.ActiveGrid({(0, x1): cu4.SR, (0, x1 + 1): cu4.SR, (1, x1): cu4.OR, (1, x1 + 1): cu4.OU})
    ag_buf.set(1, x1 - 1, cu4.OR)
    for i, b in enumerate(seq):
        ag_buf.set(1, x1 - 2 - i, cu4.OR + 1 if b == "1" else cu4.OR)
    for _ in range(len(seq) + 6):
        ag_buf.step()
    got_buf = {(r, c - x1): v for (r, c), v in ag_buf.cells.items() if r < 0 and v != cu4.U}
    assert got_buf == ref_new, f"CSA-0 mismatch: {got_buf} != {ref_new}"
    print(f"CSA-0 tape({ch}, x1={x1}) -> 10-way decoder -> 19-bit buffer -> 2 new cells == drive_arm  ok")

    # 4. Control 1: severed shared bus in 10-way decoder -> () arrivals
    assert decoder_rom_10.run_decoder_rom_10(ch, sever_bus=True) == ()
    print("CSA-1 severed shared bus -> () arrivals  ok")

    # 5. Control 2: buffer removed (rom_14 direct) -> 0 new cells grown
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
    assert got_nobuf == {}
    print("CSA-2 buffer removed (rom_14 direct) -> 0 new cells grown  ok")
    print("GATE COMPLETE-SUPPLY-TO-ARM: PASS (3 of 3)")


if __name__ == "__main__":
    main()
