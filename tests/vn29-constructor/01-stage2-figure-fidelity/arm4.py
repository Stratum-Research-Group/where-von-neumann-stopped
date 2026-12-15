"""Constructing arm, vertical advance: Figure 46, driven with the decoded sequences.

The symbol strings in Figures 45 to 50 decode by substituting, for each symbol, the
pulse sequence that p. 275 prints for it.  The substitution is confirmed end to end by
the one printed example that contains a U: p. 275 says that to leave a cell holding a
confluent state the sequence is 1101111111, printed as "U [special-right] U C", and
1 + 1011 + 1 + 1111 = 1101111111.  So U = 1 is confirmed, and the whole table is now
usable.

Figure 46, three frames of a 2x3 block:

  (a) starting with   A1 U, B1 U ; A2 special-right, B2 special-right ; B3 ordinary-up
      ports: s (left of A2), s'/o (below A2), o' (below B3)
  (b) "U up left down up into o or o'"    -> A1 ordinary-down, B1 ordinary-left,
                                             A2 ordinary-up, B2 ordinary-up, B3 ordinary-up
  (c) "U special-right U special-right into s or s'" -> A1 special-right, B1 special-right,
                                             A2 ordinary-up, B2 ordinary-up, B3 ordinary-up

Decoded: (b) = 1 10001 1001 1010 10001 into the o port (an ordinary stimulus, fed from
below A2).  (c) = 1 1011 1 1011 into the s port (a special stimulus, fed from the left
of A2).  The port is driven by the harness, as in arm3.py.

Run: python3 arm4.py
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

def build():
    cells = {k: v for k, v in
             {(0, 0): FRAME_A["A1"], (0, 1): FRAME_A["B1"],
              (1, 0): FRAME_A["A2"], (1, 1): FRAME_A["B2"],
              (2, 1): FRAME_A["B3"]}.items() if v != U}
    return Grid(cells)

def cell_of(name):
    return (int(name[1]) - 1, COL[name[0]])

def show(g):
    rows = []
    for r in (0, 1, 2):
        rows.append(" ".join("%-4s" % NAMES[g.get(r, c)] for c in range(2)))
    return " | ".join(rows)

def run(port_cell, port_state_on, port_state_off, seq, steps_after=12):
    g = build()
    g.set(*port_cell, port_state_on if seq[0] == "1" else port_state_off)
    for bit in seq:
        g.set(port_cell[0], port_cell[1], port_state_on if bit == "1" else port_state_off)
        g.step()
    for _ in range(steps_after):
        g.set(port_cell[0], port_cell[1], port_state_off)
        g.step()
    return g

def main():
    print("decode check: 1 + 1011 + 1 + 1111 = %s (book prints 1101111111 for U ⇒ U C)"
          % ("1" + "1011" + "1" + "1111"))
    print()
    print("Figure 46(b): %s into the o port (ordinary, from below A2)" % SEQ_B)
    g = run((2, 0), T(0, UP, 1), T(0, UP, 0), SEQ_B)
    ok_b = all(g.get(*cell_of(k)) == v for k, v in FRAME_B.items())
    print("  final: %s" % show(g))
    print("  equals Figure 46(b): %s" % ok_b)
    print()
    print("Figure 46(c): %s into the s port (special, from the left of A2)" % SEQ_C)
    g = run((1, -1), T(1, R, 1), T(1, R, 0), SEQ_C)
    ok_c = all(g.get(*cell_of(k)) == v for k, v in FRAME_C.items())
    print("  final: %s" % show(g))
    print("  equals Figure 46(c): %s" % ok_c)
    print()
    print("control: frame (a) with no stimulus, 30 steps unchanged: %s"
          % (lambda: (lambda h: (h.run(30), all(h.get(*cell_of(k)) == v
             for k, v in FRAME_A.items() if v != U))[1])(build()))())

if __name__ == "__main__":
    main()
