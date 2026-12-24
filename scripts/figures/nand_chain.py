#!/usr/bin/env python3
"""Figure source: the NAND chain, drawn from the circuit that computes it.

The circuit is the one the tree's verifier builds and measures: the drawn AND at the origin, a
23-cell corridor descending from its exit at (28,5) east to the redrawn 29-column right-to-left
NOT's entry at (28,27) west, and the NOT's output read at (9,33) and (10,33). One continuous ant
from (0,5) east.

The four rows the script prints are the four the verifier measures:

    00 -> 1,1 at 553 steps
    01 -> 1,1 at 553 steps
    10 -> 1,1 at 561 steps
    11 -> 0,0 at 441 steps

That is NAND. It is not the route the paper's chapter 9 describes: that route wraps the left side
in a 48-cell 92-step corridor, and the tree never built it. The verifier carries the 92 only as a
comparison figure, `vs_left_wrap_corridor_steps`. So the numbers on this figure are the ones a run
produces, and the caption says which route they belong to.

Writes paper/figs/fig-16-nand-chain.png, the paper's Figure 10.
Run: python3 scripts/figures/nand_chain.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
OPENP = os.path.join(REPO, "tests", "langton-ant", "open-problems")
sys.path.insert(0, os.path.join(OPENP, "code"))
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor",
                                "12-e0-theorem-periods-copy-pairbank", "repro", "antmachine_pkg"))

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

import antlib

ROWS = [(0, 0), (0, 1), (1, 0), (1, 1)]
CAPTION = [((1, 1), 553), ((1, 1), 553), ((1, 1), 561), ((0, 0), 441)]
OUT = [(9, 33), (10, 33)]
IN = [(8, 0), (9, 0), (16, 0), (17, 0)]
ENTRY = (0, 5)
INK = "#1a1a1a"
CELL = "#1a1a1a"
CORRIDOR = "#b8332a"
OUTPUT = "#2d5c94"
GRID = "#e4e7ea"
EDGE = "#8d949e"


def build():
    """The circuit: AND at the origin, the redrawn right-to-left NOT under it, the corridor."""
    body = {(int(a), int(b)) for a, b in
            (l.split() for l in open(os.path.join(OPENP, "results", "r2l_not_wide29_body.txt"))
             if l.strip())}
    and_p = antlib.place("AND", 0, 0)
    and_used = set()
    for bits in ROWS:
        r = antlib.run(antlib.gate_cells(and_p, bits), ENTRY, antlib.E, stop=((27, 5), antlib.E))
        and_used |= {(x, y) for x, y, _ in r["path"]}
    not_sh = {(x, y + 21) for (x, y) in body}
    not_used = set()
    for b in (0, 1):
        c = set(body) | ({(9, 0), (10, 0)} if b else set())
        rt = antlib.run(c, (28, 6), antlib.W, stop=((6, 0), antlib.N), max_steps=600)
        not_used |= {(x, y + 21) for x, y, _ in rt["path"]}
    forb = (and_used | not_used) - {(28, 27)}
    corr = antlib.bfs_corridor((28, 5), (28, 27), forb, (-2, -2, 32, 38), retries=30,
                               target_heading=antlib.W)
    assert corr is not None, "no corridor from the AND's exit to the NOT's entry"
    corridor, path = corr
    return dict(and_p=and_p, not_body=not_sh, corridor=set(corridor),
                corridor_steps=len(path) - 1)


def measure(c):
    """Run the circuit on the four rows and read the output cells."""
    rows = []
    for b1, b2 in ROWS:
        cells = (antlib.gate_cells(c["and_p"], (b1, b2)) | c["not_body"] | c["corridor"]) - set(OUT)
        cells.discard((9, 21))
        cells.discard((10, 21))
        rc = antlib.run(cells, ENTRY, antlib.E, stop=((6, 21), antlib.N), max_steps=2000)
        assert rc["stop_step"] is not None, "the ant never reached the NOT's output on %s" % (
            (b1, b2),)
        got = tuple(int(bool(rc["cells"].get(cell, False))) for cell in OUT)
        rows.append((b1, b2, got, rc["stop_step"]))
    return rows


def draw(c, rows):
    cells = set()
    for b1, b2 in ROWS:
        cells |= antlib.gate_cells(c["and_p"], (b1, b2))
    cells |= c["not_body"] | c["corridor"]
    xs = [p[0] for p in cells]; ys = [p[1] for p in cells]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    fig = plt.figure(figsize=(8.4, 9.0), dpi=200)
    ax = fig.add_axes([0.02, 0.03, 0.60, 0.90])
    ax.set_xlim(x0 - 1.5, x1 + 1.5)
    ax.set_ylim(y1 + 1.5, y0 - 1.5)
    ax.set_aspect("equal")
    ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values():
        s.set_visible(False)
    for (x, y) in cells:
        colour = CELL
        if (x, y) in c["corridor"]:
            colour = CORRIDOR
        ax.add_patch(Rectangle((x - 0.5, y - 0.5), 1, 1, facecolor=colour, edgecolor="none",
                               zorder=2))
    for (x, y) in OUT:
        ax.add_patch(Rectangle((x - 0.5, y - 0.5), 1, 1, facecolor="none", edgecolor=OUTPUT,
                               linewidth=1.4, zorder=3))
    for (x, y) in IN:
        ax.add_patch(Rectangle((x - 0.5, y - 0.5), 1, 1, facecolor="none", edgecolor=OUTPUT,
                               linewidth=1.0, linestyle=":", zorder=3))
    ax.text(ENTRY[0] - 1.0, ENTRY[1], "in", fontsize=7, color=INK, ha="right", va="center")
    ax.text(OUT[0][0] - 0.4, OUT[0][1] + 2.4, "output (9,33) (10,33)", fontsize=6.8,
            color=OUTPUT, ha="left", va="top")
    ax.text(x1 + 1.2, 18, "corridor\n%d cells\n%d steps" % (len(c["corridor"]),
            c["corridor_steps"]), fontsize=7, color=CORRIDOR, ha="left", va="center")
    ax.text(x1 + 1.2, 30, "the redrawn\nright-to-left\nNOT", fontsize=7, color=INK, ha="left")
    ax.text(x1 + 1.2, 6, "the drawn\nAND", fontsize=7, color=INK, ha="left")
    ax.set_title("the NAND chain: one continuous ant through AND, corridor and NOT",
                 fontsize=8.5, color=INK, pad=6)
    lines = ["input    output   steps"]
    for b1, b2, got, steps in rows:
        lines.append("%d %d      %d %d      %d" % (b1, b2, got[0], got[1], steps))
    fig.text(0.65, 0.86, "\n".join(lines), fontsize=8.6, color=INK, family="monospace", va="top")
    fig.text(0.65, 0.62, "NAND: every row but 1 1 reads 1 1.\nThe corridor is 23 cells and 44 "
             "steps,\nzero columns of horizontal wrap.\nThis is the verified route; the paper's\n"
             "left-wrap route of 48 cells and 92 steps\nwas never built, so its 292, 292,\n300 and "
             "364 are not these numbers.", fontsize=7.4, color=INK, va="top")
    out = os.path.join(REPO, "paper", "figs", "fig-16-nand-chain.png")
    fig.savefig(out, facecolor="white")
    box = ax.get_window_extent().bounds
    extent = (x0, x1, y0, y1)
    plt.close(fig)
    print("wrote", os.path.relpath(out, REPO))
    return out, box, extent


def masks(im):
    r, g, b = im[:, :, 0], im[:, :, 1], im[:, :, 2]
    return dict(ink=(r < 110) & (g < 110) & (b < 110),
                red=(r - g > 60) & (r - b > 60))


def frame(box, shape, extent):
    x0, x1, y0, y1 = extent
    w = box[2] / (x1 - x0 + 3.0)
    h = box[3] / (y1 - y0 + 3.0)
    return box[0] + 1.0 * w, shape[0] - (box[1] + box[3]) + 1.0 * h, w, h


def compare(im, cells, corridor, box, extent):
    mk = masks(im)
    left, top, w, h = frame(box, im.shape, extent)
    x0, y0 = extent[0], extent[2]
    bad = []
    for (x, y) in cells:
        y0p = int(np.ceil(top + (y - y0 + 0.25) * h)); y1p = int(np.floor(top + (y - y0 + 0.75) * h))
        x0p = int(np.ceil(left + (x - x0 + 0.25) * w)); x1p = int(np.floor(left + (x - x0 + 0.75) * w))
        y1p = max(y1p, y0p + 1); x1p = max(x1p, x0p + 1)
        area = (y1p - y0p) * (x1p - x0p)
        want = "corridor" if (x, y) in corridor else "body"
        got = "corridor" if mk["red"][y0p:y1p, x0p:x1p].sum() >= 0.5 * area else (
            "body" if mk["ink"][y0p:y1p, x0p:x1p].sum() >= 0.5 * area else None)
        if got != want:
            bad.append(((x, y), got, want))
    return bad, len(cells)


def check(path, c, cells, box, extent):
    from PIL import Image
    im = np.array(Image.open(path).convert("RGB")).astype(int)
    bad, n = compare(im, cells, c["corridor"], box, extent)
    for cell, got, want in bad[:8]:
        print("  cell %s: image says %s, the circuit says %s" % (cell, got, want))
    print("checked %d drawn cells: %s" % (n, "all match" if not bad else "%d wrong" % len(bad)))
    assert not bad, "the drawn circuit does not match the machine"


def selftest(path, c, cells, box, extent):
    from PIL import Image
    im0 = np.array(Image.open(path).convert("RGB")).astype(int)
    left, top, w, h = frame(box, im0.shape, extent)
    x0, y0 = extent[0], extent[2]

    def paint(im, cell, colour):
        x, y = cell
        y0p = int(np.ceil(top + (y - y0 + 0.05) * h)); y1p = int(np.floor(top + (y - y0 + 0.95) * h))
        x0p = int(np.ceil(left + (x - x0 + 0.05) * w)); x1p = int(np.floor(left + (x - x0 + 0.95) * w))
        im[y0p:y1p, x0p:x1p] = colour

    cor = sorted(c["corridor"])[0]
    body = sorted(p for p in cells if p not in c["corridor"])[0]
    cases = [("a corridor cell erased", cor, (255, 255, 255)),
             ("a body cell drawn as corridor", body, (184, 51, 42)),
             ("a corridor cell drawn as body", sorted(c["corridor"])[-1], (26, 26, 26))]
    for name, cell, colour in cases:
        im = im0.copy()
        paint(im, cell, colour)
        bad, _ = compare(im, cells, c["corridor"], box, extent)
        assert bad, "the check did not catch %s" % name
        hit = [b for b in bad if b[0] == cell]
        assert hit, "the check caught something, but not the cell that was changed: %s" % (bad[0],)
        cell_got, got, want = hit[0]
        print("selftest, %-30s caught: cell %s, image says %s, the circuit says %s"
              % (name, cell_got, got, want))


if __name__ == "__main__":
    c = build()
    rows = measure(c)
    print("the NAND chain: the drawn AND, a %d-cell %d-step corridor, the redrawn right-to-left "
          "NOT" % (len(c["corridor"]), c["corridor_steps"]))
    for b1, b2, got, steps in rows:
        print("  input %d %d -> output %d %d in %d steps" % (b1, b2, got[0], got[1], steps))
    assert [(g, s) for _, _, g, s in rows] == CAPTION, rows
    assert c["corridor_steps"] == 44 and len(c["corridor"]) == 23, c["corridor_steps"]
    path, box, extent = draw(c, rows)
    cells = set()
    for b1, b2 in ROWS:
        cells |= antlib.gate_cells(c["and_p"], (b1, b2))
    cells |= c["not_body"] | c["corridor"]
    check(path, c, cells, box, extent)
    selftest(path, c, cells, box, extent)
