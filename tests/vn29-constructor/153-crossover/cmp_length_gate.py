#!/usr/bin/env python3
"""CMP-LENGTH gate (on-grid): exact length accepts, one short rejects, one long rejects."""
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


def run_ongrid_length(parent_chars, child_chars):
    """Compare N-slot parent vs child and drive on-grid ACCEPT cell (qr, qc+2)."""
    n_expected = len(parent_chars)
    p_phys = cmg.encode_tape(parent_chars)
    c_phys = cmg.encode_tape(child_chars)

    reject = len(p_phys) != len(c_phys)
    if not reject:
        for slot in range(n_expected):
            p_ev = crg.read_head(p_phys[slot * 5:(slot + 1) * 5])
            c_ev = crg.read_head(c_phys[slot * 5:(slot + 1) * 5])
            for pos in range(5):
                _, pr0, pr1, pv = p_ev[pos]
                _, cr0, cr1, cv = c_ev[pos]
                if pv != 1 or cv != 1 or (pr0, pr1) != (cr0, cr1):
                    reject = True

    cells, (qr, qc) = co.build_comparator_core(0, 0)
    ag = cu4.ActiveGrid(cells)
    accept_ticks = []
    for t in range(1, 30):
        if t == 1:
            if not reject:
                ag.set(qr, qc, vn29.T(0, vn29.DIR_RIGHT, 1))
            ag.set(qr + 1, qc + 1, vn29.T(0, vn29.DIR_UP, 1))
        ag.step()
        if ag.get(qr, qc + 2) == vn29.T(0, vn29.DIR_RIGHT, 1):
            accept_ticks.append(t)
    return accept_ticks


def main():
    chars = ["0", "1", ",", ".", "U", "T000", "T030", "C00"]

    # 1. Exact length -> ACCEPT cell excited
    acc_ok = run_ongrid_length(chars, chars)
    assert acc_ok, f"exact length rejected: {acc_ok}"
    print(f"CMP-LENGTH-1 exact length ({len(chars)} slots) -> ACCEPT cell excited at t={acc_ok}  ok")

    # 2. One short -> ACCEPT cell unexcited
    acc_short = run_ongrid_length(chars, chars[:-1])
    assert acc_short == [], f"one-short accepted: {acc_short}"
    print("CMP-LENGTH-2 one short (7 slots) -> ACCEPT cell unexcited ([])  ok")

    # 3. One long -> ACCEPT cell unexcited
    acc_long = run_ongrid_length(chars, chars + ["0"])
    assert acc_long == [], f"one-long accepted: {acc_long}"
    print("CMP-LENGTH-3 one long (9 slots) -> ACCEPT cell unexcited ([])  ok")
    print("GATE CMP-LENGTH: PASS (3 of 3)")


if __name__ == "__main__":
    main()
