#!/usr/bin/env python3
"""CLOCK-BUS: 1 root pulse -> ordered delivery to 3 quiescent tiles, with severed-bus control."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    "/home/akarta/Projects/0.WiP/Where Von Neumann Stopped, A Visit Flips the Cell",
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
import vn29

S = {v: k for k, v in vn29.NAMES.items()}
TARGETS = [(-2, 0), (-2, 6), (-2, 12)]


def build_bus(sever_col=None):
    g = vn29.Grid()
    # Spine along row 0 from col 0 to col 12; branch north at cols 0, 6, 12
    for c in range(13):
        if c == sever_col:
            continue
        if c in (0, 6, 12):
            g.set(0, c, S["C00"])  # split east + north
            g.set(-1, c, S["T010"])
            g.set(-2, c, S["T010"])
        else:
            g.set(0, c, S["T000"])
    return g


def run_bus(sever_col=None, steps=30):
    g = build_bus(sever_col=sever_col)
    g.set(0, -1, S["T001"])  # single root pulse
    fired = {t: None for t in TARGETS}
    for step in range(1, steps + 1):
        g.step()
        for t in TARGETS:
            if fired[t] is None and vn29.NAMES[g.get(*t)] == "T011":
                fired[t] = step
    return fired


def main():
    # BUS-0: 1 root pulse -> all 3 targets fire in strict order
    f0 = run_bus()
    times = [f0[t] for t in TARGETS]
    assert all(x is not None for x in times), f"BUS-0 missed target: {f0}"
    assert times[0] < times[1] < times[2], f"BUS-0 out of order: {times}"
    print(f"BUS-0 1 root pulse -> 3 tiles fired in order at steps {times}  ok")

    # BUS-1: sever spine at col 3 -> tile 0 fires, tiles 1 and 2 never fire
    f1 = run_bus(sever_col=3)
    assert f1[TARGETS[0]] == times[0], f"BUS-1 tile 0 changed: {f1[TARGETS[0]]}"
    assert f1[TARGETS[1]] is None and f1[TARGETS[2]] is None, f"BUS-1 downstream fired: {f1}"
    print(f"BUS-1 severed spine at col 3 -> tile 0 at {f1[TARGETS[0]]}, tiles 1..2=None  ok")
    print("GATE CLOCK-BUS: PASS (2 of 2)")


if __name__ == "__main__":
    main()
