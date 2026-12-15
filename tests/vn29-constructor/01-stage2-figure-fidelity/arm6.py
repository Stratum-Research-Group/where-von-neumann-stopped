"""The two cheap drive-timing tests for the constructing arm.

TEST A: do the sub-sequences need gaps between them, or should they run together?
        Figure 46(b) driven both ways, scored against the figure's five cells.

TEST B: does a cell that is still a transmission state accept a growth sequence, or does
        the kill have to complete first?  A growth sequence is a sequence of stimuli into
        a cell in state U; p. 275 gives 1001 -> ordinary-left.  Feed 1001 to a cell in U
        and to a cell in each transmission state and see what happens.

Run: python3 arm6.py
"""
import sys
sys.path.insert(0, "/downloads/vn/code")
from vn29 import *

R, UP, L, DN = 0, 1, 2, 3
CELLS = [(0, 0), (0, 1), (1, 0), (1, 1), (2, 1)]
NAMES_OF = ["A1", "B1", "A2", "B2", "B3"]
SUBS = ["1", "10001", "1001", "1010", "10001"]
FRAME_B = {(0, 0): T(0, DN, 0), (0, 1): T(0, L, 0), (1, 0): T(0, UP, 0),
           (1, 1): T(0, UP, 0), (2, 1): T(0, UP, 0)}

def build():
    return Grid({(0, 0): T(1, R, 0), (0, 1): T(1, R, 0),
                 (1, 0): T(1, R, 0), (1, 1): T(1, R, 0), (2, 1): T(0, UP, 0)})

def drive(g, port, seq, gap=0, settle=10):
    for s in seq:
        for bit in s:
            g.set(port[0], port[1], T(0, UP, 1) if bit == "1" else T(0, UP, 0))
            g.step()
        g.set(port[0], port[1], T(0, UP, 0))
        for _ in range(gap):
            g.step()
    for _ in range(settle):
        g.step()
    return g

def score(g):
    hit = sum(1 for k, v in FRAME_B.items() if g.get(*k) == v)
    return hit, "  ".join("%s=%s" % (n, NAMES[g.get(*c)]) for n, c in zip(NAMES_OF, CELLS))

def test_a():
    print("TEST A: gaps between sub-sequences, or none")
    for gap in (0, 1, 2, 4, 8):
        g = drive(build(), (2, 0), SUBS, gap=gap)
        hit, s = score(g)
        print("  gap %-2d  %d of 5 cells match  %s" % (gap, hit, s))
    print()

def feed_into(target_state, seq, steps=10):
    """Feed seq into a cell holding target_state, from a wire on its left."""
    cells = {(5, c): T(0, 0, 0) for c in range(1, 9)}
    cells[(5, 9)] = target_state
    for i, b in enumerate(seq):
        if b == "1":
            cells[(5, 8 - i)] = T(0, 0, 1)
    g = Grid(cells)
    for _ in range(len(seq) + steps):
        g.step()
    return g.get(5, 9)

def test_b():
    print("TEST B: does a growth sequence need the cell to be in U?")
    print("  sequence 1001 into a cell in each of:")
    for st in (U, T(0, R, 0), T(1, R, 0), T(0, UP, 0), C(0, 0)):
        got = feed_into(st, "1001")
        print("    %-6s -> %-6s %s" % (NAMES[st], NAMES[got],
              "grown as the book says (ordinary-left)" if got == T(0, L, 0)
              else "NOT grown: the cell was not in U"))
    print()
    print("  and the same for 10001 (book: ordinary-up):")
    for st in (U, T(1, R, 0), C(0, 0)):
        got = feed_into(st, "10001")
        print("    %-6s -> %-6s" % (NAMES[st], NAMES[got]))

if __name__ == "__main__":
    test_a()
    test_b()
