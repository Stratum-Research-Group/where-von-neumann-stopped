import os
import json
P=104; DX=[0,1,0,-1]; DY=[1,0,-1,0]
def adv(g,x,y,d,steps):
    for _ in range(steps):
        c=g.get((x,y),0); d=(d+1)&3 if c==0 else (d+3)&3; g[(x,y)]=1-c; x+=DX[d]; y+=DY[d]
    return x,y,d
g={}
x,y,d=adv(g,0,0,0,9977)
base=dict(g); x0,y0,d0=x,y,d
print("ant at cycle start:",x0,y0,d0)
def readset(state,x0,y0,d0,periods):
    s=set(); xx,yy,dd=x0,y0,d0; gg=dict(state)
    for i in range(periods*P):
        c=gg.get((xx,yy),0)
        if i<P: s.add((xx-x0,yy-y0))
        dd=(dd+1)&3 if c==0 else (dd+3)&3; gg[(xx,yy)]=1-c; xx+=DX[dd]; yy+=DY[dd]
    return s,gg
s1,_=readset(base,x0,y0,d0,1)
# state one period later
g2=dict(base); x1,y1,d1=adv(g2,x0,y0,d0,P)
s2,_=readset(g2,x1,y1,d1,1)
print("read set from cycle start:",len(s1)," from one period later:",len(s2))
print("x range",min(p[0] for p in s1),max(p[0] for p in s1)," y range",min(p[1] for p in s1),max(p[1] for p in s1))
tr=[( (p[0]-p[1])/2**0.5 ) for p in s1]
print("transverse extent %.3f cells ; strip width needed %.3f" % (max(tr)-min(tr),(max(tr)-min(tr))*2**0.5))
def maxstreak(state,x,y,d,periods):
    hist=[]; gg=dict(state)
    for _ in range(periods*P+2*P):
        c=gg.get((x,y),0); d=(d+1)&3 if c==0 else (d+3)&3; gg[(x,y)]=1-c; x+=DX[d]; y+=DY[d]; hist.append((x,y))
    st=best=0; prev=None
    for k in range(2*P,len(hist),P):
        a=hist[k-2*P:k-P]; b=hist[k-P:k]
        dx=b[0][0]-a[0][0]; dy=b[0][1]-a[0][1]
        ok=(dx or dy) and all(a[j][0]+dx==b[j][0] and a[j][1]+dy==b[j][1] for j in range(P))
        if ok and prev==(dx,dy): st+=1
        elif ok: st=1
        else: st=0
        prev=(dx,dy) if ok else None; best=max(best,st)
    return best
print("baseline (state at cycle start, 60 periods):",maxstreak(base,x0,y0,d0,60))
brk=0
for (dx,dy) in sorted(s1):
    gg=dict(base); c=(x0+dx,y0+dy); gg[c]=1-gg.get(c,0)
    s=maxstreak(gg,x0,y0,d0,60)
    if s<60: brk+=1
print("read-set cells whose flip breaks the orbit within 60 periods: %d of %d"%(brk,len(s1)))
# off-band control: |dx-dy|>16 -> outside the swept band
ctrl=[(dx,dy) for dx in range(-25,26) for dy in range(-25,26) if abs(dx-dy)>16 and (dx,dy) not in s1]
import random; random.seed(1); ctrl=random.sample(ctrl,60)
surv=0
for (dx,dy) in ctrl:
    gg=dict(base); c=(x0+dx,y0+dy); gg[c]=1-gg.get(c,0)
    if maxstreak(gg,x0,y0,d0,60)>=60: surv+=1
print("off-band control cells (|dx-dy|>16) whose flip leaves the orbit intact: %d of %d"%(surv,len(ctrl)))
json.dump({"read_set":sorted(map(list,s1)),"n":len(s1)},open(os.path.join(os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", "..")), "clearance_repro/clearance/readset.json"),"w"))
