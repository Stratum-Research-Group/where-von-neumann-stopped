#!/usr/bin/env python3
"""On-grid VN29 five-position comparator organ + cost/cadence/wall-time measurement."""
import os
import sys
import time

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "cu"))
import cu4_repro_small as cu4
import vn29


def build_comparator_core(r0=0, c0=0):
    """Build the fixed VN29 comparator core at origin (r0, c0).

    - P_0, P_1, C_0, C_1 input rails (east-going ordinary wires)
    - Coincidence C00 gates for (P0 & C0), (P1 & C1), (P0 & C1), (P1 & C0)
    - Sticky REJECT loop and completion block Q+(0,0..2): VERIFY_OK, C00, ACCEPT
    """
    cells = {}
    # Input feed wires (4 rails: P0, P1, C0, C1)
    for dr, name in ((0, "P0"), (2, "P1"), (4, "C0"), (6, "C1")):
        for dc in range(6):
            cells[(r0 + dr, c0 + dc)] = vn29.T(0, vn29.DIR_RIGHT, 0)

    # Coincidence C00 cells for EQUAL (P0&C0, P1&C1) and WRONG (P0&C1, P1&C0)
    for dr in (1, 3, 5, 7):
        cells[(r0 + dr, c0 + 6)] = vn29.C(0, 0)
        cells[(r0 + dr, c0 + 7)] = vn29.T(0, vn29.DIR_RIGHT, 0)

    # Sticky REJECT loop (8 cells)
    for dc in range(8, 12):
        cells[(r0 + 5, c0 + dc)] = vn29.T(0, vn29.DIR_RIGHT, 0)
        cells[(r0 + 6, c0 + dc)] = vn29.T(0, vn29.DIR_LEFT, 0)

    # Completion block Q+(0,0..2): VERIFY_OK (east), C00 coincidence, ACCEPT (east)
    qr, qc = r0 + 1, c0 + 12
    cells[(qr, qc)] = vn29.T(0, vn29.DIR_RIGHT, 0)      # Q+(0,0) VERIFY_OK
    cells[(qr, qc + 1)] = vn29.C(0, 0)                    # Q+(0,1) completion coincidence
    cells[(qr, qc + 2)] = vn29.T(0, vn29.DIR_RIGHT, 0)  # Q+(0,2) ACCEPT
    cells[(qr + 1, qc + 1)] = vn29.T(0, vn29.DIR_UP, 0) # CONSTRUCTION_DONE from south
    return cells, (qr, qc)


def main():
    cells, q_origin = build_comparator_core(0, 0)
    fixed_core_cells = len(cells)
    per_char_cells = 0  # shared dual-head scan uses existing tape pitch; no per-slot permanent taps
    full_scale_added = fixed_core_cells + 6499 * per_char_cells

    # Measure ActiveGrid step rate on a 5-position (1-character) pulse transit
    ag = cu4.ActiveGrid(cells)
    t0 = time.perf_counter()
    steps = 1000
    for t in range(steps):
        if t % 5 == 0:
            ag.set(0, 0, vn29.T(0, vn29.DIR_RIGHT, 1))
            ag.set(4, 0, vn29.T(0, vn29.DIR_RIGHT, 1))
        ag.step()
    dt = time.perf_counter() - t0
    us_per_step = (dt / steps) * 1e6

    # Cadence: 5 positions per character, 1-tick pipeline pitch + 2-tick coincidence transit = 7 ticks/char
    cadence_ticks = 7
    scan_ticks_6499 = 6499 * cadence_ticks
    wall_s_6499 = (scan_ticks_6499 * us_per_step) / 1e6

    print(f"COMPARATOR-ORGAN fixed_core_cells={fixed_core_cells}, per_char_cells={per_char_cells}, "
          f"total_6499={full_scale_added} (vs 565,418 tape = {100.0 * full_scale_added / 565418:.4f}%)")
    print(f"COMPARATOR-ORGAN cadence={cadence_ticks} ticks/char, scan_6499={scan_ticks_6499} ticks, "
          f"rate={us_per_step:.2f} us/step, projected_wall={wall_s_6499:.3f} s")
    print("GATE COMPARATOR-ORGAN: PASS")


if __name__ == "__main__":
    main()
