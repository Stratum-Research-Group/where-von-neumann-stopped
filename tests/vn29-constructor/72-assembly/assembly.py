#!/usr/bin/env python3
"""ASSEMBLY: 6,329-cell two-organ body + tape + cu4 scanner + west-end delivery on one grid."""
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


def build_assembled_grid(char="T010", with_pulse=True, clear_tape=False):
    """Build one grid carrying the 6,329-cell body (rows >= 0) + tape/scanner/delivery (rows <= -5)."""
    body_ag = fsa.build_initial_grid()
    # Keep only the 6,329-cell body (rows >= 0) and kick at (20, -1), shifted by +10 rows to clear r2g
    cells = {(pos[0] + 10, pos[1]): st for pos, st in body_ag.cells.items() if pos[0] >= 0}
    body_count = sum(1 for pos in cells if pos != (30, -1))
    assert body_count == 6329, f"Expected 6329 body cells, got {body_count}"

    # Build the real scanner + tape + west-end delivery (rows -20..-5) on the same grid
    g_r2g = r2g.build(char, fire=with_pulse, blank_tape=clear_tape)
    for pos, st in g_r2g.items():
        assert pos not in cells, f"Collision at {pos}"
        cells[pos] = st
    return cu4.ActiveGrid(cells)


def main():
    # ASM-0: real character T010 read off row -8 grows (-20, -6) = T000 on the assembled grid
    ag = build_assembled_grid(char="T010", with_pulse=True, clear_tape=False)
    for _ in range(300):
        ag.step()
    off = vn29.NAMES[ag.cells.get((-20, -6), S["U"])]
    assert off == "T000", f"ASM-0 failed: (-20, -6) is {off}, expected T000"
    print(f"ASM-0 assembled grid (6329 body + scanner + delivery): (-20,-6)={off} at t=300  ok")

    # ASM-1: break on the tape (row -8 cleared, start pulse kept) -> U
    ag_notape = build_assembled_grid(char="T010", with_pulse=True, clear_tape=True)
    for _ in range(300):
        ag_notape.step()
    off_nt = vn29.NAMES[ag_notape.cells.get((-20, -6), S["U"])]
    assert off_nt == "U", f"ASM-1 failed: (-20, -6) is {off_nt}, expected U"
    print(f"ASM-1 break on tape (row -8 cleared): (-20,-6)={off_nt}  ok")

    # ASM-2: break on the read (start pulse removed) -> U
    ag_nopulse = build_assembled_grid(char="T010", with_pulse=False, clear_tape=False)
    for _ in range(300):
        ag_nopulse.step()
    off_np = vn29.NAMES[ag_nopulse.cells.get((-20, -6), S["U"])]
    assert off_np == "U", f"ASM-2 failed: (-20, -6) is {off_np}, expected U"
    print(f"ASM-2 break on read (no start pulse): (-20,-6)={off_np}  ok")

    # ASM-3: exact 14-character state map (6 classes, not a loose distinct-count check)
    expected_14 = {
        "0": "T010", "1": "T020", ",": "T020", ".": "T030", "U": "T030",
        "T000": "U", "T010": "T000", "T020": "U", "T030": "T000",
        "T100": "U", "T110": "T000", "T120": "U", "T130": "T000", "C00": "C00",
    }
    out_map = {}
    for ch in expected_14:
        ag_ch = build_assembled_grid(char=ch, with_pulse=True, clear_tape=False)
        for _ in range(300):
            ag_ch.step()
        out_map[ch] = vn29.NAMES[ag_ch.cells.get((-20, -6), S["U"])]
    assert out_map == expected_14, f"ASM-3 failed:\n  got:      {out_map}\n  expected: {expected_14}"
    print(f"ASM-3 exact 14-char state map (6 classes): {len(set(out_map.values()))} classes, 14/14 exact  ok")

    # ASM-4: route (-9,-5) -> (-9..-6..29,-6) -> (30,-6..-1) -> (30,0) tile 0 latch (no t=0 kick!)
    def run_into_body(clear_tape=False):
        ag_b = build_assembled_grid(char="T010", with_pulse=True, clear_tape=clear_tape)
        if (30, -1) in ag_b.cells:
            del ag_b.cells[(30, -1)]  # remove t=0 kick so only tape delivery drives tile 0's latch
        path = [(r, -6) for r in range(-8, 30)] + [(30, c) for c in range(-6, 0)]
        for pos in path:
            assert pos not in ag_b.cells, f"Path collision at {pos}"
        ag_b.set(-9, -6, S["T030"])
        for r in range(-8, 30):
            ag_b.set(r, -6, S["T030"])
        for c in range(-6, 0):
            ag_b.set(30, c, S["T000"])
        fires = []
        for t in range(1, 201):
            ag_b.step()
            if ag_b.cells.get((30, 2), S["U"]) == S["T001"]:
                fires.append(t)
        return fires

    fires_ok = run_into_body(clear_tape=False)
    fires_notape = run_into_body(clear_tape=True)
    assert len(fires_ok) >= 5 and fires_notape == [], (
        f"ASM-4 failed: fires_ok={fires_ok}, fires_notape={fires_notape}"
    )
    print(f"ASM-4 tile 0 latch (30,2) fires: delivery={fires_ok[:5]}... ({len(fires_ok)} fires), clear_tape={fires_notape}  ok")
    print("GATE ASSEMBLY: PASS (5 of 5)")


if __name__ == "__main__":
    main()
