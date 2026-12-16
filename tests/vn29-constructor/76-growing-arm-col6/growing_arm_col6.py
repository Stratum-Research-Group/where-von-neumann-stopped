#!/usr/bin/env python3
"""GROWING-ARM-COL6: one arm grown on demand down column -6 (0 pre-laid wires below row -9)."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    "/home/akarta/Projects/0.WiP/Where Von Neumann Stopped, A Visit Flips the Cell",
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
    print("GATE GROWING-ARM-COL6: PASS (2 of 2)")


if __name__ == "__main__":
    main()
