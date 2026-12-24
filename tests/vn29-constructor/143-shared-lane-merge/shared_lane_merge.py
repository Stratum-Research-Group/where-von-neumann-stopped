#!/usr/bin/env python3
"""SHARED-LANE-MERGE: 10 GROW_CODE entries driving shared lane inputs -> 0 diff_cells, 0 crosstalk."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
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


def run_entry(name, only_self=False, cut_drop=None):
    g, drops, max_c = build_shared_merge(only_entry=name if only_self else None)
    idx = ENTRIES.index(name)
    col = 3 * idx + 1
    code = cu4.GROW_CODE[name]
    if cut_drop is not None:
        g.set(2 * cut_drop - 1, col, S["U"])
    for b, bit in enumerate(code):
        if bit == "1" and b != cut_drop:
            g.set(2 * b - 1, col, S["T031"])

    snaps = []
    fired_lanes = [0] * 5
    other_idx = (idx + 1) % len(ENTRIES)
    other_col = 3 * other_idx + 1
    crosstalk = False
    for _ in range(max_c + 5):
        g.step()
        snaps.append({(2 * b, max_c - 1): g.get(2 * b, max_c - 1) for b in range(5)})
        for b in range(5):
            if g.get(2 * b, max_c - 1) == S["T001"]:
                fired_lanes[b] = 1
            if g.get(2 * b - 1, other_col) == S["T031"]:
                crosstalk = True
    return snaps, drops, "".join(str(x) for x in fired_lanes[:len(code)]), crosstalk


def main():
    _, total_drops, _ = build_shared_merge()
    total_diff = 0
    for name in ENTRIES:
        s_all, _, pattern, cross = run_entry(name, only_self=False)
        s_one, _, _, _ = run_entry(name, only_self=True)
        diff = sum(1 for a, b in zip(s_all, s_one) if a != b)
        total_diff += diff
        assert diff == 0, f"SLM-0 {name}: diff={diff}"
        assert pattern == cu4.GROW_CODE[name], f"SLM-0 {name}: {pattern} != {cu4.GROW_CODE[name]}"
        assert not cross, f"SLM-2 {name}: crosstalk detected"
    print(f"SLM-0 10/10 entries ({total_drops} drops): exact bit-for-bit match, total_diff={total_diff}  ok")

    _, _, cut_pat, _ = run_entry("T020", cut_drop=3)
    assert cut_pat == "1000", f"SLM-1 expected 1000, got {cut_pat}"
    print("SLM-1 cut drop b=3 on T020 -> 1000 (lost only bit 3)  ok")
    print("SLM-2 0 crosstalk across all 10 entries  ok")
    print("GATE SHARED-LANE-MERGE: PASS (3 of 3)")


if __name__ == "__main__":
    main()
