"""Constructing arm, second transcription: the horizontal advance of Figure 45 (p. 366).

Figure 45 prints two frames of the same 3x2 block:

  (a) starting with      A1 special-right, B1 special-right, C1 U
                         A2 ordinary-right, B2 ordinary-up,   C2 U
                         ports: s (left of A1), s'/o (left of A2), o' (below B2)
  (b) into s or s' produces
                         A1 special-right, B1 special-right, C1 special-down
                         A2 ordinary-right, B2 ordinary-left
                         same ports

The figure says a stimulus into s or s' produces (b) from (a).  It does not say how
many steps, and it does not say whether one stimulus is enough or a sequence is
needed.  This script tries one stimulus: an excited special transmission cell placed
immediately left of A1, pointing right at it, which is what the s port is drawn as.

The outcome is reported either way.  If the block reaches (b), that is a validation of
the advance.  If it does not, the trajectory is printed and the figure's "produces" is
recorded as needing a stimulus sequence that the figure alone does not give.

Run: python3 arm2.py
"""
import sys
sys.path.insert(0, "/downloads/vn/code")
from vn29 import *

R, UP, L, DN = 0, 1, 2, 3
COL = {"A": 0, "B": 1, "C": 2}

FRAME_A = {"A1": T(1, R, 0), "B1": T(1, R, 0), "C1": U,
           "A2": T(0, R, 0), "B2": T(0, UP, 0), "C2": U}
FRAME_B = {"A1": T(1, R, 0), "B1": T(1, R, 0), "C1": T(1, DN, 0),
           "A2": T(0, R, 0), "B2": T(0, L, 0), "C2": U}

def build(inject=True):
    cells = {}
    for k, v in FRAME_A.items():
        if v != U:
            cells[(int(k[1]) - 1, COL[k[0]])] = v
    if inject:
        cells[(0, -1)] = T(1, R, 1)          # the s port, one excited special pulse
    return Grid(cells)

def show(g):
    out = []
    for r in (0, 1):
        out.append(" ".join("%-4s" % NAMES[g.get(r, c)] for c in range(3)))
    return " | ".join(out)

def matches(g, frame):
    return all(g.get(int(k[1]) - 1, COL[k[0]]) == v for k, v in frame.items())

def main():
    print("Figure 45, frame (a) transcribed, then one special stimulus into s")
    print("t   A1 B1 C1 | A2 B2 C2")
    g = build()
    hit = None
    for t in range(13):
        print("%-3d %s%s" % (t, show(g), "   <- frame (b) reached" if matches(g, FRAME_B) else ""))
        if matches(g, FRAME_B) and hit is None:
            hit = t
        g.step()
    print()
    if hit is not None:
        print("frame (b) reached at step %d: the advance is reproduced." % hit)
    else:
        print("frame (b) NOT reached by a single stimulus into s.")
        print("The figure gives the start and the end but not the stimulus sequence")
        print("between them; the ports s', o and o' are not exercised here.")
    print()
    print("control: same block with no stimulus, 13 steps")
    g2 = build(inject=False)
    for t in range(13):
        g2.step()
    print("  unchanged from frame (a): %s" % matches(g2, FRAME_A))

if __name__ == "__main__":
    main()
