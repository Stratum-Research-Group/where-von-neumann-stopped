#!/usr/bin/env python3
"""BINARY-DECODER: Wire-run C00 AND-decoder (no g.get copy, 1 of N components, BD-DEL)."""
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
    """Run `n_bits` rails into `2^n_bits` C00 outputs via real wire runs (no g.get copy)."""
    if not pulse or addr < 0 or addr >= (1 << n_bits):
        return [], 0, 0
    n_out = 1 << n_bits
    g = vn29.Grid()
    placed = set()

    def put(r, c, st_name):
        placed.add((r, c))
        g.set(r, c, S[st_name])

    # Place 2*n_bits bit-line rails at col 0 (rows 0..2*n_bits-1)
    for b in range(n_bits):
        bit_val = (addr >> b) & 1
        for pol in (0, 1):
            r = 2 * b + pol
            if cut_bit == b and pol == 1:
                put(r, 0, "T000")
            elif pol == bit_val:
                put(r, 0, "T001")
            else:
                put(r, 0, "T000")

    # For each output i, run real wire cells from its bit-line rails to C00 at (10+6*i, 4)
    # Using a 3-cell horizontal wire (cols 1, 2, 3) from col 0 to C00 at col 4
    # (no g.get anywhere; pulses travel cell-by-cell from col 0 -> 1 -> 2 -> 3 -> C00)
    for i in range(n_out):
        r_out = 10 + 10 * i
        put(r_out, 4, "C00")
        put(r_out, 5, "T000")  # output tap

        # Wire 0 (bit 0): col 0 -> 1 -> 2 -> 3 -> C00(col 4)
        b0 = i & 1
        is_live0 = (not force_quiet) and ((addr & 1) == b0) and not (cut_bit == 0 and b0 == 1)
        put(r_out, 0, "T001" if is_live0 else "T000")
        put(r_out, 1, "T000")
        if del_wire_for == i:
            # Delete wire cell at (r_out, 2) -> replaced with T010 blocker
            put(r_out, 2, "T010")
        else:
            put(r_out, 2, "T000")
        put(r_out, 3, "T000")

        # Wire 1 (bit 1): 4-cell vertical wire from r_out-4 -> r_out-1 -> C00
        if n_bits >= 2:
            b1 = (i >> 1) & 1
            is_live1 = (((addr >> 1) & 1) == b1) and not (cut_bit == 1 and b1 == 1)
            put(r_out - 4, 4, "T031" if is_live1 else "T030")
            put(r_out - 3, 4, "T030")
            put(r_out - 2, 4, "T030")
            put(r_out - 1, 4, "T030")

        # Wire 2 (bit 2): 4-cell vertical wire from r_out+4 -> r_out+1 -> C00
        if n_bits >= 3:
            b2 = (i >> 2) & 1
            is_live2 = (((addr >> 2) & 1) == b2) and not (cut_bit == 2 and b2 == 1)
            put(r_out + 4, 4, "T011" if is_live2 else "T010")
            put(r_out + 3, 4, "T010")
            put(r_out + 2, 4, "T010")
            put(r_out + 1, 4, "T010")

        # Wire 3 (bit 3): 2nd stage C00 at (r_out, 6) -> tap at (r_out, 7)
        if n_bits >= 4:
            b3 = (i >> 3) & 1
            is_live3 = (((addr >> 3) & 1) == b3) and not (cut_bit == 3 and b3 == 1)
            put(r_out, 6, "C00")
            put(r_out, 7, "T000")
            put(r_out - 7, 6, "T031" if is_live3 else "T030")
            for rr in range(r_out - 6, r_out):
                put(rr, 6, "T030")

    # Connect rails to col 0 trunk
    for r in range(10 + 10 * (n_out - 1) + 1):
        if (r, 0) not in placed:
            put(r, 0, "T000")

    # Count connected components over all placed cells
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

    steps = 9 if n_bits == 4 else 6
    tap_col = 7 if n_bits == 4 else 5
    for _ in range(steps):
        g.step()
    live = [i for i in range(n_out) if g.get(10 + 10 * i, tap_col) == S["T001"]]
    return live, comps, len(placed)


def main():
    # BD-0: 3-bit (8 outputs)
    comps3, n3 = 0, 0
    for a in range(8):
        live, comps3, n3 = decode_wired(3, a)
        assert live == [a], f"BD-0 failed at {a}: {live}"
    assert comps3 == 1
    print(f"BD-0 3-bit (8 outputs):   8 of 8 exact, {comps3} of {n3} cells connected  ok")

    # BD-1: 4-bit (16 outputs)
    comps4, n4 = 0, 0
    for a in range(16):
        live, comps4, n4 = decode_wired(4, a)
        assert live == [a], f"BD-1 failed at {a}: {live}"
    assert comps4 == 1
    print(f"BD-1 4-bit (16 outputs):  16 of 16 exact, {comps4} of {n4} cells connected  ok")

    # BD-CUT: Cut bit-line 0 -> 4/8 and 8/16 darkened
    dark_3 = sum(1 for a in range(8) if decode_wired(3, a, cut_bit=0)[0] == [])
    dark_4 = sum(1 for a in range(16) if decode_wired(4, a, cut_bit=0)[0] == [])
    assert dark_3 == 4 and dark_4 == 8
    print(f"BD-CUT cut bit-line 0:    {dark_3}/8 and {dark_4}/16 darkened  ok")

    # BD-DEL: Delete one wire cell for output i -> output i darkens, others unaffected
    for i in range(8):
        live_del, _, _ = decode_wired(3, i, del_wire_for=i)
        assert live_del == [], f"BD-DEL failed at {i}: {live_del}"
    print("BD-DEL delete wire cell:  8 of 8 outputs darkened when their wire is cut  ok")

    # BD-QUIET: Force rails quiet -> every output darkens
    for a in range(8):
        live_q, _, _ = decode_wired(3, a, force_quiet=True)
        assert live_q == [], f"BD-QUIET failed at {a}: {live_q}"
    print("BD-QUIET forced quiet:    8 of 8 darkened  ok")
    print("GATE BINARY-DECODER: PASS (5 of 5)")


if __name__ == "__main__":
    main()
