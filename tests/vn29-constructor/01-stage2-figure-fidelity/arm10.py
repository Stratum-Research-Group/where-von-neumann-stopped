"""Fig. 46(b) at port (2,1): 4 of 5. The one miss is A2, and the multiset finding predicts
which symbol is wrong: the string has a U where the frame needs an up. Test the replacement."""
import sys
sys.path.insert(0, "/downloads/vn/code")
from vn29 import *
R, UP, L, DN = 0, 1, 2, 3
COL = {"A": 0, "B": 1}
FRAME_A = {"A1": U, "B1": U, "A2": T(1, R, 0), "B2": T(1, R, 0), "B3": T(0, UP, 0)}
FRAME_B = {"A1": T(0, DN, 0), "B1": T(0, L, 0), "A2": T(0, UP, 0),
           "B2": T(0, UP, 0), "B3": T(0, UP, 0)}
def cell_of(n): return (int(n[1]) - 1, COL[n[0]])
def build(): return Grid({cell_of(k): v for k, v in FRAME_A.items() if v != U})
def show(g): return " | ".join(" ".join("%-4s" % NAMES[g.get(r, c)] for c in range(2)) for r in (0, 1, 2))
def drive(g, port, seq, settle=12):
    for bit in seq:
        g.set(port[0], port[1], T(0, UP, 1) if bit == "1" else T(0, UP, 0)); g.step()
    for _ in range(settle):
        g.set(port[0], port[1], T(0, UP, 0)); g.step()
    return g
def score(g, target):
    miss = [k for k, v in target.items() if g.get(*cell_of(k)) != v]
    return len(target) - len(miss), miss

TBL = {"U":"1","right":"10000","up":"10001","left":"1001","down":"1010",
       "sright":"1011","sup":"1100","sleft":"1101","sdown":"1110","C":"1111"}
SYMS = ["U","up","left","down","up"]
print("Fig 46(b) as printed: %s" % "".join(TBL[s] for s in SYMS))
print()
best = []
for i, sym in enumerate(SYMS):
    for repl in ("U","up","left","down","right","sright","sup","sleft","sdown","C"):
        if repl == sym: continue
        s2 = list(SYMS); s2[i] = repl
        g = drive(build(), (2, 1), "".join(TBL[s] for s in s2))
        n, miss = score(g, FRAME_B)
        best.append((n, i, sym, repl, " ".join(s2), miss))
best.sort(reverse=True)
print("single-symbol substitutions at port (2,1), best first:")
for n, i, sym, repl, s2, miss in best[:6]:
    print("  %d of 5  pos %d: %s -> %-6s  [%s]  missed %s" % (n, i, sym, repl, s2, miss))
print()
n0, m0 = score(drive(build(), (2, 1), "".join(TBL[s] for s in SYMS)), FRAME_B)
print("as printed at port (2,1): %d of 5, missed %s" % (n0, m0))
g = drive(build(), (2, 1), "".join(TBL[s] for s in SYMS))
print("  final: %s" % show(g))
