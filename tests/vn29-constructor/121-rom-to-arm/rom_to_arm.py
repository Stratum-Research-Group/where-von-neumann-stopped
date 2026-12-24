#!/usr/bin/env python3
"""ROM-TO-ARM: imports proved ROM-14 layout and drives arm port (0 Python calls after t=0)."""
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


def run_rom_to_arm(bits, sever_wire=False):
    g, _, span = rom_14.build_rom_grid(bits)
    if sever_wire:
        g.set(1, -1, S["U"])  # sever ROM-to-arm wire
    g.set(1, -2, S["T020"])  # arm port cell

    arrivals = []
    for step in range(1, 3 * span + 11):
        g.step()
        if vn29.NAMES[g.get(1, -2)] == "T021":
            arrivals.append(step)
    return arrivals


def main():
    a_t020 = run_rom_to_arm(cu4.GROW_CODE["T020"])
    a_t000 = run_rom_to_arm(cu4.GROW_CODE["T000"])
    a_t100 = run_rom_to_arm(cu4.GROW_CODE["T100"])
    assert len(a_t020) == 2 and a_t000 != a_t020, f"RTA-ROM-0 failed: T020={a_t020}, T000={a_t000}"
    assert len(a_t100) == 3 and a_t100 != a_t000, f"RTA-ROM-0 T100={a_t100}"
    print(f"RTA-ROM-0 proved ROM->arm port arrivals: T020={a_t020}, T000={a_t000}, T100={a_t100}  ok")

    a_sev = run_rom_to_arm(cu4.GROW_CODE["T020"], sever_wire=True)
    assert a_sev == [], f"RTA-ROM-1 severed wire still drove {a_sev}"
    print("RTA-ROM-1 severed ROM->arm wire -> [] arrivals at arm port  ok")
    print("GATE ROM-TO-ARM: PASS (2 of 2)")


if __name__ == "__main__":
    main()
