#!/usr/bin/env python3
"""BUS-READOUT-175: 0 planted T001s, 1 root pulse -> 175/175 addressed tape readouts + shift control."""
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


def run_readout_175(tape):
    g = vn29.Grid()
    tap_cols = {k * PITCH: k for k in range(N_TILES)}
    max_col = (N_TILES - 1) * PITCH
    for c in range(max_col + 1):
        if c in tap_cols:
            k = tap_cols[c]
            g.set(0, c, S["C00"])
            g.set(-1, c, S["T010"])
            # Quiescent 5-cell latch
            g.set(-2, c, S["T000"])
            g.set(-2, c + 1, S["C00"])
            g.set(-3, c + 1, S["T020"])
            g.set(-3, c, S["T010"])
            g.set(-2, c + 2, S["T000"])
            # Tape bit at (-2, c + 3): T000 if tape[k]==1 else U
            if tape[k]:
                g.set(-2, c + 3, S["T000"])
        else:
            g.set(0, c, S["T000"])

    assert all(v != S["T001"] for v in g.cells.values()), "planted T001 found"
    g.set(0, -1, S["T001"])  # single root pulse

    readout_pos = [(-2, k * PITCH + 3) for k in range(N_TILES)]
    seen = [0] * N_TILES
    t001 = S["T001"]
    for _ in range(4600):
        g.step()
        for k, pos in enumerate(readout_pos):
            if g.get(*pos) == t001:
                seen[k] = 1
    return seen


def main():
    tape = [1 if (k % 3 != 0) else 0 for k in range(N_TILES)]
    got = run_readout_175(tape)
    matches = sum(g == t for g, t in zip(got, tape))
    assert matches == N_TILES, f"BR175-0 {matches}/175"
    print(f"BR175-0 1 root pulse -> 175/175 addressed readouts match tape  ok")

    shifted = tape[1:] + tape[:1]
    got_shifted = run_readout_175(shifted)
    shifted_matches = sum(g == t for g, t in zip(got_shifted, tape))
    assert shifted_matches < N_TILES, f"BR175-1 shifted tape still matched {shifted_matches}/175"
    print(f"BR175-1 shifted tape (+1 char) -> {shifted_matches}/175 (!= 175)  ok")
    print("GATE BUS-READOUT-175: PASS (2 of 2)")


if __name__ == "__main__":
    main()
