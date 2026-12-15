"""The working feeds from portsearch2, scored against the WHOLE printed frame."""
import sys
sys.path.insert(0, "/downloads/vn/code")
exec(open("portsearch2.py").read().split('if __name__ ==')[0])
def full(g, target):
    miss = [k for k, v in target.items() if g.get(*cell_of(k)) != v]
    return len(target) - len(miss), len(target), miss
print("Fig 46, whole frame (b), the feeds that drive A1 and B1 correctly:")
for pos, nm in (((-1,1),"ord-DN"), ((0,2),"ord-L")):
    st = dict((n,(o,f)) for n,o,f in PS)[nm]
    g = G(F46A)
    for s in S46: drive(g, pos, st[0], st[1], s)
    print("  port %-8s %-7s -> whole frame (b) %d of %d, missed %s" % (pos, nm, *full(g, F46B)))
print()
print("Fig 48, whole frame (b), the feeds that drive A1 and B1 correctly:")
for pos, nm in (((-1,1),"ord-DN"), ((0,2),"ord-L"), ((1,2),"ord-L"),
                ((2,0),"ord-R"), ((2,2),"ord-L"), ((3,1),"ord-UP")):
    st = dict((n,(o,f)) for n,o,f in PS)[nm]
    g = G(F48A)
    for s in S48: drive(g, pos, st[0], st[1], s)
    print("  port %-8s %-7s -> whole frame (b) %d of %d, missed %s" % (pos, nm, *full(g, F48B)))
