"""Constructing arm, third step: the horizontal advance driven with the book's own
pulse sequence, taken from the prose on p. 274.

Figure 45 prints the frames. The prose on p. 274 gives the schedule that connects them:

    "If the following pulse sequences are fed into s or s' from special transmission
     or confluent states, they produce the effects indicated.
        1110   changes cell C1 from U to special-down
        1101   changes cell C2 from U to special-left
        1      changes cell B2 from special-up to U
        10000  changes cell B2 from U to ordinary-right
     Thus 11101101110000 into s or s' is indicated by [special-down][special-left]U[ordinary-right]."

So the arm's advance is not one stimulus, it is a fourteen-step sequence, and the book
prints it.  This script drives that sequence into the s port and reports what the block
becomes.

The port is driven by the harness: the injector cell's state is set before each step to
excited or quiescent according to the bit.  A real arm is fed by CU; forcing the port is
how an organ is tested in isolation, and it is labelled as forcing here rather than
presented as a circuit.

Run: python3 arm3.py
"""
import sys
sys.path.insert(0, "/downloads/vn/code")
from vn29 import *

R, UP, L, DN = 0, 1, 2, 3
COL = {"A": 0, "B": 1, "C": 2}
SEQUENCE = "11101101110000"

FRAME_A = {"A1": T(1, R, 0), "B1": T(1, R, 0), "C1": U,
           "A2": T(0, R, 0), "B2": T(0, UP, 0), "C2": U}
FRAME_B = {"A1": T(1, R, 0), "B1": T(1, R, 0), "C1": T(1, DN, 0),
           "A2": T(0, R, 0), "B2": T(0, L, 0), "C2": U}

def build():
    cells = {}
    for k, v in FRAME_A.items():
        if v != U:
            cells[(int(k[1]) - 1, COL[k[0]])] = v
    cells[(0, -1)] = T(1, R, 0)          # the s port, quiescent special-right
    return Grid(cells)

def show(g):
    return " | ".join(" ".join("%-4s" % NAMES[g.get(r, c)] for c in range(3))
                      for r in (0, 1))

def main():
    print("sequence from p. 274: %s  (%d bits) into the s port" % (SEQUENCE, len(SEQUENCE)))
    print("t    A1   B1   C1   | A2   B2   C2")
    g = build()
    for t, bit in enumerate(SEQUENCE + "000000"):
        g.set(0, -1, T(1, R, 1) if bit == "1" else T(1, R, 0))
        print("%-4d %s" % (t, show(g)))
        g.step()
    print()
    ok = all(g.get(int(k[1]) - 1, COL[k[0]]) == v for k, v in FRAME_B.items())
    print("final block equals Figure 45(b) as I transcribed it: %s" % ok)
    print("Figure 45(b) transcription: C1 special-down, B2 ordinary-left, C2 unexcitable")
    print("prose symbol string on p. 274: special-down, special-left, U, ordinary-right")
    print()
    print("final block in full:")
    print("  " + show(g))

if __name__ == "__main__":
    main()
