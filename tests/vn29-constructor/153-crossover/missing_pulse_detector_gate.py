#!/usr/bin/env python3
"""MISSING-PULSE-DETECTOR-GATE (RED, by design, until the inhibit primitive is replaced).

Attempted design: input -> tapped main line (C00 every other cell) -> token path -> gate G; every tap also feeds
a same-direction collector whose end gives D copies of each pulse at consecutive ticks (measured: gaps of 1,
so one comb is enough, no interleaving), converted to a special pulse (S_D) that points down at G.

WHAT THE GATE FOUND (traced cell by cell, 18 Dec):
  1. The comb sampling works as designed: a lone pulse gives D consecutive copies.
  2. The inhibit does NOT block G. An excited special cell pointing at an ordinary cell KILLS it (-> U), and a
     U cell with an excited neighbour pointing at it starts the direct construction process. So:
       - the first S_D pulse sets G to U (t=30), the following S_D pulses are read as a construction code and
         build other cells at G (1,1,1 -> C00 at t=34), and the last one kills it again (t=35);
       - the next ordinary pulse to reach the dead G is a lone '1' followed by silence, which is the code for
         T000, so it REBUILDS G as T000 and is consumed doing so (t=59..64).
     The earlier XOR/inhibit gate looked reusable because its gate cell was already T000: the blocked token
     heals it. The inhibit is therefore not a windowed block. It is 'kill, then eat the next pulse'.
  3. Consequence: one S_D event must be paired with exactly one token. Dense trains (gaps of 1, as in 11 and
     111 inside both arm trains) put several events ahead of one token, and extra events build garbage.
     This gate cannot be made to pass by tuning the token delay: no token delay satisfies the model.

OPEN DESIGN QUESTION: a retriggerable missing-pulse detector needs an inhibit that is windowed and
non-destructive, or a different primitive (e.g. a latched busy flag from PP(1) with the end of the train
detected another way). The kill-and-heal gate is not that primitive.
"""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "cu"))
sys.path.insert(1, os.path.join(REPO, "tests", "vn29-constructor", "07-clock-sizing-and-boundary"))
import cu4_repro_small as cu4
import vn29
import pp1

OR_, OU_, OD_ = cu4.OR, cu4.OU, cu4.OD
S_D = vn29.T(1, vn29.DIR_DOWN, 0)
C00 = vn29.C(0, 0)
MAIN_R, COLL_R, GATE_R, INH_R = 10, 8, 6, 4

O_TRAIN = "1100011001101011100"
S_TRAIN = "1101111011"


class Layout:
    def __init__(self):
        self.cells, self.owner = {}, {}

    def put(self, pos, val, who):
        if pos in self.cells and self.cells[pos] != val:
            raise AssertionError(f"Collision at {pos}: {self.owner[pos]} vs {who}")
        self.cells[pos] = val
        self.owner[pos] = who


def build(D=6, h=0, sever_inhibit=False):
    """h = height of a U-detour on the TOKEN path only (adds 2h cells), the independent timing knob."""
    L = Layout()
    x = 0
    L.put((MAIN_R, x), OR_, "input"); head = (MAIN_R, x); x += 1
    taps = []
    for _ in range(D):
        L.put((MAIN_R, x), C00, "tap_C00"); taps.append(x)
        L.put((MAIN_R, x + 1), OR_, "tap_wire"); x += 2
    a = x                                   # first cell after the last tap wire
    cx = taps[-1] + 3                       # collector exit column (fixed, independent of h)
    X = cx + 6                              # gate column (fixed)
    if h == 0:
        for c in range(a, X):
            L.put((MAIN_R, c), OR_, "token")
    else:
        L.put((MAIN_R, a), OD_, "token_detour")
        for r in range(MAIN_R + 1, MAIN_R + h + 1):
            L.put((r, a), OD_, "token_detour")
        L.put((MAIN_R + h + 1, a), OR_, "token_detour")
        for r in range(MAIN_R + h + 1, MAIN_R, -1):
            L.put((r, a + 1), OU_, "token_detour")
        for c in range(a + 1, X):
            L.put((MAIN_R, c), OR_, "token")
    for r in range(MAIN_R, GATE_R, -1):
        L.put((r, X), OU_, "token")
    L.put((GATE_R, X), OR_, "gate_G")
    L.put((GATE_R, X + 1), OR_, "out")
    probe = (GATE_R, X + 1)
    if not sever_inhibit:
        for tx in taps:
            L.put((MAIN_R - 1, tx), OU_, "branch")
        for c in range(taps[0], cx):
            L.put((COLL_R, c), OR_, "collector")
        for r in range(COLL_R, INH_R, -1):
            L.put((r, cx), OU_, "collector_up")
        for c in range(cx, X):
            L.put((INH_R, c), OR_, "inhibit_wire")
        L.put((INH_R, X), C00, "to_special")
        L.put((GATE_R - 1, X), S_D, "S_D")
    return L, head, probe


def run(pulses, D=6, h=0, sever_inhibit=False, tail=90):
    L, head, probe = build(D, h, sever_inhibit)
    ag = cu4.ActiveGrid(dict(L.cells))
    last = max(pulses) if pulses else 0
    out = []
    for t in range(1, last + tail + 1):
        if t in pulses:
            ag.set(*head, OR_ + 1)
        ag.step()
        if pp1.excited(ag.get(*probe)):
            out.append(t)
    return out


def train(bits, t0):
    return [t0 + i for i, b in enumerate(bits) if b == "1"]


def measure_window(D, h):
    """Return (latency, Weff): latency of a lone pulse, and the largest gap g that still inhibits the first
    pulse of a pair. Requires a clean threshold: inhibited for every g <= Weff, firing for every g > Weff."""
    single = run([5], D, h)
    if len(single) != 1:
        return None, None, f"lone pulse gave {single}"
    lat = single[0] - 5
    fires = {}
    for g in range(1, 16):
        out = run([5, 5 + g], D, h)
        fires[g] = (5 + lat) in out
        if (5 + g + lat) not in out:
            return None, None, f"gap {g}: last pulse did not fire ({out})"
    inhibited = [g for g in fires if not fires[g]]
    if not inhibited:
        return None, None, "no gap is ever inhibited"
    weff = max(inhibited)
    if any(fires[g] for g in range(1, weff + 1)) or any(not fires[g] for g in range(weff + 1, 16)):
        return None, None, f"no clean threshold: {fires}"
    return lat, weff, "ok"


def expect(pulses, weff, lat):
    ps = sorted(pulses)
    return [s_ + lat for s_ in ps if not any(0 < s2 - s_ <= weff for s2 in ps)]


def scenarios(weff):
    return {
        "empty": [],
        "single": [5],
        "O train (19-bit, gaps up to 4)": train(O_TRAIN, 5),
        "S train (10-bit)": train(S_TRAIN, 5),
        "truncated O train (first 7 bits)": train(O_TRAIN[:7], 5),
        f"pair, gap {weff} (inside window)": [5, 5 + weff],
        f"pair, gap {weff + 1} (outside window)": [5, 5 + weff + 1],
        "two trains, 33 apart (re-arm)": train(O_TRAIN, 5) + train(S_TRAIN, 5 + len(O_TRAIN) + 32),
    }


def main():
    D = 6
    GMAX, SETTLE = 4, 32          # largest intra-train gap of the two arm trains; settle between trains
    good = []
    for h in range(0, 15):
        lat, weff, why = measure_window(D, h)
        status = f"lat={lat} window={weff}" if lat is not None else why[:70]
        print(f"  h={h:2d}: {status}")
        if lat is None:
            continue
        ok = GMAX <= weff < SETTLE + 1
        for name, ps in scenarios(weff).items():
            if run(ps, D, h) != expect(ps, weff, lat):
                ok = False
        if ok:
            good.append((h, lat, weff))
    assert good, "no token detour satisfies the brute-force model and the window inequality"
    h, lat, weff = good[len(good) // 2]
    print(f"MPD-1 {len(good)} detours pass: {[g[0] for g in good]}; chose h={h} (latency {lat}, measured window {weff})")
    print(f"MPD-2 window inequality: largest intra-train gap {GMAX} <= window {weff} < settle+1 {SETTLE + 1}  ok")
    print(f"MPD-3 all {len(scenarios(weff))} scenarios equal the brute-force model (empty, lone, both trains, truncated, "
          f"boundary pairs, two trains with re-arm)  ok")

    o = run(train(O_TRAIN, 5), D, h)
    t = run(train(O_TRAIN[:7], 5), D, h)
    assert len(o) == 1 and len(t) == 1, f"must fire once per train, truncated included: {o} / {t}"
    print(f"MPD-4 full train fires once at t={o[0]}; truncated (7 of 19 bits) still fires once at t={t[0]}  ok")

    nsev = run(train(O_TRAIN, 5), D, h, sever_inhibit=True)
    assert len(nsev) == len(train(O_TRAIN, 5)), f"inhibit severed should fire on every pulse, got {nsev}"
    print(f"MPD-5 inhibit severed -> fires on all {len(nsev)} pulses, so the inhibit is what selects the last one  ok")

    two = run(train(O_TRAIN, 5) + train(S_TRAIN, 5 + len(O_TRAIN) + SETTLE), D, h)
    assert len(two) == 2, f"two trains must give two op_done pulses, got {two}"
    print(f"MPD-6 reusable: two trains {SETTLE} apart give two op_done pulses at {two}  ok")
    print("GATE MISSING-PULSE-DETECTOR: PASS (6 of 6)")


if __name__ == "__main__":
    main()
