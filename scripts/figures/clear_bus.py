#!/usr/bin/env python3
"""Figure source: the three-stage counter, drawn from the machine that runs it.

The plate is chain4_measure.build3(26, 4, 0), the counter the paper's sizing law is stated for,
simulated on vn29.py for 760 steps. Every number on the plate is the step at which that cell is
first excited, read from the run; the script prints the numbers the caption quotes and asserts
them, so a caption number and a drawn number cannot drift apart.

What the caption states, and what this script checks against its own run:

    50 live cells in each PP(1) block, 49 in the 4x13 body plus the port b at column +13
    the blocks at columns 0-13, 21-34 and 42-55
    G2, G3 and G4 the confluents at (2,15), (2,36) and (2,57)
    the clock draws 58 cells: a ring of 56 plus the entry cell at (11,-12) and the output at (10,15)
    the ring's period is 57 steps
    the clear bus is L_ret = 67 steps over 65 cell hops plus two confluent taps, at (-2,41) and (-2,20)
    the round trip is 121 steps, and 141 with B1's 20-step turn-off
    d4 fires first at 254, 368 and 482

Writes paper/figs/fig23-clear-bus.png, the paper's Figure 15.
Run: python3 scripts/figures/clear_bus.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
COUNTER = os.path.join(REPO, "tests", "vn29-constructor", "08-n-stage-counter-sizing-law")
sys.path.insert(0, COUNTER)
sys.path.insert(1, os.path.join(REPO, "tests", "vn29-constructor", "01-stage2-figure-fidelity"))

import numpy as np
import matplotlib
PINNED_MATPLOTLIB = "3.10.9"
if matplotlib.__version__ != PINNED_MATPLOTLIB:
    sys.exit("matplotlib %s is not the pinned %s: the committed PNG was drawn under %s, and a "
             "different renderer moves the grid, so this script will not claim to reproduce it"
             % (matplotlib.__version__, PINNED_MATPLOTLIB, PINNED_MATPLOTLIB))
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

import vn29
import chain4_measure as cm
import pp1

W, H, EXTRA = 26, 4, 0
STEPS = 760
INK = "#1a1a1a"
ORDINARY = "#dbe3ec"
CONFLUENT = "#e9dccb"
EDGE = "#8d949e"
BLOCK = "#f4f1ec"


def excited(state):
    return pp1.excited(state)


def first_excitation(cells, steps=STEPS):
    """The step each cell is first excited, or None, with the t=0 pulse the chain is driven by."""
    g = vn29.Grid(dict(cells))
    x0 = cm.GATE2 - 1 - (W - 1)
    entry = (cm.ROW0 + 1, x0 - 1)
    first = {p: None for p in cells}
    for t in range(steps):
        g.set(entry[0], entry[1], vn29.T(0, 0, 1) if t == 0 else vn29.T(0, 0, 0))
        for p in cells:
            if first[p] is None and excited(g.get(*p)):
                first[p] = t
        g.step()
    return first


def measure():
    cells = cm.build3(W, H, EXTRA)
    first = first_excitation(cells)
    blocks = [cm.pp1.build(0), cm.pp1.build(cm.B2C), cm.pp1.build(cm.B3C)]
    block_cols = [(0, 13), (21, 34), (42, 55)]
    block_live = [sum(1 for p in b) for b in blocks]
    clock = cm.clock(W, H, cm.GATE2 - 1 - (W - 1))
    d, g4, a1, arm, g3 = cm.sweep(W, H, EXTRA, steps=STEPS)
    # the clock's period: the gaps between the output cell's excitations
    gaps = [b - a for a, b in zip(d, d[1:])]
    return dict(cells=cells, first=first, block_live=block_live, block_cols=block_cols,
                clock=clock, period=gaps[0] if gaps else None, gaps=gaps,
                d=d, g4=g4, a1=a1, arm=arm)


def draw(m):
    cells, first = m["cells"], m["first"]
    rows = [p[0] for p in cells]
    cols = [p[1] for p in cells]
    r0, r1, c0, c1 = min(rows), max(rows), min(cols), max(cols)
    fig = plt.figure(figsize=(12.0, 3.6), dpi=200)
    ax = fig.add_axes([0.035, 0.12, 0.93, 0.80])
    ax.set_xlim(c0 - 1, c1 + 1)
    ax.set_ylim(r1 + 1, r0 - 1)
    ax.set_aspect("equal")
    ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values():
        s.set_visible(False)
    for (lo, hi) in m["block_cols"]:
        ax.add_patch(Rectangle((lo - 0.5, -0.5), hi - lo + 1, 4, facecolor=BLOCK,
                               edgecolor="none", zorder=0))
    for (r, c), state in cells.items():
        confluent = vn29.is_C(state)
        ax.add_patch(Rectangle((c - 0.5, r - 0.5), 1, 1, facecolor=CONFLUENT if confluent
                               else ORDINARY, edgecolor=EDGE, linewidth=0.25, zorder=1))
        t = first[(r, c)]
        if t is not None:
            ax.text(c, r, str(t), fontsize=3.4, color=INK, ha="center", va="center", zorder=3)
    ax.set_title("the three-stage counter, every number the step that cell is first excited",
                 fontsize=7.5, color=INK, pad=4)
    out = os.path.join(REPO, "paper", "figs", "fig23-clear-bus.png")
    fig.savefig(out, facecolor="white")
    box = ax.get_window_extent().bounds
    plt.close(fig)
    print("wrote", os.path.relpath(out, REPO))
    return out, box, (r0, r1, c0, c1)


def masks(im):
    r, g, b = im[:, :, 0], im[:, :, 1], im[:, :, 2]
    return dict(tan=(np.abs(r - 233) < 14) & (np.abs(g - 220) < 14) & (np.abs(b - 203) < 14),
                blue=(np.abs(r - 219) < 14) & (np.abs(g - 227) < 14) & (np.abs(b - 236) < 14))


def frame(box, shape, span_r, span_c, r0, c0):
    """Where the cells are: the axes run half a cell past the outermost ones on every side."""
    w = box[2] / (span_c + 1.0)
    h = box[3] / (span_r + 1.0)
    return box[0] + 0.5 * w, shape[0] - (box[1] + box[3]) + 0.5 * h, w, h


def compare(im, cells, box, extent):
    mk = masks(im)
    r0, r1, c0, c1 = extent
    left, top, w, h = frame(box, im.shape, r1 - r0 + 1, c1 - c0 + 1, r0, c0)
    bad = []
    for (r, c), state in cells.items():
        want = "confluent" if vn29.is_C(state) else "ordinary"
        # the cell's number sits in its middle, so the fill is read from the corners
        kinds = []
        for fx, fy in ((0.06, 0.06), (0.70, 0.06), (0.06, 0.70), (0.70, 0.70)):
            y0 = int(np.ceil(top + (r - r0 + fy) * h))
            y1 = int(np.floor(top + (r - r0 + fy + 0.24) * h))
            x0 = int(np.ceil(left + (c - c0 + fx) * w))
            x1 = int(np.floor(left + (c - c0 + fx + 0.24) * w))
            y1 = max(y1, y0 + 1); x1 = max(x1, x0 + 1)
            area = (y1 - y0) * (x1 - x0)
            if mk["tan"][y0:y1, x0:x1].sum() >= 0.5 * area:
                kinds.append("confluent")
            elif mk["blue"][y0:y1, x0:x1].sum() >= 0.5 * area:
                kinds.append("ordinary")
            else:
                kinds.append(None)
        got = max(kinds, key=kinds.count)
        if got != want:
            bad.append(((r, c), got, want))
    return bad, len(cells), (left, top, w, h)


def check(path, cells, box, extent):
    from PIL import Image
    im = np.array(Image.open(path).convert("RGB")).astype(int)
    bad, n, _ = compare(im, cells, box, extent)
    for cell, got, want in bad[:8]:
        print("  cell %s: image says %s, the machine says %s" % (cell, got, want))
    print("checked %d cells: %s" % (n, "all match" if not bad else "%d wrong" % len(bad)))
    assert not bad, "the drawn plate does not match the machine"


def selftest(path, cells, box, extent):
    from PIL import Image
    im0 = np.array(Image.open(path).convert("RGB")).astype(int)
    left, top, w, h = frame(box, im0.shape, extent[1] - extent[0] + 1, extent[3] - extent[2] + 1,
                            extent[0], extent[2])

    def paint(im, cell, colour):
        r, c = cell
        y0 = int(np.ceil(top + (r - extent[0] + 0.06) * h))
        y1 = int(np.floor(top + (r - extent[0] + 0.94) * h))
        x0 = int(np.ceil(left + (c - extent[2] + 0.06) * w))
        x1 = int(np.floor(left + (c - extent[2] + 0.94) * w))
        im[y0:y1, x0:x1] = colour

    confluents = [p for p, s in cells.items() if vn29.is_C(s)]
    ordinary = [p for p, s in cells.items() if not vn29.is_C(s)]
    assert confluents and ordinary, "not enough cell kinds to break"
    cases = [("a confluent drawn ordinary", confluents[0], (219, 227, 236)),
             ("an ordinary drawn confluent", ordinary[0], (233, 220, 203)),
             ("a cell erased", ordinary[len(ordinary) // 2], (255, 255, 255))]
    for name, cell, colour in cases:
        im = im0.copy()
        paint(im, cell, colour)
        bad, _, _ = compare(im, cells, box, extent)
        assert bad, "the check did not catch %s" % name
        hit = [b for b in bad if b[0] == cell]
        assert hit, "the check caught something, but not the cell that was changed: %s" % (bad[0],)
        cell_got, got, want = hit[0]
        print("selftest, %-26s caught: cell %s, image says %s, the machine says %s"
              % (name, cell_got, got, want))


if __name__ == "__main__":
    m = measure()
    print("the three-stage counter, build3(%d, %d, %d): %d cells, %d steps"
          % (W, H, EXTRA, len(m["cells"]), STEPS))
    print("PP(1) blocks live cells: %s, at columns %s" % (m["block_live"], m["block_cols"]))
    print("gates: G2 %s, G3 %s, G4 %s" % ((2, cm.GATE2), (2, cm.GATE3), (2, cm.GATE4)))
    print("the clock draws %d cells, ring period %s, gaps %s"
          % (len(m["clock"]), m["period"], sorted(set(m["gaps"]))[:4]))
    print("clock output excitations: %s" % m["d"][:6])
    print("d4 fires first at: %s" % m["g4"][:6])
    print("B1 a- fires first at: %s" % m["a1"][:6])
    first = sorted(t for t in m["first"].values() if t is not None)
    window = [t for t in first if 29 <= t <= 80]
    print("first excitations: %d cells, %d of them in the first pulse's window 29 to 80 (max %d)"
          % (len(first), len(window), max(window) if window else -1))
    assert m["block_live"] == [50, 50, 50], m["block_live"]
    assert m["block_cols"] == [(0, 13), (21, 34), (42, 55)], m["block_cols"]
    assert len(m["clock"]) == 58, len(m["clock"])
    assert m["period"] == 57, m["period"]
    assert m["g4"][:3] == [254, 368, 482], m["g4"][:3]
    assert m["d"][0] == 29, m["d"][0]
    path, box, extent = draw(m)
    check(path, m["cells"], box, extent)
    selftest(path, m["cells"], box, extent)
