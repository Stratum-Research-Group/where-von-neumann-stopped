"""Figs. 23-24 Triple-Return Counter built from ordinary loops + stop converters on vn29.py.

Settles the open question stated in Chapter 23 (lines 2743-2749) and Chapter 34 (lines
4256-4263) of Where Von Neumann Stopped, A Visit Flips the Cell:
  "Whether the book's counter can be built from the ordinary half alone, or whether the
   special states are load-bearing for counting. ... The test remains the counter of Figs.
   23 and 24 built from ordinary loops with a converter at each input, run against the count
   the book states."

Book specification (Burks 1966, pp. 180-181, Figs. 23-24):
  Four ordinary external ports: primary (a, b) and secondary (c, d), attached to an external
  responding organ (d -> c* -> responder -> d* -> c):
    1. A stimulus at a produces a 1st response at d (and arms stage 1);
    2. 1st return from the responder at c produces a 2nd response at d (advances 1 -> 2);
    3. 2nd return at c produces a 3rd response at d (advances 2 -> 3);
    4. 3rd return at c produces 1 response at primary output b, NO 4th response at d, and
       terminates the process (returning all three stages to initial quiescence).
  Generalized m-return counter (p. 181): m responses at d across m returns at c, 1 response
  at b on the m-th return, and full self-termination (e.g. m = 14 for the emitter window).

Two-part finding established and verified by this script:
  Part A — Pure 11-state ordinary half {T0, C} alone (0 special cells anywhere):
    IMPOSSIBLE. Every {T0, C} transition is monotone in excitation, so once a closed loop is
    excited no ordinary stimulus at a- or c can ever extinguish it or terminate d. Removing
    the stop converter leaves all stages permanently latched (Control B below).
    Putting a converter on the START input a+ is also fatal: T1 kills the ordinary loop cell
    to U instead of exciting circulation (Control A below).

  Part B — Closed ordinary loops (0 special cells inside any loop, 0 special cells at a+)
           with ONE class converter (C00 -> T130) at each loop's a- stop input:
    WORKS AND REPRODUCES FIGS. 23-24 EXACTLY — BOTH with minimal 2x2 ordinary loops (P = 5)
    AND with the book's exact 15x4 ordinary loops (P = 35 = 7 * 5, p. 180)!
    Because 5 divides P, an ordinary P('1'*P) at a+ saturates the w x h ordinary loop to a
    continuous period-1 level (0 special cells), and an ordinary P('1'*P) driving ONE
    converter cell T(1,DN,0) at a- cycles the loop's C00 through P/5 five-step kill-rebuild
    laps (C11 -> U -> S_eps -> S_1 -> S_11 -> C00) while all loop wire cells drain to 0,
    restoring 100% of cells to their exact initial dictionary (g.cells == init).
    Thus special states are NOT needed to hold the period or start any loop, and ARE strictly
    load-bearing (exactly 1 converter special cell per stage = m special cells total) solely
    to break monotonicity at a-.

Tests run (exits 0 on PASS, 1 on any failure):
  1. Control A (converter placed on a+ start input of 15x4 ordinary loop): kills loop cell to
     U on arrival -> 0 pulses emitted (proves a+ must stay ordinary).
  2. Control B (pure 11-state {T0, C} m=3 counter, 0 special cells anywhere): fails to clear
     stages -> spurious extra d/b outputs on subsequent returns (proves special stop is
     load-bearing).
  3. Open-loop Figs. 23-24 triple-return counter (m = 3, 2x2 ordinary loops, 3 special cells
     total) driven with irregular asynchronous responder delays (dt = 65, 93, 130), stray c
     pulses after termination, and a full SECOND cycle:
       Cycle 1: d fires 3 times, b fires once on 3rd c return, stray c produces 0 outputs;
       Cycle 2: d fires 3 times, b fires once on 3rd c return, g.cells == init.
  4. Closed in-grid handshake (d wired directly to c through an in-grid responder delay line)
     for m = 3 with 2x2 ordinary loops across TWO consecutive autonomous cycles (a pulsed at
     t=0 and t=450 -> d fires 3+3=6 times, c receives 3+3=6 returns, b fires 1+1=2 times,
     self-terminates to g.cells == init).
  5. Closed in-grid handshake for m = 3 built from the book's exact 15x4 ordinary loops
     (P = 35, 34 ordinary loop cells per stage, 3 special converter cells total): 1 pulse at
     a -> 3 responses at d, 3 returns at c, 1 pulse at b, self-terminates to g.cells == init!
  6. Generalized m = 14 closed in-grid counter (the emitter's 14-count window, p. 181):
     1 pulse at a -> 14 responses at d, 14 returns at c, 1 pulse at b, self-terminates to
     g.cells == init!
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vn29 as v
from vn29 import Grid, BlockSim, T, C, U, NAMES, DIR_RIGHT as R, DIR_UP as UP, DIR_LEFT as L, DIR_DOWN as DN
from decoder import excited, add_delay_wire, place_pulser_core, class_audit


def place_ordinary_rect_loop(c, r0, c0, w, h):
    """Clockwise w x h closed ordinary loop (rows r0..r0+h-1, cols c0..c0+w-1) with C00 at
    top-right (r0, c0+w-1) and T(0, dir, 0) everywhere else (0 special states)."""
    order = ([(r0, c0 + col) for col in range(w)] +
             [(r0 + r, c0 + w - 1) for r in range(1, h)] +
             [(r0 + h - 1, c0 + col) for col in range(w - 2, -1, -1)] +
             [(r0 + r, c0) for r in range(h - 2, 0, -1)])
    order = order[w - 1:] + order[:w - 1]
    for i, pos in enumerate(order):
        nxt = order[(i + 1) % len(order)]
        d = (R if nxt[1] - pos[1] == 1 else L if nxt[1] - pos[1] == -1
             else DN if nxt[0] - pos[0] == 1 else UP)
        c[pos] = C(0, 0) if i == 0 else T(0, d, 0)
    return (r0, c0 + w - 1)


def build_return_counter(m_count=3, loop_w=2, loop_h=2, use_stop_converter=True,
                         attach_responder=False, responder_extra=30, terminated=True):
    """Build the Figs. 23-24 m-return counter from m closed ordinary loops (loop_w x loop_h)
    with one class converter at each loop's a- stop input (when use_stop_converter=True).
    All external ports (a, b, c, d) are ordinary."""
    assert m_count >= 2
    P = 2 * (loop_w + loop_h) - 3
    # ITEM 2 (18 Dec 2026): the divisibility assert is REMOVED in this copy, nothing else
    # changed. Original: assert P % 5 == 0, f"Loop period P={P} must be a multiple of 5"
    # Removed because the question under test is whether five must divide P.

    L_OFF = 2 * P + 3
    PITCH = 2 * P + loop_w + 10
    R_CBUS = max(loop_h, 4) + 2
    c = {}

    x_gates = []
    for k in range(m_count):
        x0 = k * PITCH
        # 1. Closed ordinary loop on rows 0..loop_h-1, cols x0+L_OFF .. x0+L_OFF+loop_w-1
        x_loop = x0 + L_OFF
        _, x_c00 = place_ordinary_rect_loop(c, 0, x_loop, loop_w, loop_h)

        # 2. Ordinary a+ start pulser P('1'*P) on rows 1..3, cols x0+2 .. x0+2*P
        place_pulser_core(c, "1" * P, 1, x0 + 2)
        c[(1, x0 + 2 * P + 1)] = T(0, R, 0)
        c[(1, x0 + 2 * P + 2)] = T(0, R, 0)  # feeds (1, x_loop)
        c[(3, x0 + 1)] = T(0, R, 0)          # stage k's a+ trigger cell

        # 3. Ordinary a- stop pulser P('1'*P) on rows -5..-3 + 1 converter cell at (-1, x_c00)
        c0_am = (x_c00 - 2) - 2 * (P - 1)    # = x0 + loop_w + 2 >= x0 + 4
        place_pulser_core(c, "1" * P, -5, c0_am)
        c[(-5, x_c00 - 1)] = T(0, R, 0)
        c[(-5, x_c00)] = T(0, DN, 0)
        c[(-4, x_c00)] = T(0, DN, 0)
        c[(-3, x_c00)] = T(0, DN, 0)
        c[(-2, x_c00)] = C(0, 0)
        # If use_stop_converter=False (Control B: pure 11-state {T0, C}), omit (-1, x_c00)
        # so (0, x_c00) stays a 1-input loop confluent with no special stop cell anywhere
        if use_stop_converter:
            c[(-1, x_c00)] = T(1, DN, 0)
        c[(-3, c0_am - 1)] = T(0, R, 0)      # stage k's a- trigger cell

        # 4. Stage gate G_k = (0, x_gate) ANDing loop output with return c
        x_gate = x_c00 + 3
        x_gates.append(x_gate)
        c[(0, x_c00 + 1)] = T(0, R, 0)
        c[(0, x_c00 + 2)] = T(0, R, 0)
        c[(0, x_gate)] = C(0, 0)

        # Riser from G_k NORTH to split confluent (-7, x_gate) = C00
        for r in range(-1, -7, -1):
            c[(r, x_gate)] = T(0, UP, 0)
        c[(-7, x_gate)] = C(0, 0)

        # Branch West from (-7, x_gate) -> stops Stage k's a- at (-3, c0_am - 1)
        for col in range(x_gate - 1, c0_am - 1, -1):
            c[(-7, col)] = T(0, L, 0)
        for r in range(-7, -3):
            c[(r, c0_am - 1)] = T(0, DN, 0)

        if k < m_count - 1:
            # Branch East from (-7, x_gate) -> starts Stage k+1's a+ at (3, x0_next + 1)
            x_next_ap = (k + 1) * PITCH + 1
            for col in range(x_gate + 1, x_next_ap):
                c[(-7, col)] = T(0, R, 0)
            for r in range(-7, 3):
                c[(r, x_next_ap)] = T(0, DN, 0)
            # Branch North from (-7, x_gate) -> joins row -9 ('d' OR-bus)
            c[(-8, x_gate)] = T(0, UP, 0)
            c[(-9, x_gate)] = T(0, R, 0)

    # 5. Primary input 'a' at (3, -3): splits at (3, -2) C00 to Stage 0 a+ AND row -9 'd' bus
    a_port = (3, -3)
    c[a_port] = T(0, R, 0)
    c[(3, -2)] = C(0, 0)
    for col in (-1, 0):
        c[(3, col)] = T(0, R, 0)
    for r in range(2, -9, -1):
        c[(r, -2)] = T(0, UP, 0)
    for col in range(-2, x_gates[-2] + 1):
        c[(-9, col)] = T(0, R, 0)

    d_port = (-9, x_gates[-2] + 1)
    c[d_port] = T(0, R, 0)

    # 6. Primary output 'b' exits NORTH from final stage G_{m-1}'s (-7, x_gates[-1])
    b_port = (-8, x_gates[-1])
    c[b_port] = T(0, UP, 0)
    if terminated:
        c[(-9, x_gates[-1])] = C(0, 0)

    # 7. Secondary return input 'c' along row R_CBUS up into each G_k's south input (1, x_gate)
    c_port = (R_CBUS, -1)
    c[c_port] = T(0, R, 0)
    prev_c = -1
    for k, xg in enumerate(x_gates):
        for col in range(prev_c + 1, xg):
            c[(R_CBUS, col)] = T(0, R, 0)
        c[(R_CBUS, xg)] = C(0, 0) if k < m_count - 1 else T(0, UP, 0)
        for r in range(R_CBUS - 1, 0, -1):
            c[(r, xg)] = T(0, UP, 0)
        prev_c = xg

    # 8. Optional closed in-grid responding organ loop: d_port -> row -11 left -> col -6 down -> c_port
    if attach_responder:
        # Turn d_port UP to row -11, run LEFT to col -6 (with optional upward trombone),
        # then DOWN col -6 to row R_CBUS and RIGHT into c_port = (R_CBUS, -1)!
        c[d_port] = T(0, UP, 0)
        c[(-10, d_port[1])] = T(0, UP, 0)
        c[(-11, d_port[1])] = T(0, L, 0)
        for col in range(d_port[1] - 1, -6, -1):
            c[(-11, col)] = T(0, L, 0)
        c[(-11, -6)] = T(0, DN, 0)
        for r in range(-10, R_CBUS):
            c[(r, -6)] = T(0, DN, 0)
        c[(R_CBUS, -6)] = T(0, R, 0)
        add_delay_wire(c, R_CBUS, -5, -2, responder_extra, up_sign=1)
    else:
        if terminated:
            c[(-9, d_port[1] + 1)] = C(0, 0)

    return c, a_port, b_port, c_port, d_port


def test_control_a_start_converter():
    """Control A: placing a class converter on a+ of a 15x4 ordinary loop kills the entry target."""
    c = {}
    place_ordinary_rect_loop(c, 0, 0, 15, 4)
    c[(0, 15)] = T(0, R, 0)
    c[(0, 16)] = C(0, 0)
    # Converter on a+: (1, -3) T_R -> (1, -2) C00 -> (1, -1) T(1, R, 0) -> points at (1, 0) = T(0, UP, 0)
    c[(1, -3)] = T(0, R, 0)
    c[(1, -2)] = C(0, 0)
    c[(1, -1)] = T(1, R, 0)
    g = Grid(c)
    out = []
    for t in range(80):
        g.set(1, -3, T(0, R, 1 if t == 0 else 0))
        if excited(g.get(0, 15)):
            out.append(t)
        g.step()
    # (1, 0) is killed to U at t=4 and never circulates!
    killed = (g.get(1, 0) == U) and (len(out) == 0)
    return killed, NAMES[g.get(1, 0)], out


def main():
    ok = True

    print("== 1. Control A (converter on a+ start) & Control B (0 special cells anywhere)")
    killed_a, st_10, out_a = test_control_a_start_converter()
    ok = ok and killed_a
    print(f"   Control A (converter on 15x4 a+): loop cell (1,0) -> {st_10}, output={out_a} (a+ must be ordinary) -> {'PASS' if killed_a else 'FAIL'}")

    # Control B: m=3 counter with use_stop_converter=False (0 special cells, pure {T0, C})
    cb, ap_b, bp_b, cp_b, dp_b = build_return_counter(3, 2, 2, use_stop_converter=False)
    gb = Grid(cb)
    d_b, b_b = [], []
    # Stimulate a at t=0, then send 4 returns on c at t=70, 140, 210, 280:
    for t in range(400):
        gb.set(ap_b[0], ap_b[1], T(0, R, 1 if t == 0 else 0))
        gb.set(cp_b[0], cp_b[1], T(0, R, 1 if t in (70, 140, 210, 280) else 0))
        if excited(gb.get(*dp_b)):
            d_b.append(t)
        if excited(gb.get(*bp_b)):
            b_b.append(t)
        gb.step()
    # Without special stop cells, stages 1..3 NEVER clear, so return 4 keeps firing both d and b!
    ctrl_b_ok = (len(d_b) > 3) and (len(b_b) > 1) and (gb.cells != cb)
    ok = ok and ctrl_b_ok
    print(f"   Control B (pure {{T0,C}}, 0 special cells): 4 returns gave len(d)={len(d_b)} (>3), len(b)={len(b_b)} (>1), dirty={gb.cells != cb} -> {'PASS' if ctrl_b_ok else 'FAIL'}")

    print()
    print("== 2. Open-Loop Figs. 23-24 Triple-Return Counter (2x2 ordinary loops, 3 special cells)")
    c2, ap2, bp2, cp2, dp2 = build_return_counter(3, 2, 2, use_stop_converter=True, attach_responder=False)
    init2 = dict(c2)
    ext_ok, specials, sens = class_audit(c2, (ap2, bp2, cp2, dp2))
    print(f"   cells={len(c2)}, external_ordinary={ext_ok}, special_cells={len(specials)} (1 per stage at a-)")
    # Cycle 1: a at t=0, irregular c returns at t=75, 168, 298, plus stray c at t=390 (must give 0!);
    # Cycle 2: a at t=480 (after stray c finishes draining at t=456), c returns at t=560, 645, 740:
    g2 = Grid(c2)
    a_sched = {0, 480}
    c_sched = {75, 168, 298, 390, 560, 645, 740}
    d_fires, b_fires = [], []
    mid_clean = False
    for t in range(880):
        g2.set(ap2[0], ap2[1], T(0, R, 1 if t in a_sched else 0))
        g2.set(cp2[0], cp2[1], T(0, R, 1 if t in c_sched else 0))
        if excited(g2.get(*dp2)):
            d_fires.append(t)
        if excited(g2.get(*bp2)):
            b_fires.append(t)
        if t == 470:
            mid_clean = (g2.cells == init2)
        g2.step()
    end_clean = (g2.cells == init2)
    open_ok = (ext_ok and len(specials) == 3 and not sens
               and len(d_fires) == 6 and len(b_fires) == 2 and mid_clean and end_clean)
    ok = ok and open_ok
    print(f"   2 irregular cycles + stray c@390: d={d_fires} (3+3=6), b={b_fires} (1+1=2), mid_clean={mid_clean}, end_clean={end_clean} -> {'PASS' if open_ok else 'FAIL'}")

    print()
    print("== 3. Closed In-Grid Handshake (d -> responder -> c): Two Autonomous Cycles (m = 3, 2x2 loops)")
    cc3, ap3, bp3, cp3, dp3 = build_return_counter(3, 2, 2, attach_responder=True, responder_extra=20)
    init3 = dict(cc3)
    g3 = Grid(cc3)
    d3, c3_ret, b3 = [], [], []
    mid3_clean = False
    for t in range(1220):
        g3.set(ap3[0], ap3[1], T(0, R, 1 if t in (0, 600) else 0))
        if excited(g3.get(*dp3)):
            d3.append(t)
        if excited(g3.get(*cp3)):
            c3_ret.append(t)
        if excited(g3.get(*bp3)):
            b3.append(t)
        if t == 590:
            mid3_clean = (g3.cells == init3)
        g3.step()
    end3_clean = (g3.cells == init3)
    closed3_ok = (len(d3) == 6 and len(c3_ret) == 6 and len(b3) == 2 and mid3_clean and end3_clean)
    ok = ok and closed3_ok
    print(f"   cells={len(cc3)}, a@[0, 600] -> d={d3} (6), c={c3_ret} (6), b={b3} (2), mid_clean={mid3_clean}, end_clean={end3_clean} -> {'PASS' if closed3_ok else 'FAIL'}")

    print()
    print("== 4. Book-Sized 15x4 Ordinary Loops (P = 35, p. 180) + 1 Stop Converter Each (m = 3, closed handshake)")
    cc15, ap15, bp15, cp15, dp15 = build_return_counter(3, 15, 4, attach_responder=True, responder_extra=40)
    init15 = dict(cc15)
    sp15 = [p for p, s in cc15.items() if v.is_T(s) and v.t_parts(s)[0] == 1]
    g15 = BlockSim(cc15, B=8)
    d15, c15_ret, b15 = [], [], []
    for t in range(1900):
        g15.set(ap15[0], ap15[1], T(0, R, 1 if t == 0 else 0))
        if excited(g15.get(*dp15)):
            d15.append(t)
        if excited(g15.get(*cp15)):
            c15_ret.append(t)
        if excited(g15.get(*bp15)):
            b15.append(t)
        g15.step()
    clean15 = (g15.cells() == init15)
    ok15 = (len(sp15) == 3 and len(d15) == 3 and len(c15_ret) == 3 and len(b15) == 1 and clean15)
    ok = ok and ok15
    print(f"   15x4 ordinary loops: cells={len(cc15)}, special_cells={len(sp15)}, d={d15} (3), c={c15_ret} (3), b={b15} (1), clean={clean15} -> {'PASS' if ok15 else 'FAIL'}")

    print()
    print("== 5. Generalized m = 14 Emitter-Window Counter (p. 181, closed in-grid handshake)")
    cc14, ap14, bp14, cp14, dp14 = build_return_counter(14, 2, 2, attach_responder=True, responder_extra=20)
    init14 = dict(cc14)
    sp14 = [p for p, s in cc14.items() if v.is_T(s) and v.t_parts(s)[0] == 1]
    g14 = BlockSim(cc14, B=8)
    d14, c14_ret, b14 = [], [], []
    for t in range(11000):
        g14.set(ap14[0], ap14[1], T(0, R, 1 if t == 0 else 0))
        if excited(g14.get(*dp14)):
            d14.append(t)
        if excited(g14.get(*cp14)):
            c14_ret.append(t)
        if excited(g14.get(*bp14)):
            b14.append(t)
        if b14 and t > b14[0] + 150:
            break
        g14.step()
    clean14 = (g14.cells() == init14)
    ok14 = (len(sp14) == 14 and len(d14) == 14 and len(c14_ret) == 14 and len(b14) == 1 and clean14)
    ok = ok and ok14
    print(f"   m=14 counter: cells={len(cc14)}, special_cells={len(sp14)}, len(d)={len(d14)} (first={d14[:3]}..last={d14[-1:]}), len(c)={len(c14_ret)}, b={b14} (1), clean={clean14} -> {'PASS' if ok14 else 'FAIL'}")

    print()
    print("RESULT:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
