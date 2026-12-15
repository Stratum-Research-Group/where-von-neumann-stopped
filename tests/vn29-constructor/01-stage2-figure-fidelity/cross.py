"""Crossing organ and its clock: Figure 42 (p. 364), run for the first time.

Figure 42(b) gives the initial state of a four-cell clock and states its behaviour
outright: "Output from i and j: 101010. Output from e and f: 010101."

    (0,0) C10   (0,1) T030
    (1,0) T011  (1,1) C01
    ports: i left of (0,0), j above (0,0), c above (0,1), d right of (0,1),
           h left of (1,0), g below (1,0), f below (1,1), e right of (1,1)

That is a documented behaviour with a period, so it is a proper organ test: build the four
cells, run, and see whether the outputs alternate 101010 and 010101.

Run: python3 cross.py
"""
import sys
sys.path.insert(0, "/downloads/vn/code")
from vn29 import *

R, UP, L, DN = 0, 1, 2, 3
CLOCK = {(0, 0): C(1, 0), (0, 1): T(0, DN, 0), (1, 0): T(0, UP, 1), (1, 1): C(0, 1)}
NAMES_OF = [("C10", (0, 0)), ("T030", (0, 1)), ("T011", (1, 0)), ("C01", (1, 1))]

def excited(s):
    return int(is_T(s) and t_parts(s)[2] == 1) or int(is_C(s) and c_parts(s)[0] == 1)

def main():
    g = Grid(dict(CLOCK))
    print("t    " + "  ".join("%-6s" % n for n, _ in NAMES_OF))
    seqs = {n: [] for n, _ in NAMES_OF}
    for t in range(24):
        row = []
        for n, c in NAMES_OF:
            s = g.get(*c)
            row.append("%-6s" % NAMES[s])
            seqs[n].append(excited(s))
        print("%-4d %s" % (t, "  ".join(row)))
        g.step()
    print()
    print("excitation bit-strings over 24 steps (0 = quiescent, 1 = excited):")
    for n, _ in NAMES_OF:
        print("  %-6s %s" % (n, "".join(str(b) for b in seqs[n])))
    print()
    # does any cell alternate with period 2, and do any two run in antiphase?
    def period(seq):
        for p in (1, 2, 3, 4, 5, 6, 8):
            if all(seq[i] == seq[i + p] for i in range(len(seq) - p)):
                return p
        return None
    for n, _ in NAMES_OF:
        print("  %-6s period %s" % (n, period(seqs[n])))
    print()
    print("the book says the outputs from i/j and from e/f are 101010 and 010101,")
    print("i.e. two trains in antiphase with period 2.")

if __name__ == "__main__":
    main()
