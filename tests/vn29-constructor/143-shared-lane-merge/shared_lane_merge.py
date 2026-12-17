#!/usr/bin/env python3
"""SHARED-LANE-MERGE: 10 GROW_CODE entries driving shared lane inputs -> 0 diff_cells, 0 crosstalk."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    "/home/akarta/Projects/0.WiP/Where Von Neumann Stopped, A Visit Flips the Cell",
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "cu"))
import cu4_repro_small as cu4
import vn29

S = {v: k for k, v in vn29.NAMES.items()}
ENTRIES = list(cu4.GROW_CODE.keys())


def build_shared_merge(only_entry=None):
    g = vn29.Grid()
    # 5 shared lane collector rows at r = 0, 2, 4, 6, 8 (cols 0..len(ENTRIES)*3)
    max_c = len(ENTRIES) * 3 + 2
    for b in range(5):
        for c in range(max_c):
            g.set(2 * b, c, S["T000"])

    # 10 entry columns at c = 3*idx + 1, drops at row 2*b - 1 (T030)
    drops = 0
    for idx, name in enumerate(ENTRIES):
        if only_entry is not None and name != only_entry:
            continue
        col = 3 * idx + 1
        code = cu4.GROW_CODE[name]
        for b, bit in enumerate(code):
            if bit == "1":
                g.set(2 * b - 1, col, S["T030"])
                drops += 1
    return g, drops, max_c


def run_entry(name, only_self=False):
    g, drops, max_c = build_shared_merge(only_entry=name if only_self else None)
    idx = ENTRIES.index(name)
    col = 3 * idx + 1
    code = cu4.GROW_CODE[name]
    for b, bit in enumerate(code):
        if bit == "1":
            g.set(2 * b - 1, col, S["T031"])

    snaps = []
    for _ in range(15):
        g.step()
        snaps.append({(2 * b, max_c - 1): g.get(2 * b, max_c - 1) for b in range(5)})
    return snaps, drops


def main():
    _, total_drops, _ = build_shared_merge()
    total_diff = 0
    for name in ENTRIES:
        s_all, _ = run_entry(name, only_self=False)
        s_one, _ = run_entry(name, only_self=True)
        diff = sum(1 for a, b in zip(s_all, s_one) if a != b)
        total_diff += diff
        assert diff == 0, f"SLM-0 {name}: diff={diff}"
    print(f"SLM-0 10/10 entries ({total_drops} drops): total_diff={total_diff} cells  ok")
    print("GATE SHARED-LANE-MERGE: PASS (1 of 1)")


if __name__ == "__main__":
    main()
