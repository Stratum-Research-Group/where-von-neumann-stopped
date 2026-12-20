#!/usr/bin/env python3
"""B-DETERMINISM gate: two fresh Variant B runs identical at every step + distinct-input control."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "153-crossover"))
import variant_b as vb


def main():
    c1, _ = vb.build_variant_b(bits_4=(1, 0, 1, 0))
    c2, _ = vb.build_variant_b(bits_4=(1, 0, 1, 0))
    c3, _ = vb.build_variant_b(bits_4=(0, 1, 0, 1))

    ag1 = vb.cu4.ActiveGrid(c1)
    ag2 = vb.cu4.ActiveGrid(c2)
    ag3 = vb.cu4.ActiveGrid(c3)

    for t in range(1, 51):
        ag1.step()
        ag2.step()
        ag3.step()
        assert dict(ag1.cells) == dict(ag2.cells), f"non-determinism at step {t}"

    assert dict(ag1.cells) != dict(ag3.cells), "distinct inputs produced identical grids"
    print("B-DETERMINISM-1 two fresh (1,0,1,0) runs cell-for-cell identical across all 50 steps  ok")
    print("B-DETERMINISM-2 (0,1,0,1) control differs from (1,0,1,0)  ok")
    print("GATE B-DETERMINISM: PASS (2 of 2)")


if __name__ == "__main__":
    main()
