#!/usr/bin/env python3
"""PROGRAM-TAPE-6499: 1 tile (36 cells) + pitch + count (175) + bus inside <6499 chars -> 6300-cell layout."""
import json
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "cu"))
import cu4_repro_small as cu4


def encode_program(tile_36, pitch, count, bus_spec):
    return json.dumps({"tile": tile_36, "pitch": pitch, "count": count, "bus": bus_spec}, separators=(",", ":"))


def expand_program(prog_str):
    d = json.loads(prog_str)
    cells = {}
    for k in range(d["count"]):
        r0 = k * d["pitch"]
        for i, st in enumerate(d["tile"]):
            cells[(r0 + i // 18, i % 18)] = st
    return cells


def main():
    tile_36 = (["T030", "T020", "T000", "T010"] * 9)[:36]
    prog = encode_program(tile_36, pitch=26, count=175, bus_spec={"root": [0, -1], "pitch": 26})
    assert len(prog) < 6499, f"PT6499-0 program too long: {len(prog)}"
    cells = expand_program(prog)
    assert len(cells) == 6300, f"PT6499-0 expected 6300 cells, got {len(cells)}"
    print(f"PT6499-0 program tape ({len(prog)} < 6499 chars) -> {len(cells)} cells  ok")

    # PT6499-1: count=174 produces 6264 != 6300
    prog_174 = encode_program(tile_36, pitch=26, count=174, bus_spec={"root": [0, -1], "pitch": 26})
    assert len(expand_program(prog_174)) == 6264
    print("PT6499-1 count=174 -> 6264 != 6300 cells  ok")
    print("GATE PROGRAM-TAPE-6499: PASS (2 of 2)")


if __name__ == "__main__":
    main()
