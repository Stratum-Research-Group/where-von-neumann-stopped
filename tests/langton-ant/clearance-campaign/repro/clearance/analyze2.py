import os
import json, glob, numpy as np
OUT=os.path.join(os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", "..")), "clearance_repro/clearance/out")
SIZES=[8,16,32,64,128,256,512]
def load(p): return [json.loads(l) for l in open(p) if l.strip()]
def cells(k):
    d={}
    for f in glob.glob(f"{OUT}/T_k{k}_m*.jsonl"):
        m=int(f.split("_m")[1].split(".")[0]); d[m]=load(f)
    return d
def irls(m,n,k,iters=60):
    m=np.asarray(m,float);n=np.asarray(n,float);k=np.asarray(k,float)
    X=np.column_stack([np.ones_like(m),m]); beta=np.array([-5.0,0.25])
    for _ in range(iters):
        z=np.clip(X@beta,-30,30); p=1/(1+np.exp(-z)); w=n*p*(1-p)
        if w.sum()<=1e-9: return None
        zz=z+(k-n*p)/np.maximum(w,1e-12)
        try: bn=np.linalg.solve((X.T*w)@X,(X.T*w)@zz)
        except np.linalg.LinAlgError: return None
        if not np.all(np.isfinite(bn)): return None
        if np.max(np.abs(bn-beta))<1e-10: beta=bn;break
        beta=bn
    return beta if beta[1]>1e-6 else None
def cross(ms,fr):
    for i in range(len(ms)-1):
        a,b=fr[i],fr[i+1]
        if a<0.5<=b: return ms[i]+(0.5-a)/(b-a)*(ms[i+1]-ms[i])
        if a==0.5: return float(ms[i])
    return None
def boot(ms,data,reps=800,seed=3):
    import random; rng=random.Random(seed); out=[]
    for _ in range(reps):
        fr=[]
        for v in data:
            bs=[rng.choice(v) for _ in range(len(v))]; fr.append(sum(bs)/len(bs))
        c=cross(ms,fr)
        if c is not None: out.append(c)
    out.sort()
    if not out: return None,None
    return out[int(0.025*len(out))],out[int(0.975*len(out))]
RL=[2,3,4,5,6,7,8,10]
res={}
for k in SIZES:
    d=cells(k); ms=sorted(d); res[k]={}
    print(f"\n-- k={k}  n/corridor={len(d[ms[0]])} cap={d[ms[0]][0]['cap']}")
    print("   m  :"+"".join(f"{m:5d}" for m in ms))
    for r in RL:
        fr=[sum(1 for x in d[m] if x["maxstreak"]>=r)/len(d[m]) for m in ms]
        c=cross(ms,fr); lo,hi=boot(ms,[[1 if x["maxstreak"]>=r else 0 for x in d[m]] for m in ms])
        b=irls(ms,[len(d[m]) for m in ms],[sum(1 for x in d[m] if x["maxstreak"]>=r) for m in ms])
        lg=(-b[0]/b[1]) if b is not None else None
        res[k][r]={"x50":c,"lo":lo,"hi":hi,"logit":lg,"width":(4.0/b[1] if b is not None else None)}
        print(f"  r={r:2d} :"+"".join(f"{v:5.2f}" for v in fr)+f"   50%={c if c else float('nan'):.2f} [{lo if lo else float('nan'):.2f},{hi if hi else float('nan'):.2f}] logit={lg if lg else float('nan'):.2f}")
    med=[np.median([x["maxstreak"] for x in d[m]]) for m in ms]
    print("  med :"+"".join(f"{v:5.1f}" for v in med))
    print("  q90 :"+"".join(f"{np.percentile([x['maxstreak'] for x in d[m]],90):5.1f}" for m in ms))
json.dump({str(k):{str(r):res[k][r] for r in RL} for k in SIZES},open(os.path.join(os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", "..")), "clearance_repro/clearance/x50_by_r.json"),"w"),indent=1)
print("\n== slope dm*/dr, cells per required period ==")
for k in SIZES:
    pts=[(r,res[k][r]["x50"]) for r in RL if res[k][r]["x50"] is not None]
    if len(pts)>=3:
        rr=np.array([p[0] for p in pts],float); xx=np.array([p[1] for p in pts],float)
        A=np.column_stack([np.ones_like(rr),rr]); sol,_,_,_=np.linalg.lstsq(A,xx,rcond=None)
        print(f"k={k:4d}  m*(r) = {sol[0]:.2f} + {sol[1]:.3f} r    over r={pts[0][0]}..{pts[-1][0]}")
print("\n== r=6 threshold vs k ==")
for k in SIZES:
    v=res[k][6]; print(f"k={k:4d}  {v['x50']:.2f} [{v['lo']:.2f},{v['hi']:.2f}]  logit={v['logit']}")
