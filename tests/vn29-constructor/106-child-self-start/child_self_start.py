#!/usr/bin/env python3
"""CHILD-SELF-START: child's bus takes its root pulse from its own readout (no parent injection)."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
import vn29

S = {v: k for k, v in vn29.NAMES.items()}


def run_child_self_start(sever_readout=False):
    g = vn29.Grid()
    # Child's own readout at (-2, -2) -> (-2, -1) -> (-1, -1) -> (0, -1) -> child's bus root (0, 0)
    g.set(-2, -2, S["T000"])
    if not sever_readout:
        g.set(-2, -1, S["T030"])
    g.set(-1, -1, S["T030"])
    g.set(0, -1, S["T000"])

    # Child's 3-tile bus on row 0 (cols 0, 6, 12)
    for c in range(13):
        if c in (0, 6, 12):
            g.set(0, c, S["C00"])
            g.set(-1, c, S["T010"])
            g.set(-2, c, S["T010"])
        else:
            g.set(0, c, S["T000"])

    # Only the child's own readout (-2, -3) fires; nothing injected into child's bus (0, -1)
    g.set(-2, -3, S["T001"])
    targets = [(-2, 0), (-2, 6), (-2, 12)]
    fired = [None, None, None]
    for step in range(1, 35):
        g.step()
        for k, pos in enumerate(targets):
            if fired[k] is None and g.get(*pos) == S["T011"]:
                fired[k] = step
    return fired


def main():
    f0 = run_child_self_start(sever_readout=False)
    assert all(x is not None for x in f0) and f0[0] < f0[1] < f0[2], f"CSS-0 failed: {f0}"
    print(f"CSS-0 child bus self-started from own readout at steps {f0}  ok")

    f1 = run_child_self_start(sever_readout=True)
    assert all(x is None for x in f1), f"CSS-1 severed readout still fired: {f1}"
    print("CSS-1 severed readout->child-bus -> all child tiles silent  ok")
    print("GATE CHILD-SELF-START: PASS (2 of 2)")


if __name__ == "__main__":
    main()
