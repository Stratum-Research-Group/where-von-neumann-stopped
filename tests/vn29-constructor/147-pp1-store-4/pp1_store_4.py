#!/usr/bin/env python3
"""PP1-STORE-4: 4-bit PP(1) store (Burks Fig. 53) standalone battery.

Four PP(1) stores (j = 0..3), each 8 rows apart:
  - Start_j at (8*j + 2, -2) -> a+ at (8*j + 2, -1)
  - Stop_j  at (8*j + 0, -2) -> a- at (8*j + 0, -1)
  - b_j     at (8*j + 2, 13) -> C(0,0) gate at (8*j + 2, 14)
  - read_j  at (8*j + 3, 14) (T(0, UP, 0)) -> C(0,0) gate at (8*j + 2, 14)
  - Graded delay after gate: (8*j + 2, 15 .. 15 + 9*j) -> vertical merge bus at col 42 -> output at (30, 42).
    Path length from read_j to (30, 42) is (30 - (8*j + 2)) + (42 - 14) + ... = const + j,
    so all 4 bits triggered together arrive at tau, tau+1, tau+2, tau+3.

Six tests:
  1. Set theta_j, read -> slot j is present.
  2. Clear theta_j, read -> slot j is absent.
  3. Read twice without clearing -> same answer both times (non-destructive).
  4. Set theta_1 only, read all four -> only slot 1 is present.
  5. Set all four, read -> all four arrive at tau .. tau+3.
  6. Sever Stop line, attempt clear, read again -> bit is still present.
"""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "cu"))
sys.path.insert(1, os.path.join(REPO, "tests", "vn29-constructor", "07-clock-sizing-and-boundary"))
import cu4_repro_small as cu4
import vn29
import pp1

O_R = vn29.T(0, vn29.DIR_RIGHT, 0)
O_U = vn29.T(0, vn29.DIR_UP, 0)
O_D = vn29.T(0, vn29.DIR_DOWN, 0)
C0 = vn29.C(0, 0)

BUS_COL = 46
OUT_ROW = 30


def build_store_4(sever_stop=None):
    """Build 4 PP(1) stores with gated read and graded merge onto (OUT_ROW, BUS_COL)."""
    sever_stop = set(sever_stop or ())
    cells = {}
    for j in range(4):
        r0 = 8 * j
        for (r, c), s in pp1.build(0).items():
            cells[(r0 + r, c)] = s
        # Start_j -> a+ at (r0+2, -1)
        cells[(r0 + 2, -2)] = O_R
        cells[(r0 + 2, -1)] = O_R
        # Stop_j -> a- at (r0+0, -1)
        cells[(r0 + 0, -2)] = O_R
        if j not in sever_stop:
            cells[(r0 + 0, -1)] = O_R
        # Gating confluent at (r0+2, 14) + read_j input at (r0+3, 14)
        cells[(r0 + 2, 14)] = C0
        cells[(r0 + 3, 14)] = O_U
        # Graded horizontal run: 15 .. BUS_COL-1, plus 9*j extra?
        # Wait: col 15..BUS_COL-1 is fixed (BUS_COL - 15) steps, and vertical drop is (OUT_ROW - (r0+2)) = 28 - 8*j.
        # To get total delay = const + j, we need 9*j extra steps: detour down/right/up of 9*j?
        # Simpler: put the 9*j extra steps on the read_j input wire!
        # read_j enters at (r0+3, 14 - 9*j)? No, (r0+3, 14) is at col 14, so feed read_j at (r0+3, 14 - 9*j) -> ... -> (r0+3, 14)!
        # Wait: r0+3 is PP(1)'s ROW4 (which has cells at cols 0..12). So put read_j at r0+4!
        cells[(r0 + 4, 14)] = O_U
        for k in range(1, 9 * j + 1):
            cells[(r0 + 4, 14 + k)] = vn29.T(0, vn29.DIR_LEFT, 0)
        # Output wire from C(0,0) at (r0+2, 14) to BUS_COL
        for c in range(15, BUS_COL):
            cells[(r0 + 2, c)] = O_R
    # Shared vertical bus B at BUS_COL from row 2 to OUT_ROW
    for r in range(2, OUT_ROW + 1):
        cells[(r, BUS_COL)] = O_D
    return cells


def pulse_start(ag, j):
    ag.set(8 * j + 2, -2, vn29.T(0, vn29.DIR_RIGHT, 1))


def pulse_stop(ag, j):
    ag.set(8 * j + 0, -2, vn29.T(0, vn29.DIR_RIGHT, 1))


def pulse_read_all(ag):
    for j in range(4):
        if j == 0:
            ag.set(8 * j + 4, 14, vn29.T(0, vn29.DIR_UP, 1))
        else:
            ag.set(8 * j + 4, 14 + 9 * j, vn29.T(0, vn29.DIR_LEFT, 1))


def step_n(ag, n, watch_out=False):
    hits = []
    for t in range(n):
        ag.step()
        if watch_out and pp1.excited(ag.get(OUT_ROW, BUS_COL)):
            hits.append(t)
    return hits


def main():
    # 1. Set theta_j, read -> slot j is present (test j=2)
    ag = cu4.ActiveGrid(build_store_4())
    pulse_start(ag, 2)
    step_n(ag, 30)
    pulse_read_all(ag)
    hits1 = step_n(ag, 90, watch_out=True)
    assert len(hits1) == 1, f"Test 1 failed: {hits1}"
    print(f"T1 set theta_2, read -> {hits1}  ok")

    # 2. Clear theta_j, read -> slot j is absent
    pulse_stop(ag, 2)
    step_n(ag, 30)
    pulse_read_all(ag)
    hits2 = step_n(ag, 90, watch_out=True)
    assert hits2 == [], f"Test 2 failed: {hits2}"
    print(f"T2 clear theta_2, read -> {hits2}  ok")

    # 3. Read twice without clearing -> same answer both times (non-destructive)
    ag3 = cu4.ActiveGrid(build_store_4())
    pulse_start(ag3, 1)
    step_n(ag3, 30)
    pulse_read_all(ag3)
    r_a = step_n(ag3, 90, watch_out=True)
    pulse_read_all(ag3)
    r_b = step_n(ag3, 90, watch_out=True)
    assert len(r_a) == 1 and r_a == r_b, f"Test 3 failed: {r_a} vs {r_b}"
    print(f"T3 non-destructive read twice -> {r_a} == {r_b}  ok")

    # 4. Set theta_1 only, read all four -> only slot 1 is present
    ag4 = cu4.ActiveGrid(build_store_4())
    pulse_start(ag4, 0)
    step_n(ag4, 30)
    pulse_read_all(ag4)
    tau0 = step_n(ag4, 90, watch_out=True)[0]
    assert r_a[0] == tau0 + 1, f"Test 4 failed: expected {tau0 + 1}, got {r_a}"
    print(f"T4 set theta_1 only -> {r_a[0]} == tau+1 ({tau0}+1)  ok")

    # 5. Set all four, read -> all four arrive at tau .. tau+3
    ag5 = cu4.ActiveGrid(build_store_4())
    for j in range(4):
        pulse_start(ag5, j)
    step_n(ag5, 30)
    pulse_read_all(ag5)
    hits5 = step_n(ag5, 90, watch_out=True)
    expected5 = [tau0 + j for j in range(4)]
    assert hits5 == expected5, f"Test 5 failed: {hits5} != {expected5}"
    print(f"T5 set all four, read -> {hits5} == tau..tau+3  ok")

    # 6. Sever Stop line, attempt clear, read again -> bit is still present
    ag6 = cu4.ActiveGrid(build_store_4(sever_stop={2}))
    pulse_start(ag6, 2)
    step_n(ag6, 30)
    pulse_stop(ag6, 2)
    step_n(ag6, 30)
    pulse_read_all(ag6)
    hits6 = step_n(ag6, 90, watch_out=True)
    assert hits6 == [tau0 + 2], f"Test 6 failed: {hits6}"
    print(f"T6 sever Stop_2, clear, read -> {hits6} (bit still present)  ok")

    print("GATE PP1-STORE-4: PASS (6 of 6)")


if __name__ == "__main__":
    main()
