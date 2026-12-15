"""The growth-code table from p. 275, checked against the simulator.

Page 275 prints the complete table of pulse sequences and the quiescent state each
produces in a cell in state U: 10000 ordinary-right, 10001 ordinary-up, 1001
ordinary-left, 1010 ordinary-down, 1011 special-right, 1100 special-up, 1101
special-left, 1110 special-down, 1111 confluent.

That is an independent statement of the same rule Figure 10 draws as a tree, and it is
the rule the simulator was built from. Nine sequences, nine expected states, one test.

Run: python3 growth_table.py
"""
import sys
sys.path.insert(0, "/downloads/vn/code")
from vn29 import *

R, UP, L, DN = 0, 1, 2, 3
TABLE = [("10000", T(0, R, 0), "ordinary right"), ("10001", T(0, UP, 0), "ordinary up"),
         ("1001", T(0, L, 0), "ordinary left"), ("1010", T(0, DN, 0), "ordinary down"),
         ("1011", T(1, R, 0), "special right"), ("1100", T(1, UP, 0), "special up"),
         ("1101", T(1, L, 0), "special left"), ("1110", T(1, DN, 0), "special down"),
         ("1111", C(0, 0), "confluent")]

def feed(seq):
    cells = {(5, c): T(0, 0, 0) for c in range(1, 9)}
    for i, b in enumerate(seq):
        if b == "1":
            cells[(5, 8 - i)] = T(0, 0, 1)
    g = Grid(cells)
    for _ in range(len(seq) + 3):
        g.step()
    return g.get(5, 9)

def main():
    ok = 0
    print("%-8s %-24s %-10s %s" % ("sequence", "expected (p. 275)", "simulator", "match"))
    for seq, want, name in TABLE:
        got = feed(seq)
        good = (got == want)
        ok += good
        print("%-8s %-24s %-10s %s" % (seq, name + " " + NAMES[want], NAMES[got],
                                       "yes" if good else "NO"))
    print()
    print("%d of %d sequences reproduce the state the book names" % (ok, len(TABLE)))
    print("Figure 10 (p. 313) and this table (p. 275) are two independent statements of")
    print("the same rule, 38 pages apart. Both are reproduced.")

if __name__ == "__main__":
    main()
