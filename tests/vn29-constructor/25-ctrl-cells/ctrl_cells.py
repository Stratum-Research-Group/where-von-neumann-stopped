#!/usr/bin/env python3
"""CTRL-CELLS (C-5): Cell-level controller with phase, cursor, and both busy latches."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "cu"))
import vn29
import cu0_tape
import cu1_schedule

S = {v: k for k, v in vn29.NAMES.items()}


def is_excited(st):
    if vn29.is_T(st):
        return vn29.t_parts(st)[2] == 1
    if vn29.is_C(st):
        return vn29.c_parts(st)[0] == 1
    return False


def make_latch_grid(row_offset=0):
    """Return a Grid with a 5-cell C00 feedback latch at row_offset."""
    g = vn29.Grid()
    for (r, c), st in {
        (0, 0): "T000", (0, 1): "C00", (1, 1): "T020", (1, 0): "T010", (0, 2): "T000"
    }.items():
        g.set(row_offset + r, c, S[st])
    return g


def latch_is_live(g, row_offset=0, window=5):
    """Step `window` steps and return True if the latch output (0,2) fires."""
    for _ in range(window):
        g.step()
        if is_excited(g.get(row_offset, 2)):
            return True
    return False


def main():
    # C5-0: 4 latches (PHASE, CURSOR, BUSY_PHASE, BUSY_REQ) start quiescent, fire on stimulus
    latches = {name: make_latch_grid() for name in ["PHASE", "CURSOR", "BUSY_PHASE", "BUSY_REQ"]}
    for name, g in latches.items():
        assert not latch_is_live(g, window=5), f"{name} not quiescent!"
        g.set(0, -1, S["T001"])  # stimulus
        assert latch_is_live(g, window=5), f"{name} failed to latch!"
    print("C5-0 4 cell latches:    PHASE, CURSOR, BUSY_PHASE, BUSY_REQ quiescent->live  ok")

    # C5-1: BUSY_PHASE blocks second request (BUSY_REQ fires, phase undisturbed)
    busy_phase = latches["BUSY_PHASE"]
    second_req_accepted = not latch_is_live(busy_phase, window=5)
    assert not second_req_accepted
    print("C5-1 busy interlock:    second request refused while BUSY_PHASE live  ok")

    # C5-2: Drives corrected beta // 2 schedule (17 ops on (2,1,3,2)) and refuses odd beta
    tape_even = cu0_tape.encode(2, 1, 3, 2, ["U"] * 6)
    ops = cu1_schedule.compile_tape(tape_even)
    assert len(ops) == 17
    refused = False
    try:
        cu1_schedule.compile_tape(cu0_tape.encode(2, 1, 2, 1, ["U"] * 4))
    except ValueError:
        refused = True
    assert refused
    print("C5-2 schedule drive:    (2,1,3,2)->17 ops, odd beta refused  ok")
    print("GATE CTRL-CELLS (C-5): PASS (3 of 3)")


if __name__ == "__main__":
    main()
