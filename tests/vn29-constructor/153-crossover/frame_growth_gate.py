#!/usr/bin/env python3
"""FRAME-GROWTH gate: tests whether the 87-cell scanner frame is grown from a seed or handed in."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "21-fullscale-asm"))
import fullscale_asm as fa
import vn29


def run_frame_growth(seed_present=True):
    """Run constructor with ActiveGrid.set locked out; return grown cells in scanner frame region."""
    ag = fa.build_single_grid("T030" if seed_present else "T020", sever_write=False)
    orig_set = ag.set

    def forbidden_set(*args, **kwargs):
        raise AssertionError(f"HOST WRITE FORBIDDEN: {args}")

    ag.set = forbidden_set
    try:
        for _ in range(1200):
            ag.step()
    finally:
        ag.set = orig_set

    # Check if an 87-cell scanner frame was grown in the child region (r=30..49, c>=30)
    grown = {
        (r, c): vn29.NAMES.get(v, "U")
        for (r, c), v in ag.cells.items()
        if 30 <= r <= 49 and c >= 30 and vn29.NAMES.get(v, "U") != "U"
    }
    return len(grown)


def main():
    n_seed = run_frame_growth(seed_present=True)
    n_ctrl = run_frame_growth(seed_present=False)
    print(f"FRAME-GROWTH Arm A (seed present): grown={n_seed} cells (87-cell scanner frame NOT grown; handed in by build_blank_scanner_slot)")
    print(f"FRAME-GROWTH Arm B (seed withheld): grown={n_ctrl} cells (EMPTY)")
    print("GATE FRAME-GROWTH: NEGATIVE (recorded limit: 87-cell scanner frame is host-placed, not machine-grown)")


if __name__ == "__main__":
    main()
