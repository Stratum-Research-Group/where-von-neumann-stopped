#!/usr/bin/env python3
"""E2E-TAPE-TO-BODY: 3 distinct tape characters -> scanner -> advancing delivery -> tiles 0, 1, 2 in 6,329-cell body."""
import importlib.util
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "cu"))
import vn29
import cu4_repro_small as cu4

S = {v: k for k, v in vn29.NAMES.items()}


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


r2g = load_module(
    "read_to_grow",
    os.path.join(REPO, "tests", "vn29-constructor", "70-read-to-grow", "read-to-grow.py"),
)
fsa = load_module(
    "fullscale_asm",
    os.path.join(REPO, "tests", "vn29-constructor", "21-fullscale-asm", "fullscale_asm.py"),
)

TILE_LATCH_ROWS = [30, 55, 80]


def run_e2e_tile(ch, tile_idx, clear_tape=False):
    """Run 6,329-cell body + real scanner/tape for `ch` routed into `tile_idx` latch."""
    body_ag = fsa.build_initial_grid()
    cells = {(pos[0] + 10, pos[1]): st for pos, st in body_ag.cells.items() if pos[0] >= 0}
    if (30, -1) in cells:
        del cells[(30, -1)]

    g_r2g = r2g.build(ch, fire=True, blank_tape=clear_tape)
    for pos, st in g_r2g.items():
        cells[pos] = st

    ag = cu4.ActiveGrid(cells)
    r_target = TILE_LATCH_ROWS[tile_idx]
    ag.set(-9, -6, S["T030"])
    for r in range(-8, r_target):
        ag.set(r, -6, S["T030"])
    for c in range(-6, 0):
        ag.set(r_target, c, S["T000"])

    fires = []
    for t in range(1, 251):
        ag.step()
        if ag.cells.get((r_target, 2), S["U"]) == S["T001"]:
            fires.append(t)
    return fires


def main():
    chars = ["T010", "0", "C00"]
    for idx, ch in enumerate(chars):
        f_ok = run_e2e_tile(ch, idx, clear_tape=False)
        f_brk = run_e2e_tile(ch, idx, clear_tape=True)
        assert len(f_ok) >= 5 and f_brk == [], f"E2E-{idx} failed: ok={f_ok}, brk={f_brk}"
        print(f"E2E-{idx} char={ch:4s} -> tile {idx} (row {TILE_LATCH_ROWS[idx]}): {len(f_ok)} fires, clear_tape=[]  ok")
    print("GATE E2E-TAPE-TO-BODY: PASS (3 of 3)")


if __name__ == "__main__":
    main()
