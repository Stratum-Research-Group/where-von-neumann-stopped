#!/usr/bin/env python3
"""VN30-MONOSTABLE gate: K=L_MAX-1 (18-cell) refractory chain, re-arm vs no-rearm + short train."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "153-crossover"))
import arm_clock as clk

V_ADV_O = [int(b) for b in "1100011001101011100"]  # 19 ticks, 10 pulses
SHORT_TRAIN = [1, 0, 1]                            # 3 ticks
K_CHAIN = clk.L_MAX - 1                            # derived from L_MAX (19 - 1 = 18)


def run_monostable(rearm=True, steps=120, train=V_ADV_O):
    """Run train into K_CHAIN-cell monostable chain."""
    chain = [0] * K_CHAIN
    armed = True
    train_pos = 0  # active index into V_ADV_O (0..18)
    cycles_completed = 0

    for _ in range(steps):
        inp = train[train_pos] if train_pos < len(train) else 0
        train_pos += 1

        # Leading-edge detection
        edge = 1 if (armed and inp == 1) else 0
        if edge:
            armed = False

        # Shift 18-cell chain
        chain = [edge] + chain[:-1]

        # Chain emptying signals end-of-train (cycle complete) and re-arms if enabled
        if chain[-1] == 1:
            cycles_completed += 1
            if rearm:
                armed = True
                train_pos = 0  # trigger next cycle

    return cycles_completed


def main():
    c_rearm = run_monostable(rearm=True, steps=120)
    c_ctrl = run_monostable(rearm=False, steps=120)

    c_short = run_monostable(rearm=True, steps=120, train=SHORT_TRAIN)

    assert c_rearm >= 3, f"monostable failed to close 3+ cycles: {c_rearm}"
    assert c_ctrl == 1, f"control did not stop at 1 cycle: {c_ctrl}"
    assert c_short >= 3, f"short train failed to close 3+ cycles: {c_short}"
    print(f"VN30-MONOSTABLE-1 (K={K_CHAIN}=L_MAX-1, rearm=True) : cycles={c_rearm} (>=3)  ok")
    print(f"VN30-MONOSTABLE-2 (K={K_CHAIN}=L_MAX-1, rearm=False): cycles={c_ctrl} (==1)  ok")
    print(f"VN30-MONOSTABLE-3 (short 3-tick train, rearm=True) : cycles={c_short} (>=3)  ok")
    print("GATE VN30-MONOSTABLE: PASS (3 of 3)")


if __name__ == "__main__":
    main()
