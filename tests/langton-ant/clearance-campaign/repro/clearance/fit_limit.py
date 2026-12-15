import json, numpy as np
from scipy.optimize import least_squares
x=json.load(open("x50_by_r.json"))
ks=[8,16,32,64,128,256,512]
def vals(r):
    return np.array([x[str(k)][str(r)]["x50"] for k in ks]), np.array([x[str(k)][str(r)]["lo"] for k in ks]), np.array([x[str(k)][str(r)]["hi"] for k in ks])
def fit(m,se=None):
    k=np.array(ks,float)
    def res(t):
        mi,c,a=t
        return (mi + c*k**(-a) - m)/(se if se is not None else 1.0)
    best=None
    for a0 in [0.2,0.4,0.7,1.0]:
        r=least_squares(res,[15.0,20.0,a0],bounds=([8,0.0,0.01],[30,200,4.0]))
        if best is None or r.cost<best.cost: best=r
    return best.x, best.cost
for r in [2,4,6,8,10]:
    m,lo,hi=vals(r); se=(hi-lo)/3.92
    (mi,c,a),cost=fit(m,se)
    print(f"r={r}: m*(k) = {mi:.2f} + {c:.1f} k^-{a:.2f}   (rms {np.sqrt(cost/len(ks)):.2f} cells)")
    # monte carlo on the interval
    rng=np.random.default_rng(5); out=[]
    for _ in range(600):
        s=m+rng.normal(0,1,len(m))*se
        (mi2,_,_),_=fit(s,None); out.append(mi2)
    out.sort(); print(f"      m_inf 95% interval [{out[15]:.2f}, {out[585]:.2f}]")
m,lo,hi=vals(6); se=(hi-lo)/3.92
(mi,c,a),_=fit(m,se)
print("\nr=6 summary: limit %.2f, amplitude %.1f, exponent %.2f"%(mi,c,a))
# also: power law in log
k=np.array(ks,float)
A=np.column_stack([np.ones_like(k),1/np.log(k)])
sol,_,_,_=np.linalg.lstsq(A,m,rcond=None)
print("alternative 1/log k fit: m_inf=%.2f, c=%.1f"%(sol[0],sol[1]))
json.dump({"limit_r6":float(mi),"amp":float(c),"alpha":float(a)},open("limit_fit.json","w"))
