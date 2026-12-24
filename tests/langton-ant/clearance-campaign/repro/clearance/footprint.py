import os
"""Exact geometry of the Langton highway orbit, in the (2,2)-moving frame.

Independent implementation (dict grid, no dependence on the C simulator's conventions).
Records (x,y,heading,colour_read) per step on the blank plane, finds the 104-step cycle,
and extracts the read set / footprint of one period.
"""
import json, sys
P = 104
DX = [0, 1, 0, -1]   # d=0 north(+y), 1 east(+x), 2 south, 3 west
DY = [1, 0, -1, 0]

def run(steps, grid=None, start=(0, 0, 0)):
    g = {} if grid is None else dict(grid)
    x, y, d = start
    trace = []
    for t in range(steps):
        c = g.get((x, y), 0)
        trace.append((x, y, d, c))
        if c == 0:
            d = (d + 1) & 3
        else:
            d = (d + 3) & 3
        g[(x, y)] = 1 - c
        x += DX[d]; y += DY[d]
    return g, trace, (x, y, d)

def find_cycle(trace):
    """first t0 with position drift (2,2) per 104 steps and identical (colour,heading) pattern
    for 3 consecutive periods."""
    pos = [(t[0], t[1]) for t in trace]
    n = len(trace)
    for t0 in range(0, n - 4 * P):
        dx = pos[t0 + P][0] - pos[t0][0]; dy = pos[t0 + P][1] - pos[t0][1]
        if dx == 0 and dy == 0:
            continue
        ok = True
        for b in range(3):
            for j in range(P):
                a = t0 + b * P + j; bb = a + P
                if pos[a][0] + dx != pos[bb][0] or pos[a][1] + dy != pos[bb][1]:
                    ok = False; break
                if trace[a][3] != trace[bb][3] or trace[a][2] != trace[bb][2]:
                    ok = False; break
            if not ok: break
        if ok:
            return t0, (dx, dy)
    return None, None

def analyse():
    steps = 12000
    g, trace, end = run(steps)
    t0, drift = find_cycle(trace)
    if t0 is None:
        print("NO CYCLE FOUND"); return
    x0, y0, d0, _ = trace[t0]
    per = trace[t0:t0 + P]
    cells = {}
    for (x, y, d, c) in per:
        cells.setdefault((x - x0, y - y0), []).append((c, d))
    xs = [k[0] for k in cells]; ys = [k[1] for k in cells]
    # drift direction (1,1)/sqrt2 : along = (x+y)/sqrt2, across = (x-y)/sqrt2
    along = [(k[0] + k[1]) / 2 ** 0.5 for k in cells]
    across = [(k[0] - k[1]) / 2 ** 0.5 for k in cells]
    mult = {k: len(v) for k, v in cells.items()}
    out = {
        "onset_t0": t0,
        "drift_per_period": drift,
        "blank_plane_onset_standard": 9977,
        "n_cells_read_per_period": len(cells),
        "n_steps_per_period": P,
        "visit_multiplicities": sorted(set(mult.values())),
        "all_even": all(m % 2 == 0 for m in mult.values()),
        "x_range": [min(xs), max(xs)], "x_extent": max(xs) - min(xs) + 1,
        "y_range": [min(ys), max(ys)], "y_extent": max(ys) - min(ys) + 1,
        "across_extent_cells": max(across) - min(across),
        "along_extent_cells": max(along) - min(along),
        "max_chebyshev_from_start": max(max(abs(x), abs(y)) for (x, y) in cells),
    }
    print(json.dumps(out, indent=1))
    # black cells laid down by one period, in frame coords
    laid = {}
    for (x, y, d, c) in per:
        laid[(x - x0, y - y0)] = 1
    print("cells flipped in the period:", len(laid))
    # frame pattern check: configuration (2,2)-periodic in lab coords?
    lab = {}
    for (px, py), v in g.items():
        lab[((px) % 2, (py) % 2)] = lab.get(((px) % 2, (py) % 2), 0)  # placeholder
    # proper check: sample window around the ant at t0, compare colours mod (2,2)
    winsize = 60
    bad = 0; checked = 0
    for dy_ in range(-winsize, winsize + 1):
        for dx_ in range(-winsize, winsize + 1):
            p = (x0 + dx_, y0 + dy_)
            q = (p[0] + 2, p[1] + 2)
            checked += 1
            if g.get(p, 0) != g.get(q, 0):
                bad += 1
    print("frame (2,2)-periodicity: mismatching pairs %d of %d" % (bad, checked))
    json.dump({"summary": out,
               "footprint_cells": sorted([[k[0], k[1], mult[k]] for k in cells]),
               "flipped_cells": sorted([[k[0], k[1]] for k in laid])},
              open(os.path.join(os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", "..")), "clearance_repro/clearance/footprint.json"), "w"), indent=1)

analyse()
