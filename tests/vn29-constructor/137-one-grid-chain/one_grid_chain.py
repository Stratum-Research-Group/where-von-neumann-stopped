#!/usr/bin/env python3
"""ONE-GRID-CHAIN: tape -> DECODER-ROM-10 -> RATE-CONVERTER-4TO1 -> O_PORT (no sequence literals)."""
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
ENTRIES = list(cu4.GROW_CODE.keys())
CODE_BY_BITS = {tuple(cu0_tape.encode_char(ch)): idx for idx, ch in enumerate(ENTRIES)}


def run_one_grid(tape, sever_bus=False, remove_converter=False):
    ch = cu0_tape.decode(cu4.read_physical_tape(tape))[4][0]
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

    for r in range(-10 * len(ENTRIES) + 2, 0):
        ag.set(r, -1, S["T030"])
    # Terminate decoder bus at (0, -1) -> route west to converter input (0, -3) -> south to (1, -3) -> east to O_PORT (1, -1)
    ag.set(0, -1, S["T020"])
    ag.set(0, -2, S["T020"])
    ag.set(0, -3, S["T030"])
    ag.set(1, -3, cu4.OR)
    ag.set(1, -2, cu4.OR)
    ag.set(1, -1, cu4.OR)
    if remove_converter:
        ag.set(1, -2, S["U"])
        ag.set(1, -1, S["U"])  # cut converter output (2-cell gap prevents regrowth)

    if sever_bus:
        ag.set(-5, -1, S["U"])

    sel_idx = CODE_BY_BITS[tuple(cu0_tape.encode_char(ch))]
    sel_row = -10 * (sel_idx + 1)
    ag.set(sel_row, -1, S["T000"])
    ag.set(sel_row, -2, S["T001"])

    exc = []
    for step in range(1, 3 * max_span + 10 * len(ENTRIES) + 30):
        ag.step()
        if ag.get(1, 0) == cu4.OR + 1:
            exc.append(step)
    return exc


def main():
    tape = cu0_tape.encode(0, 0, 2, 2, ["T020", "T000", "T000", "T000"])
    e0 = run_one_grid(tape)
    assert len(e0) == 2, f"OGC-0 expected 2 excitations, got {e0}"
    print(f"OGC-0 tape(T020) -> decoder -> converter -> O_PORT arrivals: {e0}  ok")

    e_sev = run_one_grid(tape, sever_bus=True)
    assert e_sev == [], f"OGC-1 severed bus still drove {e_sev}"
    print("OGC-1 severed bus -> [] arrivals  ok")

    e_noc = run_one_grid(tape, remove_converter=True)
    assert e_noc == [], f"OGC-2 cut converter output still drove {e_noc}"
    print("OGC-2 cut converter output -> [] arrivals (no bypass)  ok")
    print("GATE ONE-GRID-CHAIN: PASS (3 of 3)")


if __name__ == "__main__":
    main()
