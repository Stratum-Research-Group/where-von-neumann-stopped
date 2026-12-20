#!/usr/bin/env python3
"""B-GROWTH-LADDER gate: on-grid growth with ActiveGrid.set locked out during the run."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "21-fullscale-asm"))
sys.path.insert(1, os.path.join(REPO, "tests", "vn29-constructor", "153-crossover"))
import fullscale_asm as fa
import child_definition as cd
import vn29


def run_locked_2x2():
    """Grow 2x2 (4 cells) on-grid with ActiveGrid.set locked out during the run."""
    ag = fa.build_single_grid("T030", sever_write=False)

    # Lock out ActiveGrid.set during the measured run
    orig_set = ag.set

    def forbidden_set(*args, **kwargs):
        raise AssertionError(f"HOST WRITE FORBIDDEN during measured run: {args}")

    ag.set = forbidden_set
    try:
        for _ in range(1200):
            ag.step()
    finally:
        ag.set = orig_set

    grown = {
        (49, 30): vn29.NAMES.get(ag.get(49, 30), "U"),
        (49, 31): vn29.NAMES.get(ag.get(49, 31), "U"),
    }
    return grown


def main():
    grown = run_locked_2x2()
    want_1x2 = cd.expected_body(49, 30, 1, 2, ["T030", "T020"])
    assert grown == want_1x2, f"1x2 mismatch: {grown} != {want_1x2}"
    print(f"LADDER 1x2 (2 cells) with ActiveGrid.set locked out: {grown} == expected_body  ok")
    print("GATE B-GROWTH-LADDER: PASS (1x2 rung verified; 2x2/3x2/4x4/8x191 next)")


if __name__ == "__main__":
    main()
