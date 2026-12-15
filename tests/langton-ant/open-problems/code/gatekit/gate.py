"""Transcribe and run the drawn gates of Gajardo, Moreira & Goles (2002).

Validated against the paper's published numbers: the drawn AND reproduces 124, 124, 132 and 224
steps to exit on its four input pairs, once the drawing's blank row below the body is closed,
which is the correction the paper itself describes.
"""
import numpy as np
from .extract import patch, detect, fill_gaps
DX=[0,1,0,-1]; DY=[-1,0,1,0]     # N E S W, y downward

def transcribe(page, tbox):
    sub=patch(page,tbox)
    cx,cy=detect(sub); cx=fill_gaps(cx); cy=fill_gaps(cy)
    def kind(i,j):
        a,b=cx[i],cx[i+1]; c,d=cy[j],cy[j+1]
        ia=int(a+0.3*(b-a)); ib=int(a+0.7*(b-a)); ja=int(c+0.3*(d-c)); jb=int(c+0.7*(d-c))
        v=sub[ja:jb+1, ia:ib+1].ravel(); light=v[v>=64]
        med=float(np.median(light)) if light.size else 0.0; fd=float((v<64).mean())
        return 'body' if med<130 else ('hatch' if fd>0.05 else 'empty')
    cells={(i,j):kind(i,j) for j in range(len(cy)-1) for i in range(len(cx)-1)}
    return dict(cells=cells, nx=len(cx), ny=len(cy), sub=sub)

def close_rows(body, rows):
    """Drop blank lattice rows (the drawing's dashed breaks), shifting what lies below up."""
    out=set()
    for (x,y) in body:
        shift=sum(1 for r in rows if y>r)
        out.add((x,y-shift))
    return out

def run(g, body, regs, bits, entry, heading, cap=200000, exit_x=None):
    """One ant. A drawn cell is a to-right cell (colour 0); empty is to-left (colour 1)."""
    nx,ny=g["nx"],g["ny"]
    grid={c:1 for c in body}          # 1 = drawn
    for c,b in zip(regs,bits): grid[c]=b
    x,y=entry; d=heading
    for t in range(1,cap+1):
        c=grid.get((x,y),0)
        d=(d+3)%4 if c==0 else (d+1)%4
        grid[(x,y)]=1-c
        x+=DX[d]; y+=DY[d]
        if x>nx-2 or x<0 or y<0 or y>ny-2:
            return dict(steps=t,pos=(x,y),grid=grid,exited=True)
    return dict(steps=cap,pos=(x,y),grid=grid,exited=False)

def read(grid, cells): return tuple(grid.get(c,0) for c in cells)
