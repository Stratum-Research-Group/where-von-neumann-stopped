#!/usr/bin/env python3
"""Figure source: the halt, as an event trace.

Operation: PP(1) is stopped and the machine is watched until it is quiet. This is `HALT`
(tests/vn29-constructor/153-crossover/halt_gate_test.py), chapter 37's fifth part: a machine
that stops issuing pulses is not a machine that has stopped.

The assembly is `pp1.build(0)`, the periodic pulser of Figs. 15-16, with a seed pulse at
(2,-1) and a stop port at (0,-1). The output cell is (2,13).

Two runs share the axis:

    halt    the stop is issued at t = 60. Nineteen more pulses leave (2,13), the last at
            t = 78, and the whole grid is quiescent at t = 82.
    stall   no stop is issued. The train runs on past the end of the axis, and six cells are
            still excited at t = 140.

The six are the ones the stall leaves excited: (2,11), (2,12), (2,13), (2,14), (3,11) and
(3,12). Each row marks the step it is last excited in the halt run, and, in grey, the last
step it is excited in the stall run.

The script also sweeps the stop time from t = 20 to t = 100, because the interesting claim is
not that the stop works but that the tail is a property of the machine: it is nineteen pulses
and twenty-two steps to quiescence wherever the stop lands.

Writes paper/figs/vn-halt-event-trace.png
Run: python3 scripts/figures/halt_trace.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
for sub in (("13-timedoubling-and-cu", "cu"), ("07-clock-sizing-and-boundary",)):
    sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", *sub))

FIG_PX, DPI = (2040, 980), 200   # the canvas is fixed, in pixels, so its size is a check
# matplotlib truncates inches times dpi, so half a pixel of slack makes the canvas exact
FIG_W, FIG_H = (FIG_PX[0] + 0.5) / DPI, (FIG_PX[1] + 0.5) / DPI

import matplotlib
PINNED_MATPLOTLIB = "3.10.9"
if matplotlib.__version__ != PINNED_MATPLOTLIB:
    sys.exit("matplotlib %s is not the pinned %s: the committed PNG was drawn under %s, and a "
             "different renderer moves the grid, so this script will not claim to reproduce it"
             % (matplotlib.__version__, PINNED_MATPLOTLIB, PINNED_MATPLOTLIB))
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image
from matplotlib.patches import Rectangle
import cu4_repro_small as cu4
import pp1
import vn29

OUT = (2, 13)
RESIDUE = [(2, 11), (2, 12), (2, 13), (2, 14), (3, 11), (3, 12)]
STOP_T = 60
T = 140

HIL = "#d9480f"
GRID = "#c9ced6"
INK = "#1b1f24"
GREY = "#8d949e"
FAINT = "#b9c0ca"
RULE = "#e9ecf0"


def build():
    cells = pp1.build(0)
    cells[(2, -1)] = vn29.T(0, vn29.DIR_RIGHT, 1)
    cells[(0, -1)] = vn29.T(0, vn29.DIR_RIGHT, 0)
    return cu4.ActiveGrid(cells)


def run(stop_t=STOP_T, steps=T):
    ag = build()
    pulses, last = [], {}
    quiet = None
    for t in range(1, steps + 1):
        if stop_t is not None and t == stop_t:
            ag.set(0, -1, vn29.T(0, vn29.DIR_RIGHT, 1))
        ag.step()
        if pp1.excited(ag.get(*OUT)):
            pulses.append(t)
        for p in RESIDUE:
            if pp1.excited(ag.get(*p)):
                last[p] = t
        if stop_t is not None and t > stop_t + 5 and quiet is None \
                and sum(1 for q in ag.cells if pp1.excited(ag.get(*q))) == 0:
            quiet = t
    excited = sum(1 for q in ag.cells if pp1.excited(ag.get(*q)))
    return {"pulses": pulses, "last": last, "quiet": quiet, "excited": excited}


def sweep():
    print("the tail against the stop time:")
    for st in (20, 30, 40, 50, 60, 70, 80, 90, 100):
        r = run(st)
        after = [t for t in r["pulses"] if t >= st]
        print("  stop at %3d  tail %2d pulses  quiet at %s  (%s steps after the stop)"
              % (st, len(after), r["quiet"], r["quiet"] - st if r["quiet"] else "-"))
    r = run(None)
    print("  no stop     %d pulses by t = %d, quiet %s, %d cells still excited"
          % (len(r["pulses"]), T, r["quiet"], r["excited"]))


def draw(halt, stall):
    fig, ax = plt.subplots(figsize=(FIG_W, FIG_H), dpi=DPI)
    ax.set_xlim(-13.0, 148)
    ax.set_ylim(3.15, 10.35)
    ax.axis("off")
    Y_H, Y_S, H = 9.55, 8.90, 0.42
    AX_Y = 3.45
    ROW_Y = {p: 7.45 - i * 0.66 for i, p in enumerate(RESIDUE)}

    for y, pulses, label, grey in ((Y_H, halt["pulses"], "halt", False),
                                   (Y_S, stall["pulses"], "stall", True)):
        for t in pulses:
            ax.add_patch(Rectangle((t - 0.5, y), 1.0, H,
                                   facecolor=FAINT if grey else INK,
                                   edgecolor="none", zorder=2))
        for t in pulses:
            ax.add_patch(Rectangle((t - 0.5, y), 1.0, H, facecolor="none",
                                   edgecolor="white", linewidth=0.45, zorder=3))
        ax.text(-1.0, y + H / 2, label, ha="right", va="center", fontsize=8,
                color=GREY if grey else INK)
    ax.text(-1.0, Y_H + H + 0.12, "pulses at (2,13)", ha="right", va="bottom",
            fontsize=6.4, color=GREY)

    ax.plot([STOP_T, STOP_T], [AX_Y, Y_H + H + 0.05], color=HIL, linewidth=0.9,
            linestyle=(0, (3, 2)), zorder=1)
    ax.text(STOP_T + 1.2, Y_H + H + 0.12, "stop issued at t = 60", ha="left", va="bottom",
            fontsize=7, color=HIL)
    quiet = halt["quiet"]
    ax.plot([quiet, quiet], [AX_Y, Y_H + H + 0.05], color=GREY, linewidth=0.7,
            linestyle=(0, (1, 2)), zorder=1)
    ax.text(quiet + 1.2, Y_H + H + 0.12, "quiet at t = 82", ha="left", va="bottom",
            fontsize=7, color=GREY)

    for p in RESIDUE:
        y = ROW_Y[p]
        ax.plot([-0.6, 147], [y, y], color=RULE, linewidth=0.7, zorder=1)
        ax.text(-1.0, y, "%d,%d" % p, ha="right", va="center", fontsize=8, color=INK)
        ax.text(0.9, y, "quiescent", ha="left", va="center", fontsize=6.2, color=GREY,
                style="italic")
        step = halt["last"].get(p)
        if step:
            ax.plot([step], [y], marker="o", markersize=5.0, color=HIL, zorder=4,
                    markeredgecolor="white", markeredgewidth=0.8)
            ax.text(step + 1.2, y, "last fired t = %d" % step, ha="left", va="center",
                    fontsize=6.4, color=INK,
                    bbox=dict(facecolor="white", edgecolor="none", pad=0.5))
        step_s = stall["last"].get(p)
        if step_s:
            ax.plot([step_s], [y], marker="o", markersize=4.2, color=FAINT, zorder=3,
                    markeredgecolor="white", markeredgewidth=0.6)

    ax.annotate("", xy=(147.5, AX_Y), xytext=(-0.6, AX_Y),
                arrowprops=dict(arrowstyle="-|>", color=GREY, linewidth=0.9))
    for s in range(0, T + 1):
        ax.plot([s, s], [AX_Y, AX_Y - 0.13], color=GREY, linewidth=0.5)
    for s in range(0, T + 1, 10):
        ax.text(s, AX_Y - 0.24, str(s), ha="center", va="top", fontsize=6.5, color=GREY)
    ax.text(147.5, AX_Y - 0.28, "step", ha="right", va="top", fontsize=7, color=GREY)

    fig.text(0.5, 0.105,
             "The stop ends the machine nineteen pulses later, wherever it arrives.",
             ha="center", fontsize=10, color=INK)
    fig.text(0.5, 0.055,
             "Without the stop the train runs on and the same six cells are still excited at t = 140.",
             ha="center", fontsize=6.8, color=GREY)
    fig.text(0.5, 0.018,
             "Filled bars are pulses at the output cell; orange is the halt run, grey the run with no stop.",
             ha="center", fontsize=6.8, color=GREY)
    plt.subplots_adjust(left=0.115, right=0.995, top=0.975, bottom=0.175)
    out = os.path.join(REPO, "paper", "figs", "vn-halt-event-trace.png")
    fig.savefig(out, facecolor="white", bbox_inches=None, pad_inches=0)
    canvas = Image.open(out).size
    want = FIG_PX
    assert canvas == want, "canvas is %s, this figure is fixed at %s" % (canvas, want)
    print("\nwrote", os.path.relpath(out, REPO))
    return out


if __name__ == "__main__":
    halt = run(STOP_T)
    stall = run(None)
    print("halt:  %d pulses, last at t = %d, quiet at t = %s, %d excited"
          % (len(halt["pulses"]), halt["pulses"][-1], halt["quiet"], halt["excited"]))
    print("stall: %d pulses, last at t = %d, quiet %s, %d excited"
          % (len(stall["pulses"]), stall["pulses"][-1], stall["quiet"], stall["excited"]))
    print()
    sweep()
    draw(halt, stall)
