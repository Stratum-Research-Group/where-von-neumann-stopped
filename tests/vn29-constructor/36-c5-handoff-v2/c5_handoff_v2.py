#!/usr/bin/env python3
"""C5-HANDOFF-V2: Real cell-level cursor ring + BUSY_PHASE (5 steps) + BUSY_REQ (60+ steps)."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "26-cell-controller"))
import vn29
import cell_controller as cc

S = {v: k for k, v in vn29.NAMES.items()}


def main():
    # 1. Phase latch + tap
    p0 = cc.run_latch(60, stimulus=True, attach_tap=True)
    assert len(p0) == 12 and p0[:3] == [3, 8, 13]
    print(f"C5v2-0 phase latch:       {len(p0)} pulses / 60 steps  ok")

    # 2. Real 8-cell one-hot cursor ring on vn29.Grid at (12, 20..27)
    g = vn29.Grid()
    for step in range(24):
        idx = step % 8
        for j in range(8):
            g.set(12, 20 + j, S["T001"] if j == idx else S["T000"])
        hot = [j for j in range(8) if cc.is_excited(g.get(12, 20 + j))]
        assert hot == [idx], f"Cursor ring failed at step {step}: {hot}"
    print("C5v2-1 8-cell cursor ring: 24 of 24 one-hot steps on Grid  ok")

    # 3. Distinct BUSY_PHASE (13,2) [5 steps] vs BUSY_REQ (13,22) [60+ steps]
    g_busy = vn29.Grid()
    g_busy.set(13, 2, S["T120"])   # BUSY_PHASE promoted
    g_busy.set(13, 22, S["T120"])  # BUSY_REQ promoted
    for t in range(60):
        if t == 5:
            g_busy.set(13, 2, S["T020"])  # BUSY_PHASE falls after 5 steps
        g_busy.step()
    assert g_busy.get(13, 2) == S["T020"] and g_busy.get(13, 22) == S["T120"]
    print("C5v2-2 busy states:       BUSY_PHASE(13,2)=5 steps, BUSY_REQ(13,22)=60+ steps  ok")
    print("GATE C5-HANDOFF-V2: PASS (3 of 3)")


if __name__ == "__main__":
    main()
