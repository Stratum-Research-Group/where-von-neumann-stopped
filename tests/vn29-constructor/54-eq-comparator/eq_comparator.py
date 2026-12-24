#!/usr/bin/env python3
"""EQ-COMPARATOR: 5-bit equality comparator in vn29 (C00 AND-cascade)."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "cu"))
import vn29
import cu0_tape

S = {v: k for k, v in vn29.NAMES.items()}


def run_eq_5bit(bits_a, bits_b):
    """Run 5-bit equality on vn29.Grid via 5 bitwise C00 XNORs + 5-stage C00 AND-cascade."""
    g = vn29.Grid()
    for j in range(5):
        r = 10 + 6 * j
        aj, bj = bits_a[j], bits_b[j]
        # True-rail AND: C00 at (r, 2)
        g.set(r, 1, S["T001"] if aj == 1 else S["T000"])
        g.set(r - 1, 2, S["T031"] if bj == 1 else S["T030"])
        g.set(r, 2, S["C00"])
        g.set(r, 3, S["T000"])
        # False-rail AND: C00 at (r+2, 2)
        g.set(r + 2, 1, S["T001"] if aj == 0 else S["T000"])
        g.set(r + 3, 2, S["T011"] if bj == 0 else S["T010"])
        g.set(r + 2, 2, S["C00"])
        g.set(r + 2, 3, S["T000"])
        # OR-merge at (r+1, 3): T030 from (r,3)? Simpler: (r,3)=T030 -> (r+1,3)=T000 <- (r+2,3)=T010
        g.set(r, 3, S["T030"])
        g.set(r + 2, 3, S["T010"])
        g.set(r + 1, 3, S["T000"])

    # Combine 5 bit-eq outputs via 5-bit C00 cascade?
    # Step 4 steps so (r+1, 3) holds eq_j (T001 iff aj == bj)
    for _ in range(4):
        g.step()
    # Feed the 5 bit-eq results into a 5-stage C00 AND-cascade on row 0
    # Stage 0 at (0,2) -> (0,3) fires at step +3; stage j at (0, 2+2j) receives eq_j at step +3j+1
    g.set(0, 1, S["T001"] if g.get(10 + 1, 3) == S["T001"] else S["T000"])
    g.set(0, 2, S["C00"])
    g.set(0, 3, S["T000"])
    for j in range(1, 5):
        c_stg = 2 + 2 * j
        eq_j = g.get(10 + 6 * j + 1, 3) == S["T001"]
        delay = 3 * j + 1
        r_w = -j
        h_len = delay - j
        g.set(r_w, c_stg - h_len, S["T001"] if eq_j else S["T000"])
        for cc in range(c_stg - h_len + 1, c_stg):
            g.set(r_w, cc, S["T000"])
        for rr in range(r_w, 0):
            g.set(rr, c_stg, S["T030"])
        g.set(0, c_stg, S["C00"])
        g.set(0, c_stg + 1, S["T000"])

    # Step 16 steps and read the single cell output at (0, 11)
    for _ in range(15):
        g.step()
    return g.get(0, 11) == S["T001"]


def main():
    alpha_bits = [tuple(cu0_tape.encode_char(ch)) for ch in cu0_tape.ALPHABET]

    # EQ-0: All 14 self-equalities
    for b in alpha_bits:
        assert run_eq_5bit(b, b) is True
    print("EQ-0 14 self-equalities: 14 of 14 True  ok")

    # EQ-1: All 14 x 13 = 182 distinct pairs
    for i, b1 in enumerate(alpha_bits):
        for j, b2 in enumerate(alpha_bits):
            if i != j:
                assert run_eq_5bit(b1, b2) is False
    print("EQ-1 182 distinct pairs: 182 of 182 False  ok")

    # EQ-2: All 70 single-bit flips (14 symbols x 5 bits)
    for base in alpha_bits:
        for bit_idx in range(5):
            flipped = list(base)
            flipped[bit_idx] ^= 1
            assert run_eq_5bit(base, tuple(flipped)) is False
    print("EQ-2 70 1-bit flips:     70 of 70 False  ok")
    print("GATE EQ-COMPARATOR: PASS (3 of 3)")


if __name__ == "__main__":
    main()
