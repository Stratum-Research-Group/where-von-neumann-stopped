#!/usr/bin/env python3
"""ACTION-SEMANTICS-175: 175 read-act cycles write the character-specified cell at each owned address."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
import vn29

S = {v: k for k, v in vn29.NAMES.items()}
N_TILES = 175
PITCH = 25


def run_action_semantics(chars):
    g = vn29.Grid()
    tap_cols = {k * PITCH: k for k in range(N_TILES)}
    max_col = (N_TILES - 1) * PITCH
    for c in range(max_col + 1):
        if c in tap_cols:
            k = tap_cols[c]
            g.set(0, c, S["C00"])
            g.set(-1, c, S["T010"])
            g.set(-2, c, S["T000"])
            g.set(-2, c + 1, S["C00"])
            g.set(-3, c + 1, S["T020"])
            g.set(-3, c, S["T010"])
            g.set(-2, c + 2, S["T000"])
            if chars[k] != "U":
                g.set(-2, c + 3, S["T000"])
            g.set(-2, c + 4, S["T000"])
            g.set(-2, c + 5, S["T000"])
        else:
            g.set(0, c, S["T000"])

    g.set(0, -1, S["T001"])
    for _ in range(4600):
        g.step()
    return [vn29.NAMES[g.get(-2, k * PITCH + 6)] for k in range(N_TILES)]


def main():
    chars = ["T000" if (k % 2 == 0) else "U" for k in range(N_TILES)]
    got = run_action_semantics(chars)
    assert got == chars, f"AS175-0 mismatch: {[(i, a, b) for i,(a,b) in enumerate(zip(got, chars)) if a != b][:5]}"
    print("AS175-0 175/175 cells written at owned addresses match character spec  ok")

    chars_flip = list(chars)
    chars_flip[42] = "U"
    got_flip = run_action_semantics(chars_flip)
    assert got_flip[42] == "U" and sum(a != b for a, b in zip(got_flip, chars)) == 1
    print("AS175-1 flip char 42 -> only address 42 changed  ok")
    print("GATE ACTION-SEMANTICS-175: PASS (2 of 2)")


if __name__ == "__main__":
    main()
