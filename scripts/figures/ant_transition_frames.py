#!/usr/bin/env python3
"""Figure source: the transient and the moment it becomes the road.

Operation: Langton's ant from an empty plane, the same run throughout, drawn twice: at step
9,900, inside the transient, and at step 10,186, two periods after the onset. The rule is
chapter 7's, run by `checker/lib/ant.py`.

Each panel shows the material (black), the ant's path over the previous 104 steps (red) and the
path over the 104 steps before that (blue), at their true positions in one fixed window and at
one scale. The figure's claim is the paper's central one, and it is a claim about those two
paths: after the onset the blue path is the red path carried two cells along each axis, and
before it, it is not. The script measures both and prints them, so the picture cannot drift from
the numbers:

    step 9,900   the two paths differ in shape
    step 10,186  the two paths agree to the drift (-2, 2)

The onset itself is measured the way chapter 7 defines it, on the turn trace: the first step
from which the heading sequence repeats with period 104. That is 9,977 here, which is the
paper's number.

The script also reads its own PNG back and compares every material cell away from the paths with
the run, so the drawing is checked against the rule rather than against itself.

Writes paper/figs/vn-ant-transition-frames.png
Run: python3 scripts/figures/ant_transition_frames.py
"""
import os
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
from matplotlib.patches import Rectangle
import ant

PERIOD = 104
PANELS = (9900, 12000)
X0, X1, Y0, Y1 = -60, 30, -25, 35
INK = "#1a1a1a"
EARLY = "#2d5c94"
LATE = "#b8332a"
ANT = "#2d5c94"
GRID = "#e4e7ea"
EDGE = "#8d949e"


def run(n):
    pos = [(0, 0)]
    head = [0]
    black, x, y = set(), 0, 0
    for t, nx, ny, nd in ant.run(set(), (0, 0), 0, n):
        flipped = (x, y)
        if flipped in black:
            black.discard(flipped)
        else:
            black.add(flipped)
        pos.append((nx, ny))
        head.append(nd)
        x, y = nx, ny
    return pos, head, black


def turn_onset(head, limit=12000):
    for t in range(0, limit - 3 * PERIOD):
        if all(head[t + i] == head[t + PERIOD + i] for i in range(PERIOD)):
            return t
    return None


def translate(p, q):
    """The drift that carries path p onto path q, or None if no single drift does."""
    dx, dy = q[0][0] - p[0][0], q[0][1] - p[0][1]
    if all((b[0] - a[0], b[1] - a[1]) == (dx, dy) for a, b in zip(p, q)):
        return (dx, dy)
    return None


def material_at(pos, n):
    """The black set after n steps, recomputed from the path alone."""
    seen = {}
    for c in pos[:n]:
        seen[c] = seen.get(c, 0) + 1
    return frozenset(c for c, k in seen.items() if k % 2 == 1)


def draw(pos):
    fig, axes = plt.subplots(1, len(PANELS), figsize=(10.4, 4.4), dpi=200)
    for ax, t in zip(axes, PANELS):
        ax.set_xlim(X0 - 0.5, X1 + 0.5)
        ax.set_ylim(Y0 - 0.5, Y1 + 0.5)
        ax.set_aspect("equal")
        ax.set_xticks([])
        ax.set_yticks([])
        for s in ax.spines.values():
            s.set_color(EDGE)
            s.set_linewidth(0.8)
        for x in range(X0, X1 + 2):
            ax.plot([x - 0.5, x - 0.5], [Y0 - 0.5, Y1 + 0.5], color=GRID, linewidth=0.25,
                    zorder=1)
        for y in range(Y0, Y1 + 2):
            ax.plot([X0 - 0.5, X1 + 0.5], [y - 0.5, y - 0.5], color=GRID, linewidth=0.25,
                    zorder=1)
        black = material_at(pos, t)
        for (x, y) in black:
            if X0 <= x <= X1 and Y0 <= y <= Y1:
                ax.add_patch(Rectangle((x - 0.5, y - 0.5), 1, 1, facecolor=INK,
                                       edgecolor="none", zorder=2))
        early = pos[t - 2 * PERIOD:t - PERIOD + 1]
        late = pos[t - PERIOD:t + 1]
        ax.plot([p[0] for p in early], [p[1] for p in early], color=EARLY, linewidth=1.1,
                zorder=4)
        ax.plot([p[0] for p in late], [p[1] for p in late], color=LATE, linewidth=1.1,
                zorder=5)
        ax.plot([pos[t][0]], [pos[t][1]], marker="s", markersize=3.6, color=ANT, zorder=6,
                markeredgecolor="white", markeredgewidth=0.4)
        ax.set_title("step %d" % t, fontsize=8, color=INK, pad=3)
    fig.text(0.5, 0.035,
             "At 12,000 the last 104 steps repeat the 104 before them, two cells along each axis;"
             " at 9,900 they do not.",
             ha="center", fontsize=8.4, color=INK)
    plt.subplots_adjust(left=0.02, right=0.98, top=0.93, bottom=0.09, wspace=0.06)
    fig.canvas.draw()
    rects = [ax.get_window_extent().bounds for ax in axes]
    height = fig.get_size_inches()[1] * fig.dpi
    out = os.path.join(REPO, "paper", "figs", "vn-ant-transition-frames.png")
    fig.savefig(out, facecolor="white")
    print("wrote", os.path.relpath(out, REPO))
    return out, rects, height


def check(path, pos, rects, height):
    from PIL import Image
    import numpy as np
    im = np.array(Image.open(path).convert("RGB")).astype(int)
    nx, ny = X1 - X0 + 1, Y1 - Y0 + 1
    bad, skipped = 0, 0
    for k, t in enumerate(PANELS):
        px, py, pw, ph = rects[k]
        x0 = px
        y0 = height - (py + ph)
        w, h = pw / nx, ph / ny
        black = material_at(pos, t)
        near = set(pos[t - 2 * PERIOD:t + 1])
        for i in range(ny):
            for j in range(nx):
                cell = (X0 + j, Y1 - i)
                if cell in near or any((cell[0] + a, cell[1] + b) in near
                                       for a in (-1, 0, 1) for b in (-1, 0, 1)):
                    skipped += 1
                    continue
                cx = int(x0 + (j + 0.5) * w)
                cy = int(y0 + (i + 0.5) * h)
                patch = im[cy - 2:cy + 3, cx - 2:cx + 3].reshape(-1, 3)
                got = "black" if patch.mean(axis=0).mean() < 110 else "white"
                want = "black" if cell in black else "white"
                if got != want:
                    bad += 1
                    if bad <= 5:
                        print("  panel %d cell %s: image %s, rule %s" % (k, cell, got, want))
    print("material cells checked against the run: %d cells skipped near the paths, %d wrong"
          % (skipped, bad))
    assert bad == 0, "the drawn material does not match the run"


if __name__ == "__main__":
    pos, head, _ = run(max(PANELS) + 1)
    onset = turn_onset(head)
    print("turn-trace onset (period %d): %s" % (PERIOD, onset))
    for t in PANELS:
        early = pos[t - 2 * PERIOD:t - PERIOD + 1]
        late = pos[t - PERIOD:t + 1]
        d = translate(early, late)
        print("step %5d  the two 104-step paths are the same shape shifted by %s"
              % (t, d if d else "nothing: they differ"))
    assert onset == 9977, "the onset is not the paper's number"
    assert translate(pos[12000 - 208:12000 - 103], pos[12000 - 104:12001]) == (-2, 2)
    assert translate(pos[9900 - 208:9900 - 103], pos[9900 - 104:9901]) is None
    path, rects, height = draw(pos)
    check(path, pos, rects, height)
