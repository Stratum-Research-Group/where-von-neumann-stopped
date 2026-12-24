#!/usr/bin/env python3
"""Figure source: the NAND chain, drawn from the circuit chapter 9 describes and the tree runs.

The circuit is the one `chain_verify.py` in the tree's `antmachine.zip` builds and measures, and this
script calls that package's own code rather than restating it: the drawn AND at (0,0), the drawn NOT
at (0,21) so its input pair sits below the AND's output pair, a corridor routed by breadth-first
search over ant-legal turn-only paths, and one continuous ant from (0,5) east. The route is 48
to-right cells and 92 steps, wrapping the left side and threading the empty cells around the second
gate, which is chapter 9's own count.

The four rows are chapter 9's table, and the run is what prints them:

    00 -> 1,1 at 292 steps
    01 -> 1,1 at 292 steps
    10 -> 1,1 at 300 steps
    11 -> 0,0 at 364 steps

That is NAND. A second circuit exists and is cheaper in the corridor and dearer overall: the drawn
AND, a 23-cell 44-step vertical descent at zero columns of horizontal wrap, and the redrawn
29-column right-to-left NOT, which computes at 553, 553, 561 and 441. It is measured in
`tests/langton-ant/open-problems/results/verified_open_items_2_to_7.json` item 3, and this script
prints its four rows beside the drawn route's so the comparison cannot drift. The figure draws the
paper's route; the second is text.

Writes paper/figs/fig-16-nand-chain.png, the paper's Figure 10.
Run: python3 scripts/figures/nand_chain.py
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
OPENP = os.path.join(REPO, "tests", "langton-ant", "open-problems")
PKG = os.path.join(REPO, "tests", "vn29-constructor", "12-e0-theorem-periods-copy-pairbank",
                   "repro", "antmachine_pkg")
sys.path.insert(0, PKG)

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
import machine

ROWS = [(0, 0), (0, 1), (1, 0), (1, 1)]
# chapter 9's table: output pair and steps to exit, in row order
PAPER = [((1, 1), 292), ((1, 1), 292), ((1, 1), 300), ((0, 0), 364)]
ENTRY = (0, 5)
INK = "#1a1a1a"
CELL = "#1a1a1a"
CORRIDOR = "#b8332a"
MARK = "#2d5c94"
EDGE = "#8d949e"


def build():
    """The paper's circuit, assembled exactly as chain_verify.py assembles it."""
    A = antlib.place("AND", 0, 0, "AND")
    T = antlib.place("NOT", 0, 21, "NOT")
    forb = set()
    for P in (A, T):
        forb |= P["body"] | set(P["in1"]) | set(P["out"])
        if P["in2"]:
            forb |= set(P["in2"])
        forb |= antlib.gate_free(P, (1, 1) if P["in2"] else (1,))
        forb |= antlib.gate_free(P, (0, 0) if P["in2"] else (0,))
    corr, path = antlib.bfs_corridor((A["exit"][0] + 1, A["exit"][1]), T["entry"], forb,
                                     (-40, -8, 60, 120))
    return dict(and_p=A, not_p=T, corridor=set(corr), corridor_steps=len(path) - 1)


def measure(c):
    """One continuous ant per row, through the assembled circuit, as chain_verify runs it."""
    rows = []
    for b1, b2 in ROWS:
        out = machine.run_circuit([c["and_p"], c["not_p"]], [sorted(c["corridor"])],
                                  {(0, "in1"): b1, (0, "in2"): b2})
        rows.append((b1, b2, out["reads"][1], out["run"]["steps"]))
    return rows


SECOND = [((1, 1), 553), ((1, 1), 553), ((1, 1), 561), ((0, 0), 441)]


def second_route():
    """The open-problems circuit's four rows, read from the file that records them."""
    path = os.path.join(OPENP, "results", "verified_open_items_2_to_7.json")
    d = json.load(open(path))["item3_right_to_left_not"]["redrawn_wide29_r2l_not"]
    chain = d["connected_two_row_nand"]
    rows = [(tuple(r["out"]), r["total_steps"]) for r in chain["rows"]]
    assert rows == SECOND, rows
    assert chain["corridor_to_right_cells"] == 23 and chain["corridor_steps"] == 44, chain
    assert chain["horizontal_wrap_columns"] == 0 and chain["vs_left_wrap_corridor_steps"] == 92, chain
    return rows, path, chain


def draw(c, rows):
    cells = set(c["and_p"]["body"]) | set(c["not_p"]["body"]) | c["corridor"]
    xs = [p[0] for p in cells]; ys = [p[1] for p in cells]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    fig = plt.figure(figsize=(9.6, 9.0), dpi=200)
    ax = fig.add_axes([0.02, 0.03, 0.62, 0.87])
    ax.set_xlim(x0 - 1.5, x1 + 1.5)
    ax.set_ylim(y1 + 1.5, y0 - 1.5)
    ax.set_aspect("equal")
    ax.set_xticks([]); ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_visible(False)
    for (x, y) in cells:
        colour = CORRIDOR if (x, y) in c["corridor"] else CELL
        ax.add_patch(Rectangle((x - 0.5, y - 0.5), 1, 1, facecolor=colour, edgecolor="none",
                               zorder=2))
    for (x, y) in c["not_p"]["out"]:
        ax.add_patch(Rectangle((x - 0.5, y - 0.5), 1, 1, facecolor="none", edgecolor=MARK,
                               linewidth=1.5, zorder=3))
    for (x, y) in list(c["and_p"]["in1"]) + list(c["and_p"]["in2"] or []):
        ax.add_patch(Rectangle((x - 0.5, y - 0.5), 1, 1, facecolor="none", edgecolor=MARK,
                               linewidth=0.9, linestyle=":", zorder=3))
    ax.text(ENTRY[0] - 1.0, ENTRY[1], "in", fontsize=7.5, color=INK, ha="right", va="center")
    fig.text(0.04, 0.955, "the NAND chain: one continuous ant through AND, corridor and NOT",
             fontsize=9, color=INK, va="top")
    lines = ["input    output   steps"]
    for b1, b2, got, steps in rows:
        lines.append("%d %d      %d %d      %d" % (b1, b2, got[0], got[1], steps))
    fig.text(0.68, 0.905, "\n".join(lines), fontsize=8.6, color=INK, family="monospace", va="top")
    fig.text(0.68, 0.755,
             "NAND: every row but 1 1 reads 1 1.\n"
             "Chapter 9's route: the corridor wraps the\n"
             "left side, 48 cells and 92 steps, and the\n"
             "ant enters the drawn NOT from the west.\n"
             "One continuous ant, one pass.",
             fontsize=7.6, color=INK, va="top")
    fig.text(0.68, 0.585,
             "Black: gate body. Red: the corridor.\n"
             "Blue ring: the output pair, read at\n"
             "(%d,%d) and (%d,%d). Dotted: the input pairs.\n"
             "The ant enters at (%d,%d) heading east."
             % (c["not_p"]["out"][0][0], c["not_p"]["out"][0][1],
                c["not_p"]["out"][1][0], c["not_p"]["out"][1][1], ENTRY[0], ENTRY[1]),
             fontsize=7.6, color=INK, va="top")
    fig.text(0.68, 0.435,
             "A second circuit, not drawn here, is cheaper\n"
             "in the corridor and dearer overall: a 23-cell\n"
             "44-step descent at zero columns of horizontal\n"
             "wrap, feeding the redrawn 29-column\n"
             "right-to-left NOT, computes at 553, 553,\n"
             "561 and 441. The drawn route is the paper's\n"
             "and it is the one this figure measures.",
             fontsize=7.6, color=INK, va="top")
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
                red=(r - g > 60) & (r - b > 60),
                mark=(b - r > 60) & (b - g > 30))


def frame(box, shape, extent):
    x0, x1, y0, y1 = extent
    w = box[2] / (x1 - x0 + 3.0)
    h = box[3] / (y1 - y0 + 3.0)
    return box[0] + 1.0 * w, shape[0] - (box[1] + box[3]) + 1.0 * h, w, h


def windows(left, top, w, h, cell, extent, pad=0.25):
    x, y = cell
    x0, y0 = extent[0], extent[2]
    y0p = int(np.ceil(top + (y - y0 + pad) * h)); y1p = int(np.floor(top + (y - y0 + 1 - pad) * h))
    x0p = int(np.ceil(left + (x - x0 + pad) * w)); x1p = int(np.floor(left + (x - x0 + 1 - pad) * w))
    return max(y0p, 0), max(y1p, y0p + 1), max(x0p, 0), max(x1p, x0p + 1)


def compare(im, c, cells, box, extent, ring=None):
    mk = masks(im)
    left, top, w, h = frame(box, im.shape, extent)
    bad = []
    for (x, y) in sorted(cells):
        y0p, y1p, x0p, x1p = windows(left, top, w, h, (x, y), extent)
        area = (y1p - y0p) * (x1p - x0p)
        want = "corridor" if (x, y) in c["corridor"] else "body"
        got = "corridor" if mk["red"][y0p:y1p, x0p:x1p].sum() >= 0.5 * area else (
            "body" if mk["ink"][y0p:y1p, x0p:x1p].sum() >= 0.5 * area else None)
        if got != want:
            bad.append(((x, y), got, want))
    if ring is not None:
        for (x, y) in sorted(ring):
            y0p, y1p, x0p, x1p = windows(left, top, w, h, (x, y), extent, pad=0.0)
            if mk["mark"][y0p:y1p, x0p:x1p].sum() < 6:
                bad.append(((x, y), "no output ring", "ringed"))
        for (x, y) in sorted(ring, reverse=True)[:1]:
            pass
        # a body cell away from the ring must carry none of it
        far = sorted(p for p in cells if p not in set(ring) and p[1] > extent[2] + 8)
        if far:
            y0p, y1p, x0p, x1p = windows(left, top, w, h, far[0], extent, pad=0.0)
            if mk["mark"][y0p:y1p, x0p:x1p].sum() > 0:
                bad.append((far[0], "ring colour where there is no ring", "body"))
    return bad, len(cells)


def check(path, c, cells, box, extent):
    from PIL import Image
    im = np.array(Image.open(path).convert("RGB")).astype(int)
    bad, n = compare(im, c, cells, box, extent, ring=c["not_p"]["out"])
    for cell, got, want in bad[:8]:
        print("  cell %s: image says %s, the circuit says %s" % (cell, got, want))
    print("checked %d drawn cells and %d output rings: %s"
          % (n, len(c["not_p"]["out"]), "all match" if not bad else "%d wrong" % len(bad)))
    assert not bad, "the drawn circuit does not match the machine"


def selftest(path, c, cells, box, extent):
    from PIL import Image
    im0 = np.array(Image.open(path).convert("RGB")).astype(int)
    left, top, w, h = frame(box, im0.shape, extent)

    def paint(im, cell, colour, pad=0.05):
        y0p, y1p, x0p, x1p = windows(left, top, w, h, cell, extent, pad=pad)
        im[y0p:y1p, x0p:x1p] = colour

    cor = sorted(c["corridor"])
    body = sorted(p for p in cells if p not in c["corridor"])
    ring = sorted(c["not_p"]["out"])[0]
    cases = [("a corridor cell erased", cor[0], (255, 255, 255), 0.05),
             ("a body cell drawn as corridor", body[0], (184, 51, 42), 0.05),
             ("a corridor cell drawn as body", cor[-1], (26, 26, 26), 0.05),
             ("the output ring moved off its cell", ring, (255, 255, 255), 0.0)]
    for name, cell, colour, pad in cases:
        im = im0.copy()
        paint(im, cell, colour, pad)
        bad, _ = compare(im, c, cells, box, extent, ring=c["not_p"]["out"])
        assert bad, "the check did not catch %s" % name
        hit = [b for b in bad if b[0] == cell]
        assert hit, "the check caught something, but not the cell that was changed: %s" % (bad[0],)
        cell_got, got, want = hit[0]
        print("selftest, %-34s caught: cell %s, image says %s, the circuit says %s"
              % (name, cell_got, got, want))


if __name__ == "__main__":
    c = build()
    rows = measure(c)
    print("the NAND chain as chapter 9 describes it: the drawn AND, a %d-cell %d-step corridor, "
          "the drawn NOT" % (len(c["corridor"]), c["corridor_steps"]))
    for b1, b2, got, steps in rows:
        print("  input %d %d -> output %d %d in %d steps" % (b1, b2, got[0], got[1], steps))
    assert [(tuple(g), s) for _, _, g, s in rows] == PAPER, rows
    assert len(c["corridor"]) == 48 and c["corridor_steps"] == 92, (len(c["corridor"]),
                                                                   c["corridor_steps"])
    assert c["and_p"]["entry"] == (0, 5), c["and_p"]["entry"]
    assert (28, 5) in c["corridor"], "the corridor does not start at the AND's exit at (28,5)"
    assert c["not_p"]["entry"] == (0, 27), c["not_p"]["entry"]
    assert c["not_p"]["out"] == [(9, 33), (10, 33)], c["not_p"]["out"]
    print("the caption's coordinates, read off the machine: entry %s, corridor from (28,5), NOT "
          "entry %s, output %s" % (c["and_p"]["entry"], c["not_p"]["entry"], c["not_p"]["out"]))
    sec, sec_path, chain = second_route()
    print()
    print("the second route, read from %s:" % os.path.relpath(sec_path, REPO))
    print("  a %d-cell %d-step descent, %d columns of horizontal wrap, against this route's %d"
          % (chain["corridor_to_right_cells"], chain["corridor_steps"],
             chain["horizontal_wrap_columns"], chain["vs_left_wrap_corridor_steps"]))
    for out, steps in sec:
        print("  output %d %d in %d steps" % (out[0], out[1], steps))
    path, box, extent = draw(c, rows)
    cells = set(c["and_p"]["body"]) | set(c["not_p"]["body"]) | c["corridor"]
    check(path, c, cells, box, extent)
    selftest(path, c, cells, box, extent)
