import os
"""What the highway requires to be white: the must-be-white footprint, measured exactly.

Run the blank plane to the cycle, then follow 200 periods. At every step record the cell read
and the colour read. A cell read as white must BE white; a cell read as black is one the road
itself laid. In the co-moving frame the road drifts along the diagonal, so the quantity that
matters for a corridor with axis-aligned walls is the extent of the must-be-white set in x.
"""
import json, math
P = 104
DX = [0, 1, 0, -1]; DY = [1, 0, -1, 0]

def run(steps, g=None, start=(0, 0, 0), rec=None):
    g = {} if g is None else g
    x, y, d = start
    for t in range(steps):
        c = g.get((x, y), 0)
        if rec is not None: rec.append((x, y, d, c))
        d = (d + 1) & 3 if c == 0 else (d + 3) & 3
        g[(x, y)] = 1 - c
        x += DX[d]; y += DY[d]
    return g, (x, y, d)

# to the cycle
g, _ = run(9977)
x0, y0, d0 = 0, 0, 0
# ant position at t0 = 9977: replay to get it
g2 = {}
x, y, d = 0, 0, 0
for t in range(9977):
    c = g2.get((x, y), 0)
    d = (d + 1) & 3 if c == 0 else (d + 3) & 3
    g2[(x, y)] = 1 - c
    x += DX[d]; y += DY[d]
x0, y0, d0 = x, y, d
print("ant at cycle start:", x0, y0, d0)

rec = []
run(200 * P, g2, (x0, y0, d0), rec)
print("steps recorded:", len(rec))
# per-period stats
white = {}; black = {}
for i, (x, y, d, c) in enumerate(rec):
    p = i // P
    # frame coords: subtract the drift accumulated before this period
    fx = x - p * (-2); fy = y - p * (-2)   # drift is (-2,-2) per period
    (white if c == 0 else black).setdefault(p, set()).add((fx, fy))

# consistency of the frame sets across periods
wsets = [frozenset(white[p]) for p in range(200)]
bsets = [frozenset(black[p]) for p in range(200)]
print("must-be-white set constant across periods:", len(set(wsets)) == 1, "size", len(wsets[0]))
print("must-be-black set constant across periods:", len(set(bsets)) == 1, "size", len(bsets[0]))
W = sorted(wsets[0]); B = sorted(bsets[0])
xs = [p[0] for p in W]; ys = [p[1] for p in W]
across = sorted((p[0] - p[1]) / math.sqrt(2) for p in W)
print("W x range", min(xs), max(xs), "extent", max(xs) - min(xs) + 1)
print("W y range", min(ys), max(ys), "extent", max(ys) - min(ys) + 1)
print("W across (perp to drift) width %.3f" % (max(across) - min(across)))
print("W x extent * sqrt2 = %.2f" % ((max(xs) - min(xs) + 1) * math.sqrt(2)))
# the same for the union of white and the ant's own path
axs = [p[0] for p in W + B]; ays = [p[1] for p in W + B]
print("all-read x extent", max(axs) - min(axs) + 1, "y extent", max(ays) - min(ays) + 1)
json.dump({"white": W, "black": B}, open(os.path.join(os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", "..")), "clearance_repro/clearance/band.json"), "w"))
print("W:", W)
