#!/usr/bin/env python3
"""SEQ-ERASE-WRITE: READ -> ERASE (real erase organ) -> WRITE (real growth cell), 0 Python writes after t=0."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
import vn29

S = {v: k for k, v in vn29.NAMES.items()}


def run_seq_ew(cut_erase_drive=False):
    """Run READ(0..1) -> ERASE(4..5) -> WRITE(8..9) driving real erase organ and write target."""
    g = vn29.Grid()
    for k, c0 in enumerate([0, 4, 8]):
        for (dr, dc), st in {(0, 0): "T000", (0, 1): "C00", (1, 1): "T020", (1, 0): "T010"}.items():
            g.set(dr, c0 + dc, S[st])
        if k < 2:
            g.set(0, c0 + 2, S["T000"])
            g.set(0, c0 + 3, S["T000"])

    # Real 3-cell erase organ driven by ERASE latch (0, 5)=C00 -> (-1, 5)=T010 -> (-2, 5)=CTRL -> (-2, 4)=CONF -> (-3, 4)=PORT=T120 -> (-3, 3)=T010 (tape)
    g.set(-1, 5, S["T020"] if cut_erase_drive else S["T010"])  # cut_erase_drive isolates erase while WRITE still fires
    g.set(-2, 5, S["T020"])  # CTRL pointing west at CONF
    g.set(-2, 4, S["C00"])   # CONF
    g.set(-3, 4, S["T120"])  # PORT pointing west at tape (-3, 3)
    g.set(-3, 3, S["T010"])  # tape cell to erase

    # Real write target (-2, 9)=U grown by WRITE latch (0, 9)=C00 -> (-1, 9)=T010 -> (-2, 9)=U
    g.set(-1, 9, S["T010"])

    for t in range(1, 40):
        g.set(0, -1, S["T001"] if t <= 6 else S["U"])
        g.step()

    tape_after = vn29.NAMES[g.get(-3, 3)]
    write_after = vn29.NAMES[g.get(-2, 9)]
    return tape_after, write_after


def main():
    tape_ok, write_ok = run_seq_ew(cut_erase_drive=False)
    assert tape_ok == "U" and write_ok == "C11", f"SEW-0 failed: tape={tape_ok}, write={write_ok}"
    print(f"SEW-0 READ->ERASE->WRITE: tape(-3,3)={tape_ok}, write(-2,9)={write_ok}  ok")

    tape_brk, write_brk = run_seq_ew(cut_erase_drive=True)
    assert tape_brk == "T010" and write_brk == "C11", f"SEW-1 break failed: tape={tape_brk}, write={write_brk}"
    print(f"SEW-1 cut erase drive:    tape(-3,3)={tape_brk}, write(-2,9)={write_brk} (WRITE still fires)  ok")
    print("GATE SEQ-ERASE-WRITE: PASS (2 of 2)")


if __name__ == "__main__":
    main()
