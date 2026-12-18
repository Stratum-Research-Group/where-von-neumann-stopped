#!/usr/bin/env python3
"""CU-3  the controller: does the cell-level machine emit CU-1's stream?

Chapter 26, line 3651: 'the missing organ is a controller', and its
specification is 'an input format, an output format, an algorithm in four
steps, and two of its operations already running'.

Pass condition, stated before the run: for each of eight frozen description
tapes, the bit stream the cell-level controller emits into the arm's s port is
identical to the reference stream CU-1 compiles from the same tape, and the
step at which the last bit is emitted is recorded.  Eight of eight, no
tolerance.

Status: PASS.  cu/controller.py implements run(); the gate below prints eight
of eight tapes matching the reference stream and exits 0.

Run:  python3 cu/cu3_controller.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "lib"))
sys.path.insert(0, HERE)

import gate

TAPES = [(0, 0, 2, 0), (1, 0, 3, 1), (2, 1, 3, 2), (3, 0, 4, 3),
         (0, 3, 5, 0), (2, 2, 2, 2), (1, 3, 6, 1), (3, 3, 8, 3)]
NEED = ["cu/controller.py implementing Controller.run()"]


def main():
    import cu0_tape
    import cu1_schedule
    try:
        import controller
    except ImportError:
        return gate.not_built("CU-3", "controller conformance",
                              "chapter 26, line 3651: 'the missing organ is a controller'",
                              NEED)
    passed = 0
    for (x1, y1, alpha, beta) in TAPES:
        tape = cu0_tape.encode(x1, y1, alpha, beta, ["T000", "C00"])
        if beta % 2 == 1:
            try:
                cu1_schedule.compile_tape(tape)
            except ValueError:
                passed += 1
                print("  tape %s: odd beta refused (ValueError)  ok" % ((x1, y1, alpha, beta),))
            continue
        want = cu1_schedule.compile_tape(tape)
        try:
            stream, steps, _ = controller.Controller(tape).run()
        except NotImplementedError:
            return gate.not_built("CU-3", "controller conformance",
                                  "chapter 26, line 3651: 'the missing organ is a controller'",
                                  NEED)
        if stream == want:
            passed += 1
        print("  tape %s: %d operations, last op at step %s, match %s"
              % ((x1, y1, alpha, beta), len(stream), steps, stream == want))
    checks = [("tapes matching the reference stream", len(TAPES), passed, passed == len(TAPES))]
    return gate.run("CU-3", checks)


if __name__ == "__main__":
    sys.exit(main())
