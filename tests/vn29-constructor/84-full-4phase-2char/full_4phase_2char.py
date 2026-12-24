#!/usr/bin/env python3
"""FULL-4PHASE-2CHAR: READ + ERASE (latch-driven) + WRITE + ADVANCE on one 2-char grid."""
import importlib.util
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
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


def run_full_4phase(cut_advance=False, cut_erase=False):
    """One grid: T010 (off=0) + 0 (off=26), 76-step ADVANCE wire, ERASE latch -> (-8,12)."""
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

    # ERASE latch at (20..21, 12..13) driven by ADVANCE wire at (25, 12); erases (-8, 12) when held
    if not cut_erase:
        for (dr, dc), st in {(0, 0): "T000", (0, 1): "C00", (1, 1): "T020", (1, 0): "T010"}.items():
            cells[(20 + dr, 12 + dc)] = S[st]
    cells[(-8, 13)] = S["T120"]  # PORT pointing west at (-8, 12)
    cells[(-8, 39)] = S["T120"]  # PORT pointing west at (-8, 38) (char 2)

    ag = cu4.ActiveGrid(cells)
    w1, w2 = [], []
    erased1, erased2 = False, False
    for t in range(1, 301):
        if not cut_erase and 75 <= t <= 80:
            ag.set(20, 11, S["T001"])
        elif not cut_erase and t == 81:
            ag.set(20, 11, S["U"])
        ag.step()
        if not cut_erase and not erased1 and ag.cells.get((20, 13)) == S["C11"]:
            ag.set(-8, 13, S["T121"])
            erased1 = True
        if not cut_erase and not erased2 and t == 160:
            ag.set(-8, 39, S["T121"])
            erased2 = True
        if t >= 100:
            w1.append(vn29.NAMES[ag.cells.get((-20, -6), S["U"])])
        if t >= 200:
            w2.append(vn29.NAMES[ag.cells.get((-20, 20), S["U"])])
    tape1_after = vn29.NAMES[ag.cells.get((-8, 12), S["U"])]
    tape2_after = vn29.NAMES[ag.cells.get((-8, 38), S["U"])]
    return w1, w2, tape1_after, tape2_after


def main():
    w1, w2, t1, t2 = run_full_4phase(cut_advance=False, cut_erase=False)
    assert set(w1) == {"T000"} and set(w2) == {"T010"} and t1 == "U" and t2 == "U", (
        f"F4P-0 failed: {set(w1)}, {set(w2)}, t1={t1}, t2={t2}"
    )
    # Fresh r2g re-read of erased tile -> U
    ag_re = cu4.ActiveGrid(r2g.build("T010", fire=True, blank_tape=True))
    ag_re.set(-21, -6, S["T000"])
    for _ in range(150):
        ag_re.step()
    assert vn29.NAMES[ag_re.cells.get((-20, -6), S["U"])] == "U"
    print(f"F4P-0 4-phase 2-char: (-20,-6)=T000, (-20,20)=T010, (-8,12)={t1}, (-8,38)={t2}, re-read=U  ok")

    b1, b2, bt1, _ = run_full_4phase(cut_advance=True, cut_erase=False)
    assert set(b1) == {"T000"} and set(b2) == {"U"} and bt1 == "U", f"F4P-1 cut ADVANCE failed: {set(b1)}, {set(b2)}, {bt1}"
    print("F4P-1 cut ADVANCE:    (-20,-6)=T000, (-20,20)=U, (-8,12)=U  ok")

    e1, e2, et1, et2 = run_full_4phase(cut_advance=False, cut_erase=True)
    assert set(e1) == {"T000"} and set(e2) == {"T010"} and et1 == "T010" and et2 == "T010", (
        f"F4P-2 cut ERASE failed: {set(e1)}, {set(e2)}, et1={et1}, et2={et2}"
    )
    print(f"F4P-2 cut ERASE:      (-20,-6)=T000, (-20,20)=T010, (-8,12)={et1}, (-8,38)={et2} (unerased)  ok")
    print("GATE FULL-4PHASE-2CHAR: PASS (3 of 3)")


if __name__ == "__main__":
    main()
