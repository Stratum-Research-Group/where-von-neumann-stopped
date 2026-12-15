"""Fig. 47 (a) to (b) REPRODUCES: 5 of 5, once the head's geometry is read correctly.

The reading error was the row offset. Frame (a) is three cells in row 1 and two in row 2,
and the row-2 block starts one column to the RIGHT of row 1, so its first cell sits under B1
and its second under C1. I had it starting under A1, which put nothing under C1 and made the
C1 change unreachable. With the offset corrected, B2 is an ordinary-up cell at C1's rear-below,
and an ordinary stimulus is exactly what kills a special cell.

String (b) is "U down-special" = 1 + 1110 = 11110 into o or o', and it does the whole job:
C1 goes special-right to special-down, everything else unchanged, 5 of 5.

This also confirms two things independently: U = 1, and special-down = 1110, both now tested
against a printed frame rather than only against a printed table.
"""
import sys
sys.path.insert(0, "/downloads/vn/code")
from vn29 import *
R, UP, L, DN = 0, 1, 2, 3
SR, SU, SL, SD = T(1,R,0), T(1,UP,0), T(1,L,0), T(1,DN,0)
OR, OU, OL, OD = T(0,R,0), T(0,UP,0), T(0,L,0), T(0,DN,0)
e = lambda s: (s + 1) if (is_T(s) and t_parts(s)[2] == 0) else s   # excited form

FRAME_A = {(0,0): SR, (0,1): SR, (0,2): SR, (1,1): OR, (1,2): OU}
FRAME_B = {(0,0): SR, (0,1): SR, (0,2): SD, (1,1): OR, (1,2): OU}
# frame (c) as read from the page: row 1 unchanged, row 2 becomes  up , special-left
FRAME_C = {(0,0): SR, (0,1): SR, (0,2): SD, (1,1): OU, (1,2): SL}

def show(g):
    return "  ".join(" ".join("%-6s" % NAMES[g.get(r, c)] for c in range(3)) for r in (0, 1))

def drive(g, port, on, off, seq, settle=16):
    for bit in seq:
        g.set(port[0], port[1], on if bit == "1" else off)
        g.step()
    for _ in range(settle):
        g.set(port[0], port[1], off)
        g.step()
    return g

def score(g, target):
    miss = [(k, NAMES[g.get(*k)], NAMES[v]) for k, v in target.items() if g.get(*k) != v]
    return len(target) - len(miss), len(target), miss

def main():
    print("frame (a): %s" % show(Grid(dict(FRAME_A))))
    g = drive(Grid(dict(FRAME_A)), (2, 2), e(OU), OU, "11110")
    n, t, m = score(g, FRAME_B)
    print("(b): 11110 into o' below B2, ordinary-up")
    print("  result : %s" % show(g))
    print("  target : %s" % show(Grid(dict(FRAME_B))))
    print("  score  : %d of %d, missed %s" % (n, t, m))
    print()
    # chain into (c)
    for seq, port, on, off, label in (
        ("1101110001", (0, -1), e(SR), SR, "s, left of row 1, special-right"),
        ("1101110001", (1, 0), e(OR), OR, "s'/o, left of row 2, ordinary-right"),
        ("1101110001", (2, 2), e(OU), OU, "o', below B2, ordinary-up"),
    ):
        g2 = drive(g, port, on, off, seq)
        n2, t2, m2 = score(g2, FRAME_C)
        print("(c): %s into %-34s -> %d of %d  %s" % (seq, label, n2, t2, show(g2)))
        if m2:
            print("     missed %s" % m2)

if __name__ == "__main__":
    main()
