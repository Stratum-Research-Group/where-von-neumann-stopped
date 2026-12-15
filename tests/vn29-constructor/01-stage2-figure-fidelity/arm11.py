"""Fig. 46 staged at the corrected port (2,1): (b) then (c), and variants."""
import sys
sys.path.insert(0, "/downloads/vn/code")
from vn29 import *
R, UP, L, DN = 0, 1, 2, 3
COL = {"A": 0, "B": 1}
FRAME_A = {"A1": U, "B1": U, "A2": T(1, R, 0), "B2": T(1, R, 0), "B3": T(0, UP, 0)}
FRAME_B = {"A1": T(0, DN, 0), "B1": T(0, L, 0), "A2": T(0, UP, 0), "B2": T(0, UP, 0), "B3": T(0, UP, 0)}
FRAME_C = {"A1": T(1, R, 0), "B1": T(1, R, 0), "A2": T(0, UP, 0), "B2": T(0, UP, 0), "B3": T(0, UP, 0)}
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
SEQ_B = "1100011001101010001"
SEQ_C = "1101111011"
O_ON, O_OFF = T(0, UP, 1), T(0, UP, 0)
S_ON, S_OFF = T(1, R, 1), T(1, R, 0)

print("staged (b) at o-port (2,1), then (c) at s-port (1,-1)")
g = build()
drive(g, (2, 1), O_ON, O_OFF, SEQ_B)
n, m = score(g, FRAME_B); print("  after (b): %d of 5, missed %s" % (n, m)); print("   ", show(g))
drive(g, (1, -1), S_ON, S_OFF, SEQ_C)
n, m = score(g, FRAME_C); print("  after (c): %d of 5, missed %s" % (n, m)); print("   ", show(g))
print()
for sp in ((1, -1), (0, -1), (1, 0), (2, 0)):
    g = build()
    drive(g, (2, 1), O_ON, O_OFF, SEQ_B)
    drive(g, sp, S_ON, S_OFF, SEQ_C)
    n, m = score(g, FRAME_C)
    print("  (c) at s-port %-8s -> frame (c) %d of 5, missed %s" % (sp, n, m))
print()
print("without the leading U in (b), port (2,1):")
for seq in ("100011001101010001", "1100011001101010001", "11000110011010100011"):
    g = drive(build(), (2, 1), O_ON, O_OFF, seq)
    n, m = score(g, FRAME_B)
    print("  %-22s -> %d of 5, missed %s" % (seq, n, m))
