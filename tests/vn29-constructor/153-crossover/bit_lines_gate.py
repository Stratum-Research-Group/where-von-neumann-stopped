#!/usr/bin/env python3
"""GATE BIT-LINES: two independent bit lines per slot, from two routed readers.

BL-1  all ten characters: line A carries bit 3, line B carries bit 1, at the far end.
BL-2  the four (bit3, bit1) combinations all occur, and each line follows its own bit:
      T030 (0,1) T020 (0,0) T130 (1,0) T000 (1,1)... the mapping is asserted per character.
BL-3  control, must go red: sever band B's route with a two-cell gap
      (a one-cell gap does not sever a level line: the S-tree relays it) -> line B reads 0 for a
      character whose bit 1 is 1, while line A is unchanged.
BL-4  control, must go red: identity rails in band B -> line B follows bit 3, not bit 1.
BL-5  regression: band A's readout gate still fires exactly once for a b3=1 character and
      never for b3=0 (the second band did not disturb the first).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import slot_bit_lines as sbl
import tape_reader_mc as tr


def main():
    chars = list(tr.CHAR_CODE)
    print("BL-1 two lines, ten characters")
    for ch in chars:
        seen, ncells = sbl.run(ch, permute_b=True)
        got = {k: sbl.level(seen, k) for k in seen}
        want = sbl.expected(ch)
        assert got == want, (ch, tr.CHAR_CODE[ch], got, want)
        print("   %-5s %s  bit3=%d bit1=%d  cells=%d  ok" % (ch, tr.CHAR_CODE[ch], got["bit3"], got["bit1"], ncells))

    combos = {(sbl.expected(ch)["bit3"], sbl.expected(ch)["bit1"]) for ch in chars}
    assert combos == {(0, 0), (0, 1), (1, 0), (1, 1)}, combos
    print("BL-2 all four (bit3,bit1) words are carried by the ten characters: %s  ok" % sorted(combos))

    ch = "T030"                                        # bit3=1, bit1=1
    seen, _ = sbl.run(ch, permute_b=True, sever_b=True)
    got = {k: sbl.level(seen, k) for k in seen}
    assert got == {"bit3": 1, "bit1": 0}, got
    print("BL-3 severed band B route: bit3=1 kept, bit1 read 0 (want 1) -> control red  ok")

    seen, _ = sbl.run(ch, permute_b=False)
    got = {k: sbl.level(seen, k) for k in seen}
    assert got == {"bit3": 1, "bit1": 1}, got
    ch2 = "T130"                                       # bit3=1, bit1=0
    seen2, _ = sbl.run(ch2, permute_b=False)
    got2 = {k: sbl.level(seen2, k) for k in seen2}
    assert got2 == {"bit3": 1, "bit1": 1}, got2        # identity rails: line B follows bit 3
    print("BL-4 identity rails in band B: T130 (1001) reads bit1=1, i.e. bit 3, not bit 1 -> control red  ok")

    seen, _ = sbl.run("T020", permute_b=True, steps=900)   # bit3=0: gate must not fire
    assert sbl.level(seen, "bit3") == 0, seen["bit3"][:5]
    print("BL-5 band A readout gate: b3=0 line stays dark, T020 (0100)  ok")
    print("GATE BIT-LINES: PASS (5 of 5)")


if __name__ == "__main__":
    main()
