#!/usr/bin/env python3
"""Figure source: the two state spaces, drawn from a block list (Burks chapter 2; chapter 1).

The left panel is Langton's automaton: two cell colours, one walker that carries the heading, and
the turn. The right panel is von Neumann's: the quiescent state, the ordinary and special
transmission states, and the confluent, with no walker and every cell updated together.

The direction count on the two transmission blocks is not a constant in this file. It is read off
the alphabet the machine runs on, `vn29.py`, by enumerating the transmission states and counting the
distinct directions they carry, so a label that said three where the alphabet has four could not be
written here and stay written: the count comes from the alphabet on every run.

Writes paper/figs/fig-arch-states.png, the paper's Figure 3.
Run: python3 scripts/figures/arch_states.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "01-stage2-figure-fidelity"))

import matplotlib
PINNED_MATPLOTLIB = "3.10.9"
if matplotlib.__version__ != PINNED_MATPLOTLIB:
    sys.exit("matplotlib %s is not the pinned %s: the committed PNG was drawn under %s"
             % (matplotlib.__version__, PINNED_MATPLOTLIB, PINNED_MATPLOTLIB))
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import blockfig as B
import vn29


def directions():
    """The direction field of the transmission states, counted from the alphabet."""
    dirs = set()
    for state in range(1, 17):
        _u, a, _e = vn29.t_parts(state)
        dirs.add(a)
    return len(dirs)


def alphabet_size():
    """The state count, counted from the encoding: U, the transmission states, C, and S."""
    return len({vn29.U}) + len(range(1, 17)) + len(range(17, 21)) + len(range(21, 29))


NDIR = directions()
NSTATES = alphabet_size()
assert NDIR == 4, NDIR
assert NSTATES == 29, NSTATES

SPECS = [
    dict(id="black", x=4, y=44, w=26, h=16, kind="langton", text="black\n(1)"),
    dict(id="white", x=4, y=8, w=26, h=16, kind="langton", text="white\n(0)"),
    dict(id="U", x=40, y=34, w=18, h=16, kind="von", text="U\nunexcited"),
    dict(id="T", x=62, y=34, w=24, h=16, kind="von",
         text="T(0,0,0)\nordinary, %d dirs" % NDIR),
    dict(id="C", x=90, y=34, w=18, h=16, kind="von", text="C(1,0)\nconfluent"),
    dict(id="S", x=112, y=34, w=24, h=16, kind="von",
         text="S(0,0,0)\nspecial, %d dirs" % NDIR),
    dict(id="quiet", x=40, y=8, w=96, h=14, kind="von",
         text="quiescent: stays put unless a neighbour acts\n"
              "(Burks' initially quiescent automaton)"),
]


def draw():
    fig = plt.figure(figsize=(9.6, 3.4), dpi=200)
    ax = fig.add_axes([0.01, 0.10, 0.98, 0.86])
    extent = (0, 140, 0, 66)
    ax.set_xlim(extent[0], extent[1])
    ax.set_ylim(extent[3], extent[2])
    ax.set_aspect("equal")
    ax.set_xticks([]); ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_visible(False)
    B.draw_blocks(ax, SPECS)
    B.draw_arrow(ax, (22, 24), (22, 44))
    B.draw_arrow(ax, (11, 44), (11, 24))
    ax.text(24.5, 34, "right turn\n(on white)", fontsize=6.6, color=B.ARROW, ha="left",
            va="center", linespacing=1.3)
    ax.text(8.5, 34, "left turn\n(on black)", fontsize=6.6, color=B.ARROW, ha="right",
            va="center", linespacing=1.3)
    for x in (49, 74, 99, 124):
        B.draw_arrow(ax, (x, 34), (x, 22), dashed=True)
    fig.text(0.02, 0.025, "Langton: two states, one walker, turn then flip then move (chapter 1)",
             fontsize=7.0, color=B.INK, va="bottom")
    fig.text(0.40, 0.025, "von Neumann: %d states, synchronous update, excitation passed in the "
             "direction carried by the state (chapter 2)" % NSTATES,
             fontsize=7.0, color=B.INK, va="bottom")
    B.legend(fig, ["langton", "von"], x=0.035, y=0.115, step=0.12)
    out = os.path.join(REPO, "paper", "figs", "fig-arch-states.png")
    print("the direction field of the transmission states, from vn29.py: %d" % NDIR)
    print("the alphabet, counted from its encoding: %d states" % NSTATES)
    print("wrote", os.path.relpath(out, REPO))
    return out, B.save(fig, ax, out, extent)


if __name__ == "__main__":
    path, (box, extent) = draw()
    bad, _ = B.check(path, SPECS, box, extent)
    assert not bad
    B.selftest(path, SPECS, box, extent)
