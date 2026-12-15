"""Fig. 47 frames (c), (d), (e), with the corrected geometry and a port sweep per stage.

Read at 1200 dpi, the column is five frames, each 3 cells in row 1 and 2 in row 2 with the
row-2 block offset one column right (so its cells are under B1 and C1):

  (a)  =>  =>  =>   /  ->  up
  (b)  =>  =>  down-special / ->  up
  (c)  =>  =>  down-special / up  left-special
  (d)  =>  ->  down         / up  delta
  (e)  =>  =>  gamma        / up  delta

Strings, decoded with the p. 275 table:
  (b) U down-special              = 1 1110          = 11110
  (c) U left-special U up         = 1 1101 1 10001  = 1101110001
  (d) U right down delta          = 1 10000 1010 d
  (e) U right U gamma             = 1 10000 1 g
with delta = gamma = U for the withdrawal, so (d) = 11000010101 and (e) = 11000011.
"""
import sys
sys.path.insert(0, "/downloads/vn/code")
from vn29 import *
R, UP, L, DN = 0, 1, 2, 3
SR, SU, SL, SD = T(1,R,0), T(1,UP,0), T(1,L,0), T(1,DN,0)
OR, OU, OL, OD = T(0,R,0), T(0,UP,0), T(0,L,0), T(0,DN,0)
def e(s): return s + 1
FRAMES = {
 "a": {(0,0):SR,(0,1):SR,(0,2):SR,(1,1):OR,(1,2):OU},
 "b": {(0,0):SR,(0,1):SR,(0,2):SD,(1,1):OR,(1,2):OU},
 "c": {(0,0):SR,(0,1):SR,(0,2):SD,(1,1):OU,(1,2):SL},
 "d": {(0,0):SR,(0,1):OR,(0,2):OD,(1,1):OU,(1,2):U},
 "e": {(0,0):SR,(0,1):SR,(0,2):U,(1,1):OU,(1,2):U},
}
SEQ = {"b":"11110", "c":"1101110001", "d":"11000010101", "e":"11000011"}
PORTS = [(r,c) for r in range(-1,4) for c in range(-1,4)]
STATES = [("ord-up",e(OU),OU),("ord-right",e(OR),OR),("ord-left",e(OL),OL),("ord-down",e(OD),OD),
          ("spc-right",e(SR),SR),("spc-up",e(SU),SU),("spc-left",e(SL),SL),("spc-down",e(SD),SD)]
def show(g):
    return "  ".join(" ".join("%-6s" % NAMES[g.get(r,c)] for c in range(3)) for r in (0,1))
def drive(g, port, on, off, seq, settle=16):
    for bit in seq:
        g.set(port[0], port[1], on if bit=="1" else off); g.step()
    for _ in range(settle):
        g.set(port[0], port[1], off); g.step()
    return g
def score(g, t):
    miss=[(k,NAMES[g.get(*k)],NAMES[v]) for k,v in t.items() if g.get(*k)!=v]
    return len(t)-len(miss), len(t), miss
def main():
    for stage in ("b","c","d","e"):
        prev = chr(ord(stage)-1)
        target = FRAMES[stage]
        best=(0,None)
        for port in PORTS:
            if port in FRAMES[prev]: continue
            for name,on,off in STATES:
                g = drive(Grid(dict(FRAMES[prev])), port, on, off, SEQ[stage])
                n,t,m = score(g,target)
                if n>best[0]: best=(n,(port,name,m,show(g)))
        n,info = best
        print("(%s) <- (%s), string %s" % (stage, prev, SEQ[stage]))
        print("   best %d of %d" % (n, len(target)))
        if info:
            print("   port %s %s" % (info[0], info[1]))
            print("   result %s" % info[3])
            print("   target %s" % show(Grid(dict(target))))
            if info[2]: print("   missed %s" % info[2])
        print()
if __name__=="__main__":
    main()
