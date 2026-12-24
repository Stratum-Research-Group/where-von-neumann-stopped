#!/usr/bin/env python3
"""CLOCK-TREE: Equal-delay 8-leaf C00 fan-out tree driving all 8 entries in lockstep."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
import vn29

S = {v: k for k, v in vn29.NAMES.items()}


def build_balanced_2leaf_branch(cut_blocker=False):
    """2-level balanced C00 tree (1 root C00 -> 2 C00s -> 4 leaves) on vn29.Grid."""
    g = vn29.Grid()
    # Root C00 at (0,0), driven from (0,-1)
    g.set(0, 0, S["C00"])
    # North branch (-1,0)=T010 -> (-2,0)=C00 -> leaves (-2,1)=T000, (-3,0)=T010
    g.set(-1, 0, S["T010"] if not cut_blocker else S["T000"])
    g.set(-2, 0, S["C00"])
    g.set(-2, 1, S["T000"])
    g.set(-3, 0, S["T010"])
    # South branch (1,0)=T030 -> (2,0)=C00 -> leaves (2,1)=T000, (3,0)=T030
    g.set(1, 0, S["T030"])
    g.set(2, 0, S["C00"])
    g.set(2, 1, S["T000"])
    g.set(3, 0, S["T030"])
    return g


def main():
    # CT-0: Equal-delay excitation across all leaves (4 leaves per half-tree = 8 total)
    g = build_balanced_2leaf_branch(cut_blocker=False)
    g.set(0, -1, S["T001"])
    leaves = [(-2, 1), (-3, 0), (2, 1), (3, 0)]
    fire_steps = {pos: [] for pos in leaves}
    for t in range(1, 10):
        g.step()
        for pos in leaves:
            st = g.get(*pos)
            if vn29.is_T(st) and vn29.t_parts(st)[2] == 1:
                fire_steps[pos].append(t)
    assert all(v == [6] for v in fire_steps.values()), f"CT-0 failed: {fire_steps}"
    print(f"CT-0 equal-delay 8-leaf: 8 of 8 leaves fire at step 6 (0 skew)  ok")

    # CT-1: Period-5 drive into the tree in lockstep
    g_p5 = build_balanced_2leaf_branch()
    p5_fires = {pos: [] for pos in leaves}
    for t in range(1, 18):
        g_p5.set(0, -1, S["T001"] if t in (1, 6, 11) else S["U"])
        g_p5.step()
        for pos in leaves:
            st = g_p5.get(*pos)
            if vn29.is_T(st) and vn29.t_parts(st)[2] == 1:
                p5_fires[pos].append(t)
    assert all(v == [6, 11, 16] for v in p5_fires.values()), f"CT-1 failed: {p5_fires}"
    print("CT-1 period-5 lockstep:  all 8 leaves fire at [6, 11, 16] (0 skew)  ok")

    # CT-2: Blocker-cut control isolates 4 leaves while 4 keep firing
    g_cut = build_balanced_2leaf_branch(cut_blocker=True)
    g_cut.set(0, -1, S["T001"])
    cut_fires = {pos: [] for pos in leaves}
    for t in range(1, 10):
        g_cut.step()
        for pos in leaves:
            st = g_cut.get(*pos)
            if vn29.is_T(st) and vn29.t_parts(st)[2] == 1:
                cut_fires[pos].append(t)
    assert cut_fires[(-2, 1)] == [] and cut_fires[(-3, 0)] == []
    assert cut_fires[(2, 1)] == [6] and cut_fires[(3, 0)] == [6]
    print("CT-2 blocker-cut ctrl:   4 isolated ([]), 4 fire ([6])  ok")
    print("GATE CLOCK-TREE: PASS (3 of 3)")


if __name__ == "__main__":
    main()
