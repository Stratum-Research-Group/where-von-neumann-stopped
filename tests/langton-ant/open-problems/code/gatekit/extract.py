"""Cell-level transcription of a drawn gate from the 600 dpi render.

Grid lines are detected as the mid-grey lines that span the figure; cells are the boxes between
consecutive detected lines, so no pitch model can drift. A cell is body when its interior is the
fill grey, a register cell when it carries the hatch, empty otherwise. Annotation strokes are
outlines with no fill, so the fill under them is still read.
"""
import numpy as np
from PIL import Image

UNIT_PX = 600/720.0
def trace_to_px(x, y):
    return x*UNIT_PX, (7920-y)*UNIT_PX

def patch(page, tbox, pad=6):
    x0,y0 = trace_to_px(tbox[0], tbox[3]); x1,y1 = trace_to_px(tbox[2], tbox[1])
    return page[int(y0)-pad:int(y1)+pad, int(x0)-pad:int(x1)+pad]

def detect(sub, lo=120, hi=200, thr=0.55):
    g=(sub>lo)&(sub<hi)
    def runs(p):
        idx=np.where(p>thr)[0]
        if len(idx)==0: return []
        out=[]; s=idx[0]; prev=idx[0]
        for v in idx[1:]:
            if v-prev>2: out.append((s+prev)/2.0); s=v
            prev=v
        out.append((s+prev)/2.0); return out
    return runs(g.mean(0)), runs(g.mean(1))

def fill_gaps(pos):
    """Insert a line where the drawing's grid skipped one (a gap of about two pitches)."""
    out=[pos[0]]
    for a,b in zip(pos, pos[1:]):
        d=b-a
        p=np.median(np.diff(pos))
        k=int(round(d/p))
        for m in range(1,max(k,1)):
            out.append(a+m*d/k)
        out.append(b)
    return out

def classify(sub, cx, cy):
    cells={}
    for j in range(len(cy)-1):
        for i in range(len(cx)-1):
            a,b = cx[i], cx[i+1]; c,d = cy[j], cy[j+1]
            ia=int(a+0.30*(b-a)); ib=int(a+0.70*(b-a)); ja=int(c+0.30*(d-c)); jb=int(c+0.70*(d-c)) if False else int(c+0.70*(d-c))
            p=sub[ja:jb+1, ia:ib+1]
            if p.size==0: continue
            v=p.ravel()
            fd=float((v<64).mean()); fm=float(((v>=64)&(v<120)).mean()); fl=float((v>=200).mean())
            kind = "body" if fm>0.5 else ("hatch" if (fd>0.05 and fm<0.25 and fl>0.3) else ("empty" if fl>0.85 else "other"))
            cells[(i,j)]=dict(kind=kind, fd=fd, fm=fm, fl=fl)
    return cells

def transcribe(page, tbox):
    sub=patch(page,tbox)
    cx,cy=detect(sub); cx=fill_gaps(cx); cy=fill_gaps(cy)
    return dict(cells=classify(sub,cx,cy), nx=len(cx), ny=len(cy), cx=cx, cy=cy)
