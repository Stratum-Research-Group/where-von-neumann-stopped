#!/usr/bin/env python3
"""STEP-5 WRITER gate (b3-only): write pattern into empty region, read back, byte-identical outside."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "21-fullscale-asm"))
import fullscale_asm as fa
import vn29


def run_writer(ch="T030", sever_write=False):
    ag = fa.build_single_grid(ch, sever_write=sever_write)
    before_child_region = {
        (r, c): v for (r, c), v in ag.cells.items()
        if 30 <= r <= 49 and c >= 30 and (r, c) not in ((49, 30), (49, 31))
    }
    assert vn29.NAMES.get(ag.get(49, 30), "U") == "U"
    assert vn29.NAMES.get(ag.get(49, 31), "U") == "U"

    for _ in range(1200):
        ag.step()

    written = (
        vn29.NAMES.get(ag.get(49, 30), "U"),
        vn29.NAMES.get(ag.get(49, 31), "U"),
    )
    after_child_region = {
        (r, c): v for (r, c), v in ag.cells.items()
        if 30 <= r <= 49 and c >= 30 and (r, c) not in ((49, 30), (49, 31))
    }
    return written, before_child_region == after_child_region


def main():
    w_ok, same_ok = run_writer("T030", sever_write=False)
    assert w_ok == ("T030", "T020") and same_ok, f"writer failed: {w_ok}, outside_same={same_ok}"
    print(f"STEP5-1 T030 (b3=1) write -> (49,30..31)={w_ok}, outside child region byte-identical={same_ok}  ok")

    w_zero, same_zero = run_writer("T020", sever_write=False)
    assert w_zero == ("U", "U") and w_zero != w_ok and same_zero, f"value-variance failed: {w_zero}"
    print(f"STEP5-2 T020 (b3=0) value-variance -> (49,30..31)={w_zero} (!= {w_ok}), outside byte-identical={same_zero}  ok")

    w_cut, same_cut = run_writer("T030", sever_write=True)
    assert w_cut == ("U", "U") and same_cut, f"sever control failed: {w_cut}"
    print(f"STEP5-3 sever_write=True -> (49,30..31)={w_cut}, outside byte-identical={same_cut}  ok")
    print("GATE STEP5-WRITER: PASS (3 of 3)")


if __name__ == "__main__":
    main()
