#!/usr/bin/env python3
"""Figure source: the cell-level control unit's emitter driving the arm, as an event trace.

Operation: the sequencer emits the vertical-advance opcode and the arm's head advances one
row. This is `SEQUENCER-ARM` (tests/vn29-constructor/153-crossover/sequencer_arm_test.py),
the emitter half of the controller of chapter 37: a pulser P(v_adv_O) placed on the grid at
build time, carrying the nineteen-bit pattern

    1100011001101011100

and wired to the arm's ordinary port. One seed pulse is placed at the pulser's input at t = 0.
Nothing else is written after that: the pattern is carried in the cells, not issued by the
host, and the run is the machine.

The assembly, cell for cell:

    emitter    the pulser of decoder.build_pulser, shifted so its output wire lands on the
               arm's port (51,9)
    arm        (50,10) T100  (50,11) T100
               (51,10) T000  (51,11) T010
    head       (49,10) and (49,11), the two cells above the arm, both U at t = 0

The script measures the emitted train at the port, records when each of the four cells takes
its new state, and backs every connector twice: prefix truncation of the pattern gives the bit
that delivers the effect, and a flip of each bit shows what the effect needs. It also measures
the delay from the delivering bit to the landing, because the pulser's own latency is set by
the pattern it holds: shortening the pattern moves every landing, so the delays here are not
fixed and the figure does not claim they are.

Writes paper/figs/vn-cu-emitter-event-trace.png
Run: python3 scripts/figures/cu_emitter_trace.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
for sub in (("13-timedoubling-and-cu", "cu"),
            ("09-decoder-and-recognizer",),
            ("07-clock-sizing-and-boundary",)):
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
import pp1
import vn29

SEQ = "1100011001101011100"
ARM_R, ARM_C = 50, 10
PORT = (ARM_R + 1, ARM_C - 1)
NAMES = cu4.NAME_OF

# (label, cell, state it takes)
EFFECTS = [
    ("(49,10)", (49, 10), cu4.OD, "T030"),
    ("(49,11)", (49, 11), cu4.OL, "T020"),
    ("(50,11)", (50, 11), cu4.OU, "T010"),
    ("(50,10)", (50, 10), cu4.SU, "T110"),
]
START = {(49, 10): "U", (49, 11): "U", (50, 11): "T100", (50, 10): "T100"}

HIL = "#d9480f"
GRID = "#c9ced6"
INK = "#1b1f24"
GREY = "#8d949e"
FAINT = "#b9c0ca"
RULE = "#e9ecf0"


def nm(s):
    if s in NAMES:
        return NAMES[s]
    if s - 1 in NAMES:
        return NAMES[s - 1] + " (excited)"
    return "S_" + vn29.S_NAMES[s - 21]


def build(seq=SEQ, sever=False):
    p_cells, in_pos, out_pos = decoder.build_pulser(seq)
    dr = (ARM_R + 1) - out_pos[0]
    dc = (ARM_C - 2) - out_pos[1]
    cells = {(r + dr, c + dc): s for (r, c), s in p_cells.items()}
    if sever:
        cells.pop((ARM_R + 1, ARM_C - 2), None)
    else:
        cells[(ARM_R + 1, ARM_C - 1)] = cu4.OR
    cells[(ARM_R + 0, ARM_C + 0)] = cu4.SR
    cells[(ARM_R + 0, ARM_C + 1)] = cu4.SR
    cells[(ARM_R + 1, ARM_C + 0)] = cu4.OR
    cells[(ARM_R + 1, ARM_C + 1)] = cu4.OU
    cells[(in_pos[0] + dr, in_pos[1] + dc)] = vn29.T(0, vn29.DIR_RIGHT, 1)
    return cu4.ActiveGrid(cells)


def run(seq=SEQ, sever=False, steps=140):
    ag = build(seq, sever)
    bits, land = [], {}
    for t in range(1, steps + 1):
        ag.step()
        bits.append((t, pp1.excited(ag.get(*PORT))))
        for lab, pos, want, _ in EFFECTS:
            if lab not in land and ag.get(*pos) == want:
                land[lab] = t
    return ag, bits, land


def ablate():
    print("\nablation, prefix truncation of the pattern (smallest k of 19 that lands the state):")
    deliver = {}
    for lab, pos, want, txt in EFFECTS:
        for k in range(1, len(SEQ) + 1):
            _, _, land = run(SEQ[:k])
            if lab in land:
                deliver[lab] = k
                print("  %-8s %-5s bit %2d of 19" % (lab, txt, k))
                break
        else:
            print("  %-8s %-5s never" % (lab, txt))
    print("\nsingle-bit flips of the pattern (does the effect still land?):")
    timed = set()
    for lab, pos, want, txt in EFFECTS:
        lost = []
        for i in range(len(SEQ)):
            f = SEQ[:i] + ("0" if SEQ[i] == "1" else "1") + SEQ[i + 1:]
            _, _, land = run(f)
            if lab not in land:
                lost.append(i + 1)
        if len(lost) == len(SEQ):
            timed.add(lab)
        print("  %-8s %-5s lost by flips %s%s"
              % (lab, txt, lost, "   no bit gates it" if lab in timed else ""))
    print("\nlatency, pattern length against landing step (the pulser's own cadence):")
    for k in range(14, len(SEQ) + 1):
        _, _, land = run(SEQ[:k])
        print("  %2d bits  %s" % (k, "  ".join("%s=%s" % (lab, land.get(lab)) for lab, _, _, _ in EFFECTS)))
    return deliver, timed


def draw(bits, land, deliver, timed, total):
    fig, ax = plt.subplots(figsize=(FIG_W, FIG_H), dpi=DPI)
    ax.set_xlim(-10.5, 84)
    ax.set_ylim(2.95, 10.15)
    ax.axis("off")
    BIT_Y0, BIT_H = 9.05, 0.62
    SEED_Y = 8.25
    AX_Y = 3.35
    ROW_Y = {"(49,10)": 7.15, "(49,11)": 6.30, "(50,11)": 5.45, "(50,10)": 4.60}

    first = next(t for t, b in bits if b)
    last = first + len(SEQ) - 1
    for t, b in bits:
        if t < first or t > last:
            continue
        x0 = t - 0.5
        ax.add_patch(Rectangle((x0, BIT_Y0), 1.0, BIT_H, facecolor=INK if b else "white",
                               edgecolor="none", zorder=2))
        ax.add_patch(Rectangle((x0, BIT_Y0), 1.0, BIT_H, facecolor="none",
                               edgecolor="white" if b else GRID, linewidth=0.6, zorder=3))
    ax.text(-0.6, BIT_Y0 + BIT_H / 2 + 0.08, "emitted", ha="right", va="center",
            fontsize=7.5, color=GREY)
    ax.text(-0.6, BIT_Y0 + BIT_H / 2 - 0.17, "bits at the port", ha="right", va="center",
            fontsize=6.4, color=GREY)

    yb = BIT_Y0 + BIT_H + 0.18
    ax.plot([first - 0.5, last + 0.5], [yb, yb], color=GREY, linewidth=0.7, zorder=2)
    ax.plot([first - 0.5, first - 0.5], [yb - 0.07, yb], color=GREY, linewidth=0.7)
    ax.plot([last + 0.5, last + 0.5], [yb - 0.07, yb], color=GREY, linewidth=0.7)
    ax.text((first + last) / 2, yb + 0.08, "19 bits, one per step", ha="center", va="bottom",
            fontsize=7, color=GREY)

    ax.plot([SEED_Y and 0.5], [SEED_Y], marker="o", markersize=4.2, color=GREY, zorder=4)
    ax.text(0.2, SEED_Y - 0.30, "seed, the only host write", ha="left", va="top",
            fontsize=6.6, color=GREY)
    ax.annotate("", xy=(first - 0.55, BIT_Y0 + BIT_H / 2), xytext=(1.2, SEED_Y),
                arrowprops=dict(arrowstyle="-|>", color=FAINT, linewidth=0.8,
                                linestyle=(0, (1, 1.8)),
                                connectionstyle="angle,angleA=0,angleB=90,rad=0"))
    ax.text((first + 1) / 2 + 1.0, SEED_Y + 0.14, "41 steps to the first bit",
            ha="center", va="bottom", fontsize=6.5, color=GREY)

    for name, rows in (("head", ("(49,10)", "(49,11)")), ("arm", ("(50,11)", "(50,10)"))):
        y0, y1 = ROW_Y[rows[0]], ROW_Y[rows[1]]
        xb = -2.9
        ax.plot([xb, xb], [y1 - 0.10, y0 + 0.10], color=GRID, linewidth=0.7, zorder=1)
        ax.text(xb - 0.25, (y0 + y1) / 2, name, ha="right", va="center", fontsize=7,
                color=GREY, rotation=90)

    for lab, pos, want, txt in EFFECTS:
        y = ROW_Y[lab]
        ax.plot([-0.4, 83.5], [y, y], color=RULE, linewidth=0.7, zorder=1)
        ax.text(-0.6, y, lab, ha="right", va="center", fontsize=9, color=INK)
        ax.text(0.9, y, START[pos], ha="left", va="center", fontsize=6.4, color=GREY,
                style="italic")
        step = land[lab]
        bstep = first + deliver[lab] - 1
        ax.plot([bstep, step], [BIT_Y0, y], color=FAINT, linewidth=0.8, zorder=1,
                solid_capstyle="round")
        ax.plot([bstep], [BIT_Y0], marker="o", markersize=2.2, color=FAINT, zorder=2)
        ax.plot([step], [y], marker="o", markersize=5.6, color=HIL, zorder=4,
                markeredgecolor="white", markeredgewidth=0.8)
        ax.text(step + 1.0, y, txt, ha="left", va="center", fontsize=7.6, color=INK, zorder=5,
                bbox=dict(facecolor="white", edgecolor="none", pad=0.7))
        if lab in timed:
            ax.text(step + 1.0, y - 0.30, "timed by the train, not gated by a bit",
                    ha="left", va="center", fontsize=6.2, color=GREY, zorder=5,
                    bbox=dict(facecolor="white", edgecolor="none", pad=0.4))
        ax.text(step - 1.3, y - 0.28, "+%d" % (step - bstep), ha="center", va="center",
                fontsize=6.2, color=GREY)

    ax.annotate("", xy=(83.8, AX_Y), xytext=(-0.4, AX_Y),
                arrowprops=dict(arrowstyle="-|>", color=GREY, linewidth=0.9))
    for s in range(0, total + 1):
        ax.plot([s, s], [AX_Y, AX_Y - 0.14], color=GREY, linewidth=0.55)
    for s in range(0, total + 1, 5):
        ax.text(s, AX_Y - 0.26, str(s), ha="center", va="top", fontsize=6.5, color=GREY)
    ax.text(83.8, AX_Y - 0.30, "step", ha="right", va="top", fontsize=7, color=GREY)

    fig.text(0.5, 0.105,
             "One seed pulse, a pattern carried in the cells, and four cells that follow it.",
             ha="center", fontsize=10, color=INK)
    fig.text(0.5, 0.055,
             "Control: cut the emitter's output wire and no bit reaches the port; the head stays U and the arm does not move.",
             ha="center", fontsize=6.8, color=GREY)
    fig.text(0.5, 0.018,
             "The wait after each bit is the pulser's own: two steps shorter for every bit the pattern does not carry.",
             ha="center", fontsize=6.8, color=GREY)
    plt.subplots_adjust(left=0.105, right=0.995, top=0.975, bottom=0.175)
    out = os.path.join(REPO, "paper", "figs", "vn-cu-emitter-event-trace.png")
    fig.savefig(out, facecolor="white", bbox_inches=None, pad_inches=0)
    canvas = Image.open(out).size
    want = FIG_PX
    assert canvas == want, "canvas is %s, this figure is fixed at %s" % (canvas, want)
    print("\nwrote", os.path.relpath(out, REPO))


if __name__ == "__main__":
    ag, bits, land = run()
    print("SEQUENCER-ARM, the emitter driving the arm")
    print("pattern %s, %d bits" % (SEQ, len(SEQ)))
    first = next(t for t, b in bits if b)
    print("emitted at the port, steps %d to %d" % (first, first + len(SEQ) - 1))
    print("  train %s" % "".join("1" if b else "0" for t, b in bits
                                 if first <= t <= first + len(SEQ) - 1))
    for lab, pos, want, txt in EFFECTS:
        print("  %-8s %-6s -> %-5s at t = %s" % (lab, START[pos], txt, land.get(lab)))
    deliver, timed = ablate()
    ag_sev, bits_sev, land_sev = run(sever=True)
    print("\nsever control: bits at the port %d, head %s, arm %s"
          % (sum(1 for t, b in bits_sev if b),
             " ".join(nm(ag_sev.get(49, c)) for c in (10, 11)),
             " ".join(nm(ag_sev.get(50, c)) for c in (10, 11))))
    draw(bits, land, deliver, timed, 80)
