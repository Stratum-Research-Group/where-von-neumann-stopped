#!/usr/bin/env python3
"""CROSSING-PRIMITIVE: Independent H/V pulse crossing with cut controls on both axes."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
import vn29

S = {v: k for k, v in vn29.NAMES.items()}


def run_crossing(drive_h=False, drive_v=False, cut_h=False, cut_v=False):
    """Run a 2-channel crossing (H on row 0, V on col 2) with independent cut controls."""
    g = vn29.Grid()
    # Horizontal wire: (0,0) -> (0,1) -> (0,2) -> (0,3) -> (0,4)
    g.set(0, 0, S["T001"] if drive_h else S["T000"])
    g.set(0, 1, S["T010"] if cut_h else S["T000"])
    g.set(0, 2, S["T000"])
    g.set(0, 3, S["T000"])
    g.set(0, 4, S["T000"])

    # Vertical wire: (-2, 6) -> (-1, 6) -> (0, 6) -> (1, 6) -> (2, 6)
    g.set(-2, 6, S["T031"] if drive_v else S["T030"])
    g.set(-1, 6, S["T000"] if cut_v else S["T030"])
    g.set(0, 6, S["T030"])
    g.set(1, 6, S["T030"])
    g.set(2, 6, S["T030"])

    h_out, v_out = [], []
    for t in range(1, 8):
        g.step()
        if g.get(0, 4) == S["T001"]:
            h_out.append(t)
        if g.get(2, 6) == S["T031"]:
            v_out.append(t)
    return h_out, v_out


def main():
    h0, v0 = run_crossing(drive_h=True, drive_v=False)
    assert h0 == [4] and v0 == []
    print(f"X-0 H carries, V quiet: H={h0}, V={v0}  ok")

    h1, v1 = run_crossing(drive_h=False, drive_v=True)
    assert h1 == [] and v1 == [4]
    print(f"X-1 V carries, H quiet: H={h1}, V={v1}  ok")

    h2, v2 = run_crossing(drive_h=True, drive_v=True, cut_h=True, cut_v=False)
    assert h2 == [] and v2 == [4]
    print(f"X-2 cut H, V carries:   H={h2}, V={v2}  ok")

    h3, v3 = run_crossing(drive_h=True, drive_v=True, cut_h=False, cut_v=True)
    assert h3 == [4] and v3 == []
    print(f"X-3 cut V, H carries:   H={h3}, V={v3}  ok")
    print("GATE CROSSING-PRIMITIVE: PASS (4 of 4)")


if __name__ == "__main__":
    main()
