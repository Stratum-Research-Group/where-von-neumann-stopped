#!/usr/bin/env python3
"""Figure source: CU as the book gives it, from a block list (chapters 25 and 26; Burks pp.281-285).

A block diagram and not a cell drawing: the book prints the controller as blocks, four PP(1) stores
and delay paths, with no cell layout, and this figure shows no count. Two things the earlier drawing
got wrong are fixed here rather than redrawn by hand. Every arrow now leaves a block, where two of
the four into the stores used to start in blank space. And the colours carry one meaning, whose work
a block is, under the palette the figures README fixes: the stores and the delays are both the
book's, so both are blue, and what differs between them is said in the label and not in a second
meaning for the same colour.

Writes paper/figs/fig-17-cu-blocks.png, the paper's Figure 22.
Run: python3 scripts/figures/cu_blocks.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)

import matplotlib
PINNED_MATPLOTLIB = "3.10.9"
if matplotlib.__version__ != PINNED_MATPLOTLIB:
    sys.exit("matplotlib %s is not the pinned %s: the committed PNG was drawn under %s"
             % (matplotlib.__version__, PINNED_MATPLOTLIB, PINNED_MATPLOTLIB))
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import blockfig as B

STORES = 4
SPECS = [
    dict(id="cu", x=50, y=4, w=60, h=14, kind="von", text="CU: control, decoder, PP stores"),
] + [
    dict(id="store%d" % k, x=2 + 40 * k, y=28, w=36, h=14, kind="von",
         text="PP(1) store %d" % k) for k in range(STORES)
] + [
    dict(id="delay", x=2, y=54, w=44, h=14, kind="von",
         text="delay blocks\n(book's, pp.281-285)"),
    dict(id="head", x=84, y=54, w=62, h=14, kind="ours",
         text="the arm head, transcribed; the five operations,\none transcribed, four reconstructed "
              "(chapter 24)"),
]


def draw():
    fig = plt.figure(figsize=(8.4, 4.0), dpi=200)
    ax = fig.add_axes([0.01, 0.13, 0.98, 0.85])
    extent = (0, 164, 0, 72)
    ax.set_xlim(extent[0], extent[1])
    ax.set_ylim(extent[3], extent[2])
    ax.set_aspect("equal")
    ax.set_xticks([]); ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_visible(False)
    B.draw_blocks(ax, SPECS)
    starts = (52, 62, 98, 108)
    for k in range(STORES):
        cx = 2 + 40 * k + 18
        B.draw_arrow(ax, (starts[k], 18), (cx, 28))
    B.draw_arrow(ax, (20, 42), (20, 54))
    B.draw_arrow(ax, (140, 42), (140, 54))
    fig.text(0.02, 0.03,
             "Schematic. Blue: what the book prints, as blocks. Tan: what this paper reconstructs. "
             "It is a block diagram and not a cell drawing, and it shows no count.",
             fontsize=7.0, color=B.INK, va="bottom")
    B.legend(fig, ["von", "ours"], x=0.02, y=0.10, step=0.12)
    out = os.path.join(REPO, "paper", "figs", "fig-17-cu-blocks.png")
    print("wrote", os.path.relpath(out, REPO))
    return out, B.save(fig, ax, out, extent)


if __name__ == "__main__":
    path, (box, extent) = draw()
    bad, _ = B.check(path, SPECS, box, extent)
    assert not bad
    B.selftest(path, SPECS, box, extent)
