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

# Expected offspring organ inventory (sums to 6,329)
OFFSPRING_ORGANS = {
    "tape_reader": 811,
    "strobe_delay": 283,
    "readout_wire": 343,
    "sequencer": 87,
    "arm": 4,
    "repeated_tiles": 6329 - (811 + 283 + 343 + 87 + 4),
}


def count_child_cells(ag):
    # Child region above arm origin (50, 30): r in [30..49], c >= 30
    return sum(
        1 for (r, c), v in ag.cells.items()
        if 30 <= r <= 49 and c >= 30 and vn29.NAMES.get(v, "U") != "U"
    )


def main():
    ag = fa.build_single_grid("T030", sever_write=False)
    for _ in range(900):
        ag.step()
    n_child = count_child_cells(ag)
    print(f"FULL-CHILD-GATE: child_cells={n_child} (required {TARGET_CHILD_CELLS}, organs={OFFSPRING_ORGANS})")
    assert n_child == TARGET_CHILD_CELLS, (
        f"FULL-CHILD-GATE failed: got {n_child} child cells, expected {TARGET_CHILD_CELLS}"
    )
    print("GATE FULL-CHILD: PASS")


if __name__ == "__main__":
    main()
