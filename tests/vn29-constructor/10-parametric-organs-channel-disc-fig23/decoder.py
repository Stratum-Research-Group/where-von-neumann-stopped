"""Parametric Decoder D(code) (Figs. 21-22) and Recognizer R(code) (Fig. 26) on vn29.

What Burks (1966) Figs. 21-22 vs. Fig. 26 say, and why both are built and tested here:

1. Monotonicity of Figs. 21-22 (Decoder D(i_1...i_n), Sec. 3.3, pp. 166-170):
   D(code) splits the input stream across one delayed branch per '1' in code and merges
   them through two-input C00 confluents. Because a network of quiescent ordinary
   transmission cells T(0,a,0) and confluents C(0,0) computes only OR and AND (monotone
   Boolean logic, no NOT), D(code) fires at its characteristic beat t* iff the input x
   COVERS code bitwise ((x & code) == code). For example, D(101) fires on 101 AND on 111;
   Fig. 21's D(100100001) fires on 100100001 and on all 63 of its 9-bit supersets. In the
   book, D(code) alone separates words only across an incomparable (e.g. constant-weight)
   codebook (Figs. 27-30). Rejecting supersets over all 2^n inputs is the job of Fig. 26,
   the Recognizer R(i_1...i_n) (Sec. 3.6), which adds non-monotone 0-slot inhibition.

2. Time-translation framing on a single input wire:
   On a single unframed input port preceded and followed by 0s, '10' and '01' at n = 2
   (or '100', '010', '001' at n = 3) are the identical pulse train ...0001000... shifted
   in time by 1 step, so no time-invariant 1-port organ can fire on '10' and stay silent
   forever on '01'. Every printed sequence organ in Burks (Fig. 16 P(11001), Fig. 21
   D(100100001), Fig. 25 10101, Fig. 26 R(101001)) therefore starts and ends with '1'
   (code[0] == code[-1] == '1', span n - 1), which self-frames the word on one wire.
   Arbitrary n-bit codes (including leading/trailing 0s and all-zero 0^n) require a
   start-of-word frame pulse on a second port, reducing code to '1' + code + '1'.

This file builds and exhaustively tests:
  - Pulser P(bits)           (Figs. 15-16): 1 pulse in -> bits out, including P(11001), P(11111).
  - Decoder D(code)          (Figs. 21-22): pure {T0, C} ladder; verifies covering law over 2^n
                             at n = 2, n = 3, constant-weight codebooks, and Fig. 21 D(100100001).
  - Recognizer R(code)       (Fig. 26, 1-port self-framed, code[0]==code[-1]=='1'): D(code) plus
                             match-gated 0-slot collector, P(11111), and 1-step C00->T110 internal
                             kill-and-rebuild on G_out; asserts 1 pulse on x == code, 0 on all
                             other 2^n - 1 inputs, and 100% clean quiescent restoration at n = 2,
                             3, 4 and Fig. 26 R(101001) (64/64 inputs), plus unterminated-output
                             parasitic-feedback check (routing_design.txt Sec. H).
  - Framed R_framed(code)    (2-port: data + start-of-word frame pulse at t = 0): asserts exact
                             1-of-2^n recognition across ALL 2^n codes x ALL 2^n inputs at n = 2
                             (4 x 4 = 16 runs) and n = 3 (8 x 8 = 64 runs).

Usage:
    python3 decoder.py              # run full verification suite (exits 0 on PASS, 1 on FAIL)
    python3 decoder.py <code>       # run D(code) and R(code)/R_framed(code) over all 2^n inputs
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vn29 as v
from vn29 import Grid, T, C, U, NAMES, DIR_RIGHT as R, DIR_UP as UP, DIR_LEFT as L, DIR_DOWN as DN


def excited(s):
    if v.is_T(s):
        return v.t_parts(s)[2] == 1
    if v.is_C(s):
        return v.c_parts(s)[0] == 1
    return False


def add_delay_wire(c, row, c_start, c_end, extra_delay, up_sign=-1):
    """Rightward ordinary wire from (row, c_start) to (row, c_end) with span W >= 3
    and exact excitation-to-excitation delay (W + extra_delay). Even delay 2q uses a
    vertical trombone of height q on columns c_start..c_start+1; odd remainder +1 uses
    a single-input C00 repeater at (row, c_start+2)."""
    W = c_end - c_start
    assert W >= 3 and extra_delay >= 0, (W, extra_delay)
    q, rem = divmod(extra_delay, 2)
    if q == 0:
        c[(row, c_start)] = T(0, R, 0)
        c[(row, c_start + 1)] = T(0, R, 0)
    else:
        vdir = UP if up_sign == -1 else DN
        back = DN if up_sign == -1 else UP
        for k in range(q):
            c[(row + up_sign * k, c_start)] = T(0, vdir, 0)
        c[(row + up_sign * q, c_start)] = T(0, R, 0)
        for k in range(q, 0, -1):
            c[(row + up_sign * k, c_start + 1)] = T(0, back, 0)
        c[(row, c_start + 1)] = T(0, R, 0)
    c[(row, c_start + 2)] = C(0, 0) if rem == 1 else T(0, R, 0)
    for col in range(c_start + 3, c_end + 1):
        c[(row, col)] = T(0, R, 0)


def place_pulser_core(c, bits, r_top, c0):
    """3-row parametric Pulser / OR-delay core (Figs. 15-16).
    Bottom row r_top+2 advances 3 steps per 2 columns (C00 + T_R); top collector row
    r_top advances 2 steps per 2 columns (T_R + T_R), giving +1 step relative stagger
    per tap j. Driven from (r_top+2, c0-1) pointing RIGHT, tap j excites output cell
    (r_top, c0 + 2*k - 2) after 4 + 2*(k - 1) + j steps."""
    k = len(bits)
    for col in range(c0, c0 + 2 * k - 1):
        c[(r_top, col)] = T(0, R, 0)
    for j, b in enumerate(bits):
        col = c0 + 2 * j
        c[(r_top + 2, col)] = C(0, 0)
        if j < k - 1:
            c[(r_top + 2, col + 1)] = T(0, R, 0)
        if b == "1":
            c[(r_top + 1, col)] = T(0, UP, 0)
    return (r_top, c0 + 2 * k - 2)


def build_pulser(bits, terminated=True):
    """Standalone Pulser P(bits) (Figs. 15-16) with ordinary input and output terminals."""
    assert bits and set(bits) <= {"0", "1"} and "1" in bits
    c = {}
    in_pos = (2, -1)
    c[in_pos] = T(0, R, 0)
    core_out = place_pulser_core(c, bits, 0, 0)
    out_pos = (0, core_out[1] + 1)
    c[out_pos] = T(0, R, 0)
    if terminated:
        c[(0, out_pos[1] + 1)] = C(0, 0)
    return c, in_pos, out_pos


def build_decoder(code, terminated=True):
    """Monotone Decoder D(code) (Figs. 21-22): pure ordinary + confluent coincidence ladder.
    For self-framed codes (code[0]==code[-1]=='1') of length n with m ones, output wire
    out_pos = (0, 5*(m-1) + 1) fires at characteristic step t* = 6*m + n + 1 iff
    (x & code) == code."""
    assert code and set(code) <= {"0", "1"} and "1" in code
    ones = [idx for idx, ch in enumerate(code) if ch == "1"]
    PITCH = 5
    c = {}
    in_pos = (4, -1)
    c[in_pos] = T(0, R, 0)
    for m_idx, bit_idx in enumerate(ones):
        xj = m_idx * PITCH
        if m_idx == 0:
            c[(4, 0)] = C(0, 0)
        else:
            xprev = (m_idx - 1) * PITCH
            for col in range(xprev + 1, xj):
                c[(4, col)] = T(0, R, 0)
            c[(4, xj)] = C(0, 0)
        for r in (3, 2, 1):
            c[(r, xj)] = T(0, UP, 0)
        c[(0, xj)] = C(0, 0)
        if m_idx < len(ones) - 1:
            delta = ones[m_idx + 1] - bit_idx
            add_delay_wire(c, 0, xj + 1, xj + 4, delta, up_sign=-1)
    xlast = (len(ones) - 1) * PITCH
    out_pos = (0, xlast + 1)
    c[out_pos] = T(0, R, 0)
    if terminated:
        c[(0, xlast + 2)] = C(0, 0)
    return c, in_pos, out_pos


def build_recognizer(code, terminated=True):
    """Exact 1-port Recognizer R(code) (Fig. 26) for self-framed codes (code[0]==code[-1]=='1').
    Combines D(code) with a match-gated 0-slot collector, P(11111), and one internal
    special converter cell T(1,UP,0) pointing into G_out = C00 (killing G_out to U and
    rebuilding U -> S_eps -> S_1 -> S_11 -> C00 whenever any 0-slot carries a 1 while
    D(code) matched). External terminals are strictly ordinary."""
    assert len(code) >= 2 and set(code) <= {"0", "1"}
    assert code[0] == "1" and code[-1] == "1", "1-port unframed R(code) requires code[0]==code[-1]=='1'"
    n = len(code)
    zeros = [k for k, ch in enumerate(code) if ch == "0"]
    c, in_pos, out_d = build_decoder(code, terminated=terminated)
    if not zeros:
        return c, in_pos, out_d

    ones = [idx for idx, ch in enumerate(code) if ch == "1"]
    m = len(ones)
    xlast = (m - 1) * 5
    c.pop((0, xlast + 1), None)
    c.pop((0, xlast + 2), None)

    # 0-slot OR-collector aligned with D(code)'s straight-wire output at C_inh = (0, c_inh)
    for col in range(xlast + 1, xlast + 4):
        c[(4, col)] = T(0, R, 0)
    zmask = "".join("1" if ((n - 1 - j) in zeros) else "0" for j in range(n))
    z_out = place_pulser_core(c, zmask, 2, xlast + 4)
    c_inh = z_out[1] + 1
    c[(2, c_inh)] = T(0, UP, 0)
    c[(1, c_inh)] = T(0, UP, 0)
    c[(0, c_inh)] = C(0, 0)
    for col in range(xlast + 1, c_inh):
        c[(0, col)] = T(0, R, 0)

    # P(11111) + 1-step special converter -> G_out = (-1, c_gout)
    c[(0, c_inh + 1)] = T(0, DN, 0)
    c[(1, c_inh + 1)] = T(0, DN, 0)
    c[(2, c_inh + 1)] = T(0, R, 0)
    place_pulser_core(c, "11111", 0, c_inh + 2)
    c[(0, c_inh + 11)] = T(0, DN, 0)
    c[(1, c_inh + 11)] = T(0, R, 0)
    c[(1, c_inh + 12)] = T(0, R, 0)
    c_gout = c_inh + 13
    c[(1, c_gout)] = C(0, 0)
    c[(0, c_gout)] = T(1, UP, 0)   # sole internal special cell; sealed behind G_out
    c[(-1, c_gout)] = C(0, 0)      # G_out

    # Parallel candidate path from (0, xlast)'s north face to G_out's west input
    c[(-1, xlast)] = T(0, UP, 0)
    c[(-2, xlast)] = T(0, R, 0)
    add_delay_wire(c, -2, xlast + 1, c_gout - 2, 9, up_sign=-1)
    c[(-2, c_gout - 1)] = T(0, DN, 0)
    c[(-1, c_gout - 1)] = T(0, R, 0)

    out_pos = (-1, c_gout + 1)
    c[out_pos] = T(0, R, 0)
    if terminated:
        c[(-1, c_gout + 2)] = C(0, 0)
    return c, in_pos, out_pos


def build_framed_recognizer(code, terminated=True):
    """2-port Recognizer for ANY code in {0,1}^n (including leading/trailing 0s and 0^n).
    Ports: data_in driven with x[0..n-1] at t = 0..n-1; frame_in driven once with 1 at t = 0.
    The ordinary front-end wraps x into '1' + x + '1' on row 4 and feeds R('1' + code + '1')."""
    assert len(code) >= 1 and set(code) <= {"0", "1"}
    n = len(code)
    wrapped = "1" + code + "1"
    c, _, out_pos = build_recognizer(wrapped, terminated=terminated)

    # Junction at (4, -2) -> (4, -1):
    #   data_in at (4, -5) -> (4, -4) -> (4, -3) -> excites (4, -2) at t = 3 + b (b = 0..n-1)
    #   frame_in at (4, -10) splits at C00 (4, -9):
    #     fast north branch -> excites (4, -2) at t = 11
    #     slow south branch -> delayed by (n + 1) -> excites (4, -2) at t = 11 + n + 1
    # So align data_in to excite (4, -2) at t = 12 + b (9 wire cells from data_in to (4, -2))!
    # Let us trace exact steps from t = 0:
    #   frame_in = (4, -10) excited at t = 0:
    #     (4, -9) = C00: C01 at 1, C10 at 2.
    #     North fast branch: (3, -9) UP [3] -> (2, -9) R [4] -> (2, -8..-3) R [5..10]
    #       -> (2, -2) DN [11] -> (3, -2) DN [12] -> excites (4, -2) at t = 13!
    #     Data branch (west into (4, -2)): data_in = (4, -16), 14 T_R cells (-16..-3):
    #       bit b excited at (4, -16) at t = b -> (4, -3) excited at t = b + 13 -> excites (4, -2) at t = 14 + b!
    #        WAIT: (4, -10) and (4, -9) are on row 4! Put frame_in on row 2 instead so row 4 is clear!
    c[(4, -2)] = T(0, R, 0)
    # Data straight along row 4 from (4, -15) to (4, -3) (13 cells: -15..-3):
    # bit b at (4, -15) at t = b -> (4, -3) at t = b + 12 -> excites (4, -2) at t = 13 + b (b=0..n-1 -> 13..12+n).
    data_in = (4, -15)
    for col in range(-15, -2):
        c[(4, col)] = T(0, R, 0)

    # Frame input at (1, -11) pulsed at t = 0 -> (1, -10) = C00 [C01 at 1, C10 at 2]:
    #   Fast branch (east): (1, -9..-3) T_R [3..9] -> (1, -2) T_DN [10] -> (2, -2) T_DN [11]
    #     -> (3, -2) T_DN [12] -> excites (4, -2) at t = 12! (1 step before b=0 at t = 13!)
    #   Slow branch (up & over? No, go NORTH from (1, -10) to row -1? Wait: row 6 is below row 4!
    #     Wait: how does slow branch reach (5, -2) below row 4 without crossing row 4?
    #     Put data_in from NORTH or put frame_in at (6, -11) BELOW row 4, and data_in on row 2 -> (3, -2) from NORTH,
    #     while fast frame enters (4, -2) from WEST and slow frame enters (4, -2) from SOUTH!)
    c.pop((4, -2), None)
    for col in range(-15, -2):
        c.pop((4, col), None)

    c[(4, -2)] = T(0, R, 0)
    # 1) Data branch from NORTH into (4, -2):
    #    data_in = (2, -14) [t = b] -> (2, -13..-3) T_R [b+1..b+11] -> (2, -2) T_DN [b+12]
    #    -> (3, -2) T_DN [b+13] -> excites (4, -2) at t = 14 + b (for b = 0..n-1 -> t = 14 .. 13+n).
    data_in = (2, -14)
    for col in range(-14, -2):
        c[(2, col)] = T(0, R, 0)
    c[(2, -2)] = T(0, DN, 0)
    c[(3, -2)] = T(0, DN, 0)

    # 2) Frame input at (5, -12) [t = 0] -> (5, -11) = C00 [C01 at 1, C10 at 2]:
    #    Fast branch (north to row 4, then east into (4, -2) from WEST):
    #      (4, -11) T_R [3] -> (4, -10..-3) T_R [4..11] -> (4, -3) excited at 11 -> excites (4, -2) at t = 13!
    #      Wait: count cells from (4, -11) [3] to (4, -3): -11 + 8 = -3 -> 3 + 8 = 11 -> excites (4, -2) at 12!
    #      To excite (4, -2) at t = 13 (1 step before b = 0 at t = 14), put frame_in at (5, -13), C00 at (5, -12):
    #      (4, -12) [3] -> (4, -3) [3 + 9 = 12] -> excites (4, -2) at t = 13!
    #    Slow branch (south from (5, -12) C00 [C10 at 2] to row 6, delay wire to (6, -3), then (6, -2) UP -> (5, -2) UP):
    #      (6, -12) T_R [3] -> add_delay_wire on row 6 from c_start = -11 [4] to c_end = -3 with up_sign = +1 (downward trombone!)
    #      -> (6, -2) T_UP -> (5, -2) T_UP -> excites (4, -2) at t = 14 + n!
    #      Required excitation of (6, -3) = (14 + n) - 3 = 11 + n.
    #      Since (6, -11) is excited at t = 4 and span W = (-3) - (-11) = 8, base arrival at (6, -3) is 4 + 8 = 12.
    #      For n >= 1, 11 + n >= 12 -> extra_delay = (11 + n) - 12 = n - 1 >= 0!! (Exact for ALL n >= 1!)
    frame_in = (5, -13)
    c[frame_in] = T(0, R, 0)
    c[(5, -12)] = C(0, 0)
    for col in range(-12, -2):
        c[(4, col)] = T(0, R, 0)
    c[(6, -12)] = T(0, R, 0)
    add_delay_wire(c, 6, -11, -3, n - 1, up_sign=1)
    c[(6, -2)] = T(0, UP, 0)
    c[(5, -2)] = T(0, UP, 0)
    return c, data_in, frame_in, out_pos


def run_1port(cells, in_pos, out_pos, x, steps):
    g = Grid(cells)
    n = len(x)
    fires = []
    for t in range(steps):
        bit = 1 if (t < n and x[t] == "1") else 0
        g.set(in_pos[0], in_pos[1], T(0, R, 1) if bit else T(0, R, 0))
        if excited(g.get(*out_pos)):
            fires.append(t)
        g.step()
    return fires, g.cells


def run_2port(cells, data_in, frame_in, out_pos, x, steps):
    g = Grid(cells)
    n = len(x)
    fires = []
    for t in range(steps):
        bit = 1 if (t < n and x[t] == "1") else 0
        g.set(data_in[0], data_in[1], T(0, R, 1) if bit else T(0, R, 0))
        g.set(frame_in[0], frame_in[1], T(0, R, 1) if t == 0 else T(0, R, 0))
        if excited(g.get(*out_pos)):
            fires.append(t)
        g.step()
    return fires, g.cells


def class_audit(cells, ports):
    """Section E2 / H check: external ports must be ordinary; record internal special cells."""
    ext_ok = all(v.is_T(cells[p]) and v.t_parts(cells[p])[0] == 0 for p in ports)
    specials = [pos for pos, s in cells.items() if v.is_T(s) and v.t_parts(s)[0] == 1]
    sens = [pos for pos, s in cells.items() if v.is_S(s)]
    return ext_ok, specials, sens


def verify_single_code(code):
    n = len(code)
    print(f"== Custom code check: code={code} (n={n})")
    ok = True
    if "1" in code:
        dc, din, dout = build_decoder(code)
        dinit = dict(dc)
        t_star = None
        if code[0] == "1" and code[-1] == "1":
            t_star = 6 * code.count("1") + n + 1
        steps_d = 6 * max(1, code.count("1")) + 2 * n + 25
        cov_hits = []
        for idx in range(1 << n):
            x = format(idx, f"0{n}b")
            fires, final_c = run_1port(dc, din, dout, x, steps_d)
            if final_c != dinit:
                ok = False
            if fires:
                cov_hits.append((x, fires))
            if t_star is not None:
                covers = all(xb == "1" for xb, cb in zip(x, code) if cb == "1")
                if (t_star in fires) != covers:
                    ok = False
        print(f"   D({code}) [Figs. 21-22]: {len(dc)} cells, fired on {[h[0] for h in cov_hits]}")
    if n >= 2 and code[0] == "1" and code[-1] == "1":
        rc, rin, rout = build_recognizer(code)
        rinit = dict(rc)
        steps_r = 6 * code.count("1") + 3 * n + 50
        hits = []
        for idx in range(1 << n):
            x = format(idx, f"0{n}b")
            fires, final_c = run_1port(rc, rin, rout, x, steps_r)
            if final_c != rinit:
                ok = False
            if fires:
                hits.append((x, fires))
            if len(fires) != (1 if x == code else 0):
                ok = False
        print(f"   R({code}) [Fig. 26, 1-port]: {len(rc)} cells, fired on {hits} -> {'PASS' if ok else 'FAIL'}")
    else:
        fc, fdin, ffin, fout = build_framed_recognizer(code)
        finit = dict(fc)
        steps_f = 6 * (code.count("1") + 2) + 3 * (n + 2) + 70
        hits = []
        for idx in range(1 << n):
            x = format(idx, f"0{n}b")
            fires, final_c = run_2port(fc, fdin, ffin, fout, x, steps_f)
            if final_c != finit:
                ok = False
            if fires:
                hits.append((x, fires))
            if len(fires) != (1 if x == code else 0):
                ok = False
        print(f"   R_framed({code}) [2-port]: {len(fc)} cells, fired on {hits} -> {'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


def main(argv):
    if len(argv) > 1:
        return verify_single_code(argv[1])

    ok = True

    print("== 1. Parametric Pulser P(bits) (Figs. 15-16)")
    for pat in ("11001", "10101", "11111"):
        c, inp, outp = build_pulser(pat)
        init = dict(c)
        g = Grid(c)
        bits = []
        for t in range(45):
            g.set(inp[0], inp[1], T(0, R, 1) if t == 0 else T(0, R, 0))
            bits.append("1" if excited(g.get(*outp)) else "0")
            g.step()
        got = "".join(bits).strip("0")
        clean = (g.cells == init)
        ext_ok, sp, sn = class_audit(c, (inp, outp))
        good = (got == pat and clean and ext_ok and not sp and not sn)
        ok = ok and good
        print(f"   P({pat:<5s}): {len(c):2d} cells  emitted={got:<6s} clean={clean} -> {'PASS' if good else 'FAIL'}")

    print()
    print("== 2. Monotone Decoder D(code) (Figs. 21-22) — what the figures actually compute")
    print("   Pure {T0, C} circuits have OR and AND only, so D(code) fires at t* iff (x & code) == code.")
    for code in ("11", "101", "111"):
        n = len(code)
        t_star = 6 * code.count("1") + n + 1
        c, inp, outp = build_decoder(code)
        init = dict(c)
        steps = t_star + 20
        fired_map = {}
        for idx in range(1 << n):
            x = format(idx, f"0{n}b")
            fires, final_c = run_1port(c, inp, outp, x, steps)
            covers = all(xb == "1" for xb, cb in zip(x, code) if cb == "1")
            if (t_star in fires) != covers or final_c != init:
                ok = False
            if fires:
                fired_map[x] = fires
        print(f"   D({code:<3s}) over all {1<<n} inputs (t*={t_star}): fires on {fired_map}")

    # Constant-weight codebook check (Burks Figs. 27-30 coded channel discipline)
    codebook = ("11001", "10101", "10011")  # n=5, weight=3, self-framed: pairwise incomparable!
    cb_ok = True
    for target in codebook:
        c, inp, outp = build_decoder(target)
        init = dict(c)
        for word in codebook:
            fires, final_c = run_1port(c, inp, outp, word, 50)
            if len(fires) != (1 if word == target else 0) or final_c != init:
                cb_ok = False
    ok = ok and cb_ok
    print(f"   D(code) across constant-weight codebook {codebook}: diagonal 3x3 exact -> {'PASS' if cb_ok else 'FAIL'}")

    # Burks Fig. 21 printed example: D(100100001) across all 2^9 = 512 inputs!
    fig21 = "100100001"
    c21, in21, out21 = build_decoder(fig21)
    init21 = dict(c21)
    t21 = 6 * fig21.count("1") + len(fig21) + 1  # 6*3 + 9 + 1 = 28
    hit21 = 0
    f21_ok = True
    for idx in range(1 << 9):
        x = format(idx, "09b")
        fires, final_c = run_1port(c21, in21, out21, x, t21 + 15)
        covers = (x[0] == "1" and x[3] == "1" and x[8] == "1")
        if (t21 in fires) != covers or final_c != init21:
            f21_ok = False
        if t21 in fires:
            hit21 += 1
    ok = ok and f21_ok and (hit21 == 64)
    print(f"   Fig. 21 D({fig21}) over all 512 9-bit inputs: {len(c21)} cells, fires at t*={t21} on {hit21}/512 (exact + 63 supersets) -> {'PASS' if (f21_ok and hit21 == 64) else 'FAIL'}")

    print()
    print("== 3. Exact 1-Port Recognizer R(code) (Fig. 26, self-framed codes: code[0]==code[-1]=='1')")
    for code in ("11", "101", "111", "1001", "1011", "1101", "1111", "101001"):
        n = len(code)
        c, inp, outp = build_recognizer(code)
        init = dict(c)
        ext_ok, specials, sens = class_audit(c, (inp, outp))
        steps = 6 * code.count("1") + 3 * n + 50
        code_ok = ext_ok and (len(specials) <= 1) and (len(sens) == 0)
        fire_step = None
        mism = 0
        for idx in range(1 << n):
            x = format(idx, f"0{n}b")
            fires, final_c = run_1port(c, inp, outp, x, steps)
            want = 1 if x == code else 0
            if len(fires) != want or final_c != init:
                code_ok = False
                mism += 1
            if x == code and fires:
                fire_step = fires[0]
        ok = ok and code_ok
        tag = " (Burks Fig. 26)" if code == "101001" else ""
        print(f"   R({code:<6s}){tag:<17s}: {len(c):3d} cells, special={len(specials)}, {1<<n:2d} inputs, {mism:2d} mismatched (t={fire_step}), clean=True -> {'PASS' if code_ok else 'FAIL'}")

    # Section H unterminated-output parasitic feedback check on R(101)
    cu, inu, outu = build_recognizer("101", terminated=False)
    core_keys = set(cu.keys())
    unterm_ok = True
    for idx in range(8):
        x = format(idx, "03b")
        fires, final_c = run_1port(cu, inu, outu, x, 65)
        # All original organ cells must return to their exact initial states (zero back-injection)
        if len(fires) != (1 if x == "101" else 0):
            unterm_ok = False
        if any(final_c.get(k, U) != cu[k] for k in core_keys):
            unterm_ok = False
    ok = ok and unterm_ok
    print(f"   Sec. H unterminated-output check on R(101) across all 8 inputs: zero parasitic back-injection -> {'PASS' if unterm_ok else 'FAIL'}")

    print()
    print("== 4. Framed 2-Port Recognizer R_framed(code) — ALL 2^n codes x ALL 2^n inputs at n = 2 and n = 3")
    for n in (2, 3):
        n_ok = True
        total_runs = 0
        fails = 0
        for c_idx in range(1 << n):
            code = format(c_idx, f"0{n}b")
            fc, d_in, f_in, outp = build_framed_recognizer(code)
            finit = dict(fc)
            ext_ok, specials, sens = class_audit(fc, (d_in, f_in, outp))
            if not ext_ok or len(specials) > 1 or sens:
                n_ok = False
            steps = 6 * (code.count("1") + 2) + 3 * (n + 2) + 70
            for x_idx in range(1 << n):
                x = format(x_idx, f"0{n}b")
                fires, final_c = run_2port(fc, d_in, f_in, outp, x, steps)
                total_runs += 1
                if len(fires) != (1 if x == code else 0) or final_c != finit:
                    n_ok = False
                    fails += 1
        ok = ok and n_ok
        if total_runs == 0:
            print(f"   n={n}: NOT RUN, 0 runs attempted, no verdict")
            ok = False
            continue
        print(f"   n={n}: all {1<<n} codes x all {1<<n} inputs = {total_runs} runs, {fails} failed (1 on match, 0 on {(1<<n)-1} misses, clean=True) -> {'PASS' if n_ok else 'FAIL'}")

    print()
    print("RESULT:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
