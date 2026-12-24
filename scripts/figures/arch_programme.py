#!/usr/bin/env python3
"""Figure source: the programme in one page, drawn from a block list (structure of this paper).

Six blocks, each a part of the paper with its chapter range, and the dependencies the text states.
Shading says whose material each part is, under the palette the figures README fixes: blue is von
Neumann's, tan is this work's, pink is what stays open. The legend is on the figure, because a key
that lives in one figure is not a key.

Writes paper/figs/fig-arch-programme.png, the paper's Figure 1.
Run: python3 scripts/figures/arch_programme.py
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
    dict(id="tape", x=4, y=4, w=46, h=18, kind="ours",
         text="the tape\ntree, merge, mark tape, highway\nchapters 17 to 21"),
    dict(id="constructor", x=58, y=4, w=46, h=18, kind="von",
         text="the constructor\norgan inventory, arm, algorithm, CU\nchapters 22 to 26 and 37"),
    dict(id="machine", x=4, y=30, w=46, h=18, kind="ours",
         text="the machine on Langton's grid\ngate library, chain, column tape, Cross, "
              "accumulator, fold\nchapters 7 to 16"),
    dict(id="measure", x=58, y=30, w=46, h=18, kind="ours",
         text="the measurement programme\nonset, distribution, lag, certificate, active core\n"
              "chapters 27 to 33"),
    dict(id="grid", x=4, y=56, w=46, h=18, kind="von",
         text="the grid\ncells, states, quiescence, colour count, dimension\nchapters 1 to 6"),
    dict(id="open", x=58, y=56, w=46, h=18, kind="open",
         text="open problems, corrections, the record\nchapters 34 to 36 and 38"),
]


def draw():
    fig = plt.figure(figsize=(7.4, 5.4), dpi=200)
    ax = fig.add_axes([0.01, 0.09, 0.98, 0.90])
    extent = (0, 108, 0, 80)
    ax.set_xlim(extent[0], extent[1])
    ax.set_ylim(extent[3], extent[2])
    ax.set_aspect("equal")
    ax.set_xticks([]); ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_visible(False)
    B.draw_blocks(ax, SPECS)
    B.draw_arrow(ax, (50, 22), (58, 22))
    B.draw_arrow(ax, (27, 22), (27, 30))
    B.draw_arrow(ax, (27, 48), (27, 56))
    B.draw_arrow(ax, (81, 22), (81, 30), "tested by")
    B.draw_arrow(ax, (81, 48), (81, 56), "what it leaves open")
    B.legend(fig, ["von", "ours", "open"], x=0.04, y=0.02, step=0.16)
    out = os.path.join(REPO, "paper", "figs", "fig-arch-programme.png")
    print("wrote", os.path.relpath(out, REPO))
    return out, B.save(fig, ax, out, extent)


if __name__ == "__main__":
    path, (box, extent) = draw()
    bad, _ = B.check(path, SPECS, box, extent)
    assert not bad
    B.selftest(path, SPECS, box, extent)
