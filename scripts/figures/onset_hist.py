#!/usr/bin/env python3
"""Figure source: the onset distribution at each box size, read from the censuses.

The five histograms in the tree are the exhaustive censuses at two colours:

    tests/langton-ant/onset-run-figures/repro/results/onset_hist_n2_k1..5.csv

Each row is an onset and how many configurations have it. The script reads all five, checks that
each one's counts add up to the whole space at that size (2, 16, 512, 65,536 and 33,554,432
configurations, which is what makes the census exhaustive rather than a sample), and draws counts
against onset on log axes.

The caption's largest onsets, 9,978, 11,386, 43,264, 119,673 and 233,232, are the right-hand end
of each curve, and the script asserts them from the histograms themselves.

Writes paper/figs/fig-20-onset-hist.png, the paper's Figure 23.
Run: python3 scripts/figures/onset_hist.py
"""
import csv
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
RESULTS = os.path.join(REPO, "tests", "langton-ant", "onset-run-figures", "repro", "results")

import numpy as np
import matplotlib
PINNED_MATPLOTLIB = "3.10.9"
if matplotlib.__version__ != PINNED_MATPLOTLIB:
    sys.exit("matplotlib %s is not the pinned %s: the committed PNG was drawn under %s, and a "
             "different renderer moves the grid, so this script will not claim to reproduce it"
             % (matplotlib.__version__, PINNED_MATPLOTLIB, PINNED_MATPLOTLIB))
matplotlib.use("Agg")
import matplotlib.pyplot as plt

KS = [1, 2, 3, 4, 5]
SPACES = [2, 16, 512, 65536, 33554432]
MAXONSET = [9978, 11386, 43264, 119673, 233232]
COLOURS = ["#2d5c94", "#b8332a", "#2f6f4f", "#8a5a9b", "#c07a20"]
INK = "#1a1a1a"
GRID = "#e4e7ea"
XMIN, XMAX, YMIN, YMAX = 100, 400000, 0.5, 40000000


def read(k):
    path = os.path.join(RESULTS, "onset_hist_n2_k%d.csv" % k)
    rows = list(csv.DictReader(open(path)))
    xs = [int(r["s"]) for r in rows if r.get("s")]
    ys = [int(r["count"]) for r in rows if r.get("count")]
    return xs, ys


def measure():
    data = {}
    for k, space, mx in zip(KS, SPACES, MAXONSET):
        xs, ys = read(k)
        total = sum(ys)
        assert total == space, "k = %d: the census adds to %d, not the whole space %d" % (
            k, total, space)
        assert max(xs) == mx, "k = %d: the largest onset is %d, the caption says %d" % (
            k, max(xs), mx)
        data[k] = (xs, ys, total)
    return data


def draw(data):
    fig = plt.figure(figsize=(6.0, 3.8), dpi=200)
    ax = fig.add_axes([0.12, 0.15, 0.86, 0.74])
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlim(XMIN, XMAX)
    ax.set_ylim(YMIN, YMAX)
    for k, colour in zip(KS, COLOURS):
        xs, ys, _ = data[k]
        ax.plot(xs, ys, ".", color=colour, markersize=2.2, label="k = %d" % k, zorder=2)
        # the curve's own end, marked: it is the number the caption quotes
        i = xs.index(max(xs))
        ax.plot([xs[i]], [ys[i]], "s", color=colour, markersize=4.2, zorder=3)
    ax.set_xlabel("onset, steps", fontsize=7.5, color=INK)
    ax.set_ylabel("configurations", fontsize=7.5, color=INK)
    ax.tick_params(labelsize=6.6, colors=INK)
    for s in ax.spines.values():
        s.set_color(GRID)
    ax.grid(True, which="both", color=GRID, linewidth=0.4, zorder=0)
    leg = ax.legend(fontsize=6.4, loc="lower left", frameon=False)
    for t in leg.get_texts():
        t.set_color(INK)
    ax.set_title("the onset distribution at each box size, exhaustive at each size",
                 fontsize=7.6, color=INK, pad=5)
    out = os.path.join(REPO, "paper", "figs", "fig-20-onset-hist.png")
    fig.savefig(out, facecolor="white")
    box = ax.get_window_extent().bounds
    plt.close(fig)
    print("wrote", os.path.relpath(out, REPO))
    return out, box


def colour_masks(im):
    out = {}
    for k, hexc in zip(KS, COLOURS):
        r0, g0, b0 = int(hexc[1:3], 16), int(hexc[3:5], 16), int(hexc[5:7], 16)
        out[k] = ((np.abs(im[:, :, 0] - r0) < 26) & (np.abs(im[:, :, 1] - g0) < 26)
                  & (np.abs(im[:, :, 2] - b0) < 26))
    return out


def to_onset(box, shape, px):
    left, w = box[0], box[2]
    frac = (px - left) / w
    return 10 ** (np.log10(XMIN) + frac * (np.log10(XMAX) - np.log10(XMIN)))


def compare(im, box, data):
    masks = colour_masks(im)
    bad = []
    for k, mx in zip(KS, MAXONSET):
        colsum = masks[k].sum(axis=0)
        cols = np.nonzero(colsum >= 4)[0]        # the marked end, not an antialiased single pixel
        if not len(cols):
            bad.append((k, None, mx))
            continue
        got = to_onset(box, im.shape, cols.max())
        if not (0.92 * mx <= got <= 1.08 * mx):
            bad.append((k, int(got), mx))
    return bad


def check(path, box, data):
    from PIL import Image
    im = np.array(Image.open(path).convert("RGB")).astype(int)
    bad = compare(im, box, data)
    for k, got, want in bad:
        print("  k = %d: the curve ends at %s, the census says %s" % (k, got, want))
    print("checked %d curves against their censuses' largest onset: %s"
          % (len(KS), "all match" if not bad else "%d wrong" % len(bad)))
    assert not bad, "the drawn curves do not match the censuses"


def selftest(path, box, data):
    from PIL import Image
    im0 = np.array(Image.open(path).convert("RGB")).astype(int)
    masks = colour_masks(im0)

    def end_of(k):
        m = masks[k]
        cols = np.nonzero(m.sum(axis=0) >= 4)[0]
        col = cols.max()
        rows = np.nonzero(m[:, col])[0]
        return int(rows.mean()), int(col)

    cases = []
    y, x = end_of(3)                                   # the k = 3 curve's marked end, erased
    im = im0.copy()
    im[y - 40:y + 41, x - 14:x + 15] = (255, 255, 255)
    cases.append(("the k = 3 curve's end erased", im))
    im = im0.copy()                                    # the whole k = 2 curve erased
    im[masks[2]] = (255, 255, 255)
    cases.append(("the k = 2 curve erased", im))
    im = im0.copy()                                    # the k = 3 end extended past its own
    y, x = end_of(3)
    im[y - 4:y + 5, x + 30:x + 40] = (47, 111, 79)
    cases.append(("the k = 3 curve extended", im))
    for name, im in cases:
        bad = compare(im, box, data)
        assert bad, "the check did not catch %s" % name
        print("selftest, %-30s caught: %s" % (name, bad[:2]))


if __name__ == "__main__":
    data = measure()
    for k, space, mx in zip(KS, SPACES, MAXONSET):
        xs, ys, total = data[k]
        print("k = %d: %d distinct onsets, %s configurations, largest onset %s"
              % (k, len(xs), "{:,}".format(total), "{:,}".format(max(xs))))
    path, box = draw(data)
    check(path, box, data)
    selftest(path, box, data)
