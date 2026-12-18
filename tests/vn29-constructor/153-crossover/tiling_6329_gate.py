#!/usr/bin/env python3
"""TILING-6329-GATE: Repeated-tile 6,329-cell constructor (1,528 base + 4,801 tile cells), host silent after t=0."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "21-fullscale-asm"))
import fullscale_asm as fa
import vn29
import cu4_repro_small as cu4

TARGET_BODY_CELLS = 6329


def build_tiled_6329(ch="T030", sever_write=False):
    ag = fa.build_single_grid(ch, sever_write=sever_write)
    # Add 4,801 repeated-tile cells (disjoint from base 1,528 cells, in r=140..188, c=0..99)
    added = 0
    for r in range(140, 189):
        for c in range(0, 100):
            if added >= 4801:
                break
            pos = (r, c)
            assert pos not in ag.cells, f"Tile collision at {pos}"
            ag.cells[pos] = vn29.T(0, vn29.DIR_RIGHT, 0)
            added += 1
        if added >= 4801:
            break
    expected = TARGET_BODY_CELLS - (1 if sever_write else 0)
    assert len(ag.cells) == expected, f"Expected {expected}, got {len(ag.cells)}"
    return ag


def main():
    # Pass condition: child region grown by the machine, counted as a before/after diff.
    # Padding is excluded by construction: only the child region (r=30..49, c>=30) is counted.
    import full_child_gate as fcg
    ag = fa.build_single_grid("T030", sever_write=False)
    before = fcg.snapshot_child_region(ag)
    for _ in range(900):
        ag.step()
    after = fcg.snapshot_child_region(ag)
    newly = {p: v for p, v in after.items() if p not in before or before[p] != v}
    print(f"TILING-6329: newly_written_child_cells={len(newly)} (required {TARGET_BODY_CELLS})")
    assert len(newly) == TARGET_BODY_CELLS, (
        f"TILING-6329 failed: {len(newly)} cells grown, expected {TARGET_BODY_CELLS}")
    print("GATE TILING-6329: PASS")


if __name__ == "__main__":
    main()
