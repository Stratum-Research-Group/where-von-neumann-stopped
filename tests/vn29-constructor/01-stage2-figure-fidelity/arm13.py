"""Fig. 48, vertical retreat, transcribed at 600 dpi from book p.369, and driven.

Frames, 2 columns (A,B) x 3 rows (1,2,3); row 3 exists only in column B:

  (a) A1 =>  B1 =>          ports: s   at the left of row 2 (A2's left)
      A2 up  B2 up                  s'/o at the left of row 3, column A
      B3 up                         o'   below B3
  (b) "U <- U down U =>" into o or o'  -> A1 down, B1 left, A2 =>, B2 up, B3 up
  (c) "U up U <- U gamma" into s or s' -> A1 gamma, B1 left, A2 =>, B2 up, B3 up
  (d) "U up delta" into o or o'        -> A1 gamma, B1 delta, A2 =>, B2 up, B3 up
  (e) "U =>" into s or s'              -> A1 gamma, B1 delta, A2 =>, B2 =>, B3 up

Two things this settles at once:

1. Fig. 48(a) is EXACTLY Fig. 46(c): A1 =>, B1 =>, A2 up, B2 up, B3 up. The vertical
   advance ends in the state the vertical retreat starts from, which cross-validates the
   staging found in arm46_findings.txt.

2. The port labelled s'/o sits at the LEFT OF ROW 3 IN COLUMN A, which is the cell directly
   below A2. So the feed into A2's column IS drawn, in Fig. 48. The "Fig. 46 is a crop"
   reading in arm46_findings.txt is withdrawn: the port set is s (left of A2), s'/o (left of
   row 3, column A), o' (below B3). arm4.py drove the o port at (2,0), which is exactly
   s'/o, and got 2 of 5. So the 4-of-5 at (2,1) in arm9-arm12 was reaching a state by
   coincidence, not by correct port placement.
"""
import sys
sys.path.insert(0, "/downloads/vn/code")
from vn29 import *
R, UP, L, DN = 0, 1, 2, 3
COL = {"A": 0, "B": 1}
def cell_of(n): return (int(n[1]) - 1, COL[n[0]])
def G(d): return Grid({cell_of(k): v for k, v in d.items() if v != U})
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

SR, SUP, SL, SDN, C = T(1,R,0), T(1,UP,0), T(1,L,0), T(1,DN,0), T(1,0,1)
OU, OL, OR, ODN = T(0,UP,0), T(0,L,0), T(0,R,0), T(0,DN,0)
F48A = {"A1": SR, "B1": SR, "A2": OU, "B2": OU, "B3": OU}
F48B = {"A1": ODN, "B1": OL, "A2": SR, "B2": OU, "B3": OU}
F48C = {"A1": None, "B1": OL, "A2": SR, "B2": OU, "B3": OU}   # gamma, driven as U
F48D = {"A1": None, "B1": None, "A2": SR, "B2": OU, "B3": OU}
F48E = {"A1": None, "B1": None, "A2": SR, "B2": SR, "B3": OU}
TBL = {"U":"1","right":"10000","up":"10001","left":"1001","down":"1010",
       "sright":"1011","sup":"1100","sleft":"1101","sdown":"1110","C":"1111"}
S_B = ["U","left","U","down","U","sright"]
S_C = ["U","up","U","left","U","U"]
S_D = ["U","up","U"]
S_E = ["U","sright"]

def mk(syms): return "".join(TBL[s] for s in syms)

def main():
    print("Fig 48(a) == Fig 46(c)?  ", show(G(F48A)))
    print()
    for name, syms, port, on, off, tgt in (
        ("(b)", S_B, (2, 0), OU, T(0,UP,0), F48B),
        ("(c)", S_C, (1, -1), SR, T(1,R,0), F48C),
        ("(d)", S_D, (2, 0), OU, T(0,UP,0), F48D),
        ("(e)", S_E, (1, -1), SR, T(1,R,0), F48E),
    ):
        g = drive(G(F48A), port, on, off, mk(syms))
        n, m = score(g, tgt)
        print("%s %-28s into %-8s -> %d of 5, missed %s" % (name, mk(syms), port, n, m))
        print("     %s" % show(g))
    print()
    print("staged (b)(c)(d)(e) from (a):")
    g = G(F48A)
    for syms, port, on, off in ((S_B,(2,0),OU,T(0,UP,0)), (S_C,(1,-1),SR,T(1,R,0)),
                                (S_D,(2,0),OU,T(0,UP,0)), (S_E,(1,-1),SR,T(1,R,0))):
        drive(g, port, on, off, mk(syms))
    n, m = score(g, F48E)
    print("  vs frame (e): %d of 5, missed %s" % (n, m))
    print("  %s" % show(g))

if __name__ == "__main__":
    main()
