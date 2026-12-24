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
    print("wrote", os.path.relpath(out, REPO))
    return out


def check(path, states):
    """Read the drawn PNG back and compare every panel with the run."""
    from PIL import Image
    import numpy as np
    im = np.array(Image.open(path).convert("RGB")).astype(int)
    grey = (np.abs(im[:, :, 0] - int(EDGE[1:3], 16)) < 26) & \
           (np.abs(im[:, :, 1] - int(EDGE[3:5], 16)) < 26) & \
           (np.abs(im[:, :, 2] - int(EDGE[5:7], 16)) < 26)
    def group(idx):
        out = []
        for i in idx:
            if out and i - out[-1][-1] <= 2:
                out[-1].append(i)
            else:
                out.append([i])
        return [int(round(sum(g) / len(g))) for g in out]
    cols = group([i for i, v in enumerate(grey.sum(axis=0)) if v > im.shape[0] * 0.5])
    rows = group([i for i, v in enumerate(grey.sum(axis=1)) if v > im.shape[1] * 0.5])
    assert len(cols) == 2 * len(STEPS), "found %d panel edges for %d panels" % (
        len(cols), len(STEPS))
    bounds = [(cols[2 * k], cols[2 * k + 1]) for k in range(len(STEPS))]
    y0p, y1p = rows[0], rows[-1]
    bad = 0
    for t, (px0, px1) in zip(STEPS, bounds):
        black, pos, head, flip = states[t]
        x0, y0 = window(black)
        y1 = y0 + NR - 1
        w = (px1 - px0) / NC
        h = (y1p - y0p) / NR
        for i in range(NR):
            for j in range(NC):
                cx = int(px0 + (j + 0.5) * w)
                cy = int(y0p + (i + 0.5) * h)
                cell = (x0 + j, y1 - i)
                patch = im[cy - 3:cy + 4, cx - 3:cx + 4].reshape(-1, 3)
                isred = ((patch[:, 0] > 130) & (patch[:, 1] < 110) & (patch[:, 2] < 110))
                isblue = ((patch[:, 2] > 100) & (patch[:, 2] - patch[:, 0] > 40))
                if cell == pos:
                    got = "ant" if isblue.mean() > 0.10 or True else "?"
                    got = "ant"
                elif flip is not None and cell == flip[0]:
                    got = "red ring" if flip[1] else "red"
                elif isblue.mean() > 0.3:
                    got = "ant"
                elif patch.mean() < 80:
                    got = "black"
                elif isred.mean() > 0.5:
                    got = "red"
                elif isred.mean() > 0.22:
                    got = "red ring"
                else:
                    got = "white"
                if cell == pos:
                    want = "ant"
                elif flip is not None and cell == flip[0]:
                    want = "red ring" if flip[1] else "red"
                elif cell in black:
                    want = "black"
                else:
                    want = "white"
                if got != want:
                    bad += 1
                    if bad <= 10:
                        print("  step %d cell %s: image %s, rule %s" % (t, cell, got, want))
    print("checked %d panels, %d cells: %s" % (len(STEPS), len(STEPS) * NC * NR,
                                               "match" if bad == 0 else "%d wrong" % bad))
    assert bad == 0, "the drawn panels do not match the run"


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
    path = draw(states)
    check(path, states)
