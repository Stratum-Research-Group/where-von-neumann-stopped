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
  SB-2  B from b1 inhibits, through a one-confluent bridge on the line. The
        export is ordinary class and the inhibit input takes a special
        excitation, and vn29.py lines 145-148 let a transmission cell receive
        only from its own class, so no wire can carry it. Lines 149-155 let an
        excited confluent excite either class, so a C00 on the line is the
        bridge. The window is 23 launch steps wide and closes at 23.
  SB-3  the bridge measured on its own: an ordinary pulse at (70,83) produces an
        excited special at (70,85) three steps later.
  SB-4  control: severing the A route makes the slot fire with A=0, which shows
        the confluent fires only when every aimed ordinary input is excited in
        the same step. An attached but quiescent wire blocks; an absent one does
        not. That is why the strobe window in SB-1 is one step wide.

Run:  python3 temp/vn29-step3/step3_slot_from_band_gate.py
"""
import os
import sys

def _repo_root():
    """Walk up to the checkout that holds tests/vn29-constructor, so the file works from
    tests/vn29-constructor/153-crossover and from the temp/vn29-step3 mirror alike."""
    d = os.path.dirname(os.path.abspath(__file__))
    while True:
        if os.path.isdir(os.path.join(d, "tests", "vn29-constructor")):
            return d
        parent = os.path.dirname(d)
        if parent == d:
            break
        d = parent
    return os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))

REPO = os.environ.get("WVNS_REPO") or _repo_root()
# The modules this gate imports read WVNS_REPO themselves and default to a path on
# one machine, so the resolved root is exported before the imports run.
os.environ["WVNS_REPO"] = REPO
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "153-crossover"))
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "01-stage2-figure-fidelity"))
import variant_b as vb
import vn29

T, C = vn29.T, vn29.C
R, UP, LEFT, DN = vn29.DIR_RIGHT, vn29.DIR_UP, vn29.DIR_LEFT, vn29.DIR_DOWN
O_R, O_U, O_L, O_D = T(0, R, 0), T(0, UP, 0), T(0, LEFT, 0), T(0, DN, 0)
SO_U = T(1, UP, 0)
SO_R = T(1, R, 0)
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
B_WIRE = [(67, 88), (67, 89)]   # west-kill tap and kill aimed right at OUT (67, 90)
B_FAR = (70, 90)

A_ROUTE = ([(14, c) for c in range(71, 101)]
           + [(r, 100) for r in range(15, 67)]
           + [(66, c) for c in range(99, 94, -1)])
B_ROUTE = ([(22, c) for c in range(71, 73)]
           + [(r, 72) for r in range(23, 71)]
           + [(70, c) for c in range(73, 84)])
CONV = (70, 84)                       # ordinary-to-special bridge: one confluent
CONV_PREV = (70, 83)                  # last ordinary cell, aimed at the bridge
B_SPECIAL = [(70, 85), (69, 85), (68, 85), (67, 85), (67, 86), (67, 87)]   # special line from the converter to the west-kill tap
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

    put(CONV, C(0, 0), "conv")
    for i, p in enumerate(B_SPECIAL):
        nxt = B_SPECIAL[i + 1] if i + 1 < len(B_SPECIAL) else B_WIRE[0]
        dr, dc = nxt[0] - p[0], nxt[1] - p[1]
        d = {(0, 1): R, (0, -1): LEFT, (1, 0): DN, (-1, 0): UP}[(dr, dc)]
        put(p, T(1, d, 0), "b_special")
    put(CF, C(0, 0), "slot_cf")
    put(OUT, O_R, "slot_out")
    for p in A_WIRE:
        put(p, O_L, "slot_A")
    for p in STROBE_WIRE:
        put(p, O_D, "slot_strobe")
    for p in ARM:
        put(p, O_R, "slot_arm")
    for p in B_WIRE:
        put(p, T(1, R, 0), "slot_B")
    for route, far, who in ((A_ROUTE, A_FAR, "route_A"),
                            (B_ROUTE, CONV, "route_B"),
                            (S_ROUTE, STROBE_FAR, "route_S")):
        for i, p in enumerate(route):
            nxt = route[i + 1] if i + 1 < len(route) else far
            put(p, dir_to(p, nxt), who)
    return cells, owners


def excited(v):
    return vn29.is_T(v) and vn29.t_parts(v)[2] == 1


def run(bits, train_start=85, b_start=None, b_inject=None, sever_train=None,
        sever_A=False, sever_pos=None, steps=340):
    cells, _ = build(bits_4=bits, sever_train=sever_train)
    if sever_A:
        for p in A_ROUTE + A_WIRE:
            cells.pop(p, None)
    if sever_pos is not None:
        cells.pop(sever_pos, None)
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

    window = [bs for bs in range(0, 60) if not run((1, 1, 0, 0), b_start=bs)]
    late = run((1, 1, 0, 0), b_start=40)
    good = bool(window) and bool(late)
    ok = ok and good
    print("SB-2 B from b1 through the confluent bridge: inhibits at launch steps %s..%s, "
          "and fires at t=%s when launched at 40  %s"
          % (window[0] if window else None, window[-1] if window else None,
             late[0] if late else None, "ok" if good else "MISS"))

    cells_c, _ = build(bits_4=(1, 1, 0, 0))
    ag_c = vb.cu4.ActiveGrid(cells_c)
    t_ord = t_spec = None
    for t in range(160):
        if t_ord is None and excited(ag_c.get(*CONV_PREV)):
            t_ord = t
        if t_spec is None and excited(ag_c.get(*B_SPECIAL[0])):
            t_spec = t
        ag_c.step()
    good = t_ord is not None and t_spec is not None and t_spec > t_ord
    ok = ok and good
    print("SB-3 bridge: ordinary pulse at %s t=%s -> excited special at %s t=%s  %s"
          % (CONV_PREV, t_ord, B_SPECIAL[0], t_spec, "ok" if good else "MISS"))

    blocked = not run((0, 0, 0, 0))
    unblocked = bool(run((0, 0, 0, 0), sever_A=True))
    good = blocked and unblocked
    ok = ok and good
    print("SB-4 quiescent A blocks the strobe (%s) and severing A unblocks it (%s)  %s"
          % ("silent" if blocked else "fires", "fires" if unblocked else "silent",
             "ok" if good else "MISS"))

    # SB-5: 8-combination (A, B, strobe) matrix on west-kill wiring
    matrix_results = []
    for a_bit in (0, 1):
        for b_bit in (0, 1):
            for s_bit in (0, 1):
                arm_t = run((a_bit, b_bit, 0, 0), train_start=85 if s_bit else 100, b_start=0 if b_bit else None)
                expected_fire = (a_bit == 1 and b_bit == 0 and s_bit == 1)
                assert bool(arm_t) == expected_fire, (
                    f"SB-5 matrix fail at (A={a_bit}, B={b_bit}, S={s_bit}): arm_t={arm_t}"
                )
                matrix_results.append(((a_bit, b_bit, s_bit), arm_t))
    print("SB-5 8-combination (A, B, strobe) matrix (all driven from band):  ok")
    for (a_bit, b_bit, s_bit), arm_t in matrix_results:
        print("  (A=%d, B=%d, S=%d) -> %s" % (a_bit, b_bit, s_bit, arm_t[0] if arm_t else "-"))

    # SB-6: physical wire-cut controls for B (b1) and strobe (train_adv)
    arm_cut_b1 = run((1, 1, 0, 0), train_start=85, b_start=0, sever_pos=(22, 71))
    arm_cut_s = run((1, 0, 0, 0), train_start=85, sever_pos=(54, 76))
    good_severs = (arm_cut_b1 == [118]) and (arm_cut_s == [])
    ok = ok and good_severs
    print("SB-6 severs: cut b1 with (1,1,0,0) fires at %s, cut train_adv silent %s  %s"
          % (arm_cut_b1, arm_cut_s, "ok" if good_severs else "MISS"))

    cells, _ = build(bits_4=(1, 0, 0, 0))
    print()
    print("cells: band %d, routes %d, slot 17, total %d" % (len(band), len(routes), len(cells)))
    print("GATE SLOT-FROM-BAND: %s (A, B and the strobe all come off the band; B crosses "
          "from ordinary to special through one confluent)" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
