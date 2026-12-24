#!/usr/bin/env python3
"""CTRL1-ARM-LABELS: Measure and label the 6 arm opcodes from cu1_schedule."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "cu"))
import cu0_tape
import cu1_schedule

OPS = [
    cu1_schedule.H_ADV,
    cu1_schedule.V_ADV,
    cu1_schedule.H_RET_GD,
    cu1_schedule.V_RET,
    cu1_schedule.INJECT,
    cu1_schedule.H_RET_UU,
]


def main():
    t = cu0_tape.encode(2, 1, 3, 2, ["U"] * 6)
    stream = cu1_schedule.compile_tape(t)
    counts = {op: stream.count(op) for op in OPS}
    assert sum(counts.values()) == 17 and all(counts[op] >= 1 for op in OPS)
    print(f"CL-0 6 arm opcodes in (2,1,3,2): {counts} (17 total, MEASURED)  ok")
    print("GATE CTRL1-ARM-LABELS: PASS (1 of 1)")


if __name__ == "__main__":
    main()
