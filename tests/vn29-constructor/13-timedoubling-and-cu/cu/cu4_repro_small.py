#!/usr/bin/env python3
"""CU-4  reproduction, small: offspring tape equal to parent tape.

Chapter 26, lines 3657-3661, the pass condition: 'offspring tape cell-for-cell
equal to the parent description tape, no tolerance, the step recorded,
reproduction by one command.'

This is the same condition at the smallest size that exercises the whole loop:
a secondary automaton of one 2 by 2 block, a description tape of x1, y1, alpha,
beta = 0, 0, 2, 0 with one X character, and the constructor run until the
offspring's tape is complete.  It proves the controller reads, computes and
writes; it does not prove the full machine.

Status: NOT BUILT.  It depends on CU-3 (the controller) and on an assembly,
neither of which exists.

Run:  python3 cu/cu4_repro_small.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "lib"))
sys.path.insert(0, HERE)

import gate


def main():
    return gate.not_built("CU-4", "reproduction, small (one 2x2 secondary automaton)",
                         "chapter 26, lines 3657-3661: 'offspring tape cell-for-cell equal "
                         "to the parent description tape, no tolerance, the step recorded'",
                         ["cu/controller.py (CU-3) passing",
                          "an assembled constructor: the arm operations CU-3 drives, placed "
                          "at cell level and wired to the tape reader"])


if __name__ == "__main__":
    sys.exit(main())
