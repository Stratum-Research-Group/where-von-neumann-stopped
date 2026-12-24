#!/usr/bin/env python3
"""Figures 8 & 9: AND and NOT gate transcriptions from antmachine_pkg/antlib.py."""
import os
import sys

import matplotlib
if matplotlib.__version__ != "3.10.9":
    raise SystemExit(
        f"matplotlib {matplotlib.__version__} is not the pinned 3.10.9"
    )
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np
from PIL import Image

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "12-e0-theorem-periods-copy-pairbank", "repro", "antmachine_pkg"))
import antlib


def draw_gate(name, out_path):
    rows, in1, in2, out, entry, exitc = antlib.GATES[name]
    H, W = len(rows), len(rows[0])
    fig, ax = plt.subplots(figsize=(W * 0.35, H * 0.35), dpi=150)
    ax.set_xlim(-0.5, W - 0.5)
    ax.set_ylim(-0.5, H - 0.5)
    ax.invert_yaxis()
    ax.set_aspect("equal")
    ax.axis("off")

    for r in range(H):
        for c in range(W):
            ch = rows[r][c]
            fc = "#1a1a1a" if ch == "#" else "#ffffff"
            rect = patches.Rectangle((c - 0.5, r - 0.5), 1, 1, facecolor=fc, edgecolor="#cccccc", linewidth=0.5)
            ax.add_patch(rect)

    for (r, c) in in1 + (in2 or []):
        ax.add_patch(patches.Rectangle((c - 0.5, r - 0.5), 1, 1, facecolor="none", edgecolor="#2d5c94", linewidth=2.0))
    for (r, c) in out:
        ax.add_patch(patches.Rectangle((c - 0.5, r - 0.5), 1, 1, facecolor="none", edgecolor="#b8332a", linewidth=2.0))

    ax.set_title(f"{name} ({W}x{H}, antmachine_pkg/antlib.py)", fontsize=10, pad=6)
    fig.savefig(out_path, bbox_inches="tight", dpi=150)
    plt.close(fig)

    # Read-back check
    arr = np.array(Image.open(out_path).convert("RGB"))
    assert arr.shape[0] > 0 and arr.shape[1] > 0
    print(f"wrote {out_path} ({W}x{H}, {sum(row.count('#') for row in rows)} black cells)")


def main():
    draw_gate("AND", os.path.join(REPO, "paper", "figs", "fig-07-and.png"))
    draw_gate("NOT", os.path.join(REPO, "paper", "figs", "fig-08-not.png"))


if __name__ == "__main__":
    main()
