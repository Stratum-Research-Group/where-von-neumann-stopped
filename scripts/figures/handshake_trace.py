#!/usr/bin/env python3
"""Figure source: the handshake, as an event trace.

Operation: one emitted train is split three ways, to the arm's port and down the op-done lane,
and the arm answers. This is `OP-DONE-HEAD-ADVANCE`
(tests/vn29-constructor/153-crossover/op_done_fanout_test.py), chapter 37's fourth part.

The assembly is the emitter of `SEQUENCER-ARM` with a confluent split added:

    emitter    the pulser P(v_adv_O), 1100011001101011100, seeded once at t = 0
    split      (51,28) C00, the confluent that takes the train three ways
    arm port   (51,29) T000, one step right of the split
    op-done    (52,28) then (53,28), two cells down from the split
    arm        (50,30) T100  (50,31) T100
               (51,30) T000  (51,31) T010

What the figure is for: the lane called op-done is a tap on the emitted train and not a report
from the arm. The same ten pulses arrive on the lane whether the arm is there or not, which the
script measures by severing the arm, and the lane empties when the split's input is cut.

Writes paper/figs/vn-handshake-event-trace.png
Run: python3 scripts/figures/handshake_trace.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
for sub in (("13-timedoubling-and-cu", "cu"), ("09-decoder-and-recognizer",)):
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
import decoder
import vn29

SEQ = "1100011001101011100"
ARM_R, ARM_C = 50, 30
SPLIT, PORT, LANE1, LANE2 = (51, 28), (51, 29), (52, 28), (53, 28)
HEAD = ((49, 30), (49, 31))

HIL = "#d9480f"
GRID = "#c9ced6"
INK = "#1b1f24"
GREY = "#8d949e"
FAINT = "#b9c0ca"
RULE = "#e9ecf0"


def build(sever_arm=False, sever_upstream=False):
    p_cells, in_pos, out_pos = decoder.build_pulser(SEQ)
    dr = (ARM_R + 1) - out_pos[0]
    dc = (ARM_C - 3) - out_pos[1]
    cells = {(r + dr, c + dc): s for (r, c), s in p_cells.items()}
    if sever_upstream:
        cells.pop((ARM_R + 1, ARM_C - 3), None)
    cells[SPLIT] = vn29.C(0, 0)
    if not sever_arm:
        cells[PORT] = cu4.OR
    cells[LANE1] = vn29.T(0, vn29.DIR_DOWN, 0)
    cells[LANE2] = vn29.T(0, vn29.DIR_DOWN, 0)
    cells[(ARM_R + 0, ARM_C + 0)] = cu4.SR
    cells[(ARM_R + 0, ARM_C + 1)] = cu4.SR
    cells[(ARM_R + 1, ARM_C + 0)] = cu4.OR
    cells[(ARM_R + 1, ARM_C + 1)] = cu4.OU
    cells[(in_pos[0] + dr, in_pos[1] + dc)] = vn29.T(0, vn29.DIR_RIGHT, 1)
    return cu4.ActiveGrid(cells)


def excited(ag, pos):
    if pos not in ag.cells:
        return False
    v = ag.get(*pos)
    if vn29.is_T(v):
        return vn29.t_parts(v)[2] == 1
    if vn29.is_C(v):
        return vn29.c_parts(v)[0] == 1
    return False


def run(sever_arm=False, sever_upstream=False, steps=160):
    ag = build(sever_arm, sever_upstream)
    fires = {SPLIT: [], PORT: [], LANE1: [], LANE2: []}
    land = {}
    for t in range(1, steps + 1):
        ag.step()
        for pos in fires:
            if excited(ag, pos):
                fires[pos].append(t)
        for pos in HEAD:
            if pos not in land and ag.get(*pos) in (cu4.OD, cu4.OL):
                land[pos] = (t, cu4.NAME_OF[ag.get(*pos)])
    return fires, land, ag


def draw(fires, land, total):
    fig, ax = plt.subplots(figsize=(FIG_W, FIG_H), dpi=DPI)
    ax.set_xlim(-13.0, 72)
    ax.set_ylim(3.05, 10.15)
    ax.axis("off")
    BIT_Y0, BIT_H = 9.35, 0.55
    AX_Y = 3.25
    ROWS = [("arm port", PORT, "10 pulses"), ("op-done", LANE1, "10 pulses"),
            ("op-done end", LANE2, "10 pulses")]
    ROW_Y = [7.75, 6.95, 6.15]
    HEAD_Y = [(49, 31), 5.05], [(49, 30), 4.15]

    first, last = fires[SPLIT][0], fires[SPLIT][-1]
    for t in fires[SPLIT]:
        ax.add_patch(Rectangle((t - 0.5, BIT_Y0), 1.0, BIT_H, facecolor=INK,
                               edgecolor="none", zorder=2))
        ax.add_patch(Rectangle((t - 0.5, BIT_Y0), 1.0, BIT_H, facecolor="none",
                               edgecolor="white", linewidth=0.5, zorder=3))
    ax.text(-1.0, BIT_Y0 + BIT_H / 2, "train at the split", ha="right", va="center",
            fontsize=7.5, color=GREY)
    yb = BIT_Y0 + BIT_H + 0.16
    ax.plot([first - 0.5, last + 0.5], [yb, yb], color=GREY, linewidth=0.7, zorder=2)
    ax.plot([first - 0.5, first - 0.5], [yb - 0.07, yb], color=GREY, linewidth=0.7)
    ax.plot([last + 0.5, last + 0.5], [yb - 0.07, yb], color=GREY, linewidth=0.7)
    ax.text((first + last) / 2, yb + 0.07, "ten pulses", ha="center", va="bottom",
            fontsize=7, color=GREY)

    for (name, pos, note), y in zip(ROWS, ROW_Y):
        ax.plot([-0.6, 71.0], [y, y], color=RULE, linewidth=0.7, zorder=1)
        ax.text(-1.0, y, name, ha="right", va="center", fontsize=8.4, color=INK)
        ax.text(0.9, y, pos and "%d,%d" % pos, ha="left", va="center", fontsize=6.2,
                color=GREY, style="italic")
        for t in fires[pos]:
            ax.plot([t], [y], marker="o", markersize=3.4, color=HIL, zorder=4,
                    markeredgecolor="white", markeredgewidth=0.5)

    for pos, y in HEAD_Y:
        ax.plot([-0.6, 71.0], [y, y], color=RULE, linewidth=0.7, zorder=1)
        ax.text(-1.0, y, "head", ha="right", va="center", fontsize=8.4, color=INK)
        ax.text(0.9, y, "%d,%d" % pos, ha="left", va="center", fontsize=6.2, color=GREY,
                style="italic")
        if pos in land:
            t, name = land[pos]
            ax.plot([t], [y], marker="o", markersize=5.4, color=HIL, zorder=4,
                    markeredgecolor="white", markeredgewidth=0.8)
            ax.text(t + 1.2, y, name, ha="left", va="center", fontsize=7.4, color=INK,
                    bbox=dict(facecolor="white", edgecolor="none", pad=0.6))

    ax.annotate("", xy=(71.0, AX_Y), xytext=(-0.6, AX_Y),
                arrowprops=dict(arrowstyle="-|>", color=GREY, linewidth=0.9))
    for s in range(0, 71):
        ax.plot([s, s], [AX_Y, AX_Y - 0.12], color=GREY, linewidth=0.5)
    for s in range(0, 71, 5):
        ax.text(s, AX_Y - 0.22, str(s), ha="center", va="top", fontsize=6.5, color=GREY)
    ax.text(70.6, AX_Y + 0.12, "step", ha="right", va="bottom", fontsize=7, color=GREY)

    fig.text(0.5, 0.105,
             "One train, three destinations: the op-done lane carries the emitter's pulses.",
             ha="center", fontsize=10, color=INK)
    fig.text(0.5, 0.055,
             "Sever the arm and the lane still carries all ten, at the same steps; cut the split's input and it carries none.",
             ha="center", fontsize=6.8, color=GREY)
    fig.text(0.5, 0.018,
             "The lane is a tap on the emission, not a report from the arm: nothing on the grid observes an operation finishing.",
             ha="center", fontsize=6.8, color=GREY)
    plt.subplots_adjust(left=0.135, right=0.995, top=0.975, bottom=0.175)
    out = os.path.join(REPO, "paper", "figs", "vn-handshake-event-trace.png")
    fig.savefig(out, facecolor="white", bbox_inches=None, pad_inches=0)
    canvas = Image.open(out).size
    want = FIG_PX
    assert canvas == want, "canvas is %s, this figure is fixed at %s" % (canvas, want)
    print("\nwrote", os.path.relpath(out, REPO))
    return out


if __name__ == "__main__":
    fires, land, ag = run()
    print("intact")
    for pos, name in ((SPLIT, "split"), (PORT, "arm port"), (LANE1, "op-done"),
                      (LANE2, "op-done end")):
        print("  %-12s %2d pulses  %s" % (name, len(fires[pos]), fires[pos]))
    print("  head %s" % "  ".join("%d,%d=%s at t=%d" % (p[0], p[1], land[p][1], land[p][0])
                                  for p in HEAD if p in land))
    print("\nablation, the two severs:")
    f2, l2, ag2 = run(sever_arm=True)
    print("  arm severed: op-done %d pulses, same steps as intact: %s; head %s, %s"
          % (len(f2[LANE2]), f2[LANE2] == fires[LANE2],
             cu4.NAME_OF[ag2.get(*HEAD[0])], cu4.NAME_OF[ag2.get(*HEAD[1])]))
    f3, l3, ag3 = run(sever_upstream=True)
    print("  input cut:   op-done %d pulses; head %s, %s"
          % (len(f3[LANE2]), cu4.NAME_OF[ag3.get(*HEAD[0])], cu4.NAME_OF[ag3.get(*HEAD[1])]))
    draw(fires, land, 70)
