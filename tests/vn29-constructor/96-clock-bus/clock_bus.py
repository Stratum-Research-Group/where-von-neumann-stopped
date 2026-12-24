#!/usr/bin/env python3
"""CLOCK-BUS: 1 root pulse -> ordered delivery to 3 quiescent tiles, with severed-bus control."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
import vn29

S = {v: k for k, v in vn29.NAMES.items()}
TARGETS = [(-2, 0), (-2, 6), (-2, 12)]


def build_bus(sever_col=None, extra_seg2=0):
    g = vn29.Grid()
    # Spine along row 0 from col 0 to col 12 + extra_seg2; branch north at cols 0, 6, 12 + extra_seg2
    t2_col = 12 + extra_seg2
    for c in range(t2_col + 1):
        if c == sever_col:
            continue
        if c in (0, 6, t2_col):
            g.set(0, c, S["C00"])  # split east + north (C00 adds 1 step: 6 cols + 1 = 7 steps/seg)
            g.set(-1, c, S["T010"])
            g.set(-2, c, S["T010"])
        else:
            g.set(0, c, S["T000"])
    return g, [(-2, 0), (-2, 6), (-2, t2_col)]


def run_bus(sever_col=None, extra_seg2=0, steps=35):
    g, targets = build_bus(sever_col=sever_col, extra_seg2=extra_seg2)
    g.set(0, -1, S["T001"])  # single root pulse
    fired = {t: None for t in targets}
    for step in range(1, steps + 1):
        g.step()
        for t in targets:
            if fired[t] is None and vn29.NAMES[g.get(*t)] == "T011":
                fired[t] = step
    return [fired[t] for t in targets]


def main():
    # BUS-0: 1 root pulse -> all 3 targets fire in strict order
    times = run_bus()
    assert all(x is not None for x in times), f"BUS-0 missed target: {times}"
    assert times[0] < times[1] < times[2], f"BUS-0 out of order: {times}"
    print(f"BUS-0 1 root pulse -> 3 tiles fired in order at steps {times}  ok")

    # BUS-1: sever spine at col 3 -> tile 0 fires, tiles 1 and 2 never fire
    f1 = run_bus(sever_col=3)
    assert f1[0] == times[0], f"BUS-1 tile 0 changed: {f1[0]}"
    assert f1[1] is None and f1[2] is None, f"BUS-1 downstream fired: {f1}"
    print(f"BUS-1 severed spine at col 3 -> tile 0 at {f1[0]}, tiles 1..2=None  ok")

    # BUS-2: insert 7-cell delay in segment to tile 3 -> predicted step 25 (18 + 7)
    f2 = run_bus(extra_seg2=7)
    assert f2 == [4, 11, 25], f"BUS-2 expected [4, 11, 25], got {f2}"
    print(f"BUS-2 +7 cells in segment 2 -> fired at {f2} (predicted 25)  ok")
    print("GATE CLOCK-BUS: PASS (3 of 3)")


if __name__ == "__main__":
    main()
