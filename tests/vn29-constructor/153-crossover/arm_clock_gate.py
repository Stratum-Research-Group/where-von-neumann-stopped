#!/usr/bin/env python3
"""ARM-CLOCK-GATE: the slot constants in arm_clock.py are measured, tight, and enforced at build time.

  AC-1  recompute the longest train per opcode type and overall (L_MAX) over five bodies
  AC-2  every body builds correctly at EVERY fixed slot from P_MIN to 40, and fails at every slot below it
        (so P_MIN is a measured threshold, and is the same on all five bodies)
  AC-3  recompute the worst structural tail (TAIL_MAX) and check SETTLE_STRUCT = L_MAX + TAIL_MAX
  AC-4  at the scheduled SLOT, and at SLOT - MARGIN, every body builds correctly (the margin is real)
  AC-5  tightness control: at P_MIN - 1 every body fails (the bound is not vacuous)
  AC-6  future-opcode control: a train longer than the bound is rejected by check_schedule at build time
Seconds-fast, so it can run on every commit.
"""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "cu"))
sys.path.insert(1, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
sys.path.insert(2, os.path.join(REPO, "tests", "vn29-constructor", "07-clock-sizing-and-boundary"))
sys.path.insert(3, os.path.dirname(os.path.abspath(__file__)))
import cu4_repro_small as c4
import vn29
import arm_clock as clk

ALL10 = ["T000", "T010", "T020", "T030", "T100", "T110", "T120", "T130", "C00", "U"]
BODIES = {
    "2x2":   (0, 0, 2, 2, ["T030", "T020", "T000", "T010"]),
    "3x2":   (0, 0, 3, 2, ["T030", "T020", "T000", "T010", "C00", "T000"]),
    "4x4":   (0, 0, 4, 4, ["T030", "T020", "T000", "T010"] * 4),
    "all10": (0, 0, 4, 4, ALL10 + ["T030", "T020", "T000", "T010", "T100", "C00"]),
    "x1y1":  (1, 1, 2, 2, ["T130", "T120", "C00", "T110"]),
}
ORIG = c4.drive_arm


def strip(v):
    if vn29.is_T(v):
        u, a, e = vn29.t_parts(v)
        return vn29.T(u, a, 0)
    return vn29.C(0, 0) if vn29.is_C(v) else v


def structure(ag):
    return frozenset((p, strip(v)) for p, v in ag.cells.items() if v != c4.U)


def builds_ok(P, args):
    def clocked(ag, port, on_s, off_s, seq, settle=32):
        if len(seq) > P:
            raise AssertionError("train longer than slot")
        return ORIG(ag, port, on_s, off_s, seq, P - len(seq))
    c4.drive_arm = clocked
    try:
        b, o, d, _ = c4.run_arm_construction(*args)
        return bool(b and o and d == 0)
    except Exception:
        return False
    finally:
        c4.drive_arm = ORIG


def measure_trains():
    """longest train per call site, and worst structural tail, over every body (reference settle of 32)."""
    longest, tail_max = {}, 0

    def rec(ag, port, on_s, off_s, seq, settle=32):
        nonlocal tail_max
        site = sys._getframe(1).f_code.co_name
        longest[site] = max(longest.get(site, 0), len(seq))
        ticks = []
        had, orig_state = port in ag.cells, ag.get(*port)
        for bit in seq:
            ag.set(port[0], port[1], on_s if bit == "1" else off_s)
            ag.step()
            ticks.append(structure(ag))
        for _ in range(settle):
            ag.set(port[0], port[1], off_s)
            ag.step()
            ticks.append(structure(ag))
        ag.set(port[0], port[1], orig_state if had else c4.U)
        final, k = ticks[-1], len(ticks)
        while k > 1 and ticks[k - 2] == final:
            k -= 1
        tail_max = max(tail_max, k - len(seq))
    c4.drive_arm = rec
    try:
        for args in BODIES.values():
            c4.run_arm_construction(*args)
    finally:
        c4.drive_arm = ORIG
    return longest, tail_max


def main():
    longest, tail_max = measure_trains()
    l_max = max(longest.values())
    assert l_max == clk.L_MAX, f"L_MAX measured {l_max}, arm_clock.py says {clk.L_MAX}"
    print(f"AC-1 longest train per opcode site (bits): {dict(sorted(longest.items()))}; overall {l_max} = L_MAX  ok")

    for name, args in BODIES.items():
        for P in range(19, 41):
            ok = builds_ok(P, args)
            assert ok == (P >= clk.P_MIN), f"{name}: slot {P} builds {'correctly' if ok else 'wrongly'}; P_MIN says {clk.P_MIN}"
    print(f"AC-2 all {len(BODIES)} bodies: correct at every slot {clk.P_MIN}..40, wrong at every slot 19..{clk.P_MIN - 1}  ok")

    assert tail_max == clk.TAIL_MAX, f"TAIL_MAX measured {tail_max}, arm_clock.py says {clk.TAIL_MAX}"
    assert clk.SETTLE_STRUCT == l_max + tail_max
    assert clk.SETTLE_STRUCT >= clk.P_MIN, "the structural bound must not be tighter than the empirical threshold"
    print(f"AC-3 worst structural tail {tail_max}: SETTLE_STRUCT = {l_max} + {tail_max} = {clk.SETTLE_STRUCT} >= P_MIN {clk.P_MIN}  ok")

    for name, args in BODIES.items():
        assert builds_ok(clk.SLOT, args), f"{name} fails at SLOT {clk.SLOT}"
        assert builds_ok(clk.SLOT - clk.MARGIN, args), f"{name} fails at SLOT - MARGIN = {clk.SLOT - clk.MARGIN}"
    print(f"AC-4 every body builds correctly at SLOT {clk.SLOT} and at SLOT - MARGIN {clk.SLOT - clk.MARGIN}  ok")

    for name, args in BODIES.items():
        assert not builds_ok(clk.P_MIN - 1, args), f"{name} still builds at P_MIN - 1: the bound is not tight"
    print(f"AC-5 at P_MIN - 1 = {clk.P_MIN - 1} every body fails: the measured bound is tight  ok")

    assert clk.check_schedule([l_max])
    try:
        clk.check_schedule([l_max + 1])
    except AssertionError as e:
        print(f"AC-6 a {l_max + 1}-bit train is rejected at build time: {e}  ok")
    else:
        raise SystemExit("AC-6 failed: a train longer than the bound was accepted")
    print("GATE ARM-CLOCK: PASS (6 of 6)")


if __name__ == "__main__":
    main()
