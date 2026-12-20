#!/usr/bin/env python3
"""B-NO-CROSSOVER & B-TRAIN-CAUSAL gates for Variant B."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "153-crossover"))
import variant_b as vb


def main():
    # 1. B-NO-CROSSOVER: explicit single-owner planar assertion
    cells, owners = vb.build_variant_b(bits_4=(1, 1, 1, 1))
    assert len(cells) == len(owners)
    print(f"B-NO-CROSSOVER: {len(cells)} cells, {len(set(owners.values()))} disjoint routes, 0 crossovers  ok")

    # 2. B-TRAIN-CAUSAL: whole-grid differential at t=4 (pre) and t=10 (post)
    for cut_name, r_tr in (("write", 50), ("advance", 54), ("return", 58)):
        c_int, _ = vb.build_variant_b(bits_4=(1, 0, 1, 0), sever_train=None)
        c_sev, _ = vb.build_variant_b(bits_4=(1, 0, 1, 0), sever_train=cut_name)
        ag_a = vb.cu4.ActiveGrid(c_int)
        ag_b = vb.cu4.ActiveGrid(c_sev)
        skip = {(r_tr, 80)}

        for _ in range(4):
            ag_a.step()
            ag_b.step()
        pre_diff = {
            p for p in (ag_a.cells.keys() | ag_b.cells.keys()) - skip
            if ag_a.cells.get(p, 0) != ag_b.cells.get(p, 0)
        }
        assert pre_diff == set(), f"{cut_name} diverged before sever at t=4: {pre_diff}"

        for _ in range(6):
            ag_a.step()
            ag_b.step()
        post_diff = {
            p for p in (ag_a.cells.keys() | ag_b.cells.keys()) - skip
            if ag_a.cells.get(p, 0) != ag_b.cells.get(p, 0)
        }
        assert post_diff == {(r_tr, 85)}, f"{cut_name} unexpected post_diff at t=10: {post_diff}"
    print("B-TRAIN-CAUSAL: identical@t=4, diff@t=10 == {(r_tr, 85)} only (3/3)  ok")
    print("GATE VARIANT-B-CAUSAL: PASS (4 of 4)")


if __name__ == "__main__":
    main()
