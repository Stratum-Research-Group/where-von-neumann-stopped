#!/usr/bin/env python3
"""SEQ-READ-PAYLOAD: READ latch drives 70-read-to-grow scanner; deleting READ latch gives U."""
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

spec = importlib.util.spec_from_file_location(
    "read_to_grow",
    os.path.join(REPO, "tests", "vn29-constructor", "70-read-to-grow", "read-to-grow.py"),
)
r2g = importlib.util.module_from_spec(spec)
spec.loader.exec_module(r2g)


def run_read_payload(char, delete_read=False):
    """Build r2g with fire=False; drive scanner start (0,-4) from READ latch at (0..1, -7..-6)."""
    cells = r2g.build(char, fire=False, blank_tape=False)
    if not delete_read:
        for (r, c), st in {
            (0, -7): "T000", (0, -6): "C00", (1, -6): "T020", (1, -7): "T010",
            (0, -5): "T000", (0, -4): "T000",
        }.items():
            cells[(r, c)] = S[st]

    ag = cu4.ActiveGrid(cells)
    for t in range(1, 150):
        if not delete_read:
            ag.set(0, -8, S["T001"] if t == 1 else S["U"])
        ag.step()
    return vn29.NAMES[ag.cells.get((-20, -6), S["U"])]


def main():
    out_t010 = run_read_payload("T010", delete_read=False)
    out_0 = run_read_payload("0", delete_read=False)
    assert out_t010 == "T000" and out_0 == "T010", f"SRP-0 failed: T010->{out_t010}, 0->{out_0}"
    print(f"SRP-0 READ latch -> scanner: T010->{out_t010}, 0->{out_0}  ok")

    out_brk = run_read_payload("T010", delete_read=True)
    assert out_brk == "U", f"SRP-1 break failed: {out_brk}"
    print(f"SRP-1 delete READ latch: (-20,-6)={out_brk}  ok")

    # SRP-2: 1-shot pulse per phase (re-armed for char 2) -> 1 cell at -20, with -21 and -22 both U
    def run_oneshot_char(char):
        cells = r2g.build(char, fire=False, blank_tape=False)
        ag = cu4.ActiveGrid(cells)
        for t in range(1, 150):
            # 1-shot pulse at t=1 (re-armed per character)
            ag.set(0, -4, S["T001"] if t == 1 else S["T000"])
            ag.step()
        return [vn29.NAMES[ag.cells.get((r, -6), S["U"])] for r in (-20, -21, -22)]

    col_t010 = run_oneshot_char("T010")
    col_0 = run_oneshot_char("0")
    assert col_t010 == ["T000", "U", "U"], f"SRP-2 T010 column failed: {col_t010}"
    assert col_0 == ["T010", "T000", "U"], f"SRP-2 0 column failed: {col_0}"
    print(f"SRP-2 2-char 1-shot column: T010->{col_t010}, 0->{col_0}  ok")
    print("GATE SEQ-READ-PAYLOAD: PASS (3 of 3)")


if __name__ == "__main__":
    main()
