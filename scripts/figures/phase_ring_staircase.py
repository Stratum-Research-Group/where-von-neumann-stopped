#!/usr/bin/env python3
"""Figure source: the phase ring, drawn as a staircase rather than an event trace.

Operation: the eight-phase one-hot ring that clocks the controller's ROM. This is
`PHASE-RING-ROM-8` (tests/vn29-constructor/153-crossover/phase_ring_rom_test.py), chapter 37's
third part.

Why this figure is not an event trace. Every other figure in this directory carries a bit strip
on the time axis because its operation has a drive, a sequence of bits, and the figure's job is
to say which bit delivers which effect. The ring has no such drive: it is seeded once and its
claim is about the order of cells, one hot cell at every tick and the eight taps in a strict
rotation. A bit strip here would be decoration carrying nothing, so the figure is a staircase:
one row per ring cell, a marker at each tick that cell is hot.

The assembly is the 24-cell ring of the gate: r=0 (c=0..6) right, c=7 (r=0..4) down, r=5
(c=7..1) left, c=0 (r=5..1) up, seeded with one excited cell at (0,0). The eight taps are every
third cell of that ring, at ring indices 0, 3, 6, 9, 12, 15, 18 and 21.

What the run measures, over 72 ticks:
  - exactly one ring cell is hot at every tick, never zero, never two;
  - at most one tap is active at any tick;
  - the taps fire in the order 1, 2, 3, 4, 5, 6, 7, 0, three full laps over;
  - the negative control, a second excited cell injected at (5,7), is caught at t = 1, when the
    ring holds two hot cells.

Writes paper/figs/vn-phase-ring-staircase.png
Run: python3 scripts/figures/phase_ring_staircase.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
for sub in (("13-timedoubling-and-cu", "cu"), ("07-clock-sizing-and-boundary",)):
    sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", *sub))

import matplotlib
PINNED_MATPLOTLIB = "3.10.9"
if matplotlib.__version__ != PINNED_MATPLOTLIB:
    sys.exit("matplotlib %s is not the pinned %s: the committed PNG was drawn under %s, and a "
             "different renderer moves the grid, so this script will not claim to reproduce it"
             % (matplotlib.__version__, PINNED_MATPLOTLIB, PINNED_MATPLOTLIB))
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import cu4_repro_small as cu4
import pp1
import vn29

TICKS = 72
HIL = "#d9480f"
GRID = "#c9ced6"
INK = "#1b1f24"
GREY = "#8d949e"
FAINT = "#b9c0ca"
RULE = "#e9ecf0"


def build(extra=False):
    cells, ring = {}, []
    for c in range(0, 7):
        cells[(0, c)] = vn29.T(0, vn29.DIR_RIGHT, 0)
        ring.append((0, c))
    for r in range(0, 5):
        cells[(r, 7)] = vn29.T(0, vn29.DIR_DOWN, 0)
        ring.append((r, 7))
    for c in range(7, 0, -1):
        cells[(5, c)] = vn29.T(0, vn29.DIR_LEFT, 0)
        ring.append((5, c))
    for r in range(5, 0, -1):
        cells[(r, 0)] = vn29.T(0, vn29.DIR_UP, 0)
        ring.append((r, 0))
    cells[(0, 0)] = vn29.T(0, vn29.DIR_RIGHT, 1)
    if extra:
        cells[(5, 7)] = vn29.T(0, vn29.DIR_LEFT, 1)
    taps = [ring[i * 3] for i in range(8)]
    return cu4.ActiveGrid(cells), ring, taps


def run(extra=False):
    ag, ring, taps = build(extra)
    hot = []
    active = []
    for _ in range(TICKS):
        ag.step()
        hot.append([i for i, p in enumerate(ring) if pp1.excited(ag.get(*p))])
        active.append([i for i, p in enumerate(taps) if pp1.excited(ag.get(*p))])
    return hot, active, ring, taps


def check(hot, active):
    assert all(len(h) == 1 for h in hot), "not exactly one hot cell at every tick"
    assert all(len(a) <= 1 for a in active), "more than one tap active at a tick"
    order = [a[0] for a in active if a]
    assert order == [1, 2, 3, 4, 5, 6, 7, 0] * 3, "the tap order is not three laps"
    print("one hot cell at every tick: yes (%d ticks)" % len(hot))
    print("at most one tap per tick:   yes")
    print("tap order:                  %s" % order)
    print("taps are ring cells:        %s" % ", ".join(str(i) for i in range(0, 24, 3)))
    step = {(hot[t + 1][0] - hot[t][0]) % len(ring) for t in range(len(hot) - 1)}
    tap_ticks = [t for t in range(len(active)) if active[t]]
    gaps = {tap_ticks[i + 1] - tap_ticks[i] for i in range(len(tap_ticks) - 1)}
    print("hot cell advances per tick: %s ring cell" % sorted(step))
    print("a tap fires every:          %s ticks" % sorted(gaps))
    print("one lap of the eight taps:  %d ticks; %d ticks is %d laps"
          % (8 * sorted(gaps)[0], len(hot), len(tap_ticks) // 8))
    assert step == {1} and gaps == {3} and len(tap_ticks) == 8 * (len(hot) // 24), \
        "the ring does not advance one cell a tick with a tap every third cell"


def draw(hot, ring, taps):
    fig, ax = plt.subplots(figsize=(9.4, 6.8), dpi=200)
    ax.set_xlim(-6.2, 84)
    ax.set_ylim(-2.35, 25.6)
    ax.axis("off")
    tap_index = {ring.index(p): k for k, p in enumerate(taps)}

    for i in range(24):
        y = i
        ax.plot([0.5, 73.5], [y, y], color=RULE, linewidth=0.6, zorder=1)
        is_tap = i in tap_index
        ax.text(-0.6, y, str(i), ha="right", va="center", fontsize=6.6,
                color=INK if is_tap else GREY)
        if is_tap:
            ax.text(74.6, y, "tap %d" % tap_index[i], ha="left", va="center", fontsize=6.2,
                    color=GREY)
    ax.text(-0.6, 24.8, "ring cell", ha="right", va="bottom", fontsize=6.8, color=GREY)
    ax.text(74.6, 24.8, "ROM phase", ha="left", va="bottom", fontsize=6.8, color=GREY)

    for t, cells in enumerate(hot, start=1):
        for i in cells:
            ax.plot([t], [i], marker="o", markersize=3.2, color=HIL, zorder=4,
                    markeredgecolor="white", markeredgewidth=0.4)

    ax.plot([0.5, 73.5], [-0.9, -0.9], color=RULE, linewidth=0.6, zorder=1)
    ax.text(-0.6, -0.9, "two-hot control", ha="right", va="center", fontsize=6.6, color=GREY)
    ax.plot([1], [-0.9], marker="X", markersize=5.0, color=GREY, zorder=4)
    ax.text(2.2, -0.9, "two hot cells at t = 1, caught at the first tick",
            ha="left", va="center", fontsize=6.4, color=GREY)

    ax.annotate("", xy=(73.8, -1.65), xytext=(0.5, -1.65),
                arrowprops=dict(arrowstyle="-|>", color=GREY, linewidth=0.8))
    for t in range(1, TICKS + 1):
        ax.plot([t, t], [-1.65, -1.78], color=GREY, linewidth=0.45)
    for t in range(1, TICKS + 1, 6):
        ax.text(t, -1.88, str(t), ha="center", va="top", fontsize=6.0, color=GREY)
    ax.text(73.8, -1.88, "tick", ha="right", va="top", fontsize=6.6, color=GREY)

    fig.text(0.5, 0.085,
             "One hot cell at every tick, and the eight taps fire in order, three laps over.",
             ha="center", fontsize=9.6, color=INK)
    fig.text(0.5, 0.040,
             "Every third ring cell is a tap, so the tap order is the ring's order; the control is a second hot cell, caught at once.",
             ha="center", fontsize=6.4, color=GREY)
    plt.subplots_adjust(left=0.135, right=0.90, top=0.985, bottom=0.155)
    out = os.path.join(REPO, "paper", "figs", "vn-phase-ring-staircase.png")
    fig.savefig(out, facecolor="white")
    print("\nwrote", os.path.relpath(out, REPO))
    return out


if __name__ == "__main__":
    hot, active, ring, taps = run()
    check(hot, active)
    hot_bad, _, _, _ = run(extra=True)
    print("control: two hot cells at t = 1: %s" % (len(hot_bad[0]) == 2))
    draw(hot, ring, taps)
