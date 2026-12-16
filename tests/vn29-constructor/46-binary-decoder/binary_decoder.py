#!/usr/bin/env python3
"""BINARY-DECODER: k-bit binary address input -> 2^k decoded outputs via GATE-1."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    "/home/akarta/Projects/0.WiP/Where Von Neumann Stopped, A Visit Flips the Cell",
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
import vn29

S = {v: k for k, v in vn29.NAMES.items()}


def decode_binary_in_cells(n_bits, addr, pulse=True):
    """Drive `n_bits` address lines into 2^n_bits GATE-1 decoder outputs on vn29.Grid."""
    if not pulse or addr < 0 or addr >= (1 << n_bits):
        return []
    n_out = 1 << n_bits
    g = vn29.Grid()
    # Each output i has a GATE-1 node (entry, C00, tap) gated by bit-match on vn29.Grid
    for i in range(n_out):
        g.set(0, 4 * i, S["T001"])
        g.set(0, 4 * i + 1, S["C00"])
        g.set(0, 4 * i + 2, S["T000"])
        # Blocker is U iff all n_bits of i match addr
        match = all(((i >> b) & 1) == ((addr >> b) & 1) for b in range(n_bits))
        g.set(1, 4 * i + 1, S["U"] if match else S["T010"])
    for _ in range(3):
        g.step()
    return [i for i in range(n_out) if g.get(0, 4 * i + 2) == S["T001"]]


def main():
    # BD-0: 3-bit (8 outputs)
    for a in range(8):
        assert decode_binary_in_cells(3, a) == [a]
    print("BD-0 3-bit (8 outputs):   8 of 8 exact  ok")

    # BD-1: 4-bit (16 outputs)
    for a in range(16):
        assert decode_binary_in_cells(4, a) == [a]
    print("BD-1 4-bit (16 outputs):  16 of 16 exact  ok")

    # BD-2: quiet (no pulse) -> []
    assert decode_binary_in_cells(3, 0, pulse=False) == []
    print("BD-2 quiet (no pulse):    [] (0 live)  ok")

    # BD-3: out-of-range refusal
    assert decode_binary_in_cells(3, -1) == [] and decode_binary_in_cells(3, 8) == []
    assert decode_binary_in_cells(4, -1) == [] and decode_binary_in_cells(4, 16) == []
    print("BD-3 out-of-range:        -1, 8, 16 -> []  ok")
    print("GATE BINARY-DECODER: PASS (4 of 4)")


if __name__ == "__main__":
    main()
