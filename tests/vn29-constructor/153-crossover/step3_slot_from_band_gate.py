#!/usr/bin/env python3
"""SLOT-FROM-BAND: a Step 3 opcode slot taking its bits from Variant B's export band.

WHY IT EXISTS
  STEP3-HANDOVER.md item 1 was blocked: under Variant A only b0 and b3 are
  reachable from outside the store band, so the two extra bit lines a slot needs
  could not be routed. Variant B exports all four independently. This gate puts
  one Step 3 slot on the band and measures what the band can and cannot drive,
  rather than driving the slot from host-set far cells as opcode_slot_gate.py does.

WHAT IS MEASURED
  Bit A arrives from the b0 export (row 14), bit B from the b1 export (row 22),
  the strobe from the advance train (row 54). Nothing is set on a slot cell after
  t=0. The one host act in the run is starting the advance train, which is the
  sequencer's act and is what SB-1 and SB-2 measure.

  SB-0  the three routes share no cell with the band or the trains.
  SB-1  A from b0 drives the confluent: the slot fires, and only at the one
        advance-train start that puts the strobe at the confluent with A. The
        sweep over 70..100 is the strobe window.
  SB-2  NEGATIVE: B from b1 does not inhibit at any launch step. The export is
        ordinary class and the slot's inhibit input takes a special excitation.
  SB-3  control: injecting an excited special at the inhibit input does inhibit,
        so the path is sound and the gap is a class conversion plus delay.
  SB-4  control: severing the A route makes the slot fire with A=0, which shows
        the confluent fires only when every aimed ordinary input is excited in
        the same step. An attached but quiescent wire blocks; an absent one does
        not. That is why the strobe window in SB-1 is one step wide.

Run:  WVNS_REPO=<checkout> python3 tests/vn29-constructor/153-crossover/step3_slot_from_band_gate.py
"""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "153-crossover"))
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "01-stage2-figure-fidelity"))
import variant_b as vb
import vn29

T, C = vn29.T, vn29.C
R, UP, LEFT, DN = vn29.DIR_RIGHT, vn29.DIR_UP, vn29.DIR_LEFT, vn29.DIR_DOWN
O_R, O_U, O_L, O_D = T(0, R, 0), T(0, UP, 0), T(0, LEFT, 0), T(0, DN, 0)
SO_U = T(1, UP, 0)
SX_U = T(1, UP, 1)

ORIGIN = (66, 90)
CF = ORIGIN
OUT = (67, 90)
A_WIRE = [(66, c) for c in range(91, 95)]
A_FAR = (66, 94)
STROBE_WIRE = [(r, 90) for r in range(65, 61, -1)]
STROBE_FAR = (62, 90)
ARM = [(67, c) for c in range(91, 95)]
ARM_PROBE = (67, 94)
B_WIRE = [(68, 90), (69, 90), (70, 90)]
B_FAR = (70, 90)

A_ROUTE = ([(14, c) for c in range(71, 101)]
           + [(r, 100) for r in range(15, 67)]
           + [(66, c) for c in range(99, 94, -1)])
B_ROUTE = ([(22, c) for c in range(71, 73)]
           + [(r, 72) for r in range(23, 71)]
           + [(70, c) for c in range(73, 90)])
S_ROUTE = [(54, c) for c in range(86, 91)] + [(r, 90) for r in range(55, 62)]

TRAIN_SRC = (54, 75)
B_SRC = (22, 50)


def dir_to(a, b):
    d = (b[0] - a[0], b[1] - a[1])
    for step, st in (((0, 1), O_R), ((0, -1), O_L), ((1, 0), O_D), ((-1, 0), O_U)):
        if d == step:
            return st
    raise AssertionError("route step %s -> %s is not a single cell" % (a, b))


def build(bits_4=(0, 0, 0, 0), sever_train=None):
    cells, owners = vb.build_variant_b(bits_4=bits_4, sever_train=sever_train)

    def put(pos, val, who):
        vb.set_guarded(cells, owners, pos, val, who)

    put(CF, C(0, 0), "slot_cf")
    put(OUT, O_R, "slot_out")
    for p in A_WIRE:
        put(p, O_L, "slot_A")
    for p in STROBE_WIRE:
        put(p, O_D, "slot_strobe")
    for p in ARM:
        put(p, O_R, "slot_arm")
    for p in B_WIRE:
        put(p, SO_U, "slot_B")
    for route, far, who in ((A_ROUTE, A_FAR, "route_A"),
                            (B_ROUTE, B_FAR, "route_B"),
                            (S_ROUTE, STROBE_FAR, "route_S")):
        for i, p in enumerate(route):
            nxt = route[i + 1] if i + 1 < len(route) else far
            put(p, dir_to(p, nxt), who)
    return cells, owners


def excited(v):
    return vn29.is_T(v) and vn29.t_parts(v)[2] == 1


def run(bits, train_start=85, b_start=None, b_inject=None, sever_train=None,
        sever_A=False, steps=340):
    cells, _ = build(bits_4=bits, sever_train=sever_train)
    if sever_A:
        for p in A_ROUTE + A_WIRE:
            cells.pop(p, None)
    cells[TRAIN_SRC] = O_R
    if b_start is not None:
        cells[B_SRC] = O_R
    ag = vb.cu4.ActiveGrid(cells)
    fires = []
    for t in range(steps):
        if t == train_start:
            ag.set(*TRAIN_SRC, T(0, R, 1))
        if b_start is not None and t == b_start:
            ag.set(*B_SRC, T(0, R, 1))
        if b_inject is not None:
            ag.set(*B_FAR, SX_U if t == b_inject else SO_U)
        if excited(ag.get(*ARM_PROBE)):
            fires.append(t)
        ag.step()
    return fires


def main():
    ok = True

    band, _ = vb.build_variant_b(bits_4=(1, 0, 0, 0))
    routes = set(A_ROUTE) | set(B_ROUTE) | set(S_ROUTE)
    shared = sorted(p for p in routes if p in band)
    print("SB-0 routes: %d cells, %d shared with the band or the trains  %s"
          % (len(routes), len(shared), "ok" if not shared else "COLLISION"))
    ok = ok and not shared

    fired_at = [ts for ts in range(70, 101) if run((1, 0, 0, 0), train_start=ts)]
    good = fired_at == [85]
    ok = ok and good
    fires = run((1, 0, 0, 0), train_start=85)
    print("SB-1 A from b0: fires only with the advance train started at %s, "
          "arm excited at t=%s  %s"
          % (fired_at, fires[0] if fires else None, "ok" if good else "MISS"))

    silent = [bs for bs in range(60, 129) if not run((1, 1, 0, 0), b_start=bs)]
    print("SB-2 B from b1: inhibits at %d of 69 launch steps 60..128  %s"
          % (len(silent), "NEGATIVE (class mismatch)" if not silent else "inhibits"))

    window = [bs for bs in range(96, 121) if not run((1, 0, 0, 0), b_inject=bs)]
    good = bool(window) and max(window) < 118
    ok = ok and good
    print("SB-3 special injected at the inhibit input: inhibits at launch steps "
          "%s..%s against a fire at t=118  %s"
          % (window[0] if window else None, window[-1] if window else None,
             "ok" if good else "MISS"))

    blocked = not run((0, 0, 0, 0))
    unblocked = bool(run((0, 0, 0, 0), sever_A=True))
    good = blocked and unblocked
    ok = ok and good
    print("SB-4 quiescent A blocks the strobe (%s) and severing A unblocks it (%s)  %s"
          % ("silent" if blocked else "fires", "fires" if unblocked else "silent",
             "ok" if good else "MISS"))

    cells, _ = build(bits_4=(1, 0, 0, 0))
    print()
    print("cells: band %d, routes %d, slot 17, total %d" % (len(band), len(routes), len(cells)))
    print("GATE SLOT-FROM-BAND: %s (A and the strobe come off the band; the inhibit "
          "line needs a class converter)" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
