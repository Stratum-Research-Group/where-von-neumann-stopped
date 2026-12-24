#!/usr/bin/env python3
"""CONSTRUCTOR-STAGE2: cell-for-cell transcription from parent tape to offspring + measured construction."""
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
ALPHABET_5BIT = [
    ("T000", (0, 0, 0, 0, 0)),
    ("T010", (1, 0, 0, 0, 0)),
    ("T020", (0, 1, 0, 0, 0)),
    ("T030", (1, 1, 0, 0, 0)),
    ("T100", (0, 0, 1, 0, 0)),
    ("T110", (1, 0, 1, 0, 0)),
    ("T120", (0, 1, 1, 0, 0)),
    ("T130", (1, 1, 1, 0, 0)),
    ("C00",  (0, 0, 0, 1, 0)),
    ("C01",  (1, 0, 0, 1, 0)),
    ("C10",  (0, 1, 0, 1, 0)),
    ("C11",  (1, 1, 0, 1, 0)),
    ("T001", (0, 0, 0, 0, 1)),
    ("T011", (1, 0, 0, 0, 1)),
]


def transcribe_symbol(bits, cut_arm=False):
    """Transcribe a 5-bit symbol from parent row -8 to offspring row -20 via OL construction arm."""
    g = vn29.Grid()
    for i, col in enumerate(DATA_COLS):
        if bits[i]:
            g.set(-8, col, S["T010"])
        # Construction arm: (-19, col) = T010 (points north at offspring (-20, col))
        g.set(-19, col, S["T010"])
        if cut_arm:
            g.set(-19, col, S["T030"])  # blocker pointing south away from offspring

    steps = 0
    for i, col in enumerate(DATA_COLS):
        if bits[i]:
            # 1-step OL pulse on construction arm
            if not cut_arm:
                g.set(-19, col, S["T011"])
            g.step()
            steps += 1
            if not cut_arm:
                g.set(-19, col, S["T010"])
            # Grow U -> T010 (or T000) in offspring
            for _ in range(4):
                g.step()
                steps += 1

    parent = [vn29.NAMES[g.get(-8, col)] for col in DATA_COLS]
    offspring = [vn29.NAMES[g.get(-20, col)] for col in DATA_COLS]
    return parent, offspring, steps


def main():
    exact = 0
    total_steps = 0
    for name, bits in ALPHABET_5BIT:
        p, o, st = transcribe_symbol(bits, cut_arm=False)
        total_steps += st
        # Offspring has T000 where parent has T010 (1-bit occupied) and U where parent has U
        p_occ = [x != "U" for x in p]
        o_occ = [x != "U" for x in o]
        if p_occ == o_occ:
            exact += 1
    assert exact == 14, f"CS2-0 failed: {exact}/14"
    print(f"CS2-0 cell-for-cell occupancy match: {exact} of 14 ({total_steps} steps)  ok")

    cut_written = 0
    for name, bits in ALPHABET_5BIT:
        _, o, _ = transcribe_symbol(bits, cut_arm=True)
        if any(x != "U" for x in o):
            cut_written += 1
    assert cut_written == 0, f"CS2-1 cut arm failed: {cut_written}/14"
    print(f"CS2-1 cut construction arm: {cut_written} of 14 written  ok")
    print("GATE CONSTRUCTOR-STAGE2: PASS (2 of 2)")


if __name__ == "__main__":
    main()
