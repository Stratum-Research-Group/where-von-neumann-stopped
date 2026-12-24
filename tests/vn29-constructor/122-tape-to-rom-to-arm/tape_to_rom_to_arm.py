#!/usr/bin/env python3
"""TAPE-TO-ROM-TO-ARM: 5-cell physical tape slot -> proved ROM-14 -> arm port (0 Python after t=0)."""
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


def run_tape_rom_arm(ch, sever_tape_wire=False):
    # Build proved ROM-14 grid for GROW_CODE[ch]
    g, _, span = rom_14.build_rom_grid(cu4.GROW_CODE[ch])
    # Replace direct T001 trigger at (0, -1) with 5-cell physical tape slot at (0, -6..-2)
    # where marker bit (bit 0 = 1) gates the root pulse from (0, -7) into ROM input (0, -1)
    g.set(0, -1, S["U"] if sever_tape_wire else S["T000"])
    bits = cu0_tape.encode_char(ch)
    for b in range(5):
        g.set(0, -6 + b, S["T000"])
        if bits[b]:
            g.set(-1, -6 + b, S["T010"])
    g.set(0, -7, S["T001"])  # single root pulse at t=0
    g.set(1, -2, S["T020"])  # arm port cell

    arrivals = []
    for step in range(1, 3 * span + 20):
        g.step()
        if vn29.NAMES[g.get(1, -2)] == "T021":
            arrivals.append(step)
    return arrivals


def main():
    a_t020 = run_tape_rom_arm("T020")
    a_t000 = run_tape_rom_arm("T000")
    a_t100 = run_tape_rom_arm("T100")
    assert len(a_t020) == 2 and len(a_t000) == 1 and len(a_t100) == 3
    assert a_t020 != a_t000 and a_t000 != a_t100 and a_t020 != a_t100
    print(f"TRTA-0 tape->ROM->arm arrivals: T020={a_t020}, T000={a_t000}, T100={a_t100}  ok")

    a_sev = run_tape_rom_arm("T020", sever_tape_wire=True)
    assert a_sev == [], f"TRTA-1 severed tape->ROM wire drove {a_sev}"
    print("TRTA-1 severed tape->ROM wire -> [] arrivals at arm port  ok")
    print("GATE TAPE-TO-ROM-TO-ARM: PASS (2 of 2)")


if __name__ == "__main__":
    main()
