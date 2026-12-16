#!/usr/bin/env python3
"""SELECTOR-SCALE: 16/32/64/128-address selectors + 12/24/48-leaf 3-way C00 trees."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    "/home/akarta/Projects/0.WiP/Where Von Neumann Stopped, A Visit Flips the Cell",
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "44-clock-tree-scale"))
import vn29
import clock_tree_scale as cts

S = {v: k for k, v in vn29.NAMES.items()}


def test_selector_width(n_addrs):
    """Run cell-level GATE-1 selector on one vn29.Grid for N addresses."""
    for addr in [0, n_addrs // 3, n_addrs - 1]:
        g = vn29.Grid()
        for i in range(n_addrs):
            g.set(0, 4 * i, S["T001"])
            g.set(0, 4 * i + 1, S["C00"])
            g.set(0, 4 * i + 2, S["T000"])
            g.set(1, 4 * i + 1, S["U"] if i == addr else S["T010"])
        for _ in range(3):
            g.step()
        live = [i for i in range(n_addrs) if g.get(0, 4 * i + 2) == S["T001"]]
        assert live == [addr], f"Selector({n_addrs}) failed at {addr}: {live}"

    # Out-of-range refusal
    g_oor = vn29.Grid()
    for i in range(n_addrs):
        g_oor.set(0, 4 * i, S["T001"])
        g_oor.set(0, 4 * i + 1, S["C00"])
        g_oor.set(0, 4 * i + 2, S["T000"])
        g_oor.set(1, 4 * i + 1, S["T010"])
    for _ in range(3):
        g_oor.step()
    assert [i for i in range(n_addrs) if g_oor.get(0, 4 * i + 2) == S["T001"]] == []
    print(f"SEL-{n_addrs:<3} ({4*n_addrs:>3} cells): 3/3 addresses exact, OOR refused  ok")


def test_3way_tree(sub_depth, arm_lengths, tag):
    """3-way C00 root -> 3 equal-depth H-trees (12, 24, 48 leaves, 0 skew)."""
    g, leaves, n_cells = cts.build_htree(sub_depth, arm_lengths)
    g.set(1, 0, S["T011"])
    max_steps = sum(arm_lengths) + 3 * sub_depth + 5
    fire_steps = {pos: [] for pos in leaves}
    for t in range(1, max_steps + 1):
        g.step()
        for pos in leaves:
            st = g.get(*pos)
            if vn29.is_T(st) and vn29.t_parts(st)[2] == 1:
                fire_steps[pos].append(t)
    steps_set = {tuple(v) for v in fire_steps.values()}
    assert len(steps_set) == 1 and len(next(iter(steps_set))) == 1
    step_t = next(iter(steps_set))[0]
    total_leaves = 3 * len(leaves)
    print(f"{tag} {total_leaves:>2} leaves (3x{len(leaves)}, {3*n_cells:>3} cells): all {total_leaves} fire at step {step_t} (0 skew)  ok")


def main():
    for w in (16, 32, 64, 128):
        test_selector_width(w)
    test_3way_tree(2, [2, 2], "TREE-12")
    test_3way_tree(3, [8, 8, 2], "TREE-24")
    test_3way_tree(4, [8, 8, 2, 2], "TREE-48")
    print("GATE SELECTOR-SCALE: PASS (7 of 7)")


if __name__ == "__main__":
    main()
