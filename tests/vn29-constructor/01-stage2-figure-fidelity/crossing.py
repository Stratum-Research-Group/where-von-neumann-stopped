"""Crossing organ, Figure 42(a) p. 364: transcribed at 600 dpi and run.

The organ is an 8x8 grid, rows 1-8, columns A-H.  Ports: a1 enters at the left of A4,
b2 at the top of column D, a2 at the bottom of column D, b1 at the right of row 5.
A crossing organ's job is to let two signals cross without interacting, so the test is
that a signal put in at a1 comes out at b1 and one put in at b2 comes out at a2, each
unchanged, whether or not the other is present.

Scoring follows the rule adopted after the retreat: score whether the intended cell
changed, not how many cells match.

Run: python3 crossing.py
"""
import sys
sys.path.insert(0, "/downloads/vn/code")
from vn29 import *

R, UP, L, DN = 0, 1, 2, 3
U_ = U
# Figure 42(a), read cell by cell at 600 dpi. "." = unexcitable (hatched in the figure).
GRID = [
    "C10  dn  rt  rt  C   lf  C10 dn",   # row 1  A..H
    "eu   C01 up  .   .   up  eu  C01",  # row 2
    "rt   rt  C   rt  rt  C   rt  dn",   # row 3
    "C    .   up  C10 dn  up  .   dn",   # row 4
    "dn   .   up  eu  C01 up  .   C",    # row 5
    "rt   rt  C   rt  rt  C   rt  up",   # row 6
    "C10  dn  up  .   .   up  C10 dn",   # row 7
    "eu   C01 up  C   rt  up  eu  C01",  # row 8
]
TOK = {"C10": C(1, 0), "C01": C(0, 1), "C": C(0, 0),
       "rt": T(0, R, 0), "up": T(0, UP, 0), "lf": T(0, L, 0), "dn": T(0, DN, 0),
       "eu": T(0, UP, 1), ".": U}

def organ():
    cells = {}
    for r, row in enumerate(GRID):
        for c, t in enumerate(row.split()):
            if TOK[t] != U:
                cells[(r, c)] = TOK[t]
    return cells

def excited(s):
    return (is_T(s) and t_parts(s)[2] == 1) or (is_C(s) and c_parts(s)[0] == 1)

def run(inject_a1=False, inject_b2=False, steps=40):
    cells = organ()
    if inject_a1:
        cells[(3, -1)] = T(0, R, 1)          # ordinary pulse into the confluent at A4
    if inject_b2:
        cells[(-1, 3)] = T(0, DN, 1)         # ordinary pulse into the confluent at D1
    g = Grid(cells)
    a1_out, b2_out = [], []
    for _ in range(steps):
        a1_out.append(excited(g.get(4, 7)))   # H5, the b1 port
        b2_out.append(excited(g.get(7, 3)))   # D8, the a2 port
        g.step()
    return a1_out, b2_out

def report(name, a1_out, b2_out):
    def train(x):
        return "".join("1" if b else "0" for b in x)
    print("%-28s b1 (from a1): %s" % (name, train(a1_out)))
    print("%-28s a2 (from b2): %s" % ("", train(b2_out)))

def main():
    print("crossing organ, Fig 42(a), 8x8, %d live cells" % len(organ()))
    print()
    report("a1 alone", *run(inject_a1=True))
    print()
    report("b2 alone", *run(inject_b2=True))
    print()
    report("both in antiphase", *run(inject_a1=True, inject_b2=True))
    print()
    report("neither (control)", *run())

if __name__ == "__main__":
    main()
