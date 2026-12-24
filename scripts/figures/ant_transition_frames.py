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

The script also reads its own PNG back and compares every cell of both panels with the run: the
material's colour, and which cells each of the two paths passes through. The paths' cells are read
by where the colour is, not by a colour average, so a path drawn a cell off its own route fails.

Writes paper/figs/vn-ant-transition-frames.png
Run: python3 scripts/figures/ant_transition_frames.py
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


def masks(im):
    """The colours the figure draws with, read by hue so a blended edge pixel still counts."""
    r, g, b = im[:, :, 0], im[:, :, 1], im[:, :, 2]
    red = (r - g > 60) & (r - b > 60)
    blue = ((b - r) > 40) & (b > 110)
    black = (r < 120) & (g < 120) & (b < 120)
    return red, blue, black


def frame(rect, shape):
    """Where a panel's cells are, from the axes box matplotlib drew into."""
    px, py, pw, ph = rect
    nx, ny = X1 - X0 + 1, Y1 - Y0 + 1
    return px, shape[0] - (py + ph), pw / nx, ph / ny


def read_cell(im, red, blue, black, left, top, w, h, j, i):
    """One cell, from where the colour is: a path crosses the middle, the material fills it.

    A path is a line through the cell's centre, so it covers a strip of the cell's middle and
    little else. Material is a solid square over the cell's box. Reading the middle tells the
    two apart without either one being assumed from the other.
    """
    cy0 = int(np.floor(top + i * h)); cy1 = int(np.ceil(top + (i + 1) * h))
    cx0 = int(np.floor(left + j * w)); cx1 = int(np.ceil(left + (j + 1) * w))
    cy1 = max(cy1, cy0 + 1); cx1 = max(cx1, cx0 + 1)
    iy0 = int(np.ceil(cy0 + 0.18 * (cy1 - cy0))); iy1 = int(np.floor(cy1 - 0.18 * (cy1 - cy0)))
    ix0 = int(np.ceil(cx0 + 0.18 * (cx1 - cx0))); ix1 = int(np.floor(cx1 - 0.18 * (cx1 - cx0)))
    iy1 = max(iy1, iy0 + 1); ix1 = max(ix1, ix0 + 1)
    area = max(1, (iy1 - iy0) * (ix1 - ix0))
    sample = tuple(int(round(v)) for v in im[iy0:iy1, ix0:ix1].reshape(-1, 3).mean(axis=0))
    got = set()
    if red[iy0:iy1, ix0:ix1].sum() >= max(1, 0.12 * area):
        got.add("red")
    if blue[iy0:iy1, ix0:ix1].sum() >= max(1, 0.12 * area):
        got.add("blue")
    if not got and black[iy0:iy1, ix0:ix1].sum() >= max(1, 0.50 * area):
        got.add("black")
    if not got:
        got.add("white")
    return got, sample


def wanted(t, cell, pos, black):
    """What the run says this cell carries: a path, the ant, or the material's colour.

    The second return says whether the cell carries a path at all. Where the two paths run
    through one cell the later line is drawn over the earlier, and the earlier still shows
    beside it, so a path cell is held to the colour the run requires and not to that alone.
    """
    early = set(pos[t - 2 * PERIOD:t - PERIOD + 1])
    late = set(pos[t - PERIOD:t + 1])
    if cell == pos[t]:
        return {"blue"}, True                # the ant's marker is drawn over the cell's middle
    if cell in late:
        return {"red"}, True                 # the later path is drawn over the earlier one
    if cell in early:
        return {"blue"}, True
    return ({"black"} if cell in black else {"white"}), False


def compare(im, pos, rects):
    """Every cell of every panel against the run: the paths' cells and the material's."""
    red, blue, blackm = masks(im)
    bad, cells = [], 0
    for k, t in enumerate(PANELS):
        left, top, w, h = frame(rects[k], im.shape)
        black = material_at(pos, t)
        for i in range(Y1 - Y0 + 1):
            for j in range(X1 - X0 + 1):
                cell = (X0 + j, Y1 - i)
                want, has_path = wanted(t, cell, pos, black)
                got, sample = read_cell(im, red, blue, blackm, left, top, w, h, j, i)
                cells += 1
                if (want - got) or (not has_path and (got - want)):
                    bad.append((t, cell, got, want, sample))
    return bad, cells


def report(bad, n_cells):
    for t, cell, got, want, sample in bad[:12]:
        print("  step %d cell %s: sampled %s, image says %s, the run says %s"
              % (t, cell, sample, "/".join(sorted(got)), "/".join(sorted(want))))
    print("checked %d panels, %d cells (material and both paths): %s"
          % (len(PANELS), n_cells, "all match" if not bad else "%d wrong" % len(bad)))


def check(path, pos, rects, height):
    from PIL import Image
    im = np.array(Image.open(path).convert("RGB")).astype(int)
    bad, n = compare(im, pos, rects)
    report(bad, n)
    assert not bad, "the drawn material or paths do not match the run"


def selftest(path, pos, rects, height):
    """Three ways of being wrong, each of which the check must catch and name."""
    from PIL import Image
    im0 = np.array(Image.open(path).convert("RGB")).astype(int)

    def paint(im, k, cell, colour, margin=1):
        left, top, w, h = frame(rects[k], im.shape)
        j, i = cell[0] - X0, Y1 - cell[1]
        cy0 = int(np.floor(top + i * h)) - margin; cy1 = int(np.ceil(top + (i + 1) * h)) + margin
        cx0 = int(np.floor(left + j * w)) - margin; cx1 = int(np.ceil(left + (j + 1) * w)) + margin
        im[cy0:cy1, cx0:cx1] = colour

    t = PANELS[0]
    black = material_at(pos, t)
    cells = [(X0 + j, Y1 - i) for i in range(Y1 - Y0 + 1) for j in range(X1 - X0 + 1)]
    abl = [c for c in cells if wanted(t, c, pos, black) == ({"black"}, False)]
    awhite = [c for c in cells if wanted(t, c, pos, black) == ({"white"}, False)]
    ared = [c for c in cells if wanted(t, c, pos, black)[0] == {"red"}]
    assert abl and awhite and ared, "not enough cells to break"
    cases = [("a black material cell erased", abl[0], (255, 255, 255), 1),
             ("the red path erased at one cell", ared[0], (255, 255, 255), 0),
             ("a red line drawn off the path", awhite[0], (184, 51, 42), 0)]
    for name, cell, colour, margin in cases:
        im = im0.copy()
        paint(im, 0, cell, colour, margin)
        bad, _ = compare(im, pos, rects)
        assert bad, "the check did not catch %s" % name
        hit = [b for b in bad if b[1] == cell]
        assert hit, "the check caught something, but not the cell that was changed: %s" % (
            bad[0],)
        t_got, cell_got, got, want, sample = hit[0]
        print("selftest, %-30s caught: step %d cell %s, sampled %s, image says %s, "
              "the run says %s" % (name, t_got, cell_got, sample, "/".join(sorted(got)),
                                   "/".join(sorted(want))))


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
    selftest(path, pos, rects, height)
