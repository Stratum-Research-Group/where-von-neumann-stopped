#!/usr/bin/env python3
"""Figure source: the arm's horizontal retreat (Fig. 47) as an event trace.

Operation: the horizontal retreat with construction of gamma and delta, driven with the
four printed stage strings (Burks p. 275; chapter 24).

The block is Fig. 47(a) at the 1200-dpi reading: three cells in row 1, two in row 2, and
the row-two block offset one column right, so its cells sit under B1 and C1.

    row 1   A1 T100   B1 T100   C1 T100
    row 2            A2 T000   B2 T010
    ports   s left of A1 = (0,-1); s'/o left of row 2 = (1,0); o' below B2 = (2,2)

Stages, all four printed:
    (b) 11110                    into o'        U, then special-down
    (c) 11101110001              into s         U special-left, U ordinary-up
    (d) 110000110101 + 10000     into o         U ordinary-right, U ordinary-down, U delta
    (e) 110111 + 1111            into s         U special-right, U gamma   (= 1101111111)

The script runs the stages back to back, each starting once the block is quiescent again,
scores every printed frame, prints the prefix-truncation ablation that backs each connector,
and draws the trace.

Writes paper/figs/vn-retreat-event-trace.png
Run: python3 scripts/figures/retreat_trace.py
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
OR, OU = T(0, R, 0), T(0, UP, 0)
SR = T(1, R, 0)
SD, SL = T(1, 3, 0), T(1, 2, 0)
OD = T(0, 3, 0)

GROW = {"U": "", "T000": "10000", "T010": "10001", "T020": "1001", "T030": "1010",
        "T100": "1011", "T110": "1100", "T120": "1101", "T130": "1110", "C00": "1111"}

P5 = {(0, 0): SR, (0, 1): SR, (0, 2): SR, (1, 1): OR, (1, 2): OU}
CELLS = [(0, 0), (0, 1), (0, 2), (1, 1), (1, 2)]

STAGES = [
    ("(b)", "11110", (2, 2), OU, 1, "o'"),
    ("(c)", "11101110001", (0, -1), SR, 4, "s"),
    ("(d)", "110000110101" + GROW["T000"], (1, 0), OR, 3, "o"),
    ("(e)", "110111" + GROW["C00"], (0, -1), SR, 2, "s"),
]
# the state each printed frame shows for the cell that changed
FRAME = [
    {(0, 2): SD},
    {(1, 2): SL, (1, 1): OU},
    {(0, 1): OR, (0, 2): OD, (1, 2): OR},
    {(0, 1): SR, (0, 2): C(0, 0)},
]
# (row label, landing step filled in below, state text, delivering bit step)
ROW = {"C1": 6.45, "B1": 5.55, "B2": 4.65, "A2": 3.75}
LBL = {(0, 0): "A1", (0, 1): "B1", (0, 2): "C1", (1, 1): "A2", (1, 2): "B2"}
START = {(0, 0): "T100", (0, 1): "T100", (0, 2): "T100", (1, 1): "T000", (1, 2): "T010"}

HIL = "#d9480f"
GRID = "#c9ced6"
INK = "#1b1f24"
GREY = "#8d949e"
FAINT = "#b9c0ca"
RULE = "#e9ecf0"

WORD = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven",
        8: "eight", 9: "nine", 10: "ten", 11: "eleven", 12: "twelve"}


def count_markers(path):
    """Count the highlight markers in the rendered PNG, so the caption can be checked."""
    from PIL import Image
    import numpy as np
    im = np.array(Image.open(path).convert("RGB")).astype(int)
    target = np.array([int(HIL[1:3], 16), int(HIL[3:5], 16), int(HIL[5:7], 16)])
    mask = np.all(np.abs(im - target) < 20, axis=2)
    seen = np.zeros_like(mask)
    count = 0
    ys, xs = np.nonzero(mask)
    for y0, x0 in zip(ys, xs):
        if seen[y0, x0]:
            continue
        count += 1
        stack = [(y0, x0)]
        seen[y0, x0] = True
        while stack:
            y, x = stack.pop()
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    ny, nx = y + dy, x + dx
                    if 0 <= ny < mask.shape[0] and 0 <= nx < mask.shape[1] \
                            and mask[ny, nx] and not seen[ny, nx]:
                        seen[ny, nx] = True
                        stack.append((ny, nx))
    return count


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


def drive(g, port, off, seq, settle):
    had = port in g.cells
    orig = g.get(*port)
    on = off + 1
    for bit in seq:
        g.set(port[0], port[1], on if bit == "1" else off)
        g.step()
    for _ in range(settle):
        g.set(port[0], port[1], off)
        g.step()
    if not had:
        g.set(port[0], port[1], U)
    else:
        g.set(port[0], port[1], orig)


def run(verbose=True):
    """Drive the four stages back to back; return bit positions, stage spans, landings."""
    g = Grid(dict(P5))
    t, bits, stages, land = 0, [], [], {}
    for si, (lab, seq, port, off, settle, pname) in enumerate(STAGES):
        had = port in g.cells
        orig = g.get(*port)
        on = off + 1
        first = t + 1
        def check():
            for cell, want in FRAME[si].items():
                if (si, cell) not in land and g.get(*cell) == want:
                    land[(si, cell)] = t

        for i, bit in enumerate(seq):
            g.set(port[0], port[1], on if bit == "1" else off)
            g.step()
            t += 1
            bits.append({"stage": si, "bit": i + 1, "step": t, "v": bit})
            check()
        for _ in range(settle):
            g.set(port[0], port[1], off)
            g.step()
            t += 1
            check()
        if not had:
            g.set(port[0], port[1], U)
        else:
            g.set(port[0], port[1], orig)
        stages.append({"lab": lab, "port": pname, "nbits": len(seq), "first": first,
                       "last": first + len(seq) - 1, "end": t})
        if verbose:
            hits = sum(1 for c, w in FRAME[si].items() if g.get(*c) == w)
            print("stage %s  %2d bits into %-2s  frame %d/%d  ->  %s" % (
                lab, len(seq), pname, hits, len(FRAME[si]),
                "  ".join("%s=%s" % (LBL[c], nm(g.get(*c))) for c in CELLS)))
    snap = dict(g.cells)
    g.run(40)
    if verbose:
        print("quiet for 40 more steps:", g.cells == snap)
    return bits, stages, land


def ablate():
    """Smallest k-bit prefix of each stage that lands each effect: the delivering bit."""
    print("\nablation, prefix truncation within each stage:")
    out = {}
    for si, (lab, seq, port, off, settle, pname) in enumerate(STAGES):
        for cell, want in FRAME[si].items():
            for k in range(0, len(seq) + 1):
                g = Grid(dict(P5))
                for j in range(si):
                    l2, s2, p2, o2, st2, _ = STAGES[j]
                    drive(g, p2, o2, s2, st2)
                drive(g, port, off, seq[:k], settle + 10)
                if g.get(*cell) == want:
                    out[(si, cell)] = k
                    print("  %s  %s to %-5s  bit %d of %d" % (
                        lab, LBL[cell], nm(want), k, len(seq)))
                    break
    return out


def draw(bits, stages, land, deliver, total):
    fig, ax = plt.subplots(figsize=(8.8, 4.5), dpi=200)
    ax.set_xlim(-0.9, 55.2)
    ax.set_ylim(2.45, 9.9)
    ax.axis("off")
    BIT_Y0, BIT_H = 8.30, 0.80
    AX_Y = 2.95

    for b in bits:
        x0 = b["step"] - 0.5
        ax.add_patch(Rectangle((x0, BIT_Y0), 1.0, BIT_H,
                               facecolor=INK if b["v"] == "1" else "white",
                               edgecolor=GRID, linewidth=0.6, zorder=2))
        ax.text(x0 + 0.5, BIT_Y0 + BIT_H / 2, b["v"], ha="center", va="center",
                fontsize=5.4, color="white" if b["v"] == "1" else GREY, zorder=3)
    ax.text(-0.12, BIT_Y0 + BIT_H / 2, "bits", ha="right", va="center",
            fontsize=7, color=GREY)

    for s in stages:
        x0, x1 = s["first"] - 0.5, s["last"] + 0.5
        yb = BIT_Y0 + BIT_H + 0.22
        ax.plot([x0, x1], [yb, yb], color=GREY, linewidth=0.7, zorder=2)
        ax.plot([x0, x0], [yb - 0.08, yb], color=GREY, linewidth=0.7)
        ax.plot([x1, x1], [yb - 0.08, yb], color=GREY, linewidth=0.7)
        ax.text((x0 + x1) / 2, yb + 0.10,
                "%s  %d bits into %s" % (s["lab"], s["nbits"], s["port"]),
                ha="center", va="bottom", fontsize=7, color=GREY)

    for label, y in ROW.items():
        ax.plot([0.3, 55.0], [y, y], color=RULE, linewidth=0.7, zorder=1)
        ax.text(-0.12, y, label, ha="right", va="center", fontsize=9.5, color=INK)
    for cell, y in ROW.items():
        p = [k for k, v in LBL.items() if v == cell][0]
        ax.text(0.75, y, START[p], ha="left", va="center", fontsize=6.6,
                color=GREY, style="italic")

    for (si, cell), step in sorted(land.items(), key=lambda kv: kv[1]):
        y = ROW[LBL[cell]]
        bstep = stages[si]["first"] + deliver[(si, cell)] - 1
        ax.plot([bstep, step], [BIT_Y0, y], color=FAINT, linewidth=0.8, zorder=1,
                solid_capstyle="round")
        ax.plot([bstep], [BIT_Y0], marker="o", markersize=2.2, color=FAINT, zorder=2)
        ax.plot([step], [y], marker="o", markersize=5.2, color=HIL, zorder=4,
                markeredgecolor="white", markeredgewidth=0.8)
        ax.text(step + 0.55, y, nm(FRAME[si][cell]), ha="left", va="center",
                fontsize=7.2, color=INK, zorder=5,
                bbox=dict(facecolor="white", edgecolor="none", pad=0.8))

    ax.annotate("", xy=(55.0, AX_Y), xytext=(0.3, AX_Y),
                arrowprops=dict(arrowstyle="-|>", color=GREY, linewidth=0.9))
    for s in range(1, total + 1):
        ax.plot([s, s], [AX_Y, AX_Y - 0.14], color=GREY, linewidth=0.6)
    for s in range(1, total + 1, 5):
        ax.text(s, AX_Y - 0.26, str(s), ha="center", va="top", fontsize=6.5, color=GREY)
    ax.text(55.0, AX_Y - 0.30, "step", ha="right", va="top", fontsize=7, color=GREY)

    fig.text(0.5, 0.05,
             "Fig. 47: four stages, alternating ports, %s cell changes, each from one bit."
             % WORD[len(land)],
             ha="center", fontsize=10, color=INK)
    plt.subplots_adjust(left=0.055, right=0.99, top=0.97, bottom=0.13)
    out = os.path.join(REPO, "paper", "figs", "vn-retreat-event-trace.png")
    fig.savefig(out, facecolor="white")
    print("\nwrote", os.path.relpath(out, REPO))
    return out


if __name__ == "__main__":
    bits, stages, land = run()
    deliver = ablate()
    path = draw(bits, stages, land, deliver, stages[-1]["end"])
    drawn = count_markers(path)
    print("markers in the rendered image: %d, landings: %d, caption: %s"
          % (drawn, len(land), WORD[len(land)]))
    assert drawn == len(land), "the image draws %d markers for %d landings" % (drawn, len(land))
