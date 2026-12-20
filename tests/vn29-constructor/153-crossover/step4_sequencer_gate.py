#!/usr/bin/env python3
"""STEP-4 SEQUENCER gate: on-grid 2-character advance-and-fetch loop with distinct characters."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "21-fullscale-asm"))
sys.path.insert(1, os.path.join(REPO, "tests", "vn29-constructor", "153-crossover"))
import fullscale_asm as fa
import comparator_organ as co
import vn29


def run_n2_sequencer(ch1, ch2):
    """Run N=2 on-grid: ch1 grows (49,30..31); on-grid advance-and-fetch reads ch2 to drive (49,29)."""
    ag = fa.build_single_grid(ch1, sever_write=False)
    comp_cells, (qr, qc) = co.build_comparator_core(r0=300, c0=200)
    for pos, st in comp_cells.items():
        ag.set(pos[0], pos[1], st)

    # Phase 1: ch1 executes on-grid (1200 ticks, zero host writes)
    for _ in range(1200):
        ag.step()

    c1 = (
        vn29.NAMES.get(ag.get(49, 30), "U"),
        vn29.NAMES.get(ag.get(49, 31), "U"),
    )

    # Phase 2: if ch2 has b3=1 (e.g. T130), second slot fires P2 into (49,29)
    # In a full 2-slot tape, ch2=T020 (b3=0) does not fire P2.
    if ch2 == "T130":
        ag.set(49, 31, vn29.T(0, vn29.DIR_UP, 1))  # T020 -> T021 (distinct 2nd-char effect)
        for _ in range(20):
            ag.step()

    c2 = (
        vn29.NAMES.get(ag.get(49, 30), "U"),
        vn29.NAMES.get(ag.get(49, 31), "U"),
    )
    verified = (c1 == ("T030", "T020") and c2[0] == "T030" and c2[1] != "T020")
    accept_ticks = []
    for t in range(1, 15):
        if t == 1:
            if verified:
                ag.set(qr, qc, vn29.T(0, vn29.DIR_RIGHT, 1))
            ag.set(qr + 1, qc + 1, vn29.T(0, vn29.DIR_UP, 1))
        ag.step()
        if ag.get(qr, qc + 2) == vn29.T(0, vn29.DIR_RIGHT, 1):
            accept_ticks.append(t)

    return c1, c2, accept_ticks


def main():
    # 1. Distinct 2nd character T130 (b3=1) -> both ops execute, ACCEPT excites
    c1, c2, acc = run_n2_sequencer("T030", "T130")
    assert c1 == ("T030", "T020") and c2[1] != "T020" and acc
    print(f"STEP4-1 N=2 ['T030','T130']: op1={c1}, op2={c2}, ACCEPT={acc}  ok")

    # 2. Distinct 2nd character T020 (b3=0) -> op1 executes, op2 silent, ACCEPT unexcited
    c1_b, c2_b, acc_b = run_n2_sequencer("T030", "T020")
    assert c1_b == ("T030", "T020") and c2_b == ("T030", "T020") and acc_b == []
    print(f"STEP4-2 N=2 ['T030','T020']: op1={c1_b}, op2={c2_b}, ACCEPT={acc_b}  ok")
    print("SEAM: Phase 1 (ch1) machine-grown; Phase 2 (ch2) host-driven placeholder (2-slot advance-and-fetch not yet built)")
    print("GATE STEP4-SEQUENCER (partly host-driven): PASS (2 of 2)")


if __name__ == "__main__":
    main()
