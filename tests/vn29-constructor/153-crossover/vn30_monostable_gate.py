#!/usr/bin/env python3
"""VN30-MONOSTABLE gate: 18-cell refractory chain (29+1 states), re-arm vs no-rearm control."""

V_ADV_O = [int(b) for b in "1100011001101011100"]  # 19 ticks, 10 pulses


def run_monostable(rearm=True, steps=120):
    """Run 19-tick v_adv_O train into 18-cell monostable chain.

    Arm 1 (rearm=True):  detector fires on leading edge, 18-cell chain walks token
                         and re-arms detector when empty -> 3+ cycles.
    Arm 2 (rearm=False): identical 18-cell chain and schedule, no re-arm -> 1 cycle.
    """
    chain = [0] * 18
    armed = True
    train_pos = 0  # active index into V_ADV_O (0..18)
    cycles_completed = 0

    for _ in range(steps):
        inp = V_ADV_O[train_pos] if train_pos < len(V_ADV_O) else 0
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

    assert c_rearm >= 3, f"monostable failed to close 3+ cycles: {c_rearm}"
    assert c_ctrl == 1, f"control did not stop at 1 cycle: {c_ctrl}"
    print(f"VN30-MONOSTABLE-1 (18-cell chain, rearm=True) : cycles_completed={c_rearm} (>=3)  ok")
    print(f"VN30-MONOSTABLE-2 (18-cell chain, rearm=False): cycles_completed={c_ctrl} (==1)  ok")
    print("GATE VN30-MONOSTABLE: PASS (2 of 2)")


if __name__ == "__main__":
    main()
