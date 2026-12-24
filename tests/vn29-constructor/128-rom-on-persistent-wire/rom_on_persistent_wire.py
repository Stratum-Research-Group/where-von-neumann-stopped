#!/usr/bin/env python3
"""ROM-ON-PERSISTENT-WIRE: proved ROM-14 -> persistent O_PORT wire -> arm tip (0 Python after t=0)."""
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


def run_rom_persistent(ch, sever_wire=False):
    g_rom, _, span = rom_14.build_rom_grid(cu4.GROW_CODE[ch])
    ag = cu4.ActiveGrid({(0, 0): cu4.SR, (0, 1): cu4.SR, (1, 0): cu4.OR, (1, 1): cu4.OU})
    for (r, c), v in g_rom.cells.items():
        ag.set(r - 10, c, v)
    ag.set(-9, -1, S["T030"])
    for r in range(-8, 1):
        ag.set(r, -1, S["T030"])
    ag.set(1, -1, cu4.OR)  # persistent O_PORT wire
    if sever_wire:
        ag.set(-5, -1, S["U"])  # remove wire cell from built grid

    exc = []
    for step in range(1, 3 * span + 30):
        ag.step()
        if ag.get(1, 0) == cu4.OR + 1:
            exc.append(step)

    if not sever_wire:
        assert ag.get(1, -1) == cu4.OR, f"persistent wire decayed: {ag.get(1, -1)}"
    return {(0, 0): ag.get(0, 0), (0, 1): ag.get(0, 1), (1, 0): ag.get(1, 0), (1, 1): ag.get(1, 1)}, exc


def main():
    t_t020, e_t020 = run_rom_persistent("T020")
    t_t100, e_t100 = run_rom_persistent("T100")
    assert len(e_t020) == 2 and len(e_t100) == 3 and e_t020 != e_t100, f"ROPW-0 {e_t020} vs {e_t100}"
    print(f"ROPW-0 proved ROM-14 -> persistent wire (0 Python after t=0): T020={e_t020}, T100={e_t100}, wire intact  ok")

    t_sev, e_sev = run_rom_persistent("T020", sever_wire=True)
    assert e_sev == [], f"ROPW-1 severed wire still drove {e_sev}"
    print("ROPW-1 severed persistent wire -> [] excitations at arm tip  ok")
    print("GATE ROM-ON-PERSISTENT-WIRE: PASS (2 of 2)")


if __name__ == "__main__":
    main()
