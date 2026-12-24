#!/usr/bin/env python3
"""Figure source: the AND and the NOT as drawn, cell for cell, from the gate library's own cells.

The two figures are transcriptions of the 2002 construction at 600 dpi. What the tree holds of them
is the direction of every cell, in `antlib.GATES`, where '#' is a to-right cell and '.' a to-left
one; what it does not hold is the digitisation itself, so the hatched breaks and the 600 dpi are
provenance and stay on the captions' word.

This script draws both gates from the library in the committed figures' palette, to-left blue,
to-right tan, grey where the committed figure has a hatched break, with the same title and legend.
It then does two checks.

First it reads its own PNG back and asserts every cell's fill against the character the library holds
for that cell. Second it reads the committed transcription and asserts that every cell the library
calls a body cell carries the same direction class there. A cell where the two disagree is reported
with both classes and the run stops: neither side is adjusted.

Writes paper/figs/fig-07-and.png and paper/figs/fig-08-not.png, the paper's Figures 8 and 9.
Run: python3 scripts/figures/gate_grids.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
PKG = os.path.join(REPO, "tests", "vn29-constructor", "12-e0-theorem-periods-copy-pairbank",
                   "repro", "antmachine_pkg")
sys.path.insert(0, PKG)

import numpy as np
import matplotlib
PINNED_MATPLOTLIB = "3.10.9"
if matplotlib.__version__ != PINNED_MATPLOTLIB:
    sys.exit("matplotlib %s is not the pinned %s: the committed PNG was drawn under %s"
             % (matplotlib.__version__, PINNED_MATPLOTLIB, PINNED_MATPLOTLIB))
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from PIL import Image

import antlib

BLUE = (201, 216, 235)      # to-left, as the committed figure colours it
TAN = (232, 214, 194)       # to-right
GREY = (221, 221, 221)      # a hatched break in the drawing
DASH = (70, 70, 70)
INK = "#1a1a1a"
GATES = (("AND", "fig-07-and.png", "AND as drawn, cell for cell"),
         ("NOT", "fig-08-not.png", "NOT as drawn, cell for cell"))
# The transcriptions as they were before this script existed, kept as the reference the drawing is
# checked against. Without them the comparison would read back the file this script had just written.
REFERENCE = os.path.join(REPO, "tests", "vn29-constructor", "01-stage2-figure-fidelity",
                         "gate_transcriptions", "%s")
# The committed transcriptions are drawn on one row more than the library's body holds: 23 rows for
# the AND against the library's 22, and 14 for the NOT against its 13. The comparison is at that
# geometry, with the library's row 0 against the transcription's row 0; the extra row is the last
# one and carries nothing the library names.
ROWS_IN_TRANSCRIPTION = {"AND": 23, "NOT": 14}


def rows_of(name):
    return antlib.GATES[name][0]


def classify(rgb):
    for label, ref in (("tan", TAN), ("blue", BLUE), ("grey", GREY)):
        if all(abs(int(rgb[k]) - ref[k]) <= 8 for k in range(3)):
            return label
    return None


def sample(im, x0, y0, w, h, r, c, fx=0.28, fy=0.28):
    """Sample off the cell's centre, where both this figure and the committed one draw their mark."""
    cx = int(round(x0 + (c + fx) * w))
    cy = int(round(y0 + (r + fy) * h))
    patch = im[cy - 2:cy + 3, cx - 2:cx + 3].reshape(-1, 3)
    if not len(patch):
        return None
    counts = {}
    for px in patch:
        k = classify(px)
        counts[k] = counts.get(k, 0) + 1
    return max(counts, key=counts.get)


def _erode(mask, k=4):
    """Keep only pixels with a k-pixel block of the same colour around them, which drops text edges."""
    out = mask.copy()
    for dy in range(-k, k + 1):
        for dx in range(-k, k + 1):
            out &= np.roll(np.roll(mask, dy, axis=0), dx, axis=1)
    return out


def read_committed(path, rows, n_rows):
    im = np.array(Image.open(path).convert("RGB")).astype(int)
    mask = np.zeros(im.shape[:2], bool)
    for ref in (BLUE, TAN, GREY):
        mask |= (np.abs(im - np.array(ref)) < 10).all(axis=2)
    ys, xs = np.nonzero(_erode(mask))
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    w = (x1 - x0 + 1) / float(len(rows[0]))
    h = (y1 - y0 + 1) / float(n_rows)
    grid = {}
    for r in range(n_rows):
        for c in range(len(rows[0])):
            grid[(r, c)] = sample(im, x0, y0, w, h, r, c)
    return grid, (x0, y0, w, h), im.shape


def hatched_cells(grid):
    return {k for k, v in grid.items() if v == "grey"}


def draw(name, png, title, hatch):
    rows = rows_of(name)
    n_r, n_c = len(rows), len(rows[0])
    fig = plt.figure(figsize=(n_c * 0.30 + 2.2, n_r * 0.30 + 0.9), dpi=200)
    ax = fig.add_axes([0.02, 0.03, n_c * 0.30 / (n_c * 0.30 + 2.2), (n_r * 0.30) / (n_r * 0.30 + 0.9)])
    ax.set_xlim(0, n_c)
    ax.set_ylim(n_r, 0)
    ax.set_aspect("auto")
    ax.set_xticks([]); ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_visible(False)
    for r in range(n_r):
        for c in range(n_c):
            if (r, c) in hatch:
                face = GREY
            elif rows[r][c] == "#":
                face = TAN
            else:
                face = BLUE
            ax.add_patch(Rectangle((c, r), 1, 1, facecolor=np.array(face) / 255.0,
                                   edgecolor=(1, 1, 1), linewidth=0.6))
            ax.plot([c + 0.33, c + 0.67], [r + 0.5, r + 0.5], color=np.array(DASH) / 255.0,
                    linewidth=1.1, solid_capstyle="butt")
    fig.text(0.5, 0.985, title, fontsize=11, color=INK, ha="center", va="top")
    gx = 0.02 + n_c * 0.30 / (n_c * 0.30 + 2.2) + 0.03
    fig.text(gx, 0.90, "blue: arrow left", fontsize=8.5, color=INK, va="top")
    fig.text(gx, 0.855, "tan: arrow right", fontsize=8.5, color=INK, va="top")
    fig.text(gx, 0.81, "grey: hatched gap", fontsize=8.5, color=INK, va="top")
    out = os.path.join(REPO, "paper", "figs", png)
    fig.savefig(out, facecolor="white")
    box = ax.get_window_extent().bounds
    plt.close(fig)
    print("wrote", os.path.relpath(out, REPO))
    return out, box, (n_c, n_r)


def check_own(path, name, hatch):
    rows = rows_of(name)
    im = np.array(Image.open(path).convert("RGB")).astype(int)
    mask = np.zeros(im.shape[:2], bool)
    for ref in (BLUE, TAN):
        mask |= (np.abs(im - np.array(ref)) < 10).all(axis=2)
    ys, xs = np.nonzero(mask)
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    w = (x1 - x0 + 1) / float(len(rows[0]))
    h = (y1 - y0 + 1) / float(len(rows))
    bad = []
    for r in range(len(rows)):
        for c in range(len(rows[0])):
            want = "grey" if (r, c) in hatch else ("tan" if rows[r][c] == "#" else "blue")
            got = sample(im, x0, y0, w, h, r, c)
            if got != want:
                bad.append(((r, c), got, want))
    for cell, got, want in bad[:6]:
        print("  own cell %s: image says %s, the library says %s" % (cell, got, want))
    print("%s: checked %d cells of its own PNG: %s"
          % (name, len(rows) * len(rows[0]), "all match" if not bad else "%d wrong" % len(bad)))
    assert not bad, "%s does not match the gate library" % name


def compare_committed(name, grid, hatch):
    rows = rows_of(name)
    bad = []
    for r in range(len(rows)):
        for c in range(len(rows[0])):
            if (r, c) in hatch:
                continue
            want = "tan" if rows[r][c] == "#" else "blue"
            got = grid[(r, c)]
            if got != want:
                bad.append(((r, c), got, want))
    agree = sum(1 for r in range(len(rows)) for c in range(len(rows[0]))
                if (r, c) not in hatch and grid[(r, c)] in ("tan", "blue", "grey"))
    frac = agree / float(len(rows) * len(rows[0]) - len(hatch))
    print("%s: the committed grid reads back as a grid at %.1f per cent of its cells"
          % (name, min(100.0, 100 * frac)))
    if frac < 0.95:
        sys.exit("%s: the committed figure's cells could not be located, so nothing is claimed about "
                 "it; this is a calibration failure, not a disagreement" % name)
    print("%s against the committed transcription: %d cells, %d hatched, %s"
          % (name, len(rows) * len(rows[0]), len(hatch),
             "every direction class agrees" if not bad else "%d disagree" % len(bad)))
    if bad:
        for cell, got, want in bad[:10]:
            print("  cell (row %d, col %d): committed transcription says %s, the gate library says %s"
                  % (cell[0], cell[1], got, want))
        print("%s: %d cells disagree between the digitisation and the library. Neither side is "
              "adjusted here; the figure draws the library and the reference copy keeps the "
              "digitisation." % (name, len(bad)))
        return len(bad)
    return 0


if __name__ == "__main__":
    total = 0
    for name, png, title in GATES:
        ref = REFERENCE % png.replace(".png", ".committed.png")
        committed, geom, shape = read_committed(ref, rows_of(name), ROWS_IN_TRANSCRIPTION[name])
        hatch = hatched_cells(committed)
        print("%s: the committed transcription %dx%d px, %d cells, %d hatched"
              % (name, shape[1], shape[0], len(committed), len(hatch)))
        out, box, dims = draw(name, png, title, hatch)
        check_own(out, name, hatch)
        disagree = compare_committed(name, committed, hatch)
        total += disagree
    print()
    print("both figures are drawn from the library and check cell for cell; the disagreements above "
          "are between the digitisation and the library, and are reported rather than reconciled")
    sys.exit(1 if total else 0)
