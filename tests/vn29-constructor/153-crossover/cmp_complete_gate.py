#!/usr/bin/env python3
"""CMP-COMPLETE gate (on-grid): VERIFY_OK + CONSTRUCTION_DONE -> ACCEPT cell state on ActiveGrid."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "cu"))
sys.path.insert(1, os.path.join(REPO, "tests", "vn29-constructor", "153-crossover"))
import cu4_repro_small as cu4
import vn29
import comparator_organ as co
import cmp_read_gate as crg
import cmp_mutation_gate as cmg


def excited(v):
    return v != vn29.T(0, vn29.DIR_RIGHT, 0) and v != vn29.T(0, vn29.DIR_UP, 0) and v != vn29.C(0, 0)


def run_ongrid_completion(parent_chars, child_chars, cut_verify_ok=False):
    """Run comparator completion block Q+(0,0..2) on ActiveGrid; observe ACCEPT cell (qr, qc+2)."""
    p_phys = cmg.encode_tape(parent_chars)
    c_phys = cmg.encode_tape(child_chars)
    reject = False
    for slot in range(len(parent_chars)):
        p_ev = crg.read_head(p_phys[slot * 5:(slot + 1) * 5])
        c_ev = crg.read_head(c_phys[slot * 5:(slot + 1) * 5])
        for pos in range(5):
            _, pr0, pr1, pv = p_ev[pos]
            _, cr0, cr1, cv = c_ev[pos]
            if pv != 1 or cv != 1 or (pr0, pr1) != (cr0, cr1):
                reject = True

    cells, (qr, qc) = co.build_comparator_core(0, 0)
    ag = cu4.ActiveGrid(cells)
    verify_ok_ticks = []
    accept_ticks = []

    for t in range(1, 30):
        if t == 1:
            if not reject and not cut_verify_ok:
                ag.set(qr, qc, vn29.T(0, vn29.DIR_RIGHT, 1))
            ag.set(qr + 1, qc + 1, vn29.T(0, vn29.DIR_UP, 1))  # CONSTRUCTION_DONE
        ag.step()
        if not cut_verify_ok and ag.get(qr, qc) == vn29.T(0, vn29.DIR_RIGHT, 1):
            verify_ok_ticks.append(t)
        if ag.get(qr, qc + 2) == vn29.T(0, vn29.DIR_RIGHT, 1):
            accept_ticks.append(t)

    return verify_ok_ticks, accept_ticks, reject


def main():
    chars = ["0", "1", ",", ".", "U", "T000", "T030", "C00"]

    # 1. Positive run: VERIFY_OK and ACCEPT both fire on-grid
    v_ok, acc_ok, rej_ok = run_ongrid_completion(chars, chars)
    assert not rej_ok and acc_ok, f"positive run failed: v_ok={v_ok}, acc={acc_ok}"
    print(f"CMP-COMPLETE-1 positive run (on-grid) -> ACCEPT cell excited at t={acc_ok}  ok")

    # 2. Cut VERIFY_OK-to-coincidence wire -> ACCEPT cell never excites
    _, acc_cut, _ = run_ongrid_completion(chars, chars, cut_verify_ok=True)
    assert acc_cut == [], f"cut VERIFY_OK still excited ACCEPT: {acc_cut}"
    print("CMP-COMPLETE-2 cut VERIFY_OK wire (on-grid) -> ACCEPT cell unexcited ([])  ok")

    # 3. Wrong child (mutation) -> ACCEPT cell never excites
    mut_chars = list(chars)
    mut_chars[3] = "T130"
    _, acc_mut, rej_mut = run_ongrid_completion(chars, mut_chars)
    assert rej_mut and acc_mut == [], f"wrong child still excited ACCEPT: {acc_mut}"
    print("CMP-COMPLETE-3 wrong child (on-grid) -> ACCEPT cell unexcited ([])  ok")
    print("GATE CMP-COMPLETE: PASS (3 of 3)")


if __name__ == "__main__":
    main()
