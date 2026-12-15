import json, glob, os, math, collections
HERE = os.path.dirname(os.path.abspath(__file__))
base = os.path.normpath(os.path.join(HERE, '../../clearance-campaign/repro/clearance/out'))
runs=collections.defaultdict(lambda: collections.defaultdict(list))
for f in glob.glob(base+'/T_k*_m*.jsonl'):
    nm=os.path.basename(f)[2:-6]
    try: kpart,mpart=nm.split('_m')
    except: continue
    k=int(kpart[1:]); m=int(mpart)
    for line in open(f):
        line=line.strip()
        if not line: continue
        try: d=json.loads(line)
        except: continue
        runs[k][m].append(d.get('maxstreak',0))
def x50(ms, r):
    ks=sorted(ms)
    ps=[]
    for m in ks:
        v=ms[m]; ps.append((m, sum(1 for x in v if x>=r)/len(v), len(v)))
    for (m1,p1,_),(m2,p2,_) in zip(ps,ps[1:]):
        if p1>=0.5>p2 or (p1<0.5<=p2):
            return m1+(0.5-p1)*(m2-m1)/(p2-p1)
    return None
print("k  m-values  n/runs  x50(r=2)  residual=x50-10  x50(r=6)")
for k in sorted(runs):
    ms=runs[k]; n=sum(len(v) for v in ms.values())
    a=x50(ms,2); b=x50(ms,6)
    print(f"{k:4d} {len(ms):3d} {n:5d}   {('%.2f'%a) if a else '-':>7}  {('%.2f'%(a-10.0)) if a else '-':>7}   {('%.2f'%b) if b else '-':>7}")
