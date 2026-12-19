#!/usr/bin/env python3
"""MULTI-OPCODE-TAPE gate: tape selects a sequence of distinct opcodes (not one prebuilt train)."""
import os
import sys

REPO = os.environ.get(
    "WVNS_REPO",
    os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")),
)
sys.path.insert(0, os.path.join(REPO, "tests", "vn29-constructor", "153-crossover"))
import post_read_loop_test as prl


def main():
    # 1. Intact 2-character tape ["T120", "T030"] -> OP1 (v_adv_O) then OP2 (h_adv) at SLOT=38
    c_intact, op2_intact, t_p1, t_p2 = prl.run_two_char_loop(["T120", "T030"], sever_loop=False)
    assert c_intact == ("T030", "T020"), f"op1 failed: {c_intact}"
    assert t_p2 - t_p1 == prl.SLOT, f"op2 did not land at SLOT={prl.SLOT}: dt={t_p2 - t_p1}"
    print(f"MULTI-OP-1 intact 2-op sequence -> op1={c_intact}, dt={t_p2 - t_p1} (SLOT={prl.SLOT}), op2_tip={op2_intact}  ok")

    # 2. Sever 2nd opcode feed -> op1 still writes, op2 never fires
    c_sev, op2_sev, _, t_p2_sev = prl.run_two_char_loop(["T120", "T030"], sever_loop=True)
    assert c_sev == ("T030", "T020") and t_p2_sev is None and op2_sev == "T020"
    print(f"MULTI-OP-2 sever 2nd opcode -> op1={c_sev}, op2_tip={op2_sev}, t_p2={t_p2_sev}  ok")
    print("GATE MULTI-OPCODE-TAPE: PASS (2 of 2)")


if __name__ == "__main__":
    main()
