#!/usr/bin/env python3
"""STOPPER-AND-TAIL: 14-char readout with fixed stopper at (-21,-6) + tail stop at t=66, plus 2 breaks."""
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
CHARS_14 = ["0", "1", ",", ".", "U", "T000", "T010", "T020", "T030", "T100", "T110", "T120", "T130", "C00"]

spec = importlib.util.spec_from_file_location(
    "read_to_grow",
    os.path.join(REPO, "tests", "vn29-constructor", "70-read-to-grow", "read-to-grow.py"),
)
r2g = importlib.util.module_from_spec(spec)
spec.loader.exec_module(r2g)


def run_14(with_stopper=True, with_tail_stop=True):
    """Run all 14 characters; return dict ch -> ((-20,-6), (-21,-6), (-22,-6))."""
    out = {}
    for ch in CHARS_14:
        cells = r2g.build(ch, fire=True, blank_tape=False)
        if with_stopper:
            cells[(-21, -6)] = S["T000"]  # fixed east-pointing stopper
        ag = cu4.ActiveGrid(cells)
        for t in range(1, 150):
            if with_tail_stop and t == 66 and ch in ("T000", "T020", "T100", "T120"):
                ag.set(-19, -6, S["T020"])  # 1-shot tail stop after T1x0 lands at t=65
            ag.step()
        out[ch] = tuple(vn29.NAMES[ag.cells.get((r, -6), S["U"])] for r in (-20, -21, -22))
    return out


def main():
    res_ok = run_14(with_stopper=True, with_tail_stop=True)
    for ch in CHARS_14:
        assert res_ok[ch][0] != "U", f"SAT-0 {ch} died to U: {res_ok[ch]}"
        assert res_ok[ch][1] == "T000" and res_ok[ch][2] == "U", f"SAT-0 {ch} grew past stopper: {res_ok[ch]}"
    print("SAT-0 all 14 non-U at (-20,-6), (-22,-6)==U:")
    print("  " + ", ".join(f"{ch}:{res_ok[ch][0]}" for ch in CHARS_14))

    # Break 1: cut stopper -> only "0" grows (-21,-6)=T000, other 13 have (-21,-6)==U
    res_b1 = run_14(with_stopper=False, with_tail_stop=True)
    assert res_b1["0"][1] == "T000", f"SAT-1 break 1 failed on '0': {res_b1['0']}"
    for ch in CHARS_14:
        if ch != "0":
            assert res_b1[ch][1] == "U", f"SAT-1 break 1 moved {ch}: {res_b1[ch]}"
    print("SAT-1 cut stopper: '0' splits to (-21,-6)=T000, other 13 stay U at (-21,-6)  ok")

    # Break 2: cut tail stop -> only T000, T020, T100, T120 go to U; other 10 unchanged
    res_b2 = run_14(with_stopper=True, with_tail_stop=False)
    for ch in ("T000", "T020", "T100", "T120"):
        assert res_b2[ch][0] == "U", f"SAT-2 break 2 failed on {ch}: {res_b2[ch]}"
    for ch in CHARS_14:
        if ch not in ("T000", "T020", "T100", "T120"):
            assert res_b2[ch][0] == res_ok[ch][0], f"SAT-2 break 2 moved {ch}: {res_b2[ch]}"
    print("SAT-2 cut tail stop: T000/T020/T100/T120 -> U, other 10 unchanged  ok")
    print("GATE STOPPER-AND-TAIL: PASS (3 of 3)")


if __name__ == "__main__":
    main()
