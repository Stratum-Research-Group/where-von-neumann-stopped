"""Distinguishing the two candidate causes of the Fig. 46 placement fault (arm46_findings.txt).

cause 1: the port is one cell too far from the head, so move it.
cause 2: the leading U pulse is eaten by the port cell, so prepend a pulse.
"""
import sys
sys.path.insert(0, "/downloads/vn/code")
from vn29 import *

R, UP, L, DN = 0, 1, 2, 3
COL = {"A": 0, "B": 1}
FRAME_A = {"A1": U, "B1": U, "A2": T(1, R, 0), "B2": T(1, R, 0), "B3": T(0, UP, 0)}
FRAME_B = {"A1": T(0, DN, 0), "B1": T(0, L, 0), "A2": T(0, UP, 0),
           "B2": T(0, UP, 0), "B3": T(0, UP, 0)}
SEQ_B = "1" + "10001" + "1001" + "1010" + "10001"

def cell_of(n): return (int(n[1]) - 1, COL[n[0]])
def build(): return Grid({cell_of(k): v for k, v in FRAME_A.items() if v != U})
def show(g): return " | ".join(" ".join("%-4s" % NAMES[g.get(r, c)] for c in range(2)) for r in (0, 1, 2))

def drive(g, port, on, off, seq, settle=12):
    for bit in seq:
        g.set(port[0], port[1], on if bit == "1" else off)
        g.step()
    for _ in range(settle):
        g.set(port[0], port[1], off); g.step()
    return g

def score(g, target):
    miss = [k for k, v in target.items() if g.get(*cell_of(k)) != v]
    return len(target) - len(miss), len(target), miss

tests = []
# cause 2: prepend pulses
for pre in ("1", "11", "0", "10001"):
    tests.append(("prepend %-6s" % pre, SEQ_B if pre == "0" else pre + SEQ_B, (2, 0)))
# cause 1: move the port
for port in ((2, 0), (2, 1), (3, 0), (1, 0), (2, -1)):
    tests.append(("port %s" % (port,), SEQ_B, port))

print("baseline:", end=" ")
g = drive(build(), (2, 0), T(0, UP, 1), T(0, UP, 0), SEQ_B)
n, t, m = score(g, FRAME_B)
print("%d of %d, missed %s" % (n, t, m))
print()
for label, seq, port in tests:
    g = drive(build(), port, T(0, UP, 1), T(0, UP, 0), seq)
    n, t, m = score(g, FRAME_B)
    flag = "  <-- FIXES IT" if n == t else ""
    print("%-16s seq %-20s -> %d of %d, missed %s%s" % (label, seq, n, t, m, flag))
