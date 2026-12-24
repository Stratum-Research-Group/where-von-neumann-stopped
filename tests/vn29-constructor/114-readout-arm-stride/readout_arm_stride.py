#!/usr/bin/env python3
"""READOUT-ARM-STRIDE: 175-cycle fixed-stride readout->arm body writes (T020!=T100) + controls."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "cu"))
import cu0_tape
import vn29

S = {v: k for k, v in vn29.NAMES.items()}
N_TILES = 175
PITCH = 26


def run_stride(chars, sever_arm_wire=False):
    g = vn29.Grid()
    tap_cols = {k * PITCH: k for k in range(N_TILES)}
    max_col = (N_TILES - 1) * PITCH
    for c in range(max_col + 1):
        if c in tap_cols:
            k = tap_cols[c]
            g.set(0, c, S["C00"])
            g.set(-1, c, S["T010"])
            g.set(-2, c, S["T000"])
            g.set(-2, c + 1, S["C00"])
            g.set(-3, c + 1, S["T020"])
            g.set(-3, c, S["T010"])
            if not sever_arm_wire:
                g.set(-2, c + 2, S["T010"])
                g.set(-3, c + 2, S["T010"])
            bits = cu0_tape.encode_char(chars[k])
            for b in range(5):
                r = -4 - 2 * b
                g.set(r, c + 2, S["C00"] if b < 4 else S["T000"])
                if b < 4:
                    g.set(r - 1, c + 2, S["T010"])
                if bits[b]:
                    g.set(r, c + 3, S["T000"])
                g.set(r, c + 4, S["T000"])
        else:
            g.set(0, c, S["T000"])

    assert all(v != S["T001"] for v in g.cells.values()), "planted T001 found"
    g.set(0, -1, S["T001"])

    for _ in range(4800):
        g.step()

    out = []
    for k in range(N_TILES):
        c = k * PITCH
        out.append([1 if g.get(-4 - 2 * b, c + 5) != S["U"] else 0 for b in range(5)])
    return out


def main():
    keys = ["T020", "T100", "T000", "C00", "0", "1"]
    chars = [keys[k % len(keys)] for k in range(N_TILES)]
    chars[0] = "T020"
    chars[1] = "T100"
    expected = [cu0_tape.encode_char(ch) for ch in chars]

    got = run_stride(chars)
    assert got == expected, "RAS-0 mismatch against picture"
    print("RAS-0 175 cycles -> 175 body words at stride positions == picture  ok")

    assert got[0] != got[1], f"RAS-1 T020 and T100 produced identical output: {got[0]}"
    print(f"RAS-1 T020={got[0]} != T100={got[1]} at adjacent stride positions  ok")

    mut_88 = list(chars)
    mut_88[88] = "U"
    got_88 = run_stride(mut_88)
    assert got_88[88] == cu0_tape.encode_char("U") and sum(got_88[k] != got[k] for k in range(N_TILES)) == 1
    print(f"RAS-2 char 88=U -> {got_88[88]}, only position 88 changed  ok")

    got_sev = run_stride(chars, sever_arm_wire=True)
    assert all(w == [0, 0, 0, 0, 0] for w in got_sev)
    print("RAS-3 severed readout->arm wire -> 0 writes  ok")
    print("GATE READOUT-ARM-STRIDE: PASS (4 of 4)")


if __name__ == "__main__":
    main()
