"""Transcribe a drawn gate from the 2002 preprint's vector content.

The lattice comes off the drawing: body cells are merged filled rectangles whose edges all sit
on lattice lines, so the edges of every fill (and of every thick white register strip) give the
lattice. A single pitch per axis is then fitted to those edges and every rectangle is snapped to
integer cell indices, which is exact where a raster classifier would have to guess.
"""
import re, collections, numpy as np
from .vecx import paths

def page_body(txt, page):
    parts = re.split(r'<page number="(\d+)"', txt)
    return parts[parts.index(str(page))+1]

def fit_pitch(pos, lo=30.0, hi=80.0, step=0.01):
    pos = np.array(sorted(pos), float)
    best=(1e18, None)
    for p in np.arange(lo,hi,step):
        i = np.round((pos-pos[0])/p)
        A = np.vstack([np.ones_like(i), i]).T
        (x0,pp),_,*_ = np.linalg.lstsq(A, pos, rcond=None)
        r = x0 + pp*i - pos
        s = float((r**2).mean())
        if s < best[0]: best=(s, (x0, pp))
    return best[1], best[0]

def window_paths(ps, win, pad=8):
    return [p for p in ps if p["x0"]>=win[0]-pad and p["x1"]<=win[2]+pad
            and p["y0"]>=win[1]-pad and p["y1"]<=win[3]+pad]

def transcribe(ps, win, body_colours, verbose=False):
    W = window_paths(ps, win)
    xs=[]; ys=[]
    for p in W:
        if p["kind"]=="fill_path" and p["color"] in body_colours and len(p["pts"])==4:
            xs += [p["x0"],p["x1"]]; ys += [p["y0"],p["y1"]]
        if p["kind"]=="stroke_path" and p["color"]=="1 1 1 0" and p["lw"]>=4 and len(p["pts"])==4:
            xs += [p["x0"],p["x1"]]; ys += [p["y0"],p["y1"]]
    (x0,px),sx = fit_pitch(xs); (y0,py),sy = fit_pitch(ys)
    def ix(v): return int(round((v-x0)/px))
    def iy(v): return int(round((v-y0)/py))
    def okx(v): return abs(x0+px*ix(v)-v) < 0.22*px
    def oky(v): return abs(y0+py*iy(v)-v) < 0.22*py
    body=set(); white=set(); bad=[]
    for p in W:
        if p["kind"]=="fill_path" and p["color"] in body_colours and len(p["pts"])==4:
            if not (okx(p["x0"]) and okx(p["x1"]) and oky(p["y0"]) and oky(p["y1"])):
                bad.append(("body",round(p["x0"],1),round(p["x1"],1),round(p["y0"],1),round(p["y1"],1))); continue
            for i in range(ix(p["x0"]), ix(p["x1"])):
                for j in range(iy(p["y0"]), iy(p["y1"])): body.add((i,j))
        if p["kind"]=="stroke_path" and p["color"]=="1 1 1 0" and p["lw"]>=4 and len(p["pts"])==4:
            if not (okx(p["x0"]) and okx(p["x1"]) and oky(p["y0"]) and oky(p["y1"])): continue
            for i in range(ix(p["x0"]), ix(p["x1"])):
                for j in range(iy(p["y0"]), iy(p["y1"])): white.add((i,j))
    if verbose:
        print(f"   pitch {px:.3f} x {py:.3f} (pt {px/10:.4f} x {py/10:.4f})  rms {sx:.4f}/{sy:.4f}  bad {len(bad)}")
        if bad: print("   unsnapped:", bad[:6])
    return dict(body=body, white=white, px=px, py=py, x0=x0, y0=y0, bad=bad)
