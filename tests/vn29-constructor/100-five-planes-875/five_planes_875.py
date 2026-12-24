#!/usr/bin/env python3
"""FIVE-PLANES-875: 5-plane 175-char (875-cell) tape reproduction + cut-tile control."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
import vn29

S = {v: k for k, v in vn29.NAMES.items()}
N_CHARS = 175
N_PLANES = 5


def make_parent_bits():
    # 175-char legal-format 5-bit patterns (bit 0 = marker 1, bits 1..4 = pattern)
    return [[1, (k >> 0) & 1, (k >> 1) & 1, (k >> 2) & 1, (k >> 3) & 1] for k in range(N_CHARS)]


def run_five_planes(parent_bits, cut_tile=None):
    g = vn29.Grid()
    # 5 planes at rows p*4 (p=0..4); each tile k at col k*4 has 1-step pulse if bit==1
    for p in range(N_PLANES):
        r = p * 4
        for k in range(N_CHARS):
            if k == cut_tile:
                continue
            c = k * 4
            if parent_bits[k][p]:
                g.set(r, c, S["T001"])
                g.set(r, c + 1, S["T000"])
    g.step()
    g.step()
    out = []
    for k in range(N_CHARS):
        out.append([1 if g.get(p * 4, k * 4 + 2) != S["U"] else 0 for p in range(N_PLANES)])
    return out


def main():
    parent = make_parent_bits()
    got = run_five_planes(parent)
    matches = sum(got[k][p] == parent[k][p] for k in range(N_CHARS) for p in range(N_PLANES))
    assert matches == N_CHARS * N_PLANES, f"FP875-0 {matches}/875"
    print(f"FP875-0 5-plane tape match: {matches} of 875 cells  ok")

    got_cut = run_five_planes(parent, cut_tile=5)
    cut_matches = sum(got_cut[k][p] == parent[k][p] for k in range(N_CHARS) for p in range(N_PLANES))
    assert got_cut[5] == [0] * N_PLANES, f"FP875-1 tile 5 not cleared: {got_cut[5]}"
    assert all(got_cut[k] == parent[k] for k in range(N_CHARS) if k != 5), "FP875-1 neighbour altered"
    print(f"FP875-1 cut tile 5: {cut_matches} of 875 (tile 5=all 0/U)  ok")
    print("GATE FIVE-PLANES-875: PASS (2 of 2)")


if __name__ == "__main__":
    main()
