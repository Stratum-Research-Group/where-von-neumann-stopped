#!/usr/bin/env python3
"""Figure source: the arm's horizontal advance as an event trace.

Operation: the horizontal advance, driven with the book's own sequence 11101101110000 into
the s port (Burks p. 274; chapter 24).

The block is arm3.py's FRAME_A, the Fig 45(a) transcription:
    A1 T100  B1 T100  C1 U
    A2 T000  B2 T010  C2 U
Bit i is held on the s port during step i+1, so bit i sits over step i+1. Each effect is
marked at the step its cell first holds the state the printed frame shows, with a connector
from the bit that delivers it. The script runs the operation, prints the prefix-truncation
ablation that backs each connector, and draws the trace.

Writes paper/figs/vn-arm-advance-event-trace.png
Run: python3 scripts/figures/arm_advance_trace.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "01-stage2-figure-fidelity"))

import matplotlib
PINNED_MATPLOTLIB = "3.10.9"
if matplotlib.__version__ != PINNED_MATPLOTLIB:
    sys.exit("matplotlib %s is not the pinned %s: the committed PNG was drawn under %s, and a "
             "different renderer moves the grid, so this script will not claim to reproduce it"
             % (matplotlib.__version__, PINNED_MATPLOTLIB, PINNED_MATPLOTLIB))
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from vn29 import *  # noqa: F401,F403

R, UP = 0, 1
COL = {"A": 0, "B": 1, "C": 2}
SEQ = "11101101110000"
FRAME_A = {"A1": T(1, R, 0), "B1": T(1, R, 0), "C1": U,
           "A2": T(0, R, 0), "B2": T(0, UP, 0), "C2": U}
CELLS = [("A1", (0, 0)), ("B1", (0, 1)), ("C1", (0, 2)),
         ("A2", (1, 0)), ("B2", (1, 1)), ("C2", (1, 2))]
POS = dict(CELLS)

# (row label, cell, state it lands in, delivering bit index 0-based)
EFFECTS = [
    ("C1", "C1", T(1, 3, 0), 2, "T130  special-down"),
    ("C2", "C2", T(1, 2, 0), 7, "T120  special-left"),
    ("B2  (1)", "B2", U, 8, "U"),
    ("B2  (2)", "B2", T(0, R, 0), 9, "T000  ordinary-right"),
]
ROW_Y = [7.10, 6.05, 5.00, 3.95]

HIL = "#d9480f"
GRID = "#c9ced6"
INK = "#1b1f24"
GREY = "#8d949e"
FAINT = "#b9c0ca"
RULE = "#e9ecf0"


def nm(s):
    if s == U:
        return "U"
    if is_T(s):
        u, a, e = t_parts(s)
        return "T%d%d%d" % (u, a, e)
    if is_C(s):
        e, ep = c_parts(s)
        return "C%d%d" % (e, ep)
    return "S_" + S_NAMES[s - 21]


def build():
    cells = {}
    for k, v in FRAME_A.items():
        if v != U:
            cells[(int(k[1]) - 1, COL[k[0]])] = v
    cells[(0, -1)] = T(1, R, 0)
    return Grid(cells)


def run():
    """Drive the sequence; return (bit positions, landing steps, A1/B1 excitation per step)."""
    g = build()
    bits, land, a1, b1 = [], {}, [], []
    for t, bit in enumerate(SEQ + "0" * 30):
        g.set(0, -1, T(1, R, 1) if bit == "1" else T(1, R, 0))
        g.step()
        if t < len(SEQ):
            bits.append({"bit": t + 1, "step": t + 1, "v": bit})
        a1.append(t_parts(g.get(0, 0))[2] == 1)
        b1.append(t_parts(g.get(0, 1))[2] == 1)
        for label, cell, want, _, _txt in EFFECTS:
            if label not in land and g.get(*POS[cell]) == want:
                land[label] = t + 1
    return bits, land, a1, b1


def ablate():
    """Smallest k-bit prefix that lands each effect: the bit that delivers it."""
    print("ablation, prefix truncation (smallest k that lands the effect):")
    out = {}
    for label, cell, want, _, _txt in EFFECTS:
        for k in range(0, len(SEQ) + 1):
            g = build()
            for bit in SEQ[:k] + "0" * 30:
                g.set(0, -1, T(1, R, 1) if bit == "1" else T(1, R, 0))
                g.step()
            if g.get(*POS[cell]) == want:
                out[label] = k
                print("  %-8s bit %d of 14" % (label, k))
                break
    return out


def draw(bits, land, a1, b1, deliver):
    fig, ax = plt.subplots(figsize=(8.6, 4.9), dpi=200)
    ax.set_xlim(-1.45, 22.75)
    ax.set_ylim(0.15, 10.75)
    ax.axis("off")
    BIT_Y0, BIT_H = 8.30, 0.92
    PULSE_Y, AX_Y = 2.60, 1.00

    for b in bits:
        x0 = b["step"] - 0.5
        ax.add_patch(Rectangle((x0, BIT_Y0), 1.0, BIT_H,
                               facecolor=INK if b["v"] == "1" else "white",
                               edgecolor=GRID, linewidth=0.8, zorder=2))
        ax.text(x0 + 0.5, BIT_Y0 + BIT_H / 2, b["v"], ha="center", va="center",
                fontsize=9, color="white" if b["v"] == "1" else GREY, zorder=3)
        ax.text(x0 + 0.5, BIT_Y0 + BIT_H + 0.12, str(b["bit"]), ha="center", va="bottom",
                fontsize=6.9, color=GREY)
    ax.text(-0.15, BIT_Y0 + BIT_H / 2 + 0.09, "s", ha="right", va="center",
            fontsize=11, color=INK, style="italic")
    ax.text(-0.15, BIT_Y0 + BIT_H / 2 - 0.20, "port", ha="right", va="center",
            fontsize=7, color=GREY)

    for lab, start, n in (("1110", 0, 4), ("1101", 4, 4), ("1", 8, 1), ("10000", 9, 5)):
        x0, x1 = start + 0.5, start + n + 0.5
        yb = BIT_Y0 + BIT_H + 0.36
        ax.plot([x0, x1], [yb, yb], color=GREY, linewidth=0.7, zorder=2)
        ax.text((x0 + x1) / 2, yb + 0.10, lab, ha="center", va="bottom",
                fontsize=8, color=GREY, family="monospace")
    ax.text(14.9, BIT_Y0 + BIT_H + 0.46, "14 bits", ha="left", va="bottom",
            fontsize=8, color=GREY)

    for (label, cell, want, _, txt), y in zip(EFFECTS, ROW_Y):
        ax.plot([0.35, 22.6], [y, y], color=RULE, linewidth=0.7, zorder=1)
        ax.text(-0.15, y, label, ha="right", va="center", fontsize=9.5, color=INK)
        bx = deliver[label]                       # k is 0-based; bit k sits at step k
        step = land[label]
        ax.plot([bx, step], [BIT_Y0, y], color=FAINT, linewidth=0.9, zorder=1,
                solid_capstyle="round")
        ax.plot([bx], [BIT_Y0], marker="o", markersize=2.8, color=FAINT, zorder=2)
        ax.plot([step], [y], marker="o", markersize=6.5, color=HIL, zorder=4,
                markeredgecolor="white", markeredgewidth=1.0)
        ax.text(step + 0.45, y, txt, ha="left", va="center", fontsize=8.8,
                color=INK, zorder=5,
                bbox=dict(facecolor="white", edgecolor="none", pad=1.2))
        ax.text(step - 0.55, y - 0.27, "+%d" % (step - bx), ha="center", va="center",
                fontsize=7, color=GREY)

    for name, flags, base in (("A1", a1, PULSE_Y + 0.30), ("B1", b1, PULSE_Y - 0.30)):
        ax.text(-0.15, base + 0.05, name, ha="right", va="center", fontsize=7.2, color=GREY)
        xs, ys = [], []
        for i, f in enumerate(flags[:18]):
            xs += [i + 0.5, i + 1.5]
            ys += [base + (0.15 if f else 0.0)] * 2
        ax.plot(xs, ys, color=FAINT, linewidth=1.1, zorder=1)

    ax.annotate("", xy=(22.7, AX_Y), xytext=(0.4, AX_Y),
                arrowprops=dict(arrowstyle="-|>", color=GREY, linewidth=0.9))
    for s in range(1, 21):
        ax.plot([s, s], [AX_Y, AX_Y - 0.18], color=GREY, linewidth=0.7)
        ax.text(s, AX_Y - 0.28, str(s), ha="center", va="top", fontsize=6.6, color=GREY)
    ax.text(22.6, AX_Y - 0.34, "step", ha="right", va="top", fontsize=7.5, color=GREY)

    fig.text(0.5, 0.035,
             "Each effect is triggered by one bit and lands a fixed delay later.",
             ha="center", fontsize=10.5, color=INK)
    plt.subplots_adjust(left=0.085, right=0.985, top=0.975, bottom=0.10)
    out = os.path.join(REPO, "paper", "figs", "vn-arm-advance-event-trace.png")
    fig.savefig(out, facecolor="white")
    print("wrote", os.path.relpath(out, REPO))


if __name__ == "__main__":
    bits, land, a1, b1 = run()
    for k, v in land.items():
        print("effect %-8s lands step %d" % (k, v))
    deliver = ablate()
    draw(bits, land, a1, b1, deliver)
