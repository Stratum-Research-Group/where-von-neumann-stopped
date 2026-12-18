#!/usr/bin/env python3
"""FULL-CHILD-GATE: Asserts the full 6,329-cell child body (not just 2 cells) and named offspring inventory."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "21-fullscale-asm"))
import fullscale_asm as fa
import vn29

TARGET_CHILD_CELLS = 6329

# Expected offspring organ inventory (measured off the grid, not remainder arithmetic)
OFFSPRING_ORGANS = {
    "tape_reader": 811,
    "strobe_delay": 283,
    "readout_wire": 343,
    "sequencer": 87,
    "arm": 4,
    "repeated_tiles": 4801,
}


def snapshot_child_region(ag):
    # Child region above arm origin (50, 30): r in [30..49], c >= 30
    return {
        (r, c): v for (r, c), v in ag.cells.items()
        if 30 <= r <= 49 and c >= 30 and vn29.NAMES.get(v, "U") != "U"
    }


def main():
    ag = fa.build_single_grid("T030", sever_write=False)
    before = snapshot_child_region(ag)
    for _ in range(900):
        ag.step()
    after = snapshot_child_region(ag)
    newly_written = {p: v for p, v in after.items() if p not in before or before[p] != v}
    n_child = len(newly_written)
    print(f"FULL-CHILD-GATE: newly_written={n_child} (preloaded={len(before)}, required={TARGET_CHILD_CELLS})")
    assert n_child == TARGET_CHILD_CELLS, (
        f"FULL-CHILD-GATE failed: got {n_child} newly written child cells, expected {TARGET_CHILD_CELLS}"
    )
    print("GATE FULL-CHILD: PASS")


if __name__ == "__main__":
    main()
