#!/usr/bin/env python3
"""Figure source: the constructor of Part IV, from a block list (chapters 22 to 26).

CU sits at the top and is the block the book does not print at cell level. The tape it reads is
chapter 18's format, five cells per character with the numbers in unary, which the earlier drawing
carried only as a page number; the five arm operations and the arm head are chapter 24's; the
secondary is chapters 22 and 26. Every block carries its chapter, and the shading is the palette the
figures README fixes, with its legend on the figure.

Writes paper/figs/fig-arch-constructor.png, the paper's Figure 14.
Run: python3 scripts/figures/arch_constructor.py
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

SPECS = [
    dict(id="cu", x=34, y=6, w=60, h=16, kind="ours",
         text="CU, the constructing unit\nnot printed at cell level: a design of ours\n"
              "chapters 25 and 26"),
    dict(id="tape", x=2, y=32, w=34, h=16, kind="von",
         text="the tape it reads\nfive cells per character, numbers in unary\nchapter 18"),
    dict(id="ops", x=48, y=32, w=44, h=16, kind="ours",
         text="the five arm operations\n1 transcribed, 4 reconstructed\nchapter 24"),
    dict(id="secondary", x=104, y=32, w=34, h=16, kind="von",
         text="the secondary\nbeing constructed\nchapters 22 and 26"),
    dict(id="head", x=48, y=56, w=44, h=16, kind="von",
         text="the arm head, typed in\n44(b) and 44(c) at 600 dpi; 44(a) unread\nchapter 24"),
]


def draw():
    fig = plt.figure(figsize=(7.6, 5.0), dpi=200)
    ax = fig.add_axes([0.01, 0.11, 0.98, 0.88])
    extent = (0, 140, 0, 74)
    ax.set_xlim(extent[0], extent[1])
    ax.set_ylim(extent[3], extent[2])
    ax.set_aspect("equal")
    ax.set_xticks([]); ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_visible(False)
    B.draw_blocks(ax, SPECS)
    B.draw_arrow(ax, (64, 22), (64, 32), "emits")
    B.draw_arrow(ax, (36, 42), (48, 42), "read once", size=6.2)
    B.draw_arrow(ax, (92, 42), (104, 42), "builds", size=6.2)
    B.draw_arrow(ax, (70, 48), (70, 56), "drives")
    fig.text(0.02, 0.03,
             "what is printed in the book and what is ours is marked on every block, not only in the "
             "caption", fontsize=7.0, color=B.INK, va="bottom")
    B.legend(fig, ["von", "ours"], x=0.68, y=0.02, step=0.16)
    out = os.path.join(REPO, "paper", "figs", "fig-arch-constructor.png")
    print("wrote", os.path.relpath(out, REPO))
    return out, B.save(fig, ax, out, extent)


if __name__ == "__main__":
    path, (box, extent) = draw()
    bad, _ = B.check(path, SPECS, box, extent)
    assert not bad
    B.selftest(path, SPECS, box, extent)
