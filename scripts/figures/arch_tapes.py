#!/usr/bin/env python3
"""Figure source: the three candidate tapes and their read paths, from a block list (chapters 17, 18, 20).

Each tape holds a value, is read, and is restored to a different degree: the register pair is
destroyed by its own read, the 2^N tree comes back only through a pass that has to be designed, and
the highway puts back what it read because its orbit rewrites the cells it passes over. The arc
between the middle and right columns carries that comparison and is labelled, because an unlabelled
connector is a claim a reader has to guess.

Writes paper/figs/fig-arch-tapes.png, the paper's Figure 11.
Run: python3 scripts/figures/arch_tapes.py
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
    dict(id="reg", x=2, y=6, w=52, h=18, kind="ours",
         text="register pair\none bit in two cells\nread by the visiting gate"),
    dict(id="reg_cost", x=2, y=36, w=52, h=18, kind="open",
         text="the visit flips the cell\nthe read destroys it"),
    dict(id="tree", x=58, y=6, w=52, h=18, kind="ours",
         text="2^N tree\nN bits in a leaf address\nread by a write-back cell"),
    dict(id="tree_cost", x=58, y=36, w=52, h=18, kind="open",
         text="restored only by a pass\nthat has to be designed"),
    dict(id="road", x=114, y=6, w=52, h=18, kind="ours",
         text="the highway\nthe road's own colouring\nread by the ant, every period"),
    dict(id="road_cost", x=114, y=36, w=52, h=18, kind="langton",
         text="restores itself\nno machinery at all"),
]


def draw():
    fig = plt.figure(figsize=(9.2, 4.0), dpi=200)
    ax = fig.add_axes([0.01, 0.13, 0.98, 0.85])
    extent = (0, 168, 0, 68)
    ax.set_xlim(extent[0], extent[1])
    ax.set_ylim(extent[3], extent[2])
    ax.set_aspect("equal")
    ax.set_xticks([]); ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_visible(False)
    B.draw_blocks(ax, SPECS)
    for x in (28, 84, 140):
        B.draw_arrow(ax, (x, 24), (x, 36))
    B.draw_arrow(ax, (102, 36), (152, 36), "no pass has to be designed here", dashed=True, rad=-0.15,
                 size=6.2, label_at=(127, 28))
    fig.text(0.30, 0.025,
             "the highway is the only one of the three that puts back what it read (chapter 20)",
             fontsize=7.2, color=B.INK, va="bottom")
    B.legend(fig, ["ours", "open", "langton"], x=0.02, y=0.10, step=0.13)
    out = os.path.join(REPO, "paper", "figs", "fig-arch-tapes.png")
    print("wrote", os.path.relpath(out, REPO))
    return out, B.save(fig, ax, out, extent)


if __name__ == "__main__":
    path, (box, extent) = draw()
    bad, _ = B.check(path, SPECS, box, extent)
    assert not bad
    B.selftest(path, SPECS, box, extent)
