#!/usr/bin/env python3
"""SEQUENCER-4PHASE: wired 4-latch chain (READ -> ERASE -> WRITE -> ADVANCE), 0 Python loop."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    "/home/akarta/Projects/0.WiP/Where Von Neumann Stopped, A Visit Flips the Cell",
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
import vn29

S = {v: k for k, v in vn29.NAMES.items()}
PHASES = ["READ", "ERASE", "WRITE", "ADVANCE"]
PHASE_COLS = [0, 4, 8, 12]


def run_4latch_chain(delete_read=False):
    """Wire READ(0..1) -> ERASE(4..5) -> WRITE(8..9) -> ADVANCE(12..13) on rows 0..1."""
    g = vn29.Grid()
    for k, c0 in enumerate(PHASE_COLS):
        if delete_read and k == 0:
            continue
        for (dr, dc), st in {(0, 0): "T000", (0, 1): "C00", (1, 1): "T020", (1, 0): "T010"}.items():
            g.set(dr, c0 + dc, S[st])
        if k < 3:
            # Wire east from (0, c0+1)=C00 to (0, c0+4)=next latch's port
            g.set(0, c0 + 2, S["T000"])
            g.set(0, c0 + 3, S["T000"])

    first_hold = {}
    for t in range(1, 35):
        g.set(0, -1, S["T001"] if t <= 6 else S["U"])
        g.step()
        for k, name in enumerate(PHASES):
            if name not in first_hold and g.get(0, PHASE_COLS[k] + 1) == S["C11"]:
                first_hold[name] = t
    return first_hold


def main():
    fh_ok = run_4latch_chain(delete_read=False)
    order = sorted(fh_ok.keys(), key=lambda k: fh_ok[k])
    assert order == PHASES, f"SEQ4-0 order failed: {fh_ok}"
    print(f"SEQ4-0 wired 4-latch order: {[(p, fh_ok[p]) for p in PHASES]}  ok")

    fh_brk = run_4latch_chain(delete_read=True)
    assert fh_brk == {}, f"SEQ4-1 delete READ failed: {fh_brk}"
    print(f"SEQ4-1 delete READ latch: {fh_brk} (downstream never fires)  ok")
    print("GATE SEQUENCER-4PHASE: PASS (2 of 2)")


if __name__ == "__main__":
    main()
