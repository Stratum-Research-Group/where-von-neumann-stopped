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

import matplotlib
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
        ax.set_ylim(Y1 + 0.5, Y0 - 0.5)        # y increases downward, as the rule has it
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


def check(path, states):
    """Read the drawn PNG back and compare every panel with the run."""
    from PIL import Image
    import numpy as np
    im = np.array(Image.open(path).convert("RGB")).astype(int)
    grey = (np.abs(im[:, :, 0] - int(EDGE[1:3], 16)) < 26) & \
           (np.abs(im[:, :, 1] - int(EDGE[3:5], 16)) < 26) & \
           (np.abs(im[:, :, 2] - int(EDGE[5:7], 16)) < 26)
    colsum = grey.sum(axis=0)
    rowsum = grey.sum(axis=1)
    def group(idx):
        out = []
        for i in idx:
            if out and i - out[-1][-1] <= 2:
                out[-1].append(i)
            else:
                out.append([i])
        return [int(round(sum(g) / len(g))) for g in out]

    cols = group([i for i, v in enumerate(colsum) if v > im.shape[0] * 0.5])
    rows = group([i for i, v in enumerate(rowsum) if v > im.shape[1] * 0.02])
    assert len(cols) == 2 * (STEPS + 1), "found %d panel edges for %d panels" % (
        len(cols), STEPS + 1)
    bounds = [(cols[2 * k], cols[2 * k + 1]) for k in range(STEPS + 1)]
    y0, y1 = rows[0], rows[-1]
    n = X1 - X0 + 1
    ok = True
    for t, (x0, x1) in enumerate(bounds):
        black, pos, head, flip = states[t]
        w = (x1 - x0) / n
        h = (y1 - y0) / n
        for i in range(n):
            for j in range(n):
                cx = int(x0 + (j + 0.5) * w)
                cy = int(y0 + (i + 0.5) * h)
                patch = im[cy - 5:cy + 6, cx - 5:cx + 6].reshape(-1, 3)
                blue = ((patch[:, 2] > 100) & (patch[:, 2] - patch[:, 0] > 40)).sum()
                m = patch.mean(axis=0)
                cellpix = im[int(cy - w / 2) + 2:int(cy + w / 2) - 1,
                              int(cx - w / 2) + 2:int(cx + w / 2) - 1].reshape(-1, 3)
                reds = ((cellpix[:, 0] > 130) & (cellpix[:, 1] < 110) & (cellpix[:, 2] < 110))
                cell = (X0 + j, Y0 + i)
                if blue > 6:
                    got = "ant"
                elif m.mean() < 80:
                    got = "black"
                elif reds.mean() > 0.5:
                    got = "red"
                elif reds.sum() > 12:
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
                    ok = False
                    print("  panel %d cell %s: image %s, rule %s" % (t, cell, got, want))
    print("checked %d panels against the rule: %s" % (len(bounds), "match" if ok else "MISMATCH"))
    assert ok, "the drawn frames do not match the rule"


if __name__ == "__main__":
    states = run()
    for t, (black, pos, head, flip) in enumerate(states):
        print("step %d  ant %s heading %d  black %2d  flip %s%s"
              % (t, pos, head, len(black),
                 flip[0] if flip else "-", " to white" if flip and flip[1] else ""))
    path = draw(states)
    check(path, states)
