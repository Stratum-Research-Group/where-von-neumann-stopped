"""Fig. 46 vertical advance: the two strings are STAGES of one operation, not alternatives.

Why this is forced by the printed data, before any run:

  Frame (c) shows A2, B2, B3 as ordinary-up.  String (c) is "U, special-right, U,
  special-right", i.e. 1 1011 1 1011, which can produce only U and special-right.
  It cannot produce an ordinary-up cell at all.  So frame (c) is not the result of
  driving string (c) from frame (a); it is the result of driving string (b) first
  (which produces the ordinary-up cells) and then string (c) (which converts A1 and
  B1 from U into special-right).  arm4.py drove each string from frame (a)
  independently, which is why each was missing the other half.

Second observation, a counting one.  String (b) is U, up, left, down, up:
  U x1, up x2, left x1, down x1.  Frame (b) shows down, left, up, up, up:
  down x1, left x1, up x3.  One pulse of the string is a U where the frame needs an
  up.  Either the frame or the string is misprinted by one symbol, and the pair to
  reconcile is that U against that up.  Recorded, not guessed.
"""
import sys
sys.path.insert(0, "/downloads/vn/code")
from vn29 import *

R, UP, L, DN = 0, 1, 2, 3
COL = {"A": 0, "B": 1}

FRAME_A = {"A1": U, "B1": U, "A2": T(1, R, 0), "B2": T(1, R, 0), "B3": T(0, UP, 0)}
FRAME_B = {"A1": T(0, DN, 0), "B1": T(0, L, 0), "A2": T(0, UP, 0),
           "B2": T(0, UP, 0), "B3": T(0, UP, 0)}
FRAME_C = {"A1": T(1, R, 0), "B1": T(1, R, 0), "A2": T(0, UP, 0),
           "B2": T(0, UP, 0), "B3": T(0, UP, 0)}

SEQ_B = "1" + "10001" + "1001" + "1010" + "10001"
SEQ_C = "1" + "1011" + "1" + "1011"

def cell_of(name): return (int(name[1]) - 1, COL[name[0]])

def build():
    return Grid({cell_of(k): v for k, v in FRAME_A.items() if v != U})

def show(g):
    return " | ".join(" ".join("%-4s" % NAMES[g.get(r, c)] for c in range(2)) for r in (0, 1, 2))

def drive(g, port, on, off, seq, settle=12):
    for bit in seq:
        g.set(port[0], port[1], on if bit == "1" else off)
        g.step()
    for _ in range(settle):
        g.set(port[0], port[1], off)
        g.step()
    return g

def score(g, target):
    hits = [(k, g.get(*cell_of(k)) == v) for k, v in target.items()]
    return sum(1 for _, ok in hits if ok), len(hits), [k for k, ok in hits if not ok]

def main():
    print("Fig. 46 vertical advance, staged drive: (a) -> string (b) -> string (c)")
    print("frame (a): %s" % show(build()))
    print()
    g = build()
    drive(g, (2, 0), T(0, UP, 1), T(0, UP, 0), SEQ_B)     # o port, from below A2
    n, t, miss = score(g, FRAME_B)
    print("after (b) %s" % SEQ_B)
    print("  %s" % show(g))
    print("  vs frame (b): %d of %d, missed %s" % (n, t, miss))
    print()
    drive(g, (1, -1), T(1, R, 1), T(1, R, 0), SEQ_C)      # s port, from the left of A2
    n2, t2, miss2 = score(g, FRAME_C)
    print("then (c) %s" % SEQ_C)
    print("  %s" % show(g))
    print("  vs frame (c): %d of %d, missed %s" % (n2, t2, miss2))
    print()
    # and the other order, for the record
    g = build()
    drive(g, (1, -1), T(1, R, 1), T(1, R, 0), SEQ_C)
    drive(g, (2, 0), T(0, UP, 1), T(0, UP, 0), SEQ_B)
    n3, t3, miss3 = score(g, FRAME_C)
    print("reverse order, (c) then (b): vs frame (c) %d of %d, missed %s" % (n3, t3, miss3))
    print()
    # the counted mismatch, stated as a test
    from collections import Counter
    cb = Counter(["U", "up", "left", "down", "up"])
    fb = Counter(["down", "left", "up", "up", "up"])
    print("string (b) multiset:", dict(cb))
    print("frame  (b) multiset:", dict(fb))
    print("difference:", dict(cb - fb), "vs", dict(fb - cb))

if __name__ == "__main__":
    main()
