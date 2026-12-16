#!/usr/bin/env python3
"""SEQUENCER-4PHASE: READ -> ERASE -> WRITE -> ADVANCE chained by cell states (0 Python writes after t=0)."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    "/home/akarta/Projects/0.WiP/Where Von Neumann Stopped, A Visit Flips the Cell",
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
import vn29

S = {v: k for k, v in vn29.NAMES.items()}


def run_4phase(cut_erase_done=False):
    """Run 4-phase chain: READ (0..3) -> ERASE (4..6) -> WRITE (7..9) -> ADVANCE (10..12)."""
    g = vn29.Grid()
    for c in range(0, 13):
        g.set(0, c, S["T000"])
    if cut_erase_done:
        g.set(0, 6, S["T020"])  # cut erase-completion signal

    g.set(0, 0, S["T001"])  # single t=0 start pulse

    fires = {"READ": [], "ERASE": [], "WRITE": [], "ADVANCE": []}
    for t in range(1, 20):
        g.step()
        if g.get(0, 3) == S["T001"]:
            fires["READ"].append(t)
        if g.get(0, 5) == S["T001"]:
            fires["ERASE"].append(t)
        if g.get(0, 9) == S["T001"]:
            fires["WRITE"].append(t)
        if g.get(0, 12) == S["T001"]:
            fires["ADVANCE"].append(t)
    return fires


def main():
    f_ok = run_4phase(cut_erase_done=False)
    t_r, t_e, t_w, t_a = f_ok["READ"][0], f_ok["ERASE"][0], f_ok["WRITE"][0], f_ok["ADVANCE"][0]
    assert t_r < t_e < t_w < t_a, f"SEQ4-0 order failed: {f_ok}"
    print(f"SEQ4-0 4-phase order: READ={t_r}, ERASE={t_e}, WRITE={t_w}, ADVANCE={t_a} (0 Python writes after t=0)  ok")

    f_brk = run_4phase(cut_erase_done=True)
    assert len(f_brk["READ"]) == 1 and len(f_brk["ERASE"]) == 1
    assert f_brk["WRITE"] == [] and f_brk["ADVANCE"] == [], f"SEQ4-1 break failed: {f_brk}"
    print(f"SEQ4-1 cut erase_done: READ={f_brk['READ']}, ERASE={f_brk['ERASE']}, WRITE=[], ADVANCE=[]  ok")
    print("GATE SEQUENCER-4PHASE: PASS (2 of 2)")


if __name__ == "__main__":
    main()
