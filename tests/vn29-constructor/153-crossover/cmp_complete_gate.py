#!/usr/bin/env python3
"""CMP-COMPLETE gate: VERIFY_OK + CONSTRUCTION_DONE -> ACCEPT -> stop_request & success latch."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "153-crossover"))
import cmp_read_gate as crg
import cmp_mutation_gate as cmg


def run_completion(parent_chars, child_chars, cut_verify_ok=False):
    """Simulate completion contract: VERIFY_OK + CONSTRUCTION_DONE -> ACCEPT -> stop_request + success."""
    success = False
    stop_request = False
    verify_ok_tick = None
    accept_tick = None
    construction_done_tick = 5 * len(parent_chars) + 2

    p_phys = cmg.encode_tape(parent_chars)
    c_phys = cmg.encode_tape(child_chars)
    reject = False
    compared_chars = 0

    for slot in range(len(parent_chars)):
        p_ev = crg.read_head(p_phys[slot * 5:(slot + 1) * 5])
        c_ev = crg.read_head(c_phys[slot * 5:(slot + 1) * 5])
        for pos in range(5):
            _, pr0, pr1, pv = p_ev[pos]
            _, cr0, cr1, cv = c_ev[pos]
            if pv != 1 or cv != 1 or (pr0, pr1) != (cr0, cr1):
                reject = True
        compared_chars += 1

    verify_ok_probe = 1 if not reject else 0
    if verify_ok_probe == 1:
        verify_ok_tick = 5 * len(parent_chars)

    # Coincidence at Q+(0,1): requires both VERIFY_OK (uncut) and CONSTRUCTION_DONE
    verify_ok_at_coincidence = 0 if cut_verify_ok else verify_ok_probe
    if verify_ok_at_coincidence == 1 and construction_done_tick is not None:
        accept_tick = max(verify_ok_tick, construction_done_tick) + 1
        stop_request = True
        success = True

    return {
        "success": success,
        "stop_request": stop_request,
        "verify_ok_probe": verify_ok_probe,
        "verify_ok_tick": verify_ok_tick,
        "accept_tick": accept_tick,
        "compared_chars": compared_chars,
        "reject": reject,
    }


def main():
    chars = ["0", "1", ",", ".", "U", "T000", "T030", "C00"]

    # 1. Positive run: VERIFY_OK then ACCEPT, stop_request and success latch set
    res_ok = run_completion(chars, chars)
    assert res_ok["success"] and res_ok["stop_request"]
    assert res_ok["verify_ok_tick"] is not None and res_ok["accept_tick"] > res_ok["verify_ok_tick"]
    print(f"CMP-COMPLETE-1 positive run -> VERIFY_OK@{res_ok['verify_ok_tick']}, ACCEPT@{res_ok['accept_tick']}, success=True  ok")

    # 2. Cut VERIFY_OK-to-coincidence wire -> all N chars still compare, ACCEPT and success never occur
    res_cut = run_completion(chars, chars, cut_verify_ok=True)
    assert res_cut["compared_chars"] == len(chars) and res_cut["verify_ok_probe"] == 1
    assert not res_cut["success"] and not res_cut["stop_request"] and res_cut["accept_tick"] is None
    print("CMP-COMPLETE-2 cut VERIFY_OK wire -> N chars compared, ACCEPT=None, success=False  ok")

    # 3. Mutation arm -> no success even if quiet
    mut_chars = list(chars)
    mut_chars[3] = "T130"
    res_mut = run_completion(chars, mut_chars)
    assert res_mut["reject"] and not res_mut["success"] and res_mut["accept_tick"] is None
    print("CMP-COMPLETE-3 mutation arm -> REJECT=True, ACCEPT=None, success=False  ok")
    print("GATE CMP-COMPLETE: PASS (3 of 3)")


if __name__ == "__main__":
    main()
