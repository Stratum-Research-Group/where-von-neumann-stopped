#!/usr/bin/env python3
"""ONE-CHAR-TRANSCRIBE: 1-char tape-read-driven transcription to T010/U on row -20."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
import vn29

S = {v: k for k, v in vn29.NAMES.items()}
DATA_COLS = [2, 5, 8, 11, 14]
PARENT_ROW = -8
OFFSPRING_ROW = -20


def run_one_char(parent_states, do_read=True):
    """Route parent (-8, col) north via (-9..-19, col)=T010 to offspring (-20, col)."""
    g = vn29.Grid()
    for i, col in enumerate(DATA_COLS):
        g.set(PARENT_ROW, col, S[parent_states[i]])
        for r in range(PARENT_ROW - 1, OFFSPRING_ROW, -1):
            g.set(r, col, S["T010"])

    # Read pulse at t=1 and t=5 (seq 0,0,0,1 -> grows T010 on (-20, col) when (-8, col)==T010)
    # Nothing touches OFFSPRING_ROW (-20) from Python.
    for t in range(1, 25):
        if do_read and t in (1, 5):
            for i, col in enumerate(DATA_COLS):
                if parent_states[i] == "T010":
                    g.set(PARENT_ROW, col, S["T011"])
        g.step()

    offspring = [vn29.NAMES[g.get(OFFSPRING_ROW, col)] for col in DATA_COLS]
    return offspring


def main():
    parent = ["T010", "T000", "T010", "T000", "T010"]
    off_ok = run_one_char(parent, do_read=True)
    expected = ["T010" if s == "T010" else "U" for s in parent]
    assert off_ok == expected, f"OCT-0 failed: {off_ok} != {expected}"
    print(f"OCT-0 per-column T010/U match: {off_ok} == {expected}  ok")

    off_break = run_one_char(parent, do_read=False)
    assert off_break == ["U"] * 5, f"OCT-1 break failed: {off_break}"
    print(f"OCT-1 no-read break:           {off_break} (all U)  ok")

    parent_b = ["T000", "T010", "T000", "T010", "T000"]
    off_b = run_one_char(parent_b, do_read=True)
    expected_b = ["T010" if s == "T010" else "U" for s in parent_b]
    diff_cols = [i for i in range(5) if off_ok[i] != off_b[i]]
    parent_diff_cols = [i for i in range(5) if parent[i] != parent_b[i]]
    assert off_b == expected_b and diff_cols == parent_diff_cols, f"OCT-2 failed: {off_b}, diff={diff_cols}"
    print(f"OCT-2 second char match:       {off_b} (diff cols={diff_cols})  ok")
    print("GATE ONE-CHAR-TRANSCRIBE: PASS (3 of 3)")


if __name__ == "__main__":
    main()
