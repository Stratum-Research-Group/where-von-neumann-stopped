#!/usr/bin/env python3
"""FULL-JOIN-ON-GRID: tape(x1, ch) -> fixed DECODER-ROM-10 -> persistent wire -> arm tip at x1."""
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


def run_full_join(tape_chars, sever_bus=False):
    read_chars = cu4.read_physical_tape(tape_chars)
    x1, y1, alpha, beta, xs_read = cu0_tape.decode(read_chars)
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

    for r in range(-10 * len(ENTRIES) + 2, 1):
        ag.set(r, -1, S["T030"])
    for c in range(-1, x1):
        ag.set(1, c, cu4.OR)
    if sever_bus:
        ag.set(-5, -1, S["U"])

    sel_idx = CODE_BY_BITS[tuple(cu0_tape.encode_char(ch))]
    sel_row = -10 * (sel_idx + 1)
    ag.set(sel_row, -1, S["T000"])
    ag.set(sel_row, -2, S["T001"])

    exc = []
    for step in range(1, 3 * max_span + 10 * len(ENTRIES) + x1 + 25):
        ag.step()
        if ag.get(1, x1) == cu4.OR + 1:
            exc.append(step)
    return x1, ch, tuple(exc)


def main():
    t0 = cu0_tape.encode(0, 0, 2, 2, ["T020", "T000", "T000", "T000"])
    x0, c0, e0 = run_full_join(t0)
    assert x0 == 0 and c0 == "T020" and len(e0) == 2
    print(f"FJ-0 x1={x0}, ch={c0} -> arrivals at (1,{x0}): {e0}  ok")

    t1 = cu0_tape.encode(2, 0, 2, 2, ["T100", "T000", "T000", "T000"])
    x1, c1, e1 = run_full_join(t1)
    assert x1 == 2 and c1 == "T100" and len(e1) == 3
    print(f"FJ-1 x1={x1}, ch={c1} -> arrivals at (1,{x1}): {e1}  ok")

    _, _, e_sev = run_full_join(t0, sever_bus=True)
    assert e_sev == (), f"FJ-2 severed bus still drove {e_sev}"
    print("FJ-2 severed shared bus -> () arrivals at arm tip  ok")
    print("GATE FULL-JOIN-ON-GRID: PASS (3 of 3)")


if __name__ == "__main__":
    main()
