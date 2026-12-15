"""Fig. 47 read again at 1200 dpi, and the head has a different shape from my earlier reading.

What the page shows (book p.368), read at 1200 dpi:

  (a) Starting with:   row 1  A1 =>  B1 =>  C1 =>        port s   at the left of row 1
                       row 2  A2 ->  B2 up                port s'/o at the left of row 2
                                                          port o'  below B2
  (b) "U down-special into o or o' produces"
                       row 1  A1 =>  B1 =>  C1 down-special
                       row 2  A2 ->  B2 up

So the head is THREE cells in row 1 and TWO in row 2, with the row-2 block offset one cell to
the right. My earlier transcription (retreat_head.py) had two cells in row 1 and three in row
2 - the offset was on the wrong row. That is the reading error, and it is why the (a) to (b)
step looked unreachable: with the head as I had it, C1 had no cell below it and only B1
pointing at it, and B1 was special. With the corrected shape, B2 sits directly below B1 and
the o' port feeds B2, so B2 can fire into B1.

String (b) is "U down-special" = 1 + 1110 = 11110 into o or o'.
String (c) is "U left-special U up" = 1 + 1101 + 1 + 10001 = 1101110001 into s or s'.
"""
import sys
sys.path.insert(0, "/downloads/vn/code")
from vn29 import *
R, UP, L, DN = 0, 1, 2, 3
SR, SU, SL, SD, CQ = T(1,R,0), T(1,UP,0), T(1,L,0), T(1,DN,0), C(0,0)
OR, OU, OL, OD = T(0,R,0), T(0,UP,0), T(0,L,0), T(0,DN,0)
# driving needs the EXCITED form of the port state; the quiescent form is the "off" bit
eOR, eOU, eOL, eOD = T(0,R,1), T(0,UP,1), T(0,L,1), T(0,DN,1)
eSR, eSU, eSL, eSD = T(1,R,1), T(1,UP,1), T(1,L,1), T(1,DN,1)

# The row-2 block is offset one column RIGHT of row 1: in the page image the s'/o label
# sits at the left of a block whose first cell is under B1, not under A1.  So A2 is at
# column 1 and B2 at column 2, and B2 sits directly below C1.  That offset is the whole
# question: it is what puts an ordinary cell (B2) at C1's rear, and an ordinary stimulus
# is what kills a special cell.
FRAME_A = {(0, 0): SR, (0, 1): SR, (0, 2): SR,
           (1, 1): OR, (1, 2): OU}
FRAME_B = {(0, 0): SR, (0, 1): SR, (0, 2): SD,
           (1, 1): OR, (1, 2): OU}

def build():
    return Grid(dict(FRAME_A))

def show(g):
    rows = []
    for r in (0, 1):
        rows.append(" ".join("%-6s" % NAMES[g.get(r, c)] for c in range(3)))
    return "  ".join(rows)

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
    print("Fig. 47 frame (a), corrected shape (3 in row 1, 2 in row 2):")
    print("  %s" % show(build()))
    print()
    # control: does it sit still?
    g = build(); g.run(40)
    n, t, m = score(g, FRAME_A)
    print("control, 40 steps with no stimulus: %d of %d unchanged, drift %s" % (n, t, m))
    print()
    # (b): 11110 into o or o'  -- the port is the cell below B2
    for port, label in (((2, 2), "below B2 (o')"), ((1, 0), "left of row 2 (s'/o)"),
                        ((0, -1), "left of row 1 (s)")):
        for on, off, pname in ((eOU, OU, "ordinary-up"), (eOR, OR, "ordinary-right"),
                               (eSR, SR, "special-right"), (eOD, OD, "ordinary-down")):
            g = drive(build(), port, on, off, "11110")
            n, t, m = score(g, FRAME_B)
            if n >= 4:
                print("  (b) 11110 into %-24s %-16s -> %d of %d  missed %s"
                      % (label, pname, n, t, m))
    print()
    # full sweep for the record
    best = (0, None)
    for port in [(r, c) for r in range(-1, 4) for c in range(-1, 4) if (r, c) not in FRAME_A]:
        for on, off, pname in ((eOU, OU, "ord-up"), (eOR, OR, "ord-right"),
                               (eOL, OL, "ord-left"), (eOD, OD, "ord-down"),
                               (eSR, SR, "spc-right"), (eSU, SU, "spc-up"),
                               (eSL, SL, "spc-left"), (eSD, SD, "spc-down")):
            for seq in ("11110", "1110", "1", "11101", "011110"):
                g = drive(build(), port, on, off, seq)
                n, t, m = score(g, FRAME_B)
                if n > best[0]:
                    best = (n, (port, pname, seq, m))
    n, info = best
    print("sweep over %d positions x 8 port states x 5 sequences: best %d of %d"
          % (len([1 for r in range(-1,4) for c in range(-1,4) if (r,c) not in FRAME_A]), n, len(FRAME_B)))
    if info:
        print("  port %s %s sequence %s, missed %s" % (info[0], info[1], info[2], info[3]))
        g = drive(build(), info[0], dict((p,(o,f)) for o,f,p in
                 ((OU,T(0,UP,0),"ord-up"),(OR,T(0,R,0),"ord-right"),(OL,T(0,L,0),"ord-left"),
                  (OD,T(0,DN,0),"ord-down"),(SR,T(1,R,0),"spc-right"),(SU,T(1,UP,0),"spc-up"),
                  (SL,T(1,L,0),"spc-left"),(SD,T(1,DN,0),"spc-down")))[info[1]][0],
                 dict((p,(o,f)) for o,f,p in
                 ((OU,T(0,UP,0),"ord-up"),(OR,T(0,R,0),"ord-right"),(OL,T(0,L,0),"ord-left"),
                  (OD,T(0,DN,0),"ord-down"),(SR,T(1,R,0),"spc-right"),(SU,T(1,UP,0),"spc-up"),
                  (SL,T(1,L,0),"spc-left"),(SD,T(1,DN,0),"spc-down")))[info[1]][1], info[2])
        print("  result: %s" % show(g))

if __name__ == "__main__":
    main()
