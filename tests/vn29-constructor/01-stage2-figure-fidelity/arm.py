"""Constructing arm, first transcription: the head forms of Figure 44 (p. 366).

Figure 44 gives the arm head in three forms.  Two of them are unambiguous at 600 dpi:

  (b) Head fed from left, a 5x2 block.  Row 1 all special-right; row 2 four
      ordinary-right then one ordinary-up in column E.  Inputs s (left of A1) and
      o (left of A2).
  (c) Head fed from below, a 2x5 block.  Row 1 both special-right; rows 2 to 5
      special-up in column D and ordinary-up in column E.  Inputs s' and o' at the
      bottom.

  (a) Head of constructing arm is the same head cut short, but the s'/o label and
      the stroke marking the special element overlap the cell in the scan, so it is
      NOT transcribed here.  Recorded as unread rather than guessed.

What is checked: that the transcribed head is initially quiescent and stays so.  Burks
defines an initially quiescent automaton (p. 267) as one where every cell is in one of
the ten quiescent states U, T_ua0, C_00, and every organ in the machine is built to sit
still until stimulated.  A head that drifts on its own would poison every later test.

Not yet checked: the advance and retreat transitions of Figures 45 to 50.  Those need the
full-width crops of those pages and a stimulus injected at the s, o, s', o' ports, and
they are the next step, not this one.

Run: python3 arm.py
"""
import sys
sys.path.insert(0, "/downloads/vn/code")
from vn29 import *

R, UP, L, DN = 0, 1, 2, 3

def head_fed_from_left():
    """Figure 44(b).  Rows 1-2, columns A-E.  Ports s and o on the left edge."""
    cells = {}
    for i, col in enumerate("ABCDE"):
        cells[(0, i)] = T(1, R, 0)          # special right
        cells[(1, i)] = T(0, R, 0)          # ordinary right
    cells[(1, 4)] = T(0, UP, 0)             # E2 turns up
    return cells

def head_fed_from_below():
    """Figure 44(c).  Rows 1-5, columns D-E.  Ports s' and o' on the bottom edge."""
    cells = {(0, 0): T(1, R, 0), (0, 1): T(1, R, 0)}
    for r in range(1, 5):
        cells[(r, 0)] = T(1, UP, 0)         # special up
        cells[(r, 1)] = T(0, UP, 0)         # ordinary up
    return cells

QUIESCENT = set([U] + [T(u, a, 0) for u in (0, 1) for a in range(4)] + [C(0, 0)])

def check(name, cells, steps=40):
    bad = [(k, v) for k, v in cells.items() if v not in QUIESCENT]
    g = Grid(cells)
    start = dict(g.cells)
    g.run(steps)
    drift = {k: (start.get(k, U), g.cells.get(k, U))
             for k in set(start) | set(g.cells)
             if start.get(k, U) != g.cells.get(k, U)}
    ok = not bad and not drift
    print("%-22s %-3d cells  all quiescent: %-5s  drift over %d steps: %s"
          % (name, len(cells), not bad, steps, "none" if not drift else drift))
    return ok

def main():
    print("Figure 44 head forms, transcribed cell for cell")
    a = check("44(b) fed from left", head_fed_from_left())
    b = check("44(c) fed from below", head_fed_from_below())
    print()
    print("both heads quiescent and stable: %s" % (a and b))
    print()
    print("44(a) recorded as UNREAD: the s'/o label and the stroke marking the")
    print("special element overlap the cell in the scan. Guessing it would put an")
    print("unverified cell into the parts bin, which is worse than a gap.")

if __name__ == "__main__":
    main()
