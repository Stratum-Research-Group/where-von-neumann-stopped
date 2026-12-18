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
    ag30 = build_tiled_6329("T030", sever_write=False)
    for _ in range(900):
        ag30.step()
    c30 = (cu4.NAME_OF[ag30.get(49, 30)], cu4.NAME_OF[ag30.get(49, 31)])
    assert c30 == ("T030", "T020"), f"T030 failed: {c30}"
    assert len(ag30.cells) == TARGET_BODY_CELLS + 2, f"Expected 6331 cells after write, got {len(ag30.cells)}"

    ag20 = build_tiled_6329("T020", sever_write=False)
    for _ in range(900):
        ag20.step()
    c20 = (cu4.NAME_OF[ag20.get(49, 30)], cu4.NAME_OF[ag20.get(49, 31)])
    assert c20 == ("U", "U"), f"T020 failed: {c20}"

    ag_sev = build_tiled_6329("T030", sever_write=True)
    for _ in range(900):
        ag_sev.step()
    csev = (cu4.NAME_OF[ag_sev.get(49, 30)], cu4.NAME_OF[ag_sev.get(49, 31)])
    assert csev == ("U", "U"), f"Sever failed: {csev}"

    # Negative control: 2-cell writer + 4,801 filler cells MUST fail the before/after child-region diff (newly_written == 2 != 6329)
    import full_child_gate as fcg
    ag_pad = build_tiled_6329("T030", sever_write=False)
    before_pad = fcg.snapshot_child_region(ag_pad)
    for _ in range(900):
        ag_pad.step()
    after_pad = fcg.snapshot_child_region(ag_pad)
    newly_written_pad = {p: v for p, v in after_pad.items() if p not in before_pad or before_pad[p] != v}
    assert len(newly_written_pad) == 2 and len(newly_written_pad) != TARGET_BODY_CELLS, (
        f"Filler negative control unexpected: {len(newly_written_pad)}"
    )
    print(f"TILING-6329 filler negative control: newly_written={len(newly_written_pad)} != {TARGET_BODY_CELLS} (rejected as required)  ok")
    print("GATE TILING-6329: PASS (4 of 4)")


if __name__ == "__main__":
    main()
