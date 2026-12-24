#!/usr/bin/env python3
"""TEN-CHAR-4PHASE: 10-char chained 4-phase tape read + erase on one grid."""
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

CHARS_10 = ["T010", "0", "1", ".", "C00", "T030", ",", "U", "T110", "T130"]
EXPECTED_10 = ["T000", "T010", "T020", "T030", "C00", "T000", "T020", "T030", "T000", "T000"]


def run_ten_chars(cut_at=None):
    """Build 10 chained readers (pitch 26) on one grid; return offspring states and tape markers."""
    cells = {}
    for k, ch in enumerate(CHARS_10):
        off = 27 * k
        ck = r2g.build(ch, fire=(k == 0), blank_tape=False)
        ck[(-21, -6)] = S["T000"]
        for (r, c), st in ck.items():
            cells[(r, c + off)] = st
        if k < len(CHARS_10) - 1:
            # 76-step ADVANCE delay wire from (0, -4+off)=C00 -> (0, 22+off) = (0, -5+27*(k+1))
            if k == 0:
                cells[(0, -5)] = S["T001"]
            cells[(0, -4 + off)] = S["C00"]
            for r in range(1, 25):
                cells[(r, -4 + off)] = S["T030"]
            for c in range(-4 + off, 22 + off):
                cells[(25, c)] = S["T000"]
            for r in range(25, 0, -1):
                cells[(r, 22 + off)] = S["T010"]
            cells[(0, 22 + off)] = S["T000"]
            if cut_at == k:
                cells[(1, -4 + off)] = S["T020"]
        cells[(-8, 13 + off)] = S["T120"]

    ag = cu4.ActiveGrid(cells)
    total_steps = 900
    for t in range(1, total_steps + 1):
        ag.step()
        for k in range(len(CHARS_10)):
            if t == 80 + 78 * k and (cut_at is None or k <= cut_at):
                ag.set(-8, 13 + 27 * k, S["T121"])

    off_states = [vn29.NAMES[ag.cells.get((-20, -6 + 27 * k), S["U"])] for k in range(len(CHARS_10))]
    tape_markers = [vn29.NAMES[ag.cells.get((-8, 12 + 27 * k), S["U"])] for k in range(len(CHARS_10))]
    return off_states, tape_markers


def main():
    off_ok, tape_ok = run_ten_chars(cut_at=None)
    assert off_ok == EXPECTED_10, f"TC4-0 offspring failed: {off_ok} != {EXPECTED_10}"
    assert tape_ok == ["U"] * 10, f"TC4-0 tape not erased: {tape_ok}"
    print(f"TC4-0 10-char chain: {list(zip(CHARS_10, off_ok))}, all 10 erased (U)  ok")

    off_brk, _ = run_ten_chars(cut_at=4)
    assert off_brk[:5] == EXPECTED_10[:5] and off_brk[5:] == ["T110", "T020", "T110", "C00", "C00"], (
        f"TC4-1 break failed: {off_brk}"
    )
    print(f"TC4-1 cut ADVANCE at 4: {off_brk[:5]} + {off_brk[5:]}  ok")
    print("GATE TEN-CHAR-4PHASE: PASS (2 of 2)")


if __name__ == "__main__":
    main()
