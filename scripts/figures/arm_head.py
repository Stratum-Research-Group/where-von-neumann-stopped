#!/usr/bin/env python3
"""Figure source: the two arm-head forms, drawn from the transcription and checked quiescent.

Burks Fig. 44 gives the arm head in three forms. Two of them are unambiguous at 600 dpi and are
transcribed in tests/vn29-constructor/01-stage2-figure-fidelity/arm.py:

    44(b) a 5 by 2 block, row 1 all special-right, row 2 four ordinary-right with an
          ordinary-up in the fifth column, fed at s and o from the left
    44(c) a 2 by 5 block, row 1 both special-right, rows 2 to 5 special-up in the first
          column and ordinary-up in the second, fed at s' and o' from below

The third, 44(a), is recorded as unread rather than guessed: the s'/o label and the stroke marking
the special element overlap the cell in the scan.

What is checked here is what the transcription claims: that each head is initially quiescent and
stays so. A head that drifts on its own would poison every later test. The advance and retreat
transitions of Figs. 45 to 50 are reproduced separately and are not this figure.

The annotation beside the drawing records the correction chapter 24 makes to the earlier reading of
45(b): C2 turns out special-left and B2 ordinary-right, which is what the printed stimulus sequence
forced.

Writes paper/figs/fig-18-arm-head.png, the paper's Figure 19.
Run: python3 scripts/figures/arm_head.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
TRANSCRIPTION = os.path.join(REPO, "tests", "vn29-constructor", "01-stage2-figure-fidelity")
sys.path.insert(0, TRANSCRIPTION)

import numpy as np
import matplotlib
PINNED_MATPLOTLIB = "3.10.9"
if matplotlib.__version__ != PINNED_MATPLOTLIB:
    sys.exit("matplotlib %s is not the pinned %s: the committed PNG was drawn under %s, and a "
             "different renderer moves the grid, so this script will not claim to reproduce it"
             % (matplotlib.__version__, PINNED_MATPLOTLIB, PINNED_MATPLOTLIB))
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon

import arm
import vn29

INK = "#1a1a1a"
SR, ORD, SU, OU = "#2d5c94", "#c9a97a", "#2f6f4f", "#8a5a9b"
EDGE = "#8d949e"
FILL = {(1, 0): SR, (0, 0): ORD, (1, 1): SU, (0, 1): OU}   # (special?, up?) -> colour
DIR_OF = {0: (1, 0), 1: (0, 1), 2: (-1, 0), 3: (0, -1)}
OFFSET_C = 7                      # 44(c) sits this far to the right of 44(b)


def blocks():
    """The transcription keys cells (row, column); the drawing wants (x, y) with y growing south."""
    b = {(col, row): s for (row, col), s in arm.head_fed_from_left().items()}
    c = {(col + OFFSET_C, row): s for (row, col), s in arm.head_fed_from_below().items()}
    return b, c


def classify(state):
    u, a, e = vn29.t_parts(state)
    return FILL[(u, 1 if a == 1 else 0)], DIR_OF[a]


def measure():
    b, c = blocks()
    left_ok = arm.check("44(b) fed from left", arm.head_fed_from_left())
    below_ok = arm.check("44(c) fed from below", arm.head_fed_from_below())
    return dict(left=b, below=c, left_ok=left_ok, below_ok=below_ok)


def draw(m):
    cells = dict(m["left"])
    cells.update(m["below"])
    fig = plt.figure(figsize=(7.6, 4.2), dpi=200)
    ax = fig.add_axes([0.06, 0.26, 0.52, 0.60])
    ax.set_xlim(-2.0, OFFSET_C + 3.2)
    ax.set_ylim(6.4, -2.2)
    ax.set_aspect("equal")
    ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values():
        s.set_visible(False)
    for (x, y), state in cells.items():
        colour, d = classify(state)
        ax.add_patch(Rectangle((x - 0.5, y - 0.5), 1, 1, facecolor=colour, edgecolor=EDGE,
                               linewidth=0.7, zorder=2))
        dx, dy = d
        px, py = dx, -dy                      # the axes' y grows south
        tip = (x + 0.30 * px, y + 0.30 * py)
        base = [(x - 0.14 * px + 0.15 * py, y - 0.14 * py + 0.15 * px),
                (x - 0.14 * px - 0.15 * py, y - 0.14 * py - 0.15 * px)]
        ax.add_patch(Polygon([tip, base[0], base[1]], closed=True, facecolor="white",
                             edgecolor="none", zorder=3))
    ax.text(-1.2, 0, "s", fontsize=8, color=INK, ha="right", va="center")
    ax.text(-1.2, 1, "o", fontsize=8, color=INK, ha="right", va="center")
    ax.text(OFFSET_C, 5.6, "s'", fontsize=8, color=INK, ha="center", va="top")
    ax.text(OFFSET_C + 1, 5.6, "o'", fontsize=8, color=INK, ha="center", va="top")
    ax.text(2, -1.4, "44(b) fed from the left", fontsize=7.5, color=INK, ha="center")
    ax.text(OFFSET_C + 0.5, -1.4, "44(c) fed from below", fontsize=7.5, color=INK, ha="center")
    legend = [("special-right", SR), ("ordinary-right", ORD), ("special-up", SU),
              ("ordinary-up", OU)]
    for k, (name, colour) in enumerate(legend):
        x = 0.07 + 0.215 * k
        fig.patches.append(Rectangle((x, 0.085), 0.024, 0.05, transform=fig.transFigure,
                                     facecolor=colour, edgecolor=EDGE, linewidth=0.5))
        fig.text(x + 0.032, 0.093, name, fontsize=7, color=INK, va="bottom")
    fig.text(0.66, 0.62, "44(a) is recorded as unread: the s'/o label and the\n"
             "stroke marking the special element overlap the cell in\nthe scan, and a guessed cell "
             "is worse than a gap.", fontsize=6.8, color=INK, va="top")
    fig.text(0.66, 0.42, "Correction, chapter 24, to the earlier reading of\n45(b): C2 turns out "
             "special-left and B2 ordinary-right,\nwhich is what the printed stimulus sequence "
             "forced.", fontsize=6.8, color=INK, va="top")
    out = os.path.join(REPO, "paper", "figs", "fig-18-arm-head.png")
    fig.savefig(out, facecolor="white")
    box = ax.get_window_extent().bounds
    plt.close(fig)
    print("wrote", os.path.relpath(out, REPO))
    return out, box


def masks(im):
    out = {}
    for key, hexc in (("sr", SR), ("ord", ORD), ("su", SU), ("ou", OU)):
        r0, g0, b0 = int(hexc[1:3], 16), int(hexc[3:5], 16), int(hexc[5:7], 16)
        out[key] = ((np.abs(im[:, :, 0] - r0) < 24) & (np.abs(im[:, :, 1] - g0) < 24)
                    & (np.abs(im[:, :, 2] - b0) < 24))
    out["white"] = (im[:, :, 0] > 245) & (im[:, :, 1] > 245) & (im[:, :, 2] > 245)
    return out


def frame(box, shape):
    w = box[2] / (OFFSET_C + 5.2)
    h = box[3] / 8.6
    return box[0] + 2.0 * w, shape[0] - (box[1] + box[3]) + 2.2 * h, w, h   # image coords of data (0,0)


def read_cell(mk, left, top, w, h, x, y):
    y0 = int(np.ceil(top + (y - 0.40) * h)); y1 = int(np.floor(top + (y + 0.40) * h))
    x0 = int(np.ceil(left + (x - 0.40) * w)); x1 = int(np.floor(left + (x + 0.40) * w))
    y1 = max(y1, y0 + 1); x1 = max(x1, x0 + 1)
    area = (y1 - y0) * (x1 - x0)
    kind = None
    for key, name in (("sr", "special-right"), ("ord", "ordinary-right"), ("su", "special-up"),
                      ("ou", "ordinary-up")):
        if mk[key][y0:y1, x0:x1].sum() >= 0.5 * area:
            kind = name
            break
    sub = mk["white"][y0:y1, x0:x1]
    if kind is None:
        return None, None
    ys, xs = np.nonzero(sub)
    if len(xs) < 0.02 * sub.size:
        return kind, None
    cy, cx = (sub.shape[0] - 1) / 2.0, (sub.shape[1] - 1) / 2.0
    reach = {(1, 0): xs.max() - cx, (-1, 0): cx - xs.min(),
             (0, -1): ys.max() - cy, (0, 1): cy - ys.min()}
    return kind, max(reach, key=reach.get)


def wanted(cells):
    out = {}
    for p, state in cells.items():
        colour, d = classify(state)
        name = {SR: "special-right", ORD: "ordinary-right", SU: "special-up",
                OU: "ordinary-up"}[colour]
        out[p] = (name, d)
    return out


def compare(im, cells, box):
    mk = masks(im)
    left, top, w, h = frame(box, im.shape)
    want = wanted(cells)
    bad = []
    for p in want:
        got = read_cell(mk, left, top, w, h, p[0], p[1])
        if got != want[p]:
            bad.append((p, got, want[p]))
    return bad, len(want), (left, top, w, h)


def check(path, cells, box):
    from PIL import Image
    im = np.array(Image.open(path).convert("RGB")).astype(int)
    bad, n, _ = compare(im, cells, box)
    for cell, got, want in bad[:8]:
        print("  cell %s: image says %s, the transcription says %s" % (cell, got, want))
    print("checked %d cells: %s" % (n, "all match" if not bad else "%d wrong" % len(bad)))
    assert not bad, "the drawn head does not match the transcription"


def selftest(path, cells, box):
    from PIL import Image
    im0 = np.array(Image.open(path).convert("RGB")).astype(int)
    left, top, w, h = frame(box, im0.shape)

    def paint(im, cell, colour):
        if isinstance(colour, str):
            colour = (int(colour[1:3], 16), int(colour[3:5], 16), int(colour[5:7], 16))
        x, y = cell
        y0 = int(np.ceil(top + (y - 0.45) * h)); y1 = int(np.floor(top + (y + 0.45) * h))
        x0 = int(np.ceil(left + (x - 0.45) * w)); x1 = int(np.floor(left + (x + 0.45) * w))
        im[y0:y1, x0:x1] = colour

    want = wanted(cells)
    special = [p for p, v in want.items() if v[0] == "special-right"]
    ordinary = [p for p, v in want.items() if v[0] == "ordinary-right"]
    up = [p for p, v in want.items() if v[0] == "ordinary-up"]
    assert special and ordinary and up, "not enough cell kinds to break"
    cases = [("a special-right drawn ordinary", special[0], ORD),
             ("an ordinary-up drawn special-up", up[0], SU),
             ("a cell erased", ordinary[0], (255, 255, 255))]
    for name, cell, colour in cases:
        im = im0.copy()
        paint(im, cell, colour)
        bad, _, _ = compare(im, cells, box)
        assert bad, "the check did not catch %s" % name
        hit = [b for b in bad if b[0] == cell]
        assert hit, "the check caught something, but not the cell that was changed: %s" % (bad[0],)
        cell_got, got, want_v = hit[0]
        print("selftest, %-32s caught: cell %s, image says %s, the transcription says %s"
              % (name, cell_got, got, want_v))


if __name__ == "__main__":
    m = measure()
    print("the arm head, Burks Fig. 44: %d cells in 44(b), %d in 44(c)"
          % (len(m["left"]), len(m["below"])))
    for name, blk in (("44(b)", m["left"]), ("44(c)", m["below"])):
        xs = {p[0] for p in blk}; ys = {p[1] for p in blk}
        print("  %s is %d by %d" % (name, len(xs), len(ys)))
        if name == "44(b)":
            assert (len(xs), len(ys)) == (5, 2), (len(xs), len(ys))
        else:
            assert (len(xs), len(ys)) == (2, 5), (len(xs), len(ys))
    assert m["left_ok"] and m["below_ok"], "a head is not quiescent"
    print("both heads quiescent and stable over 40 steps: %s" % (m["left_ok"] and m["below_ok"]))
    cells = dict(m["left"]); cells.update(m["below"])
    path, box = draw(m)
    check(path, cells, box)
    selftest(path, cells, box)
