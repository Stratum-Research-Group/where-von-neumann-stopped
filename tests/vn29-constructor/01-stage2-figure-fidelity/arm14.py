"""Every arm test so far drove ONE port at a time. p.279 says otherwise.

  "Thus this operation (L1) is accomplished by sending a sequence into u, then a sequence
   into v, another sequence into u, and another sequence into v. Since the absence of a
   stimulus is represented by "0," this operation can be accomplished by sending
   simultaneously a sequence into u and a sequence into v; see the example of Figure 14 and
   Section 2.8.3."

If the arm's operations are of that kind, then a one-port harness is the wrong harness, and
every score reported so far is against it. This tests two ports driven in the same steps.
"""
import sys
sys.path.insert(0, "/downloads/vn/code")
from vn29 import *
R, UP, L, DN = 0, 1, 2, 3
COL = {"A": 0, "B": 1}
def cell_of(n): return (int(n[1]) - 1, COL[n[0]])
def G(d): return Grid({cell_of(k): v for k, v in d.items() if v != U})
def show(g): return " | ".join(" ".join("%-4s" % NAMES[g.get(r, c)] for c in range(2)) for r in (0, 1, 2))
def score(g, t):
    miss = [k for k, v in t.items() if v is not None and g.get(*cell_of(k)) != v]
    tot = sum(1 for v in t.values() if v is not None)
    return tot - len(miss), tot, miss

def drive2(g, p1, s1, p2, s2, settle=16):
    n = max(len(s1), len(s2))
    s1 = s1.ljust(n, "0"); s2 = s2.ljust(n, "0")
    for i in range(n):
        g.set(p1[0], p1[1], s1[i] == "1"); g.set(p2[0], p2[1], s2[i] == "1")
        g.step()
    for _ in range(settle):
        g.set(p1[0], p1[1], False); g.set(p2[0], p2[1], False); g.step()
    return g

def drive1(g, p, seq, settle=16):
    for bit in seq:
        g.set(p[0], p[1], bit == "1"); g.step()
    for _ in range(settle):
        g.set(p[0], p[1], False); g.step()
    return g

SR, OU, OL, ODN, OR = T(1,R,0), T(0,UP,0), T(0,L,0), T(0,DN,0), T(0,R,0)
# Fig 48
F48A = {"A1": SR, "B1": SR, "A2": OU, "B2": OU, "B3": OU}
F48C = {"A1": None, "B1": OL, "A2": SR, "B2": OU, "B3": OU}
F48E = {"A1": None, "B1": None, "A2": SR, "B2": SR, "B3": OU}
# Fig 46
F46A = {"A1": U, "B1": U, "A2": SR, "B2": SR, "B3": OU}
F46B = {"A1": ODN, "B1": OL, "A2": OU, "B2": OU, "B3": OU}
F46C = {"A1": SR, "B1": SR, "A2": OU, "B2": OU, "B3": OU}
TBL = {"U":"1","right":"10000","up":"10001","left":"1001","down":"1010",
       "sright":"1011","sup":"1100","sleft":"1101","sdown":"1110","C":"1111"}
def mk(x): return "".join(TBL[s] for s in x)

S48B = mk(["U","left","U","down","U","sright"])
S48C = mk(["U","up","U","left","U","U"])
S48D = mk(["U","up","U"])
S48E = mk(["U","sright"])
S46B = mk(["U","up","left","down","up"])
S46C = mk(["U","sright","U","sright"])
O_PORT, S_PORT = (2, 0), (1, -1)     # the ports Figs 46 and 48 label

print("Fig 48, single port (as reported before):")
g = drive1(G(F48A), O_PORT, S48B); print("  (b) alone        ", score(g, F48C), show(g))
print()
print("Fig 48, TWO ports at once:")
for label, a, b in (("(b)||(c)", S48B, S48C), ("(b)||(d)", S48B, S48D),
                    ("(c)||(d)", S48C, S48D), ("(b)||(c)||zeros", S48B, S48C)):
    g = drive2(G(F48A), O_PORT, a, S_PORT, b)
    n, t, m = score(g, F48E)
    print("  %-16s vs frame (e): %d of %d, missed %s | %s" % (label, n, t, m, show(g)))
print()
print("Fig 46, TWO ports at once:")
for label, a, b in (("(b)||(c)", S46B, S46C),):
    g = drive2(G(F46A), O_PORT, a, S_PORT, b)
    n, t, m = score(g, F46C)
    print("  %-16s vs frame (c): %d of %d, missed %s | %s" % (label, n, t, m, show(g)))
    n, t, m = score(g, F46B)
    print("  %-16s vs frame (b): %d of %d, missed %s" % (label, n, t, m))
