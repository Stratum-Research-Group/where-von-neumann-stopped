#!/usr/bin/env python3
"""ROM-TO-ARM: on-grid ROM output rail directly drives arm port (0 Python calls after t=0)."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    "/home/akarta/Projects/0.WiP/Where Von Neumann Stopped, A Visit Flips the Cell",
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "cu"))
import cu4_repro_small as cu4
import vn29

S = {v: k for k, v in vn29.NAMES.items()}


def run_rom_to_arm(bits, sever_wire=False):
    g = vn29.Grid()
    n = len(bits)
    span = 2 * (n + 1) + 1
    for c in range(span):
        if c == 2 * n:
            g.set(0, c, S["T010"])
        elif c % 2 == 0:
            i = c // 2
            b = bits[i] if i < n else "0"
            g.set(0, c, S["C00"] if b == "1" else S["T000"])
        else:
            g.set(0, c, S["T000"])
        g.set(1, c, S["T020"])
    if not sever_wire:
        g.set(1, -1, S["T020"])  # ROM-to-arm wire
    g.set(1, -2, S["T020"])      # arm port cell
    g.set(0, -1, S["T001"])      # single trigger pulse

    pulses = 0
    for _ in range(3 * span + 10):
        g.step()
        if vn29.NAMES[g.get(1, -2)] == "T021":
            pulses += 1
    return pulses


def main():
    p_t020 = run_rom_to_arm(cu4.GROW_CODE["T020"])
    p_t000 = run_rom_to_arm(cu4.GROW_CODE["T000"])
    assert p_t020 == 2 and p_t000 == 1, f"RTA-ROM-0 failed: T020={p_t020}, T000={p_t000}"
    print(f"RTA-ROM-0 on-grid ROM->arm port: T020={p_t020} pulses, T000={p_t000} pulse  ok")

    p_sev = run_rom_to_arm(cu4.GROW_CODE["T020"], sever_wire=True)
    assert p_sev == 0, f"RTA-ROM-1 severed wire still drove {p_sev} pulses"
    print("RTA-ROM-1 severed ROM->arm wire -> 0 pulses at arm port  ok")
    print("GATE ROM-TO-ARM: PASS (2 of 2)")


if __name__ == "__main__":
    main()
