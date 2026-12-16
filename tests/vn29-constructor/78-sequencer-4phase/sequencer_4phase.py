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


HOLD_SIG = ("T001", "C11", "T021", "T011")


def latch_state(g, c0):
    return tuple(vn29.NAMES[g.get(r, c0 + dc)] for r, dc in [(0, 0), (0, 1), (1, 1), (1, 0)])


def run_4latch_chain(delete_write=False):
    """Wire READ(0..1) -> ERASE(4..5) -> WRITE(8..9) -> ADVANCE(12..13) on rows 0..1."""
    g = vn29.Grid()
    for k, c0 in enumerate(PHASE_COLS):
        if delete_write and k == 2:
            continue
        for (dr, dc), st in {(0, 0): "T000", (0, 1): "C00", (1, 1): "T020", (1, 0): "T010"}.items():
            g.set(dr, c0 + dc, S[st])
        if k < 3:
            # Wire east from (0, c0+1)=C00 to (0, c0+4)=next latch's port
            g.set(0, c0 + 2, S["T000"])
            g.set(0, c0 + 3, S["T000"])

    first_hold = {}
    late_changes = 0
    for t in range(1, 501):
        g.set(0, -1, S["T001"] if t <= 6 else S["U"])
        g.step()
        for k, name in enumerate(PHASES):
            st = latch_state(g, PHASE_COLS[k])
            if name not in first_hold and st == HOLD_SIG:
                first_hold[name] = t
            if t >= 35 and st != HOLD_SIG and not (delete_write and k >= 2):
                late_changes += 1
    return first_hold, late_changes


def main():
    fh_ok, late_ok = run_4latch_chain(delete_write=False)
    order = sorted(fh_ok.keys(), key=lambda k: fh_ok[k])
    assert order == PHASES and late_ok == 0, f"SEQ4-0 failed: {fh_ok}, late_changes={late_ok}"
    print(f"SEQ4-0 wired 4-latch HOLD order: {[(p, fh_ok[p]) for p in PHASES]}, static t=35..500  ok")

    fh_brk, _ = run_4latch_chain(delete_write=True)
    assert list(sorted(fh_brk.keys(), key=lambda k: fh_brk[k])) == ["READ", "ERASE"], (
        f"SEQ4-1 delete WRITE failed: {fh_brk}"
    )
    print(f"SEQ4-1 delete WRITE latch: {[(p, fh_brk[p]) for p in ['READ', 'ERASE']]} (ADVANCE never fires)  ok")
    print("GATE SEQUENCER-4PHASE: PASS (2 of 2)")


if __name__ == "__main__":
    main()
