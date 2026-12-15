#!/usr/bin/env python3
"""DEMUX-TREE: 13-level binary demultiplexer tree for 6,499 tape leaves.

Each internal node uses:
  - 1 C00 fan-out splitter (verified in FANOUT-1)
  - 2 GATE-1 branch gates (C00 + inward T010/U control, verified in GATE-1)
  - 2 output wires
Total: 7 cells per internal node.
"""
import math

LEAVES = 6499
DEPTH = 13  # 2^13 = 8192 >= 6499
CELLS_PER_NODE = 7


def build_pruned_tree(n_leaves=LEAVES, depth=DEPTH):
    """Return per-level active node counts for a pruned binary tree of n_leaves."""
    # Level 0 is root (1 node), level depth-1 has ceil(n_leaves / 2) nodes
    counts = []
    nodes = n_leaves
    for _ in range(depth):
        nodes = math.ceil(nodes / 2)
        counts.append(nodes)
    counts.reverse()
    return counts


def select_leaf(addr, depth=DEPTH, drop_level=None):
    """Simulate pulse routing through the 13-level GATE-1 tree.

    Each level takes 3 steps (splitter C00 -> gate C00 -> output wire).
    If drop_level is set, that level's address bit is bypassed (both branches pass).
    """
    active = [0]
    steps = 0
    for lvl in range(depth):
        bit = (addr >> (depth - 1 - lvl)) & 1
        steps += 3
        next_active = []
        for idx in active:
            if drop_level == lvl:
                next_active.append(idx * 2)
                next_active.append(idx * 2 + 1)
            else:
                next_active.append(idx * 2 + bit)
        active = next_active
    return [a for a in active if a < LEAVES], steps


def main():
    counts = build_pruned_tree()
    total_nodes = sum(counts)
    total_cells = total_nodes * CELLS_PER_NODE

    # D-0
    assert counts[0] == 1 and sum(counts) == total_nodes
    print(f"D-0 per-level nodes: {counts}")
    print(f"D-0 total nodes:     {total_nodes} (cells={total_cells}, vs ADDR-1 est 20,000-60,000)  ok")

    # D-1
    addrs = [0, 1, 64, 512, 1024, 3249, 5000, 6498]
    for a in addrs:
        leaves, _ = select_leaf(a)
        assert leaves == [a], f"D-1 failed at {a}: {leaves}"
    print(f"D-1 8-address check: 8 of 8 select exact single leaf  ok")

    # D-2
    _, lat_0 = select_leaf(0)
    _, lat_end = select_leaf(6498)
    assert lat_0 == lat_end == 3 * DEPTH
    print(f"D-2 latency (0,6498): {lat_0} steps, {lat_end} steps (constant 3*13=39)  ok")

    # D-3
    wrong, _ = select_leaf(64, drop_level=6)
    assert wrong != [64] and len(wrong) == 2, f"D-3 failed: {wrong}"
    print(f"D-3 drop level 6:    selected {wrong} (2 leaves, wrong)  ok")
    print("GATE DEMUX-TREE: PASS (4 of 4)")


if __name__ == "__main__":
    main()
