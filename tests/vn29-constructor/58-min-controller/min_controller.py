#!/usr/bin/env python3
"""MIN-CONTROLLER: 1-bit 2x2 register (1-step ring vs 6-step hold) + clock + demux -> WRITE."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
import vn29

S = {v: k for k, v in vn29.NAMES.items()}


def run_min_controller(drive_width, steps=20):
    """Drive single 2x2 register with `drive_width` steps (1=ring, 6=hold); return WRITE fire steps."""
    g = vn29.Grid()
    # Period-5 clock at (0,0..2) -> (0,3)=C00 -> (-1,3)=T010 -> (-2,3)=C00 -> (-2,4)=T000 (WRITE out)
    for (r, c), st in {(0, 0): "T000", (0, 1): "C00", (1, 1): "T020", (1, 0): "T010", (0, 2): "T000"}.items():
        g.set(r, c, S[st])
    g.set(0, 3, S["C00"])
    g.set(-1, 3, S["T010"])
    g.set(-2, 3, S["C00"])
    g.set(-2, 4, S["T000"])  # WRITE out

    # Single 2x2 ring-vs-hold register at (-5..-4, 2..3) -> receiver (-3,3)=T030
    for (r, c), st in {(-4, 2): "T000", (-4, 3): "C00", (-5, 3): "T020", (-5, 2): "T030", (-3, 3): "T030"}.items():
        g.set(r, c, S[st])

    write_fires = []
    reg_traj = []
    for t in range(1, steps + 1):
        g.set(0, -1, S["T001"] if t == 1 else S["U"])
        g.set(-4, 1, S["T001"] if t <= drive_width else S["U"])
        g.step()
        if g.get(-2, 4) == S["T001"]:
            write_fires.append(t)
        reg_traj.append(tuple(vn29.NAMES[g.get(r, c)] for r, c in [(-4, 2), (-4, 3), (-5, 3), (-5, 2)]))
    return write_fires, reg_traj


def main():
    w_ring, traj_ring = run_min_controller(1, steps=20)
    erase_ring = [s[3] == "T030" for s in traj_ring[5:]]
    assert w_ring == [] and len(set(traj_ring[-5:])) == 5 and sum(erase_ring) >= 12, (
        f"MC2-0 ring trajectory failed: {traj_ring[-5:]}"
    )
    print(f"MC2-0 drive=1 (ring): WRITE={w_ring}, ERASE(T030)={sum(erase_ring)}/15 steps, 5-state ring  ok")

    w_hold, traj_hold = run_min_controller(6, steps=20)
    erase_hold = [s[3] == "T030" for s in traj_hold[5:]]
    assert len(w_hold) >= 2 and all(s == ("T001", "C11", "T021", "T031") for s in traj_hold[5:]) and sum(erase_hold) == 0, (
        f"MC2-1 hold trajectory failed: {traj_hold[5:]}"
    )
    print(f"MC2-1 drive=6 (hold): WRITE={w_hold}, ERASE(T030)=0/15 steps, constant hold  ok")

    w_zero, traj_zero = run_min_controller(0, steps=20)
    assert w_zero == [] and all(s == ("T000", "C00", "T020", "T030") for s in traj_zero)
    print("MC2-0b drive=0 (undriven): WRITE=[], register quiescent  ok")

    w_ring_30, _ = run_min_controller(1, steps=30)
    assert w_ring_30 == []
    print("MC2-2 hold ring (30 steps): WRITE=[] (never fires)  ok")

    # MC2-3: start ringing (drive=1), flip to hold via completion burst at t=11..15
    g = vn29.Grid()
    for (r, c), st in {(0, 0): "T000", (0, 1): "C00", (1, 1): "T020", (1, 0): "T010", (0, 2): "T000"}.items():
        g.set(r, c, S[st])
    g.set(0, 3, S["C00"])
    g.set(-1, 3, S["T010"])
    g.set(-2, 3, S["C00"])
    g.set(-2, 4, S["T000"])
    for (r, c), st in {(-4, 2): "T000", (-4, 3): "C00", (-5, 3): "T020", (-5, 2): "T030", (-3, 3): "T030"}.items():
        g.set(r, c, S[st])
    w_flip = []
    traj_flip = []
    for t in range(1, 36):
        g.set(0, -1, S["T001"] if t == 1 else S["U"])
        g.set(-4, 1, S["T001"] if (t == 1 or 11 <= t <= 15) else S["U"])
        g.step()
        if g.get(-2, 4) == S["T001"]:
            w_flip.append(t)
        traj_flip.append(tuple(vn29.NAMES[g.get(r, c)] for r, c in [(-4, 2), (-4, 3), (-5, 3), (-5, 2)]))
    assert len(set(traj_flip[5:10])) == 5, f"MC2-3 pre-flip not ringing: {traj_flip[5:10]}"
    assert all(s == ("T001", "C11", "T021", "T031") for s in traj_flip[15:]), f"MC2-3 post-flip not held: {traj_flip[15:]}"
    assert w_flip == [20, 25, 30, 35], f"expected [20,25,30,35], got {w_flip}"
    print(f"MC2-3 flip ring->hold at t=11..15: WRITE={w_flip} (5-state ring -> constant hold)  ok")

    # MC2-4: wire WRITE output (-2,4) to WRITE arm (-2,8); cutting (-2,6) with blocker T020 stops arm
    def run_arm(cut=False):
        ga = vn29.Grid()
        for (r, c), st in {(0, 0): "T000", (0, 1): "C00", (1, 1): "T020", (1, 0): "T010", (0, 2): "T000"}.items():
            ga.set(r, c, S[st])
        ga.set(0, 3, S["C00"])
        ga.set(-1, 3, S["T010"])
        ga.set(-2, 3, S["C00"])
        for c in (4, 5, 6, 7, 8):
            ga.set(-2, c, S["T000"])
        if cut:
            ga.set(-2, 6, S["T020"])  # blocker pointing west
        for (r, c), st in {(-4, 2): "T000", (-4, 3): "C00", (-5, 3): "T020", (-5, 2): "T030", (-3, 3): "T030"}.items():
            ga.set(r, c, S[st])
        fires = []
        for t in range(1, 26):
            ga.set(0, -1, S["T001"] if t == 1 else S["U"])
            ga.set(-4, 1, S["T001"] if t <= 6 else S["U"])
            ga.step()
            if ga.get(-2, 8) == S["T001"]:
                fires.append(t)
        return fires

    arm_ok = run_arm(cut=False)
    arm_cut = run_arm(cut=True)
    # Verify (-2, 9)=T020 terminator absorbs arm pulses: (-2, 9) stays T020 and (-2, 10) stays U
    def run_arm_terminated(cut=False):
        ga = vn29.Grid()
        for (r, c), st in {(0, 0): "T000", (0, 1): "C00", (1, 1): "T020", (1, 0): "T010", (0, 2): "T000"}.items():
            ga.set(r, c, S[st])
        ga.set(0, 3, S["C00"])
        ga.set(-1, 3, S["T010"])
        ga.set(-2, 3, S["C00"])
        for c in (4, 5, 6, 7, 8):
            ga.set(-2, c, S["T000"])
        ga.set(-2, 9, S["T020"])  # terminator cell
        if cut:
            ga.set(-2, 6, S["T020"])
        for (r, c), st in {(-4, 2): "T000", (-4, 3): "C00", (-5, 3): "T020", (-5, 2): "T030", (-3, 3): "T030"}.items():
            ga.set(r, c, S[st])
        for t in range(1, 26):
            ga.set(0, -1, S["T001"] if t == 1 else S["U"])
            ga.set(-4, 1, S["T001"] if t <= 6 else S["U"])
            ga.step()
        return vn29.NAMES[ga.get(-2, 9)], vn29.NAMES[ga.get(-2, 10)]

    term_ok = run_arm_terminated(cut=False)
    term_cut = run_arm_terminated(cut=True)
    assert arm_ok == [14, 19, 24] and arm_cut == [] and term_ok == ("T020", "U") and term_cut == ("T020", "U"), (
        f"arm_ok={arm_ok}, arm_cut={arm_cut}, term_ok={term_ok}, term_cut={term_cut}"
    )
    print(f"MC2-4 arm intact={arm_ok} (term={term_ok}), arm cut={arm_cut} (term={term_cut})  ok")

    # MC2-5: clocked T121 killer at (-4, 4) clears HOLD register back to QUIESCENT and stops WRITE
    gc = vn29.Grid()
    for (r, c), st in {(0, 0): "T000", (0, 1): "C00", (1, 1): "T020", (1, 0): "T010", (0, 2): "T000"}.items():
        gc.set(r, c, S[st])
    gc.set(0, 3, S["C00"])
    gc.set(-1, 3, S["T010"])
    gc.set(-2, 3, S["C00"])
    gc.set(-2, 4, S["T000"])
    for (r, c), st in {(-4, 2): "T001", (-4, 3): "C11", (-5, 3): "T021", (-5, 2): "T031", (-3, 3): "T030"}.items():
        gc.set(r, c, S[st])
    w_clear = []
    for t in range(1, 21):
        gc.set(0, -1, S["T001"] if t == 1 else S["U"])
        if t <= 10:
            gc.set(-4, 4, S["T121"])
        gc.step()
        if t > 10 and gc.get(-2, 4) == S["T001"]:
            w_clear.append(t)
    reg_cleared = tuple(vn29.NAMES[gc.get(r, c)] for r, c in [(-4, 2), (-4, 3), (-5, 3), (-5, 2)])
    assert reg_cleared == ("T000", "C00", "T020", "T030") and w_clear == [], (
        f"MC2-5 clear failed: reg={reg_cleared}, w_clear={w_clear}"
    )
    print(f"MC2-5 clocked T121 clear: reg={reg_cleared}, post-clear WRITE={w_clear}  ok")

    # MC2-6: clear (10 steps) -> 1-step re-ring -> 6-step hold -> WRITE fires; wrong clear length (9) fails
    def run_redrive(clear_len):
        gr = vn29.Grid()
        for (r, c), st in {(0, 0): "T000", (0, 1): "C00", (1, 1): "T020", (1, 0): "T010", (0, 2): "T000"}.items():
            gr.set(r, c, S[st])
        gr.set(0, 3, S["C00"])
        gr.set(-1, 3, S["T010"])
        gr.set(-2, 3, S["C00"])
        gr.set(-2, 4, S["T000"])
        for (r, c), st in {(-4, 2): "T001", (-4, 3): "C11", (-5, 3): "T021", (-5, 2): "T031", (-3, 3): "T030"}.items():
            gr.set(r, c, S[st])
        traj, w = [], []
        for t in range(1, 41):
            gr.set(0, -1, S["T001"] if t == 1 else S["U"])
            if t <= clear_len:
                gr.set(-4, 4, S["T121"])
            gr.set(-4, 1, S["T001"] if (t == 15 or 21 <= t <= 26) else S["U"])
            gr.step()
            traj.append(tuple(vn29.NAMES[gr.get(r, c)] for r, c in [(-4, 2), (-4, 3), (-5, 3), (-5, 2)]))
            if t > 26 and gr.get(-2, 4) == S["T001"]:
                w.append(t)
        return traj[clear_len], len(set(traj[15:20])), w

    c10_reg, c10_ring, c10_w = run_redrive(10)
    c9_reg, c9_ring, c9_w = run_redrive(9)
    assert c10_reg == ("T000", "C00", "T020", "T030") and c10_ring == 5 and c10_w == [30, 35, 40]
    assert c9_reg != ("T000", "C00", "T020", "T030") and c9_ring == 1 and c9_w == []
    print(f"MC2-6 re-drive: len=10->ring(5)->WRITE={c10_w}, len=9->broken({c9_reg})->WRITE={c9_w}  ok")

    # MC2-7: clean rail-free placement at cols 14..15, rows -4..-3, drive (-4,13), read (-4,16)
    def run_clean_site(dw):
        gs = vn29.Grid()
        for (r, c), st in {(-4, 14): "T000", (-4, 15): "C00", (-3, 15): "T020", (-3, 14): "T010"}.items():
            gs.set(r, c, S[st])
        gs.set(-4, 16, S["T000"])
        for t in range(1, 21):
            gs.set(-4, 13, S["T001"] if t <= dw else S["U"])
            gs.step()
        return tuple(vn29.NAMES[gs.get(r, c)] for r, c in [(-4, 14), (-4, 15), (-3, 15), (-3, 14)]), vn29.NAMES[gs.get(-4, 16)]

    r1, rd1 = run_clean_site(1)
    r6, rd6 = run_clean_site(6)
    assert r1 != ("T001", "C11", "T021", "T011") and r6 == ("T001", "C11", "T021", "T011") and rd6 == "T001"
    print(f"MC2-7 clean site cols 14..15: dw=1->{r1}, dw=6->{r6} read={rd6}  ok")
    print("GATE MIN-CONTROLLER: PASS (9 of 9)")


if __name__ == "__main__":
    main()
