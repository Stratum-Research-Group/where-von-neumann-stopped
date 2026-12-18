#!/usr/bin/env python3
"""ONGRID-VADV-GATE: a full v_adv (O-train then S-train, 32-step settle between) executed by on-grid
pulsers through both arm ports, compared on the FULL grid against the host-driven drive_arm reference.

Machinery is placed in declared free space with a collision guard. The host seeds t=0 trigger cells only.
Controls: sever the S feed; one-bit-flipped S train (flip chosen from bits that change the reference).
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

SEQ_O = "1100011001101011100"
SEQ_S = "1101111011"
SETTLE = 32
AR, AC = 50, 30                      # arm origin tip
O_PORT = (AR + 1, AC - 1)
S_PORT = (AR + 0, AC - 1)
ORD_R, ORD_U, ORD_D = cu4.OR, cu4.OU, cu4.OD
ARM = {(AR, AC): cu4.SR, (AR, AC + 1): cu4.SR, (AR + 1, AC): cu4.OR, (AR + 1, AC + 1): cu4.OU}
O_OUT = (80, 27)                     # O pulser out_pos; its terminal C00 sits at (80,28)
S_OUT = (30, 13)                     # S pulser out_pos; its terminal C00 sits at (30,14)


def reference(seq_o, seq_s, steps):
    ag = cu4.ActiveGrid(dict(ARM))
    cu4.drive_arm(ag, O_PORT, cu4.OR + 1, cu4.OR, seq_o, SETTLE)
    cu4.drive_arm(ag, S_PORT, cu4.SR + 1, cu4.SR, seq_s, SETTLE)
    for _ in range(max(0, steps - (len(seq_o) + len(seq_s) + 2 * SETTLE))):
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
    for c in range(S_OUT[1] + 2, 26):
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


def calibrate():
    _, _, o_t, _ = run(SEQ_O, SEQ_S, 0, 400)
    _, _, _, s_t = run(SEQ_O, SEQ_S, 0, 400)
    assert o_t and s_t, f"port never excited: O={o_t[:3]} S={s_t[:3]}"
    return o_t[0], s_t[0]


def outside_machinery(ag, L, ref_positions):
    return {p: v for p, v in ag.cells.items()
            if v != cu4.U and (p not in L.owner or L.owner[p] == "arm")}


def excited_count(ag):
    return sum(1 for p, v in ag.cells.items() if v != cu4.U and vn29.NAMES.get(v, "")[-1:] == "1")


def main():
    t_o0, t_s0 = calibrate()
    delay = t_o0 + len(SEQ_O) + SETTLE - t_s0
    assert delay >= 0, f"S would start before O finishes: delay={delay}"
    steps = t_o0 + len(SEQ_O) + SETTLE + len(SEQ_S) + SETTLE + 60
    print(f"calibration: O first at t={t_o0}, S first at t={t_s0} (undelayed), S delay line = {delay} cells")

    # 1. pattern at the ports must equal the reference bit pattern, not just the end state
    ag, L, o_t, s_t = run(SEQ_O, SEQ_S, delay, steps)
    want_o = [t_o0 + i for i, b in enumerate(SEQ_O) if b == "1"]
    want_s = [t_o0 + len(SEQ_O) + SETTLE + i for i, b in enumerate(SEQ_S) if b == "1"]
    assert o_t == want_o, f"O port pattern {o_t} != {want_o}"
    assert s_t == want_s, f"S port pattern {s_t} != {want_s}"
    print(f"GV-1 port patterns equal the drive_arm bit patterns (O {len(o_t)} pulses, S {len(s_t)} pulses)  ok")

    # 2. FULL-grid comparison outside the machinery, plus genuine quiescence
    ref = reference(SEQ_O, SEQ_S, steps)
    got = outside_machinery(ag, L, ref)
    ref_out = {p: v for p, v in ref.items() if p not in {O_PORT, S_PORT}}
    got_out = {p: v for p, v in got.items() if p not in {O_PORT, S_PORT}}
    assert got_out == ref_out, (
        f"full-grid mismatch: extra={ {p: got_out[p] for p in got_out.keys() - ref_out.keys()} } "
        f"missing={ {p: ref_out[p] for p in ref_out.keys() - got_out.keys()} } "
        f"differ={ [p for p in got_out.keys() & ref_out.keys() if got_out[p] != ref_out[p]] }")
    n_exc = excited_count(ag)
    assert n_exc == 0, f"machine not quiescent at end: {n_exc} excited cells"
    print(f"GV-2 full grid outside machinery == reference ({len(ref_out)} cells); excited cells at end = {n_exc}  ok")

    # 3. sever the S feed: result must equal the O-only reference and differ from the full reference
    ag_s, L_s, _, s_sev = run(SEQ_O, SEQ_S, delay, steps, sever_s=True)
    sev = {p: v for p, v in outside_machinery(ag_s, L_s, ref).items() if p not in {O_PORT, S_PORT}}
    assert sev != ref_out, "sever control: severed S feed still reproduced the full reference"
    o_only = {p: v for p, v in reference(SEQ_O, "", steps).items() if p not in {O_PORT, S_PORT}}
    assert sev == o_only, "sever control: severed result is not the O-only reference"
    print("GV-3 severed S feed -> exactly the O-only reference, differs from full v_adv  ok")

    # 4. one-bit-flipped S train, flip chosen from bits that change the reference outcome
    flips = []
    for i in range(len(SEQ_S)):
        bad = SEQ_S[:i] + ("0" if SEQ_S[i] == "1" else "1") + SEQ_S[i + 1:]
        r = {p: v for p, v in reference(SEQ_O, bad, steps).items() if p not in {O_PORT, S_PORT}}
        if r != ref_out:
            flips.append((i, bad, r))
    assert flips, "no single-bit flip of the S train changes the reference: gate cannot discriminate"
    i, bad, ref_bad = flips[0]
    ag_b, L_b, _, _ = run(SEQ_O, bad, delay, steps)
    got_bad = {p: v for p, v in outside_machinery(ag_b, L_b, ref).items() if p not in {O_PORT, S_PORT}}
    assert got_bad != ref_out, "one-bit flip was not detected"
    assert got_bad == ref_bad, "one-bit flip result is not the reference for the flipped train"
    print(f"GV-4 flipping S bit {i} ({len(flips)}/{len(SEQ_S)} flips matter): on-grid == flipped reference, != right reference  ok")
    print("GATE ONGRID-VADV: PASS (4 of 4)")


if __name__ == "__main__":
    main()
