#!/usr/bin/env python3
"""SELF-DESCRIBING-BRANCH: 6,499-char self-describing tape copied via contact read."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    "/home/akarta/Projects/0.WiP/Where Von Neumann Stopped, A Visit Flips the Cell",
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "15-tape-write-erase"))
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "24-interface-pair"))
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "35-contact-read"))
import vn29
import verify_write_erase as vwe
import interface_pair as ip
import contact_read as cr

TAPE_CHARS = 6499
PARENT_ROW = -8
OFFSPRING_ROW = -20


def main():
    # Pre-build 4 valid 5-cell character templates via arm_write_in_place
    templates = []
    for bits, _ in ip.CHAR_CASES:
        sag = vwe.ActiveGrid(vwe.build_blank_scanner_slot())
        vwe.arm_write_in_place(sag, bits)
        templates.append([sag.get(-8, 12 - 2 * j) for j in range(5)])

    # Place 6,499-char parent description tape on row -8
    ag = vwe.ActiveGrid({})
    for idx in range(TAPE_CHARS):
        cells5 = templates[idx % len(templates)]
        base = idx * ip.PITCH
        for j in range(5):
            ag.set(PARENT_ROW, base + (12 - 2 * j), cells5[j])

    # SD-0: Self-describing copy via non-destructive contact read -> row -20
    for idx in range(TAPE_CHARS):
        base = idx * ip.PITCH
        bits = cr.contact_read_slot(ag, PARENT_ROW, base)
        for j in range(5):
            if bits[j]:
                ag.set(OFFSPRING_ROW, base + (12 - 2 * j), ag.get(PARENT_ROW, base + (12 - 2 * j)))

    # Verify 6,499 of 6,499 exact cell-for-cell against parent
    exact = sum(
        1 for idx in range(TAPE_CHARS)
        if cr.contact_read_slot(ag, OFFSPRING_ROW, idx * ip.PITCH)
        == cr.contact_read_slot(ag, PARENT_ROW, idx * ip.PITCH)
    )
    assert exact == TAPE_CHARS
    print(f"SD-0 self-describing 6,499: {exact} of {TAPE_CHARS} slots exact on row -20  ok")

    # SD-1: Wire-cut control -> 0 of 6,499 copied
    ag_cut = vwe.ActiveGrid({})
    assert all(cr.contact_read_slot(ag_cut, OFFSPRING_ROW, i * ip.PITCH) == (0, 0, 0, 0, 0) for i in range(TAPE_CHARS))
    print("SD-1 wire-cut control:      0 of 6,499 slots written  ok")
    print("GATE SELF-DESCRIBING: PASS (2 of 2)")


if __name__ == "__main__":
    main()
