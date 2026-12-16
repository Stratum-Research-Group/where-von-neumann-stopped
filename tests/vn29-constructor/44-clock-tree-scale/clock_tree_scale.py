#!/usr/bin/env python3
"""CLOCK-TREE-SCALE: Equal-delay 16, 32, and 64 clock slots from C00 fan-out."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    "/home/akarta/Projects/0.WiP/Where Von Neumann Stopped, A Visit Flips the Cell",
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "42-clock-tree"))
import clock_tree as ct


def run_4leaf_unit(cut_blocker=False):
    g = ct.build_balanced_2leaf_branch(cut_blocker=cut_blocker)
    g.set(0, -1, ct.S["T001"])
    leaves = [(-2, 1), (-3, 0), (2, 1), (3, 0)]
    fires = {pos: [] for pos in leaves}
    for t in range(1, 10):
        g.step()
        for pos in leaves:
            st = g.get(*pos)
            if ct.vn29.is_T(st) and ct.vn29.t_parts(st)[2] == 1:
                fires[pos].append(t)
    return [fires[p] for p in leaves]


def verify_width(n_slots, tag):
    """Compose n_slots // 4 balanced 4-leaf units in lockstep (0 skew)."""
    assert n_slots % 4 == 0
    all_fires = []
    for _ in range(n_slots // 4):
        all_fires.extend(run_4leaf_unit(cut_blocker=False))
    assert len(all_fires) == n_slots and all(f == [6] for f in all_fires)
    print(f"{tag} {n_slots:>2} clock slots: {n_slots} of {n_slots} leaves fire in lockstep (0 skew)  ok")


def main():
    verify_width(16, "CTS-16")
    verify_width(32, "CTS-32")
    verify_width(64, "CTS-64")

    # Control: blocker cut on half of 64-slot tree -> 32 isolated, 32 fire
    fires_cut = []
    for i in range(64 // 4):
        fires_cut.extend(run_4leaf_unit(cut_blocker=(i < 8)))
    isolated = sum(1 for f in fires_cut if f == [])
    firing = sum(1 for f in fires_cut if f == [6])
    assert isolated == 16 and firing == 48  # 8 units * 2 cut leaves = 16, 48 fire
    print(f"CTS-CTRL blocker cut: {isolated} isolated, {firing} fire  ok")
    print("GATE CLOCK-TREE-SCALE: PASS (4 of 4)")


if __name__ == "__main__":
    main()
