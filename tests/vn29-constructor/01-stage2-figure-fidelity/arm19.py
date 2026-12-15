"""Fig. 46 stage (b) driven into TWO ports at once.

One port at a time cannot do it: into s (ordinary) A2 reaches ordinary-up but A1, B1 and B2
do not; into s'/o (ordinary) A1, B1, B2 and B3 are right but A2 ends ordinary-right instead of
ordinary-up. The two halves are complementary, which is what p.279 says about such operations:
a sequence into u, then into v, then into u, then into v can be sent as two sequences at once.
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
SEQ_B = "1100011001101010001"
def show(g):
    return ("A1 %-6s B1 %-6s | A2 %-6s B2 %-6s | B3 %-6s"
            % tuple(NAMES[g.get(*p)] for p in (A1,B1,A2,B2,B3)))
def drive2(g, p1, s1, p2, s2, settle=16):
    n = max(len(s1), len(s2)); s1=s1.ljust(n,"0"); s2=s2.ljust(n,"0")
    for i in range(n):
        g.set(p1[0], p1[1], e(OR) if s1[i]=="1" else OR)
        g.set(p2[0], p2[1], e(OR) if s2[i]=="1" else OR)
        g.step()
    for _ in range(settle):
        g.set(p1[0], p1[1], OR); g.set(p2[0], p2[1], OR); g.step()
    return g
def score(g,t):
    miss=[(k,NAMES[g.get(*k)],NAMES[v]) for k,v in t.items() if g.get(*k)!=v]
    return len(t)-len(miss), miss
def main():
    S, SP, O = (1,-1), (2,0), (3,1)
    trials = []
    for shift in range(0, 6):
        s2 = "0"*shift + SEQ_B
        trials.append(("s + s'/o, s' delayed %d" % shift, S, SEQ_B, SP, s2))
        trials.append(("s + o', s' delayed %d" % shift, S, SEQ_B, O, s2))
        trials.append(("s'/o + o', o' delayed %d" % shift, SP, SEQ_B, O, s2))
        trials.append(("s'/o + o', s'/o delayed %d" % shift, SP, s2, O, SEQ_B))
    best=(0,None)
    for label,p1,s1,p2,s2 in trials:
        g = drive2(Grid({k:v for k,v in FRAME_A.items() if v!=U}), p1,s1,p2,s2)
        n,m = score(g,FRAME_B)
        if n>best[0]: best=(n,(label,m,show(g)))
        if n>=4: print("  %-28s -> %d of 5  %s%s" % (label,n,show(g),("  missed %s"%m) if m else ""))
    n,(label,m,res) = best
    print()
    print("best: %d of 5, %s" % (n,label))
    print("  %s" % res)
    if m: print("  missed %s" % m)
if __name__=="__main__":
    main()
