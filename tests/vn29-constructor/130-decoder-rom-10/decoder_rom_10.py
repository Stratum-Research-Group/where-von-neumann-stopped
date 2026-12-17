#!/usr/bin/env python3
"""DECODER-ROM-10: one fixed 10-entry ROM grid driven by 5-bit char input (0 Python after t=0)."""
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


def run_decoder_rom_10(ch, sever_bus=False):
    ag = cu4.ActiveGrid({(0, 0): cu4.SR, (0, 1): cu4.SR, (1, 0): cu4.OR, (1, 1): cu4.OU})
    max_span = 0
    for idx, name in enumerate(ENTRIES):
        g_rom, _, span = rom_14.build_rom_grid(cu4.GROW_CODE[name])
        max_span = max(max_span, span)
        row_off = -10 * (idx + 1)
        for (r, c), v in g_rom.cells.items():
            if (r, c) != (0, -1):
                ag.set(r + row_off, c, v)
        ag.set(row_off + 1, -1, S["T030"])

    # Shared output bus down col -1 to persistent O_PORT (1, -1)
    for r in range(-10 * len(ENTRIES) + 2, 1):
        ag.set(r, -1, S["T030"])
    ag.set(1, -1, cu4.OR)
    if sever_bus:
        ag.set(-5, -1, S["U"])

    # Select ROM row from 5-bit tape word
    sel_idx = CODE_BY_BITS[tuple(cu0_tape.encode_char(ch))]
    sel_row = -10 * (sel_idx + 1)
    ag.set(sel_row, -1, S["T000"])
    ag.set(sel_row, -2, S["T001"])

    exc = []
    for step in range(1, 3 * max_span + 10 * len(ENTRIES) + 20):
        ag.step()
        if ag.get(1, 0) == cu4.OR + 1:
            exc.append(step)
    return tuple(exc)


def main():
    trains = {}
    for ch in ENTRIES:
        exc = run_decoder_rom_10(ch)
        code = cu4.GROW_CODE[ch]
        if code:
            recon = ["0"] * len(code)
            t0 = exc[0]
            for k, t in enumerate(exc):
                i = (t - t0 - k) // 4
                recon[i] = "1"
            assert "".join(recon) == code, f"DR10-0 {ch}: {''.join(recon)} != {code}"
        trains[ch] = exc
    assert len(set(trains.values())) == len(ENTRIES), f"DR10-0 collision: {trains}"
    print(f"DR10-0 10/10 GROW_CODE characters reconstructed to exact GROW_CODE[ch] on one fixed grid  ok")

    sev = run_decoder_rom_10("T020", sever_bus=True)
    assert sev == (), f"DR10-1 severed bus still drove {sev}"
    print("DR10-1 severed shared output bus -> () excitations at arm tip  ok")
    print("GATE DECODER-ROM-10: PASS (2 of 2)")


if __name__ == "__main__":
    main()
