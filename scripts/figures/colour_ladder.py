#!/usr/bin/env python3
"""Figure source: the largest onset found at each colour count, read from the censuses.

Two sources in the tree, read and made to agree before anything is drawn:

    tests/langton-ant/onset-run-figures/repro/results/certificates.json
        the two-colour configurations' hist_max at k = 1 to 5
    tests/langton-ant/onset-run-figures/repro/results/onset_hist_n2_k1..5.csv
        the onset histograms themselves, whose largest onset is the same number

The caption states 9,978, 11,386, 43,264, 119,673 and 233,232 for k = 1 to 5, and the script
asserts all five against both sources. Each point is a census maximum, not a sample mean, and the
ladder's end is the k = 5 census of 33,554,432 configurations.

Writes paper/figs/fig-21-colour-ladder.png, the paper's Figure 4.
Run: python3 scripts/figures/colour_ladder.py
"""
import csv
import json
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
CAPTION = [9978, 11386, 43264, 119673, 233232]
SPACES = [2, 16, 512, 65536, 33554432]
INK = "#1a1a1a"
MARK = "#b8332a"
GRID = "#e4e7ea"
YMIN, YMAX = 5000, 400000


def read_certificates():
    d = json.load(open(os.path.join(RESULTS, "certificates.json")))
    out = {}
    for c in d["configurations"]:
        if c.get("ncol") == 2 and c.get("k") in KS and c.get("hist_max"):
            out[c["k"]] = (c["hist_max"], c.get("hist_total"))
    return out


def read_histograms():
    out = {}
    for k in KS:
        path = os.path.join(RESULTS, "onset_hist_n2_k%d.csv" % k)
        rows = list(csv.DictReader(open(path)))
        onsets = [int(r["s"]) for r in rows if r.get("s")]
        counts = sum(int(r["count"]) for r in rows if r.get("count"))
        out[k] = (max(onsets), counts)
    return out


def measure():
    cert = read_certificates()
    hist = read_histograms()
    values = [cert[k][0] for k in KS]
    assert values == [hist[k][0] for k in KS], (values, [hist[k][0] for k in KS])
    assert values == CAPTION, (values, CAPTION)
    assert [cert[k][1] for k in KS] == SPACES, [cert[k][1] for k in KS]
    assert [hist[k][1] for k in KS] == SPACES, [hist[k][1] for k in KS]
    return dict(values=values, spaces=SPACES)


def draw(m):
    fig = plt.figure(figsize=(5.6, 3.4), dpi=200)
    ax = fig.add_axes([0.13, 0.16, 0.82, 0.74])
    ax.set_yscale("log")
    ax.set_ylim(YMIN, YMAX)
    ax.set_xlim(0.6, 5.4)
    ax.set_xticks(KS)
    ax.set_xlabel("colour count k", fontsize=7.5, color=INK)
    ax.set_ylabel("largest onset, steps", fontsize=7.5, color=INK)
    ax.tick_params(labelsize=7, colors=INK)
    for s in ax.spines.values():
        s.set_color(GRID)
    ax.grid(True, which="both", color=GRID, linewidth=0.5, zorder=0)
    ax.plot(KS, m["values"], color="#e2b3ad", linewidth=0.9, zorder=2)
    ax.plot(KS, m["values"], "o", color=MARK, markersize=6.0, zorder=3)
    for k, v in zip(KS, m["values"]):
        ax.annotate("{:,}".format(v), (k, v), textcoords="offset points", xytext=(0, 7),
                    ha="center", fontsize=6.6, color=INK)
    ax.set_title("the largest onset at each colour count, each a census maximum",
                 fontsize=7.5, color=INK, pad=5)
    fig.text(0.5, 0.03, "k = 5 is the census of 33,554,432 configurations; a point is a maximum, "
             "not a mean", ha="center", fontsize=6.6, color=INK)
    out = os.path.join(REPO, "paper", "figs", "fig-21-colour-ladder.png")
    fig.savefig(out, facecolor="white")
    box = ax.get_window_extent().bounds
    plt.close(fig)
    print("wrote", os.path.relpath(out, REPO))
    return out, box


def masks(im):
    r, g, b = im[:, :, 0], im[:, :, 1], im[:, :, 2]
    return dict(mark=(r - g > 60) & (r - b > 60))


def blobs(mk, min_px=12):
    """Connected-ish clusters of the marker colour, by flood fill on the mask."""
    seen = np.zeros(mk.shape, bool)
    out = []
    h, w = mk.shape
    for y in range(h):
        for x in range(w):
            if mk[y, x] and not seen[y, x]:
                stack = [(y, x)]
                seen[y, x] = True
                pts = []
                while stack:
                    cy, cx = stack.pop()
                    pts.append((cy, cx))
                    for dy in (-1, 0, 1):
                        for dx in (-1, 0, 1):
                            ny, nx = cy + dy, cx + dx
                            if 0 <= ny < h and 0 <= nx < w and mk[ny, nx] and not seen[ny, nx]:
                                seen[ny, nx] = True
                                stack.append((ny, nx))
                if len(pts) >= min_px:
                    ys = [p[0] for p in pts]
                    xs = [p[1] for p in pts]
                    out.append((sum(ys) / len(ys), sum(xs) / len(xs), len(pts)))
    return out


def to_data(box, shape, py, px):
    """A pixel position as the data coordinates the axes gave it."""
    left, bottom_px, w, h = box[0], shape[0] - (box[1] + box[3]), box[2], box[3]
    k = 0.6 + (px - left) / w * (5.4 - 0.6)
    frac = 1.0 - (py - bottom_px) / h
    v = 10 ** (np.log10(YMIN) + frac * (np.log10(YMAX) - np.log10(YMIN)))
    return k, v


def compare(im, box, values):
    mk = masks(im)
    bl = blobs(mk["mark"])
    # the line joining the points is the same colour: keep the blobs that are compact
    pts = [(y, x, n) for y, x, n in bl if n >= 12]
    got = sorted(((to_data(box, im.shape, y, x)) for y, x, n in pts), key=lambda t: t[0])
    bad = []
    for k, v in zip(KS, values):
        near = [p for p in got if abs(p[0] - k) < 0.25]
        if not near:
            bad.append((k, None, v))
            continue
        kk, vv = min(near, key=lambda p: abs(p[0] - k))
        if abs(vv - v) > 0.03 * v:
            bad.append((k, round(vv), v))
    # a marker at a colour count the ladder does not have is a defect too
    for kk, vv in got:
        if not any(abs(kk - k) < 0.25 for k in KS):
            bad.append((round(kk, 2), round(vv), None))
    return bad, len(got)


def check(path, box, values):
    from PIL import Image
    im = np.array(Image.open(path).convert("RGB")).astype(int)
    bad, n = compare(im, box, values)
    for k, got, want in bad:
        print("  k = %d: image says %s, the census says %s" % (k, got, want))
    print("checked %d markers against the five census maxima: %s"
          % (len(values), "all match" if not bad else "%d wrong" % len(bad)))
    assert not bad, "the drawn ladder does not match the censuses"


def selftest(path, box, values):
    from PIL import Image
    im0 = np.array(Image.open(path).convert("RGB")).astype(int)
    left, bottom = box[0], im0.shape[0] - (box[1] + box[3])
    w, h = box[2], box[3]

    def px(k, v):
        x = left + (k - 0.6) / (5.4 - 0.6) * w
        frac = (np.log10(v) - np.log10(YMIN)) / (np.log10(YMAX) - np.log10(YMIN))
        y = bottom + (1 - frac) * h
        return int(y), int(x)

    cases = [("a marker moved up a decade", 2, values[1], values[1] * 3),
             ("a marker erased", 3, values[2], None),
             ("a marker added off the ladder", None, None, None)]
    for name, k, v, newv in cases:
        im = im0.copy()
        if newv is not None:
            y, x = px(k, v)
            im[y - 15:y + 16, x - 15:x + 16] = (255, 255, 255)
            y2, x2 = px(k, newv)
            im[y2 - 4:y2 + 5, x2 - 4:x2 + 5] = (184, 51, 42)
        elif v is not None:
            y, x = px(k, v)
            im[y - 15:y + 16, x - 15:x + 16] = (255, 255, 255)
        else:
            y, x = px(4.4, 60000)
            im[y - 4:y + 5, x - 4:x + 5] = (184, 51, 42)
        bad, n = compare(im, box, values)
        assert bad, "the check did not catch %s" % name
        print("selftest, %-28s caught: %s" % (name, bad[:2]))


if __name__ == "__main__":
    m = measure()
    print("the largest onset at each colour count, from certificates.json and the histograms:")
    for k, v, s in zip(KS, m["values"], m["spaces"]):
        print("  k = %d  %8s steps  over %s configurations" % (k, "{:,}".format(v), "{:,}".format(s)))
    path, box = draw(m)
    check(path, box, m["values"])
    selftest(path, box, m["values"])
