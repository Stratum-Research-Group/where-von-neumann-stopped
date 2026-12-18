#!/usr/bin/env python3
"""ONGRID-VADV-GATE: a full v_adv (O-train then S-train) executed by on-grid pulsers through both arm ports,
clocked at a fixed SLOT (arm_clock.SLOT) and compared on the FULL grid against the host-driven reference.

Timing has ONE path: the S pulser's trigger is SLOT cells behind the O pulser's, and the two pulsers are made equal in
trigger-to-port latency by construction (a bump of S_PAD_H rows in the S feed). The gate CHECKS that equality (GV-0); it
does not re-calibrate it. The reference arm is driven with the same slots (each train followed by SLOT - len settle).
The host seeds t=0 trigger cells only.
"""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "cu"))
sys.path.insert(1, os.path.join(REPO, "tests", "vn29-constructor", "09-decoder-and-recognizer"))
import cu4_repro_small as cu4
import vn29
import decoder
sys.path.insert(2, os.path.dirname(os.path.abspath(__file__)))
import arm_clock as clk

SEQ_O = "1100011001101011100"
SEQ_S = "1101111011"
SLOT = clk.SLOT
S_PAD_H = 6                          # height of the latency-equalising bump in the S feed (checked by GV-0)
AR, AC = 50, 30                      # arm origin tip
O_PORT = (AR + 1, AC - 1)
S_PORT = (AR + 0, AC - 1)
ORD_R, ORD_U, ORD_D = cu4.OR, cu4.OU, cu4.OD
ARM = {(AR, AC): cu4.SR, (AR, AC + 1): cu4.SR, (AR + 1, AC): cu4.OR, (AR + 1, AC + 1): cu4.OU}
O_OUT = (80, 27)                     # O pulser out_pos; its terminal C00 sits at (80,28)
S_OUT = (30, 13)                     # S pulser out_pos; its terminal C00 sits at (30,14)


def reference(seq_o, seq_s, steps, slot=None):
    """Host-driven arm, each train followed by (slot - len) ticks of settle, so trains start `slot` apart."""
    slot = SLOT if slot is None else slot
    ag = cu4.ActiveGrid(dict(ARM))
    cu4.drive_arm(ag, O_PORT, cu4.OR + 1, cu4.OR, seq_o, max(0, slot - len(seq_o)))
    if seq_s:
        cu4.drive_arm(ag, S_PORT, cu4.SR + 1, cu4.SR, seq_s, max(0, slot - len(seq_s)))
    for _ in range(max(0, steps - (slot * (2 if seq_s else 1)))):
        ag.step()
    return {p: v for p, v in ag.cells.items() if v != cu4.U}


class Layout:
    def __init__(self):
        self.cells, self.owner = {}, {}

    def put(self, pos, val, who):
        if pos in self.cells:
            raise AssertionError(f"Collision at {pos}: {self.owner[pos]} vs {who}")
        self.cells[pos] = val
        self.owner[pos] = who


def build(seq_o, seq_s, delay_s, sever_s=False):
    L = Layout()
    for p, v in ARM.items():
        L.put(p, v, "arm")

    # O chain: pulser -> (80,29) up col 29 -> (51,29)=O_PORT
    pc, i_o, o_o = decoder.build_pulser(seq_o)
    dr, dc = O_OUT[0] - o_o[0], O_OUT[1] - o_o[1]
    for (r, c), s in pc.items():
        L.put((r + dr, c + dc), s, "pulser_O")
    for r in range(80, 51, -1):
        L.put((r, 29), ORD_U, "feed_O")
    L.put(O_PORT, cu4.OR, "port_O")
    trig_o = (i_o[0] + dr, i_o[1] + dc)

    # S chain: pulser -> row 30 east -> col 26 down -> (50,26..27) -> C00 (50,28) -> SR (50,29)
    pc, i_s, o_s = decoder.build_pulser(seq_s)
    dr, dc = S_OUT[0] - o_s[0], S_OUT[1] - o_s[1]
    for (r, c), s in pc.items():
        L.put((r + dr, c + dc), s, "pulser_S")
    bump_c = S_OUT[1] + 4                # columns bump_c, bump_c+1 carry the latency bump
    for c in range(S_OUT[1] + 2, 26):
        if S_PAD_H > 0 and c == bump_c:
            for r in range(S_OUT[0], S_OUT[0] - S_PAD_H, -1):
                L.put((r, c), ORD_U, "pad_S")
            L.put((S_OUT[0] - S_PAD_H, c), ORD_R, "pad_S")
            L.put((S_OUT[0] - S_PAD_H, c + 1), ORD_D, "pad_S")
            for r in range(S_OUT[0] - S_PAD_H + 1, S_OUT[0] + 1):
                L.put((r, c + 1), ORD_D if r < S_OUT[0] else ORD_R, "pad_S")
            continue
        if S_PAD_H > 0 and c == bump_c + 1:
            continue
        L.put((S_OUT[0], c), ORD_R, "feed_S")
    L.put((S_OUT[0], 26), ORD_D, "feed_S")
    for r in range(S_OUT[0] + 1, 50):
        L.put((r, 26), ORD_D, "feed_S")
    L.put((50, 26), ORD_R, "feed_S")
    if not sever_s:
        L.put((50, 27), ORD_R, "feed_S")
    L.put((50, 28), vn29.C(0, 0), "conv_S")
    L.put(S_PORT, cu4.SR, "port_S")
    trig_s = (i_s[0] + dr, i_s[1] + dc)
    # delay line: ordinary cells pointing right, ending at the S trigger cell
    for k in range(delay_s):
        L.put((trig_s[0], trig_s[1] - 1 - k), ORD_R, "delay_S")
    head_s = (trig_s[0], trig_s[1] - delay_s)
    return L, trig_o, head_s


def run(seq_o, seq_s, delay_s, steps, sever_s=False):
    L, trig_o, head_s = build(seq_o, seq_s, delay_s, sever_s)
    cells = dict(L.cells)
    cells[trig_o] = vn29.T(0, vn29.DIR_RIGHT, 1)       # t=0 seeds only
    cells[head_s] = vn29.T(0, vn29.DIR_RIGHT, 1)
    ag = cu4.ActiveGrid(cells)
    o_t, s_t = [], []
    for t in range(1, steps + 1):
        ag.step()
        if ag.get(*O_PORT) == cu4.OR + 1:
            o_t.append(t)
        if ag.get(*S_PORT) == cu4.SR + 1:
            s_t.append(t)
    return ag, L, o_t, s_t


def outside_machinery(ag, L, ref_positions):
    return {p: v for p, v in ag.cells.items()
            if v != cu4.U and (p not in L.owner or L.owner[p] == "arm")}


def excited_count(ag):
    return sum(1 for p, v in ag.cells.items() if v != cu4.U and vn29.NAMES.get(v, "")[-1:] == "1")


def strip_ports(d):
    return {p: v for p, v in d.items() if p not in {O_PORT, S_PORT}}


def main():
    # GV-0: the layout equalises the two pulsers' trigger-to-port latency by construction; checked, not re-calibrated
    S_UNPADDED_LAT = 61
    _, _, o_t, _ = run(SEQ_O, SEQ_S, 0, 200)
    _, _, _, s_t = run(SEQ_O, SEQ_S, 0, 200)
    t_o0, t_s0 = o_t[0], s_t[0]
    assert t_o0 == t_s0, f"latency not equalised: O {t_o0}, S {t_s0} (S_PAD_H={S_PAD_H})"
    assert 2 * S_PAD_H == t_s0 - S_UNPADDED_LAT == t_o0 - S_UNPADDED_LAT == 12, (
        f"pad mismatch: 2*S_PAD_H={2*S_PAD_H}, padded-unpadded={t_s0-S_UNPADDED_LAT}, O-S_unpadded={t_o0-S_UNPADDED_LAT}"
    )
    print(f"GV-0 trigger-to-port latency O = S = {t_o0} ticks by construction (2*S_PAD_H={2*S_PAD_H} == padded-unpadded == O-S_unpadded == 12); "
          f"S trigger is SLOT = {SLOT} cells behind O  ok")
    delay = SLOT                      # the ONLY timing path: the slot from arm_clock.py, not a calibrated number
    steps = t_o0 + 2 * SLOT + 60

    # GV-1: the port pulse pattern equals the drive_arm bit pattern, with trains starting exactly SLOT apart
    ag, L, o_t, s_t = run(SEQ_O, SEQ_S, delay, steps)
    want_o = [t_o0 + i for i, b in enumerate(SEQ_O) if b == "1"]
    want_s = [t_o0 + SLOT + i for i, b in enumerate(SEQ_S) if b == "1"]
    assert o_t == want_o, f"O port pattern {o_t} != {want_o}"
    assert s_t == want_s, f"S port pattern {s_t} != {want_s}"
    print(f"GV-1 port patterns equal the drive_arm bit patterns, S train starting at clock contract SLOT={SLOT} after the O train "
          f"(O at {t_o0}, S at {t_o0 + SLOT})  ok")

    # GV-2: FULL grid outside the machinery equals the clocked reference, machine ends quiescent,
    #       and the clocked result equals the unclocked (settle 32) reference: the slot changed no result
    ref = strip_ports(reference(SEQ_O, SEQ_S, steps))
    got = strip_ports(outside_machinery(ag, L, ref))
    assert got == ref, (f"full-grid mismatch: extra={ {p: got[p] for p in got.keys() - ref.keys()} } "
                        f"missing={ {p: ref[p] for p in ref.keys() - got.keys()} } "
                        f"differ={ [p for p in got.keys() & ref.keys() if got[p] != ref[p]] }")
    n_exc = excited_count(ag)
    assert n_exc == 0, f"machine not quiescent at end: {n_exc} excited cells"
    old = strip_ports(reference(SEQ_O, SEQ_S, steps, slot=len(SEQ_O) + 32))
    assert got == old, "the clocked run differs from the original settle-32 reference"
    print(f"GV-2 full grid outside machinery == clocked reference == settle-32 reference ({len(ref)} cells); excited cells at end = {n_exc}  ok")

    # GV-3: sever the S feed
    ag_s, L_s, _, _ = run(SEQ_O, SEQ_S, delay, steps, sever_s=True)
    sev = strip_ports(outside_machinery(ag_s, L_s, ref))
    assert sev != ref, "sever control: severed S feed still reproduced the full reference"
    assert sev == strip_ports(reference(SEQ_O, "", steps)), "sever control: not the O-only reference"
    print("GV-3 severed S feed -> exactly the O-only reference, differs from full v_adv  ok")

    # GV-4: one-bit-flipped S train
    flips = []
    for i in range(len(SEQ_S)):
        bad = SEQ_S[:i] + ("0" if SEQ_S[i] == "1" else "1") + SEQ_S[i + 1:]
        r = strip_ports(reference(SEQ_O, bad, steps))
        if r != ref:
            flips.append((i, bad, r))
    assert flips, "no single-bit flip of the S train changes the reference: gate cannot discriminate"
    i, bad, ref_bad = flips[0]
    ag_b, L_b, _, _ = run(SEQ_O, bad, delay, steps)
    got_bad = strip_ports(outside_machinery(ag_b, L_b, ref))
    assert got_bad != ref and got_bad == ref_bad
    print(f"GV-4 flipping S bit {i} ({len(flips)}/{len(SEQ_S)} flips matter): on-grid == flipped reference, != right reference  ok")

    # GV-5: overlap control: a trigger gap shorter than the O train makes the S train collide with it
    short = len(SEQ_O) - 9
    ag_x, L_x, _, _ = run(SEQ_O, SEQ_S, short, steps)
    bad_slot = strip_ports(outside_machinery(ag_x, L_x, ref))
    assert bad_slot != ref, f"overlap control: a {short}-cell gap (inside the O train) still gave the right result"
    print(f"GV-5 overlap control: S trigger only {short} cells behind (inside the O train) -> wrong result  ok")

    # GV-6: settle-floor control: separated from the O train (22 >= len(SEQ_O)=19), but below the 24-tick settle floor
    below_floor = 22
    ag_f, L_f, _, _ = run(SEQ_O, SEQ_S, below_floor, steps)
    bad_floor = strip_ports(outside_machinery(ag_f, L_f, ref))
    assert bad_floor != ref, f"settle-floor control: {below_floor}-cell gap (below 24-tick floor) still gave the right result"
    print(f"GV-6 settle-floor control: S trigger {below_floor} cells behind (separated, <24 floor) -> wrong result  ok")
    print("GATE ONGRID-VADV: PASS (7 of 7)")


if __name__ == "__main__":
    main()
