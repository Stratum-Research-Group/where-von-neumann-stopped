"""Does ANY pair of feed points drive the far-end cells A1 and B1 to their printed states?

This is the parent's question, stated so the answer is binary: the far-end cells are the two
the failing operations must change, so the score that matters is whether A1 and B1 reach
their printed values, not the total.

Search space: every adjacent margin cell (9 positions) x 8 port states = 72 feeds; all
unordered pairs = 2556; each pair driven with the printed strings in the printed order.
"""
import sys, itertools
sys.path.insert(0, "/downloads/vn/code")
from vn29 import *
R, UP, L, DN = 0, 1, 2, 3
COL = {"A": 0, "B": 1}
def cell_of(n): return (int(n[1]) - 1, COL[n[0]])
def G(d, extra=None):
    cells = {cell_of(k): v for k, v in d.items() if v != U}
    if extra: cells.update(extra)
    return Grid(cells)
SR, OU, OL, ODN, OR = T(1,R,0), T(0,UP,0), T(0,L,0), T(0,DN,0), T(0,R,0)
F46A = {"A1": U, "B1": U, "A2": SR, "B2": SR, "B3": OU}
F46B = {"A1": ODN, "B1": OL, "A2": OU, "B2": OU, "B3": OU}
F48A = {"A1": SR, "B1": SR, "A2": OU, "B2": OU, "B3": OU}
F48B = {"A1": ODN, "B1": OL, "A2": SR, "B2": OU, "B3": OU}
TBL = {"U":"1","right":"10000","up":"10001","left":"1001","down":"1010",
       "sright":"1011","sup":"1100","sleft":"1101","sdown":"1110","C":"1111"}
def mk(x): return "".join(TBL[s] for s in x)
S46 = [mk(["U","up","left","down","up"]), mk(["U","sright","U","sright"])]
S48 = [mk(["U","left","U","down","U","sright"]), mk(["U","up","U","left","U","U"]),
       mk(["U","up","U"]), mk(["U","sright"])]
PS = []
for kind, u in (("ord",0),("spc",1)):
    for dn, d in (("R",R),("UP",UP),("L",L),("DN",DN)):
        PS.append(("%s-%s" % (kind,dn), T(u,d,1), T(u,d,0)))
def drive(g, port, on, off, seq, settle=16):
    for bit in seq:
        g.set(port[0], port[1], on if bit=="1" else off); g.step()
    for _ in range(settle):
        g.set(port[0], port[1], off); g.step()
    return g
def drive2(g, p1,on1,off1, p2,on2,off2, seqs, settle=16):
    n = max(len(s) for s in seqs)
    ss = [s.ljust(n,"0") for s in seqs]
    for i in range(n):
        g.set(p1[0],p1[1], ss[0][i]=="1"); g.set(p2[0],p2[1], ss[1][i]=="1"); g.step()
    for _ in range(settle):
        g.set(p1[0],p1[1],False); g.set(p2[0],p2[1],False); g.step()
    return g
def far(g, target):
    return all(g.get(*cell_of(k)) == v for k, v in target.items())
def cands(drawn):
    return [(r,c) for r in range(-1,4) for c in range(-1,3)
            if (r,c) not in drawn and any((r+dr,c+dc) in drawn for dr,dc in ((1,0),(-1,0),(0,1),(0,-1)))]

def run(name, frame_a, target, strings, extra=None):
    drawn = set(cell_of(k) for k in frame_a)
    cands_ = cands(drawn)
    feeds = [(pos, nm, on, off) for pos in cands_ for nm, on, off in PS]
    single = []
    for pos, nm, on, off in feeds:
        g = G(frame_a, extra)
        for s in strings: drive(g, pos, on, off, s)
        single.append((far(g, target), pos, nm))
    n_single = sum(1 for ok, _, _ in single if ok)
    print("== %s" % name)
    print("   single feeds tried: %d  (positions %d x port states %d)" % (len(feeds), len(cands_), len(PS)))
    print("   single feeds that drive the far-end cells to target: %d" % n_single)
    for ok, pos, nm in single:
        if ok: print("     WORKS: port %s %s" % (pos, nm))
    if n_single == 0:
        pairs = 0; found = []
        for (p1, n1, o1, f1), (p2, n2, o2, f2) in itertools.combinations(feeds, 2):
            if p1 == p2: continue
            pairs += 1
            g = G(frame_a, extra)
            drive2(g, p1, o1, f1, p2, o2, f2, strings)
            if far(g, target):
                found.append((p1, n1, p2, n2))
        if pairs == 0:
            print("   pairs tried: not searched (no two distinct candidate positions)")
        else:
            print("   pairs tried: %d" % pairs)
        print("   pairs that drive the far-end cells to target: %d" % len(found))
        for f in found[:8]: print("     WORKS: %s %s + %s %s" % f)
    print()
    return n_single

if __name__ == "__main__":
    a = run("Fig 46 vertical advance, far-end cells A1 B1 to frame (b)", F46A, {"A1": ODN, "B1": OL}, S46)
    b = run("Fig 48 vertical retreat, far-end cells A1 B1 to frame (b)", F48A, {"A1": ODN, "B1": OL}, S48)
    c = run("Fig 46 with the arm extended left of row 1 (cell at (0,-1) ordinary-right)",
            F46A, {"A1": ODN, "B1": OL}, S46, extra={(0,-1): OR})
    d = run("Fig 48 with the arm extended left of row 1", F48A, {"A1": ODN, "B1": OL}, S48,
            extra={(0,-1): OR})
