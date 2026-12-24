#!/usr/bin/env python3
"""LANE-MERGE-20-SEQS: 20 sequences (2 ops x 10 GROW_CODE) on 17 shared lanes -> 0 diff, 0 crosstalk."""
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
OPS = [("h_ret", "110000110101"), ("v_ret", "1100011")]
ENTRIES = [(op_name, pref, ch, pref + cu4.GROW_CODE[ch])
           for op_name, pref in OPS for ch in cu4.GROW_CODE.keys()]


def build_lane_merge_20(only_idx=None):
    g = vn29.Grid()
    max_c = len(ENTRIES) * 3 + 2
    for b in range(17):
        for c in range(max_c):
            g.set(2 * b, c, S["T000"])
    drops = 0
    for idx, (_, _, _, seq) in enumerate(ENTRIES):
        if only_idx is not None and idx != only_idx:
            continue
        col = 3 * idx + 1
        for b, bit in enumerate(seq):
            if bit == "1":
                g.set(2 * b - 1, col, S["T030"])
                drops += 1
    return g, drops, max_c


def run_seq(idx, only_self=False, cut_drop=None):
    g, drops, max_c = build_lane_merge_20(only_idx=idx if only_self else None)
    col = 3 * idx + 1
    seq = ENTRIES[idx][3]
    if cut_drop is not None:
        g.set(2 * cut_drop - 1, col, S["U"])
    for b, bit in enumerate(seq):
        if bit == "1" and b != cut_drop:
            g.set(2 * b - 1, col, S["T031"])

    snaps = []
    fired = [0] * 17
    other_col = 3 * ((idx + 1) % len(ENTRIES)) + 1
    crosstalk = False
    for _ in range(max_c + 5):
        g.step()
        snaps.append({(2 * b, max_c - 1): g.get(2 * b, max_c - 1) for b in range(17)})
        for b in range(17):
            if g.get(2 * b, max_c - 1) == S["T001"]:
                fired[b] = 1
            if g.get(2 * b - 1, other_col) == S["T031"]:
                crosstalk = True
    return snaps, drops, "".join(str(x) for x in fired[:len(seq)]), crosstalk


def main():
    _, total_drops, _ = build_lane_merge_20()
    total_diff = 0
    for idx, (op_name, _, ch, seq) in enumerate(ENTRIES):
        s_all, _, pat, cross = run_seq(idx, only_self=False)
        s_one, _, _, _ = run_seq(idx, only_self=True)
        diff = sum(1 for a, b in zip(s_all, s_one) if a != b)
        total_diff += diff
        assert diff == 0, f"C20-0 {op_name}+{ch}: diff={diff}"
        assert pat == seq, f"C20-0 {op_name}+{ch}: {pat} != {seq}"
        assert not cross, f"C20-2 {op_name}+{ch}: crosstalk"
    print(f"C20-0 20/20 sequences ({total_drops} drops, 17 lanes): exact match, total_diff={total_diff}  ok")

    t020_idx = next(i for i, (op, _, ch, _) in enumerate(ENTRIES) if op == "h_ret" and ch == "T020")
    _, _, cut_pat, _ = run_seq(t020_idx, cut_drop=15)
    assert cut_pat == "1100001101011000", f"C20-1 {cut_pat}"
    print("C20-1 cut drop b=15 on h_ret+T020 -> 1100001101011000 (lost only bit 15)  ok")
    print("C20-2 0 crosstalk across all 20 sequences  ok")
    print("GATE CHANNEL-20-SEQS: PASS (3 of 3)")


if __name__ == "__main__":
    main()
