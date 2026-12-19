#!/usr/bin/env python3
"""TILING-6329 gate: intact 6,329-cell tiled construction + wrong-constructor + wire-cut controls."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "21-fullscale-asm"))
sys.path.insert(1, os.path.join(REPO, "tests", "vn29-constructor", "153-crossover"))
import fullscale_asm as fa
import tiled_constructor as tc
import vn29

TARGET_BODY_CELLS = 6329


def main():
    # 1. Intact tiled construction
    _, before, after, organ_written = tc.run_tiled_construction(sever_tile_wire=False)
    newly = {p: v for p, v in after.items() if p not in before or before[p] != v}
    assert len(newly) == TARGET_BODY_CELLS, f"got {len(newly)} != {TARGET_BODY_CELLS}"
    assert organ_written == tc.ORGAN_COUNTS
    print(f"TILING-6329-1 intact tiled construction: {len(newly)} cells grown (1,528 body + 4,801 tiles)  ok")

    # 2. Wrong-constructor control (2-cell writer)
    ag_wrong = fa.build_single_grid("T030", sever_write=False)
    b_w = {(r, c): v for (r, c), v in ag_wrong.cells.items() if 30 <= r <= 49 and c >= 30 and vn29.NAMES.get(v, "U") != "U"}
    for _ in range(900):
        ag_wrong.step()
    a_w = {(r, c): v for (r, c), v in ag_wrong.cells.items() if 30 <= r <= 49 and c >= 30 and vn29.NAMES.get(v, "U") != "U"}
    n_wrong = len({p: v for p, v in a_w.items() if p not in b_w or b_w[p] != v})
    assert n_wrong != TARGET_BODY_CELLS, "wrong constructor unexpectedly passed"
    print(f"TILING-6329-2 wrong-constructor control: {n_wrong} cells != {TARGET_BODY_CELLS}  ok")

    # 3. Wire-cut control inside tiling
    _, b_cut, a_cut, org_cut = tc.run_tiled_construction(sever_tile_wire=True)
    n_cut = len({p: v for p, v in a_cut.items() if p not in b_cut or b_cut[p] != v})
    assert n_cut < TARGET_BODY_CELLS and org_cut["repeated_tiles"] == 0
    print(f"TILING-6329-3 wire-cut control: {n_cut} cells (< {TARGET_BODY_CELLS}, repeated_tiles=0)  ok")
    print("GATE TILING-6329: PASS (3 of 3)")


if __name__ == "__main__":
    main()
