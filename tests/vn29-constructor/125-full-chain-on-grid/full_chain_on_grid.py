#!/usr/bin/env python3
"""FULL-CHAIN-ON-GRID: tape(pos, char) -> proved ROM-14 -> CA wire -> arm tip at pos (0 Python after t=0)."""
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


def run_full_chain(x1, ch, sever_wire=False):
    # Proved ROM-14 placed at row -10..-9, feeding down to arm O_PORT at (1, x1 - 1)
    g, n, span = rom_14.build_rom_grid(cu4.GROW_CODE[ch])
    # Shift ROM grid to row -10 so it sits cleanly above the arm at (0..1, x1..x1+1)
    g_full = vn29.Grid()
    for (r, c), v in g.cells.items():
        g_full.set(r - 10, c, v)

    # Route ROM output (-9, -1) south to (1, -1), then east to O_PORT at (1, x1 - 1)
    g_full.set(-9, -1, S["T030"])
    for r in range(-8, 1):
        g_full.set(r, -1, S["T030"])
    if not sever_wire:
        for c in range(-1, x1):
            g_full.set(1, c, S["T000"])
    # Place arm origin_tip at (0..1, x1..x1+1)
    g_full.set(0, x1, cu4.SR)
    g_full.set(0, x1 + 1, cu4.SR)
    g_full.set(1, x1, cu4.OR)
    g_full.set(1, x1 + 1, cu4.OU)

    init_tip = {(0, x1): cu4.SR, (0, x1 + 1): cu4.SR, (1, x1): cu4.OR, (1, x1 + 1): cu4.OU}
    for _ in range(3 * span + 30):
        g_full.step()
    final_tip = {k: g_full.get(*k) for k in init_tip}
    return final_tip, init_tip


def main():
    f0, i0 = run_full_chain(x1=0, ch="T020")
    assert f0 != i0, "FC-0 arm tip at x1=0 did not transition"
    print(f"FC-0 x1=0, T020 -> arm tip transitioned at x1=0  ok")

    f1, i1 = run_full_chain(x1=2, ch="T020")
    assert f1 != i1, "FC-1 arm tip at x1=2 did not transition"
    print(f"FC-1 x1=2, T020 -> arm tip transitioned at x1=2  ok")

    f2, _ = run_full_chain(x1=0, ch="T020", sever_wire=True)
    assert f2 != f0, f"FC-2 severed wire matched driven arm: {f2}"
    print("FC-2 severed ROM->arm wire -> arm tip differs from driven arm  ok")
    print("GATE FULL-CHAIN-ON-GRID: PASS (3 of 3)")


if __name__ == "__main__":
    main()
