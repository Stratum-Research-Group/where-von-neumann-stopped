#!/usr/bin/env python3
"""Figure source: the ant's own step, eight frames.

Operation: Langton's ant from an empty plane, steps 0 to 7, one panel per step. The rule is
chapter 7's: a cell is white or black, the ant turns right on white and left on black, flips
the cell it is on, and steps forward in its new heading. The run is `checker/lib/ant.py`, the
repository's own transcription of that rule.

Each panel marks the cell flipped in that step. A flip can go either way, and the figure says
which: red filled when the cell turns black, red ringed when it turns white, so the caption's
claim holds at every step. The ant is the blue square, its heading the arrow inside it.

The script draws the frames and then reads its own PNG back, recovering every cell's colour and
the ant's cell, and compares all eight panels with the run. A mismatch fails the run, so the
picture is tested against the rule rather than against itself.

Writes paper/figs/vn-ant-step-frames.png
Run: python3 scripts/figures/ant_step_frames.py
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

STEPS = 7
X0, X1, Y0, Y1 = -2, 2, -2, 2          # the window every panel shares
INK = "#1a1a1a"
HIL = "#b8332a"
ANT = "#2d5c94"
GRID = "#c9ced6"
EDGE = "#8d949e"


def run(n=STEPS):
    """States 0..n: (black cells, ant cell, heading, cell flipped to reach it)."""
    black, x, y, d = set(), 0, 0, 0
    states = [(frozenset(black), (x, y), d, None)]
    for t, nx, ny, nd in ant.run(set(), (0, 0), 0, n):
        flipped = (x, y)
        was_black = flipped in black
        if was_black:
            black.discard(flipped)
        else:
            black.add(flipped)
        states.append((frozenset(black), (nx, ny), nd, (flipped, was_black)))
        x, y, d = nx, ny, nd
    return states


def draw(states):
    fig, axes = plt.subplots(1, len(states), figsize=(11.6, 2.35), dpi=200)
    for ax, t in zip(axes, range(len(states))):
        black, pos, head, flip = states[t]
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
        if flip is not None:
            (fx, fy), was_black = flip
            if was_black:
                ax.add_patch(Rectangle((fx - 0.5, fy - 0.5), 1, 1, facecolor="none",
                                       edgecolor=HIL, linewidth=1.8, zorder=5))
            else:
                ax.add_patch(Rectangle((fx - 0.5, fy - 0.5), 1, 1, facecolor=HIL,
                                       edgecolor="none", zorder=3))
        ax.add_patch(Rectangle((pos[0] - 0.5, pos[1] - 0.5), 1, 1, facecolor="none",
                               edgecolor=ANT, linewidth=1.8, zorder=6))
        dx, dy = ant.DX[head], ant.DY[head]
        ax.add_patch(FancyArrow(pos[0] - 0.26 * dx, pos[1] - 0.26 * dy, 0.52 * dx, 0.52 * dy,
                                width=0.10, head_width=0.34, head_length=0.26,
                                length_includes_head=True, color=ANT, zorder=7))
        ax.set_title("step %d" % t, fontsize=8, color=INK, pad=3)
    fig.text(0.5, 0.035,
             "Eight steps: red filled where the cell turns black, red ringed where it turns white.",
             ha="center", fontsize=8.6, color=INK)
    plt.subplots_adjust(left=0.006, right=0.994, top=0.90, bottom=0.16, wspace=0.10)
    out = os.path.join(REPO, "paper", "figs", "vn-ant-step-frames.png")
    fig.savefig(out, facecolor="white")
    print("wrote", os.path.relpath(out, REPO))
    return out


PALETTE = {"white": (255, 255, 255), "black": (26, 26, 26), "red": (184, 51, 42),
           "blue": (45, 92, 148)}


def masks(im):
    """The three colours the figure draws with, read by hue so a blended edge pixel still counts."""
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

    cols = group([i for i, v in enumerate(grey.sum(axis=0)) if v > im.shape[0] * 0.5])
    rows = group([i for i, v in enumerate(grey.sum(axis=1)) if v > im.shape[1] * 0.5])
    assert len(cols) == 2 * (STEPS + 1), "found %d panel edges for %d panels" % (
        len(cols), STEPS + 1)
    return [(cols[2 * k], cols[2 * k + 1]) for k in range(STEPS + 1)], rows[0], rows[-1]


def read_cell(im, red, blue, black, px0, top, w, h, j, i):
    """One cell, from where a colour is: its middle, and each of its four edges.

    A ringed flip can show red on three edges and not four, because the ant's blue box is drawn
    over the ring on the edge the two cells share. Three of four is a ring.
    """
    def box(fx0, fy0, fx1, fy1):
        return (int(round(top + (i + fy0) * h)), int(round(top + (i + fy1) * h)),
                int(round(px0 + (j + fx0) * w)), int(round(px0 + (j + fx1) * w)))
    inner = box(0.18, 0.18, 0.82, 0.82)
    edges = [box(0.15, 0.00, 0.85, 0.16), box(0.15, 0.84, 0.85, 1.00),
             box(0.00, 0.15, 0.16, 0.85), box(0.84, 0.15, 1.00, 0.85)]
    y0, y1, x0, x1 = inner
    sample = tuple(int(round(v)) for v in im[y0:y1, x0:x1].reshape(-1, 3).mean(axis=0))
    if blue[y0:y1, x0:x1].any():
        return "ant", sample
    if red[y0:y1, x0:x1].any():
        return "red", sample
    if black[y0:y1, x0:x1].any():
        return "black", sample
    if sum(1 for a, b, c, d in edges if red[a:b, c:d].any()) >= 3:
        return "red ring", sample
    return "white", sample


def compare(im, states):
    """Every cell of every panel against the run."""
    bounds, top, bot = panels(im)
    red, blue, black = masks(im)
    n = X1 - X0 + 1
    bad = []
    for t, (px0, px1) in enumerate(bounds):
        blackc, pos, head, flip = states[t]
        w = (px1 - px0) / n
        h = (bot - top) / n
        for i in range(n):
            for j in range(n):
                cell = (X0 + j, Y1 - i)
                if cell == pos:
                    want = "ant"
                elif flip is not None and cell == flip[0]:
                    want = "red ring" if flip[1] else "red"
                elif cell in blackc:
                    want = "black"
                else:
                    want = "white"
                got, sample = read_cell(im, red, blue, black, px0, top, w, h, j, i)
                if got != want:
                    bad.append((t, cell, got, want, sample))
    return bad, len(bounds) * n * n


def report(bad, n_cells):
    for t, cell, got, want, sample in bad[:12]:
        print("  panel %d cell %s: sampled %s, image %s, rule %s"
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
    n = X1 - X0 + 1
    w = (bounds[0][1] - bounds[0][0]) / n
    h = (bot - top) / n

    def cell_box(t, j, i):
        px0 = bounds[t][0]
        return (int(round(top + i * h)), int(round(top + (i + 1) * h)),
                int(round(px0 + j * w)), int(round(px0 + (j + 1) * w)))

    cases = []
    # 1. a fill repainted: a white cell made black
    im = im0.copy()
    a, b, c, d = cell_box(0, 0, 0)
    im[a:b, c:d] = PALETTE["black"]
    cases.append(("a fill repainted", im))
    # 2. a ring removed: a ringed cell's edges painted white
    im = im0.copy()
    for t in range(len(bounds)):
        st = states[t]
        if st[3] is not None and st[3][1]:
            for i in range(n):
                for j in range(n):
                    if (X0 + j, Y1 - i) == st[3][0]:
                        a, b, c, d = cell_box(t, j, i)
                        im[a:b, c:c + 2] = PALETTE["white"]
                        im[a:b, d - 2:d] = PALETTE["white"]
                        im[a:a + 2, c:d] = PALETTE["white"]
                        im[b - 2:b, c:d] = PALETTE["white"]
            break
    cases.append(("a ring removed", im))
    # 3. a colour moved: a red-filled cell made white
    im = im0.copy()
    for t in range(len(bounds)):
        st = states[t]
        if st[3] is not None and not st[3][1]:
            for i in range(n):
                for j in range(n):
                    if (X0 + j, Y1 - i) == st[3][0]:
                        a, b, c, d = cell_box(t, j, i)
                        im[a:b, c:d] = PALETTE["white"]
            break
    cases.append(("a colour moved", im))

    for name, im in cases:
        bad, _ = compare(im, states)
        assert bad, "the check did not catch %s" % name
        t, cell, got, want, sample = bad[0]
        print("selftest, %-16s caught: panel %d cell %s, sampled %s, image %s, rule %s"
              % (name, t, cell, sample, got, want))


if __name__ == "__main__":
    states = run()
    for t, (black, pos, head, flip) in enumerate(states):
        print("step %d  ant %s heading %d  black %2d  flip %s%s"
              % (t, pos, head, len(black),
                 flip[0] if flip else "-", " to white" if flip and flip[1] else ""))
    path = draw(states)
    check(path, states)
    selftest(path, states)
