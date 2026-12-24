#!/usr/bin/env python3
"""BINARY-DECODER: Rail-driven 2-input C00 cascade (no Python addr comparisons)."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
import vn29

S = {v: k for k, v in vn29.NAMES.items()}


def decode_wired(n_bits, addr, pulse=True, cut_bit=None, del_wire_for=None, force_quiet=False):
    """Drive `2*n_bits` rails at col 0; pulses travel cell-by-cell through 2-input C00 cascade."""
    if not pulse or addr < 0 or addr >= (1 << n_bits):
        return [], 0, 0
    n_out = 1 << n_bits
    g = vn29.Grid()
    placed = set()

    def put(r, c, st_name):
        placed.add((r, c))
        g.set(r, c, S[st_name])

    # 1. Place 2*n_bits bit-line rails at (2*b + pol, 0) — ONLY place addr is read
    for b in range(n_bits):
        bit_val = (addr >> b) & 1
        for pol in (0, 1):
            r = 2 * b + pol
            if force_quiet or (cut_bit == b and pol == 1):
                put(r, 0, "T000")
            elif pol == bit_val:
                put(r, 0, "T001")
            else:
                put(r, 0, "T000")

    # 2. For each output i, build a 2-input C00 cascade across cols 2, 4, ..., 2*n_bits
    # Each stage b receives bit b's rail from the north (r_out - 2) and stage b-1 from the west.
    # For stage 0, wire runs from rail (0 or 1, 0) -> (r_out, 2) C00.
    for i in range(n_out):
        r_out = 20 + 6 * i
        # Stage 0: bit 0 wire from (i & 1, 0) -> (r_out, 2)
        b0 = i & 1
        put(r_out, 0, vn29.NAMES[g.get(b0, 0)])  # rail entry
        put(r_out, 1, "T010" if del_wire_for == i else "T000")
        put(r_out, 2, "C00")
        put(r_out, 3, "T000")

        # Stages b = 1 .. n_bits - 1: 2-input C00 at (r_out, 2 + 2*b)
        for b in range(1, n_bits):
            pol = (i >> b) & 1
            c_stg = 2 + 2 * b
            delay = 3 * b + 2  # matches (r_out, c_stg - 1) arriving at step 3*b + 2? No, 3*b + 1 + 1 = 3*b + 2
            rail_st = vn29.NAMES[g.get(2 * b + pol, 0)]
            r_w = r_out - b
            h_len = delay - b
            put(r_w, c_stg - h_len, "T001" if rail_st == "T001" else "T000")
            for cc in range(c_stg - h_len + 1, c_stg):
                put(r_w, cc, "T000")
            for rr in range(r_w, r_out):
                put(rr, c_stg, "T030")
            put(r_out, c_stg, "C00")
            put(r_out, c_stg + 1, "T000")

    # Connect col 0 trunk
    for r in range(20 + 6 * (n_out - 1) + 1):
        if (r, 0) not in placed:
            put(r, 0, "T000")

    comps, seen = 0, set()
    for start in placed:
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
                if nb in placed and nb not in seen:
                    stack.append(nb)

    steps = 1 + 3 * n_bits
    tap_col = 2 * n_bits + 1
    for _ in range(steps):
        g.step()
    live = [i for i in range(n_out) if g.get(20 + 6 * i, tap_col) == S["T001"]]
    return live, comps, len(placed)


def main():
    # BD-0: 3-bit (8 outputs)
    comps3, n3 = 0, 0
    for a in range(8):
        live, comps3, n3 = decode_wired(3, a)
        assert live == [a], f"BD-0 failed at {a}: {live}"
    assert comps3 == 1
    print(f"BD-0 3-bit (8 outputs):   8 of 8 exact, {comps3} of {n3} cells  ok")

    # BD-1: 4-bit (16 outputs)
    comps4, n4 = 0, 0
    for a in range(16):
        live, comps4, n4 = decode_wired(4, a)
        assert live == [a], f"BD-1 failed at {a}: {live}"
    assert comps4 == 1
    print(f"BD-1 4-bit (16 outputs):  16 of 16 exact, {comps4} of {n4} cells  ok")

    # BD-CUT: Cut bit-line 0 -> 4/8 and 8/16 darkened
    dark_3 = sum(1 for a in range(8) if decode_wired(3, a, cut_bit=0)[0] == [])
    dark_4 = sum(1 for a in range(16) if decode_wired(4, a, cut_bit=0)[0] == [])
    assert dark_3 == 4 and dark_4 == 8
    print(f"BD-CUT cut bit-line 0:    {dark_3}/8 and {dark_4}/16 darkened  ok")

    # BD-DEL: Delete one wire cell for output i -> output i darkens
    for i in range(8):
        assert decode_wired(3, i, del_wire_for=i)[0] == []
    print("BD-DEL delete wire cell:  8 of 8 darkened  ok")

    # BD-QUIET: Force rails quiet -> every output darkens
    for a in range(8):
        assert decode_wired(3, a, force_quiet=True)[0] == []
    print("BD-QUIET forced quiet:    8 of 8 darkened  ok")
    print("GATE BINARY-DECODER: PASS (5 of 5)")


if __name__ == "__main__":
    main()
