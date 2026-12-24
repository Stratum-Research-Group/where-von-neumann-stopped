#!/usr/bin/env python3
"""RECOVERY-PULSE: cell-driven class-1 (T121) pulse at (-5, 3) ends lockup while register holds."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
import vn29

S = {v: k for k, v in vn29.NAMES.items()}


def run_recovery(cut_chain=False, delay=10, steps=25):
    """Drive T120 at (-5, 4) via a `delay`-cell T120 chain -> fires T121 into (-5, 3)=T000."""
    g = vn29.Grid()
    # Target rail cell (-5, 3) = T000 (lockup loop cell)
    g.set(-5, 3, S["T000"])
    # 2x2 register in HOLD at (-3..-2, 2..3) (displaced below row -5)
    for (r, c), st in {(-3, 2): "T001", (-3, 3): "C11", (-2, 3): "T021", (-2, 2): "T011"}.items():
        g.set(r, c, S[st])
    # Special T120 chain at (-5, 4 .. 4+delay-1) pointing west toward (-5, 3)
    for d in range(delay):
        g.set(-5, 4 + d, S["T120"])
    if cut_chain:
        g.set(-5, 4 + delay // 2, S["T100"])  # blocker pointing east away from (-5, 3)

    for t in range(1, steps + 1):
        g.set(-5, 4 + delay, S["T121"] if t == 1 else S["U"])
        g.step()

    target = vn29.NAMES[g.get(-5, 3)]
    reg = tuple(vn29.NAMES[g.get(r, c)] for r, c in [(-3, 2), (-3, 3), (-2, 3), (-2, 2)])
    return target, reg


def main():
    t_ok, r_ok = run_recovery(cut_chain=False)
    assert t_ok == "U" and r_ok == ("T001", "C11", "T021", "T011"), f"RP-0 failed: {t_ok}, {r_ok}"
    print(f"RP-0 intact recovery chain: (-5,3)->{t_ok}, reg={r_ok} (still HOLD)  ok")

    t_cut, r_cut = run_recovery(cut_chain=True)
    assert t_cut == "T000" and r_cut == ("T001", "C11", "T021", "T011"), f"RP-1 failed: {t_cut}, {r_cut}"
    print(f"RP-1 cut recovery chain:    (-5,3)->{t_cut} (unbroken), reg={r_cut}  ok")
    print("GATE RECOVERY-PULSE: PASS (2 of 2)")


if __name__ == "__main__":
    main()
