#!/usr/bin/env python3
"""Figure 12: 2^N tree tape vs merged corridor tape at 1..6 bits (Chapter 18)."""
import os
import sys

import matplotlib
if matplotlib.__version__ != "3.10.9":
    raise SystemExit(
        f"matplotlib {matplotlib.__version__} is not the pinned 3.10.9"
    )
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
BITS = [1, 2, 3, 4, 5, 6]
TREE_COUNTS = [3, 12, 37, 102, 263, 648]
MERGE_COUNTS = [11, 22, 33, 44, 55, 66]


def main():
    for n, tc, mc in zip(BITS, TREE_COUNTS, MERGE_COUNTS):
        if n >= 3:
            assert mc < tc, f"at N={n}, merge {mc} >= tree {tc}"
        print(f"N={n}: tree={tc}, merge={mc}")

    fig, ax = plt.subplots(figsize=(6.4, 4.0), dpi=150)
    ax.plot(BITS, TREE_COUNTS, "o-", color="#b8332a", label="2^N tree tape")
    ax.plot(BITS, MERGE_COUNTS, "s-", color="#2d5c94", label="merged corridor tape")
    ax.set_xlabel("address bits N")
    ax.set_ylabel("cells")
    ax.set_xticks(BITS)
    ax.set_yscale("log")
    ax.legend(frameon=False)
    ax.set_title("Tree vs merged corridor tape (1..6 bits)", fontsize=10)
    out_path = os.path.join(REPO, "paper", "figs", "fig-15-tree-merge.png")
    fig.savefig(out_path, bbox_inches="tight", dpi=150)
    plt.close(fig)

    arr = np.array(Image.open(out_path).convert("RGB"))
    assert arr.shape[0] > 0 and arr.shape[1] > 0
    print(f"wrote {out_path} ({arr.shape[1]}x{arr.shape[0]})")


if __name__ == "__main__":
    main()
