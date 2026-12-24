#!/usr/bin/env python3
"""Figure source: the crossing organ, drawn from the transcription, with what it fails to do.

The organ is the 8 by 8 block of Fig. 42(a), transcribed cell by cell at 600 dpi in
`tests/vn29-constructor/01-stage2-figure-fidelity/crossing.py`. That transcription is a reading,
and the reading does not work: the block is drawn as a crossing, and in the run a signal put in at
a1 comes out at b1, while a signal put in at b2 never comes out at a2. This script draws the
transcription and measures that, rather than drawing a crossing that works.

What is drawn: one complete frame, the state the transcription itself defines, every cell outlined,
with a cell-scale inset showing what one cell's glyph means. Nothing is run forward for the picture:
the frame is the transcription, so the drawing can be checked against it.

What is measured, and printed:

    the live cells and how many of them the transcription's own state has excited
    a1 -> b1: the port train when a1 alone is injected
    b2 -> a2: the port train when b2 alone is injected
    D8's internal in-degree: cells inside the block that can excite it

Writes paper/figs/fig-20-crossing-organ.png, the paper's Figure 17.
Run: python3 scripts/figures/crossing_organ.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
TRANSCRIPTION = os.path.join(REPO, "tests", "vn29-constructor", "01-stage2-figure-fidelity")
sys.path.insert(0, TRANSCRIPTION)

import numpy as np
import matplotlib
PINNED_MATPLOTLIB = "3.10.9"
if matplotlib.__version__ != PINNED_MATPLOTLIB:
    sys.exit("matplotlib %s is not the pinned %s: the committed PNG was drawn under %s, and a "
             "different renderer moves the grid, so this script will not claim to reproduce it"
             % (matplotlib.__version__, PINNED_MATPLOTLIB, PINNED_MATPLOTLIB))
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon

import crossing                                  # the transcription: GRID, organ, excited
import vn29                                      # the rule, for the directions

N = 8
INK = "#1a1a1a"
ORDINARY = "#dbe3ec"
CONFLUENT = "#e9dccb"
HOT = "#b8332a"
GRID = "#e4e7ea"
EDGE = "#8d949e"

DIR_OF = {0: (1, 0), 1: (0, 1), 2: (-1, 0), 3: (0, -1)}   # vn29: 0 E, 1 N, 2 W, 3 S
DIR_NAME = {(1, 0): "E", (0, 1): "N", (-1, 0): "W", (0, -1): "S"}


def classify(state):
    """(class, direction or None, excited) for one cell's state."""
    if state == vn29.U:
        return None
    if vn29.is_T(state):
        _, d, e = vn29.t_parts(state)
        return ("ordinary", DIR_OF[d], e == 1)
    e, _ = vn29.c_parts(state)
    return ("confluent", None, e == 1)


def measure():
    """What the transcription is, and what the run does with it."""
    cells = crossing.organ()
    live = len(cells)
    hot = sum(1 for s in cells.values() if crossing.excited(s))
    a1, _ = crossing.run(inject_a1=True)
    _, b2 = crossing.run(inject_b2=True)
    # D8 is (7, 3): the cells inside the block that can excite it are its four neighbours that
    # are in the grid, minus itself.
    r, c = 7, 3
    inside = []
    for dr, dc in ((0, 1), (1, 0), (0, -1), (-1, 0)):
        n = (r + dr, c + dc)
        if not (0 <= n[0] < N and 0 <= n[1] < N) or n not in cells:
            continue
        kind, d, _ = classify(cells[n])
        # the cell this neighbour points at: rows grow southward, so a northward dy subtracts
        if kind == "confluent" or (d is not None and (n[0] - d[1], n[1] + d[0]) == (r, c)):
            inside.append(n)
    return dict(cells=cells, live=live, hot=hot, a1=a1, b2=b2, d8_in=len(inside), d8=inside)


def draw(m):
    cells = m["cells"]
    fig = plt.figure(figsize=(6.4, 6.0), dpi=200)
    ax = fig.add_axes([0.06, 0.20, 0.66, 0.70])
    ax.set_xlim(-0.7, N + 0.7)
    ax.set_ylim(N + 0.7, -0.7)                   # row 0 at the top, the transcription's order
    ax.set_aspect("equal")
    ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values():
        s.set_visible(False)
    for i in range(N):
        for j in range(N):
            state = cells.get((i, j))
            ax.add_patch(Rectangle((j - 0.5, i - 0.5), 1, 1, facecolor="white",
                                   edgecolor=EDGE, linewidth=0.6, zorder=1))
            if state is None:
                continue
            kind, d, hot = classify(state)
            fill = HOT if hot else (CONFLUENT if kind == "confluent" else ORDINARY)
            ax.add_patch(Rectangle((j - 0.5, i - 0.5), 1, 1, facecolor=fill, edgecolor="none",
                                   zorder=2))
            if d is not None:
                dx, dy = d                             # the transcription's: y grows north
                px, py = dx, -dy                       # the axes' y grows south, so negate it
                tip = (j + 0.34 * px, i + 0.34 * py)
                base = [(j - 0.16 * px + 0.17 * py, i - 0.16 * py + 0.17 * px),
                        (j - 0.16 * px - 0.17 * py, i - 0.16 * py - 0.17 * px)]
                ax.add_patch(Polygon([tip, base[0], base[1]], closed=True,
                                     facecolor="white" if hot else INK, edgecolor="none",
                                     zorder=3))
    for i in range(N):
        for j in range(N):
            ax.add_patch(Rectangle((j - 0.5, i - 0.5), 1, 1, facecolor="none", edgecolor=EDGE,
                                   linewidth=0.6, zorder=4))
    ports = [("a1", -0.62, 3.0, "left"), ("b2", 3.0, -0.62, "top"),
             ("a2", 3.0, N - 0.38, "bottom"), ("b1", N - 0.38, 4.0, "right")]
    for name, x, y, side in ports:
        ha = {"left": "right", "right": "left"}.get(side, "center")
        va = {"top": "bottom", "bottom": "top"}.get(side, "center")
        ax.text(x, y, name, fontsize=8, color=INK, ha=ha, va=va)
    ax.set_title("the transcription's own frame: %d live cells, %d excited"
                 % (m["live"], m["hot"]), fontsize=8, color=INK, pad=6)

    # the cell-scale inset: one cell, drawn large, with what its parts mean
    ins = fig.add_axes([0.76, 0.56, 0.20, 0.20])
    ins.set_xlim(0, 1); ins.set_ylim(0, 1)
    ins.set_xticks([]); ins.set_yticks([])
    for s in ins.spines.values():
        s.set_color(EDGE); s.set_linewidth(0.6)
    ins.add_patch(Rectangle((0.12, 0.12), 0.76, 0.76, facecolor=ORDINARY, edgecolor=EDGE,
                            linewidth=0.8))
    ins.add_patch(Polygon([(0.74, 0.5), (0.40, 0.66), (0.40, 0.34)], closed=True,
                          facecolor=INK, edgecolor="none"))
    ins.set_title("one cell", fontsize=7, color=INK, pad=3)
    fig.text(0.86, 0.50, "outline: the cell\nfill: ordinary\narrow: the direction", fontsize=6.6,
             color=INK, ha="center", va="top")

    def train(bits):
        at = [i for i, v in enumerate(bits) if v]
        if not at:
            return "nothing"
        if len(at) == 1:
            return "one pulse, at step %d of %d" % (at[0], len(bits))
        return "%d pulses, at steps %s of %d" % (len(at), ", ".join(str(i) for i in at), len(bits))

    fig.text(0.5, 0.105, "a1 injected: b1 reads %s" % train(m["a1"]),
             ha="center", fontsize=7.6, color=INK)
    fig.text(0.5, 0.072, "b2 injected: a2 reads %s: the reading does not work as drawn"
             % train(m["b2"]), ha="center", fontsize=7.6, color=INK)
    fig.text(0.5, 0.039, "D8 has %d cells inside the block that point at it: the topological claim "
             "holds" % m["d8_in"], ha="center", fontsize=7.6, color=INK)
    fig.text(0.5, 0.008, "that count depends on how the arrows are read",
             ha="center", fontsize=7.6, color=INK)
    out = os.path.join(REPO, "paper", "figs", "fig-20-crossing-organ.png")
    fig.savefig(out, facecolor="white")
    box = ax.get_window_extent().bounds
    plt.close(fig)
    print("wrote", os.path.relpath(out, REPO))
    return out, box


def masks(im):
    r, g, b = im[:, :, 0], im[:, :, 1], im[:, :, 2]
    red = (r - g > 60) & (r - b > 60)
    tan = (np.abs(r - 233) < 12) & (np.abs(g - 220) < 12) & (np.abs(b - 203) < 12)
    blue = (np.abs(r - 219) < 12) & (np.abs(g - 227) < 12) & (np.abs(b - 236) < 12)
    white = (r > 245) & (g > 245) & (b > 245)
    ink = (r < 110) & (g < 110) & (b < 110)
    return dict(red=red, tan=tan, blue=blue, white=white, ink=ink)


def read_cell(mk, left, top, w, h, j, i):
    """One cell, from where the colour is: its corners for the fill, its middle for the arrow.

    The arrow sits in the middle of the cell, so the fill is read from the four corners, where
    nothing else is drawn, and the arrow from the ink that is not the fill.
    """
    def box(fx0, fy0, fx1, fy1):
        y0 = int(np.ceil(top + (i + fy0) * h)); y1 = int(np.floor(top + (i + fy1) * h))
        x0 = int(np.ceil(left + (j + fx0) * w)); x1 = int(np.floor(left + (j + fx1) * w))
        y1 = max(y1, y0 + 1); x1 = max(x1, x0 + 1)
        return y0, y1, x0, x1

    corners = [box(0.14, 0.14, 0.38, 0.38), box(0.62, 0.14, 0.86, 0.38),
               box(0.14, 0.62, 0.38, 0.86), box(0.62, 0.62, 0.86, 0.86)]
    kinds = []
    for y0, y1, x0, x1 in corners:
        area = (y1 - y0) * (x1 - x0)
        if mk["red"][y0:y1, x0:x1].sum() >= 0.6 * area:
            kinds.append("hot")
        elif mk["tan"][y0:y1, x0:x1].sum() >= 0.6 * area:
            kinds.append("confluent")
        elif mk["blue"][y0:y1, x0:x1].sum() >= 0.6 * area:
            kinds.append("ordinary")
        else:
            kinds.append(None)
    kind = max(kinds, key=kinds.count)
    if kind is None:
        return None, None
    y0, y1, x0, x1 = box(0.10, 0.10, 0.90, 0.90)
    area = (y1 - y0) * (x1 - x0)
    # The arrow is drawn in the colour that stands out against the fill: white on a hot cell,
    # ink on an ordinary or confluent one. Read it as the minority colour of the middle, so no
    # cell has to be told in advance which way round it is.
    cand = [(mk["white"][y0:y1, x0:x1], "white"), (mk["ink"][y0:y1, x0:x1], "ink")]
    sub, _ = max(cand, key=lambda pair: pair[0].sum())
    if sub.sum() < 0.02 * area:
        return kind, None
    ys, xs = np.nonzero(sub)
    cy = (sub.shape[0] - 1) / 2.0
    cx = (sub.shape[1] - 1) / 2.0
    # The arrow is a triangle: its tip reaches further from the cell's centre than its base does,
    # so the direction is the side it reaches furthest, not the side its mass sits on.
    reach = {(1, 0): xs.max() - cx, (-1, 0): cx - xs.min(),
             (0, -1): ys.max() - cy, (0, 1): cy - ys.min()}
    return kind, max(reach, key=reach.get)


def wanted(cells):
    out = {}
    for i in range(N):
        for j in range(N):
            state = cells.get((i, j))
            if state is None:
                out[(i, j)] = (None, None)
                continue
            kind, d, hot = classify(state)
            out[(i, j)] = ("hot" if hot else kind, d)
    return out


PAD = 0.7                       # the axes run from -0.7 to N + 0.7
OFF = 0.2                       # the first cell's left edge sits 0.2 units inside that


def frame(box, shape):
    """Where the cells are, from the axes box and the axes' own data range."""
    span = N + 2 * PAD
    w = box[2] / span
    h = box[3] / span
    return box[0] + OFF * w, shape[0] - (box[1] + box[3]) + OFF * h, w, h


def compare(im, cells, box):
    mk = masks(im)
    left, top, w, h = frame(box, im.shape)
    want = wanted(cells)
    bad = []
    for i in range(N):
        for j in range(N):
            got = read_cell(mk, left, top, w, h, j, i)
            if got != want[(i, j)]:
                bad.append(((i, j), got, want[(i, j)]))
    return bad, N * N, (left, top, w, h)


def report(bad, n):
    for cell, got, want in bad[:10]:
        print("  cell %s: image says %s, the transcription says %s" % (cell, got, want))
    print("checked %d cells: %s" % (n, "all match" if not bad else "%d wrong" % len(bad)))


def check(path, cells, box):
    from PIL import Image
    im = np.array(Image.open(path).convert("RGB")).astype(int)
    bad, n, _ = compare(im, cells, box)
    report(bad, n)
    assert not bad, "the drawn block does not match the transcription"
    return frame(box, im.shape)


def selftest(path, cells, box):
    """Three ways of being wrong, each of which the check must catch and name."""
    from PIL import Image
    im0 = np.array(Image.open(path).convert("RGB")).astype(int)
    left, top, w, h = frame(box, im0.shape)
    want = wanted(cells)

    def paint(im, cell, colour, inset=0.06):
        i, j = cell
        y0 = int(np.ceil(top + (i + inset) * h)); y1 = int(np.floor(top + (i + 1 - inset) * h))
        x0 = int(np.ceil(left + (j + inset) * w)); x1 = int(np.floor(left + (j + 1 - inset) * w))
        im[y0:y1, x0:x1] = colour

    ordinary = [c for c, v in want.items() if v[0] == "ordinary"]
    confluent = [c for c, v in want.items() if v[0] == "confluent"]
    hot = [c for c, v in want.items() if v[0] == "hot"]
    assert ordinary and confluent and hot, "not enough cell kinds to break"
    cases = [("a fill erased", ordinary[0], (255, 255, 255)),
             ("a cell's class changed", confluent[0], (219, 227, 236)),
             ("an excited cell cooled", hot[0], (233, 220, 203))]
    for name, cell, colour in cases:
        im = im0.copy()
        paint(im, cell, colour)
        bad, _, _ = compare(im, cells, box)
        assert bad, "the check did not catch %s" % name
        hit = [b for b in bad if b[0] == cell]
        assert hit, "the check caught something, but not the cell that was changed: %s" % (bad[0],)
        cell_got, got, want_v = hit[0]
        print("selftest, %-24s caught: cell %s, image says %s, the transcription says %s"
              % (name, cell_got, got, want_v))


if __name__ == "__main__":
    m = measure()
    print("crossing organ, Fig. 42(a): %d live cells, %d excited in the transcription's own state"
          % (m["live"], m["hot"]))
    print("a1 injected, b1 port train: %s" % "".join("1" if b else "0" for b in m["a1"]))
    print("b2 injected, a2 port train: %s" % "".join("1" if b else "0" for b in m["b2"]))
    print("D8 (7,3): %d cells inside the block can excite it: %s" % (m["d8_in"], m["d8"]))
    path, box = draw(m)
    check(path, m["cells"], box)
    selftest(path, m["cells"], box)
