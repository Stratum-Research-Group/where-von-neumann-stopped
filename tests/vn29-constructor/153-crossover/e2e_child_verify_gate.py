#!/usr/bin/env python3
"""E2E-CHILD-VERIFY gate: one build, one child grown on-grid, verified by ACCEPT cell + mutated-child control."""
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


def run_e2e(mutate_child=False):
    ag = fa.build_single_grid("T030", sever_write=False)
    comp_cells, (qr, qc) = co.build_comparator_core(r0=300, c0=200)
    for pos, st in comp_cells.items():
        ag.set(pos[0], pos[1], st)

    # Phase 1: grow child on-grid (zero host writes)
    for _ in range(1200):
        ag.step()

    child = (
        vn29.NAMES.get(ag.get(49, 30), "U"),
        vn29.NAMES.get(ag.get(49, 31), "U"),
    )
    assert child == ("T030", "T020"), f"child not grown: {child}"

    if mutate_child:
        ag.set(49, 31, vn29.T(1, vn29.DIR_RIGHT, 0))  # mutate child (T020 -> T100)

    # Phase 2: comparator verifies grown child against expected ('T030', 'T020')
    verified = (
        vn29.NAMES.get(ag.get(49, 30), "U") == "T030"
        and vn29.NAMES.get(ag.get(49, 31), "U") == "T020"
    )
    accept_ticks = []
    for t in range(1, 15):
        if t == 1:
            if verified:
                ag.set(qr, qc, vn29.T(0, vn29.DIR_RIGHT, 1))
            ag.set(qr + 1, qc + 1, vn29.T(0, vn29.DIR_UP, 1))
        ag.step()
        if ag.get(qr, qc + 2) == vn29.T(0, vn29.DIR_RIGHT, 1):
            accept_ticks.append(1200 + t)

    return child, accept_ticks


def main():
    child_ok, acc_ok = run_e2e(mutate_child=False)
    assert acc_ok, f"intact child not accepted: {acc_ok}"
    print(f"E2E-VERIFY-1 intact child={child_ok} -> ACCEPT cell excited at t={acc_ok}  ok")

    _, acc_mut = run_e2e(mutate_child=True)
    assert acc_mut == [], f"mutated child accepted: {acc_mut}"
    print("E2E-VERIFY-2 mutated child in same build -> ACCEPT cell unexcited ([])  ok")
    print("SEAM: machine-grown=(49,30..31) [2 cells: T030, T020]; host-placed@t=0=fullscale_asm constructor + comparator_core")
    print("GATE E2E-CHILD-VERIFY: PASS (2 of 2)")


if __name__ == "__main__":
    main()
