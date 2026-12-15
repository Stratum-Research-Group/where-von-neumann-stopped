"""Exhaustive port search: can ANY feed point drive the far-end cells of the arm?

The claim under test (from fig4849_reading.txt): the arm's rows are fed from their left ends,
the figures label inputs for rows 2 and 3, and the row the retreat must alter (row 1) has no
input drawn. If a feed exists anywhere that works, the claim weakens to "the figures are
incomplete". If none exists, it strengthens to "the arm as drawn cannot do it".

Search space, stated so the result is checkable:
  positions: every cell in a one-cell margin around the drawn cells, i.e. rows -1..3 and
             columns -1..2, excluding the drawn cells themselves  (20 candidates)
  port states: 4 directions x 2 kinds (ordinary, special) x (on, off) = 8 port states
  so 160 single-port configurations per operation, each driven with the printed strings in
  the printed order and settled, then scored against the printed final frame.
"""
import sys, itertools
sys.path.insert(0, "/downloads/vn/code")
from vn29 import *
R, UP, L, DN = 0, 1, 2, 3
COL = {"A": 0, "B": 1}
def cell_of(n): return (int(n[1]) - 1, COL[n[0]])
def G(d): return Grid({cell_of(k): v for k, v in d.items() if v != U})
def show(g, drawn):
    rows = []
    for r in range(-1, 4):
        rows.append(" ".join("%-4s" % (NAMES[g.get(r, c)] if (r, c) in drawn else ".") for c in range(-1, 3)))
    return " | ".join(rows)

SR, SUP, SL, SDN, C = T(1,R,0), T(1,UP,0), T(1,L,0), T(1,DN,0), T(1,0,1)
OU, OL, OR, ODN = T(0,UP,0), T(0,L,0), T(0,R,0), T(0,DN,0)

# ---- Fig 46, vertical advance: (a) -> string (b) into o, then (c) into s
F46A = {"A1": U, "B1": U, "A2": SR, "B2": SR, "B3": OU}
F46C = {"A1": SR, "B1": SR, "A2": OU, "B2": OU, "B3": OU}
F46B = {"A1": ODN, "B1": OL, "A2": OU, "B2": OU, "B3": OU}
# ---- Fig 48, vertical retreat: (a) -> (b),(c),(d),(e)
F48A = {"A1": SR, "B1": SR, "A2": OU, "B2": OU, "B3": OU}
F48E = {"A1": None, "B1": None, "A2": SR, "B2": SR, "B3": OU}
TBL = {"U":"1","right":"10000","up":"10001","left":"1001","down":"1010",
       "sright":"1011","sup":"1100","sleft":"1101","sdown":"1110","C":"1111"}
def mk(x): return "".join(TBL[s] for s in x)
S46 = [mk(["U","up","left","down","up"]), mk(["U","sright","U","sright"])]
S48 = [mk(["U","left","U","down","U","sright"]), mk(["U","up","U","left","U","U"]),
       mk(["U","up","U"]), mk(["U","sright"])]

PORTSTATES = []
for kind, u in (("ord", 0), ("spc", 1)):
    for dname, d in (("R", R), ("UP", UP), ("L", L), ("DN", DN)):
        PORTSTATES.append(("%s-%s" % (kind, dname), T(u, d, 1), T(u, d, 0)))

def drive(g, port, on, off, seq, settle=16):
    for bit in seq:
        g.set(port[0], port[1], on if bit == "1" else off); g.step()
    for _ in range(settle):
        g.set(port[0], port[1], off); g.step()
    return g

def score(g, t):
    keys = [k for k, v in t.items() if v is not None]
    miss = [k for k in keys if g.get(*cell_of(k)) != t[k]]
    return len(keys) - len(miss), len(keys), miss

def candidates(drawn):
    out = []
    for r in range(-1, 4):
        for c in range(-1, 3):
            if (r, c) in drawn: continue
            if any((r+dr, c+dc) in drawn for dr, dc in ((1,0),(-1,0),(0,1),(0,-1))):
                out.append((r, c))
    return out

def search(name, frame_a, target, strings, same_port=True):
    drawn = set(cell_of(k) for k in frame_a)
    cands = candidates(drawn)
    best = []
    if same_port:
        for pos in cands:
            for pname, on, off in PORTSTATES:
                g = G(frame_a)
                for s in strings:
                    drive(g, pos, on, off, s)
                n, t, m = score(g, target)
                best.append((n, pos, pname, m))
    best.sort(reverse=True)
    print("== %s: %d candidate positions x %d port states = %d configurations"
          % (name, len(cands), len(PORTSTATES), len(cands) * len(PORTSTATES)))
    top = best[0][0]
    ntop = len([b for b in best if b[0] == top])
    print("   best score %d of %d; configurations reaching it: %d" % (top, len([k for k,v in target.items() if v is not None]), ntop))
    for n, pos, pname, m in best[:6]:
        inside = "DRAWN" if pos in drawn else ("margin" if pos in cands else "outside")
        print("     %d  port %-8s %-8s missed %s" % (n, pos, pname, m))
    return best, drawn

if __name__ == "__main__":
    b46, d46 = search("Fig 46 vertical advance (b) then (c), one feed point", F46A, F46C, S46)
    print()
    b48, d48 = search("Fig 48 vertical retreat (b)(c)(d)(e), one feed point", F48A, F48E, S48)
