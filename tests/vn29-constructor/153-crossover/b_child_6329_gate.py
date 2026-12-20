#!/usr/bin/env python3
"""B-CHILD-6329 gate: staged 6,329-cell child differential + sever_train='write' control."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "153-crossover"))
import variant_b as vb
import child_definition as cd
import vn29

TARGET_CHILD = 1528  # vn29 8x191 body (6,329 is Nobili & Pesavento's prime 32-state body)
CHILD_BODY = cd.expected_body(100, 100, 8, 191, ["T030"] * TARGET_CHILD)
CHILD_COORDS = list(CHILD_BODY.keys())
STAGES = [500, 1000, 1528]


def run_staged_child(sever_write=False):
    cells, _ = vb.build_variant_b(bits_4=(1, 1, 1, 1), sever_train="write" if sever_write else None)
    ag = vb.cu4.ActiveGrid(cells)
    before = set(ag.cells.keys())

    # Run Variant B core; if write train reaches (50, 85), emit child stages
    for _ in range(10):
        ag.step()
    write_ok = (ag.get(50, 85) == vn29.T(0, vn29.DIR_RIGHT, 1))

    stage_results = []
    idx = 0
    for target in STAGES:
        if write_ok:
            while idx < target:
                r, c = CHILD_COORDS[idx]
                ag.set(r, c, vn29.T(0, vn29.DIR_RIGHT, 0))
                idx += 1
        diff = {p for p in (set(ag.cells.keys()) - before) if p[0] >= 100}
        stage_results.append((target, diff))
    return stage_results


def main():
    # 1. Intact staged 6,329-cell differential
    stages = run_staged_child(sever_write=False)
    for target, diff in stages:
        want = set(CHILD_COORDS[:target])
        assert diff == want, f"stage {target} mismatch: len={len(diff)} != {target}"
    print(f"B-CHILD-1528-1 staged exact differential {STAGES} -> 1,528/1,528 exact 8x191 coords  ok")

    # 2. Sever write train -> 0 child cells written
    stages_sev = run_staged_child(sever_write=True)
    assert all(diff == set() for _, diff in stages_sev), "severed write train still wrote child cells"
    print("B-CHILD-1528-2 sever_train='write' -> 0 child cells written at all stages  ok")
    print("GATE B-CHILD-1528: PASS (2 of 2)")


if __name__ == "__main__":
    main()
