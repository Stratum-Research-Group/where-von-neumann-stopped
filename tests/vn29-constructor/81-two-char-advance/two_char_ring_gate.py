#!/usr/bin/env python3
"""TWO-CHAR-RING: char2 starts from an 8-lap cell-driven ring (no delay wire from char1)."""
import os
import sys


def _find_repo():
    d = os.path.dirname(os.path.abspath(__file__))
    while d != os.path.dirname(d):
        if os.path.isdir(os.path.join(d, "tests", "vn29-constructor", "13-timedoubling-and-cu")):
            return d
        d = os.path.dirname(d)
    return os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))


REPO = os.environ.get("WVNS_REPO", _find_repo())
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "lib"))
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "13-timedoubling-and-cu", "cu"))
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "81-two-char-advance"))
import vn29
import two_char_advance as tca

S = {v: k for k, v in vn29.NAMES.items()}


def run_ring_char2(cut_lap_wire=False, keep_delay_disconnect_lap=False, steps=200):
    c1 = tca.r2g.build("T010", fire=True, blank_tape=False)
    c1[(-21, -6)] = S["T000"]
    c2 = tca.r2g.build("0", fire=False, blank_tape=False)
    c2[(-21, -6)] = S["T000"]
    g = vn29.Grid()
    for pos, st in c1.items():
        g.set(*pos, st)
    for (r, c), st in c2.items():
        g.set(r, c + 26, st)

    if keep_delay_disconnect_lap:
        # Leave the 76-cell delay wire in the grid, disconnected at (1, -4)
        for r in range(2, 25):
            g.set(r, -4, S["T030"])
        g.set(25, -4, S["T000"])
        for c in range(-3, 22):
            g.set(25, c, S["T000"])
        g.set(25, 22, S["T010"])
        for r in range(24, 0, -1):
            g.set(r, 22, S["T010"])

    # 10-cell closed ring on rows 4..5, cols 10..14 (period 10; fires at (4,14) on t=4,14,...,74 = lap 8)
    for c in range(10, 14):
        g.set(4, c, S["T000"])
    g.set(4, 14, S["T030"])
    for c in range(14, 10, -1):
        g.set(5, c, S["T020"])
    g.set(5, 10, S["T010"])

    # 74-cell special lap-stop killer along row 6: (6, 85)=T121 -> (6, 10)=T110 kills (5,10) at t=76 (after lap 8)
    for c in range(11, 85):
        g.set(6, c, S["T120"])
    g.set(6, 10, S["T110"])
    g.set(6, 85, S["T121"])

    # Tap (5, 14) -> (4, 15..22) -> (0, 22) via ordinary wire from (5, 15) east to (5, 22) north to (0, 22)
    # Wait: (4, 14) is T030 pointing south to (5, 14). Put C00 at (4, 13)? No, (4, 13) is T000 pointing east into (4, 14).
    # Put (3, 13) = T000? No, (4, 13) is T000; if we put (4, 13) -> (3, 13) -> ...:
    # Actually, (4, 13) is ordinary T000, so it only excites (4, 14).
    # To branch out of the ring without Python: put C00 at (4, 14) instead of T030, with (5, 14)=T020 and (4, 15)=T000!
    g.set(4, 14, vn29.C(0, 0))
    # Connect (4, 15) east to (4, 22), then north to (1, 22) into char2 scan (0, 22)
    if not cut_lap_wire and not keep_delay_disconnect_lap:
        for c in range(15, 22):
            g.set(4, c, S["T000"])
        g.set(4, 22, S["T010"])
        for r in range(3, 0, -1):
            g.set(r, 22, S["T010"])

    g.set(4, 10, S["T001"])  # start ring lap 1 at t=0

    t2_scan = None
    for t in range(1, steps + 1):
        g.step()
        if t2_scan is None and g.get(0, 22) == S["T001"]:
            t2_scan = t
    return g.get(-20, -6), g.get(-20, 20), t2_scan, len(g.cells)


def main():
    c1, c2, t2, n_cells = run_ring_char2()
    assert c1 == S["T000"] and c2 == S["T010"] and t2 is not None, (
        f"TCR-0 failed: c1={vn29.NAMES[c1]}, c2={vn29.NAMES[c2]}, t2={t2}"
    )
    print(f"TCR-0 ring-driven char2: char1(-20,-6)=T000, char2 scan(0,22) t={t2}, (-20,20)=T010, cells={n_cells}  ok")

    b1, b2, bt2, _ = run_ring_char2(cut_lap_wire=True)
    assert b1 == S["T000"] and b2 == S["U"] and bt2 is None, (
        f"TCR-1 cut lap wire failed: c2={vn29.NAMES[b2]}, bt2={bt2}"
    )
    print("TCR-1 cut lap wire: char2 scan=None, (-20,20)=U  ok")

    d1, d2, dt2, n_with_delay = run_ring_char2(keep_delay_disconnect_lap=True)
    assert d1 == S["T000"] and d2 == S["U"] and dt2 is None, (
        f"TCR-2 delay wire present, lap disconnected failed: c2={vn29.NAMES[d2]}, dt2={dt2}"
    )
    print(f"TCR-2 delay wire present, lap disconnected: char2 scan=None, (-20,20)=U (cells={n_with_delay})  ok")
    print("GATE TWO-CHAR-RING: PASS (3 of 3)")


if __name__ == "__main__":
    main()
