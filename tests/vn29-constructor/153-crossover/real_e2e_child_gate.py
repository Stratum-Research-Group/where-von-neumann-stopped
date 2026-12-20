#!/usr/bin/env python3
"""REAL-E2E-CHILD gate: zero host placements after t=0, real wire-cut & tape-corruption controls."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "21-fullscale-asm"))
import fullscale_asm as fa
import vn29


def run_real(ch, sever_write=False, steps=1200):
    ag = fa.build_single_grid(ch, sever_write=sever_write)
    assert vn29.NAMES.get(ag.get(49, 30), "U") == "U", "target (49,30) not empty at t=0"
    assert vn29.NAMES.get(ag.get(49, 31), "U") == "U", "target (49,31) not empty at t=0"
    for _ in range(steps):
        ag.step()
    return (
        vn29.NAMES.get(ag.get(49, 30), "U"),
        vn29.NAMES.get(ag.get(49, 31), "U"),
    )


def main():
    # 1. Intact T030: child cells grown on-grid with zero host writes after t=0
    s_ok = run_real("T030", sever_write=False)
    assert s_ok == ("T030", "T020"), f"intact T030 failed: {s_ok}"
    print(f"REAL-E2E-1 intact T030 (zero host writes after t=0) -> (49,30..31)={s_ok}  ok")

    # 2. Real wire cut (sever_write=True) -> nothing written
    s_cut = run_real("T030", sever_write=True)
    assert s_cut == ("U", "U"), f"wire-cut control failed: {s_cut}"
    print(f"REAL-E2E-2 real wire cut (sever_write=True) -> (49,30..31)={s_cut}  ok")

    # 3. Tape corruption (T020, b3=0) -> nothing written
    s_corrupt = run_real("T020", sever_write=False)
    assert s_corrupt == ("U", "U"), f"tape-corruption control failed: {s_corrupt}"
    print(f"REAL-E2E-3 tape corruption (T020, b3=0) -> (49,30..31)={s_corrupt}  ok")
    print("GATE REAL-E2E-CHILD: PASS (3 of 3)")


if __name__ == "__main__":
    main()
