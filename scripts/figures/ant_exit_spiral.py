#!/usr/bin/env python3
"""Figure source: one exit from the material, and the spiral after it.

Operation: Langton's ant on a 50 per cent cloud of half-width 8, seed 20261214, from the cloud's
centre heading north, under chapter 7's rule (right on white, left on black). The cloud is the one
the caption's seed names: the 17 by 17 square, cells taken in x-major order, a cell black where
`random.Random(20261214).random()` falls below 0.5, which gives 156 black cells. The run is
`checker/lib/ant.py`, the repository's own transcription of that rule.

The ant first steps outside the cloud's square at step 49, which the script measures and the
caption quotes, so every panel here is after the material is first left behind.

Seven panels, at the steps the caption gives: 137, 197, 347, 597, 1097, 1797 and 2597. They are
not consecutive, and each is its own window, 34 cells square, centred on the structure rather than
on the ant, because the structure moves and grows: it is 18 cells wide at step 137 and 31 by 30 at
step 2597, and one window size for all seven keeps the scale comparable across them.

Red is the cell flipped in that step, marked in both directions: filled where the flip turns it
black, ringed where it turns white. Four of these seven steps flip a black cell to white, so a
figure that marked only flips to black would leave four panels claiming a mark it does not show.

The script draws the panels, reads its own PNG back, and compares every cell of every panel with
the run: the colours, the ant's cell, and the flip's cell and direction. A mismatch fails the run.

Writes paper/figs/vn-ant-exit-spiral.png
Run: python3 scripts/figures/ant_exit_spiral.py
"""
import os
import random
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

STEPS = [137, 197, 347, 597, 1097, 1797, 2597]
HALF = 8
SEED = 20261214
NC, NR = 34, 34
INK = "#1a1a1a"
HIL = "#b8332a"
ANT = "#2d5c94"
GRID = "#e4e7ea"
EDGE = "#8d949e"


def cloud():
    """The 50 per cent cloud of half-width 8: x-major, a cell black where the draw is below 0.5."""
    rng = random.Random(SEED)
    cells = set()
    for x in range(-HALF, HALF + 1):
        for y in range(-HALF, HALF + 1):
            if rng.random() < 0.5:
                cells.add((x, y))
    return cells


def run(n):
    """States 0..n: (black cells, ant cell, heading, flip cell and whether it was black)."""
    black, x, y, d = set(cloud()), 0, 0, 0
    states = [(frozenset(black), (x, y), d, None)]
    for t, nx, ny, nd in ant.run(set(black), (0, 0), 0, n):
        flip = (x, y)
        was_black = flip in black
        if was_black:
            black.discard(flip)
        else:
            black.add(flip)
        x, y, d = nx, ny, nd
        states.append((frozenset(black), (x, y), d, (flip, was_black)))
    return states


def window(black):
    """The 34-cell window centred on the structure's own bounding box."""
    xs = [p[0] for p in black]
    ys = [p[1] for p in black]
    x0 = (min(xs) + max(xs)) // 2 - NC // 2
    y0 = (min(ys) + max(ys)) // 2 - NR // 2
    return x0, y0


def draw(states):
    fig, axes = plt.subplots(1, len(STEPS), figsize=(11.6, 2.2), dpi=200)
    for ax, t in zip(axes, STEPS):
        black, pos, head, flip = states[t]
        x0, y0 = window(black)
        x1, y1 = x0 + NC - 1, y0 + NR - 1
        ax.set_xlim(x0 - 0.5, x1 + 0.5)
        ax.set_ylim(y0 - 0.5, y1 + 0.5)        # y increases north, the paper's coordinates
        ax.set_aspect("equal")
        ax.set_xticks([])
        ax.set_yticks([])
        for s in ax.spines.values():
            s.set_color(EDGE)
            s.set_linewidth(0.8)
        for x in range(x0, x1 + 2):
            ax.plot([x - 0.5, x - 0.5], [y0 - 0.5, y1 + 0.5], color=GRID, linewidth=0.35,
                    zorder=1)
        for y in range(y0, y1 + 2):
            ax.plot([x0 - 0.5, x1 + 0.5], [y - 0.5, y - 0.5], color=GRID, linewidth=0.35,
                    zorder=1)
        for (x, y) in black:
            if x0 <= x <= x1 and y0 <= y <= y1:
                ax.add_patch(Rectangle((x - 0.5, y - 0.5), 1, 1, facecolor=INK, edgecolor="none",
                                       zorder=2))
        if flip is not None:
            (fx, fy), was_black = flip
            if x0 <= fx <= x1 and y0 <= fy <= y1:
                if was_black:
                    ax.add_patch(Rectangle((fx - 0.5, fy - 0.5), 1, 1, facecolor="none",
                                           edgecolor=HIL, linewidth=0.45, zorder=5))
                else:
                    ax.add_patch(Rectangle((fx - 0.5, fy - 0.5), 1, 1, facecolor=HIL,
                                           edgecolor="none", zorder=3))
        ax.add_patch(Rectangle((pos[0] - 0.5, pos[1] - 0.5), 1, 1, facecolor="none",
                               edgecolor=ANT, linewidth=0.6, zorder=6))
        dx, dy = ant.DX[head], ant.DY[head]
        ax.add_patch(FancyArrow(pos[0] - 0.26 * dx, pos[1] - 0.26 * dy, 0.52 * dx, 0.52 * dy,
                                width=0.10, head_width=0.34, head_length=0.26,
                                length_includes_head=True, color=ANT, zorder=7))
        ax.set_title("step %d" % t, fontsize=8, color=INK, pad=3)
    fig.text(0.5, 0.03,
             "One run; panels not consecutive. Red filled where the flip turns the cell black, "
             "red ringed where it turns it white.",
             ha="center", fontsize=8.4, color=INK)
    plt.subplots_adjust(left=0.006, right=0.994, top=0.90, bottom=0.15, wspace=0.10)
    out = os.path.join(REPO, "paper", "figs", "vn-ant-exit-spiral.png")
    fig.savefig(out, facecolor="white")
    boxes = [(b.x0, b.y0, b.width, b.height) for b in
             (ax.get_window_extent() for ax in axes)]
    plt.close(fig)
    print("wrote", os.path.relpath(out, REPO))
    return out, boxes


def masks(im):
    """The colours the figure draws with, read by hue so a blended edge pixel still counts."""
    r, g, b = im[:, :, 0], im[:, :, 1], im[:, :, 2]
    red = (r - g > 60) & (r - b > 60)
    blue = ((b - r) > 40) & (b > 110)
    black = (r < 120) & (g < 120) & (b < 120)
    return red, blue, black


def frame(box, shape, nrows, ncols):
    """Where a panel's cells are, from the axes box matplotlib drew into."""
    bx0, by0, bw, bh = box
    return bx0, shape[0] - (by0 + bh), bw / ncols, bh / nrows


def read_cell(im, red, blue, black, left, top, w, h, j, i):
    """One cell, from where a colour is: its middle, and each of its four edges.

    A ringed flip can show red on three edges and not four, because the ant's box is drawn over
    the ring on the edge the two cells share. Three of four is a ring. A ring's line is centred
    on the cell's boundary, so each strip reaches a pixel past it, and an edge counts only when
    the line runs along it, not when a neighbouring cell's ring touches a corner.
    """
    cy0 = int(np.floor(top + i * h)); cy1 = int(np.ceil(top + (i + 1) * h))
    cx0 = int(np.floor(left + j * w)); cx1 = int(np.ceil(left + (j + 1) * w))
    cy1 = max(cy1, cy0 + 1); cx1 = max(cx1, cx0 + 1)
    iy0 = int(np.ceil(cy0 + 0.18 * (cy1 - cy0))); iy1 = int(np.floor(cy1 - 0.18 * (cy1 - cy0)))
    ix0 = int(np.ceil(cx0 + 0.18 * (cx1 - cx0))); ix1 = int(np.floor(cx1 - 0.18 * (cx1 - cx0)))
    iy1 = max(iy1, iy0 + 1); ix1 = max(ix1, ix0 + 1)
    strips = [((max(0, cy0 - 1), cy0 + 2), (cx0, cx1 + 1)),
              ((cy1 - 2, cy1 + 1), (cx0, cx1 + 1)),
              ((cy0, cy1 + 1), (max(0, cx0 - 1), cx0 + 2)),
              ((cy0, cy1 + 1), (cx1 - 2, cx1 + 1))]
    area = max(1, (iy1 - iy0) * (ix1 - ix0))
    sample = tuple(int(round(v)) for v in im[iy0:iy1, ix0:ix1].reshape(-1, 3).mean(axis=0))
    if blue[iy0:iy1, ix0:ix1].sum() >= max(1, 0.10 * area):
        return "ant", sample
    if red[iy0:iy1, ix0:ix1].sum() >= max(1, 0.30 * area):
        return "red", sample
    if black[iy0:iy1, ix0:ix1].sum() >= max(1, 0.30 * area):
        return "black", sample
    sides = 0
    for (ry, rx), along in zip(strips, (1, 1, 0, 0)):
        patch = red[ry[0]:ry[1], rx[0]:rx[1]]
        if not patch.size:
            continue
        runs = patch.mean(axis=along)        # a line runs along this edge, across its full length
        if runs.size and runs.max() >= 0.60:
            sides += 1
    if sides >= 3:
        return "red ring", sample
    return "white", sample


def wanted(states, t, cell):
    black, pos, head, flip = states[t]
    if cell == pos:
        return "ant"
    if flip is not None and cell == flip[0]:
        return "red ring" if flip[1] else "red"
    return "black" if cell in black else "white"


def compare(im, states, boxes):
    """Every cell of every panel against the run."""
    red, blue, blackm = masks(im)
    bad = []
    for k, t in enumerate(STEPS):
        left, top, w, h = frame(boxes[k], im.shape, NR, NC)
        x0, y0 = window(states[t][0])
        y1 = y0 + NR - 1
        for i in range(NR):
            for j in range(NC):
                cell = (x0 + j, y1 - i)
                want = wanted(states, t, cell)
                got, sample = read_cell(im, red, blue, blackm, left, top, w, h, j, i)
                if got != want:
                    bad.append((t, cell, got, want, sample))
    return bad, len(STEPS) * NC * NR


def report(bad, n_cells):
    for t, cell, got, want, sample in bad[:12]:
        print("  step %d cell %s: sampled %s, image says %s, the run says %s"
              % (t, cell, sample, got, want))
    print("checked %d panels, %d cells: %s"
          % (len(STEPS), n_cells, "all match" if not bad else "%d wrong" % len(bad)))


def check(path, states, boxes):
    from PIL import Image
    im = np.array(Image.open(path).convert("RGB")).astype(int)
    bad, n = compare(im, states, boxes)
    report(bad, n)
    assert not bad, "the drawn panels do not match the run"


def selftest(path, states, boxes):
    """Three ways of being wrong, each of which the check must catch and name."""
    from PIL import Image
    im0 = np.array(Image.open(path).convert("RGB")).astype(int)

    def paint(im, k, cell, colour, margin=1):
        left, top, w, h = frame(boxes[k], im.shape, NR, NC)
        x0, y0 = window(states[STEPS[k]][0])
        y1 = y0 + NR - 1
        j, i = cell[0] - x0, y1 - cell[1]
        cy0 = int(np.floor(top + i * h)) - margin; cy1 = int(np.ceil(top + (i + 1) * h)) + margin
        cx0 = int(np.floor(left + j * w)) - margin; cx1 = int(np.ceil(left + (j + 1) * w)) + margin
        im[cy0:cy1, cx0:cx1] = colour

    ring = next((k, t) for k, t in enumerate(STEPS)
                if states[t][3] is not None and states[t][3][1])
    k_ring, t_ring = ring
    x0, y0 = window(states[STEPS[0]][0]); y1 = y0 + NR - 1
    black = [c for c in ((x0 + j, y1 - i) for i in range(NR) for j in range(NC))
             if wanted(states, STEPS[0], c) == "black"]
    assert black, "the first panel has no black cell to break"

    cases = [("a black cell's fill erased", 0, black[0], (255, 255, 255), 1, "black"),
             ("a ringed flip erased", k_ring, states[t_ring][3][0], (255, 255, 255), 2,
              "red ring"),
             ("the ant's box painted over", 0, states[STEPS[0]][1], (26, 26, 26), 0, "ant")]
    for name, k, cell, colour, margin, want in cases:
        im = im0.copy()
        paint(im, k, cell, colour, margin)
        bad, _ = compare(im, states, boxes)
        assert bad, "the check did not catch %s" % name
        hit = [b for b in bad if b[1] == cell]
        assert hit, "the check caught something, but not the cell that was changed: %s" % (
            bad[0],)
        t, cell_got, got, want_got, sample = hit[0]
        assert want_got == want, "the check named the wrong cell: %s" % (hit[0],)
        print("selftest, %-26s caught: step %d cell %s, sampled %s, image says %s, "
              "the run says %s" % (name, t, cell_got, sample, got, want_got))


def first_exit(states):
    """The first step at which the ant stands outside the cloud's square."""
    for t in range(1, len(states)):
        x, y = states[t][1]
        if not (-HALF <= x <= HALF and -HALF <= y <= HALF):
            return t
    return None


if __name__ == "__main__":
    states = run(max(STEPS))
    exit_step = first_exit(states)
    print("the ant first steps outside the cloud's square at step %s" % exit_step)
    assert exit_step == 49, "the exit step is %s, the caption says 49" % exit_step
    print("cloud: %d black cells in the %d by %d square" % (
        len(cloud()), 2 * HALF + 1, 2 * HALF + 1))
    for t in STEPS:
        black, pos, head, flip = states[t]
        print("step %4d  ant %s heading %d  black %3d  flip %s%s" % (
            t, pos, head, len(black), flip[0],
            " to white" if flip[1] else " to black"))
    path, boxes = draw(states)
    check(path, states, boxes)
    selftest(path, states, boxes)
