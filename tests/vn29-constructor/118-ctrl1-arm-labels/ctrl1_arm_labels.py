#!/usr/bin/env python3
"""CTRL1-ARM-LABELS: execute 6 arm drive sequences on ActiveGrid + 1-bit-flip controls."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "cu"))
import cu4_repro_small as cu4


def run_seq(port, idle, active, bits):
    origin_tip = {(0, 0): cu4.SR, (0, 1): cu4.SR, (1, 0): cu4.OR, (1, 1): cu4.OU}
    ag = cu4.ActiveGrid(dict(origin_tip))
    cu4.drive_arm(ag, port, active, idle, bits)
    return dict(ag.cells), origin_tip


def main():
    seqs = [
        ("h_adv_S", cu4.S_PORT, cu4.SR, cu4.SR + 1, "11101101110000"),
        ("h_adv_O", cu4.O_PORT, cu4.OR, cu4.OR + 1, "11000111011"),
        ("v_adv_O", cu4.O_PORT, cu4.OR, cu4.OR + 1, "1100011001101011100"),
        ("v_adv_S", cu4.S_PORT, cu4.SR, cu4.SR + 1, "1101111011"),
        ("inject_O", cu4.O_PORT, cu4.OR, cu4.OR + 1, "110001"),
        ("inject_S", cu4.S_PORT, cu4.SR, cu4.SR + 1, "11011"),
    ]
    for name, port, idle, active, bits in seqs:
        cells, origin_tip = run_seq(port, idle, active, bits)
        diff_orig = sum(1 for k, v in cells.items() if origin_tip.get(k) != v)
        assert diff_orig > 0, f"CTRL1 {name}: no grid transition"

        flipped = ("0" if bits[0] == "1" else "1") + bits[1:]
        cells_flip, _ = run_seq(port, idle, active, flipped)
        assert cells_flip != cells, f"CTRL1 {name}: 1-bit flip produced identical grid"
        print(f"CTRL1 {name}: len={len(bits)}, changed_cells={diff_orig}, 1-bit-flip!=orig  ok")

    print("GATE CTRL1-ARM-LABELS: PASS (6 of 6 executed, 6 of 6 flip-controlled)")


if __name__ == "__main__":
    main()
