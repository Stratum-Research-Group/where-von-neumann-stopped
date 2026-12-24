#!/usr/bin/env python3
"""CLOCK-BUS-175: 1 root pulse -> 175 taps at pitch 26 firing at predicted steps 4 + 27*k."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
import vn29

S = {v: k for k, v in vn29.NAMES.items()}
N_TAPS = 175
PITCH = 26
PREDICTED = [4 + 27 * k for k in range(N_TAPS)]


def run_bus_175(sever_col=None):
    g = vn29.Grid()
    tap_cols = {k * PITCH for k in range(N_TAPS)}
    max_col = (N_TAPS - 1) * PITCH
    for c in range(max_col + 1):
        if c == sever_col:
            continue
        if c in tap_cols:
            g.set(0, c, S["C00"])
            g.set(-1, c, S["T010"])
            g.set(-2, c, S["T010"])
        else:
            g.set(0, c, S["T000"])
    g.set(0, -1, S["T001"])  # single root pulse

    targets = [(-2, k * PITCH) for k in range(N_TAPS)]
    fired = [None] * N_TAPS
    t011 = S["T011"]
    for step in range(1, PREDICTED[-1] + 5):
        g.step()
        for k, pos in enumerate(targets):
            if fired[k] is None and g.get(*pos) == t011:
                fired[k] = step
    return fired


def main():
    f0 = run_bus_175()
    assert f0 == PREDICTED, f"CB175-0 mismatch: first diff at {[i for i,(a,b) in enumerate(zip(f0, PREDICTED)) if a != b][:5]}"
    print(f"CB175-0 1 root pulse -> 175/175 taps fired at predicted steps (4..{PREDICTED[-1]})  ok")

    sever_col = 87 * PITCH + 13
    f1 = run_bus_175(sever_col=sever_col)
    assert f1[:88] == PREDICTED[:88], "CB175-1 upstream taps altered"
    assert all(x is None for x in f1[88:]), "CB175-1 downstream taps fired after midpoint sever"
    print(f"CB175-1 midpoint sever (col {sever_col}) -> taps 0..87 exact, 88..174=None  ok")
    print("GATE CLOCK-BUS-175: PASS (2 of 2)")


if __name__ == "__main__":
    main()
