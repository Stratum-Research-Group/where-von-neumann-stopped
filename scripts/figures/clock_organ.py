#!/usr/bin/env python3
"""Figure source: the four-cell clock, drawn from the transcription and run.

The clock organ of Fig. 42(b): four cells, C10 and T030 on the top row, T011 and C01 below,
drawn cell for cell from the transcription at 600 dpi (message 1a27627f8e5a9c63). The book states
that it oscillates; this script runs it and prints what it does, so the caption's numbers are the
script's numbers:

    every cell period 2
    the two trains in antiphase
    C10/T011 reading 101010 and T030/C01 reading 010101

Writes paper/figs/fig-19-clock-organ.png, the paper's Figure 16.
Run: python3 scripts/figures/clock_organ.py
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

import vn29

# Fig. 42(b) as the caption states it: top row C10 then T030, bottom row T011 then C01.
GRID = [["C10", "T030"],
        ["T011", "C01"]]
TOK = {"C10": vn29.C(1, 0), "C01": vn29.C(0, 1),
       "T030": vn29.T(0, 3, 0), "T011": vn29.T(0, 1, 1)}
STEPS = 12
N = 2

INK = "#1a1a1a"
ORDINARY = "#dbe3ec"
CONFLUENT = "#e9dccb"
HOT = "#b8332a"
EDGE = "#8d949e"
DIR_OF = {0: (1, 0), 1: (0, 1), 2: (-1, 0), 3: (0, -1)}


def organ():
    return {(i, j): TOK[GRID[i][j]] for i in range(N) for j in range(N)}


def classify(state):
    if vn29.is_T(state):
        _, d, e = vn29.t_parts(state)
        return "ordinary", DIR_OF[d], e == 1
    e, _ = vn29.c_parts(state)
    return "confluent", None, e == 1


def excited(state):
    return classify(state)[2]


def run(steps=STEPS):
    """The organ's own run: the trains each cell shows, step by step."""
    cells = organ()
    g = vn29.Grid(dict(cells))
    trains = {p: [] for p in cells}
    for _ in range(steps):
        for p in cells:
            trains[p].append(1 if excited(g.get(*p)) else 0)
        g.step()
    return cells, trains


def measure():
    cells, trains = run()
    trains_s = {p: "".join(str(b) for b in t) for p, t in trains.items()}
    # every cell period 2: the train repeats with period 2 and is not constant
    periods = {}
    for p, t in trains.items():
        per = None
        for k in (1, 2, 3):
            if all(t[i] == t[i + k] for i in range(len(t) - k)):
                per = k
                break
        periods[p] = per
    # the two trains: C10 and T011 on one side, T030 and C01 on the other
    a = trains_s[(0, 0)]
    b = trains_s[(0, 1)]
    antiphase = all(x != y for x, y in zip(a, b))
    return dict(cells=cells, trains=trains_s, periods=periods, a=a, b=b, antiphase=antiphase)


def draw(m):
    cells = m["cells"]
    fig = plt.figure(figsize=(6.0, 3.4), dpi=200)
    ax = fig.add_axes([0.06, 0.14, 0.40, 0.72])
    ax.set_xlim(-0.6, N + 0.6)
    ax.set_ylim(N + 0.6, -0.6)
    ax.set_aspect("equal")
    ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values():
        s.set_visible(False)
    for i in range(N):
        for j in range(N):
            state = cells[(i, j)]
            kind, d, hot = classify(state)
            fill = HOT if hot else (CONFLUENT if kind == "confluent" else ORDINARY)
            ax.add_patch(Rectangle((j - 0.5, i - 0.5), 1, 1, facecolor=fill, edgecolor=EDGE,
                                   linewidth=0.7, zorder=1))
            if d is not None:
                dx, dy = d
                px, py = dx, -dy                 # the axes' y grows south
                tip = (j + 0.34 * px, i + 0.34 * py)
                base = [(j - 0.16 * px + 0.17 * py, i - 0.16 * py + 0.17 * px),
                        (j - 0.16 * px - 0.17 * py, i - 0.16 * py - 0.17 * px)]
                ax.add_patch(Polygon([tip, base[0], base[1]], closed=True,
                                     facecolor="white" if hot else INK, edgecolor="none",
                                     zorder=3))
    for i in range(N):
        for j in range(N):
            ax.add_patch(Rectangle((j - 0.5, i - 0.5), 1, 1, facecolor="none", edgecolor=EDGE,
                                   linewidth=0.7, zorder=4))
    ax.set_title("the four-cell clock, transcribed", fontsize=8, color=INK, pad=6)
    lines = ["C10/T011  %s" % m["a"], "T030/C01  %s" % m["b"],
             "every cell period 2", "the two trains in antiphase"]
    for k, line in enumerate(lines):
        fig.text(0.52, 0.66 - 0.09 * k, line, fontsize=8, color=INK, ha="left")
    out = os.path.join(REPO, "paper", "figs", "fig-19-clock-organ.png")
    fig.savefig(out, facecolor="white")
    box = ax.get_window_extent().bounds
    plt.close(fig)
    print("wrote", os.path.relpath(out, REPO))
    return out, box


def masks(im):
    r, g, b = im[:, :, 0], im[:, :, 1], im[:, :, 2]
    return dict(red=(r - g > 60) & (r - b > 60),
                tan=(np.abs(r - 233) < 12) & (np.abs(g - 220) < 12) & (np.abs(b - 203) < 12),
                blue=(np.abs(r - 219) < 12) & (np.abs(g - 227) < 12) & (np.abs(b - 236) < 12),
                white=(r > 245) & (g > 245) & (b > 245),
                ink=(r < 110) & (g < 110) & (b < 110))


def frame(box, shape):
    span = N + 1.2
    w, h = box[2] / span, box[3] / span
    return box[0] + 0.1 * w, shape[0] - (box[1] + box[3]) + 0.1 * h, w, h


def read_cell(mk, left, top, w, h, j, i):
    def box(fx0, fy0, fx1, fy1):
        y0 = int(np.ceil(top + (i + fy0) * h)); y1 = int(np.floor(top + (i + fy1) * h))
        x0 = int(np.ceil(left + (j + fx0) * w)); x1 = int(np.floor(left + (j + fx1) * w))
        return y0, max(y1, y0 + 1), x0, max(x1, x0 + 1)

    kinds = []
    for fx, fy in ((0.14, 0.14), (0.62, 0.14), (0.14, 0.62), (0.62, 0.62)):
        y0, y1, x0, x1 = box(fx, fy, fx + 0.24, fy + 0.24)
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
    y0, y1, x0, x1 = box(0.10, 0.10, 0.90, 0.90)
    cand = [(mk["white"][y0:y1, x0:x1]), (mk["ink"][y0:y1, x0:x1])]
    sub = max(cand, key=lambda a: a.sum())
    if kind is None:
        return None, None
    if sub.sum() < 0.02 * sub.size:
        return kind, None
    ys, xs = np.nonzero(sub)
    cy, cx = (sub.shape[0] - 1) / 2.0, (sub.shape[1] - 1) / 2.0
    reach = {(1, 0): xs.max() - cx, (-1, 0): cx - xs.min(),
             (0, -1): ys.max() - cy, (0, 1): cy - ys.min()}
    return kind, max(reach, key=reach.get)


def wanted(cells):
    out = {}
    for p, state in cells.items():
        kind, d, hot = classify(state)
        out[p] = ("hot" if hot else kind, d)
    return out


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


def check(path, cells, box):
    from PIL import Image
    im = np.array(Image.open(path).convert("RGB")).astype(int)
    bad, n, _ = compare(im, cells, box)
    for cell, got, want in bad[:6]:
        print("  cell %s: image says %s, the transcription says %s" % (cell, got, want))
    print("checked %d cells: %s" % (n, "all match" if not bad else "%d wrong" % len(bad)))
    assert not bad, "the drawn organ does not match the transcription"


def selftest(path, cells, box):
    from PIL import Image
    im0 = np.array(Image.open(path).convert("RGB")).astype(int)
    left, top, w, h = frame(box, im0.shape)

    def paint(im, cell, colour):
        i, j = cell
        y0 = int(np.ceil(top + (i + 0.06) * h)); y1 = int(np.floor(top + (i + 0.94) * h))
        x0 = int(np.ceil(left + (j + 0.06) * w)); x1 = int(np.floor(left + (j + 0.94) * w))
        im[y0:y1, x0:x1] = colour

    want = wanted(cells)
    cases = [("an excited confluent drawn ordinary", (0, 0), (219, 227, 236)),
             ("an ordinary drawn confluent", (0, 1), (233, 220, 203)),
             ("an excited ordinary cooled", (1, 0), (233, 220, 203))]
    for name, cell, colour in cases:
        im = im0.copy()
        paint(im, cell, colour)
        bad, _, _ = compare(im, cells, box)
        assert bad, "the check did not catch %s" % name
        hit = [b for b in bad if b[0] == cell]
        assert hit, "the check caught something, but not the cell that was changed: %s" % (bad[0],)
        cell_got, got, want_v = hit[0]
        print("selftest, %-26s caught: cell %s, image says %s, the transcription says %s"
              % (name, cell_got, got, want_v))


if __name__ == "__main__":
    m = measure()
    print("the four-cell clock, Fig. 42(b): %d cells" % len(m["cells"]))
    for p in sorted(m["trains"]):
        print("  cell %s  %s  period %s" % (p, m["trains"][p], m["periods"][p]))
    print("C10/T011 %s, T030/C01 %s, antiphase: %s" % (m["a"], m["b"], m["antiphase"]))
    assert all(p == 2 for p in m["periods"].values()), m["periods"]
    assert m["antiphase"], (m["a"], m["b"])
    assert m["a"] == "101010" * 2 and m["b"] == "010101" * 2, (m["a"], m["b"])
    path, box = draw(m)
    check(path, m["cells"], box)
    selftest(path, m["cells"], box)
