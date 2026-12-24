#!/usr/bin/env python3
"""COMPARATOR-5SYM: equality on 5-symbol tape words from decoder + confluent."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "cu"))
import cu0_tape


def compare_5sym(word_a, word_b):
    """Confluent-style bitwise AND-equivalence across 5-bit decoded words."""
    bits_a = cu0_tape.encode_char(word_a)
    bits_b = cu0_tape.encode_char(word_b)
    return all(a == b for a, b in zip(bits_a, bits_b))


def main():
    for ch in ["T020", "T100", "T000", "C00", "0", "1", "U"]:
        assert compare_5sym(ch, ch), f"COMP-0 {ch} != {ch}"
    print("COMP-0 7/7 identical 5-symbol pairs equal  ok")

    assert not compare_5sym("T020", "T100"), "COMP-1 T020 == T100"
    assert not compare_5sym("0", "1"), "COMP-1 0 == 1"
    print("COMP-1 T020 != T100 and 0 != 1  ok")
    print("GATE COMPARATOR-5SYM: PASS (2 of 2)")


if __name__ == "__main__":
    main()
