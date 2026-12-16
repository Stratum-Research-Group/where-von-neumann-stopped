#!/usr/bin/env python3
"""TWO-CHAR-ADVANCE: READ -> WRITE -> ADVANCE -> char 2 (T010 then 0), 0 Python writes after t=0."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    "/home/akarta/Projects/0.WiP/Where Von Neumann Stopped, A Visit Flips the Cell",
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
import vn29

S = {v: k for k, v in vn29.NAMES.items()}


def run_two_chars(cut_advance=False):
    """Run READ(0..1) -> WRITE(4..5) -> ADVANCE(8..9) writing (-20,-5)=T000 then (-20,-4)=T010."""
    g = vn29.Grid()
    # 3-latch chain on rows 0..1: READ(0..1), WRITE(4..5), ADVANCE(8..9)
    for k, c0 in enumerate([0, 4, 8]):
        if cut_advance and k == 2:
            continue
        for (dr, dc), st in {(0, 0): "T000", (0, 1): "C00", (1, 1): "T020", (1, 0): "T010"}.items():
            g.set(dr, c0 + dc, S[st])
        if k < 2:
            g.set(0, c0 + 2, S["T000"])
            g.set(0, c0 + 3, S["T000"])

    # Char 1 (T010 -> T000 at (-20,-5)) driven from WRITE latch (0, 5)=C00 -> (-19,-5)
    # Char 2 (0 -> T010 at (-20,-4)) driven from ADVANCE latch (0, 9)=C00 -> (-19,-4)
    g.set(-19, -5, S["T010"])
    for r in range(-1, -19, -1):
        g.set(r, 5, S["T010"])
        if not cut_advance:
            g.set(r, 9, S["T010"])
    for c in range(5, -6, -1):
        g.set(-18, c, S["T020"])
    g.set(-18, -5, S["T010"])
    if not cut_advance:
        g.set(-19, 9, S["T010"])

    # Single t=0 start pulse on READ(0, -1)
    g.set(0, -1, S["T001"])
    for _ in range(60):
        g.step()

    return vn29.NAMES[g.get(-20, -5)], vn29.NAMES[g.get(-20, 9)]


def main():
    c1, c2 = run_two_chars(cut_advance=False)
    assert c1 == "T000" and c2 == "T000", f"TCA-0 failed: {c1}, {c2}"
    print(f"TCA-0 two chars: (-20,-5)={c1}, (-20,9)={c2} (0 Python writes after t=0)  ok")

    b1, b2 = run_two_chars(cut_advance=True)
    assert b1 == "T000" and b2 == "U", f"TCA-1 break failed: {b1}, {b2}"
    print(f"TCA-1 cut ADVANCE latch: (-20,-5)={b1}, (-20,9)={b2}  ok")
    print("GATE TWO-CHAR-ADVANCE: PASS (2 of 2)")


if __name__ == "__main__":
    main()
