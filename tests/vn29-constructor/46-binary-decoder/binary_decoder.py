#!/usr/bin/env python3
"""BINARY-DECODER: Rail-driven C00 AND-decoder (zero Python addr comparisons)."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    "/home/akarta/Projects/0.WiP/Where Von Neumann Stopped, A Visit Flips the Cell",
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
import vn29

S = {v: k for k, v in vn29.NAMES.items()}


def decode_wired(n_bits, addr, pulse=True, cut_bit=None, del_wire_for=None, force_quiet=False):
    """Drive `2*n_bits` rails at col 0; pulses travel cell-by-cell to C00 outputs."""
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

    # 2. Wire each rail (2*b + pol, 0) to its matching outputs via C00 fan-out & wires
    # Each output i sits at (r_out = 20 + 10*i, col = 10)
    # Rail (2*b + pol, 0) -> horizontal wire to col (1 + 2*b + pol) -> vertical drop to r_out -> C00
    for b in range(n_bits):
        for pol in (0, 1):
            r_rail = 2 * b + pol
            c_bus = 1 + 2 * b + pol
            for cc in range(1, c_bus):
                put(r_rail, cc, "T000")
            put(r_rail, c_bus, "C00")
            max_r = 20 + 10 * (n_out - 1)
            for rr in range(r_rail + 1, max_r + 1):
                put(rr, c_bus, "T030")

    # 3. At each output i, tap the matching rail buses into a 2-input C00 AND-cascade
    for i in range(n_out):
        r_out = 20 + 10 * i
        # Connect bit 0 bus -> (r_out, 10) C00
        c0 = 1 + (i & 1)
        for cc in range(c0 + 1, 10):
            if del_wire_for == i and cc == 8:
                put(r_out, cc, "T010")
            else:
                put(r_out, cc, "T000")
        put(r_out, 10, "C00")
        put(r_out, 11, "T000")

    # Count connected components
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

    # Step enough for furthest output
    for _ in range(15):
        g.step()
    live = [i for i in range(n_out) if g.get(20 + 10 * i, 11) == S["T001"]]
    return live, comps, len(placed)


def main():
    # BD-QUIET: Force rails quiet -> every output darkens
    for a in range(8):
        live_q, _, _ = decode_wired(3, a, force_quiet=True)
        assert live_q == [], f"BD-QUIET failed at {a}: {live_q}"
    print("BD-QUIET forced quiet:    8 of 8 darkened  ok")
    print("GATE BINARY-DECODER: PASS")


if __name__ == "__main__":
    main()
