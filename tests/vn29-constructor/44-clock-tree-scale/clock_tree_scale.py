#!/usr/bin/env python3
"""CLOCK-TREE-SCALE: Single connected 2D H-tree at 16, 32, and 64 leaves on one vn29.Grid."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    "/home/akarta/Projects/0.WiP/Where Von Neumann Stopped, A Visit Flips the Cell",
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
import vn29

S = {v: k for k, v in vn29.NAMES.items()}


def build_htree(depth, arm_lengths):
    """Build a single connected 2D H-tree of `2^depth` leaves on one vn29.Grid."""
    g = vn29.Grid()
    placed = set()
    leaves = []

    def place_cell(r, c, st_name):
        assert (r, c) not in placed, f"Collision at {(r, c)}"
        placed.add((r, c))
        g.set(r, c, S[st_name])

    def rec(r, c, lvl, leaf_dir="T000"):
        if lvl == depth:
            leaves.append((r, c, leaf_dir))
            return
        place_cell(r, c, "C00")
        L = arm_lengths[lvl]
        if lvl % 2 == 0:
            # Horizontal split: E (+c) and W (-c)
            for k in range(1, L + 1):
                place_cell(r, c + k, "T000")
                place_cell(r, c - k, "T020")
            rec(r, c + L + 1, lvl + 1, "T000")
            rec(r, c - L - 1, lvl + 1, "T020")
        else:
            # Vertical split: N (-r) and S (+r)
            for k in range(1, L + 1):
                place_cell(r - k, c, "T010")
                place_cell(r + k, c, "T030")
            rec(r - L - 1, c, lvl + 1, "T010")
            rec(r + L + 1, c, lvl + 1, "T030")

    rec(0, 0, 0)
    final_leaves = []
    for r, c, ldir in leaves:
        place_cell(r, c, ldir)
        final_leaves.append((r, c))
    return g, final_leaves, len(placed)


def test_htree(depth, arm_lengths, tag):
    g, leaves, n_cells = build_htree(depth, arm_lengths)
    # Drive root (0,0) from south (1,0) = T011 (since (0,-1) is used by W branch)
    # Actually, (1,0) is free when lvl 0 is horizontal!
    g.set(1, 0, S["T011"])
    max_steps = sum(arm_lengths) + 3 * depth + 5
    fire_steps = {pos: [] for pos in leaves}
    for t in range(1, max_steps + 1):
        g.step()
        for pos in leaves:
            st = g.get(*pos)
            if vn29.is_T(st) and vn29.t_parts(st)[2] == 1:
                fire_steps[pos].append(t)
    steps_set = {tuple(v) for v in fire_steps.values()}
    assert len(steps_set) == 1 and len(next(iter(steps_set))) == 1, f"{tag} skew: {steps_set}"
    step_t = next(iter(steps_set))[0]
    print(f"{tag} {len(leaves):>2} leaves (single Grid, {n_cells:>4} cells): all {len(leaves)} fire at step {step_t} (0 skew)  ok")


def main():
    test_htree(4, [8, 8, 2, 2], "CTS-16")
    test_htree(5, [16, 16, 4, 4, 1], "CTS-32")
    test_htree(6, [32, 32, 8, 8, 2, 2], "CTS-64")
    print("GATE CLOCK-TREE-SCALE: PASS (3 of 3)")


if __name__ == "__main__":
    main()
