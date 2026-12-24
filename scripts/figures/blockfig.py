"""Shared drawing and checking for the paper's block diagrams (Figures 1, 3, 7, 11, 14 and 22).

Two rules, both of them the author's, and both enforced here rather than in each figure.

**One palette, one meaning.** Blue is von Neumann's material, tan is this work's, pink is what stays
open. Every figure that colours a block by whose work it is uses these three and carries its own
small legend, because a key that lives in one figure is not a key. A figure that needs a second
distinction, such as Figure 22's stores against its delays, carries it in shape or label and not in
a second meaning for the same colour.

**A label is checked against the block list, not against itself.** Each figure holds its blocks as a
list of records. The drawing reads only that list, and after drawing, every label is read back out
of the PNG and compared, as a bitmap, with the string the list holds for that block. A label that
drifts from the list fails the way a wrong cell fails a cell read.

What the check reads, all of it from the image and nothing from the run that drew it:
  - each block's fill, by which palette colour covers most of its rectangle;
  - each block's border, at the four edge midpoints;
  - each label's ink, that it lies inside its block with a margin, so nothing overflows a box and
    nothing is cut at the canvas edge;
  - each label's glyphs, against the string in the block list.
Three broken cases run on every run: a label string changed, a fill drawn in another kind's colour,
and a label shifted out of its box.
"""
import io
import os

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyBboxPatch, FancyArrowPatch
from PIL import Image

INK = "#1a1a1a"
BORDER = "#5d646e"
ARROW = "#4a5158"
PALETTE = {"von": "#c9d6e8", "ours": "#f0e2c8", "open": "#f2cdd2", "langton": "#dfe3e6"}
LABEL = {"von": "von Neumann's", "ours": "this work", "open": "open",
         "langton": "Langton's rule"}
LINESPACING = 1.35
DEFAULT_SIZE = 7.6
INK_THRESHOLD = 120
WHITE = (255, 255, 255)


def draw_blocks(ax, specs):
    """Draw the blocks and fit each label inside its own box, so no label can overflow by construction.

    The fitted size is written back into the spec, because the check renders the label at the size the
    figure actually used.
    """
    texts = []
    for b in specs:
        ax.add_patch(FancyBboxPatch((b["x"], b["y"]), b["w"], b["h"],
                                    boxstyle="round,pad=0,rounding_size=%.3f" % min(
                                        0.10, 0.18 * min(b["w"], b["h"])),
                                    facecolor=PALETTE[b["kind"]], edgecolor=BORDER,
                                    linewidth=0.9, zorder=2))
        t = ax.text(b["x"] + b["w"] / 2.0, b["y"] + b["h"] / 2.0, b["text"],
                    fontsize=b.get("size", DEFAULT_SIZE), color=INK, ha="center", va="center",
                    linespacing=LINESPACING, zorder=3)
        texts.append((b, t))
    fig = ax.figure
    for b, t in texts:
        size = b.get("size", DEFAULT_SIZE)
        p0 = ax.transData.transform((b["x"], b["y"]))
        p1 = ax.transData.transform((b["x"] + b["w"], b["y"] + b["h"]))
        wpx = abs(p1[0] - p0[0]); hpx = abs(p1[1] - p0[1])
        while size > 4.2:
            t.set_fontsize(size)
            fig.canvas.draw()
            bb = t.get_window_extent(fig.canvas.get_renderer())
            if bb.width <= 0.88 * wpx and bb.height <= 0.88 * hpx:
                break
            size -= 0.2
        b["size"] = round(size, 2)


ARROWS = []


def draw_arrow(ax, a, b, label=None, dashed=False, size=7.0, rad=0.0, label_at=None):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=8,
                                 linewidth=0.8, color=ARROW, zorder=1,
                                 linestyle=(0, (4, 2.5)) if dashed else "-",
                                 shrinkA=0, shrinkB=0,
                                 connectionstyle="arc3,rad=%.2f" % rad))
    mx, my = (a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0
    if label:
        lx, ly = label_at if label_at else (mx, my)
        ax.text(lx, ly, label, fontsize=size, color=ARROW, ha="center", va="center",
                bbox=dict(boxstyle="square,pad=0.15", facecolor="white", edgecolor="none"),
                zorder=4)
    else:
        lx = ly = None
    ARROWS.append(dict(a=tuple(a), b=tuple(b), rad=rad, label=label, label_at=(lx, ly),
                       dashed=dashed))


def legend(fig, kinds, x=0.03, y=0.015, step=None, width=0.022, gap=0.010, pad=0.020):
    """Lay the key out from the measured width of each label, so a long one cannot run into the next."""
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    cx = x
    for kind in kinds:
        fig.patches.append(Rectangle((cx, y), width, 0.030, transform=fig.transFigure,
                                     facecolor=PALETTE[kind], edgecolor=BORDER, linewidth=0.6))
        t = fig.text(cx + width + gap, y + 0.004, LABEL[kind], fontsize=7.0, color=INK,
                     va="bottom")
        w = t.get_window_extent(renderer).width / fig.bbox.width
        cx += width + gap + w + pad


def save(fig, ax, path, extent):
    fig.savefig(path, facecolor="white")
    box = ax.get_window_extent().bounds
    plt.close(fig)
    return box, extent


def _frame(box, shape, extent):
    x0, x1, y0, y1 = extent
    w = box[2] / (x1 - x0)
    h = box[3] / (y1 - y0)
    return box[0], shape[0] - (box[1] + box[3]), w, h


def _rect(b, box, shape, extent):
    left, top, w, h = _frame(box, shape, extent)
    x0, y0 = extent[0], extent[2]
    x = left + (b["x"] - x0) * w
    y = top + (b["y"] - y0) * h
    return x, y, b["w"] * w, b["h"] * h


def text_mask(text, size, dpi, linespacing=LINESPACING, bg="#ffffff"):
    """The string rendered through the same path the figure uses, so the antialiasing matches."""
    fig = plt.figure(figsize=(9, 4), dpi=dpi)
    fig.patch.set_facecolor(bg)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_facecolor(bg)
    ax.set_xticks([]); ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.text(0.5, 0.5, text, fontsize=size, color=INK, ha="center", va="center",
            linespacing=linespacing)
    buf = io.BytesIO()
    fig.savefig(buf, format="png", facecolor=bg)
    plt.close(fig)
    im = np.array(Image.open(buf).convert("L")).astype(int)
    m = im < INK_THRESHOLD
    ys, xs = np.nonzero(m)
    if not len(ys):
        return None
    return m[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def _dilate(m):
    o = m.copy()
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            o |= np.roll(np.roll(m, dy, axis=0), dx, axis=1)
    return o


def _score(a, b):
    """Mutual coverage at one pixel of tolerance, best over a two-pixel alignment search.

    A sub-pixel offset moves thin strokes, so an exact overlap is the wrong test; the right one is
    whether each mask's ink lies on the other's within a pixel, and a different string fails that.
    """
    H = max(a.shape[0], b.shape[0]) + 6
    W = max(a.shape[1], b.shape[1]) + 6
    A = np.zeros((H, W), bool); Bm = np.zeros((H, W), bool)
    A[3:3 + a.shape[0], 3:3 + a.shape[1]] = a
    Bm[3:3 + b.shape[0], 3:3 + b.shape[1]] = b
    dA = _dilate(A)
    best = 0.0
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            S = np.roll(np.roll(Bm, dy, axis=0), dx, axis=1)
            dS = _dilate(S)
            score = 0.5 * ((A & dS).sum() / max(A.sum(), 1) + (S & dA).sum() / max(S.sum(), 1))
            best = max(best, score)
    return best


def compare_labels(im, specs, box, extent, dpi):
    grey = np.array(Image.fromarray(im.astype(np.uint8)).convert("L")).astype(int)
    out = []
    for b in specs:
        x, y, w, h = _rect(b, box, im.shape, extent)
        x0, y0 = int(round(x)), int(round(y))
        x1, y1 = int(round(x + w)), int(round(y + h))
        pad = int(max(4, 0.06 * min(w, h)))
        crop = grey[max(y0 + pad, 0):y1 - pad, max(x0 + pad, 0):x1 - pad]
        ink = crop < INK_THRESHOLD
        ys, xs = np.nonzero(ink)
        if not len(ys):
            out.append((b["id"], "no label ink", b["text"].split("\n")[0]))
            continue
        got = ink[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
        want = text_mask(b["text"], b.get("size", DEFAULT_SIZE), dpi, bg=PALETTE[b["kind"]])
        if want is None:
            out.append((b["id"], "the list's label renders nothing", b["text"].split("\n")[0]))
            continue
        shape_ratio = (got.shape[1] / float(got.shape[0])) / (want.shape[1] / float(want.shape[0]))
        score = _score(got, want)
        if not (0.90 < shape_ratio < 1.10) or score < 0.93:
            out.append((b["id"], "label does not match the block list (score %.2f, aspect %.2f)"
                        % (score, shape_ratio), b["text"].split("\n")[0]))
    return out


def check_geometry(im, specs, box, extent):
    out = []
    for b in specs:
        x, y, w, h = _rect(b, box, im.shape, extent)
        x0, y0 = int(round(x)), int(round(y))
        x1, y1 = int(round(x + w)), int(round(y + h))
        crop = im[max(y0, 0):y1, max(x0, 0):x1]
        if crop.size == 0:
            out.append((b["id"], "outside the canvas", b["kind"]))
            continue
        want = np.array([int(PALETTE[b["kind"]][1:3], 16), int(PALETTE[b["kind"]][3:5], 16),
                         int(PALETTE[b["kind"]][5:7], 16)])
        flat = crop.reshape(-1, 3)
        near = (np.abs(flat - want) < 12).all(axis=1).sum()
        if near < 0.25 * len(flat):
            counts = {k: (np.abs(flat - np.array([int(v[1:3], 16), int(v[3:5], 16),
                                                  int(v[5:7], 16)])) < 12).all(axis=1).sum()
                      for k, v in PALETTE.items()}
            got = max(counts, key=counts.get)
            out.append((b["id"], "fill is %s" % got, "fill should be %s" % b["kind"]))
        for (px, py) in ((x0 + w / 2.0, y0), (x0 + w / 2.0, y1 - 1), (x0, y0 + h / 2.0),
                         (x1 - 1, y0 + h / 2.0)):
            px, py = int(round(px)), int(round(py))
            if not (0 <= py < im.shape[0] and 0 <= px < im.shape[1]):
                out.append((b["id"], "border outside the canvas", b["kind"]))
                break
            px0, py0 = max(px - 1, 0), max(py - 1, 0)
            patch = im[py0:py + 2, px0:px + 2].reshape(-1, 3)
            if patch.sum(axis=1).min() > 640:
                out.append((b["id"], "no border at an edge midpoint", b["kind"]))
                break
    return out


def check_containment(im, specs, box, extent, margin=1.5):
    out = []
    for b in specs:
        x, y, w, h = _rect(b, box, im.shape, extent)
        x0, y0 = int(round(x + margin)), int(round(y + margin))
        x1, y1 = int(round(x + w - margin)), int(round(y + h - margin))
        crop = im[max(y0, 0):y1, max(x0, 0):x1]
        if crop.size == 0:
            continue
        dark = crop.sum(axis=2) < 430
        if dark.any():
            ys, xs = np.nonzero(dark)
            if ys.min() == 0 or xs.min() == 0 or ys.max() == crop.shape[0] - 1 or \
                    xs.max() == crop.shape[1] - 1:
                out.append((b["id"], "label reaches or crosses the border", b["text"].split("\n")[0]))
    return out


def _on_edge(p, specs, tol=1.2):
    for b in specs:
        x0, y0, x1, y1 = b["x"], b["y"], b["x"] + b["w"], b["y"] + b["h"]
        if x0 - tol <= p[0] <= x1 + tol and y0 - tol <= p[1] <= y1 + tol:
            on_x = abs(p[0] - x0) <= tol or abs(p[0] - x1) <= tol
            on_y = abs(p[1] - y0) <= tol or abs(p[1] - y1) <= tol
            inside_x = x0 - tol <= p[0] <= x1 + tol
            inside_y = y0 - tol <= p[1] <= y1 + tol
            if (on_x and inside_y) or (on_y and inside_x):
                return True
    return False


def _bezier(a, b, rad, t):
    """The path matplotlib draws for connectionstyle arc3, in data coordinates.

    arc3 bends the path in display coordinates, where y grows upward; this module's data y grows
    downward, so the control point's y takes the opposite sign to the one matplotlib applies.
    """
    mx, my = (a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0
    cx, cy = mx + rad * (b[1] - a[1]), my + rad * (b[0] - a[0])
    u = 1.0 - t
    return (u * u * a[0] + 2 * u * t * cx + t * t * b[0],
            u * u * a[1] + 2 * u * t * cy + t * t * b[1])


def _crossings(arrows):
    """Two connectors may not pass through each other: a crossing reads as a junction that is not one."""
    out = []
    for i, a1 in enumerate(arrows):
        for j, a2 in enumerate(arrows):
            if j <= i:
                continue
            pts1 = [_bezier(a1["a"], a1["b"], a1["rad"], k / 24.0) for k in range(1, 24)]
            pts2 = [_bezier(a2["a"], a2["b"], a2["rad"], k / 24.0) for k in range(1, 24)]
            hit = any(abs(p[0] - q[0]) < 1.2 and abs(p[1] - q[1]) < 1.2 for p in pts1 for q in pts2)
            if hit:
                out.append((a1["label"] or "arrow %d" % i, "crosses another arrow's line",
                            "no crossing"))
    return out


def check_arrows(im, arrows, specs, box, extent):
    """Every arrow leaves a block and arrives at one, and the ink is continuous along its path."""
    out = []
    left, top, w, h = _frame(box, im.shape, extent)
    x0d, y0d = extent[0], extent[2]
    grey = np.array(Image.fromarray(im.astype(np.uint8)).convert("L")).astype(int)
    for k, ar in enumerate(arrows):
        name = ar["label"] or "arrow %d %s->%s" % (k, ar["a"], ar["b"])
        if not _on_edge(ar["a"], specs):
            out.append((name, "starts in blank space", "start on a block edge"))
            continue
        if not _on_edge(ar["b"], specs):
            out.append((name, "ends in blank space", "end on a block edge"))
            continue
        joined = None
        for other in arrows:
            if other is ar:
                continue
            if abs(ar["a"][0] - other["b"][0]) < 1.5 and abs(ar["a"][1] - other["b"][1]) < 1.5:
                joined = "another arrow's head"
                break
            for i in range(1, 24):
                px, py = _bezier(other["a"], other["b"], other["rad"], i / 24.0)
                if abs(ar["a"][0] - px) < 1.0 and abs(ar["a"][1] - py) < 1.0:
                    joined = "another arrow's line"
                    break
            if joined:
                break
        if joined:
            out.append((name, "starts on %s" % joined, "start on a block edge, not on an arrow"))
            continue
        gaps = 0
        for i in range(1, 24):
            t = i / 24.0
            px, py = _bezier(ar["a"], ar["b"], ar["rad"], t)
            if ar["label_at"][0] is not None:
                lx, ly = ar["label_at"]
                if abs(px - lx) < 2.0 and abs(py - ly) < 2.0:
                    continue
            ix = int(round(left + (px - x0d) * w))
            iy = int(round(top + (py - y0d) * h))
            win = grey[max(iy - 2, 0):iy + 3, max(ix - 2, 0):ix + 3]
            if win.size == 0 or win.min() > 150:
                gaps += 1
        if gaps > 2:
            out.append((name, "no line along %d of 23 samples" % gaps, "a continuous line"))
    out += _crossings(arrows)
    return out


def check(path, specs, box, extent, dpi=200, quiet=False):
    im = (np.array(Image.open(path).convert("RGB")).astype(int)
          if isinstance(path, str) else np.asarray(path).astype(int))
    bad = []
    bad += compare_labels(im, specs, box, extent, dpi)
    bad += check_geometry(im, specs, box, extent)
    bad += check_containment(im, specs, box, extent)
    bad += check_arrows(im, ARROWS, specs, box, extent)
    if not quiet:
        for b_id, got, want in bad[:10]:
            print("  block %s: %s (list says %s)" % (b_id, got, want))
        print("checked %d blocks and %d arrows: labels against the list, fills, borders, label "
              "margins, arrow ends and arrow lines: %s"
              % (len(specs), len(ARROWS), "all match" if not bad else "%d wrong" % len(bad)))
    return bad, im


def selftest(path, specs, box, extent, dpi=200):
    im0 = np.array(Image.open(path).convert("RGB")).astype(int)
    b = specs[0]
    x, y, w, h = _rect(b, specs and box, im0.shape, extent)
    x0, y0, x1, y1 = int(round(x)), int(round(y)), int(round(x + w)), int(round(y + h))

    cases = []

    im = im0.copy()
    im[y0 + 2:y1 - 2, x0 + 2:x1 - 2] = [255, 255, 255]
    other = [k for k in PALETTE if k != b["kind"]][0]
    im[y0 + 2:y1 - 2, x0 + 2:x1 - 2] = [int(PALETTE[other][1:3], 16),
                                        int(PALETTE[other][3:5], 16),
                                        int(PALETTE[other][5:7], 16)]
    cases.append(("a block filled in another kind's colour", im, "fill"))

    im = im0.copy()
    grey = np.array(Image.fromarray(im0.astype(np.uint8)).convert("L"))
    crop = grey[y0 + 3:y1 - 3, x0 + 3:x1 - 3]
    ink = crop < INK_THRESHOLD
    ys, xs = np.nonzero(ink)
    label = im0[y0 + 3 + ys.min():y0 + 3 + ys.max() + 1, x0 + 3 + xs.min():x0 + 3 + xs.max() + 1]
    im[y0 + 3:y0 + 3 + label.shape[0], x0 + 3:x0 + 3 + label.shape[1]] = WHITE
    ty = max(y0 + 1, y0 + 3 - 4)
    im[ty:ty + label.shape[0], x0 + 3:x0 + 3 + label.shape[1]] = label
    cases.append(("a label shifted onto its border", im, "border"))

    big = max(specs, key=lambda c: c["w"] * c["h"])
    xb, yb, wb, hb = _rect(big, box, im0.shape, extent)
    bx0, by0, bx1, by1 = int(round(xb)), int(round(yb)), int(round(xb + wb)), int(round(yb + hb))
    im = im0.copy()
    m = text_mask("zzz qqq", big.get("size", 7.6), dpi, bg=PALETTE[big["kind"]])
    if m is not None:
        paste = np.where(m[:, :, None], np.array([26, 26, 26]), np.array([255, 255, 255]))
        paste = paste.astype(int)
        ph, pw = paste.shape[0], paste.shape[1]
        assert ph < (by1 - by0 - 8) and pw < (bx1 - bx0 - 8), "the broken label does not fit"
        im[by0 + 4:by0 + 4 + ph, bx0 + 4:bx0 + 4 + pw] = paste
        cases.append(("a label string changed", im, "label", big["id"]))

    if ARROWS:
        ar = ARROWS[0]
        im = im0.copy()
        left, top, w, h = _frame(box, im0.shape, extent)
        x0d, y0d = extent[0], extent[2]
        for i in range(3, 8):
            t = i / 24.0
            px, py = _bezier(ar["a"], ar["b"], ar["rad"], t)
            ix = int(round(left + (px - x0d) * w)); iy = int(round(top + (py - y0d) * h))
            im[iy - 3:iy + 4, ix - 3:ix + 4] = WHITE
        aname = ar["label"] or "arrow 0 %s->%s" % (ar["a"], ar["b"])
        cases.append(("an arrow's line erased along its path", im, "no line", aname))

    if len(ARROWS) >= 2:
        probe = [dict(a=ARROWS[0]["a"], b=ARROWS[0]["b"], rad=0.0, label=None, label_at=(None, None),
                      dashed=False),
                 dict(a=ARROWS[0]["b"], b=ARROWS[1]["b"], rad=0.0, label=None,
                      label_at=(None, None), dashed=False)]
        got = check_arrows(im0, probe, specs, box, extent)
        assert got, "the arrow rule did not catch an arrow that starts on another arrow's head"
        print("selftest, %-42s caught: %s" % ("an arrow starting on another arrow's head", got[0][1]))

    probe = [dict(a=(0, 0), b=(10, 10), rad=0.0, label="probe one", label_at=(None, None),
                  dashed=False),
             dict(a=(0, 10), b=(10, 0), rad=0.0, label="probe two", label_at=(None, None),
                  dashed=False)]
    got = _crossings(probe)
    assert got, "the crossing rule did not catch two arrows that pass through each other"
    print("selftest, %-42s caught: %s" % ("two arrows crossing", got[0][1]))

    for case in cases:
        name, im, kind = case[0], case[1], case[2]
        target = case[3] if len(case) > 3 else b["id"]
        bad, _ = check(im, specs, box, extent, dpi, quiet=True)
        hits = [c for c in bad if c[0] == target and kind in c[1]]
        assert hits, "the check did not catch %s: %s" % (name, bad[:3])
        print("selftest, %-42s caught: block %s, %s" % (name, target, hits[0][1]))
