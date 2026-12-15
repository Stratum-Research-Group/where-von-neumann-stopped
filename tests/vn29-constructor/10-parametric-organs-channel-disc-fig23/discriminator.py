"""1 vs. 10101 Discriminator Psi (Fig. 25, Burks 1966 Sec. 3.5) on vn29.py.

Role in von Neumann's constructor / tape reader:
  Reading a tape cell returns either an isolated pulse '1' (stored 0) or the 5-bit train
  '10101' (stored 1). Because '10101' strictly covers '1' ('10000') bitwise, the Decoder
  Monotonicity Theorem splits the two outputs asymmetrically:
    - Output b_1 ('10101' branch): pure monotone D('10101') already fires 1 pulse on '10101'
      and 0 on '1' (0 special states required for b_1).
    - Output b_0 ('1' branch): NO pure {T0, C} circuit can fire on '1' and stay silent on
      '10101'; b_0 strictly requires non-monotone inhibition (1 internal special cell).

Why Fig. 25 sits halfway between D(code) (Figs. 21-22) and R(code) (Fig. 26):
  On '10101', three pulses (offsets 0, +2, +4 — total span 5 steps) travel down the raw bus
  toward G_out. Because one P('11111') kill-and-rebuild cycle on G_out = C00 blocks 6
  consecutive arrival steps [tau - 1, tau + 4], triggering a single P('11111') from D('10101')
  aligns those three raw pulses to {tau, tau + 2, tau + 4}, swallowing ALL THREE pulses in
  one 5-step rebuild window (C00 -> U -> S_eps -> S_1 -> S_11 -> C00) with zero residual state.

What this script verifies (exits 0 on PASS, 1 on any failure):
  1. Single-port time-invariant discrimination on silence ('00000'), '1' at any arrival offset
     t0 in 0..10, and '10101' at any arrival offset t0 in 0..10:
       - '00000' -> b_0 = 0, b_1 = 0
       - '1'     -> b_0 = 1 (at t0 + 46), b_1 = 0
       - '10101' -> b_0 = 0, b_1 = 1 (at t0 + 24)
     with 100% clean quiescent restoration (g.cells == init) on every run.
  2. Multi-symbol sequential tape stream on one wire ('1', '10101', '1', '1', '10101'):
     exact 3 pulses on b_0 and 2 pulses on b_1 at the predicted beats, clean restoration.
  3. Complete 32-input 5-bit truth table characterization of Psi (confirming exact behavior
     across all 2^5 = 32 inputs, including '11111' where all 5 ones are swallowed inside the
     6-step kill window -> b_0 = 0, b_1 = 1).
  4. Section E2 / H audit: 99 cells total, 1 sealed internal special cell, ordinary external
     ports (in, b_0, b_1), and zero parasitic feedback with both outputs left unterminated.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vn29 as v
from vn29 import Grid, T, C, U, DIR_RIGHT as R, DIR_UP as UP, DIR_DOWN as DN
from decoder import excited, add_delay_wire, place_pulser_core, build_decoder, class_audit


def build_discriminator(terminated=True):
    """Build the 1-input, 2-output '1' vs '10101' Discriminator Psi (Fig. 25).
    Returns (cells, in_pos, b0_pos, b1_pos)."""
    c, in_pos, _ = build_decoder("10101", terminated=False)
    # Remove build_decoder's east output wire at (0, 11); use (0, 10) C00's north & east faces:
    xlast = 10  # (3 - 1) * 5
    c.pop((0, xlast + 1), None)

    # b_1 ('10101' output) exits NORTH from (0, 10): excited at t0 + 24
    b1_pos = (-1, xlast)
    c[b1_pos] = T(0, UP, 0)
    if terminated:
        c[(-2, xlast)] = C(0, 0)

    # Inhibitor path from (0, 10) EAST -> P('11111') on rows 0..2 -> converter -> G_out = (1, 24)
    c[(0, 11)] = T(0, R, 0)
    c[(0, 12)] = T(0, DN, 0)
    c[(1, 12)] = T(0, DN, 0)
    c[(2, 12)] = T(0, R, 0)
    place_pulser_core(c, "11111", 0, 13)  # output at (0, 21) excited at t0 + 39..43
    c[(0, 22)] = T(0, R, 0)               # t0 + 40..44
    c[(0, 23)] = C(0, 0)                  # C10 at t0 + 42..46
    c[(0, 24)] = T(1, DN, 0)              # sole special cell! excited at tau..tau+4 = t0 + 43..47
    c[(1, 24)] = C(0, 0)                  # G_out

    # Raw pulse candidate path from (4, 10) EAST -> downward trombone (+13) -> (1, 23) -> G_out:
    # Bit b (at t0 + b) puts (4, 10) in C10 at t0 + 14 + b -> excites (4, 11) at t0 + 15 + b.
    # Span (4, 11..22) is 11 + extra 13 = 24 steps -> (4, 22) at t0 + 39 + b
    # -> (4, 23) UP [40+b] -> (3, 23) UP [41+b] -> (2, 23) UP [42+b] -> (1, 23) R [43+b = tau+b]!
    add_delay_wire(c, 4, 11, 22, 13, up_sign=1)
    c[(4, 23)] = T(0, UP, 0)
    c[(3, 23)] = T(0, UP, 0)
    c[(2, 23)] = T(0, UP, 0)
    c[(1, 23)] = T(0, R, 0)

    # b_0 ('1' output) exits EAST from G_out = (1, 24): excited at t0 + 46
    b0_pos = (1, 25)
    c[b0_pos] = T(0, R, 0)
    if terminated:
        c[(1, 26)] = C(0, 0)
    return c, in_pos, b0_pos, b1_pos


def run_psi(cells, in_pos, b0_pos, b1_pos, pulse_steps, total_steps):
    g = Grid(cells)
    pset = set(pulse_steps)
    f0, f1 = [], []
    for t in range(total_steps):
        g.set(in_pos[0], in_pos[1], T(0, R, 1 if t in pset else 0))
        if excited(g.get(*b0_pos)):
            f0.append(t)
        if excited(g.get(*b1_pos)):
            f1.append(t)
        g.step()
    return f0, f1, g.cells


def main():
    ok = True
    c, inp, b0, b1 = build_discriminator(terminated=True)
    init = dict(c)
    ext_ok, specials, sens = class_audit(c, (inp, b0, b1))
    audit_ok = ext_ok and (len(specials) == 1) and (len(sens) == 0)
    ok = ok and audit_ok
    print("== 1. Fig. 25 '1' vs '10101' Discriminator Psi — Cell & Class Audit")
    print(f"   cells={len(c)}, external_ordinary={ext_ok}, internal_special={specials}, sensitized={len(sens)} -> {'PASS' if audit_ok else 'FAIL'}")

    print()
    print("== 2. Time-Shift Invariance: Silence, '1', and '10101' at Offsets t0 = 0..10")
    shift_ok = True
    f0_s, f1_s, fin_s = run_psi(c, inp, b0, b1, [], 80)
    if f0_s or f1_s or fin_s != init:
        shift_ok = False
    for t0 in range(11):
        f0_1, f1_1, fin_1 = run_psi(c, inp, b0, b1, [t0], t0 + 75)
        f0_5, f1_5, fin_5 = run_psi(c, inp, b0, b1, [t0, t0 + 2, t0 + 4], t0 + 75)
        if f0_1 != [t0 + 46] or f1_1 != [] or fin_1 != init:
            shift_ok = False
        if f0_5 != [] or f1_5 != [t0 + 24] or fin_5 != init:
            shift_ok = False
    ok = ok and shift_ok
    print(f"   silence -> b0=[], b1=[]")
    print(f"   '1' at t0     -> b0=[t0+46], b1=[]     across all t0=0..10 (clean=True)")
    print(f"   '10101' at t0 -> b0=[],      b1=[t0+24] across all t0=0..10 (clean=True)")
    print(f"   23/23 shifted single-symbol runs: {'PASS' if shift_ok else 'FAIL'}")

    print()
    print("== 3. Sequential Multi-Symbol Tape Read Stream on One Wire")
    # Drive 5 consecutive symbols ('1', '10101', '1', '1', '10101') spaced by 12 steps:
    symbols = [("1", 0), ("10101", 12), ("1", 28), ("1", 40), ("10101", 52)]
    pulses = []
    want_b0, want_b1 = [], []
    for sym, t0 in symbols:
        if sym == "1":
            pulses.append(t0)
            want_b0.append(t0 + 46)
        else:
            pulses.extend([t0, t0 + 2, t0 + 4])
            want_b1.append(t0 + 24)
    f0_m, f1_m, fin_m = run_psi(c, inp, b0, b1, pulses, 140)
    stream_ok = (f0_m == want_b0) and (f1_m == want_b1) and (fin_m == init)
    ok = ok and stream_ok
    print(f"   stream {[s for s,_ in symbols]} -> b0={f0_m} (want {want_b0}), b1={f1_m} (want {want_b1}), clean={fin_m == init} -> {'PASS' if stream_ok else 'FAIL'}")

    print()
    print("== 4. Complete 32-Input 5-Bit Truth Table & Sec. H Unterminated Check")
    # Over all x in {0,1}^5:
    #   b1 fires at t=24 iff D('10101') matches ((x[0],x[2],x[4]) == ('1','1','1'), 4 supersets).
    #   Whenever b1 fires, the 6-step kill window [42..47] swallows ALL 5 bits (43..47) on b0,
    #   so b0 and b1 are STRICTLY MUTUALLY EXCLUSIVE across all 32 5-bit inputs!
    tt_ok = True
    b1_hits, b0_hits, both_hits = [], [], []
    for idx in range(32):
        x = format(idx, "05b")
        p = [i for i, ch in enumerate(x) if ch == "1"]
        f0, f1, fin = run_psi(c, inp, b0, b1, p, 85)
        if fin != init:
            tt_ok = False
        covers_10101 = (x[0] == "1" and x[2] == "1" and x[4] == "1")
        if covers_10101:
            if f1 != [24] or f0 != []:
                tt_ok = False
            b1_hits.append(x)
        else:
            # No inhibition: every '1' bit in x passes through G_out to b0
            if f1 != [] or len(f0) != x.count("1"):
                tt_ok = False
            if f0:
                b0_hits.append(x)
        if f0 and f1:
            both_hits.append(x)

    cu, inpu, b0u, b1u = build_discriminator(terminated=False)
    core_keys = set(cu.keys())
    unterm_ok = True
    for p, w0, w1 in (([], [], []), ([0], [46], []), ([0, 2, 4], [], [24])):
        f0, f1, fin = run_psi(cu, inpu, b0u, b1u, p, 80)
        if f0 != w0 or f1 != w1 or any(fin.get(k, U) != cu[k] for k in core_keys):
            unterm_ok = False

    ok = ok and tt_ok and unterm_ok
    print(f"   32/32 5-bit inputs clean: b1 fires on {b1_hits}, mutual_exclusion_violations={len(both_hits)} -> {'PASS' if tt_ok else 'FAIL'}")
    print(f"   Sec. H unterminated-output check on both ports (b0, b1): {'PASS' if unterm_ok else 'FAIL'}")

    print()
    print("RESULT:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
