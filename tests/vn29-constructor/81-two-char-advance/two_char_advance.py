#!/usr/bin/env python3
"""TWO-CHAR-ADVANCE: 80-stopper-and-tail substrate, T010->T000 and 0->T010 constant over t=100..300."""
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


def run_char_settled(ch, enable=True):
    """Run `ch` on 80-stopper-and-tail substrate; return states at (-20,-6) over t=100..300."""
    cells = r2g.build(ch, fire=enable, blank_tape=False)
    cells[(-21, -6)] = S["T000"]
    ag = cu4.ActiveGrid(cells)
    win = []
    for t in range(1, 301):
        ag.step()
        if t >= 100:
            win.append(vn29.NAMES[ag.cells.get((-20, -6), S["U"])])
    return win


def main():
    w1 = run_char_settled("T010", enable=True)
    w2 = run_char_settled("0", enable=True)
    assert set(w1) == {"T000"}, f"TCA-0 char 1 failed: {set(w1)}"
    assert set(w2) == {"T010"}, f"TCA-0 char 2 failed: {set(w2)}"
    print("TCA-0 T010->T000 (const t=100..300), 0->T010 (const t=100..300)  ok")

    w_brk = run_char_settled("0", enable=False)
    # Checked at t=150 (idx 50) and t=300 (idx 200)
    assert w_brk[50] == "U" and w_brk[200] == "U" and set(w_brk) == {"U"}, f"TCA-1 break failed: {set(w_brk)}"
    print("TCA-1 cut ADVANCE: pos 2 stays U at t=150 and t=300  ok")
    print("GATE TWO-CHAR-ADVANCE: PASS (2 of 2)")


if __name__ == "__main__":
    main()
