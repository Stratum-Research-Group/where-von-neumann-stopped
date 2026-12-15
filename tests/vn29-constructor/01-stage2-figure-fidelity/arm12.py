"""Fig 46(b) at the corrected port (2,1): can the A2 residual be closed?
Two mechanisms: inter-symbol gaps (phasing), and a trailing pulse after settle."""
import sys
sys.path.insert(0, "/downloads/vn/code")
from vn29 import *
R, UP, L, DN = 0, 1, 2, 3
COL = {"A": 0, "B": 1}
FRAME_A = {"A1": U, "B1": U, "A2": T(1, R, 0), "B2": T(1, R, 0), "B3": T(0, UP, 0)}
FRAME_B = {"A1": T(0, DN, 0), "B1": T(0, L, 0), "A2": T(0, UP, 0), "B2": T(0, UP, 0), "B3": T(0, UP, 0)}
def cell_of(n): return (int(n[1]) - 1, COL[n[0]])
def build(): return Grid({cell_of(k): v for k, v in FRAME_A.items() if v != U})
def show(g): return " | ".join(" ".join("%-4s" % NAMES[g.get(r, c)] for c in range(2)) for r in (0, 1, 2))
def drive(g, port, on, off, seq, settle=14):
    for bit in seq:
        g.set(port[0], port[1], on if bit == "1" else off); g.step()
    for _ in range(settle):
        g.set(port[0], port[1], off); g.step()
    return g
def score(g, target):
    miss = [k for k, v in target.items() if g.get(*cell_of(k)) != v]
    return len(target) - len(miss), miss
SYMS = ["1","10001","1001","1010","10001"]
PORT = (2, 1); ON, OFF = T(0, UP, 1), T(0, UP, 0)
print("inter-symbol gaps, port (2,1):")
for gap in range(0, 7):
    seq = ("0" * gap).join(SYMS)
    g = drive(build(), PORT, ON, OFF, seq)
    n, m = score(g, FRAME_B)
    print("  gap %d: %d of 5, missed %s%s" % (gap, n, m, "   <-- FIXES" if n == 5 else ""))
print()
print("trailing pulses after settle, port (2,1):")
base = "".join(SYMS)
for tail in ("", "1", "10001", "1001", "1010", "11", "101010"):
    g = build()
    drive(g, PORT, ON, OFF, base)
    if tail:
        drive(g, PORT, ON, OFF, tail, settle=14)
    n, m = score(g, FRAME_B)
    print("  tail %-8s: %d of 5, missed %s%s" % (tail or "(none)", n, m, "   <-- FIXES" if n == 5 else ""))
print()
print("what does A2 need? from frame (a) state T100, drive the sequence into A2 directly:")
for seq in ("1","10001","1001","1010","10000","1100011001"):
    g = build()
    # feed A2 from below (2,0) which is A2's down neighbour
    drive(g, (2, 0), T(0, UP, 1), T(0, UP, 0), seq)
    print("  %-12s -> A2 = %-4s (want T010)" % (seq, NAMES[g.get(*cell_of("A2"))]))
