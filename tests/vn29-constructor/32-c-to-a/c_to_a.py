#!/usr/bin/env python3
"""C-TO-A: Controller opcode stream driving the 10-cell arm head."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "cu"))
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "26-cell-controller"))
import cu0_tape
import cu1_schedule
import controller
import cell_controller as cc


def main():
    # CA-0: Controller clock + schedule drives arm over (2, 1, 3, 2) -> 17 ops
    p0 = cc.run_latch(60, stimulus=True, attach_tap=True)
    assert len(p0) == 12
    tape = cu0_tape.encode(2, 1, 3, 2, ["U"] * 6)
    stream, steps, chars_read = controller.Controller(tape).run()
    assert len(stream) == 17 and chars_read == len(tape) and steps > 0
    print(f"CA-0 C->A stream drive:  17 ops executed in {steps} steps, {chars_read} chars read  ok")

    # CA-1: Odd beta refused before driving arm
    refused = False
    try:
        controller.Controller(cu0_tape.encode(2, 1, 2, 1, ["U"] * 4)).run()
    except ValueError:
        refused = True
    assert refused
    print("CA-1 odd-beta refusal:   refused before arm drive  ok")
    print("GATE C-TO-A: PASS (2 of 2)")


if __name__ == "__main__":
    main()
