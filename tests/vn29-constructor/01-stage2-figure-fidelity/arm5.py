"""Figure 46(b): drive the sub-sequences one at a time and watch which cell changes.

p. 274 says the symbol string represents "the quiescent states produced by this pulse
sequence", which reads as a temporal sequence at the head rather than a static assignment
of one state to one cell. If that is right, each sub-sequence should change one cell and
the string should name them in order.

Figure 46(b)'s string is U, up, left, down, up. Decoded: 1, 10001, 1001, 1010, 10001.

Run: python3 arm5.py
"""
import sys
sys.path.insert(0, "/downloads/vn/code")
from vn29 import *

R, UP, L, DN = 0, 1, 2, 3
CELLS = [(0, 0), (0, 1), (1, 0), (1, 1), (2, 1)]
NAMES_OF = ["A1", "B1", "A2", "B2", "B3"]
SUBS = [("U", "1"), ("up", "10001"), ("left", "1001"), ("down", "1010"), ("up", "10001")]

def build():
    return Grid({(0, 0): T(1, R, 0), (0, 1): T(1, R, 0),
                 (1, 0): T(1, R, 0), (1, 1): T(1, R, 0), (2, 1): T(0, UP, 0)})

def snap(g):
    return [g.get(*c) for c in CELLS]

def main():
    g = build()
    port = (2, 0)
    print("start          " + "  ".join("%s=%s" % (n, NAMES[s]) for n, s in zip(NAMES_OF, snap(g))))
    for label, seq in SUBS:
        for bit in seq:
            g.set(port[0], port[1], T(0, UP, 1) if bit == "1" else T(0, UP, 0))
            g.step()
        g.set(port[0], port[1], T(0, UP, 0))
        for _ in range(8):
            g.step()
        print("after %-5s (%-5s) " % (label, seq)
              + "  ".join("%s=%s" % (n, NAMES[s]) for n, s in zip(NAMES_OF, snap(g))))

if __name__ == "__main__":
    main()
