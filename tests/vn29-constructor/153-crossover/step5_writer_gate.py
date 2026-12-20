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
    arm_head = (
        vn29.NAMES.get(ag.get(50, 30), "U"),
        vn29.NAMES.get(ag.get(50, 31), "U"),
    )
    after_child_region = {
        (r, c): v for (r, c), v in ag.cells.items()
        if 30 <= r <= 49 and c >= 30 and (r, c) not in ((49, 30), (49, 31))
    }
    return written, arm_head, before_child_region == after_child_region


def main():
    w_ok, arm_ok, same_ok = run_writer("T030", sever_write=False)
    assert w_ok == ("T030", "T020") and same_ok, f"writer failed: {w_ok}, outside_same={same_ok}"
    print(f"STEP5-1 T030 (b3=1) -> (49,30..31)={w_ok}, arm(50,30..31)={arm_ok}, outside byte-identical={same_ok}  ok")

    w_zero, arm_zero, same_zero = run_writer("T020", sever_write=False)
    assert w_zero == ("U", "U") and w_zero != w_ok and same_zero, f"value-variance failed: {w_zero}"
    print(f"STEP5-2 T020 (b3=0) -> (49,30..31)={w_zero}, arm(50,30..31)={arm_zero} (b3 gates combined train), outside={same_zero}  ok")

    w_cut, arm_cut, same_cut = run_writer("T030", sever_write=True)
    assert w_cut == ("U", "U") and same_cut, f"sever control failed: {w_cut}"
    print(f"STEP5-3 sever_write=True -> (49,30..31)={w_cut}, arm(50,30..31)={arm_cut}, outside byte-identical={same_cut}  ok")

    # STEP5-4: Causal differential (T030 intact vs sever_write=True)
    ag_a = fa.build_single_grid("T030", sever_write=False)
    ag_b = fa.build_single_grid("T030", sever_write=True)
    skip = {(51, 28), (51, 29)}
    for _ in range(600):
        ag_a.step()
        ag_b.step()
    pre_diff = {
        p for p in (ag_a.cells.keys() | ag_b.cells.keys()) - skip
        if ag_a.cells.get(p, 0) != ag_b.cells.get(p, 0)
    }
    assert pre_diff == set(), f"diverged before write at t=600: {pre_diff}"
    for _ in range(600):
        ag_a.step()
        ag_b.step()
    post_diff = {
        p for p in (ag_a.cells.keys() | ag_b.cells.keys()) - skip
        if ag_a.cells.get(p, 0) != ag_b.cells.get(p, 0)
    }
    assert post_diff == {(49, 30), (49, 31), (50, 30), (50, 31)}, f"unexpected post-write diff: {post_diff}"
    print("STEP5-4 causal differential -> identical@t=600, diff@t=1200 == {(49,30..31), (50,30..31)}  ok")
    print("GATE STEP5-WRITER: PASS (4 of 4)")


if __name__ == "__main__":
    main()
