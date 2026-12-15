"""Fig. 46 at 1200 dpi with its row and column labels visible, so the ports can be placed.

The page labels the columns A, B and the rows 1, 2, 3, which removes the guessing:

  (a) A1 U   B1 U            ports: s    at the left of row 2   -> (1,-1)
      A2 =>  B2 =>                   s'/o at the left of row 3   -> (2, 0)
      B3 up                          o'   below B3               -> (3, 1)
  (b) A1 down  B1 left
      A2 up    B2 up
      B3 up

My earlier drives used (2,0) and (2,1) as the o port.  (2,1) is B3 itself, not a port at all,
which is why a drive from there scored 4 of 5 and looked like a near miss: it was exciting a
cell of the arm directly.
"""
import sys
sys.path.insert(0, "/downloads/vn/code")
from vn29 import *
R, UP, L, DN = 0, 1, 2, 3
SR, SU, SL, SD = T(1,R,0), T(1,UP,0), T(1,L,0), T(1,DN,0)
OR, OU, OL, OD = T(0,R,0), T(0,UP,0), T(0,L,0), T(0,DN,0)
def e(s): return s + 1
A1,B1,A2,B2,B3 = (0,0),(0,1),(1,0),(1,1),(2,1)
FRAME_A = {A1:U, B1:U, A2:SR, B2:SR, B3:OU}
FRAME_B = {A1:OD, B1:OL, A2:OU, B2:OU, B3:OU}
FRAME_C = {A1:SR, B1:SR, A2:OU, B2:OU, B3:OU}
SEQ_B = "1"+"10001"+"1001"+"1010"+"10001"      # U up left down up
SEQ_C = "1"+"1011"+"1"+"1011"                   # U sright U sright
def show(g):
    return ("A1 %-6s B1 %-6s | A2 %-6s B2 %-6s | B3 %-6s"
            % tuple(NAMES[g.get(*p)] for p in (A1,B1,A2,B2,B3)))
def drive(g, port, on, off, seq, settle=16):
    for bit in seq:
        g.set(port[0], port[1], on if bit=="1" else off); g.step()
    for _ in range(settle):
        g.set(port[0], port[1], off); g.step()
    return g
def score(g, t):
    miss=[(k,NAMES[g.get(*k)],NAMES[v]) for k,v in t.items() if g.get(*k)!=v]
    return len(t)-len(miss), miss
PORTS = {"s (left of row 2)": ((1,-1), e(OR), OR, e(SR), SR),
         "s'/o (left of row 3)": ((2,0), e(OR), OR, e(SR), SR),
         "o' (below B3)": ((3,1), e(OU), OU, e(SU), SU)}
def main():
    print("frame (a): %s" % show(Grid({k:v for k,v in FRAME_A.items() if v!=U})))
    print()
    print("stage (b), string %s (U up left down up)" % SEQ_B)
    best=(0,None)
    for name,(port,oon,ooff,son,soff) in PORTS.items():
        for on,off,klass in ((oon,ooff,"ordinary"),(son,soff,"special")):
            g = drive(Grid({k:v for k,v in FRAME_A.items() if v!=U}), port, on, off, SEQ_B)
            n,m = score(g, FRAME_B)
            print("  into %-24s as %-8s -> %d of 5  %s%s"
                  % (name, klass, n, show(g), ("  missed %s"%m) if m else ""))
            if n>best[0]: best=(n,(name,port,on,off,klass))
    print()
    n,(name,port,on,off,klass) = best
    print("best stage (b): %d of 5 into %s as %s" % (n,name,klass))
    if n==5:
        print("  then stage (c), string %s" % SEQ_C)
        g = drive(Grid({k:v for k,v in FRAME_A.items() if v!=U}), port, on, off, SEQ_B)
        for cname,(cport,coon,cooff,cson,csoff) in PORTS.items():
            for con,coff2,ck in ((coon,cooff,"ordinary"),(cson,csoff,"special")):
                g2 = drive(Grid(dict(g.cells)), cport, con, coff2, SEQ_C)
                n2,m2 = score(g2, FRAME_C)
                print("    into %-24s as %-8s -> %d of 5  %s%s"
                      % (cname, ck, n2, show(g2), ("  missed %s"%m2) if m2 else ""))
if __name__=="__main__":
    main()
