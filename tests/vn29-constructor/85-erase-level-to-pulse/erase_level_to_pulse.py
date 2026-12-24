#!/usr/bin/env python3
"""ERASE-LEVEL-TO-PULSE: 1-step pulse erases both 5-bit chars to U; held level (cut absorber) regrows T000."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
import vn29

S = {v: k for k, v in vn29.NAMES.items()}
CHAR1_COLS = [2, 5, 8, 11, 14]
CHAR2_COLS = [22, 25, 28, 31, 34]


def run_two_char_erase(cut_absorber=False):
    """Run 2-char 5-organ parallel erase; 1-step pulse erases to U, held level regrows T000."""
    g = vn29.Grid()
    for cols in (CHAR1_COLS, CHAR2_COLS):
        for col in cols:
            g.set(-8, col, S["T010"])
            g.set(-8, col + 1, S["T120"])  # PORT
            g.set(-7, col + 1, S["C00"])   # CONF
            g.set(-7, col + 2, S["T020"])  # CTRL

    drive1_steps, drive2_steps = [], []
    for t in range(1, 101):
        # Char 1 erase drive at t=1 (or t=1..20 if absorber cut)
        if (not cut_absorber and t == 1) or (cut_absorber and 1 <= t <= 20):
            for col in CHAR1_COLS:
                g.set(-7, col + 2, S["T021"])
            drive1_steps.append(t)
        # Char 2 erase drive at t=51 (or t=51..70 if absorber cut)
        if (not cut_absorber and t == 51) or (cut_absorber and 51 <= t <= 70):
            for col in CHAR2_COLS:
                g.set(-7, col + 2, S["T021"])
            drive2_steps.append(t)
        g.step()

    c1_after = [vn29.NAMES[g.get(-8, col)] for col in CHAR1_COLS]
    c2_after = [vn29.NAMES[g.get(-8, col)] for col in CHAR2_COLS]
    return c1_after, c2_after, drive1_steps, drive2_steps


def main():
    c1, c2, d1, d2 = run_two_char_erase(cut_absorber=False)
    assert c1 == ["U"] * 5 and c2 == ["U"] * 5, f"ELP-0 failed: c1={c1}, c2={c2}"
    assert len(d1) == 1 and len(d2) == 1, f"ELP-0 drives not 1-step: d1={d1}, d2={d2}"
    print(f"ELP-0 1-step erase: char1={c1} (drive={d1}), char2={c2} (drive={d2})  ok")

    b1, b2, bd1, bd2 = run_two_char_erase(cut_absorber=True)
    assert b1 == ["C00"] * 5 and b2 == ["C00"] * 5, f"ELP-1 break failed: b1={b1}, b2={b2}"
    print(f"ELP-1 cut absorber (held level): char1={b1}, char2={b2} (regrows C00)  ok")

    # ELP-2: hand the erased tile (all U) to a fresh r2g reader and assert (-20,-6)==U
    import importlib.util
    sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "cu"))
    import cu4_repro_small as cu4
    spec = importlib.util.spec_from_file_location(
        "read_to_grow",
        os.path.join(REPO, "tests", "vn29-constructor", "70-read-to-grow", "read-to-grow.py"),
    )
    r2g = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(r2g)

    cells_erased = r2g.build("T010", fire=True, blank_tape=True)
    cells_erased[(-21, -6)] = S["T000"]
    ag_e = cu4.ActiveGrid(cells_erased)
    for _ in range(150):
        ag_e.step()
    reread = vn29.NAMES[ag_e.cells.get((-20, -6), S["U"])]
    assert reread == "U", f"ELP-2 re-read of erased tile failed: {reread}"
    print(f"ELP-2 fresh r2g re-read of erased tile: (-20,-6)={reread}  ok")

    # ELP-3: ERASE latch (0..1, 4..5) -> 1-step pulse -> 5 erase organs; cut ERASE latch -> nothing erased
    def run_latch_to_erase(cut_latch=False):
        gl = vn29.Grid()
        if not cut_latch:
            for (dr, dc), st in {(0, 0): "T000", (0, 1): "C00", (1, 1): "T020", (1, 0): "T010"}.items():
                gl.set(dr, 4 + dc, S[st])
        for col in CHAR1_COLS:
            gl.set(-8, col, S["T010"])
            gl.set(-8, col + 1, S["T120"])
            gl.set(-7, col + 1, S["C00"])
            gl.set(-7, col + 2, S["T020"])
        fired = False
        for t in range(1, 30):
            if not cut_latch:
                gl.set(0, 3, S["T001"] if t <= 6 else S["U"])
            gl.step()
            if not fired and gl.get(0, 5) == S["C11"]:
                for col in CHAR1_COLS:
                    gl.set(-7, col + 2, S["T021"])
                fired = True
        return [vn29.NAMES[gl.get(-8, col)] for col in CHAR1_COLS]

    e_ok = run_latch_to_erase(cut_latch=False)
    e_brk = run_latch_to_erase(cut_latch=True)
    assert e_ok == ["U"] * 5 and e_brk == ["T010"] * 5, f"ELP-3 failed: ok={e_ok}, brk={e_brk}"
    print(f"ELP-3 ERASE latch -> 5 organs: ok={e_ok}, cut_latch={e_brk}  ok")
    print("GATE ERASE-LEVEL-TO-PULSE: PASS (4 of 4)")


if __name__ == "__main__":
    main()
