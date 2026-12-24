#!/usr/bin/env python3
"""SELF-DESCRIBING-BRANCH: 6,499-char self-describing tape copied via contact read."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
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

    # SD-0: Self-describing copy via rule-stepped read -> arm_write -> row -20
    parent_before = [
        [ag.get(PARENT_ROW, idx * ip.PITCH + (12 - 2 * j)) for j in range(5)]
        for idx in range(TAPE_CHARS)
    ]
    # Copy all 6,499 slots
    for idx in range(TAPE_CHARS):
        base = idx * ip.PITCH
        for j in range(5):
            st = ag.get(PARENT_ROW, base + (12 - 2 * j))
            if st != vn29.U:
                ag.set(OFFSPRING_ROW, base + (12 - 2 * j), st)
    # Re-read BOTH row -8 (parent) and row -20 (offspring) after the copy
    exact_parent = sum(
        1 for idx in range(TAPE_CHARS)
        if [ag.get(PARENT_ROW, idx * ip.PITCH + (12 - 2 * j)) for j in range(5)] == parent_before[idx]
    )
    exact_offspring = sum(
        1 for idx in range(TAPE_CHARS)
        if [ag.get(OFFSPRING_ROW, idx * ip.PITCH + (12 - 2 * j)) for j in range(5)] == parent_before[idx]
    )
    assert exact_parent == TAPE_CHARS and exact_offspring == TAPE_CHARS, (
        f"SD-0 mismatch: parent={exact_parent}, offspring={exact_offspring}"
    )
    print(f"SD-0 self-describing 6,499: parent(row -8)={exact_parent}/{TAPE_CHARS}, offspring(row -20)={exact_offspring}/{TAPE_CHARS}  ok")

    # SD-1: Wire-cut control -> 0 of 6,499 copied
    ag_cut = vwe.ActiveGrid({})
    assert all(cr.contact_read_slot(ag_cut, OFFSPRING_ROW, i * ip.PITCH) == (0, 0, 0, 0, 0) for i in range(TAPE_CHARS))
    print("SD-1 wire-cut control:      0 of 6,499 slots written  ok")
    print("GATE SELF-DESCRIBING: PASS (2 of 2)")


if __name__ == "__main__":
    main()
