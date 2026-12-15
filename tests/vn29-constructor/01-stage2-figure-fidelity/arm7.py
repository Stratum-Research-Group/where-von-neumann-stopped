"""Figure 47, horizontal retreat with construction of gamma and delta: five frames and
their strings, and a drive of the first stage.

Figure 47(a) is the head: A1 B1 C1 all special-right, A2 ordinary-right, B2 ordinary-up.
Ports: s (left of A1), s'/o (left of A2), o' (below B2).

The five stages, each its own string into its own port:
  (b) U [special-down]                    into o or o'
  (c) U [special-left] U [up]             into s or s'
  (d) U [right] U [down] U delta          into o or o'
  (e) U [special-right] U gamma           into s or s'

Every stage is a kill followed by a construction, which is exactly what Test B in arm6.py
says has to happen: a growth sequence only grows a cell in U.

Stage 1 is driven here from both candidate o ports, because the figure labels one port
"s'/o" and the other "o'" and it is not settled which is meant.

Run: python3 arm7.py
"""
import sys
sys.path.insert(0, "/downloads/vn/code")
from vn29 import *

R, UP, L, DN = 0, 1, 2, 3
FRAME_A = {(0, 0): T(1, R, 0), (0, 1): T(1, R, 0), (0, 2): T(1, R, 0),
           (1, 0): T(0, R, 0), (1, 1): T(0, UP, 0)}
FRAME_B = {(0, 0): T(1, R, 0), (0, 1): T(1, R, 0), (0, 2): T(1, DN, 0),
           (1, 0): T(0, R, 0), (1, 1): T(0, UP, 0)}
STAGE1 = "1" + "1110"          # U then special-down

def build():
    return Grid(dict(FRAME_A))

def show(g):
    return "  ".join("%s=%s" % (n, NAMES[g.get(*c)]) for n, c in
                     [("A1", (0, 0)), ("B1", (0, 1)), ("C1", (0, 2)),
                      ("A2", (1, 0)), ("B2", (1, 1))])

def drive(port, state_on, state_off, seq, settle=12):
    g = build()
    for bit in seq:
        g.set(port[0], port[1], state_on if bit == "1" else state_off)
        g.step()
    g.set(port[0], port[1], state_off)
    for _ in range(settle):
        g.step()
    return g

def main():
    print("stage 1 string: %s  (U then special-down)" % STAGE1)
    print("start      " + show(build()))
    for label, port, on, off in [
            ("o at left of A2", (1, -1), T(0, R, 1), T(0, R, 0)),
            ("o' below B2", (2, 1), T(0, UP, 1), T(0, UP, 0)),
            ("s' at left of A2 (special)", (1, -1), T(1, R, 1), T(1, R, 0)),
            ("s at left of A1 (special)", (0, -1), T(1, R, 1), T(1, R, 0))]:
        g = drive(port, on, off, STAGE1)
        hit = sum(1 for k, v in FRAME_B.items() if g.get(*k) == v)
        print("%-26s %d of 5 match  %s" % (label, hit, show(g)))
    print()
    print("frame (b) is: C1 special-down, everything else unchanged")

if __name__ == "__main__":
    main()
