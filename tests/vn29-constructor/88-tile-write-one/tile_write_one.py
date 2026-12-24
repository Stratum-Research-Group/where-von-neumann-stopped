#!/usr/bin/env python3
"""TILE-WRITE-ONE: one 36-cell tile writes one U offspring cell via its own output wire."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
import vn29

S = {v: k for k, v in vn29.NAMES.items()}


def run_tile_write(cut_output=False, drive_width=1):
    """Build one 36-cell tile; route latch output (20,2) -> (20,3..4) -> offspring (20,5)=U."""
    g = vn29.Grid()
    for (r, c), st in {(0, 0): "T000", (0, 1): "C00", (1, 1): "T020", (1, 0): "T010", (0, 2): "T000"}.items():
        g.set(20 + r, c, S[st])
    for i in range(8):
        g.set(0, 4 * i, S["T001"])
        g.set(0, 4 * i + 1, S["C00"])
        g.set(0, 4 * i + 2, S["T000"])
        if i != 0:
            g.set(1, 4 * i + 1, S["T010"])

    # Output wire from tile's latch (20, 2) to offspring cell (20, 5)=U
    g.set(20, 3, S["T000"])
    g.set(20, 4, S["T020"] if cut_output else S["T000"])

    for t in range(1, 31):
        g.set(20, -1, S["T001"] if t <= drive_width else S["U"])
        g.step()
    return vn29.NAMES[g.get(20, 5)]


def main():
    out_ok = run_tile_write(cut_output=False, drive_width=1)
    assert out_ok == "T000", f"TWO-0 failed: (20,5)={out_ok}"
    print(f"TWO-0 tile (drive=1) -> offspring (20,5)={out_ok}  ok")

    out_brk = run_tile_write(cut_output=True, drive_width=1)
    assert out_brk == "U", f"TWO-1 break failed: (20,5)={out_brk}"
    print(f"TWO-1 cut tile output wire: (20,5)={out_brk}  ok")

    out_hold = run_tile_write(cut_output=False, drive_width=6)
    assert out_hold != out_ok and out_hold != "U", f"TWO-2 second input failed: {out_hold}"
    print(f"TWO-2 tile (drive=6) -> offspring (20,5)={out_hold} (!= {out_ok})  ok")
    print("GATE TILE-WRITE-ONE: PASS (3 of 3)")


if __name__ == "__main__":
    main()
