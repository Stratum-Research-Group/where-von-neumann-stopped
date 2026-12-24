#!/usr/bin/env python3
"""LOOP-175: 0 planted T001s, 1 root pulse -> 175 read-act cycles + char-88=0 control."""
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
PITCH = 26


def run_loop_175(tape):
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
            if tape[k]:
                g.set(-2, c + 3, S["T000"])
            g.set(-2, c + 4, S["T000"])
            g.set(-2, c + 5, S["T000"])  # arm O_PORT -> target at c+6
        else:
            g.set(0, c, S["T000"])

    assert all(v != S["T001"] for v in g.cells.values()), "planted T001 found"
    g.set(0, -1, S["T001"])  # single root pulse

    targets = [(-2, k * PITCH + 6) for k in range(N_TILES)]
    for _ in range(4800):
        g.step()
    return [1 if g.get(*pos) != S["U"] else 0 for pos in targets]


def main():
    tape_all = [1] * N_TILES
    got_all = run_loop_175(tape_all)
    assert sum(got_all) == N_TILES, f"L175-0 {sum(got_all)}/175"
    print(f"L175-0 1 root pulse -> {sum(got_all)}/175 read-act cycles  ok")

    tape_88 = [1] * N_TILES
    tape_88[88] = 0
    got_88 = run_loop_175(tape_88)
    assert sum(got_88) == 174 and got_88[88] == 0, f"L175-1 {sum(got_88)}/175, c88={got_88[88]}"
    print(f"L175-1 char 88=0 -> {sum(got_88)}/175 actions (char 88=U)  ok")
    print("GATE LOOP-175: PASS (2 of 2)")


if __name__ == "__main__":
    main()
