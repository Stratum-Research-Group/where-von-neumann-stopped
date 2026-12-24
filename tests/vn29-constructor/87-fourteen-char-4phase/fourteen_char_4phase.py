#!/usr/bin/env python3
"""FOURTEEN-CHAR-4PHASE: all 14 characters chained on one grid (no adjacent equal map values)."""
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

# Ordered so no two adjacent characters share a map value:
CHARS_14 = ["T010", "0", "T030", "1", "T110", ".", "T130", ",", "C00", "U", "T000", "T020", "T100", "T120"]
EXPECTED_14 = ["T000", "T010", "T000", "T020", "T000", "T030", "T000", "T020", "C00", "T030", "T100", "T110", "T120", "T130"]
assert all(EXPECTED_14[i] != EXPECTED_14[i + 1] for i in range(13))


def run_fourteen_chars(cut_at=None):
    """Build 14 chained readers (pitch 27) on one grid; return offspring states and tape markers."""
    cells = {}
    for k, ch in enumerate(CHARS_14):
        off = 27 * k
        ck = r2g.build(ch, fire=(k == 0), blank_tape=False)
        ck[(-21, -6)] = S["T000"]
        for (r, c), st in ck.items():
            cells[(r, c + off)] = st
        if k < len(CHARS_14) - 1:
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
    for t in range(1, 1301):
        ag.step()
        for k in range(len(CHARS_14)):
            # Tail stop for the 4 bit-4-clear chars (k=10..13) + erase trigger
            t_stop = (68 if k < 13 else 67) + 78 * k
            if t == t_stop and CHARS_14[k] in ("T000", "T020", "T100", "T120") and (cut_at is None or k <= cut_at):
                ag.set(-19, -6 + 27 * k, S["T020"])
            if t == 80 + 78 * k and (cut_at is None or k <= cut_at):
                ag.set(-8, 13 + 27 * k, S["T121"])

    off_states = [vn29.NAMES[ag.cells.get((-20, -6 + 27 * k), S["U"])] for k in range(len(CHARS_14))]
    tape_markers = [vn29.NAMES[ag.cells.get((-8, 12 + 27 * k), S["U"])] for k in range(len(CHARS_14))]
    return off_states, tape_markers


def main():
    off_ok, tape_ok = run_fourteen_chars(cut_at=None)
    assert off_ok == EXPECTED_14, f"FC4-0 failed:\n  got: {off_ok}\n  exp: {EXPECTED_14}"
    assert tape_ok == ["U"] * 14, f"FC4-0 tape not erased: {tape_ok}"
    print(f"FC4-0 14-char chain: {list(zip(CHARS_14, off_ok))}, all 14 erased (U)  ok")

    off_brk, _ = run_fourteen_chars(cut_at=7)
    assert off_brk[:8] == EXPECTED_14[:8] and off_brk[8:] != EXPECTED_14[8:], f"FC4-1 break failed: {off_brk}"
    print(f"FC4-1 cut ADVANCE at 7 (after 8th char): {off_brk[:8]} + {off_brk[8:]}  ok")
    print("GATE FOURTEEN-CHAR-4PHASE: PASS (2 of 2)")


if __name__ == "__main__":
    main()
