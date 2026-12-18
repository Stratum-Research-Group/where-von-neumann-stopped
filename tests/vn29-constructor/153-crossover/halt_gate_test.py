#!/usr/bin/env python3
"""HALT-GATE-TEST: PP(1) Stop -> 19-pulse tail -> genuine quiescence, plus stall negative control."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    "/home/akarta/Projects/0.WiP/Where Von Neumann Stopped, A Visit Flips the Cell",
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "cu"))
sys.path.insert(1, os.path.join(REPO, "tests", "vn29-constructor", "07-clock-sizing-and-boundary"))
import cu4_repro_small as cu4
import vn29
import pp1


def count_excited(ag):
    return sum(1 for pos in ag.cells if pp1.excited(ag.get(*pos)))


def run_pp1_halt(issue_stop=True):
    cells = pp1.build(0)
    # Start PP(1) at (2, -1)=O_R -> (2, 0), Stop port at (0, -1)=O_R -> (0, 0)
    cells[(2, -1)] = vn29.T(0, vn29.DIR_RIGHT, 1)
    cells[(0, -1)] = vn29.T(0, vn29.DIR_RIGHT, 0)
    ag = cu4.ActiveGrid(cells)

    stop_t = 60
    tail_pulses = 0
    quiet_t = None
    for t in range(1, 140):
        if issue_stop and t == stop_t:
            ag.set(0, -1, vn29.T(0, vn29.DIR_RIGHT, 1))
        ag.step()
        if t >= stop_t and pp1.excited(ag.get(2, 13)):
            tail_pulses += 1
        if t > stop_t + 5 and quiet_t is None and count_excited(ag) == 0:
            quiet_t = t
    return tail_pulses, quiet_t, count_excited(ag)


def main():
    # 1. Intact halt: Stop issued -> 19-pulse tail -> genuine quiescence (0 excited cells)
    tail, quiet_t, rem = run_pp1_halt(issue_stop=True)
    print(f"HALT-1 intact: tail_pulses={tail}, quiet_at={quiet_t}, final_excited={rem}")
    assert tail > 0 and quiet_t is not None and rem == 0, "HALT-1 failed to reach genuine quiescence"

    # 2. Stall negative control: Stop never issued -> PP(1) keeps ringing, halt never fires
    tail_s, quiet_s, rem_s = run_pp1_halt(issue_stop=False)
    print(f"HALT-2 stall : tail_pulses={tail_s}, quiet_at={quiet_s}, final_excited={rem_s}")
    assert quiet_s is None and rem_s > 0, "HALT-2 failed: stalled machine declared halt"
    print("GATE HALT: PASS (2 of 2)")


if __name__ == "__main__":
    main()
