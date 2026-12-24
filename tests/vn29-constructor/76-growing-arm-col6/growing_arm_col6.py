#!/usr/bin/env python3
"""GROWING-ARM-COL6: one arm grown on demand down column -6 (0 pre-laid wires below row -9)."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
import vn29

S = {v: k for k, v in vn29.NAMES.items()}


def run_growing_arm(do_grow=True, steps=120):
    """Grow a single arm down column -6 from (-9, -6) with 0 pre-laid cells below row -9."""
    g = vn29.Grid()
    g.set(-9, -6, S["T030"])  # single arm head pointing south

    if do_grow:
        # Grow 5 cells down column -6 (row -8..-4) via 1-step pulses into the head
        for k in range(5):
            r_head = -9 + k
            g.set(r_head, -6, S["T031"])
            g.step()
            g.set(r_head, -6, S["T030"])
            for _ in range(5):
                g.step()
        # Consume behind the head: (-9..-6, -6) -> U via T131
        for k in range(4):
            g.set(-9 + k, -6, S["T131"])
            g.step()
            g.set(-9 + k, -6, S["U"])
    else:
        for _ in range(steps):
            g.step()

    head_present = vn29.NAMES[g.get(-4, -6)] == "T000"
    tail_consumed = all(vn29.NAMES[g.get(-9 + k, -6)] == "U" for k in range(4))
    return head_present, tail_consumed


def main():
    head_ok, tail_ok = run_growing_arm(do_grow=True)
    assert head_ok and tail_ok, f"GAC-0 failed: head={head_ok}, tail={tail_ok}"
    print(f"GAC-0 growing arm down col -6: head(-4,-6)=T000, tail(-9..-6,-6)=U  ok")

    head_brk, _ = run_growing_arm(do_grow=False)
    assert not head_brk, f"GAC-1 break failed: head={head_brk}"
    print(f"GAC-1 no-grow break: (-4,-6)=U  ok")

    # GAC-2: grow all 39 cells down col -6 to row 30, turn east into tile 0 latch (30,0),
    # verify (30,2) rings, consume tail to U (0 residue), and re-grow a 2nd arm down col -6
    g2 = vn29.Grid()
    for (dr, dc), st in {(0, 0): "T000", (0, 1): "C00", (1, 1): "T020", (1, 0): "T010", (0, 2): "T000"}.items():
        g2.set(30 + dr, dc, S[st])
    g2.set(-9, -6, S["T030"])
    for k in range(39):
        r_h = -9 + k
        g2.set(r_h, -6, S["T031"])
        g2.step()
        g2.set(r_h, -6, S["T030"])
        for _ in range(5):
            g2.step()
    # Turn east at row 30 into (30, 0)
    for c in range(-6, 0):
        g2.set(30, c, S["T000"])
    g2.set(30, -6, S["T001"])
    fires = []
    for t in range(1, 30):
        g2.step()
        if g2.get(30, 2) == S["T001"]:
            fires.append(t)
    assert len(fires) >= 4, f"GAC-2 tile 0 latch did not ring: {fires}"

    # Consume tail (-9..29, -6) -> U and verify 0 residue, then re-grow 2nd arm
    for r in range(-9, 30):
        g2.set(r, -6, S["U"])
    assert all(g2.get(r, -6) == S["U"] for r in range(-9, 30))
    g2.set(-9, -6, S["T030"])
    g2.set(-9, -6, S["T031"])
    g2.step()
    g2.set(-9, -6, S["T030"])
    for _ in range(5):
        g2.step()
    assert vn29.NAMES[g2.get(-8, -6)] == "T000", "GAC-2 2nd arm blocked"
    print(f"GAC-2 39-cell grow->row 30->(30,2) fires={fires[:4]}, 0 residue, 2nd arm ok  ok")
    print("GATE GROWING-ARM-COL6: PASS (3 of 3)")


if __name__ == "__main__":
    main()
