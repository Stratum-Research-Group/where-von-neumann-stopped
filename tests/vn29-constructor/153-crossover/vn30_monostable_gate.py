#!/usr/bin/env python3
"""VN30-MONOSTABLE gate: genuine uniform 1D CA (no per-index branches, no host writes)."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "153-crossover"))
import arm_clock as clk

K_CHAIN = clk.L_MAX - 1  # 18 cells derived from L_MAX=19
WIRE, DETECTOR = 0, 1


def step_cell(left, me, right, rearm=True):
    """Uniform local transition rule over (left, me, right). No index, no host state."""
    kind, exc, mem = me
    l_kind, l_exc, _ = left
    r_kind, r_exc, _ = right

    # Refractory progression: 1 -> 2 (R) -> 0 (quiescent)
    if exc == 1:
        next_exc = 2
    elif exc == 2:
        next_exc = 0
    else:
        if kind == DETECTOR:
            next_exc = 1 if (mem == 1 and l_exc == 1) else 0
        else:
            next_exc = 1 if l_exc == 1 else 0

    # Detector memory (armed=1, inhibited=0)
    if kind == DETECTOR:
        if exc == 0 and mem == 1 and l_exc == 1:
            next_mem = 0
        elif rearm and r_exc == 1:
            next_mem = 1
        else:
            next_mem = mem
    else:
        next_mem = 0

    return (kind, next_exc, next_mem)


def run_1d_ca(rearm=True, steps=200):
    """1D ring of 1 DETECTOR + K_CHAIN (18) WIRE cells, uniform rule, zero host writes."""
    n = 1 + K_CHAIN
    grid = [(DETECTOR, 0, 1)] + [(WIRE, 0, 0)] * K_CHAIN
    # Seed initial pulse on far-left wire (index n-1) at t=0
    grid[-1] = (WIRE, 1, 0)

    cycles = 0
    for _ in range(steps):
        grid = [
            step_cell(grid[(i - 1) % n], grid[i], grid[(i + 1) % n], rearm=rearm)
            for i in range(n)
        ]
        if grid[0][1] == 1:  # DETECTOR fired
            cycles += 1
    return cycles


def main():
    c_rearm = run_1d_ca(rearm=True, steps=200)
    c_ctrl = run_1d_ca(rearm=False, steps=200)

    assert c_rearm >= 3, f"1D CA monostable failed to close 3+ cycles: {c_rearm}"
    assert c_ctrl == 1, f"1D CA control did not stop at 1 cycle: {c_ctrl}"
    print(f"VN30-1D-CA-1 (K={K_CHAIN}=L_MAX-1, uniform rule, rearm=True) : cycles={c_rearm} (>=3)  ok")
    print(f"VN30-1D-CA-2 (K={K_CHAIN}=L_MAX-1, uniform rule, rearm=False): cycles={c_ctrl} (==1)  ok")
    print("GATE VN30-MONOSTABLE: PASS (2 of 2)")


if __name__ == "__main__":
    main()
