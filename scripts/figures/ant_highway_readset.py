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
    print("wrote", os.path.relpath(out, REPO))
    return out, (x0, y0, x1, y1)


def check(path, black, pos, read_set, box):
    """Read the drawn PNG back and compare every cell with the run and the read set."""
    from PIL import Image
    import numpy as np
    im = np.array(Image.open(path).convert("RGB")).astype(int)
    x0, y0, x1, y1 = box
    # the panel is the whole image inside its frame; find the frame by the edge colour
    grey = (np.abs(im[:, :, 0] - int(EDGE[1:3], 16)) < 26) & \
           (np.abs(im[:, :, 1] - int(EDGE[3:5], 16)) < 26) & \
           (np.abs(im[:, :, 2] - int(EDGE[5:7], 16)) < 26)
    rows = [i for i, v in enumerate(grey.sum(axis=1)) if v > im.shape[1] * 0.9]
    cols = [i for i, v in enumerate(grey.sum(axis=0)) if v > im.shape[0] * 0.9]
    top, bot, lef, rig = min(rows), max(rows), min(cols), max(cols)
    w = (rig - lef) / SPAN
    h = (bot - top) / SPAN
    bad = 0
    for i in range(SPAN):
        for j in range(SPAN):
            cx = int(lef + (j + 0.5) * w)
            cy = int(top + (i + 0.5) * h)
            cellpx = im[cy - 4:cy + 5, cx - 4:cx + 5]
            isblue = (cellpx[:, :, 2] > 100) & (cellpx[:, :, 2] - cellpx[:, :, 0] > 40)
            border = np.concatenate([isblue[0], isblue[-1], isblue[1:-1, 0], isblue[1:-1, -1]])
            centre = cellpx[3:6, 3:6]
            cell = (x0 + j, y1 - i)
            marked = cell in read_set or cell == pos
            if marked:
                # a marked cell carries blue at its border: the read set's ring or the ant's fill
                got = "marked" if isblue.mean() > 0.10 else "?"
                want = "marked"
            else:
                # an unmarked cell carries no blue, and its centre holds the rule's colour
                got = "white" if centre.mean() > 200 and isblue[3:6, 3:6].mean() < 0.05 else (
                    "black" if centre.mean() < 80 and isblue[3:6, 3:6].mean() < 0.05 else "?")
                want = "black" if cell in black else "white"
            if got != want:
                bad += 1
                if bad <= 8:
                    print("  cell %s: image %s, rule %s" % (cell, got, want))
    print("checked %d cells in the window: %s" % (SPAN * SPAN, "match" if bad == 0 else
                                                   "%d wrong" % bad))
    assert bad == 0, "the drawn window does not match the run"


if __name__ == "__main__":
    black, pos, head, read, turns = run()
    read_set = measure(black, pos, read, turns)
    path, box = draw(black, pos, head, read_set)
    check(path, black, pos, read_set, box)
