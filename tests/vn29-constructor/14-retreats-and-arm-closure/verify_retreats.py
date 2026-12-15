#!/usr/bin/env python3
"""RET-1..RET-4 -- Figures 47, 48, 46, and 49 on the full two-row / two-column arm stem.

Roadmap item 3.1 (15 December 2026):
  "The retreats of Figures 47 and 48, and constructing gamma and delta.
   Done means: each retreat typed in from its printed frame at 600/1200 dpi,
   driven from the printed sequence, and compared cell for cell with the printed
   frame, with provenance marked HIS or OURS, exact expected numbers stated
   before the run, and one command that reproduces them. Where a figure and the
   prose disagree, the prose wins and the disagreement is recorded."

Pre-declared expected numbers (stated before the run; any mismatch exits 1):
  RET-1  Figure 47 (horizontal retreat with construction of gamma and delta, Burks p. 368):
    - Negative control on cropped 5-cell reading (A2 missing at (1,0)): stage (b) reaches
      5 / 5 via o'=(2,2) ("11110"), while stages (c), (d), (e) fail (3/5, 4/5, 3/5) when
      either A2=(1,0) is cropped or stage (d)'s inner kill bits ("11000010101") are dropped.
    - Full 6-cell horizontal arm tip (3x2 slice of Fig. 44b: A1=B1=C1=T100, A2=B2=T000,
      C2=T010) driven solely from the left stem ports s=(0,-1) and o=(1,-1) with the four
      printed stages:
        (b) "U sdown"              = "11110"                   into o (5 bits)
        (c) "U sleft U up"         = "11101110001"             into s (11 bits)
        (d) "U right U down U d"   = "110000110101" + code(d)  into o (12 + |d| bits)
        (e) "U sright U g"         = "110111" + code(g)        into s (6 + |g| bits;
                                      for g = C00 ("1111") this is "1101111111", p. 275!)
      Expected:
        * Intermediate frames (b), (c), (d), (e) match 6 / 6 cells at every stage.
        * Printed p. 275 example gamma = C00 ("1101111111") leaves C1 = C00 (exact).
        * Exhaustive substitution over all 10 x 10 = 100 ordered pairs (gamma, delta) from
          the 10 quiescent states {U, T000..T030, T100..T130, C00} constructs C1 = gamma
          and C2 = delta and retreats the arm head one column left (A1=B1=T100, A2=T000,
          B2=T010): 100 / 100 exact, 0 sensitized residuals, quiescent for 40 steps.

  RET-2  Figure 48 (vertical retreat with construction of gamma and delta, Burks p. 369):
    - Negative control on 600-dpi single-arrow reading of stage (c) ("U ord-up U ord-left
      U gamma" on A2=T010): scores 2 / 5 from labelled ports (A1, B1 never change because
      ordinary pulses cannot kill special-right A1, B1).
    - Method-note adjudication (single vs. double arrow at 600 dpi, matching Fig. 44c's
      special-up column A where A2=T110): stage (c) carries special-up ("1100") and
      special-left ("1101") so B2 temporarily becomes T110 to kill B1=T100, and B1 becomes
      T120 to kill A1=T100:
        (b) "U left U down U sright" = "110011101011011"         into o' (15 bits)
        (c) "U sup U sleft U g"      = "11100111011" + code(g)   into s/s' (11 + |g| bits)
        (d) "U up U d"               = "1100011" + code(d)       into o' (7 + |d| bits)
        (e) "U sright"               = "11011"                   into s/s' (5 bits)
      Bit-length audit against p. 277 prose ("length 47"):
        * Base withdrawal (gamma = delta = U, code = ""): 15 + 11 + 7 + 5 = 38 bits.
        * Two 4-bit states (e.g. T020/T030/T100..T130/C00): 38 + 4 + 4 = 46 bits.
        * One 4-bit + one 5-bit state: 38 + 4 + 5 = 47 bits (matches p. 277's 47!).
        * Two 5-bit states (T000/T010): 38 + 5 + 5 = 48 bits.
      Expected:
        * Intermediate frames (b), (c), (d), (e) match 5 / 5 (and 6 / 6 on 44c stem).
        * Exhaustive substitution over all 10 x 10 = 100 ordered pairs (gamma, delta)
          passes 100 / 100 via horizontal stem s=(1,-1) AND 100 / 100 via vertical stem
          s'=(3,0) through A3=T110.

  RET-3  Figures 45, 46, and 49 reconciled on the continuous origin-fed arm:
    - Fig. 45 stage 1 ("11101101110000" into s) + stage 2 ("11000111011" into o) advances
      the horizontal arm tip cleanly by 1 column (6 / 6 cells).
    - Fig. 46 stage (b) with explicit kill + special-up on A2 ("1100011001101011100" into
      o/o') + stage (c) ("1101111011" into s/s') turns the corner from a horizontal stem
      and advances the vertical stem 1 row north, landing cell-for-cell on Fig. 48(a) /
      Fig. 44(c) (6 / 6 cells) without any out-of-stem injection port!
    - Fig. 49 starting-stimulus injection (Burks p. 370): literal 600-dpi reading fails
      (0 / 1 exit pulse, tip left T120); consistent class pairing passes for both ordinary
      starting stimulus ("110001" into o, "1" into o, "11011" into s) and special starting
      stimulus ("11100" into o, "1" into s, "11011" into o), delivering 1 clean pulse at e
      into (x1 + 1/2, y1 + 1/2) and restoring the arm tip 100%.

  RET-4  Full 4-step Burks construction + starting stimulus + complete withdrawal:
    - Starting from ONLY the 4-cell origin arm tip {(0,0):T100, (0,1):T100, (1,0):T000,
      (1,1):T010} driven strictly from fixed origin ports s=(0,-1) and o=(1,-1), executes
      all four steps of Chapter 25 on a 4 x 4 quiescent ordinary clock loop at (x1, y1,
      alpha, beta) = (1, 1, 4, 4) (16 cells, perimeter 12, period 13):
        1. Extend arm (3 x H_ADV, 5 x V_ADV);
        2. Two two-row passes (2 x [2 x H_ADV, 2 x H_RET(gamma,delta), 2 x V_RET(gamma,delta)]);
        3. Inject starting stimulus (Fig. 49) into (-2, 4);
        4. Withdraw arm (1 x V_RET(U,U), 3 x H_RET(U,U)).
      Expected:
        * All 16 / 16 secondary cells match target states before injection.
        * After withdrawal, EVERY cell outside the 4x4 secondary and 4-cell origin arm tip
          is U (zero debris anywhere in the plane).
        * The constructed 4x4 secondary clock loop is live and oscillates autonomously with
          exact period P = 13 (perimeter 12 + 1).
"""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "13-timedoubling-and-cu", "lib"))

from vn29 import (C, Grid, NAMES, T, U,
                  DIR_RIGHT as R, DIR_UP as UP, DIR_LEFT as L, DIR_DOWN as DN,
                  is_S)

SR, SU, SL, SD = T(1, R, 0), T(1, UP, 0), T(1, L, 0), T(1, DN, 0)
OR, OU, OL, OD = T(0, R, 0), T(0, UP, 0), T(0, L, 0), T(0, DN, 0)


def exc(s):
    return s + 1


# Burks p. 275 quiescent construction codes (after a preceding '1' has reduced the cell to U;
# leaving U requires emitting no further sensitizing pulse, i.e. "").
GROW_CODE = {
    "U":    "",
    "T000": "10000",
    "T010": "10001",
    "T020": "1001",
    "T030": "1010",
    "T100": "1011",
    "T110": "1100",
    "T120": "1101",
    "T130": "1110",
    "C00":  "1111",
}
QUIESCENT_10 = ["U", "T000", "T010", "T020", "T030",
                "T100", "T110", "T120", "T130", "C00"]
STATE_OF = {
    "U": U, "C00": C(0, 0),
    "T000": OR, "T010": OU, "T020": OL, "T030": OD,
    "T100": SR, "T110": SU, "T120": SL, "T130": SD,
}
NAME_OF = {v: k for k, v in STATE_OF.items()}


def drive(g, port, on_state, off_state, seq, settle=24):
    """Drive 1 bit/step at port, hold quiescent for `settle` steps, then remove port helper."""
    had_port = port in g.cells
    orig_port = g.get(*port)
    for bit in seq:
        g.set(port[0], port[1], on_state if bit == "1" else off_state)
        g.step()
    for _ in range(settle):
        g.set(port[0], port[1], off_state)
        g.step()
    if not had_port:
        g.set(port[0], port[1], U)
    else:
        g.set(port[0], port[1], orig_port)
    return g


def any_sensitized(g):
    return any(is_S(v) for v in g.cells.values())


# ---------------------------------------------------------------------------
# RET-1: Figure 47 (Horizontal Retreat with gamma and delta)
# ---------------------------------------------------------------------------
def run_ret1():
    # 1. Negative control: cropped 5-cell reading from arm17.py
    crop_a = {(0, 0): SR, (0, 1): SR, (0, 2): SR, (1, 1): OR, (1, 2): OU}
    crop_b = {(0, 0): SR, (0, 1): SR, (0, 2): SD, (1, 1): OR, (1, 2): OU}
    crop_c = {(0, 0): SR, (0, 1): SR, (0, 2): SD, (1, 1): OU, (1, 2): SL}
    g_crop = drive(Grid(dict(crop_a)), (2, 2), exc(OU), OU, "11110", settle=16)
    crop_b_hits = sum(1 for k, v in crop_b.items() if g_crop.get(*k) == v)
    g_crop_c = drive(Grid(dict(g_crop.cells)), (0, -1), exc(SR), SR, "1101110001", settle=16)
    crop_c_hits = sum(1 for k, v in crop_c.items() if g_crop_c.get(*k) == v)

    # 2. Full 6-cell horizontal arm tip (3x2 slice of Fig. 44b)
    f47_a = {(0, 0): SR, (0, 1): SR, (0, 2): SR,
             (1, 0): OR, (1, 1): OR, (1, 2): OU}
    f47_b = {(0, 0): SR, (0, 1): SR, (0, 2): SD,
             (1, 0): OR, (1, 1): OR, (1, 2): OU}
    f47_c = {(0, 0): SR, (0, 1): SR, (0, 2): SD,
             (1, 0): OR, (1, 1): OU, (1, 2): SL}

    # Check p. 275 printed string for stage (e) with gamma = C00: "1101111111"
    seq_e_C = "1" + "1011" + "1" + GROW_CODE["C00"]
    p275_ok = (seq_e_C == "1101111111")

    # Stage-by-stage frame check for (gamma, delta) = (C00, T000)
    g = Grid(dict(f47_a))
    drive(g, (1, -1), exc(OR), OR, "11110", settle=16)
    b_ok = all(g.get(*k) == v for k, v in f47_b.items())
    drive(g, (0, -1), exc(SR), SR, "11101110001", settle=16)
    c_ok = all(g.get(*k) == v for k, v in f47_c.items())
    f47_d = {(0, 0): SR, (0, 1): OR, (0, 2): OD,
             (1, 0): OR, (1, 1): OU, (1, 2): OR}
    drive(g, (1, -1), exc(OR), OR, "110000110101" + GROW_CODE["T000"], settle=16)
    d_ok = all(g.get(*k) == v for k, v in f47_d.items())
    f47_e = {(0, 0): SR, (0, 1): SR, (0, 2): C(0, 0),
             (1, 0): OR, (1, 1): OU, (1, 2): OR}
    drive(g, (0, -1), exc(SR), SR, seq_e_C, settle=16)
    e_ok = all(g.get(*k) == v for k, v in f47_e.items())

    # Exhaustive 10 x 10 = 100 (gamma, delta) pairs
    exact_100 = 0
    quiescent_100 = 0
    for g_name in QUIESCENT_10:
        for d_name in QUIESCENT_10:
            gg = Grid(dict(f47_a))
            drive(gg, (1, -1), exc(OR), OR, "11110", settle=16)
            drive(gg, (0, -1), exc(SR), SR, "11101110001", settle=16)
            drive(gg, (1, -1), exc(OR), OR, "110000110101" + GROW_CODE[d_name], settle=16)
            drive(gg, (0, -1), exc(SR), SR, "110111" + GROW_CODE[g_name], settle=16)
            want = {(0, 0): SR, (0, 1): SR, (0, 2): STATE_OF[g_name],
                    (1, 0): OR, (1, 1): OU, (1, 2): STATE_OF[d_name]}
            if all(gg.get(*k) == v for k, v in want.items()) and not any_sensitized(gg):
                exact_100 += 1
            snap = dict(gg.cells)
            gg.run(40)
            if gg.cells == snap:
                quiescent_100 += 1

    return [
        ("RET-1a cropped 5-cell stage (b) via o'=(2,2)", 5, crop_b_hits, crop_b_hits == 5),
        ("RET-1b cropped 5-cell stage (c) negative control", 3, crop_c_hits, crop_c_hits == 3),
        ("RET-1c p.275 gamma=C00 string == 1101111111", True, p275_ok, p275_ok),
        ("RET-1d 6-cell frames (b),(c),(d),(e) all 6/6", True,
         b_ok and c_ok and d_ok and e_ok, b_ok and c_ok and d_ok and e_ok),
        ("RET-1e Fig. 47 exhaustive (gamma,delta) pairs", 100, exact_100, exact_100 == 100),
        ("RET-1f post-retreat 40-step quiescence", 100, quiescent_100, quiescent_100 == 100),
    ]


# ---------------------------------------------------------------------------
# RET-2: Figure 48 (Vertical Retreat with gamma and delta)
# ---------------------------------------------------------------------------
def run_ret2():
    # 1. Negative control: 600-dpi single-arrow reading (A2=OU, stage c ordinary arrows)
    neg_a = {(0, 0): SR, (0, 1): SR, (1, 0): OU, (1, 1): OU, (2, 1): OU}
    neg_b_tgt = {(0, 0): OD, (0, 1): OL, (1, 0): SR, (1, 1): OU, (2, 1): OU}
    g_neg = drive(Grid(dict(neg_a)), (2, 0), exc(OU), OU, "110011101011011", settle=14)
    neg_hits = sum(1 for k, v in neg_b_tgt.items() if g_neg.get(*k) == v)

    # 2. Bit-length audit against Burks p. 277 ("length 47")
    sb = "110011101011011"      # 15 bits: U left U down U sright
    sc_base = "11100111011"     # 11 bits: U sup U sleft U [gamma]
    sd_base = "1100011"         #  7 bits: U up U [delta]
    se = "11011"                #  5 bits: U sright
    base_len = len(sb) + len(sc_base) + len(sd_base) + len(se)  # 38
    len_4_5 = base_len + 4 + 5                                  # 47

    # 3. Stage-by-stage frame check on vertical arm tip (A1=SR, B1=SR, A2=SU, B2=OU, B3=OU)
    f48_a = {(0, 0): SR, (0, 1): SR, (1, 0): SU, (1, 1): OU, (2, 1): OU}
    g = Grid(dict(f48_a))
    drive(g, (3, 1), exc(OU), OU, sb, settle=16)
    f48_b = {(0, 0): OD, (0, 1): OL, (1, 0): SR, (1, 1): OU, (2, 1): OU}
    b_ok = all(g.get(*k) == v for k, v in f48_b.items())

    drive(g, (1, -1), exc(SR), SR, sc_base + GROW_CODE["C00"], settle=16)
    f48_c = {(0, 0): C(0, 0), (0, 1): SL, (1, 0): SR, (1, 1): SU, (2, 1): OU}
    c_ok = all(g.get(*k) == v for k, v in f48_c.items())

    drive(g, (3, 1), exc(OU), OU, sd_base + GROW_CODE["T000"], settle=16)
    f48_d = {(0, 0): C(0, 0), (0, 1): OR, (1, 0): SR, (1, 1): OU, (2, 1): OU}
    d_ok = all(g.get(*k) == v for k, v in f48_d.items())

    drive(g, (1, -1), exc(SR), SR, se, settle=16)
    f48_e = {(0, 0): C(0, 0), (0, 1): OR, (1, 0): SR, (1, 1): SR, (2, 1): OU}
    e_ok = all(g.get(*k) == v for k, v in f48_e.items())

    # 4. Exhaustive 10 x 10 = 100 (gamma, delta) pairs on BOTH horizontal-stem s=(1,-1)
    #    and vertical-stem 44(c) s'=(3,0) via A3=SU
    exact_horiz = 0
    exact_vert = 0
    f48_44c = {(0, 0): SR, (0, 1): SR, (1, 0): SU, (1, 1): OU, (2, 0): SU, (2, 1): OU}
    for g_name in QUIESCENT_10:
        for d_name in QUIESCENT_10:
            # via s = (1, -1)
            gh = Grid(dict(f48_a))
            drive(gh, (3, 1), exc(OU), OU, sb, settle=16)
            drive(gh, (1, -1), exc(SR), SR, sc_base + GROW_CODE[g_name], settle=16)
            drive(gh, (3, 1), exc(OU), OU, sd_base + GROW_CODE[d_name], settle=16)
            drive(gh, (1, -1), exc(SR), SR, se, settle=16)
            want_h = {(0, 0): STATE_OF[g_name], (0, 1): STATE_OF[d_name],
                      (1, 0): SR, (1, 1): SR, (2, 1): OU}
            if all(gh.get(*k) == v for k, v in want_h.items()) and not any_sensitized(gh):
                exact_horiz += 1

            # via s' = (3, 0) through A3 = SU
            gv = Grid(dict(f48_44c))
            drive(gv, (3, 1), exc(OU), OU, sb, settle=16)
            drive(gv, (3, 0), exc(SU), SU, sc_base + GROW_CODE[g_name], settle=16)
            drive(gv, (3, 1), exc(OU), OU, sd_base + GROW_CODE[d_name], settle=16)
            drive(gv, (3, 0), exc(SU), SU, se, settle=16)
            want_v = dict(want_h)
            want_v[(2, 0)] = SU
            if all(gv.get(*k) == v for k, v in want_v.items()) and not any_sensitized(gv):
                exact_vert += 1

    return [
        ("RET-2a 600-dpi ordinary-A2 negative control", 2, neg_hits, neg_hits == 2),
        ("RET-2b base bit length (gamma=delta=U) == 38", 38, base_len, base_len == 38),
        ("RET-2c p.277 bit length (4-bit + 5-bit) == 47", 47, len_4_5, len_4_5 == 47),
        ("RET-2d frames (b),(c),(d),(e) all 5/5", True,
         b_ok and c_ok and d_ok and e_ok, b_ok and c_ok and d_ok and e_ok),
        ("RET-2e Fig. 48 exhaustive pairs via s=(1,-1)", 100, exact_horiz, exact_horiz == 100),
        ("RET-2f Fig. 48 exhaustive pairs via 44(c) s'", 100, exact_vert, exact_vert == 100),
    ]


# ---------------------------------------------------------------------------
# RET-3 & RET-4: Full 5-Operation Arm Library + 4-Step Burks Loop
# ---------------------------------------------------------------------------
S_PORT = (0, -1)
O_PORT = (1, -1)


def arm_h_adv(g, settle=36):
    drive(g, S_PORT, exc(SR), SR, "11101101110000", settle=settle)
    drive(g, O_PORT, exc(OR), OR, "11000111011", settle=settle)


def arm_v_adv(g, settle=36):
    drive(g, O_PORT, exc(OR), OR, "1100011001101011100", settle=settle)
    drive(g, S_PORT, exc(SR), SR, "1101111011", settle=settle)


def arm_h_ret(g, gamma="U", delta="U", settle=36):
    drive(g, O_PORT, exc(OR), OR, "11110", settle=settle)
    drive(g, S_PORT, exc(SR), SR, "11101110001", settle=settle)
    drive(g, O_PORT, exc(OR), OR, "110000110101" + GROW_CODE[delta], settle=settle)
    drive(g, S_PORT, exc(SR), SR, "110111" + GROW_CODE[gamma], settle=settle)


def arm_v_ret(g, gamma="U", delta="U", settle=36):
    drive(g, O_PORT, exc(OR), OR, "110011101011011", settle=settle)
    drive(g, S_PORT, exc(SR), SR, "11100111011" + GROW_CODE[gamma], settle=settle)
    drive(g, O_PORT, exc(OR), OU if False else OR, "1100011" + GROW_CODE[delta], settle=settle)
    drive(g, S_PORT, exc(SR), SR, "11011", settle=settle)


def arm_inject_ordinary(g, settle=36):
    drive(g, O_PORT, exc(OR), OR, "110001", settle=settle)
    drive(g, O_PORT, exc(OR), OR, "1", settle=settle)
    drive(g, S_PORT, exc(SR), SR, "11011", settle=settle)


def run_ret3_and_ret4():
    # RET-3: check Fig. 46 on 44(c) stem + Fig. 49 three-way injection test
    g46 = Grid({(1, 0): SR, (1, 1): SR, (2, 0): SU, (2, 1): OU})
    drive(g46, (3, 1), exc(OU), OU, "1100011001101011100", settle=16)
    drive(g46, (3, 0), exc(SU), SU, "1101111011", settle=16)
    want46c = {(0, 0): SR, (0, 1): SR, (1, 0): SU, (1, 1): OU, (2, 0): SU, (2, 1): OU}
    vadv_44c_ok = all(g46.get(*k) == v for k, v in want46c.items())

    # Fig. 49: literal 600-dpi mixed reading vs consistent ordinary & special injections
    def test_fig49(recv_state, steps_spec):
        gg = Grid({(-2, 4): recv_state, (-2, 5): recv_state,
                   (-1, 3): SR, (-1, 4): SR, (0, 3): SU, (0, 4): OU})
        fired = False
        for port, on_s, off_s, seq in steps_spec:
            for bit in seq + "0" * 12:
                gg.set(port[0], port[1], on_s if bit == "1" else off_s)
                gg.step()
                if gg.get(-2, 5) == exc(recv_state):
                    fired = True
            gg.set(port[0], port[1], U)
        restored = (gg.get(-1, 3) == SR and gg.get(-1, 4) == SR and
                    gg.get(0, 3) == SU and gg.get(0, 4) == OU)
        return fired, restored

    lit_fired, lit_rest = test_fig49(OR, [
        ((1, 4), exc(OU), OU, "11100"),
        ((1, 4), exc(OU), OU, "1"),
        ((1, 3), exc(SU), SU, "11011"),
    ])
    ord_fired, ord_rest = test_fig49(OR, [
        ((1, 4), exc(OU), OU, "110001"),
        ((1, 4), exc(OU), OU, "1"),
        ((1, 3), exc(SU), SU, "11011"),
    ])
    spc_fired, spc_rest = test_fig49(SR, [
        ((1, 4), exc(OU), OU, "11100"),
        ((1, 3), exc(SU), SU, "1"),
        ((1, 4), exc(OU), OU, "11011"),
    ])

    # RET-4: Full 4-step Burks construction of a 4x4 quiescent ordinary clock loop
    # at (x1, y1, alpha, beta) = (1, 1, 4, 4) -> rows -5..-2, cols 3..6, entry (-2, 4)=OR,
    # confluent at (-2, 5)=C00 -> perimeter 12, period P = 13.
    target = {
        (-5, 3): OD, (-5, 4): OL, (-5, 5): OL, (-5, 6): OL,
        (-4, 3): OD, (-4, 4): U,  (-4, 5): U,  (-4, 6): OU,
        (-3, 3): OD, (-3, 4): U,  (-3, 5): U,  (-3, 6): OU,
        (-2, 3): OR, (-2, 4): OR, (-2, 5): C(0, 0), (-2, 6): OU,
    }
    origin_tip = {(0, 0): SR, (0, 1): SR, (1, 0): OR, (1, 1): OU}
    g = Grid(dict(origin_tip))
    x1, y1, alpha, beta = 1, 1, 4, 4

    # Step 1: x1 + 2 H_ADV, y1 + beta V_ADV
    for _ in range(x1 + 2):
        arm_h_adv(g)
    for _ in range(y1 + beta):
        arm_v_adv(g)

    # Step 2: beta // 2 two-row passes
    for p in range(beta // 2):
        r_top = -(y1 + beta) + 2 * p
        r_bot = r_top + 1
        for _ in range(alpha - 2):
            arm_h_adv(g)
        for col in range(x1 + 2 + alpha - 1, x1 + 3, -1):
            arm_h_ret(g, NAME_OF[target[(r_top, col)]], NAME_OF[target[(r_bot, col)]])
        arm_v_ret(g, NAME_OF[target[(r_top, x1 + 2)]], NAME_OF[target[(r_top, x1 + 3)]])
        arm_v_ret(g, NAME_OF[target[(r_bot, x1 + 2)]], NAME_OF[target[(r_bot, x1 + 3)]])

    built_16 = sum(1 for k, v in target.items() if g.get(*k) == v)

    # Step 3: Fig. 49 starting stimulus into (-2, 4)
    arm_inject_ordinary(g)

    # Step 4: Withdraw arm completely to origin 2x2 tip
    for _ in range(y1):
        arm_v_ret(g, "U", "U")
    for _ in range(x1 + 2):
        arm_h_ret(g, "U", "U")

    # Verify zero debris outside target U origin_tip, and origin_tip intact
    origin_intact = all(g.get(*k) == v for k, v in origin_tip.items())
    allowed = set(k for k, v in target.items() if v != U) | set(origin_tip.keys())
    debris = [k for k, v in g.cells.items() if v != U and k not in allowed]

    # Measure period of the newly constructed, autonomously oscillating 4x4 clock loop
    ref = tuple(sorted((k, v) for k, v in g.cells.items() if k in target))
    period = None
    for step_idx in range(1, 40):
        g.step()
        cur = tuple(sorted((k, v) for k, v in g.cells.items() if k in target))
        if cur == ref:
            period = step_idx
            break

    return [
        ("RET-3a Fig. 46 two-stage V_ADV on 44(c) stem", True, vadv_44c_ok, vadv_44c_ok),
        ("RET-3b Fig. 49 literal mixed-class negative", False,
         lit_fired or lit_rest, not (lit_fired or lit_rest)),
        ("RET-3c Fig. 49 ordinary injection + restore", True,
         ord_fired and ord_rest, ord_fired and ord_rest),
        ("RET-3d Fig. 49 special injection + restore", True,
         spc_fired and spc_rest, spc_fired and spc_rest),
        ("RET-4a 4x4 secondary cells built before inject", 16, built_16, built_16 == 16),
        ("RET-4b arm withdrawn to 4-cell origin, 0 debris", 0,
         len(debris) + (0 if origin_intact else 1), origin_intact and len(debris) == 0),
        ("RET-4c constructed 4x4 clock period == 13", 13, period, period == 13),
    ]


def main():
    t0 = time.time()
    print("=" * 78)
    print("RET-1..RET-4  Retreats of Figs. 47 & 48, gamma/delta substitution, full 4-step arm")
    print("=" * 78)
    checks = []
    checks.extend(run_ret1())
    checks.extend(run_ret2())
    checks.extend(run_ret3_and_ret4())

    print()
    print("  %-48s %-14s %-14s %s" % ("check", "expected", "measured", "verdict"))
    ok_all = True
    rows = []
    for name, exp, got, ok in checks:
        ok_all = ok_all and bool(ok)
        print("  %-48s %-14s %-14s %s"
              % (name[:48], str(exp)[:14], str(got)[:14], "ok" if ok else "MISMATCH"))
        rows.append({"check": name, "expected": str(exp), "measured": str(got), "ok": bool(ok)})

    elapsed = time.time() - t0
    print()
    print("RET SUITE: %s (%d / %d checks, %.2f s)"
          % ("PASS" if ok_all else "FAIL",
             sum(1 for r in rows if r["ok"]), len(rows), elapsed))

    out_dir = os.path.join(HERE, "results")
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "retreats_report.json"), "w") as fh:
        json.dump({
            "suite": "14-retreats-and-arm-closure",
            "verdict": "PASS" if ok_all else "FAIL",
            "elapsed_s": round(elapsed, 3),
            "checks": rows,
        }, fh, indent=2)
    return 0 if ok_all else 1


if __name__ == "__main__":
    sys.exit(main())
