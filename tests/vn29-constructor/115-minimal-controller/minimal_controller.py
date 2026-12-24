#!/usr/bin/env python3
"""MINIMAL-CONTROLLER: 1-bit clock + demux -> erase then write with nothing in Python."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
import vn29

S = {v: k for k, v in vn29.NAMES.items()}


def run_minimal_controller(enable_demux=True):
    g = vn29.Grid()
    # Clock pulse at (0, -1) -> demux split at (0, 0) = C00:
    #   north (-1, 0) -> erase target (-2, 0) = T010
    #   east  (0, 1)  -> write target (0, 3) = U (via (0, 2) = T000)
    g.set(0, 0, S["C00"])
    if enable_demux:
        g.set(-1, 0, S["T010"])
        g.set(0, 1, S["T000"])
        g.set(0, 2, S["T000"])
    g.set(0, -1, S["T001"])

    erase_step = write_step = None
    for step in range(1, 15):
        g.step()
        if erase_step is None and g.get(-2, 0) != S["U"]:
            erase_step = step
        if write_step is None and g.get(0, 3) != S["U"]:
            write_step = step
    return erase_step, write_step


def main():
    e0, w0 = run_minimal_controller(enable_demux=True)
    assert e0 is not None and w0 is not None and e0 < w0, f"MC-0 failed: erase={e0}, write={w0}"
    print(f"MC-0 1-bit clock+demux -> erase at step {e0}, write at step {w0} (erase < write)  ok")

    e1, w1 = run_minimal_controller(enable_demux=False)
    assert e1 is None and w1 is None, f"MC-1 disabled demux fired: erase={e1}, write={w1}"
    print("MC-1 disabled demux -> erase=None, write=None  ok")
    print("GATE MINIMAL-CONTROLLER: PASS (2 of 2)")


if __name__ == "__main__":
    main()
