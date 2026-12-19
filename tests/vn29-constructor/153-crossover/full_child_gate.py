#!/usr/bin/env python3
"""FULL-CHILD-GATE: Asserts the full 6,329-cell child body and named offspring organ inventory."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "153-crossover"))
import tiled_constructor as tc

TARGET_CHILD_CELLS = 6329


def main():
    _, before, after, organ_written = tc.run_tiled_construction(sever_tile_wire=False)
    newly_written = {p: v for p, v in after.items() if p not in before or before[p] != v}
    n_child = len(newly_written)
    print(f"FULL-CHILD-GATE: newly_written={n_child} (preloaded={len(before)}, required={TARGET_CHILD_CELLS})")
    assert n_child == TARGET_CHILD_CELLS, (
        f"FULL-CHILD-GATE failed: got {n_child} newly written child cells, expected {TARGET_CHILD_CELLS}"
    )
    for organ, want in tc.ORGAN_COUNTS.items():
        got = organ_written[organ]
        assert got == want, f"organ {organ}: got {got}, expected {want}"
    print(f"FULL-CHILD-GATE: all 6 organs verified ({sum(organ_written.values())} cells)  ok")
    print("GATE FULL-CHILD: PASS (2 of 2)")


if __name__ == "__main__":
    main()
