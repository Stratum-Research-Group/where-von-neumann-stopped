#!/usr/bin/env python3
"""Figure source: the highway after 20,000 steps, with one period's read set outlined.

Operation: Langton's ant from an empty plane, run 20,000 steps under chapter 7's rule, and drawn
in one window with the cells the ant reads in the last 104-step period outlined. The run is
`checker/lib/ant.py`, the repository's own transcription of that rule.

The figure's claims are counts, so the script measures them before it draws:

  * the read set of the last period is 41 distinct cells, which is the caption's number;
  * across the 104 phases of a period the count runs from 38 to 53, which is the caption's range;
  * the period's drift is two cells along each axis, and the period has 58 right turns and 46
    left. The rule in checker/lib/ant.py carries y increasing downward, which puts the drift at
    (-2, +2) there; the figure is drawn with y increasing north, as the paper's coordinates have
    it, so on the page the drift is the (-2, -2) the caption quotes. The script prints both.

Then it draws, reads its own PNG back, and compares every cell in the window with the run and
every outlined cell with the read set. A mismatch fails the run.

Writes paper/figs/vn-ant-highway-readset.png
Run: python3 scripts/figures/ant_highway_readset.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, "checker", "lib"))

import numpy as np
import matplotlib
PINNED_MATPLOTLIB = "3.10.9"
if matplotlib.__version__ != PINNED_MATPLOTLIB:
    sys.exit("matplotlib %s is not the pinned %s: the committed PNG was drawn under %s, and a "
             "different renderer moves the grid, so this script will not claim to reproduce it"
             % (matplotlib.__version__, PINNED_MATPLOTLIB, PINNED_MATPLOTLIB))
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrow
import ant

STEPS = 20000
PERIOD = 104
SPAN = 93                                # cells across and down in the one window
ANT_COL, ANT_ROW = 6, 82                 # where the ant sits in the window
INK = "#1a1a1a"
READ = "#2d5c94"
ANT = "#2d5c94"
GRID = "#e4e7ea"
EDGE = "#8d949e"


def run(n=STEPS):
    """The run: black cells after n steps, the ant's cell and heading, and the cells it read."""
    black, x, y, d = set(), 0, 0, 0
    read, turns = [], []
    for t in range(n):
        read.append((x, y))
        if (x, y) in black:
            d = (d - 1) % 4
            turns.append("left")
            black.discard((x, y))
        else:
            d = (d + 1) % 4
            turns.append("right")
            black.add((x, y))
        dx, dy = ant.DX[d], ant.DY[d]
        x, y = x + dx, y + dy
    return black, (x, y), d, read, turns


def measure(black, pos, read, turns):
    last = read[-PERIOD:]
    read_set = set(last)
    counts = []
    for k in range(PERIOD):
        seg = read[-PERIOD - k:len(read) - k] if k else last
        counts.append(len(set(seg)))
    drift = (pos[0] - read[-PERIOD][0], pos[1] - read[-PERIOD][1])
    rights = turns[-PERIOD:].count("right")
    lefts = turns[-PERIOD:].count("left")
    print("cells black at %d: %d" % (STEPS, len(black)))
    print("read set of the last period: %d cells" % len(read_set))
    print("read-set count across the 104 phases: %d to %d" % (min(counts), max(counts)))
    print("drift over the period: %s (y down); %s with y up" % (drift, (drift[0], -drift[1])))
    print("turns in the period: %d right, %d left" % (rights, lefts))
    assert len(read_set) == 41, "read set is %d cells, the caption says 41" % len(read_set)
    assert (min(counts), max(counts)) == (38, 53), \
        "read-set counts span %d to %d, the caption says 38 to 53" % (min(counts), max(counts))
    assert abs(drift[0]) == 2 and abs(drift[1]) == 2, "drift is %s, the caption says two cells" % (
        drift,)
    assert (rights, lefts) == (58, 46), "turns are %d right, %d left, the caption says 58 and 46" % (
        rights, lefts)
    spans = []
    for k in range(PERIOD):
        seg = read[-PERIOD - k:len(read) - k] if k else last
        proj = [c[0] + c[1] for c in seg]
        spans.append(max(proj) - min(proj))
    print("extent of the swept set along x+y, the drift-normal axis, at each of the %d phases: %s"
          % (PERIOD, sorted(set(spans))))
    print("  that is %.6f cells of band width perpendicular to the drift (10 / root 2)"
          % (max(spans) / 2 ** 0.5))
    assert set(spans) == {10}, \
        "the swept set's extent along x+y runs %s, the caption says 10.000000 at every phase" % (
            sorted(set(spans)),)
    return read_set


def draw(black, pos, head, read_set):
    x0 = pos[0] - ANT_COL
    y0 = pos[1] - ANT_ROW
    x1, y1 = x0 + SPAN - 1, y0 + SPAN - 1
    fig, ax = plt.subplots(figsize=(6.2, 6.2), dpi=200)
    ax.set_xlim(x0 - 0.5, x1 + 0.5)
    ax.set_ylim(y0 - 0.5, y1 + 0.5)          # y increases north, the paper's coordinates
    ax.set_aspect("equal")
    ax.set_xticks([])
    ax.set_yticks([])
    for s in ax.spines.values():
        s.set_color(EDGE)
        s.set_linewidth(0.8)
    for x in range(x0, x1 + 2):
        ax.plot([x - 0.5, x - 0.5], [y0 - 0.5, y1 + 0.5], color=GRID, linewidth=0.25, zorder=1)
    for y in range(y0, y1 + 2):
        ax.plot([x0 - 0.5, x1 + 0.5], [y - 0.5, y - 0.5], color=GRID, linewidth=0.25, zorder=1)
    for (x, y) in black:
        if x0 <= x <= x1 and y0 <= y <= y1:
            ax.add_patch(Rectangle((x - 0.5, y - 0.5), 1, 1, facecolor=INK, edgecolor="none",
                                   zorder=2))
    for (x, y) in read_set:
        if x0 <= x <= x1 and y0 <= y <= y1:
            ax.add_patch(Rectangle((x - 0.5, y - 0.5), 1, 1, facecolor="none", edgecolor=READ,
                                   linewidth=1.0, zorder=4))
    ax.add_patch(Rectangle((pos[0] - 0.5, pos[1] - 0.5), 1, 1, facecolor=ANT, edgecolor="none",
                           zorder=5))
    dx, dy = ant.DX[head], ant.DY[head]
    ax.add_patch(FancyArrow(pos[0] - 0.3 * dx, pos[1] - 0.3 * dy, 0.6 * dx, 0.6 * dy,
                            width=0.11, head_width=0.36, head_length=0.28,
                            length_includes_head=True, color="white", zorder=6))
    ax.set_title("after %s steps; the last 104-step period's read set outlined (%d cells)"
                 % (format(STEPS, ","), len(read_set)), fontsize=7.5, color=INK, pad=4)
    plt.subplots_adjust(left=0.008, right=0.992, top=0.94, bottom=0.008)
    out = os.path.join(REPO, "paper", "figs", "vn-ant-highway-readset.png")
    fig.savefig(out, facecolor="white")
    box = ax.get_window_extent().bounds
    plt.close(fig)
    print("wrote", os.path.relpath(out, REPO))
    return out, (x0, y0, x1, y1), box


def masks(im):
    """The colours the figure draws with, read by hue so a blended edge pixel still counts."""
    r, g, b = im[:, :, 0], im[:, :, 1], im[:, :, 2]
    blue = ((b - r) > 40) & (b > 110)
    black = (r < 120) & (g < 120) & (b < 120)
    return blue, black


def frame(box, shape):
    """Where the window's cells are, from the axes box matplotlib drew into."""
    bx, by, bw, bh = box
    return bx, shape[0] - (by + bh), bw / SPAN, bh / SPAN


def read_cell(im, blue, black, left, top, w, h, j, i):
    """One cell, from where the blue is: the ant fills the cell, the read set rings it.

    A ringed read cell can show blue on three edges and not four, because the ant's square is
    drawn over the ring on the edge the two cells share. Three of four is a ring. A ring's line
    is centred on the cell's boundary, so each strip reaches a pixel past it, and an edge counts
    only when the line runs along it, not when a neighbouring cell's ring touches a corner.
    """
    cy0 = int(np.floor(top + i * h)); cy1 = int(np.ceil(top + (i + 1) * h))
    cx0 = int(np.floor(left + j * w)); cx1 = int(np.ceil(left + (j + 1) * w))
    cy1 = max(cy1, cy0 + 1); cx1 = max(cx1, cx0 + 1)
    iy0 = int(np.ceil(cy0 + 0.18 * (cy1 - cy0))); iy1 = int(np.floor(cy1 - 0.18 * (cy1 - cy0)))
    ix0 = int(np.ceil(cx0 + 0.18 * (cx1 - cx0))); ix1 = int(np.floor(cx1 - 0.18 * (cx1 - cx0)))
    iy1 = max(iy1, iy0 + 1); ix1 = max(ix1, ix0 + 1)
    strips = [((max(0, cy0 - 1), cy0 + 2), (cx0, cx1 + 1), 1),
              ((cy1 - 2, cy1 + 1), (cx0, cx1 + 1), 1),
              ((cy0, cy1 + 1), (max(0, cx0 - 1), cx0 + 2), 0),
              ((cy0, cy1 + 1), (cx1 - 2, cx1 + 1), 0)]
    area = max(1, (iy1 - iy0) * (ix1 - ix0))
    sample = tuple(int(round(v)) for v in im[iy0:iy1, ix0:ix1].reshape(-1, 3).mean(axis=0))
    if blue[iy0:iy1, ix0:ix1].sum() >= max(1, 0.10 * area):
        return "ant", sample
    sides = 0
    for ry, rx, along in strips:
        patch = blue[ry[0]:ry[1], rx[0]:rx[1]]
        if not patch.size:
            continue
        runs = patch.mean(axis=along)        # a line runs along this edge, across its full length
        if runs.size and runs.max() >= 0.60:
            sides += 1
    if sides >= 3:
        return "read", sample
    if black[iy0:iy1, ix0:ix1].sum() >= max(1, 0.50 * area):
        return "black", sample
    return "white", sample


def wanted(cell, black, pos, read_set):
    if cell == pos:
        return "ant"
    if cell in read_set:
        return "read"
    return "black" if cell in black else "white"


def compare(im, black, pos, read_set, box):
    """Every cell of the window against the run and the read set."""
    blue, blackm = masks(im)
    left, top, w, h = frame(box, im.shape)
    x0, y0 = pos[0] - ANT_COL, pos[1] - ANT_ROW
    y1 = y0 + SPAN - 1
    bad = []
    for i in range(SPAN):
        for j in range(SPAN):
            cell = (x0 + j, y1 - i)
            want = wanted(cell, black, pos, read_set)
            got, sample = read_cell(im, blue, blackm, left, top, w, h, j, i)
            if got != want:
                bad.append((cell, got, want, sample))
    return bad, SPAN * SPAN


def report(bad, n_cells):
    for cell, got, want, sample in bad[:10]:
        print("  cell %s: sampled %s, image says %s, the run says %s"
              % (cell, sample, got, want))
    print("checked %d cells in the window: %s"
          % (n_cells, "all match" if not bad else "%d wrong" % len(bad)))


def check(path, black, pos, read_set, box):
    from PIL import Image
    im = np.array(Image.open(path).convert("RGB")).astype(int)
    bad, n = compare(im, black, pos, read_set, box)
    report(bad, n)
    assert not bad, "the drawn window does not match the run"


def selftest(path, black, pos, read_set, box):
    """Three ways of being wrong, each of which the check must catch and name."""
    from PIL import Image
    im0 = np.array(Image.open(path).convert("RGB")).astype(int)
    left, top, w, h = frame(box, im0.shape)
    x0, y0 = pos[0] - ANT_COL, pos[1] - ANT_ROW
    y1 = y0 + SPAN - 1

    def paint(im, cell, colour, margin=1):
        j, i = cell[0] - x0, y1 - cell[1]
        cy0 = int(np.floor(top + i * h)) - margin; cy1 = int(np.ceil(top + (i + 1) * h)) + margin
        cx0 = int(np.floor(left + j * w)) - margin; cx1 = int(np.ceil(left + (j + 1) * w)) + margin
        im[cy0:cy1, cx0:cx1] = colour

    cells = [(x0 + j, y1 - i) for i in range(SPAN) for j in range(SPAN)]
    abl = [c for c in cells if wanted(c, black, pos, read_set) == "black"]
    aring = [c for c in cells if wanted(c, black, pos, read_set) == "read"
             and c != pos]
    assert abl and aring, "not enough cells to break"
    cases = [("a black cell's fill erased", abl[0], (255, 255, 255), 1),
             ("a read-set ring erased", aring[0], (255, 255, 255), 2),
             ("a white cell painted blue", next(c for c in cells
                                                if wanted(c, black, pos, read_set) == "white"),
              (45, 92, 148), 0)]
    for name, cell, colour, margin in cases:
        im = im0.copy()
        paint(im, cell, colour, margin)
        bad, _ = compare(im, black, pos, read_set, box)
        assert bad, "the check did not catch %s" % name
        hit = [b for b in bad if b[0] == cell]
        assert hit, "the check caught something, but not the cell that was changed: %s" % (
            bad[0],)
        cell_got, got, want, sample = hit[0]
        print("selftest, %-24s caught: cell %s, sampled %s, image says %s, the run says %s"
              % (name, cell_got, sample, got, want))


if __name__ == "__main__":
    black, pos, head, read, turns = run()
    read_set = measure(black, pos, read, turns)
    path, window, box = draw(black, pos, head, read_set)
    check(path, black, pos, read_set, box)
    selftest(path, black, pos, read_set, box)
