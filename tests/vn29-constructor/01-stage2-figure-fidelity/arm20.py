"""Fig. 46(b): the string and the frame reconcile exactly if the leading U is an up.

The frame's five cells end as {down, left, up, up, up}.  The string as printed is
U, up, left, down, up = {U, up, up, left, down}.  The multisets differ in exactly one place:
the string has a U where the frame has an up.  Replace the leading U with up and the two match
symbol for symbol.  So the prediction is testable: drive up, up, left, down, up and see whether
frame (b) comes out.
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
TBL = {"U":"1","right":"10000","up":"10001","left":"1001","down":"1010",
       "sright":"1011","sup":"1100","sleft":"1101","sdown":"1110","C":"1111"}
def mk(x): return "".join(TBL[s] for s in x)
def show(g):
    return ("A1 %-6s B1 %-6s | A2 %-6s B2 %-6s | B3 %-6s"
            % tuple(NAMES[g.get(*p)] for p in (A1,B1,A2,B2,B3)))
def drive(g, port, on, off, seq, settle=16):
    for bit in seq:
        g.set(port[0], port[1], on if bit=="1" else off); g.step()
    for _ in range(settle):
        g.set(port[0], port[1], off); g.step()
    return g
def drive2(g, p1, s1, p2, s2, settle=16):
    n=max(len(s1),len(s2)); s1=s1.ljust(n,"0"); s2=s2.ljust(n,"0")
    for i in range(n):
        g.set(p1[0],p1[1], e(OR) if s1[i]=="1" else OR)
        g.set(p2[0],p2[1], e(OR) if s2[i]=="1" else OR)
        g.step()
    for _ in range(settle):
        g.set(p1[0],p1[1],OR); g.set(p2[0],p2[1],OR); g.step()
    return g
def score(g,t):
    miss=[(k,NAMES[g.get(*k)],NAMES[v]) for k,v in t.items() if g.get(*k)!=v]
    return len(t)-len(miss), miss
def main():
    S, SP, O = (1,-1), (2,0), (3,1)
    variants = {
      "as printed U up left down up": mk(["U","up","left","down","up"]),
      "leading up: up up left down up": mk(["up","up","left","down","up"]),
      "leading down: down up left down up": mk(["down","up","left","down","up"]),
    }
    for label, seq in variants.items():
        print(label)
        best=(0,None)
        for pname, port in (("s",S),("s'/o",SP),("o'",O)):
            g = drive(Grid({k:v for k,v in FRAME_A.items() if v!=U}), port, e(OR), OR, seq)
            n,m = score(g,FRAME_B)
            print("   single into %-5s -> %d of 5  %s%s" % (pname,n,show(g),("  missed %s"%m) if m else ""))
            if n>best[0]: best=(n,(pname,m,show(g)))
        for p1n,p1,p2n,p2 in (("s","s'/o",S,SP),):
            pass
        g = drive2(Grid({k:v for k,v in FRAME_A.items() if v!=U}), S, seq, SP, seq)
        n,m = score(g,FRAME_B)
        print("   two ports s + s'/o -> %d of 5  %s%s" % (n,show(g),("  missed %s"%m) if m else ""))
        if n>best[0]: best=(n,("s+s'/o",m,show(g)))
        g = drive2(Grid({k:v for k,v in FRAME_A.items() if v!=U}), SP, seq, O, seq)
        n,m = score(g,FRAME_B)
        print("   two ports s'/o + o' -> %d of 5  %s%s" % (n,show(g),("  missed %s"%m) if m else ""))
        if n>best[0]: best=(n,("s'/o+o'",m,show(g)))
        print("   best %d of 5 %s" % (best[0], best[1][0] if best[1] else ""))
        print()
if __name__=="__main__":
    main()
