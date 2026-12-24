#!/usr/bin/env python3
"""Figure source: the machine of Part II, drawn from a block list (chapters 8 to 14).

Every block carries the chapter that establishes it and, where there is one, the count that matters.
Two of them are corrections to what an earlier drawing said: fan-out is chapter 14's result and not
chapter 11's, and the Cross is chapter 11's gate, which is why the library block cites 8 and 11 and
the Cross block carries its own chapter. The chain line names its route, because the paper has two
chains and they do not compute in the same number of steps.

Writes paper/figs/fig-arch-machine.png, the paper's Figure 7.
Run: python3 scripts/figures/arch_machine.py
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
    dict(id="gates", x=2, y=4, w=38, h=20, kind="ours",
         text="the drawn gate library\nAND, NOT, Copy, Cross, Duplicate\nchapters 8 and 11"),
    dict(id="chain", x=44, y=4, w=34, h=20, kind="ours",
         text="the chain\nAND/NAND composition\nchapter 9"),
    dict(id="column", x=82, y=4, w=34, h=20, kind="ours",
         text="the column tape\none cell per column\nchapter 10"),
    dict(id="cross", x=120, y=4, w=38, h=20, kind="ours",
         text="the Cross gate\nroutes value across the tape column\nchapter 11"),
    dict(id="closures", x=2, y=32, w=38, h=20, kind="open",
         text="the closures of a direct read\n4 closures: 3 measured, 1 bound\nchapter 14"),
    dict(id="fanout", x=44, y=32, w=34, h=20, kind="open",
         text="fan-out\nimpossible in this geometry\nchapter 14, open in 34"),
    dict(id="accumulator", x=82, y=32, w=34, h=20, kind="ours",
         text="the accumulator\nfixed arity fold\nchapter 12"),
    dict(id="fold", x=120, y=32, w=38, h=20, kind="ours",
         text="the programmable fold\nsix programs\nchapter 13"),
]


def draw():
    fig = plt.figure(figsize=(8.2, 4.2), dpi=200)
    ax = fig.add_axes([0.01, 0.15, 0.98, 0.83])
    extent = (0, 160, 0, 64)
    ax.set_xlim(extent[0], extent[1])
    ax.set_ylim(extent[3], extent[2])
    ax.set_aspect("equal")
    ax.set_xticks([]); ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_visible(False)
    B.draw_blocks(ax, SPECS)
    B.draw_arrow(ax, (40, 14), (44, 14))
    B.draw_arrow(ax, (78, 14), (82, 14))
    B.draw_arrow(ax, (116, 14), (120, 14))
    B.draw_arrow(ax, (99, 24), (99, 32), "reads")
    B.draw_arrow(ax, (61, 24), (61, 32), "no second read", dashed=True)
    B.draw_arrow(ax, (40, 42), (44, 42), dashed=True)
    B.draw_arrow(ax, (116, 42), (120, 42))
    fig.text(0.02, 0.055,
             "counts: AND 124/124/132/224 steps, NOT 76/48, Copy 108/144, chain 292/292/300/364 on "
             "chapter 9's left-wrap route\n(a second route, 23-cell descent at zero horizontal wrap, "
             "computes at 553/553/561/441)", fontsize=7.0, color=B.INK, va="bottom")
    B.legend(fig, ["ours", "open"], x=0.62, y=0.02, step=0.16)
    out = os.path.join(REPO, "paper", "figs", "fig-arch-machine.png")
    print("wrote", os.path.relpath(out, REPO))
    return out, B.save(fig, ax, out, extent)


if __name__ == "__main__":
    path, (box, extent) = draw()
    bad, _ = B.check(path, SPECS, box, extent)
    assert not bad
    B.selftest(path, SPECS, box, extent)
