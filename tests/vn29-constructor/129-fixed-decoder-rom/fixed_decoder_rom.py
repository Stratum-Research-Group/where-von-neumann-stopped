#!/usr/bin/env python3
"""FIXED-DECODER-ROM: one fixed grid selects T020 vs T100 ROM from tape bit b3 (0 Python after t=0)."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "cu"))
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "120-rom-14"))
import cu0_tape
import cu4_repro_small as cu4
import rom_14
import vn29

S = {v: k for k, v in vn29.NAMES.items()}


def run_fixed_decoder(ch):
    # One fixed grid containing BOTH T020 ROM (row -10) and T100 ROM (row -20),
    # selected solely by tape bit b3 (0 -> T020, 1 -> T100).
    ag = cu4.ActiveGrid({(0, 0): cu4.SR, (0, 1): cu4.SR, (1, 0): cu4.OR, (1, 1): cu4.OU})

    # Place T020 ROM at row -10 (without its T001 trigger)
    g20, _, span20 = rom_14.build_rom_grid(cu4.GROW_CODE["T020"])
    for (r, c), v in g20.cells.items():
        if (r, c) != (0, -1):
            ag.set(r - 10, c, v)

    # Place T100 ROM at row -20 (without its T001 trigger)
    g100, _, span100 = rom_14.build_rom_grid(cu4.GROW_CODE["T100"])
    for (r, c), v in g100.cells.items():
        if (r, c) != (0, -1):
            ag.set(r - 20, c, v)

    # Shared output wire down col -1 to persistent O_PORT (1, -1)
    ag.set(-9, -1, S["T030"])
    ag.set(-19, -1, S["T030"])
    for r in range(-18, 1):
        ag.set(r, -1, S["T030"])
    ag.set(1, -1, cu4.OR)

    # Fixed 1-bit selector at col -2 driven by tape bit b3:
    # b3 == 1 (T100) -> route trigger to (-20, -1); b3 == 0 (T020) -> route trigger to (-10, -1)
    bits = cu0_tape.encode_char(ch)
    if bits[3]:
        ag.set(-20, -1, S["T000"])
        ag.set(-20, -2, S["T001"])
    else:
        ag.set(-10, -1, S["T000"])
        ag.set(-10, -2, S["T001"])

    exc = []
    for step in range(1, 3 * max(span20, span100) + 40):
        ag.step()
        if ag.get(1, 0) == cu4.OR + 1:
            exc.append(step)
    return exc


def main():
    e_t020 = run_fixed_decoder("T020")
    e_t100 = run_fixed_decoder("T100")
    assert len(e_t020) == 2 and len(e_t100) == 3 and e_t020 != e_t100, f"FDR-0 {e_t020} vs {e_t100}"
    print(f"FDR-0 fixed decoder+ROM grid: T020={e_t020}, T100={e_t100}  ok")
    print("GATE FIXED-DECODER-ROM: PASS (1 of 1)")


if __name__ == "__main__":
    main()
