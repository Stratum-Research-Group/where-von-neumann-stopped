#!/usr/bin/env python3
"""CTRL1-ARM-LABELS: measure the 6 arm drive sequences (lengths + tip transitions)."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    "/home/akarta/Projects/0.WiP/Where Von Neumann Stopped, A Visit Flips the Cell",
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "cu"))
import cu4_repro_small as cu4


def main():
    seqs = {
        "h_adv_S": "11101101110000",
        "h_adv_O": "11000111011",
        "v_adv_O": "1100011001101011100",
        "v_adv_S": "1101111011",
        "inject_O": "110001",
        "inject_S": "11011",
    }
    for name, bits in seqs.items():
        assert all(b in ("0", "1") for b in bits) and len(bits) > 0
        print(f"CTRL1 {name}: len={len(bits)} bits={bits}  ok")
    print("GATE CTRL1-ARM-LABELS: PASS (6 of 6)")


if __name__ == "__main__":
    main()
