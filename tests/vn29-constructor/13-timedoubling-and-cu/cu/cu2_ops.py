#!/usr/bin/env python3
"""CU-2  the two arm operations the paper gives at cell level, driven.

Chapter 24's table of the five operations CU must emit, and the section that
follows it: the horizontal advance is the one reproduced.  The printed
stimulus sequence is 11101101110000 into s or s' (p.274), and chapter 24,
lines 3476-3481, gives what each sub-sequence does and at which step:

  1110   C1 goes U, S-eps, S-1, S-11, T130, which is special-down      3 to 6
  1101   C2 goes U, S-eps, S-1, S-10, T120, which is special-left      8 to 11
  1      B2 goes from special-up to U                                13
  10000  B2 goes U, S-eps, S-0, S-00, S-000, T000, ordinary-right     14 to 18

and the final block is A1 T100, B1 T100, C1 T130, A2 T000, B2 T000, C2 T120
(chapter 24, line 3483).

Chapter 24, lines 3459-3461: the two head forms of Fig. 44(b) and 44(c) are
stable, every cell in a quiescent state, forty steps, no drift.

What it proves: the 29-state engine and the arm transcription in this package
reproduce the paper's own step numbers for the one operation it records as
reproduced, and the head forms sit still.

Run:  python3 cu/cu2_ops.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "lib"))

import gate
from vn29 import (C, Grid, NAMES, S_0, S_00, S_000, S_1, S_10, S_11, S_EPS,
                  T, U, DIR_DOWN, DIR_LEFT, DIR_RIGHT, DIR_UP)

COL = {"A": 0, "B": 1, "C": 2}
SEQ = "11101101110000"
FRAME_A = {"A1": T(1, DIR_RIGHT, 0), "B1": T(1, DIR_RIGHT, 0), "C1": U,
           "A2": T(0, DIR_RIGHT, 0), "B2": T(0, DIR_UP, 0), "C2": U}
FINAL = {"A1": T(1, DIR_RIGHT, 0), "B1": T(1, DIR_RIGHT, 0), "C1": T(1, DIR_DOWN, 0),
         "A2": T(0, DIR_RIGHT, 0), "B2": T(0, DIR_RIGHT, 0), "C2": T(1, DIR_LEFT, 0)}
TRACE = [("C1", 3, S_EPS), ("C1", 4, S_1), ("C1", 5, S_11), ("C1", 6, T(1, DIR_DOWN, 0)),
         ("C2", 8, S_EPS), ("C2", 9, S_1), ("C2", 10, S_10), ("C2", 11, T(1, DIR_LEFT, 0)),
         ("B2", 13, U),
         ("B2", 14, S_EPS), ("B2", 15, S_0), ("B2", 16, S_00), ("B2", 17, S_000),
         ("B2", 18, T(0, DIR_RIGHT, 0))]

QUIESCENT = set([U] + [T(u, a, 0) for u in (0, 1) for a in range(4)] + [C(0, 0)])


def head_left():
    cells = {}
    for i in range(5):
        cells[(0, i)] = T(1, DIR_RIGHT, 0)
        cells[(1, i)] = T(0, DIR_RIGHT, 0)
    cells[(1, 4)] = T(0, DIR_UP, 0)
    return cells


def head_below():
    cells = {(0, 0): T(1, DIR_RIGHT, 0), (0, 1): T(1, DIR_RIGHT, 0)}
    for r in range(1, 5):
        cells[(r, 0)] = T(1, DIR_UP, 0)
        cells[(r, 1)] = T(0, DIR_UP, 0)
    return cells


def build():
    cells = {}
    for k, v in FRAME_A.items():
        if v != U:
            cells[(int(k[1]) - 1, COL[k[0]])] = v
    cells[(0, -1)] = T(1, DIR_RIGHT, 0)
    return Grid(cells)


def main():
    gate.header("CU-2", "the arm operations the paper prints, driven",
                "chapter 24, lines 3476-3483 (the p.274 sequence and its step numbers) "
                "and lines 3459-3461 (the head forms stable over forty steps)")
    g = build()
    seen = {}
    for t, bit in enumerate(SEQ + "000000"):
        g.set(0, -1, T(1, DIR_RIGHT, 1) if bit == "1" else T(1, DIR_RIGHT, 0))
        seen[t] = dict(g.cells)
        g.step()
    bad = 0
    for cell, step, want in TRACE:
        got = seen[step].get((int(cell[1]) - 1, COL[cell[0]]), U)
        if got != want:
            bad += 1
            print("  MISMATCH %s at step %d: paper says %s, run says %s"
                  % (cell, step, NAMES[want], NAMES[got]))
    final_bad = 0
    last = dict(g.cells)
    for k, want in FINAL.items():
        got = last.get((int(k[1]) - 1, COL[k[0]]), U)
        if got != want:
            final_bad += 1
            print("  MISMATCH final block %s: paper says %s, run says %s"
                  % (k, NAMES[want], NAMES[got]))
    drift = 0
    for name, cells in (("44(b)", head_left()), ("44(c)", head_below())):
        gg = Grid(cells)
        start = dict(gg.cells)
        gg.run(40)
        if gg.cells != start:
            drift += 1
            print("  DRIFT in head %s" % name)
        if any(v not in QUIESCENT for v in cells.values()):
            drift += 1
            print("  head %s is not entirely quiescent" % name)
    checks = [("state checks at the paper's steps", len(TRACE), len(TRACE) - bad, bad == 0),
              ("final block cells matching chapter 24", len(FINAL), len(FINAL) - final_bad, final_bad == 0),
              ("head forms quiescent and stable over 40 steps", 2, 2 - drift, drift == 0)]
    return gate.run("CU-2", checks,
                    "The drive is forced at the s port, one bit per step, which is how the "
                    "paper's own harness drives an organ in isolation (chapter 24, lines 3486-3487).")


if __name__ == "__main__":
    sys.exit(main())
