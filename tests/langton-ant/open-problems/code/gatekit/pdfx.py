"""Extract cell lattices from the Gajardo-Moreira-Goles (2002) vector preprint.

The preprint's gate drawings are vector: grid lines, filled cells and hatch strokes are
separate paths, so the lattice pitch and each cell's fill come off the drawing exactly.
"""
import numpy as np
from PIL import Image

def render(pdf, page, dpi=600):
    import subprocess, tempfile, os
    d = tempfile.mkdtemp()
    subprocess.run(["pdftoppm","-f",str(page),"-l",str(page),"-r",str(dpi),"-png",pdf,
                    os.path.join(d,"p")], check=True)
    fn = [f for f in os.listdir(d) if f.endswith(".png")][0]
    return np.array(Image.open(os.path.join(d,fn)).convert("L"))

def grid_lines(sub, lo=120, hi=200, thr=0.45):
    g = (sub>lo)&(sub<hi)
    def runs(p):
        idx = np.where(p>thr)[0]
        if len(idx)==0: return np.array([])
        out=[]; s=idx[0]; prev=idx[0]
        for v in idx[1:]:
            if v-prev>2: out.append((s+prev)/2.0); s=v
            prev=v
        out.append((s+prev)/2.0); return np.array(out)
    return runs(g.mean(0)), runs(g.mean(1))

def fit_phase(pos):
    i = np.arange(len(pos))
    A = np.vstack([np.ones_like(i), i]).T
    (x0,p),res,*_ = np.linalg.lstsq(A, pos, rcond=None)
    pred = x0 + p*i
    return float(x0), float(p), float(np.max(np.abs(pred-pos)))

def cells_from_patch(sub, cx, cy):
    out = {}
    for j in range(len(cy)-1):
        for i in range(len(cx)-1):
            x0,x1 = cx[i], cx[i+1]; y0,y1 = cy[j], cy[j+1]
            ix0 = int(round(x0 + 0.28*(x1-x0))); ix1 = int(round(x0 + 0.72*(x1-x0)))
            iy0 = int(round(y0 + 0.28*(y1-y0))); iy1 = int(round(y0 + 0.72*(y1-y0)))
            patch = sub[iy0:iy1+1, ix0:ix1+1]
            if patch.size==0: continue
            v = patch.ravel()
            f_dark = float((v<64).mean()); f_mid = float(((v>=64)&(v<120)).mean())
            f_light = float((v>=200).mean())
            if f_mid > 0.5: kind="body"
            elif f_dark > 0.04 and f_mid < 0.25: kind="hatch"
            elif f_light > 0.85: kind="empty"
            else: kind="other"
            out[(i,j)] = dict(kind=kind, f_dark=f_dark, f_mid=f_mid, f_light=f_light)
    return out

def robust_grid(pos, tol=0.35):
    """Fit an evenly spaced lattice to detected line positions, tolerating missed/spurious lines."""
    if len(pos)<3: return np.array([]), 0.0
    d = np.diff(pos); p = float(np.median(d[d>np.median(d)*0.5]))
    i = np.round((pos-pos[0])/p).astype(int)
    keep = np.ones(len(pos), bool)
    for _ in range(3):
        A = np.vstack([np.ones(keep.sum()), i[keep]]).T
        (x0,pp),_,*_ = np.linalg.lstsq(A, pos[keep], rcond=None)
        r = np.abs(x0 + pp*i - pos)
        keep = r < tol*pp
    n = int(i.max())+1
    return x0 + pp*np.arange(n), float(pp)

def extract(page, bbox, verbose=False):
    sub = page[bbox[1]:bbox[3], bbox[0]:bbox[2]]
    cx,cy = grid_lines(sub)
    gx,px = robust_grid(cx); gy,py = robust_grid(cy)
    cells = cells_from_patch(sub, gx, gy)
    body = {k:1 for k,v in cells.items() if v["kind"]=="body"}
    hatch = [k for k,v in cells.items() if v["kind"]=="hatch"]
    other = [k for k,v in cells.items() if v["kind"]=="other"]
    if verbose:
        print(f"  grid {len(gx)}x{len(gy)} pitch {px:.2f},{py:.2f} body={len(body)} hatch={len(hatch)} other={len(other)}")
        if other: print("  other cells:", other[:10])
    return dict(body=body, hatch=hatch, other=other, gx=gx, gy=gy, px=px, py=py, cells=cells)
