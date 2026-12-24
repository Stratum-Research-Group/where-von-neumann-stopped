#!/usr/bin/env python3
"""Figure source: the arm's vertical retreat (Fig. 48) as an event trace.

Operation: the vertical retreat with construction of gamma and delta, driven with the four
reconstructed stage strings on the vertical stem (Burks p. 277; chapter 24).

The book prints no sequence for this operation, only its length, 47 bits (p. 277). The block
is Fig. 44(c), the vertical arm tip, with the reading that matches the column the figure
draws:

    row 1   A1 T100   B1 T100
    row 2   A2 T110   B2 T010          A2 special-up, as Fig. 44(c) draws the left column
    row 3             B3 T010
    ports   o' below B3 = (3,1); s left of row 2 = (1,-1)

Stages, alternating ports, 47 bits with gamma = C00 and delta = T000:

    (b) 110011101011011         15 bits into o'   U left U down U sright
    (c) 11100111011 + 1111      15 bits into s    U sup U sleft U gamma
    (d) 1100011 + 10000         12 bits into o'   U up U delta
    (e) 11011                    5 bits into s    U sright

The negative control is the earlier 600-dpi reading, which put A2 ordinary and read stage
(c)'s two arrows as single: from that block stage (b) reaches 2 of 5.

The script runs the stages back to back, scores every printed frame, prints the prefix
truncation and the single-bit flips that back each connector, and draws the trace.

Writes paper/figs/vn-vertical-retreat-event-trace.png
Run: python3 scripts/figures/vertical_retreat_trace.py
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

R, UP, L, DN = 0, 1, 2, 3
SR, SU, SL, SD = T(1, R, 0), T(1, UP, 0), T(1, L, 0), T(1, DN, 0)
OR, OU, OL, OD = T(0, R, 0), T(0, UP, 0), T(0, L, 0), T(0, DN, 0)

GROW = {"U": "", "T000": "10000", "T010": "10001", "T020": "1001", "T030": "1010",
        "T100": "1011", "T110": "1100", "T120": "1101", "T130": "1110", "C00": "1111"}

A1, B1, A2, B2, B3 = (0, 0), (0, 1), (1, 0), (1, 1), (2, 1)
CELLS = (A1, B1, A2, B2, B3)
LBL = {A1: "A1", B1: "B1", A2: "A2", B2: "B2", B3: "B3"}

START = {A1: SR, B1: SR, A2: SU, B2: OU, B3: OU}

STAGES = [
    ("(b)", "110011101011011", (3, 1), OU, 16, "o'"),
    ("(c)", "11100111011" + GROW["C00"], (1, -1), SR, 16, "s"),
    ("(d)", "1100011" + GROW["T000"], (3, 1), OU, 16, "o'"),
    ("(e)", "11011", (1, -1), SR, 16, "s"),
]
FRAME = [
    {A1: OD, B1: OL, A2: SR, B2: OU, B3: OU},
    {A1: C(0, 0), B1: SL, A2: SR, B2: SU, B3: OU},
    {A1: C(0, 0), B1: OR, A2: SR, B2: OU, B3: OU},
    {A1: C(0, 0), B1: OR, A2: SR, B2: SR, B3: OU},
]
ROW_Y = {A1: 7.35, B1: 6.45, A2: 5.55, B2: 4.65, B3: 3.75}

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


def drive(g, port, on, off, seq, settle, mon=None):
    had = port in g.cells
    orig = g.get(*port)
    for bit in seq:
        g.set(port[0], port[1], on if bit == "1" else off)
        g.step()
        if mon:
            mon()
    for _ in range(settle):
        g.set(port[0], port[1], off)
        g.step()
        if mon:
            mon()
    if not had:
        g.set(port[0], port[1], U)
    else:
        g.set(port[0], port[1], orig)


def run(prefix=None, stage_i=None, flip=None, verbose=True):
    """Drive the four stages; return the changes (stage, cell, from, to, step)."""
    g = Grid(dict(START))
    t = 0
    land = {}
    changes = []

    for si, (lab, seq, port, off, settle, pname) in enumerate(STAGES):
        starts = {p: g.get(*p) for p in CELLS}
        s = seq
        if stage_i == si:
            if prefix is not None:
                s = seq[:prefix]
            if flip is not None:
                s = seq[:flip] + ("0" if seq[flip] == "1" else "1") + seq[flip + 1:]
        t0 = t

        def mon():
            nonlocal t
            t += 1
            for pos, want in FRAME[si].items():
                if starts[pos] != want and (si, pos) not in land and g.get(*pos) == want:
                    land[(si, pos)] = t

        drive(g, port, off + 1, off, s, settle, mon)
        for pos, want in FRAME[si].items():
            if starts[pos] != want:
                changes.append((si, pos, starts[pos], want, land.get((si, pos))))
        if verbose:
            hits = sum(1 for p, w in FRAME[si].items() if g.get(*p) == w)
            print("stage %s  %2d bits into %-2s  frame %d/5  at steps %d-%d  ->  %s"
                  % (lab, len(s), pname, hits, t0 + 1, t,
                     "  ".join("%s=%s" % (LBL[p], nm(g.get(*p))) for p in CELLS)))
    if verbose:
        snap = dict(g.cells)
        g.run(40)
        print("quiet for 40 more steps:", g.cells == snap)
    return changes, t


def ablate(changes):
    """Prefix truncation and single-bit flips for every change the run makes."""
    print("\nablation, per change: smallest prefix that lands it, then the flips that lose it")
    out = {}
    for si, pos, frm, want, step in changes:
        n = len(STAGES[si][1])
        k_deliver = None
        for k in range(1, n + 1):
            ch, _ = run(prefix=k, stage_i=si, verbose=False)
            if any(c[0] == si and c[1] == pos and c[4] is not None for c in ch):
                k_deliver = k
                break
        lost, shifted = [], []
        for i in range(n):
            ch, _ = run(flip=i, stage_i=si, verbose=False)
            hit = [c for c in ch if c[0] == si and c[1] == pos]
            if not hit or hit[0][4] is None:
                lost.append(i + 1)
            elif hit[0][4] != step:
                shifted.append((i + 1, hit[0][4] - step))
        out[(si, pos)] = {"k": k_deliver, "lost": lost, "shifted": shifted}
        print("  %s  %-2s to %-5s  prefix %s of %2d   flips that lose it %s   timed by %s"
              % (STAGES[si][0], LBL[pos], nm(want),
                 k_deliver if k_deliver else "-", n,
                 lost if lost else "none",
                 shifted if shifted else "nothing"))
    return out


def draw(changes, deliver, total):
    fig, ax = plt.subplots(figsize=(10.6, 4.7), dpi=200)
    ax.set_xlim(-2.2, 118)
    ax.set_ylim(2.75, 10.05)
    ax.axis("off")
    BIT_Y0, BIT_H = 8.55, 0.80
    AX_Y = 3.05

    t = 0
    for si, (lab, seq, port, off, settle, pname) in enumerate(STAGES):
        first = t + 1
        for i, bit in enumerate(seq):
            x0 = t + i + 0.5
            ax.add_patch(Rectangle((x0, BIT_Y0), 1.0, BIT_H,
                                   facecolor=INK if bit == "1" else "white",
                                   edgecolor="none", zorder=2))
        for i, bit in enumerate(seq):
            x0 = t + i + 0.5
            ax.add_patch(Rectangle((x0, BIT_Y0), 1.0, BIT_H, facecolor="none",
                                   edgecolor="white" if bit == "1" else GRID,
                                   linewidth=0.6, zorder=3))
        last = t + len(seq)
        yb = BIT_Y0 + BIT_H + 0.22
        ax.plot([first - 0.5, last + 0.5], [yb, yb], color=GREY, linewidth=0.7, zorder=2)
        ax.plot([first - 0.5, first - 0.5], [yb - 0.08, yb], color=GREY, linewidth=0.7)
        ax.plot([last + 0.5, last + 0.5], [yb - 0.08, yb], color=GREY, linewidth=0.7)
        ax.text((first + last) / 2, yb + 0.10, "%s  %d bits into %s" % (lab, len(seq), pname),
                ha="center", va="bottom", fontsize=7, color=GREY)
        t = last + settle

    ax.text(-0.3, BIT_Y0 + BIT_H / 2 + 0.10, "bits", ha="right", va="center",
            fontsize=7.5, color=GREY)
    ax.text(-0.3, BIT_Y0 + BIT_H / 2 - 0.18, "filled = 1", ha="right", va="center",
            fontsize=6.2, color=GREY)

    for pos in CELLS:
        y = ROW_Y[pos]
        ax.plot([-1.9, 117], [y, y], color=RULE, linewidth=0.7, zorder=1)
        ax.text(-0.3, y, LBL[pos], ha="right", va="center", fontsize=9.5, color=INK)
        ax.text(0.35, y, nm(START[pos]), ha="left", va="center", fontsize=6.4,
                color=GREY, style="italic")

    for si, pos, frm, want, step in sorted(changes, key=lambda c: c[4]):
        y = ROW_Y[pos]
        k = deliver[(si, pos)]["k"]
        first = sum(len(s[1]) + s[4] for s in STAGES[:si]) + 1
        bstep = first + k - 1
        carried = k == 1 and not deliver[(si, pos)]["lost"]
        if not carried:
            ax.plot([bstep, step], [BIT_Y0, y], color=FAINT, linewidth=0.8, zorder=1,
                    solid_capstyle="round")
            ax.plot([bstep], [BIT_Y0], marker="o", markersize=2.2, color=FAINT, zorder=2)
        ax.plot([step], [y], marker="o", markersize=5.4, color=HIL, zorder=4,
                markeredgecolor="white", markeredgewidth=0.8)
        if not carried:
            ax.text(step - 0.9, y - 0.30, "+%d" % (step - bstep), ha="center", va="center",
                    fontsize=6.2, color=GREY)
        txt = nm(want)
        ax.text(step + 0.9, y, txt, ha="left", va="center", fontsize=7.2, color=INK,
                zorder=5, bbox=dict(facecolor="white", edgecolor="none", pad=0.7))

    ax.annotate("", xy=(117.5, AX_Y), xytext=(-1.9, AX_Y),
                arrowprops=dict(arrowstyle="-|>", color=GREY, linewidth=0.9))
    for s in range(0, total + 1):
        ax.plot([s, s], [AX_Y, AX_Y - 0.14], color=GREY, linewidth=0.55)
    for s in range(0, total + 1, 5):
        ax.text(s, AX_Y - 0.26, str(s), ha="center", va="top", fontsize=6.5, color=GREY)
    ax.text(117.5, AX_Y - 0.30, "step", ha="right", va="top", fontsize=7, color=GREY)

    fig.text(0.5, 0.045,
             "Fig. 48: four stages, 47 bits, nine cell changes, each from the bit that delivers it.",
             ha="center", fontsize=10, color=INK)
    plt.subplots_adjust(left=0.075, right=0.99, top=0.98, bottom=0.12)
    out = os.path.join(REPO, "paper", "figs", "vn-vertical-retreat-event-trace.png")
    fig.savefig(out, facecolor="white")
    print("\nwrote", os.path.relpath(out, REPO))


def negative_control():
    """Stage (c) on the earlier 600-dpi reading: A2 ordinary, its two arrows read as single."""
    print("negative control, stage (c) on the earlier 600-dpi reading")
    print("  A2 ordinary (T010) and the two arrows read as ordinary:")
    base = {k: v for k, v in FRAME[0].items() if v != U}
    base[A2] = OU
    g = Grid(dict(base))
    drive(g, (1, -1), OU + 1, OU, "1" + "10001" + "1" + "1001" + "1" + GROW["C00"], 16)
    hits = sum(1 for p, w in FRAME[1].items() if g.get(*p) == w)
    print("    frame (c) %d of 5  ->  %s"
          % (hits, "  ".join("%s=%s" % (LBL[p], nm(g.get(*p))) for p in CELLS)))
    print("  A2 special-up (T110) as Fig. 44(c) draws it, the same arrows read as special:")
    g = Grid(dict(FRAME[0]))
    drive(g, (1, -1), SR + 1, SR, STAGES[1][1], 16)
    hits = sum(1 for p, w in FRAME[1].items() if g.get(*p) == w)
    print("    frame (c) %d of 5  ->  %s"
          % (hits, "  ".join("%s=%s" % (LBL[p], nm(g.get(*p))) for p in CELLS)))
    print()


if __name__ == "__main__":
    negative_control()
    changes, total = run()
    nbits = sum(len(s[1]) for s in STAGES)
    print("bits %d (38 base + 4 for gamma = C00 + 5 for delta = T000, the 47 of p. 277),"
          " steps %d, changes %d" % (nbits, total, len(changes)))
    deliver = ablate(changes)
    draw(changes, deliver, total)
