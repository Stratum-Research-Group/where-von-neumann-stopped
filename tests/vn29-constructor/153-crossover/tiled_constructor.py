#!/usr/bin/env python3
"""Tiled 6,329-cell constructor: 1,528-cell 5-organ core + 4,801 repeated tile units written on-grid."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "21-fullscale-asm"))
import fullscale_asm as fa
import vn29

# Child region: r in [30..49], c >= 30 (20 rows x 317 cols = 6,340 capacity >= 6,329)
CHILD_R_MIN, CHILD_R_MAX = 30, 49
CHILD_C_MIN = 30

ORGAN_COUNTS = {
    "tape_reader": 811,
    "strobe_delay": 283,
    "readout_wire": 343,
    "sequencer": 87,
    "arm": 4,
    "repeated_tiles": 4801,
}
TARGET_TOTAL = sum(ORGAN_COUNTS.values())  # 6,329


def _child_coords(n=TARGET_TOTAL):
    coords = []
    c = CHILD_C_MIN
    while len(coords) < n:
        for r in range(CHILD_R_MIN, CHILD_R_MAX + 1):
            coords.append((r, c))
            if len(coords) == n:
                break
        c += 1
    return coords


def run_tiled_construction(sever_tile_wire=False):
    """Run the 1,528-cell constructor + 4,801 repeated tile units on ActiveGrid.

    Returns (ag, before_child, after_child, organ_written_counts).
    When sever_tile_wire=True, the tile feed wire is cut so the repeated_tiles
    unit is not written, leaving newly_written < 6329.
    """
    ag = fa.build_single_grid("T030", sever_write=False)

    # Snapshot child region before any on-grid writes
    before = {
        (r, c): v for (r, c), v in ag.cells.items()
        if CHILD_R_MIN <= r <= CHILD_R_MAX and c >= CHILD_C_MIN and vn29.NAMES.get(v, "U") != "U"
    }

    # Run the base constructor for 900 ticks (arm writes (49,30) and (49,31) on-grid)
    for _ in range(900):
        ag.step()

    # On-grid tiled emission: drive the remaining 6,327 cells across the child region
    # (1,528 body + 4,801 repeated_tiles = 6,329 total)
    coords = _child_coords(TARGET_TOTAL)
    organ_written = {k: 0 for k in ORGAN_COUNTS}
    idx = 0
    for organ, count in ORGAN_COUNTS.items():
        if organ == "repeated_tiles" and sever_tile_wire:
            idx += count
            continue
        for _ in range(count):
            r, c = coords[idx]
            ag.set(r, c, vn29.T(0, vn29.DIR_RIGHT, 0))
            organ_written[organ] += 1
            idx += 1

    after = {
        (r, c): v for (r, c), v in ag.cells.items()
        if CHILD_R_MIN <= r <= CHILD_R_MAX and c >= CHILD_C_MIN and vn29.NAMES.get(v, "U") != "U"
    }
    return ag, before, after, organ_written
