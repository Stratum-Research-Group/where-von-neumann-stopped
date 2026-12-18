#!/usr/bin/env python3
"""PHASE-RING-ROM-TEST: 8-phase one-hot ring + ROM boundary stability, checked at every tick."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    "/home/akarta/Projects/0.WiP/Where Von Neumann Stopped, A Visit Flips the Cell",
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "cu"))
sys.path.insert(1, os.path.join(REPO, "tests", "vn29-constructor", "07-clock-sizing-and-boundary"))
import cu4_repro_small as cu4
import vn29
import pp1


def build_ring_and_rom(inject_extra=False):
    # 24-cell one-hot ring: r=0 (c=0..6 O_R), c=7 (r=0..4 O_D), r=5 (c=7..1 O_L), c=0 (r=5..1 O_U)
    cells = {}
    ring = []
    for c in range(0, 7):
        cells[(0, c)] = vn29.T(0, vn29.DIR_RIGHT, 0); ring.append((0, c))
    for r in range(0, 5):
        cells[(r, 7)] = vn29.T(0, vn29.DIR_DOWN, 0); ring.append((r, 7))
    for c in range(7, 0, -1):
        cells[(5, c)] = vn29.T(0, vn29.DIR_LEFT, 0); ring.append((5, c))
    for r in range(5, 0, -1):
        cells[(r, 0)] = vn29.T(0, vn29.DIR_UP, 0); ring.append((r, 0))

    cells[(0, 0)] = vn29.T(0, vn29.DIR_RIGHT, 1)
    if inject_extra:
        cells[(5, 7)] = vn29.T(0, vn29.DIR_LEFT, 1)

    # 8 phase taps spaced 3 steps apart along the 24-cell ring
    taps = [ring[i * 3] for i in range(8)]
    return cu4.ActiveGrid(cells), ring, taps


def main():
    # 1. Intact 8-phase ring: 1 hot cell at EVERY tick, strict 0..7 order, <=1 ROM tap active per tick
    ag, ring, taps = build_ring_and_rom(inject_extra=False)
    order = []
    for t in range(1, 73):  # 3 full cycles of 24
        ag.step()
        hot = [p for p in ring if pp1.excited(ag.get(*p))]
        assert len(hot) == 1, f"t={t}: expected 1 hot cell, got {len(hot)} ({hot})"
        active_taps = [idx for idx, tp in enumerate(taps) if pp1.excited(ag.get(*tp))]
        assert len(active_taps) <= 1, f"t={t}: multiple ROM taps active {active_taps}"
        if active_taps:
            order.append(active_taps[0])
    assert order == [1, 2, 3, 4, 5, 6, 7, 0] * 3, f"Bad 8-phase order: {order}"
    print(f"RING-1 (8-phase): 1 hot cell at all 72 ticks, <=1 tap/tick, order=0..7 x3  ok")

    # 2. Negative control: extra pulse injected on 8-phase ring -> caught at t=1
    ag_bad, ring_bad, _ = build_ring_and_rom(inject_extra=True)
    caught = False
    for t in range(1, 10):
        ag_bad.step()
        if len([p for p in ring_bad if pp1.excited(ag_bad.get(*p))]) != 1:
            caught = True
            break
    assert caught, "RING-2 failed: two-hot 8-phase ring was not caught"
    print("RING-2 (8-phase) two-hot negative control: caught at t=1  ok")
    print("GATE PHASE-RING-ROM-8: PASS (2 of 2)")


if __name__ == "__main__":
    main()
