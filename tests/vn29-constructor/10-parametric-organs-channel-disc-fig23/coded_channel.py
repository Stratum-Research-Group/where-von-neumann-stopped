"""Parametric Coded Channel (Figs. 27-30, Burks 1966 Sec. 3.6/3.7) on vn29.py.

Premise (from the Decoder Monotonicity Theorem in decoder.py):
  A pure ordinary + confluent decoder D(c) (Figs. 21-22) fires iff the pulse window on the
  bus covers c bitwise ((x & c) == c). Therefore, D(c) alone separates K logical channels on
  ONE shared 1-cell-wide ordinary wire WITHOUT any special states (zero R(c) inhibitors, zero
  clocks, zero Fig. 42 crossing organs) iff the codebook C = {c_1, ..., c_K} is a self-framed
  antichain:
    1. Self-framed: c_i[0] == c_i[-1] == '1' (span n - 1), preventing shifted sub-window hits
       from an isolated codeword;
    2. Pairwise incomparable (e.g. constant Hamming weight w): c_i & c_j != c_j for i != j.

Architecture built here (pure {T0, C} — 11-state ordinary half only, 0 special states):
  - Shared main bus along row 4, terminated at its far east end in C00.
  - Encoder bank on the left half of row 4: each input port a_i drives a 3-row Pulser P(c_i)
    (rows 1..3) whose collector drops into row 4 via an ordinary T_RIGHT OR-junction.
  - Decoder bank on the right half of row 4: each output port b_m taps row 4 with a pure
    Figs. 21-22 monotone Decoder D(c_m) (rows 0..4, trombones in negative rows) in ANY 2D
    spatial order — including crossed / reversed permutations (e.g. inputs a1, a2, a3 ->
    outputs b3, b1, b2), 1-to-many fan-out, and many-to-1 fan-in.

What this script verifies (exits 0 on PASS, 1 on any failure):
  1. 3-channel crossed routing (n = 5, w = 3 codebook {'11001', '10101', '10011'}, inputs
     ordered [1, 2, 3] and outputs crossed as [3, 1, 2]): each a_i fires ONLY b_i (1 pulse,
     0 on the other two), 0 special cells anywhere, 100% clean quiescent restoration.
  2. 4-channel crossed + fan-out + fan-in channel (n = 6, w = 3 codebook {'110001', '101001',
     '100101', '100011'}): 5 inputs (a1, a2, a3, a4, plus a1_alt sharing c1) -> 5 outputs in
     crossed order (b4, b2_a, b1, b3, b2_b where c2 fans out to two destinations).
  3. Fig. 30 sequential spacing / cyclicity bound: sweeps launch gap dt across all 9 ordered
     pairs (a_i at t=0, a_j at t=dt) on the 3-channel bus:
       - Demonstrates real boundary cross-talk when two codewords sit closer than n - 1
         silent bus slots apart (suffix of c_i + prefix of c_j covers a third codeword c_k);
       - Verifies exact crosstalk-free delivery across ALL 9 ordered pairs once inter-word
         bus silence reaches g >= n - 1 (4 zeros for n = 5).
  4. Non-antichain control (negative test): replacing c3 with '11101' (weight 4, covering
     '11001' and '10101') makes a3 falsely fire b1, b2, and b3 — directly confirming the
     antichain premise.
  5. Section H unterminated-output check across all channels.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vn29 as v
from vn29 import Grid, T, C, U, DIR_RIGHT as R, DIR_UP as UP, DIR_DOWN as DN
from decoder import excited, add_delay_wire, class_audit


def place_encoder_pulser_down(c, bits, c0):
    """Pulser P(bits) on rows 1..3 dropping DOWN into the shared row-4 bus at col_merge.
    Input port a_in = (0, c0) = T(0, DN, 0) feeds (1, c0) = C00.
    Row 1 advances 3 steps per 2 cols (C00 + T_R); row 3 advances 2 steps per 2 cols,
    emitting bits[0..k-1] consecutive in time into (4, col_merge)."""
    k = len(bits)
    in_pos = (0, c0)
    c[in_pos] = T(0, DN, 0)
    for j, b in enumerate(bits):
        col = c0 + 2 * j
        c[(1, col)] = C(0, 0)
        if j < k - 1:
            c[(1, col + 1)] = T(0, R, 0)
        if b == "1":
            c[(2, col)] = T(0, DN, 0)
    col_merge = c0 + 2 * k - 1
    for col in range(c0, col_merge):
        c[(3, col)] = T(0, R, 0)
    c[(3, col_merge)] = T(0, DN, 0)
    c[(4, col_merge)] = T(0, R, 0)
    return in_pos, col_merge


def place_inline_decoder(c, code, c0, terminated=True):
    """Monotone Decoder D(code) (Figs. 21-22) tapped inline off the shared row-4 bus
    starting at column c0, leaving (4, xlast) as C00 so the 1-bit/step bus stream passes
    eastward unaltered to all downstream decoders! Output port exits NORTH at (-1, xlast)."""
    ones = [idx for idx, ch in enumerate(code) if ch == "1"]
    assert ones
    PITCH = 5
    for m_idx, bit_idx in enumerate(ones):
        xj = c0 + m_idx * PITCH
        if m_idx > 0:
            xprev = c0 + (m_idx - 1) * PITCH
            for col in range(xprev + 1, xj):
                c[(4, col)] = T(0, R, 0)
        c[(4, xj)] = C(0, 0)
        for r in (3, 2, 1):
            c[(r, xj)] = T(0, UP, 0)
        c[(0, xj)] = C(0, 0)
        if m_idx < len(ones) - 1:
            delta = ones[m_idx + 1] - bit_idx
            add_delay_wire(c, 0, xj + 1, xj + 4, delta, up_sign=-1)
    xlast = c0 + (len(ones) - 1) * PITCH
    out_pos = (-1, xlast)
    c[out_pos] = T(0, UP, 0)
    if terminated:
        c[(-2, xlast)] = C(0, 0)
    return out_pos, xlast


def build_coded_channel(in_specs, out_specs, terminated=True):
    """Build a multi-drop coded channel on row 4.
    in_specs:  list of (in_name, code)
    out_specs: list of (out_name, code) in their physical left-to-right 2D placement order.
    Returns (cells, in_ports_dict, out_ports_dict, enc_merge_cols)."""
    c = {}
    in_ports = {}
    enc_merges = {}
    cur_col = 0
    prev_merge = None
    for name, code in in_specs:
        in_pos, col_merge = place_encoder_pulser_down(c, code, cur_col)
        in_ports[name] = in_pos
        enc_merges[name] = col_merge
        if prev_merge is not None:
            for col in range(prev_merge + 1, col_merge):
                c[(4, col)] = T(0, R, 0)
        prev_merge = col_merge
        cur_col = col_merge + 3

    out_ports = {}
    prev_bus_end = prev_merge
    for name, code in out_specs:
        c_dec = prev_bus_end + 4
        for col in range(prev_bus_end + 1, c_dec):
            c[(4, col)] = T(0, R, 0)
        out_pos, xlast = place_inline_decoder(c, code, c_dec, terminated=terminated)
        out_ports[name] = out_pos
        prev_bus_end = xlast
    # Note: (4, prev_bus_end) is already C00, so the far east end of row 4 never sensitizes U!
    return c, in_ports, out_ports, enc_merges


def run_channel(cells, in_ports, out_ports, schedule, steps):
    """schedule: dict mapping in_name -> iterable of fire steps."""
    g = Grid(cells)
    sched_sets = {k: set(v_steps) for k, v_steps in schedule.items()}
    fires = {name: [] for name in out_ports}
    for t in range(steps):
        for in_name, pos in in_ports.items():
            pulse = 1 if t in sched_sets.get(in_name, ()) else 0
            g.set(pos[0], pos[1], T(0, DN, pulse))
        for out_name, pos in out_ports.items():
            if excited(g.get(*pos)):
                fires[out_name].append(t)
        g.step()
    return fires, g.cells


def main():
    ok = True

    print("== 1. 3-Channel Crossed Coded Channel (Figs. 27-29, n=5, w=3 antichain)")
    in3 = [("a1", "11001"), ("a2", "10101"), ("a3", "10011")]
    out3 = [("b3", "10011"), ("b1", "11001"), ("b2", "10101")]  # physically crossed 2D order!
    c3, inp3, outp3, merges3 = build_coded_channel(in3, out3)
    init3 = dict(c3)
    ext_ok, specials, sens = class_audit(c3, list(inp3.values()) + list(outp3.values()))
    good1 = ext_ok and (len(specials) == 0) and (len(sens) == 0)
    print(f"   cells={len(c3)}, special_cells={len(specials)} (pure {{T0, C}}), outputs_order={[o[0] for o in out3]}")
    for src, target in (("a1", "b1"), ("a2", "b2"), ("a3", "b3")):
        fires, final_c = run_channel(c3, inp3, outp3, {src: [0]}, 160)
        clean = (final_c == init3)
        exact = all((len(fires[k]) == 1 if k == target else len(fires[k]) == 0) for k in outp3)
        good1 = good1 and clean and exact
        print(f"   drive {src} -> fires={fires}  clean={clean} -> {'PASS' if (clean and exact) else 'FAIL'}")
    ok = ok and good1

    print()
    print("== 2. 4-Code Crossed + Fan-In + Fan-Out Coded Channel (n=6, w=3 antichain)")
    codes4 = ("110001", "101001", "100101", "100011")
    in4 = [("a1", codes4[0]), ("a2", codes4[1]), ("a3", codes4[2]),
           ("a4", codes4[3]), ("a1_alt", codes4[0])]  # fan-in: a1 and a1_alt both address b1
    out4 = [("b4", codes4[3]), ("b2_east", codes4[1]), ("b1", codes4[0]),
            ("b3", codes4[2]), ("b2_far", codes4[1])]  # fan-out: a2 addresses both b2_east & b2_far
    c4, inp4, outp4, _ = build_coded_channel(in4, out4)
    init4 = dict(c4)
    expected4 = {
        "a1": {"b1"},
        "a1_alt": {"b1"},
        "a2": {"b2_east", "b2_far"},
        "a3": {"b3"},
        "a4": {"b4"},
    }
    good2 = (len([1 for s in c4.values() if v.is_T(s) and v.t_parts(s)[0] == 1]) == 0)
    for src, want_set in expected4.items():
        fires, final_c = run_channel(c4, inp4, outp4, {src: [0]}, 260)
        clean = (final_c == init4)
        exact = all((len(fires[k]) == 1 if k in want_set else len(fires[k]) == 0) for k in outp4)
        good2 = good2 and clean and exact
        hit_summary = {k: fires[k] for k in outp4 if fires[k]}
        print(f"   drive {src:<6s} -> hits={hit_summary}  clean={clean} -> {'PASS' if (clean and exact) else 'FAIL'}")
    ok = ok and good2
    print(f"   4-code 5x5 network ({len(c4)} cells, 0 special cells): {'PASS' if good2 else 'FAIL'}")

    print()
    print("== 3. Fig. 30 Cyclicity / Inter-Word Spacing Law on the Shared Bus")
    # Bus entry time of bit 0 at a3's merge col (merges3['a3']) for each input a_i:
    # A pulse at a_i at t=0 emits bit 0..4 into merges3[a_i] at t_local + 0..4, then travels
    # (merges3['a3'] - merges3[a_i]) steps along row 4 to reach merges3['a3'].
    # For same-input or ordered-pair launches where c_j trails c_i by bus gap g >= 0 zeros
    # (so c_j's first bit arrives at merges3['a3'] (n + g) steps after c_i's first bit):
    n = 5
    # Measure exact arrival step of bit 0 at (4, merges3['a3']) for each a_i pulsed at t=0:
    t_bus0 = {}
    for name in ("a1", "a2", "a3"):
        g = Grid(c3)
        for t in range(80):
            g.set(inp3[name][0], inp3[name][1], T(0, DN, 1 if t == 0 else 0))
            if excited(g.get(4, merges3["a3"])):
                t_bus0[name] = t
                break
            g.step()

    # Sweep bus inter-word silence gap g = 0, 1, 2, 3, 4, 5 across all 9 ordered pairs (src1, src2):
    gap_ghosts = {}
    for gap in range(0, 6):
        ghost_pairs = []
        for s1, t1 in (("a1", "b1"), ("a2", "b2"), ("a3", "b3")):
            for s2, t2 in (("a1", "b1"), ("a2", "b2"), ("a3", "b3")):
                # Choose launch times >= 0 so word 2 trails word 1 on the shared bus by (n + gap):
                # t_launch1 + t_bus0[s1] + n + gap == t_launch2 + t_bus0[s2]
                shift = (t_bus0[s1] + n + gap) - t_bus0[s2]
                tl1 = max(0, -shift)
                tl2 = tl1 + shift
                sched = {s1: [tl1], s2: [tl2]} if s1 != s2 else {s1: [tl1, tl2]}
                fires, final_c = run_channel(c3, inp3, outp3, sched, 230)
                want_counts = {b: (1 if b == t1 else 0) + (1 if b == t2 else 0) for b in outp3}
                got_counts = {b: len(fires[b]) for b in outp3}
                if got_counts != want_counts or final_c != init3:
                    ghost_pairs.append((s1, s2, got_counts))
        gap_ghosts[gap] = ghost_pairs
        print(f"   bus silence gap g={gap} zeros ({'g < n-1' if gap < n-1 else 'g >= n-1'}): "
              f"{9 - len(ghost_pairs)}/9 pairs clean"
              + (f", boundary ghosts on {[(a,b) for a,b,_ in ghost_pairs]}" if ghost_pairs else " (0 cross-talk)"))

    # Fig. 30 theorem check: ghosts MUST occur for some g < n-1 (g=0,1,2) and MUST be 0 for g >= n-1 (g=4,5)!
    good3 = (len(gap_ghosts[0]) > 0) and (len(gap_ghosts[4]) == 0) and (len(gap_ghosts[5]) == 0)
    ok = ok and good3
    print(f"   Fig. 30 boundary spacing verified (cross-talk below n-1, 9/9 exact for g >= n-1=4): {'PASS' if good3 else 'FAIL'}")

    print()
    print("== 4. Non-Antichain Negative Control & Sec. H Unterminated Check")
    # Replace a3's codeword '10011' with '11101' (weight 4, covering both '11001' and '10101'!)
    bad_in = [("a1", "11001"), ("a2", "10101"), ("a3_superset", "11101")]
    bad_out = [("b3", "11101"), ("b1", "11001"), ("b2", "10101")]
    cb, inpb, outpb, _ = build_coded_channel(bad_in, bad_out)
    fires_sup, _ = run_channel(cb, inpb, outpb, {"a3_superset": [0]}, 160)
    # Because 11101 covers 11001 and 10101, pure monotone D(11001) and D(10101) MUST also fire!
    sup_leaked = (len(fires_sup["b1"]) == 1 and len(fires_sup["b2"]) == 1 and len(fires_sup["b3"]) == 1)

    cu, inpu, outpu, _ = build_coded_channel(in3, out3, terminated=False)
    core_keys = set(cu.keys())
    unterm_ok = True
    for src, target in (("a1", "b1"), ("a2", "b2"), ("a3", "b3")):
        fires, final_c = run_channel(cu, inpu, outpu, {src: [0]}, 160)
        if not all((len(fires[k]) == 1 if k == target else len(fires[k]) == 0) for k in outpu):
            unterm_ok = False
        if any(final_c.get(k, U) != cu[k] for k in core_keys):
            unterm_ok = False

    good4 = sup_leaked and unterm_ok
    ok = ok and good4
    print(f"   non-antichain '11101' leaks into covered decoders b1 & b2 ({fires_sup}): {'PASS' if sup_leaked else 'FAIL'}")
    print(f"   Sec. H unterminated-output check across all 3 channels: {'PASS' if unterm_ok else 'FAIL'}")

    print()
    print("RESULT:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
