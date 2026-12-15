#!/usr/bin/env python3
"""CU-0  the description tape, at the book's own specification.

Chapter 18, lines 2174-2181: the alphabet is fourteen characters -- zero, one,
comma, period and the ten values of X_ij -- four binary digits each, the
all-zero sequence avoided, a fifth bit added for marking, so each character is
five successive cells.  p.281 names the marker as t0, the first of the five
bits.  x1, y1, alpha and beta are stored in unary, x1 as x1 + 1 copies of the
character for one.  The layout is period, x1, y1, alpha, beta, X's, period.

The paper's own numbers for the worked example: x1, y1, alpha, beta = 2, 1, 3, 2
with X sequence T000, C00 is 20 characters and 100 cells, and a round trip over
25,600 tapes -- all four parameters from 0 to 3, every pair of X characters --
reads back with none wrong.

What it proves: the codec is the book's tape, and the two numbers the paper
prints for it come out the same here.

Run:  python3 cu/cu0_tape.py
"""
import itertools
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "lib"))

import gate

# The fourteen characters.  The four named ones, then the ten values of X_ij,
# which are the ten quiescent states of the 29-state rule: chapter 24 quotes
# Burks' definition of an initially quiescent automaton as one where every cell
# is in one of the ten quiescent states U, T_ua0, C_00.  The tape describes an
# initially quiescent automaton, so those ten are exactly its X alphabet.
X_CHARS = ["U", "T000", "T010", "T020", "T030", "T100", "T110", "T120", "T130", "C00"]
ALPHABET = ["0", "1", ",", "."] + X_CHARS
# 4-bit code per character, 1..14.  The paper states that each character is
# four binary digits with the all-zero sequence avoided and does NOT print which
# code is which character (that table is Burks p.280).  This assignment is the
# package's; the round trip below is invariant to it, so the gate tests the
# codec and not Burks' table.
CODE = {ch: i + 1 for i, ch in enumerate(ALPHABET)}
DECODE = {v: k for k, v in CODE.items()}


def encode_char(ch):
    v = CODE[ch]
    assert 1 <= v <= 14
    bits = [(v >> 3) & 1, (v >> 2) & 1, (v >> 1) & 1, v & 1]
    return [1] + bits                      # t0 marker first, then four bits


def decode_char(cells):
    assert len(cells) == 5
    if cells[0] != 1:
        raise ValueError("marker bit not first")
    v = (cells[1] << 3) | (cells[2] << 2) | (cells[3] << 1) | cells[4]
    if v == 0:
        raise ValueError("all-zero four-bit field")
    return DECODE[v]


def encode(x1, y1, alpha, beta, xs):
    """Tape characters, in the book's layout."""
    chars = ["."]
    for n in (x1, y1, alpha, beta):
        chars += ["1"] * (n + 1)
        chars.append(",")
    chars += list(xs)
    chars.append(".")
    return chars


def decode(chars):
    if chars[0] != "." or chars[-1] != ".":
        raise ValueError("tape does not start and end with a period")
    body = chars[1:-1]
    fields = []
    tally = 0
    i = 0
    while i < len(body):
        ch = body[i]
        if ch == "1":
            tally += 1
            i += 1
        elif ch == ",":
            fields.append(tally)
            tally = 0
            i += 1
        else:
            break
    if len(fields) != 4:
        raise ValueError("expected four tallies, found %d" % len(fields))
    xs = body[i:]
    if any(ch not in X_CHARS for ch in xs):
        raise ValueError("non-X character inside the X sequence")
    # x1 + 1 ones means x1 = tally - 1
    return tuple(n - 1 for n in fields) + (xs,)


def main():
    gate.header("CU-0", "the description tape at the book's specification",
                "chapter 18, lines 2174-2181: fourteen characters, five cells each, "
                "marker first, x1+1 unary copies, layout period, x1, y1, alpha, beta, "
                "X's, period")
    # the worked example
    chars = encode(2, 1, 3, 2, ["T000", "C00"])
    cells = []
    for ch in chars:
        cells += encode_char(ch)
    back = decode(chars)
    example_ok = back == (2, 1, 3, 2, ["T000", "C00"])
    print("  worked example: %d characters, %d cells, reads back %s"
          % (len(chars), len(cells), back[:4]))

    # 25,600 tapes: 256 parameter tuples x 100 ordered pairs of X characters
    wrong = 0
    n = 0
    for params in itertools.product(range(4), repeat=4):
        for pair in itertools.product(X_CHARS, repeat=2):
            n += 1
            ch = encode(params[0], params[1], params[2], params[3], list(pair))
            if decode(ch) != params + (list(pair),):
                wrong += 1
    print("  round trip: %d tapes, %d wrong" % (n, wrong))

    # structure: five cells per character, marker first, no all-zero field
    struct_bad = 0
    for ch in ALPHABET:
        c = encode_char(ch)
        if len(c) != 5 or c[0] != 1 or not any(c[1:]):
            struct_bad += 1
    checks = [("worked example: characters", 20, len(chars), len(chars) == 20),
              ("worked example: cells", 100, len(cells), len(cells) == 100),
              ("worked example reads back exactly", True, example_ok, example_ok),
              ("round-trip tapes", 25600, n, n == 25600),
              ("round-trip tapes wrong", 0, wrong, wrong == 0),
              ("characters malformed (5 cells, marker first, non-zero field)", 0, struct_bad, struct_bad == 0)]
    return gate.run("CU-0", checks,
                    "The 20 characters are the paper's number and they fix the layout: "
                    "four tallies of x1+1 = 3, 2, 4, 3 ones plus a period at each end and "
                    "the two X characters is 16, so the four commas are required by the "
                    "paper's own count of 20.")


if __name__ == "__main__":
    sys.exit(main())
