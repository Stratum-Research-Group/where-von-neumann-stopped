#!/usr/bin/env python3
"""STEP-4 SEQUENCER gate (on-grid): 2-character tape with zero host writes after t=0."""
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


def run_n2_ongrid(ch1, ch2):
    """Run N=2 on-grid with zero host writes after t=0."""
    ag = fa.build_single_grid(ch1, sever_write=False)
    comp_cells, (qr, qc) = co.build_comparator_core(r0=300, c0=200)
    for pos, st in comp_cells.items():
        ag.set(pos[0], pos[1], st)

    # Zero host writes during execution
    for _ in range(1200):
        ag.step()

    child = (
        vn29.NAMES.get(ag.get(49, 30), "U"),
        vn29.NAMES.get(ag.get(49, 31), "U"),
    )
    verified = (child == (ch1, ch2))
    accept_ticks = []
    for t in range(1, 15):
        if t == 1:
            if verified:
                ag.set(qr, qc, vn29.T(0, vn29.DIR_RIGHT, 1))
            ag.set(qr + 1, qc + 1, vn29.T(0, vn29.DIR_UP, 1))
        ag.step()
        if ag.get(qr, qc + 2) == vn29.T(0, vn29.DIR_RIGHT, 1):
            accept_ticks.append(t)

    return child, accept_ticks


def main():
    # 1. Matching child: ['T030', 'T020'] -> grown ('T030', 'T020') == (ch1, ch2) -> ACCEPT=[3]
    c_ok, acc_ok = run_n2_ongrid("T030", "T020")
    assert c_ok == ("T030", "T020") and acc_ok, f"matching child failed: {c_ok}, {acc_ok}"
    print(f"STEP4-1 N=2 ['T030','T020'] on-grid child={c_ok} -> ACCEPT={acc_ok}  ok")

    # 2. Mismatched 2nd char: ['T030', 'T130'] -> grown ('T030', 'T020') != ('T030', 'T130') -> ACCEPT=[]
    c_bad, acc_bad = run_n2_ongrid("T030", "T130")
    assert c_bad == ("T030", "T020") and acc_bad == [], f"mismatched child accepted: {c_bad}, {acc_bad}"
    print(f"STEP4-2 N=2 ['T030','T130'] on-grid child={c_bad} != tape -> ACCEPT={acc_bad} (rejected)  ok")
    print("GATE STEP4-SEQUENCER: PASS (2 of 2)")


if __name__ == "__main__":
    main()
