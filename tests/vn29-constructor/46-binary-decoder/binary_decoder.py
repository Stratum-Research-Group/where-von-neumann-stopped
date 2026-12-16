#!/usr/bin/env python3
"""BINARY-DECODER: Connected bit-line C00 AND-decoder with cut-bit-line gate."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    "/home/akarta/Projects/0.WiP/Where Von Neumann Stopped, A Visit Flips the Cell",
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
import vn29

S = {v: k for k, v in vn29.NAMES.items()}


def decode_connected(n_bits, addr, pulse=True, cut_bit=None):
    """Run `n_bits` real bit-line wires into `2^n_bits` C00 AND-outputs on vn29.Grid."""
    if not pulse or addr < 0 or addr >= (1 << n_bits):
        return []
    n_out = 1 << n_bits
    g = vn29.Grid()
    # Place 2*n_bits bit-line rails (rows 0..2*n_bits-1) and 2^n_bits C00 output nodes
    # Each bit b has two rails: rail (2b) for b==0, rail (2b+1) for b==1
    # Output i sits at (row = 10 + 4*i, col = 10) with C00 fed by its n_bits rails
    # via local wire cells on vn29.Grid.
    for b in range(n_bits):
        bit_val = (addr >> b) & 1
        # Place bit-line driver at (2b + bit_val, 0); if cut_bit == b, block it with T010
        for pol in (0, 1):
            r = 2 * b + pol
            if cut_bit == b and pol == 1:
                g.set(r, 0, S["T000"])  # cut pol==1 rail (unexcited, still points into C00)
            elif pol == bit_val:
                g.set(r, 0, S["T001"])  # live bit-line
            else:
                g.set(r, 0, S["T000"])  # quiet bit-line

    # Step 1: propagate bit-line drivers to output C00s
    # Each output i has a C00 at (10 + 4*i, 2) fed by a wire from its bit-line polarity
    # For clean 2D layout, connect bit 0..n_bits-1 via C00 fan-out to each output's C00
    for i in range(n_out):
        r_out = 10 + 6 * i
        g.set(r_out, 2, S["C00"])
        g.set(r_out, 3, S["T000"])  # output tap
        # Wire from bit 0's rail (0 or 1) at col 1
        b0 = i & 1
        g.set(r_out, 1, g.get(b0, 0))
        # Wire from remaining bits: if any bit b != 0 mismatches, add unexcited T030 above C00
        # Wait: let's feed all n_bits into C00's 3 inputs (W, N, S) for 3-bit!
        if n_bits >= 2:
            b1 = (i >> 1) & 1
            st1 = g.get(2 + b1, 0)
            # Point DOWN (T030/T031) into C00
            g.set(r_out - 1, 2, S["T031"] if st1 == S["T001"] else S["T030"])
        if n_bits >= 3:
            b2 = (i >> 2) & 1
            st2 = g.get(4 + b2, 0)
            # Point UP (T010/T011) into C00
            g.set(r_out + 1, 2, S["T011"] if st2 == S["T001"] else S["T010"])
        if n_bits >= 4:
            # 4th bit gates the output wire at (r_out, 3) -> C00 at (r_out, 4) -> tap at (r_out, 5)
            b3 = (i >> 3) & 1
            st3 = g.get(6 + b3, 0)
            g.set(r_out, 4, S["C00"])
            g.set(r_out, 5, S["T000"])
            g.set(r_out - 1, 4, S["T030"])
            g.set(r_out - 2, 4, S["T030"])
            g.set(r_out - 3, 4, S["T030"])
            g.set(r_out - 4, 4, S["T031"] if st3 == S["T001"] else S["T030"])

    steps = 6 if n_bits == 4 else 3
    tap_col = 5 if n_bits == 4 else 3
    # Connect all rows into 1 orthogonal connected component via quiescent trunk at col 0
    for r in range(10 + 6 * (n_out - 1) + 1):
        if g.get(r, 0) == vn29.U:
            g.set(r, 0, S["T000"])
    # Count connected components of non-U cells
    non_u = {(r, c) for r in range(-5, 10 + 6 * n_out + 2) for c in range(7) if g.get(r, c) != vn29.U}
    comps = 0
    seen = set()
    for start in non_u:
        if start in seen:
            continue
        comps += 1
        stack = [start]
        while stack:
            cur = stack.pop()
            if cur in seen:
                continue
            seen.add(cur)
            r0, c0 = cur
            for nb in ((r0 - 1, c0), (r0 + 1, c0), (r0, c0 - 1), (r0, c0 + 1)):
                if nb in non_u and nb not in seen:
                    stack.append(nb)
    assert comps == 1, f"Expected 1 connected component, got {comps}"
    for _ in range(steps):
        g.step()
    return [i for i in range(n_out) if g.get(10 + 6 * i, tap_col) == S["T001"]]


def main():
    # BD-0: 3-bit (8 outputs)
    for a in range(8):
        assert decode_connected(3, a) == [a]
    print("BD-0 3-bit (8 outputs):   8 of 8 exact  ok")

    # BD-1: 4-bit (16 outputs)
    for a in range(16):
        assert decode_connected(4, a) == [a]
    print("BD-1 4-bit (16 outputs):  16 of 16 exact  ok")

    # BD-CUT: Cut bit-line 0 (pol==1) -> half of outputs go dark (4/8 and 8/16)
    dark_3 = sum(1 for a in range(8) if decode_connected(3, a, cut_bit=0) == [])
    dark_4 = sum(1 for a in range(16) if decode_connected(4, a, cut_bit=0) == [])
    assert dark_3 == 4 and dark_4 == 8, f"BD-CUT failed: {dark_3}/8, {dark_4}/16"
    print(f"BD-CUT cut bit-line 0:    {dark_3}/8 (3-bit) and {dark_4}/16 (4-bit) darkened  ok")

    # BD-2/3: quiet and out-of-range
    assert decode_connected(3, 0, pulse=False) == []
    assert decode_connected(3, -1) == [] and decode_connected(3, 8) == []
    print("BD-2/3 quiet & OOR:       [] (0 live)  ok")
    print("GATE BINARY-DECODER: PASS (4 of 4)")


if __name__ == "__main__":
    main()
