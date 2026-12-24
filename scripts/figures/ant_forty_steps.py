#!/usr/bin/env python3
"""Figure source: the ant's first forty steps, sampled every fifth step.

Operation: Langton's ant from an empty plane, the same run as the eight-frame figure, drawn at
steps 0, 5, 10, ... 40, so nine panels, five steps apart and not consecutive. The rule is
chapter 7's: the ant turns right on a white cell and left on a black one, flips the cell it is on
and steps forward in its new heading. The run is `checker/lib/ant.py`, the repository's own
transcription of that rule.

The window is the same in every panel and large enough for the state at step 40: seven cells
across and eight down, with the ant starting at (0, 0). Black is a cell flipped earlier, and the
blue square and arrow are the ant and its heading. Nothing is marked red: a sample five steps
apart has no single flipped cell to point at, so this figure does not pretend to.

The caption's claim is negative and this script is what makes it checkable: after forty steps
there is no diagonal in the picture. The script measures that as the longest straight run of black
cells in any of the eight directions, over all forty-one states: it never exceeds four cells, and
at step 40 it is three, which is what "no diagonal yet" means here. The script draws the frames, reads its own PNG back,
recovers every cell and the ant's cell in all nine panels, and compares them with the run. A
mismatch fails the run.

Writes paper/figs/vn-ant-forty-steps.png
Run: python3 scripts/figures/ant_forty_steps.py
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

LAST = 40
EVERY = 5
X0, X1, Y0, Y1 = -4, 2, -2, 5          # seven across, eight down; the ant starts at (0, 0)
INK = "#1a1a1a"
ANT = "#2d5c94"
GRID = "#c9ced6"
EDGE = "#8d949e"


DIRS = [(1, 0), (0, 1), (1, 1), (1, -1)]


def longest_run(black):
    """The longest straight run of black cells, in cells, over the four axes and two diagonals."""
    best = 0
    for dx, dy in DIRS:
        for (px, py) in black:
            if (px - dx, py - dy) in black:
                continue                      # not the first cell of a run
            n, cx, cy = 0, px, py
            while (cx, cy) in black:
                n += 1
                cx, cy = cx + dx, cy + dy
            best = max(best, n)
    return best


def run(n=LAST):
    """States 0..n: (black cells, ant cell, heading)."""
    black, x, y, d = set(), 0, 0, 0
    states = [(frozenset(black), (x, y), d)]
    for t, nx, ny, nd in ant.run(set(), (0, 0), 0, n):
        if (x, y) in black:
            black.discard((x, y))
        else:
            black.add((x, y))
        x, y, d = nx, ny, nd
        states.append((frozenset(black), (x, y), d))
    return states


def draw(states):
    steps = list(range(0, LAST + 1, EVERY))
    fig, axes = plt.subplots(1, len(steps), figsize=(11.6, 2.15), dpi=200)
    for ax, t in zip(axes, steps):
        black, pos, head = states[t]
        ax.set_xlim(X0 - 0.5, X1 + 0.5)
        ax.set_ylim(Y0 - 0.5, Y1 + 0.5)        # y increases north, the paper's coordinates
        ax.set_aspect("equal")
        ax.set_xticks([])
        ax.set_yticks([])
        for s in ax.spines.values():
            s.set_color(EDGE)
            s.set_linewidth(0.8)
        for x in range(X0, X1 + 2):
            ax.plot([x - 0.5, x - 0.5], [Y0 - 0.5, Y1 + 0.5], color=GRID, linewidth=0.5,
                    zorder=1)
        for y in range(Y0, Y1 + 2):
            ax.plot([X0 - 0.5, X1 + 0.5], [y - 0.5, y - 0.5], color=GRID, linewidth=0.5,
                    zorder=1)
        for (x, y) in black:
            ax.add_patch(Rectangle((x - 0.5, y - 0.5), 1, 1, facecolor=INK, edgecolor="none",
                                   zorder=2))
        ax.add_patch(Rectangle((pos[0] - 0.5, pos[1] - 0.5), 1, 1, facecolor="none",
                               edgecolor=ANT, linewidth=1.8, zorder=6))
        dx, dy = ant.DX[head], ant.DY[head]
        ax.add_patch(FancyArrow(pos[0] - 0.26 * dx, pos[1] - 0.26 * dy, 0.52 * dx, 0.52 * dy,
                                width=0.10, head_width=0.34, head_length=0.26,
                                length_includes_head=True, color=ANT, zorder=7))
        ax.set_title("step %d" % t, fontsize=8, color=INK, pad=3)
    fig.text(0.5, 0.035,
             "Steps 0 to 40, one panel every 5 steps, not consecutive: no diagonal yet.",
             ha="center", fontsize=8.6, color=INK)
    plt.subplots_adjust(left=0.006, right=0.994, top=0.90, bottom=0.14, wspace=0.10)
    out = os.path.join(REPO, "paper", "figs", "vn-ant-forty-steps.png")
    fig.savefig(out, facecolor="white")
    print("wrote", os.path.relpath(out, REPO))
    return out


PALETTE = {"white": (255, 255, 255), "black": (26, 26, 26), "red": (184, 51, 42),
           "blue": (45, 92, 148)}


def masks(im):
    r, g, b = im[:, :, 0], im[:, :, 1], im[:, :, 2]
    red = (r - g > 60) & (r - b > 60)
    blue = ((b - r) > 40) & (b > 110)
    black = (r < 120) & (g < 120) & (b < 120)
    return red, blue, black


def panels(im):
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

    steps = list(range(0, LAST + 1, EVERY))
    cols = group([i for i, v in enumerate(grey.sum(axis=0)) if v > im.shape[0] * 0.5])
    rows = group([i for i, v in enumerate(grey.sum(axis=1)) if v > im.shape[1] * 0.5])
    assert len(cols) == 2 * len(steps), "found %d panel edges for %d panels" % (
        len(cols), len(steps))
    return [(cols[2 * k], cols[2 * k + 1]) for k in range(len(steps))], rows[0], rows[-1]


def read_cell(im, red, blue, black, px0, top, w, h, j, i):
    """One cell, from where a colour is: its middle, and each of its four edges."""
    def box(fx0, fy0, fx1, fy1):
        return (int(round(top + (i + fy0) * h)), int(round(top + (i + fy1) * h)),
                int(round(px0 + (j + fx0) * w)), int(round(px0 + (j + fx1) * w)))
    inner = box(0.18, 0.18, 0.82, 0.82)
    y0, y1, x0, x1 = inner
    sample = tuple(int(round(v)) for v in im[y0:y1, x0:x1].reshape(-1, 3).mean(axis=0))
    if blue[y0:y1, x0:x1].any():
        return "ant", sample
    if red[y0:y1, x0:x1].any():
        return "red", sample
    if black[y0:y1, x0:x1].any():
        return "black", sample
    return "white", sample


def compare(im, states):
    """Every cell of every panel against the run."""
    bounds, top, bot = panels(im)
    red, blue, black = masks(im)
    nc, nr = X1 - X0 + 1, Y1 - Y0 + 1
    bad = []
    for t, (px0, px1) in zip(range(0, LAST + 1, EVERY), bounds):
        blackc, pos, head = states[t]
        w = (px1 - px0) / nc
        h = (bot - top) / nr
        for i in range(nr):
            for j in range(nc):
                cell = (X0 + j, Y1 - i)
                want = "ant" if cell == pos else ("black" if cell in blackc else "white")
                got, sample = read_cell(im, red, blue, black, px0, top, w, h, j, i)
                if got != want:
                    bad.append((t, cell, got, want, sample))
    return bad, len(bounds) * nc * nr


def report(bad, n_cells):
    for t, cell, got, want, sample in bad[:12]:
        print("  step %d cell %s: sampled %s, image %s, rule %s"
              % (t, cell, sample, got, want))
    print("checked %d cells against the rule: %s"
          % (n_cells, "match" if not bad else "%d wrong" % len(bad)))


def check(path, states):
    from PIL import Image
    im = np.array(Image.open(path).convert("RGB")).astype(int)
    bad, n = compare(im, states)
    report(bad, n)
    assert not bad, "the drawn frames do not match the rule"


def selftest(path, states):
    """Three ways of being wrong, each of which the check must catch and name."""
    from PIL import Image
    im0 = np.array(Image.open(path).convert("RGB")).astype(int)
    bounds, top, bot = panels(im0)
    nc, nr = X1 - X0 + 1, Y1 - Y0 + 1
    w = (bounds[0][1] - bounds[0][0]) / nc
    h = (bot - top) / nr

    def cell_box(t, j, i):
        px0 = bounds[t][0]
        return (int(round(top + i * h)), int(round(top + (i + 1) * h)),
                int(round(px0 + j * w)), int(round(px0 + (j + 1) * w)))

    cases = []
    im = im0.copy()                                   # 1. a fill repainted
    a, b, c, d = cell_box(0, 0, 0)
    im[a:b, c:d] = PALETTE["black"]
    cases.append(("a fill repainted", im))
    im = im0.copy()                                   # 2. a cell made ant
    a, b, c, d = cell_box(0, 1, 0)
    im[a:b, c:d] = PALETTE["blue"]
    cases.append(("a blue cell added", im))
    im = im0.copy()                                   # 3. a black cell made white
    st = states[LAST][0]
    for t in (LAST,):
        px0 = bounds[-1][0]
        for i in range(nr):
            for j in range(nc):
                if (X0 + j, Y1 - i) in st:
                    a, b, c, d = cell_box(-1, j, i)
                    im[a:b, c:d] = PALETTE["white"]
                    break
    cases.append(("a black cell made white", im))

    for name, im in cases:
        bad, _ = compare(im, states)
        assert bad, "the check did not catch %s" % name
        t, cell, got, want, sample = bad[0]
        print("selftest, %-24s caught: step %d cell %s, sampled %s, image %s, rule %s"
              % (name, t, cell, sample, got, want))


if __name__ == "__main__":
    states = run()
    for t in range(0, LAST + 1, EVERY):
        black, pos, head = states[t]
        print("step %2d  ant %s heading %d  black %2d" % (t, pos, head, len(black)))
    runs = [longest_run(states[t][0]) for t in range(0, LAST + 1)]
    print("longest straight run of black cells, any direction: %d at step 40, %d over the "
          "forty steps" % (runs[LAST], max(runs)))
    assert max(runs) <= 4, "a run of %d cells is longer than this figure's caption allows" % max(
        runs)
    path = draw(states)
    check(path, states)
    selftest(path, states)
