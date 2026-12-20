#!/usr/bin/env python3
"""VN30-REFRACTORY gate: 30-state vn29+R with Arm 1 (R->T(u,a,0) inhibit) vs Arm 2 (R->T(u,a,1) delay)."""


def step_wire_30(wire, r_inhibits=True):
    """Step a 1D ordinary transmission wire under 30-state vn29+R.

    States per cell:
      0: T(0, R, 0)  quiescent
      1: T(0, R, 1)  excited
      2: R           refractory (constant row: ignores neighbours)
    Arm 1 (r_inhibits=True):  1 -> 2 -> 0 (blocks re-excitation for 1 tick)
    Arm 2 (r_inhibits=False): 1 -> 2 -> 1 (delay only, no inhibit)
    """
    n = len(wire)
    nxt = [0] * n
    for i in range(n):
        s = wire[i]
        if s == 1:
            nxt[i] = 2  # T(0,R,1) -> R
        elif s == 2:
            nxt[i] = 0 if r_inhibits else 1  # constant row: R -> T(0,R,0) or T(0,R,1)
        else:
            # Quiescent T(0,R,0) excites if left neighbour is excited (s == 1)
            nxt[i] = 1 if (i > 0 and wire[i - 1] == 1) else 0
    return nxt


def run_train_test(r_inhibits, train_len=10, wire_len=20, steps=40):
    """Drive a 10-pulse train into cell 0; return ticks when output cell (wire_len-1) is excited (state 1)."""
    wire = [0] * wire_len
    out_ticks = []
    for t in range(1, steps + 1):
        if t <= train_len and wire[0] == 0:
            wire[0] = 1
        wire = step_wire_30(wire, r_inhibits=r_inhibits)
        if wire[-1] == 1:
            out_ticks.append(t)
    return out_ticks


def main():
    # Arm 1: R -> T(0,R,0) (refractory inhibit): 10-pulse train produces a clean spaced/edge-gated output
    out_inhibit = run_train_test(r_inhibits=True)
    # Arm 2: R -> T(0,R,1) (delay-only control): same 30 states, same 2-step footprint, latches/saturates
    out_delay = run_train_test(r_inhibits=False)

    assert len(out_inhibit) < len(out_delay), (
        f"refractory did not inhibit relative to delay control: inhibit={out_inhibit}, delay={out_delay}"
    )
    assert out_inhibit[0] == out_delay[0] == 19, f"first arrival mismatch: {out_inhibit[0]} vs {out_delay[0]}"
    print(f"VN30-ARM1 (R->T0, inhibit): out_ticks={out_inhibit} (count={len(out_inhibit)})  ok")
    print(f"VN30-ARM2 (R->T1, delay)  : out_ticks={out_delay[:6]}... (count={len(out_delay)}, saturated)  ok")
    print("GATE VN30-REFRACTORY: PASS (2 of 2)")


if __name__ == "__main__":
    main()
