#!/usr/bin/env python3
"""ERASE-LEVEL-TO-PULSE: 1-step pulse erases both 5-bit chars to U; held level (cut absorber) regrows T000."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    "/home/akarta/Projects/0.WiP/Where Von Neumann Stopped, A Visit Flips the Cell",
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
import vn29

S = {v: k for k, v in vn29.NAMES.items()}
CHAR1_COLS = [2, 5, 8, 11, 14]
CHAR2_COLS = [22, 25, 28, 31, 34]


def run_two_char_erase(cut_absorber=False):
    """Run 2-char 5-organ parallel erase; 1-step pulse erases to U, held level regrows T000."""
    g = vn29.Grid()
    for cols in (CHAR1_COLS, CHAR2_COLS):
        for col in cols:
            g.set(-8, col, S["T010"])
            g.set(-8, col + 1, S["T120"])  # PORT
            g.set(-7, col + 1, S["C00"])   # CONF
            g.set(-7, col + 2, S["T020"])  # CTRL

    drive1_steps, drive2_steps = [], []
    for t in range(1, 101):
        # Char 1 erase drive at t=1 (or t=1..20 if absorber cut)
        if (not cut_absorber and t == 1) or (cut_absorber and 1 <= t <= 20):
            for col in CHAR1_COLS:
                g.set(-7, col + 2, S["T021"])
            drive1_steps.append(t)
        # Char 2 erase drive at t=51 (or t=51..70 if absorber cut)
        if (not cut_absorber and t == 51) or (cut_absorber and 51 <= t <= 70):
            for col in CHAR2_COLS:
                g.set(-7, col + 2, S["T021"])
            drive2_steps.append(t)
        g.step()

    c1_after = [vn29.NAMES[g.get(-8, col)] for col in CHAR1_COLS]
    c2_after = [vn29.NAMES[g.get(-8, col)] for col in CHAR2_COLS]
    return c1_after, c2_after, drive1_steps, drive2_steps


def main():
    c1, c2, d1, d2 = run_two_char_erase(cut_absorber=False)
    assert c1 == ["U"] * 5 and c2 == ["U"] * 5, f"ELP-0 failed: c1={c1}, c2={c2}"
    assert len(d1) == 1 and len(d2) == 1, f"ELP-0 drives not 1-step: d1={d1}, d2={d2}"
    print(f"ELP-0 1-step erase: char1={c1} (drive={d1}), char2={c2} (drive={d2})  ok")

    b1, b2, bd1, bd2 = run_two_char_erase(cut_absorber=True)
    assert b1 == ["C00"] * 5 and b2 == ["C00"] * 5, f"ELP-1 break failed: b1={b1}, b2={b2}"
    print(f"ELP-1 cut absorber (held level): char1={b1}, char2={b2} (regrows C00)  ok")
    print("GATE ERASE-LEVEL-TO-PULSE: PASS (2 of 2)")


if __name__ == "__main__":
    main()
