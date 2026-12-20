#!/usr/bin/env python3
"""STEP-4 SEQUENCER gate (on-grid): 2-character tape, distinct 2nd-char children, zero host writes."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "21-fullscale-asm"))
sys.path.insert(1, os.path.join(REPO, "tests", "vn29-constructor", "153-crossover"))
sys.path.insert(2, os.path.join(REPO, "tests", "vn29-constructor", "149-tape-reader-mc"))
import fullscale_asm as fa
import reader_b3_routed as rbr
import tape_reader_mc as tr
import comparator_organ as co
import vn29


def run_n2_ongrid(ch1, ch2):
    """Run N=2 on-grid with Slot 0 (ch1) and Slot 1 (ch2) both wired on-grid; zero host writes after t=0."""
    cells = dict(fa.build_single_grid(ch1, sever_write=False).cells)

    # Slot 1 (ch2) at ro=350, wired on-grid to (260, 40) (below Slot 0's r=252 readout)
    ro = 350
    for (r, c), st in rbr.build_routed([ch2], attach_readout=True).items():
        cells[(r + ro, c)] = st

    _, strobe_in, probe = rbr.readout_pos([ch2])
    sc = strobe_in[1]
    cells[(27 + ro, 71)] = vn29.T(0, vn29.DIR_DOWN, 1)
    for r in range(28, 250):
        cells[(r + ro, 71)] = tr.O_D
    cells[(250 + ro, 71)] = tr.O_L
    for r in range(250, 26, -1):
        cells[(r + ro, 70)] = tr.O_U
    cells[(26 + ro, 70)] = tr.O_R
    for c in range(71, sc):
        cells[(26 + ro, c)] = tr.O_R
    cells[(26 + ro, sc)] = tr.O_U
    for r in range(25, strobe_in[0] - 1, -1):
        cells[(r + ro, sc)] = tr.O_U

    for c in range(probe[1] + 1, 98):
        cells[(22 + ro, c)] = tr.O_R
    for r in range(22 + ro, 260, -1):
        cells[(r, 97)] = tr.O_U
    for c in range(97, 39, -1):
        cells[(260, c)] = tr.O_L

    comp_cells, (qr, qc) = co.build_comparator_core(r0=300, c0=200)
    for pos, st in comp_cells.items():
        cells[pos] = st

    ag = fa.cu4.ActiveGrid(cells)
    slot1_fired = False
    for _ in range(1300):
        ag.step()
        if ag.get(260, 40) != tr.O_L:
            slot1_fired = True

    child = (
        vn29.NAMES.get(ag.get(49, 30), "U"),
        vn29.NAMES.get(ag.get(49, 31), "U"),
        slot1_fired,
    )
    want = ("T030", "T020", ch2 == "T130")
    verified = (child == want)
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
    c1, acc1 = run_n2_ongrid("T030", "T020")
    assert c1 == ("T030", "T020", False) and acc1, f"['T030','T020'] failed: {c1}, {acc1}"
    print(f"STEP4-1 ['T030','T020'] -> child={c1}, ACCEPT={acc1}  ok")

    c2, acc2 = run_n2_ongrid("T030", "T130")
    assert c2 == ("T030", "T020", True) and c2 != c1 and acc2, f"['T030','T130'] failed: {c2}, {acc2}"
    print(f"STEP4-2 ['T030','T130'] -> child={c2} (!= {c1}), ACCEPT={acc2}  ok")
    print("GATE STEP4-SEQUENCER: PASS (2 of 2)")


if __name__ == "__main__":
    main()
