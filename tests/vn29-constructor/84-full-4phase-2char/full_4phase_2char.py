#!/usr/bin/env python3
"""FULL-4PHASE-2CHAR: READ + ERASE + WRITE + ADVANCE on one 2-char tape grid, 0 Python writes after t=0."""
import importlib.util
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    "/home/akarta/Projects/0.WiP/Where Von Neumann Stopped, A Visit Flips the Cell",
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "cu"))
import vn29
import cu4_repro_small as cu4

S = {v: k for k, v in vn29.NAMES.items()}

spec = importlib.util.spec_from_file_location(
    "read_to_grow",
    os.path.join(REPO, "tests", "vn29-constructor", "70-read-to-grow", "read-to-grow.py"),
)
r2g = importlib.util.module_from_spec(spec)
spec.loader.exec_module(r2g)


def run_full_4phase(cut_advance=False):
    """One grid: T010 (off=0) + 0 (off=26), 76-step ADVANCE wire, ERASE organ on (-8,6), 0 Python writes."""
    c1 = r2g.build("T010", fire=True, blank_tape=False)
    c1[(-21, -6)] = S["T000"]

    c2 = r2g.build("0", fire=False, blank_tape=False)
    c2[(-21, -6)] = S["T000"]

    cells = dict(c1)
    for (r, c), st in c2.items():
        cells[(r, c + 26)] = st

    # ADVANCE 76-step delay wire from (0,-4)=C00 -> (0,22)
    cells[(0, -5)] = S["T001"]
    cells[(0, -4)] = S["C00"]
    for r in range(1, 25):
        cells[(r, -4)] = S["T030"]
    for c in range(-4, 22):
        cells[(25, c)] = S["T000"]
    for r in range(25, 0, -1):
        cells[(r, 22)] = S["T010"]
    cells[(0, 22)] = S["T000"]
    if cut_advance:
        cells[(1, -4)] = S["T020"]

    # ERASE organ on char 1's eastmost tape cell (-8, 12): (-8, 13)=T120 (PORT) -> (-8, 12)=T010
    # Driven by an 80-cell T120 delay chain along row -8 (cols 13..92), outside row -9/-7!
    # Wait: char 2 is shifted by +26, so char 2's row -8 starts at col 26. Put erase chain at row -6 (cols 14..93) -> (-7,13) -> (-8,13)?
    # Even simpler: (-8, 13)=T120, (-7, 13)=T110 (north into (-8,13)), (-7, 14..21)=T120 (stops before col 22!)
    # That's only 8 cells—use 78 cells going NORTH at col 13? No, (-9, 13) is clear (rail ends at (-9, 12))!
    # So col 13 is completely clear from row -8 up to row -22!
    for r in range(-8, -23, -1):
        cells[(r, 13)] = S["T130"]  # south to (-8, 13)
    cells[(-8, 13)] = S["T120"]     # PORT pointing west at (-8, 12)
    for c in range(14, 79):
        cells[(-22, c)] = S["T120"] # west to (-22, 13)
    cells[(-22, 13)] = S["T130"]
    cells[(-22, 79)] = S["T121"]    # t=0 start of erase timer (lands at (-8, 12) at t~81)

    ag = cu4.ActiveGrid(cells)
    w1, w2 = [], []
    for t in range(1, 301):
        ag.step()
        if t >= 100:
            w1.append(vn29.NAMES[ag.cells.get((-20, -6), S["U"])])
        if t >= 200:
            w2.append(vn29.NAMES[ag.cells.get((-20, 20), S["U"])])
    tape1_after = vn29.NAMES[ag.cells.get((-8, 12), S["U"])]
    return w1, w2, tape1_after


def main():
    w1, w2, t1 = run_full_4phase(cut_advance=False)
    assert set(w1) == {"T000"}, f"F4P-0 char 1 failed: {set(w1)}"
    assert set(w2) == {"T010"}, f"F4P-0 char 2 failed: {set(w2)}"
    assert t1 == "U", f"F4P-0 char 1 tape not erased: {t1}"
    print(f"F4P-0 4-phase 2-char: (-20,-6)=T000, (-20,20)=T010, (-8,12)={t1} (erased)  ok")

    b1, b2, _ = run_full_4phase(cut_advance=True)
    assert set(b1) == {"T000"} and set(b2) == {"U"}, f"F4P-1 break failed: {set(b1)}, {set(b2)}"
    print("F4P-1 cut ADVANCE:    (-20,-6)=T000, (-20,20)=U  ok")
    print("GATE FULL-4PHASE-2CHAR: PASS (2 of 2)")


if __name__ == "__main__":
    main()
