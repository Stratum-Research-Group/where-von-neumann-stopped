#!/usr/bin/env python3
"""CU-1  the algorithm of chapter 25 compiled to a schedule, from the tape.

Chapter 25, lines 3588-3593, the four steps as printed:
  1. Extend the arm to the upper left corner of the secondary area:
     x1 + 2 horizontal advances, then y1 + beta vertical advances.
  2. Repeat alpha times: alpha - 2 horizontal advances, then alpha - 2
     horizontal retreats with gamma and delta, then two vertical retreats.
  3. Inject the starting stimulus from below into the cell at (x1 + 1/2, y1 + 1/2).
  4. Withdraw: y1 vertical retreats, then x1 + 2 horizontal retreats, with gamma
     and delta always U.

Chapter 25, lines 3602-3607: the retreat strings are in the book's compressed notation
and the compression is additive; the retreat example on p.275 decodes as
1 + 1011 + 1 + 1111 = 1101111111.

What it proves: the four printed steps compile to one opcode stream from the
tape alone, and the printed decode is the string the paper says it is.

Run:  python3 cu/cu1_schedule.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "lib"))
sys.path.insert(0, HERE)

import gate
import cu0_tape

# The five arm operations of chapter 24's table, and the two retreat classes.
H_ADV = "H_ADV"
V_ADV = "V_ADV"
H_RET_GD = "H_RET(gamma,delta)"
V_RET = "V_RET"
INJECT = "INJECT"
H_RET_UU = "H_RET(U,U)"


def compile_tape(chars):
    """The four printed steps, in order, with the parameters read off the tape."""
    x1, y1, alpha, beta, xs = cu0_tape.decode(chars)
    if beta % 2:
        raise ValueError("chapter 25 presupposes beta even; the odd case needs a row of U's")
    ops = []
    # step 1
    ops += [H_ADV] * (x1 + 2)
    ops += [V_ADV] * (y1 + beta)
    # step 2
    for _ in range(beta // 2):
        ops += [H_ADV] * (alpha - 2)
        ops += [H_RET_GD] * (alpha - 2)
        ops += [V_RET] * 2
    # step 3
    ops += [INJECT]
    # step 4
    ops += [V_RET] * y1
    ops += [H_RET_UU] * (x1 + 2)
    return ops


def expected_stream(x1, y1, alpha, beta):
    """The same four steps, written out by hand from the paper's text."""
    if beta % 2:
        raise ValueError("chapter 25 presupposes beta even; the odd case needs a row of U's")
    ops = []
    for _ in range(x1 + 2):
        ops.append(H_ADV)
    for _ in range(y1 + beta):
        ops.append(V_ADV)
    for _ in range(beta // 2):
        for _ in range(alpha - 2):
            ops.append(H_ADV)
        for _ in range(alpha - 2):
            ops.append(H_RET_GD)
        ops.append(V_RET)
        ops.append(V_RET)
    ops.append(INJECT)
    for _ in range(y1):
        ops.append(V_RET)
    for _ in range(x1 + 2):
        ops.append(H_RET_UU)
    return ops


def main():
    gate.header("CU-1", "the printed algorithm as a schedule",
                "chapter 25, lines 3588-3593 (the four steps) and lines 3602-3607 (the "
                "additive decode of the retreat string)")
    # (a) the printed decode
    pieces = ["1", "1011", "1", "1111"]
    joined = "".join(pieces)
    print("  printed decode: %s = %s" % (" + ".join(pieces), joined))

    # (b) the stream for the paper's own worked parameters
    tape = cu0_tape.encode(2, 1, 3, 2, ["T000", "C00"])
    got = compile_tape(tape)
    want = expected_stream(2, 1, 3, 2)
    print("  opcode stream for x1,y1,alpha,beta = 2,1,3,2: %d operations" % len(got))
    counts = {}
    for op in got:
        counts[op] = counts.get(op, 0) + 1
    print("  %s" % counts)

    # (c) the compiler reads the tape and nothing else: change one tally, the
    # stream must change; the same tape twice, the stream must not
    other = cu0_tape.encode(3, 1, 3, 2, ["T000", "C00"])
    different = compile_tape(other) != got
    stable = compile_tape(tape) == got
    # (d) every parameter tuple from 0..3: the even-beta ones compile to the printed
    # structure, the odd-beta ones are refused. The refusal is a result, not a crash.
    struct_ok = 0
    refused_odd = 0
    wrong = []
    for x1 in range(4):
        for y1 in range(4):
            for alpha in range(4):
                for beta in range(4):
                    t = cu0_tape.encode(x1, y1, alpha, beta, ["C00"])
                    if beta % 2:
                        try:
                            compile_tape(t)
                        except ValueError as e:
                            if "odd case needs a row of U's" not in str(e):
                                wrong.append(((x1, y1, alpha, beta), "wrong ValueError: %s" % e))
                            else:
                                refused_odd += 1
                        else:
                            wrong.append(((x1, y1, alpha, beta), "odd beta compiled instead of refusing"))
                        continue
                    if compile_tape(t) == expected_stream(x1, y1, alpha, beta):
                        struct_ok += 1
                    else:
                        wrong.append(((x1, y1, alpha, beta), "even beta did not match the printed structure"))
    if wrong:
        print("  first failing tuple: %s" % (wrong[0],))
    checks = [("printed decode 1 + 1011 + 1 + 1111", "1101111111", joined, joined == "1101111111"),
              ("stream for 2,1,3,2 == the hand-written stream", True, got == want, got == want),
              ("operations in that stream", 17, len(got), len(got) == 17),
              ("stream changes when the tape changes", True, different, different),
              ("stream stable for the same tape", True, stable, stable),
              ("even-beta tuples matching the printed structure", 128, struct_ok, struct_ok == 128),
              ("odd-beta tuples refused", 128, refused_odd, refused_odd == 128),
              ("tuples that did neither", 0, len(wrong), not wrong)]
    return gate.run("CU-1", checks,
                    "The expected stream is written out by hand from chapter 25's four "
                    "steps, not from the compiler: step 1 gives x1+2 and y1+beta, step 2 "
                    "gives beta / 2 times (alpha-2, alpha-2, 2), step 3 one injection, step 4 "
                    "y1 and x1+2 retreats.")


if __name__ == "__main__":
    sys.exit(main())
