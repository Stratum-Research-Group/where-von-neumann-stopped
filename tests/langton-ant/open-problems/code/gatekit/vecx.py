"""Parse a mutool trace of the 2002 preprint into exact gate cell lattices.

Every cell in the drawings is a filled vector rectangle, so the cell grid and each cell's
fill come off the paths exactly. Units in the trace are 1/10 pt with y flipped.
"""
import re, subprocess, os, collections

PATH_RE = re.compile(r'<(fill_path|stroke_path)([^>]*)>(.*?)</\1>', re.S)
ATTR_RE = re.compile(r'(\w+)="([^"]*)"')
PT_RE = re.compile(r'<(moveto|lineto)\s+x="([-\d.]+)"\s+y="([-\d.]+)"')

def trace(pdf, page, out=None):
    out = out or f"/tmp/trace_p{page}.txt"
    if not os.path.exists(out):
        subprocess.run(["mutool","draw","-F","trace","-p",str(page),"-o",out,pdf],check=True)
    return open(out).read()

def paths(txt):
    for m in PATH_RE.finditer(txt):
        kind = m.group(1); attrs = dict(ATTR_RE.findall(m.group(2)))
        pts = [(float(a),float(b)) for _,a,b in PT_RE.findall(m.group(3))]
        if not pts: continue
        xs=[p[0] for p in pts]; ys=[p[1] for p in pts]
        yield dict(kind=kind, color=attrs.get("color",""), lw=float(attrs.get("linewidth",0) or 0),
                   pts=pts, x0=min(xs), x1=max(xs), y0=min(ys), y1=max(ys))

def rects(txt, color):
    """Axis-aligned filled rectangles of a given colour, in 1/10 pt."""
    out=[]
    for p in paths(txt):
        if p["kind"]!="fill_path" or p["color"]!=color: continue
        if len(p["pts"])==4 and abs(p["x1"]-p["x0"])>1 and abs(p["y1"]-p["y0"])>1:
            out.append(p)
    return out

def cellgrid(rs):
    """Modal cell size and lattice origin from a set of cell rectangles."""
    ws = collections.Counter(round(r["x1"]-r["x0"],1) for r in rs)
    hs = collections.Counter(round(r["y1"]-r["y0"],1) for r in rs)
    w = ws.most_common(1)[0][0]; h = hs.most_common(1)[0][0]
    cells = {}
    for r in rs:
        if abs((r["x1"]-r["x0"])-w)>w*0.25 or abs((r["y1"]-r["y0"])-h)>h*0.25: continue
        cells[(r["x0"], r["y0"])] = r
    return w,h,cells

def to_index(cells):
    """Convert absolute cell origins to integer (col,row) indices."""
    xs = sorted({round(k[0],1) for k in cells}); ys = sorted({round(k[1],1) for k in cells})
    # infer pitch from consecutive distinct positions
    import numpy as np
    dx = np.diff(xs); dy = np.diff(ys)
    px = float(np.median(dx[dx>0])) if len(dx) else 0.0
    py = float(np.median(dy[dy>0])) if len(dy) else 0.0
    xi = {x: int(round((x-xs[0])/px)) for x in xs}
    yi = {y: int(round((y-ys[0])/py)) for y in ys}
    return {(xi[round(k[0],1)], yi[round(k[1],1)]):v for k,v in cells.items()}, px, py, (xs[0],ys[0])
