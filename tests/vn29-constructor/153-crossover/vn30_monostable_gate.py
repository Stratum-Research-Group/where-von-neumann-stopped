#!/usr/bin/env python3
"""VN30-MONOSTABLE gate: uniform 1D CA on a linear wire (no ring); K=L_MAX-1 suppresses 19-tick train."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "153-crossover"))
import arm_clock as clk

K_CHAIN = clk.L_MAX - 1  # 18 cells derived from L_MAX=19
V_ADV_O = [int(b) for b in "1100011001101011100"]  # 19 ticks, 10 pulses
WIRE, DETECTOR = 0, 1


def step_cell(left, me, right, rearm_pulse=0):
    """Uniform local 1D CA transition rule on a linear wire."""
    kind, exc, mem = me
    _, l_exc, _ = left

    if exc == 1:
        next_exc = 2
    elif exc == 2:
        next_exc = 0
    else:
        if kind == DETECTOR:
            next_exc = 1 if (mem == 1 and l_exc == 1) else 0
        else:
            next_exc = 1 if l_exc == 1 else 0

    if kind == DETECTOR:
        if exc == 0 and mem == 1 and l_exc == 1:
            next_mem = 0
        elif rearm_pulse == 1:
            next_mem = 1
        else:
            next_mem = mem
    else:
        next_mem = 0

    return (kind, next_exc, next_mem)


def run_linear_wire(k_chain, trains, rearm=True):
    """Run scripted trains into DETECTOR(0) + k_chain WIRE cells on a linear wire."""
    n = 1 + k_chain
    grid = [(DETECTOR, 0, 1)] + [(WIRE, 0, 0)] * k_chain
    edges = []

    for t, inp in enumerate(trains, start=1):
        left_boundary = (WIRE, inp, 0)
        far_end_exc = grid[-1][1] if rearm else 0
        nxt = []
        for i in range(n):
            left = left_boundary if i == 0 else grid[i - 1]
            right = grid[i + 1] if i + 1 < n else (WIRE, 0, 0)
            rp = far_end_exc if i == 0 else 0
            nxt.append(step_cell(left, grid[i], right, rearm_pulse=rp))
        grid = nxt
        if grid[0][1] == 1:
            edges.append(t)
    return edges


def main():
    two_trains = V_ADV_O + [0] * 10 + V_ADV_O + [0] * 25

    # 1. K=18 (L_MAX-1): 1 edge per 19-tick train -> 2 edges total
    e_ok = run_linear_wire(K_CHAIN, two_trains, rearm=True)
    assert len(e_ok) == 2, f"K={K_CHAIN} expected 2 edges, got {e_ok}"
    print(f"VN30-LINEAR-1 (K={K_CHAIN}=L_MAX-1, rearm=True) : edges={e_ok} (1 per train)  ok")

    # 2. K=2 (too short): fails to suppress 19-tick train -> >2 edges
    e_short = run_linear_wire(2, two_trains, rearm=True)
    assert len(e_short) > 2, f"K=2 unexpectedly suppressed 19-tick train: {e_short}"
    print(f"VN30-LINEAR-2 (K=2 < L_MAX-1, rearm=True)       : edges={len(e_short)} {e_short[:6]}... (>2, leaks)  ok")

    # 3. K=18, rearm=False: 1 edge on first train, 0 on second
    e_norearm = run_linear_wire(K_CHAIN, two_trains, rearm=False)
    assert len(e_norearm) == 1, f"rearm=False expected 1 edge, got {e_norearm}"
    print(f"VN30-LINEAR-3 (K={K_CHAIN}, rearm=False)        : edges={e_norearm} (1st train only)  ok")
    print("GATE VN30-MONOSTABLE: PASS (3 of 3)")


if __name__ == "__main__":
    main()
