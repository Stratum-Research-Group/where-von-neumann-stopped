#!/usr/bin/env python3
"""TWO-CHAR-ADVANCE: fixed-delay wire from (0,-4) to (0,22) on one 2-char grid (T010 then 0)."""
import importlib.util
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
import vn29
import cu4_repro_small as cu4

S = {v: k for k, v in vn29.NAMES.items()}

spec = importlib.util.spec_from_file_location(
    "read_to_grow",
    os.path.join(REPO, "tests", "vn29-constructor", "70-read-to-grow", "read-to-grow.py"),
)
r2g = importlib.util.module_from_spec(spec)
spec.loader.exec_module(r2g)


def run_single_grid(ch1="T010", ch2="0", cut_delay=False, with_tail_stop=False):
    """One grid: `ch1` (off=0) + `ch2` (off=26), joined by a 76-step delay wire."""
    c1 = r2g.build(ch1, fire=True, blank_tape=False)
    c1[(-21, -6)] = S["T000"]

    c2 = r2g.build(ch2, fire=False, blank_tape=False)
    c2[(-21, -6)] = S["T000"]

    cells = dict(c1)
    for (r, c), st in c2.items():
        cells[(r, c + 26)] = st

    # Fixed 76-step delay wire from (0,-4)=C00 south to row 25, east to col 22, north to (0,22)
    # 25 south + 26 east + 25 north = 76 cells (> 71 max settle step across all 14 chars)
    cells[(0, -5)] = S["T001"]
    cells[(0, -4)] = S["C00"]  # fans out east to (0,-3) AND south to (1,-4)
    for r in range(1, 25):
        cells[(r, -4)] = S["T030"]
    for c in range(-4, 22):
        cells[(25, c)] = S["T000"]
    for r in range(25, 0, -1):
        cells[(r, 22)] = S["T010"]
    cells[(0, 22)] = S["T000"]

    if cut_delay:
        cells[(1, -4)] = S["T020"]  # cut the delay wire

    ag = cu4.ActiveGrid(cells)
    w1, w2 = [], []
    t1_last_change, t2_scan_start, t2_first = None, None, None
    prev_s1 = "U"

    for t in range(1, 301):
        if with_tail_stop and t == 68 and ch1 in ("T000", "T020", "T100", "T120"):
            ag.set(-19, -6, S["T020"])
        if with_tail_stop and t == 143 and ch2 in ("T000", "T020", "T100", "T120"):
            ag.set(-19, 20, S["T020"])
        ag.step()
        s1 = vn29.NAMES[ag.cells.get((-20, -6), S["U"])]
        s2 = vn29.NAMES[ag.cells.get((-20, 20), S["U"])]
        if s1 != prev_s1:
            t1_last_change = t
            prev_s1 = s1
        if t2_scan_start is None and ag.cells.get((0, 22), S["U"]) == S["T001"]:
            t2_scan_start = t
        if s2 != "U" and t2_first is None:
            t2_first = t
        if t >= 100:
            w1.append(s1)
        if t >= 200:
            w2.append(s2)

    return w1, w2, t1_last_change, t2_scan_start, t2_first


def main():
    w1, w2, t1_done, t2_scan, t2_start = run_single_grid(cut_delay=False)
    assert set(w1) == {"T000"}, f"Leg 1 failed: {set(w1)}"
    assert set(w2) == {"T010"}, f"Leg 3 failed: {set(w2)}"
    assert t1_done is not None and t2_scan is not None and t2_scan > t1_done, (
        f"Order failed: t1_done={t1_done}, t2_scan={t2_scan}"
    )
    print(f"TCA-0 char1(-20,-6)=T000 (settled t={t1_done}), char2 scan(0,22) starts t={t2_scan} (> {t1_done}), (-20,20)=T010 (t={t2_start})  ok")

    b1, b2, bt1, bt2_scan, bt2 = run_single_grid(cut_delay=True)
    assert set(b1) == {"T000"} and set(b2) == {"U"} and bt2_scan is None and bt2 is None, (
        f"Break failed: {set(b1)}, {set(b2)}, bt2_scan={bt2_scan}"
    )
    print(f"TCA-1 cut delay wire: char1(-20,-6)=T000, char2 scan=None, (-20,20)=U  ok")

    # TCA-2: tail stop in the same 2-char grid rescues T000, T020, T100, T120
    ts1, ts2, _, _, _ = run_single_grid(ch1="T000", ch2="T020", with_tail_stop=True)
    assert set(ts1) == {"T100"} and set(ts2) == {"T110"}, f"TCA-2 failed: {set(ts1)}, {set(ts2)}"
    ts3, ts4, _, _, _ = run_single_grid(ch1="T100", ch2="T120", with_tail_stop=True)
    assert "U" not in set(ts3) and "U" not in set(ts4), f"TCA-2 (T100/T120) failed: {set(ts3)}, {set(ts4)}"
    print(f"TCA-2 tail stop in 2-char grid: T000->T100, T020->T110, T100->{sorted(set(ts3))[0]}, T120->{sorted(set(ts4))[0]}  ok")
    print("GATE TWO-CHAR-ADVANCE: PASS (3 of 3)")


if __name__ == "__main__":
    main()
